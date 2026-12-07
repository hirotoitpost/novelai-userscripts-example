"""
ギャラリー(生成した画像の一覧)と本棚(物語・漫画を読む)。

画像は生成元ごとに別の表・フォルダにあるので、ここで1つの一覧にまとめて返す。件数は数百程度なので、
全件を読んでから Python で絞り込み・並べ替え・ページ分けをする。
"""

from __future__ import annotations

import contextvars
import hashlib
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor
import json
from datetime import datetime, timezone
import io
import re
import zipfile
from pathlib import Path
from typing import Annotated, Any, Literal
from urllib.parse import quote

from fastapi import APIRouter, Depends, Form, HTTPException, Response, UploadFile
from fastapi.responses import FileResponse
from PIL import Image
from pydantic import BaseModel, Field

from .. import content_guard, trash
from ..guard_password import guard_token
from ..db import (
    list_characters,
    save_character,
    update_character_reference,
    update_character_sheet,
    forget_library_items,
    list_work_authors,
    get_character,
    get_connection,
    get_generation_entry,
    get_story,
    panel_references,
    list_adult_marks,
    list_bookmarks,
    list_generation_history,
    list_library_pages,
    list_library_panels,
    list_library_stories,
    list_panel_characters,
    list_scene_tags,
    list_story_scenes,
    list_story_series,
    list_story_texts,
    set_adult_mark,
    set_bookmark,
    set_bookmarks,
)
from ..relatedness import Item, idf_weights, normalize_tags, rank
from .lora_dataset import _safe_name
from .story import _jobs
from ..db import db_path, user_files

router = APIRouter(prefix="/api/library", tags=["library"])

# 利用者のデータのファイルの基準(single はプロジェクトのフォルダ、multi はその人のフォルダ。db.UserPath)
_PROJECT_ROOT = user_files()
_OUTPUTS = _PROJECT_ROOT / "outputs"
# 配信してよいフォルダ(生成履歴と漫画)。LoRA の学習データなどは出さない。
# うごイラのコマ(outputs/ugoira)も画面に出す
# 動画(Grok などで作ったもの)。横に同じ名前の .json(prompt・label・source_key・adult)を置ける
_VIDEO_DIR = _OUTPUTS / "videos"
_SERVED_DIRS = (_OUTPUTS / "history", _OUTPUTS / "manga", _OUTPUTS / "ugoira", _VIDEO_DIR)
# キャラ別データセットの画像フォルダ: outputs/<ルート>/<キャラのフォルダ>/<この名前>/*.png
# 引き直しの外れ(rejected)はギャラリーに出さない。
_DATASET_SUBDIRS = ("generated", "generated_r18", "manual", "manual_r18")
# 配信だけするデータセットのフォルダ(顔・表情シート face_sheet.py、素体 body_base.py)。ギャラリーの一覧・削除には出さない
_SERVED_ONLY_SUBDIRS = ("face_sheet", "body_base", "body_base_r18")
_THUMB_DIR = _OUTPUTS / ".thumbs"
_THUMB_WIDTHS = (240, 360, 480, 720)
_PDF_RESOLUTION = 150.0
_FILENAME_UNSAFE_RE = re.compile(r'[\\/:*?"<>|\x00-\x1f]')
# 前提文の頭書き。例: 「[インポート] 本文…」「[エディタ] 題」
_ORIGIN_RE = re.compile(r"^\[([^\]]{1,10})\]\s*(.*)$", re.DOTALL)

ImageSource = Literal["generate", "panel", "illustration", "dataset", "video"]
# 一覧の絞り込み: すべて / 一般向けだけ / 成人向けだけ
Rating = Literal["all", "general", "adult"]


# ---- 共通 ----


def _is_dataset_file(full: Path, subdirs: tuple[str, ...] = _DATASET_SUBDIRS) -> bool:
    """キャラ別データセットの画像か(outputs/<ルート>/<キャラ>/<generated等>/<名前>.png の形だけ)。"""
    try:
        parts = full.relative_to(_OUTPUTS.resolve()).parts
    except ValueError:
        return False
    return (
        len(parts) == 4
        and not parts[0].startswith(".")
        and parts[2] in subdirs
        and full.suffix.lower() == ".png"
    )


def _is_served(full: Path) -> bool:
    return any(full.is_relative_to(d.resolve()) for d in _SERVED_DIRS) or _is_dataset_file(
        full, (*_DATASET_SUBDIRS, *_SERVED_ONLY_SUBDIRS)
    )


def _served_path(path: str) -> Path:
    """リポジトリルート相対のパスを、配信してよいフォルダの中にある実ファイルに直す。"""
    full = (_PROJECT_ROOT / path).resolve()
    if not _is_served(full):
        raise HTTPException(status_code=403, detail="invalid path")
    if not full.is_file():
        raise HTTPException(status_code=404, detail="not found")
    return full


def _attachment(name: str, extension: str, fallback: str) -> str:
    """ASCII の filename と、日本語名を入れた filename*(RFC 5987)の両方を付ける。"""
    safe = _FILENAME_UNSAFE_RE.sub("_", name.strip())[:80]
    header = f'attachment; filename="{fallback}.{extension}"'
    return (
        f"{header}; filename*=UTF-8''{quote(f'{safe}.{extension}')}" if safe else header
    )


@router.get("/file")
def get_file(path: str, download: bool = False) -> FileResponse:
    full = _served_path(path)
    return FileResponse(
        full,
        # 動くページ(漫画のうごイラ)はアニメ WebP、動画は MP4。ほかは PNG
        media_type=_MEDIA_TYPES.get(full.suffix.lower(), "image/png"),
        filename=full.name if download else None,
        # 全画面で前後の画像を先読みしたものを、移ったときにそのまま使えるよう少しの間キャッシュさせる。
        # 顔・表情シートのように同じ名前で描き直す画像もあるので、長くはしない
        headers={"Cache-Control": "private, max-age=300"},
    )


_MEDIA_TYPES = {".webp": "image/webp", ".mp4": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm"}


def _thumb_source(full: Path) -> Image.Image:
    """縮小画像の元(動画なら真ん中のコマ)。"""
    from ..video_marks import is_video, middle_frame

    return middle_frame(full) if is_video(full) else Image.open(full)


# 動画・データセットの画像の大きさ(とデータセットの説明文)の作り置き。キーはパスと更新日時なので、作り直した
# ファイルは読み直す。一覧の作り直しのたびに全部の動画を開いていると遅い(2026-12: 動画を開くだけで約0.5秒)
_media_info_cache: dict[tuple[str, int, int], tuple[int | None, int | None, str]] = {}


def _video_size(entry: Path, mtime_ns: int) -> tuple[int | None, int | None]:
    import cv2

    key = (str(entry), mtime_ns, 0)
    if key not in _media_info_cache:
        cap = cv2.VideoCapture(str(entry))
        width, height = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or None, int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or None
        cap.release()
        _media_info_cache[key] = (width, height, "")
    width, height, _ = _media_info_cache[key]
    return width, height


def _video_images() -> list[GalleryImage]:
    """outputs/videos の動画。横の .json に prompt・label・source_key・adult・created_at を書ける。"""
    from ..video_marks import is_video

    root = Path(os.fspath(_PROJECT_ROOT))
    folder = root / "outputs" / "videos"
    if not folder.is_dir():
        return []
    items: list[GalleryImage] = []
    for entry in sorted(folder.iterdir()):
        # 「.」で始まるのは書きかけ(video_loop の作り直し)
        if not entry.is_file() or not is_video(entry) or entry.name.startswith("."):
            continue
        meta: dict[str, Any] = {}
        sidecar = entry.with_suffix(".json")
        if sidecar.is_file():
            try:
                meta = json.loads(sidecar.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                meta = {}
        mtime_ns = entry.stat().st_mtime_ns
        width, height = _video_size(entry, mtime_ns)
        adult = bool(meta.get("adult")) or _tags_adult(str(meta.get("prompt") or ""))
        items.append(
            GalleryImage(
                key=f"video:{entry.name}",
                source="video",
                path=entry.relative_to(root).as_posix(),
                created_at=str(meta.get("created_at") or datetime.fromtimestamp(entry.stat().st_mtime, timezone.utc).isoformat()),
                width=width,
                height=height,
                prompt=str(meta.get("prompt") or ""),
                model=meta.get("model"),
                label=meta.get("label"),
                source_key=meta.get("source_key"),
                adult=adult,
                adult_auto=adult,
                loop=bool(meta.get("loop")),
                audio_fade=meta.get("audio_fade"),
                version=mtime_ns // 1_000_000,
            )
        )
    return items


@router.get("/thumb")
def get_thumb(path: str, w: int = 360) -> FileResponse:
    """
    一覧用の縮小画像(WebP)。元画像は1枚1〜2MBあり、スマホで数十枚並べると重いので縮小して返す。
    作った縮小画像は outputs/.thumbs に残し、元画像が更新されたら(更新日時が変われば)作り直す。
    """
    full = _served_path(path)
    width = min(_THUMB_WIDTHS, key=lambda candidate: abs(candidate - w))
    thumb = _ensure_thumb(full, width, Path(os.fspath(_THUMB_DIR)))
    # 内容はパスと更新日時で決まるので、ブラウザに長くキャッシュさせてよい
    return FileResponse(
        thumb,
        media_type="image/webp",
        headers={"Cache-Control": "public, max-age=604800"},
    )


def _ensure_thumb(full: Path, width: int, thumb_dir: Path) -> Path:
    """縮小画像を作る(作ってあればそのまま)。thumb_dir は利用者の .thumbs(本物のパス。先読みのスレッドからも呼ぶ)。"""
    digest = hashlib.sha1(
        f"{full}:{full.stat().st_mtime_ns}:{width}".encode()
    ).hexdigest()
    thumb = thumb_dir / f"{digest}.webp"
    if not thumb.is_file():
        thumb_dir.mkdir(parents=True, exist_ok=True)
        with _thumb_source(full) as src:
            img = src.convert("RGB")
            if img.width > width:
                img = img.resize(
                    (width, round(img.height * width / img.width)),
                    Image.Resampling.LANCZOS,
                )
            # 同じ縮小画像を2か所(表示と先読み)で同時に作っても壊れないよう、一時ファイルの名前を分ける
            tmp = thumb.with_suffix(f".{threading.get_ident()}.tmp")
            img.save(tmp, format="WEBP", quality=80)
            tmp.replace(thumb)
    return thumb


# 一覧の次のページの縮小画像を、表示される前に作っておく(1本のスレッドで順に。表示中の読み込みの邪魔をしないように)
_prefetcher = ThreadPoolExecutor(max_workers=1, thread_name_prefix="thumb-prefetch")
_PREFETCH_WIDTH = 360


def _prefetch_thumbs(paths: list[str]) -> None:
    """paths(リポジトリルート相対)の縮小画像を、裏で作っておく。配信しないフォルダ・消えたファイルは飛ばす。"""
    thumb_dir = Path(os.fspath(_THUMB_DIR))
    fulls = []
    for path in paths:
        try:
            fulls.append(_served_path(path))
        except HTTPException:
            continue

    def work() -> None:
        for full in fulls:
            try:
                _ensure_thumb(full, _PREFETCH_WIDTH, thumb_dir)
            except OSError:
                continue

    if fulls:
        _prefetcher.submit(work)


class BookmarkRequest(BaseModel):
    kind: Literal["image", "book"]
    key: str = Field(min_length=1, max_length=200)
    bookmarked: bool


@router.put("/bookmarks", status_code=204)
def put_bookmark(req: BookmarkRequest) -> None:
    conn = get_connection()
    try:
        set_bookmark(conn, req.kind, req.key, req.bookmarked)
    finally:
        conn.close()


class BulkBookmarkRequest(BaseModel):
    kind: Literal["image", "book"]
    keys: list[Annotated[str, Field(min_length=1, max_length=200)]] = Field(min_length=1, max_length=5000)
    bookmarked: bool


@router.put("/bookmarks/bulk", status_code=204)
def put_bookmarks_bulk(req: BulkBookmarkRequest) -> None:
    """選んだ画像・本をまとめてブックマークする・外す。"""
    conn = get_connection()
    try:
        set_bookmarks(conn, req.kind, req.keys, req.bookmarked)
    finally:
        conn.close()


class AdultRequest(BaseModel):
    kind: Literal["image", "book"]
    key: str = Field(min_length=1, max_length=200)
    # True/False で手動指定、None で手動指定を外して自動判定に戻す
    adult: bool | None


@router.put("/adult", status_code=204)
def put_adult(req: AdultRequest) -> None:
    conn = get_connection()
    try:
        set_adult_mark(conn, req.kind, req.key, req.adult)
    finally:
        conn.close()


# ---- 成人向けの判定 ----


def _tags_adult(tags: str | None) -> bool:
    return content_guard.tags_adult(tags)


def _story_adult() -> tuple[dict[int, bool], dict[int, bool]]:
    """
    物語ごとの (自動判定, 手動指定込みの判定)。どれか1シーンでも性的なタグがあるか、本文に露骨な語が
    決まった回数以上出てくれば成人向けとみなす(語と回数は content_guard の library.adult_text*)。外れていれば手動で指定してもらう。
    """
    conn = get_connection()
    try:
        scenes = list_scene_tags(conn)
        texts = list_story_texts(conn)
        story_series = list_story_series(conn)
        marks = list_adult_marks(conn, "book")
    finally:
        conn.close()
    min_hits = int(content_guard.get("library.adult_text_min_hits"))
    auto: dict[int, bool] = {}
    for row in scenes:
        if not auto.get(row["story_id"]) and _tags_adult(row["draft_prompt_tags"]):
            auto[row["story_id"]] = True
    # タグの無い物語(取り込んだだけ・本文だけ)は本文で判定する
    for row in texts:
        if (
            not auto.get(row["story_id"])
            and content_guard.count("library.adult_text", row["text"] or "") >= min_hits
        ):
            auto[row["story_id"]] = True
    # シリーズのどれか1巻が成人向けなら、シリーズ全体を成人向けとみなす(続きの巻は同じ内容になりやすい)
    adult_series = {series for story, series in story_series.items() if auto.get(story)}
    for story, series in story_series.items():
        if series in adult_series:
            auto[story] = True
    effective = dict(auto)
    for key, adult in marks.items():
        if key.isdigit():
            effective[int(key)] = adult
    return auto, effective


def _matches_rating(adult: bool, rating: Rating) -> bool:
    return rating == "all" or adult == (rating == "adult")


# ---- ギャラリー ----


class GalleryImage(BaseModel):
    # 生成元ごとの識別子。history:{履歴ID}:{n} / panel:{コマID} / illustration:{ページID}
    # / dataset:{outputs からの相対パス}
    key: str
    source: ImageSource
    path: str
    created_at: str
    width: int | None = None
    height: int | None = None
    prompt: str = ""
    seed: int | None = None
    model: str | None = None
    story_id: int | None = None
    story_title: str | None = None
    # コマならシーン番号、挿絵ならページ番号(0始まり)
    index: int | None = None
    label: str | None = None
    # ギャラリーの別の画像から作った画像なら、その画像のキー(範囲を描き直した画像など)
    source_key: str | None = None
    bookmarked: bool = False
    # 成人向けか(手動指定があればそれ、無ければ自動判定)。adult_auto は自動判定、adult_manual は手動指定
    adult: bool = False
    adult_auto: bool = False
    adult_manual: bool | None = None
    # キャラ別データセットの画像なら、そのキャラ
    character_id: int | None = None
    # 動画: 継ぎ目なく回るループ動画か、音にかけたフェード(秒)、ファイルの版(作り直したら変わる。URL に付けて古い動画を見せない)
    loop: bool = False
    audio_fade: float | None = None
    version: int | None = None


class GalleryResponse(BaseModel):
    items: list[GalleryImage]
    total: int
    # 絞り込み用: 画像がある物語(新しい順)
    stories: list[dict[str, Any]]
    # 作り直しが間に合わず、古い一覧から返したか(画面は少し待って取り直し、新しい一覧に差し替える)
    stale: bool = False


def _parse_size(size: str) -> tuple[int | None, int | None]:
    """「832x1216」や「[832, 1216]」の形。portrait などのプリセット名は大きさが分からないので None。"""
    match = re.fullmatch(r"\s*\[?\s*(\d+)\s*[x×,]\s*(\d+)\s*\]?\s*", size or "")
    return (int(match.group(1)), int(match.group(2))) if match else (None, None)


def _history_key(entry_id: int, path: str) -> str:
    # 1回の生成の何枚目かではなくファイル名で識別する(1枚消しても他の画像のキーが変わらない)
    return f"history:{entry_id}:{Path(path).name}"


def _dataset_images() -> list[GalleryImage]:
    """
    キャラ別データセットの画像。DB には記録せず、保存先のフォルダをそのまま読む
    (手動の取り込みやエクスプローラーでの削除もそのまま反映するため)。
    キャラのフォルダ名はトリガーワード(無ければキャラ名)なので、登録済みのキャラから探す。
    """
    conn = get_connection()
    try:
        characters = list_characters(conn)
    finally:
        conn.close()
    names = {_safe_name(c.get("trigger_word") or c["name"]): (c["name"], c["id"]) for c in characters}
    outputs = Path(os.fspath(_OUTPUTS))
    if not outputs.is_dir():
        return []
    project = Path(os.fspath(_PROJECT_ROOT))

    items: list[GalleryImage] = []
    for root in os.scandir(outputs):
        if not root.is_dir() or root.name.startswith(".") or root.name in ("history", "manga"):
            continue
        for folder, (character_name, character_id) in names.items():
            for sub in _DATASET_SUBDIRS:
                directory = os.path.join(root.path, folder, sub)
                try:
                    # scandir は Windows では更新日時も一緒に返すので、1枚ずつ stat しない
                    entries = {e.name: e for e in os.scandir(directory) if e.is_file()}
                except (FileNotFoundError, NotADirectoryError):
                    continue
                for name, entry in entries.items():
                    if not name.lower().endswith(".png"):
                        continue
                    caption = entries.get(name[:-4] + ".txt")
                    mtime_ns = entry.stat().st_mtime_ns
                    key = (entry.path, mtime_ns, caption.stat().st_mtime_ns if caption else 0)
                    if key not in _media_info_cache:
                        try:
                            with Image.open(entry.path) as img:  # ヘッダだけ読むので速い
                                width, height = img.size
                        except OSError:
                            continue
                        text = Path(caption.path).read_text(encoding="utf-8").strip() if caption else ""
                        _media_info_cache[key] = (width, height, text)
                    width, height, text = _media_info_cache[key]
                    inner = f"{root.name}/{folder}/{sub}/{name}"
                    items.append(
                        GalleryImage(
                            key=f"dataset:{inner}",
                            source="dataset",
                            path=Path(entry.path).relative_to(project).as_posix(),
                            created_at=datetime.fromtimestamp(entry.stat().st_mtime, timezone.utc).isoformat(),
                            width=width,
                            height=height,
                            prompt=text,
                            label=f"{character_name} / {sub}",
                            character_id=character_id,
                        )
                    )
    return items


# ギャラリーの一覧(全画像)の作り置き。作るのに約2秒かかり(2026-12: 約1万枚)、ページを読むたびに作り直すと遅いので、
# DB とデータセットのフォルダが変わるまで使い回す。
# ブックマークと手で決めた成人向けの印は、毎回付け直す(切り替えのたびに作り直さないように)。
# 手でファイルを消したときなど、印に出ない変化もあるので、作り置きは _GALLERY_MAX_AGE 秒で作り直す。
# 一覧のページ(allow_stale=True)は、作り置きが古くなっても作り直しを待たせない: 裏で作り直し、
# _GALLERY_STALE_WAIT 秒で終わらなければ古い一覧を返す(画像を生成するたびに DB が変わり、毎回待たされていた)。
# キーで画像を探す処理(範囲の描き直し・動画にする など)は、できたばかりの画像を探すので、待って新しい一覧を使う。
_GALLERY_MAX_AGE = 300.0
_GALLERY_STALE_WAIT = 1.0
_gallery_cache: dict[str, tuple[tuple[Any, ...], float, list[GalleryImage]]] = {}
_gallery_lock = threading.Lock()
_gallery_rebuilds: dict[str, threading.Thread] = {}
_gallery_rebuilds_lock = threading.Lock()


def _gallery_signature() -> tuple[Any, ...]:
    """作り置きを使ってよいかの印: 利用者の DB(と WAL)の更新日時・大きさと、データセットのフォルダの更新日時。"""
    parts: list[Any] = []
    database = db_path()
    for path in (database, database.with_name(database.name + "-wal")):
        try:
            stat = path.stat()
            parts.append((path.name, stat.st_mtime_ns, stat.st_size))
        except FileNotFoundError:
            continue
    videos = Path(os.fspath(_VIDEO_DIR))
    if videos.is_dir():
        parts.append(("videos", videos.stat().st_mtime_ns, len(os.listdir(videos))))
    outputs = Path(os.fspath(_OUTPUTS))
    if outputs.is_dir():
        for root in os.scandir(outputs):
            if not root.is_dir() or root.name.startswith(".") or root.name in ("history", "manga"):
                continue
            for folder in os.scandir(root.path):
                if not folder.is_dir():
                    continue
                for sub in _DATASET_SUBDIRS:
                    try:
                        parts.append((root.name, folder.name, sub, os.stat(os.path.join(folder.path, sub)).st_mtime_ns))
                    except FileNotFoundError:
                        continue
    return tuple(parts)


def _gallery_cache_key() -> str:
    return os.fspath(_PROJECT_ROOT)


def _is_current(cached: tuple[tuple[Any, ...], float, list[GalleryImage]] | None) -> bool:
    return bool(cached) and cached[0] == _gallery_signature() and time.monotonic() - cached[1] < _GALLERY_MAX_AGE


def _rebuild_gallery_cache(key: str) -> list[GalleryImage]:
    """作り置きを作り直す(作り直しは1つずつ。待っている間に別の呼び出しが作り直していれば、それを使う)。"""
    with _gallery_lock:
        cached = _gallery_cache.get(key)
        if cached and _is_current(cached):
            return cached[2]
        items = _build_gallery_images()
        # 作る途中で DB に書くことがある(初めて開いたときの設定の書き込みなど)ので、印は作ったあとに取り直す
        _gallery_cache[key] = (_gallery_signature(), time.monotonic(), items)
        return items


def _rebuild_in_background(key: str) -> threading.Thread:
    """裏で作り置きを作り直す(作り直し中なら、そのスレッドを返す)。今の利用者のまま作るよう、文脈を写して渡す。"""
    with _gallery_rebuilds_lock:
        thread = _gallery_rebuilds.get(key)
        if thread is None or not thread.is_alive():
            context = contextvars.copy_context()
            thread = threading.Thread(
                target=context.run, args=(_rebuild_gallery_cache, key), name="gallery-rebuild", daemon=True
            )
            _gallery_rebuilds[key] = thread
            thread.start()
        return thread


def _cached_gallery_images(allow_stale: bool = False) -> list[GalleryImage]:
    """
    全画像の一覧の作り置き(ブックマークと手で決めた成人向けの印は付いていない)。中身は書き換えないこと。
    allow_stale なら、古くなっていても作り直しを _GALLERY_STALE_WAIT 秒より長くは待たない(一覧のページ用)。
    """
    key = _gallery_cache_key()
    cached = _gallery_cache.get(key)
    if cached and _is_current(cached):
        return cached[2]
    if not allow_stale or cached is None:
        return _rebuild_gallery_cache(key)
    _rebuild_in_background(key).join(_GALLERY_STALE_WAIT)
    return _gallery_cache[key][2]


FILE_KEY_PREFIX = "file:"


def find_image(key: str) -> GalleryImage | None:
    """
    範囲の描き直し・画質向上・似た画像の生成で使う画像。ギャラリーにある画像はそのキーで、ギャラリーに出ない画像
    (参照画像の候補・参照画像・顔と表情のシート・素体など。キャラの生成した画像のページで見るもの)は
    "file:<パス>" で指す。後者のプロンプトとシードは、画像に埋め込まれた NovelAI の設定から読む(無ければ空)。
    配信しないフォルダ・無いファイルは None。
    """
    if not key.startswith(FILE_KEY_PREFIX):
        return next((i for i in _gallery_images() if i.key == key), None)
    path = key[len(FILE_KEY_PREFIX):]
    try:
        full = _served_path(path)
    except HTTPException:
        return None
    for item in _gallery_images():
        if item.path == path:
            return item
    from ..nai_metadata import generation_settings

    settings = generation_settings(full.read_bytes()) or {}
    try:
        with Image.open(full) as image:
            width, height = image.size
    except OSError:
        return None
    return GalleryImage(
        key=key, source="generate", path=path,
        created_at=datetime.fromtimestamp(full.stat().st_mtime, timezone.utc).isoformat(),
        width=width, height=height, prompt=str(settings.get("prompt") or ""),
        seed=int(settings["seed"]) if isinstance(settings.get("seed"), (int, float)) else None,
    )


def keys_by_path() -> dict[str, str]:
    """ギャラリーの画像のパス → キー(キャラの生成した画像のページで、ギャラリーと同じキーを使うため)。"""
    return {item.path: item.key for item in _cached_gallery_images()}


def warm_gallery_cache() -> int:
    """
    起動したときに、利用者ごとのギャラリーの一覧を作り置きする(最初にギャラリーを開いたときに待たせないように。
    server.py の lifespan から裏で呼ぶ)。作った人数を返す。失敗した人は飛ばす(開いたときに作り直す)。
    """
    import logging

    from ..db import app_mode, as_user, get_system_connection, user_db_path

    if app_mode() != "multi":
        user_ids: list[int | None] = [None]
    else:
        conn = get_system_connection()
        try:
            user_ids = [row["id"] for row in conn.execute("SELECT id FROM users ORDER BY id")]
        finally:
            conn.close()
    warmed = 0
    for user_id in user_ids:
        try:
            with as_user(user_id):
                if user_id is not None and not user_db_path(user_id).is_file():
                    continue
                _cached_gallery_images()
                warmed += 1
        except Exception:  # noqa: BLE001 - 先読みの失敗で起動を止めない
            logging.getLogger(__name__).warning("ギャラリーの先読みに失敗しました(利用者 %s)", user_id, exc_info=True)
    return warmed


def _gallery_images(allow_stale: bool = False) -> list[GalleryImage]:
    """
    ギャラリーの全画像(ブックマーク・成人向けの印つき。呼ぶたびに新しい物を返すので、書き換えてよい)。
    allow_stale は一覧のページ用(_cached_gallery_images を参照)。
    """
    conn = get_connection()
    try:
        marks = list_bookmarks(conn, "image")
        adult_marks = list_adult_marks(conn, "image")
    finally:
        conn.close()
    items = []
    for base in _cached_gallery_images(allow_stale):
        manual = adult_marks.get(base.key)
        items.append(base.model_copy(update={
            "bookmarked": base.key in marks,
            "adult_manual": manual,
            "adult": manual if manual is not None else base.adult_auto,
        }))
    return items


def _existing_files_checker():
    """パス(プロジェクトからの相対)のファイルがあるかを、フォルダの一覧を読み置きして確かめる関数を返す。"""
    root = Path(os.fspath(_PROJECT_ROOT))
    listings: dict[str, set[str] | None] = {}

    def exists(path: str) -> bool:
        parent, _, name = path.replace("\\", "/").rpartition("/")
        if parent not in listings:
            try:
                listings[parent] = {e.name for e in os.scandir(root / parent) if e.is_file()}
            except (FileNotFoundError, NotADirectoryError):
                listings[parent] = set()
        # 見つからないときだけ、1枚で確かめ直す(大文字小文字の違い・「..」を含むパスなど)
        return name in listings[parent] or (root / path).is_file()

    return exists


def _build_gallery_images() -> list[GalleryImage]:
    conn = get_connection()
    try:
        history = list_generation_history(conn, limit=100000)
        panels = list_library_panels(conn)
        pages = list_library_pages(conn)
    finally:
        conn.close()
    _, story_adult = _story_adult()
    _file_exists = _existing_files_checker()

    items: list[GalleryImage] = []
    for row in history:
        width, height = _parse_size(row["size"])
        for path in row["image_paths"]:
            items.append(
                GalleryImage(
                    key=_history_key(row["id"], path),
                    source="generate",
                    path=path,
                    created_at=row["created_at"],
                    width=width,
                    height=height,
                    prompt=row["prompt"],
                    seed=row["seed"],
                    model=row["model"],
                    source_key=row.get("source_key"),
                )
            )
    for row in panels:
        items.append(
            GalleryImage(
                key=f"panel:{row['id']}",
                source="panel",
                path=row["image_path"],
                created_at=row["created_at"],
                width=row["width"],
                height=row["height"],
                prompt=row["draft_prompt_tags"] or "",
                seed=row["seed"],
                story_id=row["story_id"],
                story_title=row["story_title"],
                index=row["scene_index"],
                label=row["draft_title"],
            )
        )
    for row in pages:
        items.append(
            GalleryImage(
                key=f"illustration:{row['id']}",
                source="illustration",
                path=row["image_path"],
                created_at=row["created_at"],
                seed=row["seed"],
                story_id=row["story_id"],
                story_title=row["story_title"],
                index=row["page_index"],
            )
        )
    items.extend(_dataset_images())
    for item in items:
        # 漫画のコマ・挿絵は、そのコマのタグに出ていなくても物語が成人向けなら成人向けに寄せる
        item.adult_auto = (
            _tags_adult(item.prompt)
            or (item.story_id is not None and story_adult.get(item.story_id, False))
            # データセットの R18 フォルダ(generated_r18 / manual_r18)の画像
            or (item.source == "dataset" and item.path.rsplit("/", 2)[-2].endswith("_r18"))
        )
        item.adult = item.adult_auto
    items.extend(_video_images())
    # ファイルが消えているもの(手で消した等)は出さない。1枚ずつ確かめると約1万回のファイルの確認になるので、
    # 画像のあるフォルダごとに中身を1回読んで確かめる
    return [item for item in items if _file_exists(item.path)]


@router.get("/character-datasets")
def get_character_dataset_counts() -> dict[str, int]:
    """キャラごとの、キャラ別データセットの画像の枚数(キャラ一覧のページで使う)。キーはキャラID。"""
    counts: dict[str, int] = {}
    for item in _dataset_images():
        if item.character_id is not None:
            counts[str(item.character_id)] = counts.get(str(item.character_id), 0) + 1
    return counts


@router.get("/character-datasets/{character_id}", response_model=list[GalleryImage])
def get_character_dataset(character_id: int) -> list[GalleryImage]:
    """そのキャラのキャラ別データセットの画像(新しい順。成人向けの印はギャラリーと同じ)。"""
    items = [i for i in _gallery_images(allow_stale=True) if i.source == "dataset" and i.character_id == character_id]
    return sorted(items, key=lambda i: (i.created_at, i.key), reverse=True)


@router.get("/images", response_model=GalleryResponse)
def list_images(
    source: str | None = None,
    story_id: int | None = None,
    bookmarked: bool = False,
    rating: Rating = "all",
    q: str = "",
    sort: Literal["new", "old"] = "new",
    offset: int = 0,
    limit: int = 60,
) -> dict[str, Any]:
    """
    source はカンマ区切りで複数指定できる(generate,panel,illustration)。q はプロンプト・物語名・
    コマの題を空白区切りの AND で探す(大文字小文字は区別しない)。
    """
    items = _gallery_images(allow_stale=True)
    stale = not _is_current(_gallery_cache.get(_gallery_cache_key()))
    stories: dict[int, dict[str, Any]] = {}
    for item in sorted(items, key=lambda i: i.created_at, reverse=True):
        if item.story_id is not None and item.story_id not in stories:
            stories[item.story_id] = {"id": item.story_id, "title": item.story_title}

    if source:
        wanted = {s.strip() for s in source.split(",") if s.strip()}
        items = [i for i in items if i.source in wanted]
    if story_id is not None:
        items = [i for i in items if i.story_id == story_id]
    if bookmarked:
        items = [i for i in items if i.bookmarked]
    items = [i for i in items if _matches_rating(i.adult, rating)]
    for word in q.lower().split():
        items = [
            i
            for i in items
            if word in f"{i.prompt} {i.story_title or ''} {i.label or ''}".lower()
        ]
    # 同じ時刻のもの(1回の生成で複数枚)はキーの順に並べる
    items.sort(key=lambda i: (i.created_at, i.key), reverse=sort == "new")
    limit = max(1, min(limit, 500))
    # 次のページの縮小画像を先に作っておく(スクロールしたときに、作るのを待たずに出るように)
    _prefetch_thumbs([i.path for i in items[offset + limit : offset + 2 * limit]])
    return {
        "items": items[offset : offset + limit],
        "total": len(items),
        "stories": list(stories.values()),
        "stale": stale,
    }


class SimilarImage(BaseModel):
    image: GalleryImage
    score: float
    reasons: list[str]


@router.get("/images/item", response_model=GalleryImage)
def get_image(key: str) -> GalleryImage:
    """ギャラリーの画像1枚(範囲を描き直した画像や、その元の画像を開くときに使う)。"""
    item = next((i for i in _gallery_images() if i.key == key), None)
    if item is None:
        raise HTTPException(status_code=404, detail="画像が見つかりません。")
    return item


class ReferenceImage(BaseModel):
    """似た画像を作るときに引き継ぐ参照画像(パスはギャラリーの画像と同じく、利用者のフォルダからの相対パス)。"""

    image_path: str
    type: Literal["character", "style", "character&style"] = "character&style"
    fidelity: float = 1.0
    strength: float = 1.0
    label: str = ""


class I2iReference(BaseModel):
    image_path: str
    strength: float
    noise: float


class LinkedCharacter(BaseModel):
    """生成した画像を関連付けるキャラ(キャラの生成した画像のページから「似た画像を生成」したとき)。"""

    id: int
    name: str


class ImageReferences(BaseModel):
    i2i: I2iReference | None = None
    character_references: list[ReferenceImage] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
    character: LinkedCharacter | None = None


def _history_references(entry_id: int) -> ImageReferences:
    """画像生成・ワード選択で作った画像: 生成のときに使って一緒に保存した参照画像(i2i の元画像とキャラ参照)。"""
    conn = get_connection()
    try:
        entry = get_generation_entry(conn, entry_id)
    finally:
        conn.close()
    if entry is None:
        return ImageReferences()
    i2i = None
    if entry["i2i_image_path"] and (_PROJECT_ROOT / entry["i2i_image_path"]).is_file():
        i2i = I2iReference(
            image_path=entry["i2i_image_path"],
            strength=entry["i2i_strength"] if entry["i2i_strength"] is not None else 0.7,
            noise=entry["i2i_noise"] if entry["i2i_noise"] is not None else 0.0,
        )
    refs = [
        ReferenceImage(
            image_path=r["image_path"],
            type=r.get("type") or "character&style",
            fidelity=r.get("fidelity", 1.0),
            strength=r.get("strength", 1.0),
            label=f"キャラ参照 {i + 1}",
        )
        for i, r in enumerate(entry["character_references"])
        if r.get("image_path") and (_PROJECT_ROOT / r["image_path"]).is_file()
    ]
    return ImageReferences(i2i=i2i, character_references=refs)


def _embedded_references(path: Path) -> list[tuple[float, float]] | None:
    """
    画像に埋め込まれた NovelAI の設定にある、キャラ参照の (強さ, fidelity) の並び。参照を使っていなければ空、
    設定が読めなければ None。
    """
    try:
        with Image.open(path) as image:
            info = json.loads(image.info.get("Comment") or "")
    except (OSError, ValueError):
        return None
    strengths = info.get("director_reference_strengths") or []
    secondary = info.get("director_reference_secondary_strengths") or [0.0] * len(strengths)
    return [(float(s), round(1 - float(t), 2)) for s, t in zip(strengths, secondary)]


def _panel_references(panel_id: int) -> ImageReferences:
    """
    漫画のコマ: 描いたときに NovelAI へ送ったキャラ参照(コマに記録した、送ったとおりの画像の写しと強さ)。
    記録する前に描いたコマは、絵に埋め込まれた強さと、今のキャラシートの参照画像(送るときと同じ形に整える)で補う。
    埋め込みに参照が無ければ、参照を使わずに描いたコマなので空。
    """
    from ..novelai_image_v5 import CharacterReferenceInput, reference_image_b64
    from .manga_v2 import _BACK_VIEW_STRENGTH, is_back_view, record_references

    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM manga_panels WHERE id = ?", (panel_id,)).fetchone()
        scenes = list_story_scenes(conn, row["story_id"]) if row else []
    finally:
        conn.close()
    if row is None:
        return ImageReferences()
    recorded = panel_references(dict(row))
    if recorded is not None:
        return ImageReferences(
            character_references=[
                ReferenceImage(**r, label=f"キャラ参照 {i + 1}")
                for i, r in enumerate(recorded)
                if (_PROJECT_ROOT / r["image_path"]).is_file()
            ]
        )
    embedded = _embedded_references(_PROJECT_ROOT / row["image_path"])
    if embedded == []:
        return ImageReferences()
    scene = next((s for s in scenes if s["id"] == row["scene_id"]), None)
    if scene is None:
        return ImageReferences()
    # コマの生成(_scene_references)と同じ選び方: 参照画像のあるキャラを名前順に、後ろ姿のコマは後ろ姿の参照
    inputs: list[CharacterReferenceInput] = []
    names: list[str] = []
    for character in scene.get("characters") or []:
        path = character.get("reference_image_path")
        strength = 1.0
        if is_back_view(scene.get("draft_prompt_tags") or "", character.get("action_tags")):
            back = character.get("back_reference_image_path")
            if back and (_PROJECT_ROOT / back).is_file():
                path = back
            else:
                strength = _BACK_VIEW_STRENGTH
        if path and (_PROJECT_ROOT / path).is_file():
            inputs.append(CharacterReferenceInput(reference_image_b64((_PROJECT_ROOT / path).read_bytes()), strength))
            names.append(character.get("name") or "")
    notes = []
    if embedded is not None and len(embedded) == len(inputs):
        inputs = [
            CharacterReferenceInput(ref.image_b64, strength, fidelity) for ref, (strength, fidelity) in zip(inputs, embedded)
        ]
        notes.append(
            "このコマは参照画像を記録する前に描いたので、今のキャラシートの参照画像を入れました(強さは絵に残っていた値)。"
            "描いたあとに参照画像を差し替えていれば、同じ絵にはなりません"
        )
    elif inputs:
        notes.append(
            "このコマは参照画像を記録する前に描いたので、今のキャラシートの参照画像を既定の強さで入れました。同じ絵にはなりません"
        )
    refs = [
        ReferenceImage(**r, label=name) for r, name in zip(record_references(inputs, _PROJECT_ROOT), names)
    ]
    return ImageReferences(character_references=refs, notes=notes)


# キャラの生成した画像のページから「似た画像を生成」したときに足す、キャラシートの参照画像の強さ(漫画のコマと同じ)
_SHEET_REFERENCE_STRENGTH = 0.6


def _has_same_image(refs: ImageReferences, image: Path) -> bool:
    """引き継ぐキャラ参照に、同じ中身の画像がもう入っているか(生成履歴に保存した参照の写しは、名前が違っても中身が同じ)。"""
    digest = hashlib.sha256(image.read_bytes()).hexdigest()
    for ref in refs.character_references:
        path = _PROJECT_ROOT / ref.image_path
        if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == digest:
            return True
    return False


@router.get("/images/references", response_model=ImageReferences)
def image_references(key: str, character_id: int | None = None) -> ImageReferences:
    """
    ギャラリーの画像を作ったときの参照画像(「似た画像を生成」で画像生成ページへ引き継ぐ)。
    画像生成・ワード選択の画像は生成履歴に保存した i2i の元画像とキャラ参照、漫画のコマは登場キャラの参照画像。
    それ以外(挿絵ページ・データセット・file:<パス> の画像)は記録が無いので空。
    character_id(キャラの生成した画像のページから)を渡すと、そのキャラを返し(生成した画像をそのキャラに関連付ける)、
    キャラシートの参照画像がまだ入っていなければ足す。
    """
    kind, _, rest = key.partition(":")
    refs = ImageReferences()
    try:
        if kind == "history":
            refs = _history_references(int(rest.split(":", 1)[0]))
        elif kind == "panel":
            refs = _panel_references(int(rest))
    except ValueError:
        raise HTTPException(status_code=400, detail="画像のキーが正しくありません。") from None
    if character_id is None:
        return refs
    conn = get_connection()
    try:
        character = get_character(conn, character_id)
        # 漫画のコマなら、そのコマに出ているキャラ(描いたときの参照に、そのキャラの参照がもう入っている)
        in_panel = kind == "panel" and conn.execute(
            "SELECT 1 FROM manga_panels p JOIN scene_characters sc ON sc.scene_id = p.scene_id"
            " WHERE p.id = ? AND sc.character_id = ?",
            (int(rest), character_id),
        ).fetchone() is not None
    finally:
        conn.close()
    if character is None:
        raise HTTPException(status_code=404, detail="キャラが見つかりません。")
    refs.character = LinkedCharacter(id=character["id"], name=character["name"])
    sheet = character.get("reference_image_path")
    if sheet and (_PROJECT_ROOT / sheet).is_file() and not in_panel and not _has_same_image(refs, _PROJECT_ROOT / sheet) \
            and character["name"] not in {r.label for r in refs.character_references}:
        refs.character_references.append(ReferenceImage(
            image_path=sheet, type="character&style", fidelity=1.0, strength=_SHEET_REFERENCE_STRENGTH,
            label=character["name"],
        ))
        refs.notes.append(f"{character['name']}のキャラシートの参照画像を、キャラ参照に入れました(強さ {_SHEET_REFERENCE_STRENGTH})")
    return refs


@router.get("/images/similar", response_model=list[SimilarImage])
def similar_images(
    key: str, rating: Rating = "all", limit: int = 12
) -> list[dict[str, Any]]:
    """
    似ている画像(共通のタグ・登場人物、同じ物語、生成日時の近さから計算)。保存はせず毎回計算する。
    """
    items = _gallery_images()
    by_key = {item.key: item for item in items}
    if key not in by_key:
        raise HTTPException(status_code=404, detail="画像がありません。")
    conn = get_connection()
    try:
        panel_characters = list_panel_characters(conn)
    finally:
        conn.close()
    characters: dict[str, dict[int, str]] = {}
    for row in panel_characters:
        characters.setdefault(f"panel:{row['panel_id']}", {})[row["character_id"]] = (
            row["name"]
        )

    candidates = {
        item.key: Item(
            key=item.key,
            created_at=item.created_at,
            tags=normalize_tags(item.prompt),
            characters=characters.get(item.key, {}),
            story_id=item.story_id,
        )
        for item in items
    }
    idf = idf_weights(c.tags for c in candidates.values())
    others = [
        c
        for k, c in candidates.items()
        if k != key and _matches_rating(by_key[k].adult, rating)
    ]
    return [
        {"image": by_key[m.key], "score": m.score, "reasons": m.reasons}
        for m in rank(candidates[key], others, idf, max(1, min(limit, 40)))
    ]


class ImagesDownloadRequest(BaseModel):
    keys: list[str] = Field(min_length=1, max_length=2000)


@router.post("/images/download")
def download_images(req: ImagesDownloadRequest) -> Response:
    """選んだ画像を元のPNGのままzipにまとめる(NovelAIの生成情報も残る)。"""
    by_key = {item.key: item for item in _gallery_images()}
    chosen = [by_key[key] for key in dict.fromkeys(req.keys) if key in by_key]
    if not chosen:
        raise HTTPException(status_code=404, detail="画像が見つかりません。")
    buf = io.BytesIO()
    # PNG は既に圧縮されているので、zip では圧縮し直さない
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as archive:
        for item in chosen:
            name = item.key.replace(":", "_")
            archive.write(_PROJECT_ROOT / item.path, f"{item.source}/{name}.png")
    return Response(
        buf.getvalue(),
        media_type="application/zip",
        headers={
            "Content-Disposition": f'attachment; filename="gallery_{len(chosen)}images.zip"'
        },
    )


# ---- 本棚 ----


class Book(BaseModel):
    id: int
    title: str
    # 題の頭に付いていた出どころ(インポート/エディタ など)。無ければ None
    origin: str | None = None
    status: str
    created_at: str
    updated_at: str
    cover_path: str | None
    # 読める漫画の種類。v2=コマごとに生成して合成したページ、v1=V5でページごと生成した挿絵
    manga: Literal["v2", "v1"] | None
    page_count: int
    scene_count: int
    char_count: int
    bookmarked: bool = False
    adult: bool = False
    adult_auto: bool = False
    adult_manual: bool | None = None
    # シリーズの巻なら、そのシリーズと巻番号(単巻は None)
    series_id: int | None = None
    series_title: str | None = None
    volume_no: int | None = None
    # 作品(シリーズ、または単巻の物語)に付けた作者
    authors: list[dict[str, Any]] = []


def _v2_pages(final_image_path: str | None) -> list[str]:
    """
    漫画v2で最後に合成したページ。合成のたびに story{id}_page{n}_{token}.png と
    story{id}_final_{token}.png を書き出すので、完成画像と同じ token のページを集める。
    """
    if not final_image_path:
        return []
    match = re.fullmatch(
        r"outputs/manga/v2/story(\d+)_final_([0-9a-f]+)\.png", final_image_path
    )
    if not match:
        return []
    story_id, token = match.groups()
    found = []
    for path in (_OUTPUTS / "manga" / "v2").glob(f"story{story_id}_page*_{token}.png"):
        page = re.fullmatch(rf"story{story_id}_page(\d+)_{token}\.png", path.name)
        if page:
            found.append((int(page.group(1)), f"outputs/manga/v2/{path.name}"))
    return [p for _, p in sorted(found)]


def _book_pages(
    story: dict[str, Any], v1_pages: dict[int, list[str]]
) -> tuple[Literal["v2", "v1"] | None, list[str]]:
    pages = _v2_pages(story.get("final_image_path"))
    if pages:
        return "v2", pages
    pages = [p for p in v1_pages.get(story["id"], []) if (_PROJECT_ROOT / p).is_file()]
    return ("v1", pages) if pages else (None, [])


def _books() -> list[Book]:
    conn = get_connection()
    try:
        stories = list_library_stories(conn)
        v1_rows = list_library_pages(conn)
        marks = list_bookmarks(conn, "book")
        adult_marks = list_adult_marks(conn, "book")
        work_authors = list_work_authors(conn)
    finally:
        conn.close()
    adult_auto, _ = _story_adult()
    v1_pages: dict[int, list[str]] = {}
    for row in v1_rows:
        v1_pages.setdefault(row["story_id"], []).append(row["image_path"])

    books = []
    for story in stories:
        manga, pages = _book_pages(story, v1_pages)
        panel = story["first_panel_path"]
        cover = (
            pages[0]
            if pages
            else (panel if panel and (_PROJECT_ROOT / panel).is_file() else None)
        )
        chars = (
            story["scene_chars"]
            if story["scene_count"]
            else len(story["raw_text"] or "")
        )
        # 題の無い物語は前提文を題にする。取り込み時に付けた「[インポート] 」などの頭書きは分けておく
        raw_title = (story["title"] or story["premise"] or "").strip()
        origin = _ORIGIN_RE.match(raw_title)
        books.append(
            Book(
                id=story["id"],
                title=(origin.group(2).strip() if origin else raw_title)
                or f"物語{story['id']}",
                origin=origin.group(1) if origin else None,
                status=story["status"],
                created_at=story["created_at"],
                updated_at=story["updated_at"] or story["created_at"],
                cover_path=cover,
                manga=manga,
                page_count=len(pages),
                scene_count=story["scene_count"],
                char_count=chars,
                bookmarked=str(story["id"]) in marks,
                adult=adult_marks.get(
                    str(story["id"]), adult_auto.get(story["id"], False)
                ),
                adult_auto=adult_auto.get(story["id"], False),
                adult_manual=adult_marks.get(str(story["id"])),
                series_id=story["series_id"],
                series_title=story["series_title"],
                volume_no=story["volume_no"],
                authors=work_authors.get(
                    ("series", story["series_id"])
                    if story["series_id"] is not None
                    else ("story", story["id"]),
                    [],
                ),
            )
        )
    return books


@router.get("/books", response_model=list[Book])
def list_books(
    kind: Literal["all", "manga", "text"] = "all",
    bookmarked: bool = False,
    rating: Rating = "all",
    author_id: int | None = None,
    q: str = "",
    sort: Literal["updated", "created", "title"] = "updated",
) -> list[Book]:
    """kind=manga は読める漫画がある物語、text は漫画が無く本文だけの物語。"""
    books = [b for b in _books() if b.char_count > 0 or b.page_count > 0]
    if kind == "manga":
        books = [b for b in books if b.manga]
    elif kind == "text":
        books = [b for b in books if not b.manga]
    if bookmarked:
        books = [b for b in books if b.bookmarked]
    books = [b for b in books if _matches_rating(b.adult, rating)]
    if author_id is not None:
        books = [b for b in books if any(a["id"] == author_id for a in b.authors)]
    for word in q.lower().split():
        books = [b for b in books if word in b.title.lower()]
    if sort == "title":
        books.sort(key=lambda b: b.title)
    else:
        books.sort(
            key=lambda b: b.updated_at if sort == "updated" else b.created_at,
            reverse=True,
        )
    return books


class BookDetail(Book):
    pages: list[str]
    # pages と同じ順の、動くページ(うごイラを嵌め込んだページ)のアニメ WebP。動かないページは None
    animated: list[str | None] = []
    text: str


def _book_text(story: dict[str, Any]) -> str:
    if story["scenes"]:
        return "\n\n".join(
            f"{s.get('seed_cue') or ''}{s['novelai_text']}"
            if s.get("novelai_text")
            else s["draft_text"]
            for s in story["scenes"]
        ).strip()
    return (story.get("raw_text") or "").strip()


@router.get("/books/{story_id}", response_model=BookDetail)
def get_book(story_id: int) -> dict[str, Any]:
    book = next((b for b in _books() if b.id == story_id), None)
    conn = get_connection()
    try:
        story = get_story(conn, story_id)
        v1_rows = [r for r in list_library_pages(conn) if r["story_id"] == story_id]
    finally:
        conn.close()
    if book is None or story is None:
        raise HTTPException(status_code=404, detail="story not found")
    _, pages = _book_pages(story, {story_id: [r["image_path"] for r in v1_rows]})
    animated = [
        webp if p.endswith(".png") and (_PROJECT_ROOT / (webp := p[:-4] + ".webp")).is_file() else None
        for p in pages
    ]
    return {**book.model_dump(), "pages": pages, "animated": animated, "text": _book_text(story)}


@router.get("/books/{story_id}/download")
def download_book(
    story_id: int, format: Literal["pdf", "zip", "txt"] = "pdf"
) -> Response:
    """
    本棚からのダウンロード。漫画は合成済みのページをそのまま(PDF/zip)、txt は本文。
    作り直さないので、漫画v1の物語でも同じように落とせる。
    """
    detail = get_book(story_id)
    title = detail["title"]
    fallback = f"story{story_id}"
    if format == "txt":
        if not detail["text"]:
            raise HTTPException(status_code=404, detail="本文がありません。")
        body = f"{title}\n\n{detail['text']}\n".encode("utf-8")
        return Response(
            body,
            media_type="text/plain; charset=utf-8",
            headers={"Content-Disposition": _attachment(title, "txt", fallback)},
        )

    pages = detail["pages"]
    if not pages:
        raise HTTPException(status_code=404, detail="読める漫画のページがありません。")
    if format == "pdf":
        images = []
        for path in pages:
            with Image.open(_PROJECT_ROOT / path) as src:
                images.append(src.convert("RGB"))
        buf = io.BytesIO()
        images[0].save(
            buf,
            format="PDF",
            save_all=True,
            append_images=images[1:],
            resolution=_PDF_RESOLUTION,
        )
        return Response(
            buf.getvalue(),
            media_type="application/pdf",
            headers={"Content-Disposition": _attachment(title, "pdf", fallback)},
        )

    buf = io.BytesIO()
    width = max(2, len(str(len(pages))))
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as archive:
        for i, path in enumerate(pages):
            archive.write(_PROJECT_ROOT / path, f"page_{i + 1:0{width}d}.png")
    return Response(
        buf.getvalue(),
        media_type="application/zip",
        headers={"Content-Disposition": _attachment(title, "zip", fallback)},
    )


# ---- 削除 ----


def _remove_file(path: str | None) -> None:
    """配信フォルダ(生成履歴・漫画)の中のファイルだけを消す。無ければ何もしない。"""
    if not path:
        return
    full = (_PROJECT_ROOT / path).resolve()
    if _is_served(full) and full.is_file():
        full.unlink()


class ImagesDeleteRequest(BaseModel):
    keys: list[str] = Field(min_length=1, max_length=2000)


@router.post("/images/delete")
def delete_images(req: ImagesDeleteRequest) -> dict[str, int]:
    """
    ギャラリーで選んだ画像を消す(ごみ箱に入り、30日のあいだは元に戻せる)。生成履歴の画像は履歴から外し、漫画のコマ・
    挿絵はその行を消す。漫画のコマを消しても合成済みのページはそのまま残る(合成し直すとそのコマが空く)。
    """
    deleted: list[str] = []
    for key in dict.fromkeys(req.keys):
        kind, _, rest = key.partition(":")
        # どれもごみ箱に預ける(trash.py。30日のあいだは元に戻せる)
        if kind == "history":
            entry_id, _, filename = rest.partition(":")
            if entry_id.isdigit() and trash.history_image(int(entry_id), filename) is not None:
                deleted.append(key)
        elif kind == "dataset":
            # データセットの画像は学習用フォルダから外れる(キャプションも一緒に)
            full = (_OUTPUTS / rest).resolve()
            if _is_dataset_file(full) and full.is_file():
                trash.dataset_image(full)
                deleted.append(key)
        elif kind in ("panel", "illustration") and rest.isdigit():
            if trash.manga_row(kind, int(rest)) is not None:
                deleted.append(key)
    conn = get_connection()
    try:
        forget_library_items(conn, "image", deleted)
    finally:
        conn.close()
    return {"deleted": len(deleted)}


@router.get("/books/{story_id}/export")
def export_book(story_id: int) -> Response:
    """
    物語を ZIP に書き出す(work_transfer.py。本文・タグ・コマ・ページ・合成したページ・登場キャラのキャラシートと参照画像)。
    性的な場面に成人でないキャラがいるコマ・ページの画像は入れない(X-Skipped-Images ヘッダーにその数)。
    """
    from ..character_transfer import TransferError
    from ..work_transfer import export_zip

    conn = get_connection()
    try:
        data, title, skipped = export_zip(conn, story_id)
    except TransferError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    finally:
        conn.close()
    return Response(
        data, media_type="application/zip",
        headers={
            "Content-Disposition": _attachment(title, "zip", f"story{story_id}"),
            "X-Skipped-Images": str(skipped),
            "Access-Control-Expose-Headers": "Content-Disposition, X-Skipped-Images",
        },
    )


def _book_import_plan(manifest: dict[str, Any]) -> dict[str, Any]:
    conn = get_connection()
    try:
        library = {c["name"]: c for c in list_characters(conn)}
    finally:
        conn.close()
    story = manifest["story"]
    characters = []
    for index, c in enumerate(manifest["characters"]):
        name = str(c.get("name") or "").strip()
        current = library.get(name)
        characters.append({
            "index": index, "name": name, "exists": current is not None, "is_minor": bool(c.get("is_minor")),
            "action": "existing" if current is not None else "new", "new_name": name if current is None else f"{name}(取り込み)",
        })
    return {
        "title": str(story.get("title") or story.get("premise") or "").splitlines()[0][:60] if (story.get("title") or story.get("premise")) else "",
        "scenes": len(manifest["scenes"]),
        "panels": len(manifest["panels"]),
        "pages": len(manifest["pages"]),
        "characters": characters,
    }


@router.post("/books/import/preview")
async def preview_book_import(file: UploadFile) -> dict[str, Any]:
    """取り込む作品の中身(題名・シーン・コマの数・登場キャラと、同じ名前のキャラがあるか)。まだ何も変えない。"""
    from ..character_transfer import TransferError
    from ..work_transfer import read_zip

    try:
        manifest, _ = read_zip(await file.read())
    except TransferError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return _book_import_plan(manifest)


@router.post("/books/import")
async def import_book(
    file: UploadFile, choices: str = Form("[]"), token: str | None = Depends(guard_token)
) -> dict[str, Any]:
    """
    作品を新しい物語として取り込む。choices は登場キャラごとの扱い [{"index", "action": existing|new|rename, "name"}]。
    existing は同じ名前のキャラを使う(キャラシートは変えない)。new / rename はキャラシートの検査(未成年を示すタグがあると
    成人にできない など)を通して新しく入れる。
    """
    from ..character_transfer import TransferError, save_reference
    from ..work_transfer import import_work, read_zip
    from .story import _checked_sheet

    try:
        manifest, zf = read_zip(await file.read())
        picked = {c.get("index"): c for c in json.loads(choices)}
    except TransferError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except (json.JSONDecodeError, AttributeError):
        raise HTTPException(status_code=422, detail="choices が読めません。")
    conn = get_connection()
    try:
        library = {c["name"]: c for c in list_characters(conn)}
        # 先に全員の扱いを決めて検査する(途中で止まって半分だけ入らないように)
        plan: list[tuple[str, dict[str, Any], dict[str, Any] | None, dict[str, Any] | None]] = []
        names: set[str] = set()
        for index, c in enumerate(manifest["characters"]):
            name = str(c.get("name") or "").strip()[:100]
            choice = picked.get(index) or {"action": "existing" if name in library else "new"}
            action = choice.get("action")
            if action == "rename":
                name = str(choice.get("name") or "").strip()[:100]
            if not name:
                raise HTTPException(status_code=422, detail="名前の無いキャラがあります。")
            if action == "existing":
                if name not in library:
                    raise HTTPException(status_code=422, detail=f"「{name}」というキャラはありません。")
                plan.append((name, c, None, library[name]))
                continue
            if name in library or name in names:
                raise HTTPException(status_code=409, detail=f"「{name}」という名前のキャラは既にあります。別の名前にしてください。")
            names.add(name)
            sheet = {k: c.get(k) for k in ("appearance_tags", "body_tags", "trigger_word", "outfit_tags", "style_tags", "negative_tags", "seed")}
            sheet.update({"is_adult": bool(c.get("is_adult")), "is_minor": bool(c.get("is_minor"))})
            plan.append((name, c, _checked_sheet({"name": name}, sheet, token), None))
        character_ids = []
        for name, c, sheet, existing in plan:
            if existing is not None:
                character_ids.append(existing["id"])
                continue
            created = save_character(conn, name, str(sheet.get("appearance_tags") or ""), c.get("notes"))
            update_character_sheet(conn, created["id"], sheet)
            if c.get("reference"):
                try:
                    update_character_reference(conn, created["id"], save_reference(zf, c["reference"], created["id"]))
                except (TransferError, KeyError):
                    pass
            character_ids.append(created["id"])
        return import_work(conn, manifest, zf, character_ids)
    finally:
        conn.close()


@router.delete("/books/{story_id}", status_code=204)
def delete_book(story_id: int) -> None:
    """
    物語を消す(ごみ箱に入り、30日のあいだは元に戻せる)。シーン・コマ・挿絵の行と画像、合成したページも預ける。
    物語エディタの下書きは残る(物語との結び付きだけ外れる。戻すと結び付きも戻る)。
    """
    job = _jobs.get(story_id)
    if job is not None and job.status == "running":
        raise HTTPException(
            status_code=409,
            detail="この物語は処理中です。終わってから削除してください。",
        )
    # 合成したページ・完成画像(漫画v2は outputs/manga/v2、v1 の完成画像は outputs/manga)も預ける
    composed = [
        file
        for folder in (_OUTPUTS / "manga" / "v2", _OUTPUTS / "manga")
        for pattern in (f"story{story_id}_*.png", f"story{story_id}_*.webp")
        for file in folder.glob(pattern)
    ]
    if trash.book(story_id, composed) is None:
        raise HTTPException(status_code=404, detail="story not found")
