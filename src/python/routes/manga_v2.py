"""
漫画v2のAPI。シーンごとのコマ画像を NovelAI で生成し、テンプレートへの嵌め込みと
吹き出し(縦書きセリフ)をこちらで描いてページにする。

ジョブ(進捗のポーリング・キャンセル)は routes/story.py の仕組みをそのまま使うので、
進捗は GET /api/story/{story_id}/job で見る。
"""

from __future__ import annotations

import asyncio
import base64
import hashlib
import io
import json
import logging
import random
import re
import unicodedata
import zipfile
from dataclasses import replace
from pathlib import Path
from typing import Annotated, Any, Literal
from urllib.parse import quote
from uuid import uuid4

import httpx
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import FileResponse
from PIL import Image, ImageOps
from novelai import AsyncNovelAI

from ..client import get_client
from ..db import (
    panel_references,
    characters_by_scene,
    get_character,
    get_connection,
    get_manga_v2_compose_settings,
    get_manga_v2_omake,
    record_generation,
    get_manga_import,
    get_manga_v2_negatives,
    get_manga_v2_overrides,
    get_manga_v2_page_layouts,
    get_manga_v2_sfx_fonts,
    get_manga_v2_ugoira,
    set_manga_v2_negatives,
    get_story_growth,
    growth_choices,
    set_manga_panel_image,
    add_panel_candidate,
    adopt_panel_candidate,
    delete_panel_candidates,
    list_panel_candidates,
    set_scene_overlays,
    set_story_growth,
    set_manga_v2_ugoira,
    update_scene_negative,
    get_manga_v2_sfx_stamps,
    set_manga_v2_page_layouts,
    adult_stamp_sources,
    set_stamp_source_adult,
    delete_stamp,
    delete_stamp_source,
    get_stamp,
    get_story,
    list_stamp_sources,
    list_stamps,
    replace_stamp_source,
    update_stamp_label,
    list_adult_marks,
    list_manga_panels,
    list_characters,
    list_story_scenes,
    set_manga_v2_compose_settings,
    set_manga_v2_omake,
    set_manga_v2_overrides,
    set_manga_v2_sfx_fonts,
    set_manga_v2_sfx_stamps,
    update_character_reference,
    update_character_sheet,
    update_scene_dialogue,
    update_scene_narration,
    update_scene_sfx,
    update_story_final_image,
    upsert_manga_panel,
    delete_redraw_state,
    get_redraw_state,
    list_redraw_states,
    save_redraw_state,
)
from ..manga_v2.compose import (
    LetteringStyle,
    PanelContent,
    PagePlan,
    compose_page,
    compose_pages,
    compose_panel,
    concat_pages,
    page_png,
    plan_pages,
    slot_rects,
    split_dense_panels,
)
from ..manga_v2.animate import merge_timeline
from ..manga_v2.candidates import candidate_sheet
from ..manga_v2.fonts import CATALOG, CATALOG_BY_ID, LICENSE_NAME, download_font
from ..manga_v2.stamps import (
    STAMP_DIR,
    SheetSource,
    ZipStamp,
    fetch_pixiv_sheets,
    is_monochrome,
    is_stamp_sheet,
    pixiv_artwork_id,
    split_sheet,
    stamps_from_zip,
)
from ..manga_v2.layout import (
    PAGE_HEIGHT,
    PAGE_WIDTH,
    DEFAULT_GAPS,
    DEFAULT_STYLE,
    PANEL_SIZES,
    TEMPLATE_TREES,
    TEMPLATES,
    aspect_layouts,
    aspect_mismatch,
    layout_patterns,
    layout_size,
    needs_redraw,
    normalize_gaps,
    normalize_style,
    normalize_tree,
    panel_rects,
    panel_size_kind,
    tree_layout,
    tree_rects,
    unused_rect,
)
from ..manga_v2.lettering import DEFAULT_SFX_FONT_ID, available_fonts, draw_sfx, fit_sfx, resolve_font
from ..manga_v2.overlay import (
    OverlayPiece, blank_regions, draw_pieces, fit_aspect, mirror_quad, normalize_quad, photo_print, pick_blank, render_text,
)
from ..manga_v2.panel_shapes import trace_page
from ..manga_v2.prompt import build_panel_negative, build_panel_prompt, is_sexual
from ..content_guard import is_defined_adult
from ..manga_v2.speakers import CastMember, attribute_speakers, cast_members
from ..models import (
    MangaV2CatalogFont,
    MangaV2SfxFontRequest,
    MangaV2SfxStampRequest,
    MangaV2Stamp,
    MangaV2StampImportRequest,
    MangaV2StampLabelRequest,
    MangaV2StampSource,
    MangaV2StampSourceUpdate,
    MangaV2StampUploadRequest,
    MangaV2StampZipRequest,
    MangaV2CharacterReferenceRequest,
    MangaV2ReferenceCandidate,
    MangaV2ReferenceCandidatesRequest,
    MangaV2CheckRequest,
    MangaV2PanelAccuracyRequest,
    MangaV2PanelReportRequest,
    MangaV2FlowReviewRequest,
    MangaV2ComposeRequest,
    MangaV2OmakeRequest,
    MangaV2OmakeSelectRequest,
    MangaV2RedrawStatesRequest,
    PanelRedrawStateRequest,
    MangaV2MakeRequest,
    MangaV2NegativesRequest,
    MangaV2NegativesResponse,
    MangaV2GrowthRequest,
    MangaV2OverlaysRequest,
    MangaV2PageLayoutEditRequest,
    MangaV2PageLayoutsRequest,
    MangaV2ComposeResponse,
    MangaV2UgoiraLink,
    MangaV2DownloadRequest,
    MangaV2Font,
    MangaV2OverrideRequest,
    MangaV2ScaleRequest,
    MangaV2Panel,
    MangaV2PanelsRequest,
    MangaV2SceneDialogueRequest,
    MangaV2SceneNarrationRequest,
    MangaV2SceneSfxRequest,
    MangaV2SuggestSfxRequest,
    MangaV2Template,
    StoryJobResponse,
)
from .. import app_settings
from .. import style_sets
from ..character_sheet import (
    drop_face_tags,
    safe_negative,
    character_prompt_tags,
    characters_negative,
    characters_seed,
    join_tags,
    sheet_negative,
    sheet_prompt,
)
from ..lora_dataset import GenConfig, generate_one
from .. import minor_guard
from .. import ugoira
from ..framing_presets import HEADLESS_NEGATIVE, drop_letterbox_tags, is_headless
from ..script_lines import script_sfx
from ..novelai_image_v5 import (
    DIALOGUE_RE,
    CharacterReferenceInput,
    dialogue_text,
    generate_image_v5,
    reference_image_b64,
)
from .llm import stream_llm_text, strip_think_tags
from .story import _MANGA_DIR, _PROJECT_ROOT, _Job, _job_response, _start_job
from .. import vocabulary as vocab

ClientDep = Annotated[AsyncNovelAI, Depends(get_client)]

router = APIRouter(prefix="/api/manga-v2", tags=["manga-v2"])

_PANEL_DIR = _MANGA_DIR / "panels"
_REFERENCE_DIR = _MANGA_DIR / "refs"
# 参照画像の候補(選ばれなかったものも残る。選んだものは refs へ写す)
_CANDIDATE_DIR = _REFERENCE_DIR / "candidates"
# コマを描いたときに NovelAI へ送ったキャラ参照の写し(1024x1536 に整えたもの。中身のハッシュで名前を付けて使い回す)。
# 利用者のフォルダからの相対パス。
# キャラシートの参照画像をあとで差し替えても、ギャラリーから同じ絵を描き直せるように残す
_USED_REFERENCE_DIR = Path("outputs") / "manga" / "refs" / "used"


def save_used_reference(image_b64: str, root: Path) -> str:
    """送ったキャラ参照の画像を写し、root からの相対パスを返す(同じ画像は1つにまとめる)。"""
    data = base64.b64decode(image_b64)
    folder = root / _USED_REFERENCE_DIR
    path = folder / f"{hashlib.sha256(data).hexdigest()[:20]}.png"
    if not path.is_file():
        folder.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return path.relative_to(root).as_posix()


def record_references(refs: list[CharacterReferenceInput], root: Path | None = None) -> list[dict[str, Any]]:
    """
    送ったキャラ参照を写して、コマの行に入れる形(db.panel_references)にする。種類は送ったとおり character&style。
    root は利用者のフォルダ(省くと今の利用者)。
    """
    recorded = []
    for ref in refs:
        recorded.append(
            {
                "image_path": save_used_reference(ref.image_b64, root or _PROJECT_ROOT),
                "type": "character&style",
                "fidelity": round(ref.fidelity, 2),
                "strength": round(ref.strength, 2),
            }
        )
    return recorded
# 候補の構図。顔と服装が分かり、背景が絵柄を引っ張らないもの
# (既定は app_settings の reference.candidate_tags。開発管理者のページで変えられる)
# キャラ参照を使うコマの生成モデル。V5はキャラ参照に未対応(500が返る)。
_REFERENCE_MODEL = "nai-diffusion-4-5-full"
_PAGE_DIR = _MANGA_DIR / "v2"
# characterPrompts の上限(V4系と同じ)
_MAX_CHARACTERS = 4
# vary_seed のとき、シーンごとにシードをずらす間隔
_SEED_STEP = 37
# 候補の絵ごとのシードのずらし幅(シーンごとの _SEED_STEP と重ならない大きさ)
_CANDIDATE_SEED_STEP = 1009


def _require_template(template_id: str) -> None:
    if template_id not in TEMPLATES:
        raise HTTPException(status_code=400, detail=f"不明なテンプレートです: {template_id}")


# 本文中で効果音を明示する記法。《ガタッ》のように書くと描き文字になる。
_SFX_MARK_RE = re.compile(r"《([^》]+)》")
# 「」の中身がカタカナ(と長音・促音・記号)だけの短いものは、セリフではなく効果音とみなす。
# ひらがなの「あっ…！」等は声なので吹き出しのままにする。
_KATAKANA_SFX_RE = re.compile(r"[ァ-ヶー・…‥！？!?〜～　 ]{1,12}")
_HAS_KATAKANA_RE = re.compile(r"[ァ-ヶ]")


def _is_katakana_sfx(line: str) -> bool:
    return bool(_KATAKANA_SFX_RE.fullmatch(line)) and bool(_HAS_KATAKANA_RE.search(line))


# 地の文の中の「」(店名・書名・強調。例: 古書店「時雨堂」の店主)はセリフではない。
# セリフの「」は行頭か、文の切れ目の直後から始まる。台本の書き方(みお：「…」)のコロンの直後も。
_SPOKEN_PREFIX = set("\n。！？!?」』　 ：:")


def _is_spoken(text: str, start: int, end: int) -> bool:
    if start > 0 and text[start - 1] not in _SPOKEN_PREFIX:
        return False
    # 『』の直後に助詞が続くものは書名・作品名(『星の旅人』という本)。「」は「…」と言った、
    # のようにセリフでも助詞が続くので対象にしない。
    return not (text[start] == "『" and end < len(text) and text[end] in _TITLE_PARTICLES)


_TITLE_PARTICLES = set("のとをがはにもで")


_THOUGHT_LINE_RE = re.compile(r"^[ 　]*（([^）\n]{1,80})）[ 　]*$", re.MULTILINE)


def _scene_text(scene: dict[str, Any]) -> str:
    return scene["novelai_text"] or scene["draft_text"] or ""


def _spoken_spans(text: str) -> tuple[list[tuple[int, int, str]], list[str]]:
    """本文から (吹き出しにするセリフの (開始, 終了, 中身) の並び, 本文中の効果音) を取り出す。"""
    sfx: list[str] = [m.group(1).strip() for m in _SFX_MARK_RE.finditer(text) if m.group(1).strip()]
    # 台本の書き方の「名前：（効果音、…）」
    sfx += [w for w in script_sfx(text) if w not in sfx]
    spoken: list[tuple[int, int, str]] = []
    for match in DIALOGUE_RE.finditer(text):
        line = dialogue_text(match).strip()
        if not line or not _is_spoken(text, match.start(), match.end()):
            continue
        if _is_katakana_sfx(line):
            sfx.append(line)
        else:
            spoken.append((match.start(), match.end(), line))
    # 1行まるごと（…）の独白は心の声。括弧ごと渡すと雲形の吹き出しになる
    for match in _THOUGHT_LINE_RE.finditer(text):
        spoken.append((match.start(), match.end(), f"（{match.group(1).strip()}）"))
    return sorted(spoken), sfx


def _scene_speakers(scene: dict[str, Any]) -> tuple[list[int | None], list[CastMember]]:
    """
    セリフ(_lettering の並び)ごとの話し手のキャラIDと、シーンの登場キャラ。
    キャラが割り当てられていないシーンは話し手を推定しない(空の並び)。
    """
    cast = cast_members(scene.get("characters") or [])
    if not cast:
        return [], []
    if scene.get("dialogue") is not None:
        # 編集画面で決めたセリフは、決めた話し手を使う(シーンにいないキャラは話し手なし)
        ids = {member.id for member in cast}
        return [line.get("speaker_id") if line.get("speaker_id") in ids else None for line in _edited_lines(scene)], cast
    text = _scene_text(scene)
    return attribute_speakers(text, _spoken_spans(text)[0], cast), cast


def _offpanel_lines(scene: dict[str, Any]) -> list[tuple[int, str]]:
    """
    編集画面で決めたセリフのうち、話し手がそのコマの登場人物にいないもの(_lettering の並びの番号, セリフ)。
    話し手なし(null)のセリフは入れない。
    """
    if scene.get("dialogue") is None:
        return []
    present = {c["id"] for c in scene.get("characters") or []}
    return [
        (index, str(line["text"]).strip())
        for index, line in enumerate(_edited_lines(scene))
        if line.get("speaker_id") is not None and line["speaker_id"] not in present
    ]


def _named_line(names: dict[int, str], scene: dict[str, Any], index: int, text: str) -> str:
    """ナレーションにするセリフ: 名前「…」(心の声（…）はそのまま名前の後ろに付ける)。"""
    name = names.get(_edited_lines(scene)[index]["speaker_id"], "")
    return f"{name}{text}" if text.startswith(("（", "(")) else f"{name}「{text}」"


def _edited_lines(scene: dict[str, Any]) -> list[dict[str, Any]]:
    """編集画面で決めたセリフ(空の行は除く)。"""
    return [line for line in scene.get("dialogue") or [] if str(line.get("text") or "").strip()]


def _lettering(scene: dict[str, Any]) -> tuple[list[str], list[str]]:
    """
    シーンから (吹き出しにするセリフ, 描き文字にする効果音) を取り出す。
    効果音は本文中の《》・カタカナだけのセリフに、シーンに設定した効果音(手入力やAI提案)を足す。
    """
    spoken, sfx = _spoken_spans(_scene_text(scene))
    dialogue = [line for _, _, line in spoken]
    if scene.get("dialogue") is not None:
        # 編集画面で決めたセリフがあれば、本文の「」の代わりに使う(効果音は本文からも取る)
        dialogue = [str(line["text"]).strip() for line in _edited_lines(scene)]
    for extra in scene.get("sfx") or []:
        if extra.strip() and extra.strip() not in sfx:
            sfx.append(extra.strip())
    return dialogue, sfx


@router.get("/fonts", response_model=list[MangaV2Font])
async def get_fonts() -> list[dict[str, str]]:
    return [{"id": f.id, "label": f.label} for f in available_fonts()]


@router.get("/font-catalog", response_model=list[MangaV2CatalogFont])
async def get_font_catalog() -> list[dict[str, Any]]:
    return [
        {
            "id": f.id,
            "label": f.label,
            "mood": f.mood,
            "installed": f.installed,
            "license": LICENSE_NAME,
            "source_url": f.source_url,
        }
        for f in CATALOG
    ]


@router.post("/font-catalog/{font_id}/download", status_code=204)
async def post_font_download(font_id: str) -> None:
    font = CATALOG_BY_ID.get(font_id)
    if font is None:
        raise HTTPException(status_code=404, detail="一覧にないフォントです。")
    try:
        await download_font(font)
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"ダウンロードに失敗しました: {exc}")


@router.get("/font-preview")
def get_font_preview(font: str, text: str = "ドドド") -> Response:
    """効果音を指定フォントの描き文字で描いた見本(PNG、白地)。フォント選びの比較用。"""
    fonts = {f.id: f.path for f in available_fonts()}
    if font not in fonts:
        raise HTTPException(status_code=404, detail="そのフォントは使えません(未ダウンロード)。")
    layout = fit_sfx(text[:12], 640, 480)
    image = Image.new("RGB", (max(layout.width + 40, 120), layout.height + 40), (255, 255, 255))
    draw_sfx(image, (20, 20, 20 + layout.width, 20 + layout.height), layout, fonts[font])
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    return Response(content=buf.getvalue(), media_type="image/png", headers={"Cache-Control": "max-age=3600"})


# ---- 描き文字スタンプ ----


def _save_stamps(source: SheetSource, sheets: list[Image.Image]) -> int:
    """シートを切り分けて data/stamps/<source>/ に保存し、DBの取り込み元ごと入れ替える。"""
    target = STAMP_DIR / source.key
    if target.exists():
        for old in target.glob("*.png"):
            old.unlink()
    target.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, Any]] = []
    for sheet_index, sheet in enumerate(sheets):
        for index, stamp in enumerate(split_sheet(sheet)):
            name = f"s{sheet_index:02d}_{index:03d}.png"
            stamp.save(target / name)
            rows.append(
                {
                    "sheet": sheet_index,
                    "idx": index,
                    "image_path": f"data/stamps/{source.key}/{name}",
                    "width": stamp.width,
                    "height": stamp.height,
                }
            )
    conn = get_connection()
    try:
        replace_stamp_source(conn, source.key, source.title, source.author, source.url, rows, source.adult)
    finally:
        conn.close()
    return len(rows)


@router.post("/stamps/import", response_model=MangaV2StampSource)
async def import_stamps(req: MangaV2StampImportRequest) -> dict[str, Any]:
    """pixiv の素材作品を取り込む。透過の素材シートだけを1語ずつのスタンプに切り分ける。"""
    artwork_id = pixiv_artwork_id(req.url)
    if artwork_id is None:
        raise HTTPException(status_code=400, detail="pixiv の作品URL(https://www.pixiv.net/artworks/...)を指定してください。")
    try:
        source, sheets = await fetch_pixiv_sheets(artwork_id)
    except (httpx.HTTPError, ValueError, KeyError) as exc:
        raise HTTPException(status_code=502, detail=f"pixiv から取得できませんでした: {exc}")
    if not sheets:
        raise HTTPException(status_code=400, detail="透過の素材シートが見つかりませんでした。")
    await asyncio.to_thread(_save_stamps, source, sheets)
    return _stamp_source(source.key)


@router.post("/stamps/upload", response_model=MangaV2StampSource)
async def upload_stamps(req: MangaV2StampUploadRequest) -> dict[str, Any]:
    """手元の素材シート(透過PNG)を取り込む。"""
    data = req.image.split(",", 1)[1] if req.image.startswith("data:") else req.image
    try:
        sheet = Image.open(io.BytesIO(base64.b64decode(data)))
        sheet.load()
    except (ValueError, OSError):
        raise HTTPException(status_code=400, detail="画像を読み取れませんでした。")
    if not is_stamp_sheet(sheet):
        raise HTTPException(status_code=400, detail="背景が透過した素材シート(PNG)を指定してください。")
    source = SheetSource(key=f"upload-{uuid4().hex[:8]}", title=req.title, author=req.author, url=req.url)
    await asyncio.to_thread(_save_stamps, source, [sheet])
    return _stamp_source(source.key)


def _save_zip_stamps(source: SheetSource, stamps: list[ZipStamp]) -> int:
    """1語1ファイルの素材を保存する。sheet=デザイン番号、idx=色違いの番号、読みはファイル名から。"""
    target = STAMP_DIR / source.key
    target.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, Any]] = []
    for number, stamp in enumerate(stamps):
        name = f"z{number:04d}.png"
        stamp.image.save(target / name)
        rows.append(
            {
                "sheet": stamp.design,
                "idx": stamp.variant,
                "image_path": f"data/stamps/{source.key}/{name}",
                "width": stamp.image.width,
                "height": stamp.image.height,
                "label": stamp.label,
            }
        )
    conn = get_connection()
    try:
        replace_stamp_source(conn, source.key, source.title, source.author, source.url, rows, source.adult)
    finally:
        conn.close()
    return len(rows)


@router.post("/stamps/upload-zip", response_model=MangaV2StampSource)
async def upload_stamp_zip(req: MangaV2StampZipRequest) -> dict[str, Any]:
    """
    1語1ファイルの素材集(透過PNGのZIP)を取り込む。ファイル名の数字より前を読みにする
    (「くちゅ1_0007.png」→「くちゅ」)。同じ素材集を取り込み直すと入れ替わる。
    """
    data = req.zip.split(",", 1)[1] if req.zip.startswith("data:") else req.zip
    try:
        folder, stamps = await asyncio.to_thread(stamps_from_zip, base64.b64decode(data))
    except (ValueError, OSError, zipfile.BadZipFile):
        raise HTTPException(status_code=400, detail="ZIPを読み取れませんでした。")
    if not stamps:
        raise HTTPException(status_code=400, detail="ZIPにPNGの素材が見つかりませんでした。")
    title = req.title.strip() or folder or "ZIP素材"
    key = "zip-" + hashlib.sha1(title.encode("utf-8")).hexdigest()[:10]
    source = SheetSource(key=key, title=title, author=req.author, url=req.url, adult=req.adult)
    await asyncio.to_thread(_save_zip_stamps, source, stamps)
    return _stamp_source(source.key)


def _stamp_source(key: str) -> dict[str, Any]:
    conn = get_connection()
    try:
        return next(s for s in list_stamp_sources(conn) if s["key"] == key)
    finally:
        conn.close()


@router.get("/stamp-sources", response_model=list[MangaV2StampSource])
async def get_stamp_sources() -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        return list_stamp_sources(conn)
    finally:
        conn.close()


@router.put("/stamp-sources/{key}", status_code=204)
async def put_stamp_source(key: str, req: MangaV2StampSourceUpdate) -> None:
    """成人向けの素材かどうか。成人向けの素材は描き文字の自動選択で既定では使わない。"""
    conn = get_connection()
    try:
        set_stamp_source_adult(conn, key, req.adult)
    finally:
        conn.close()


@router.delete("/stamp-sources/{key}", status_code=204)
async def remove_stamp_source(key: str) -> None:
    conn = get_connection()
    try:
        delete_stamp_source(conn, key)
    finally:
        conn.close()
    target = STAMP_DIR / key
    if target.is_dir() and target.resolve().parent == STAMP_DIR.resolve():
        for file in target.glob("*.png"):
            file.unlink()
        target.rmdir()


@router.get("/stamps", response_model=list[MangaV2Stamp])
async def get_stamps(source: str | None = None) -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        return list_stamps(conn, source)
    finally:
        conn.close()


@router.get("/stamps/{stamp_id}/image")
async def get_stamp_image(stamp_id: int) -> FileResponse:
    conn = get_connection()
    try:
        stamp = get_stamp(conn, stamp_id)
    finally:
        conn.close()
    if stamp is None or not (_PROJECT_ROOT / stamp["image_path"]).is_file():
        raise HTTPException(status_code=404, detail="not found")
    return FileResponse(_PROJECT_ROOT / stamp["image_path"], media_type="image/png", headers={"Cache-Control": "max-age=86400"})


@router.put("/stamps/{stamp_id}", status_code=204)
async def put_stamp_label(stamp_id: int, req: MangaV2StampLabelRequest) -> None:
    conn = get_connection()
    try:
        update_stamp_label(conn, stamp_id, req.label.strip())
    finally:
        conn.close()


@router.delete("/stamps/{stamp_id}", status_code=204)
async def remove_stamp(stamp_id: int) -> None:
    """切り分けに失敗した塊(2語がくっついた等)を一覧から消す。"""
    conn = get_connection()
    try:
        stamp = get_stamp(conn, stamp_id)
        delete_stamp(conn, stamp_id)
    finally:
        conn.close()
    if stamp is not None:
        (_PROJECT_ROOT / stamp["image_path"]).unlink(missing_ok=True)


@router.get("/{story_id}/sfx-stamps")
async def get_sfx_stamps(story_id: int) -> dict[str, int]:
    conn = get_connection()
    try:
        return get_manga_v2_sfx_stamps(conn, story_id)
    finally:
        conn.close()


@router.put("/{story_id}/sfx-stamps", status_code=204)
async def put_sfx_stamp(story_id: int, req: MangaV2SfxStampRequest) -> None:
    conn = get_connection()
    try:
        stamps = get_manga_v2_sfx_stamps(conn, story_id)
        if req.stamp_id is None:
            stamps.pop(req.word, None)
        else:
            stamps[req.word] = req.stamp_id
        set_manga_v2_sfx_stamps(conn, story_id, stamps)
    finally:
        conn.close()


@router.get("/templates", response_model=list[MangaV2Template])
async def get_templates() -> list[dict[str, Any]]:
    return [{"id": t.id, "label": t.label, "panels": len(t.panels)} for t in TEMPLATES.values()]


@router.get("/layout-patterns")
async def get_layout_patterns(count: int) -> list[dict[str, Any]]:
    """コマ数 count のページのコマ割りの候補(分割の木と、本文領域に対する各コマの (x0, y0, x1, y1))。"""
    try:
        patterns = layout_patterns(count)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return [{**p, "rects": tree_rects(p["tree"])} for p in patterns]


@router.post("/characters/{character_id}/reference-candidates", response_model=list[MangaV2ReferenceCandidate])
async def generate_reference_candidates(
    character_id: int, req: MangaV2ReferenceCandidatesRequest, client: ClientDep
) -> list[dict[str, Any]]:
    """
    キャラシート(容姿・服装)だけで、参照画像の候補をシードを変えて数枚生成する。気に入った1枚を
    PUT .../reference の candidate_path と seed で登録すると、以後のコマはその見た目とシードに寄る。
    """
    conn = get_connection()
    try:
        character = get_character(conn, character_id)
    finally:
        conn.close()
    if character is None:
        raise HTTPException(status_code=404, detail="キャラが見つかりません。")
    if not character_prompt_tags(character):
        raise HTTPException(status_code=400, detail="キャラシートに容姿のタグがありません。")
    if req.view == "back":
        back = back_view_setup(character, req.back_reference_strength)
        if req.style == "illustration":
            return await make_illustration_candidates(client, back.character, req.count, model=req.model, back=back)
        return await make_reference_candidates(
            client.api_key, back.character, req.count, color=req.color, model=req.model, back=back
        )
    if req.style == "illustration":
        return await make_illustration_candidates(client, character, req.count, model=req.model)
    return await make_reference_candidates(client.api_key, character, req.count, color=req.color, model=req.model)


# 後ろ姿の候補で、振り向いて顔を見せないよう打ち消すタグ
_BACK_CANDIDATE_NEGATIVE = "looking back, looking at viewer, looking over shoulder, face, eyes, profile, from side, front view"


class BackViewSetup:
    """後ろ姿の候補の組み立て: 顔だけのタグを外したキャラ、構図のタグ、足すネガティブ、弱めた正面の参照。"""

    def __init__(self, character: dict[str, Any], tags: str, reference: CharacterReferenceInput | None) -> None:
        self.character = character
        self.tags = tags
        self.negative = _BACK_CANDIDATE_NEGATIVE
        self.reference = reference


def back_view_setup(character: dict[str, Any], strength: float) -> BackViewSetup:
    """キャラシートから後ろ姿の候補の組み立てを作る。正面の参照画像があれば strength に弱めて使う(0 で使わない)。"""
    front = character.get("reference_image_path")
    reference = None
    if strength > 0 and front and (_PROJECT_ROOT / front).is_file():
        reference = CharacterReferenceInput(
            image_b64=reference_image_b64((_PROJECT_ROOT / front).read_bytes()), strength=strength, fidelity=1.0
        )
    faceless = {**character, "appearance_tags": drop_face_tags(character.get("appearance_tags"))}
    return BackViewSetup(faceless, str(app_settings.get("reference.back_candidate_tags")), reference)


async def make_illustration_candidates(
    client: AsyncNovelAI,
    character: dict[str, Any],
    count: int,
    *,
    model: str | None = None,
    back: BackViewSetup | None = None,
) -> list[dict[str, Any]]:
    """
    漫画のコマ用ではなく、キャラ別データセットと同じ組み立て(SDK・キャラシートの画風・基本のネガティブ)で
    参照画像の候補を作る。画像生成ページやデータセットの絵に近い候補になる。全年齢の立ち絵にするのは同じ。
    back があれば後ろ姿の候補にする(顔だけのタグを外し、後ろ向きの構図と振り向きを打ち消すネガティブ)。
    """
    from novelai.types import CharacterReference

    layout = back.tags if back else app_settings.get("reference.candidate_tags")
    style = style_sets.for_character(character)
    prompt = join_tags(sheet_prompt(character), style.style_tags if style else None, layout)
    negative = sheet_negative(character, extra=join_tags(back.negative if back else None, style.negative_tags if style else None))
    refs: list[CharacterReference] = []
    if back and back.reference:
        refs.append(CharacterReference(
            image=base64.b64decode(back.reference.image_b64), type="character", fidelity=1.0,
            strength=back.reference.strength,
        ))
    if style:
        # 絵柄セット: 絵柄だけの参照を足す(タグだけでは同じ絵柄にならない)
        refs.append(CharacterReference(image=style.image, type="style", fidelity=style.fidelity, strength=style.strength))
    cfg = GenConfig(
        output_root=_CANDIDATE_DIR, model=model or _REFERENCE_MODEL, negative_prompt=negative, character_references=refs or None
    )
    _CANDIDATE_DIR.mkdir(parents=True, exist_ok=True)
    candidates: list[dict[str, Any]] = []
    for _ in range(count):
        seed = random.randrange(4294967296)
        image = await generate_one(client, prompt, (832, 1216), cfg, seed=seed)
        filename = f"char{character['id']}_{seed}_{uuid4().hex[:6]}.png"
        image.save(_CANDIDATE_DIR / filename, format="PNG")
        candidates.append({"path": f"outputs/manga/refs/candidates/{filename}", "seed": seed})
    return candidates


async def make_reference_candidates(
    api_key: str,
    character: dict[str, Any],
    count: int,
    *,
    color: bool = True,
    model: str | None = None,
    back: BackViewSetup | None = None,
) -> list[dict[str, Any]]:
    """
    キャラシートから参照画像の候補を count 枚生成して保存し、{path, seed} の並びを返す。
    参照画像は全年齢の立ち絵にする(露出のある候補が混じらないよう、ネガティブで打ち消す)。
    back があれば後ろ姿の候補にする(正面の参照は弱めて使う)。
    """
    tags = character_prompt_tags(character)
    layout = back.tags if back else app_settings.get("reference.candidate_tags")
    style = style_sets.for_character(character)
    refs: list[CharacterReferenceInput] = [back.reference] if back and back.reference else []
    if style:
        # 絵柄セット: 絵柄だけの参照と絵柄タグを足す
        tags = join_tags(tags, style.style_tags)
        refs.append(CharacterReferenceInput(
            image_b64=reference_image_b64(style.image), strength=style.strength, fidelity=style.fidelity, type="style",
        ))
    _CANDIDATE_DIR.mkdir(parents=True, exist_ok=True)
    candidates: list[dict[str, Any]] = []
    for _ in range(count):
        seed = random.randrange(4294967296)
        image = await generate_image_v5(
            api_key,
            build_panel_prompt(layout, color=color, complexity=None),
            join_tags(
                build_panel_negative(None, color=color), safe_negative(), character.get("negative_tags"),
                back.negative if back else None, style.negative_tags if style else None,
            ),
            model=model or _REFERENCE_MODEL,
            width=832,
            height=1216,
            seed=seed,
            character_tags=[tags],
            character_reference=refs[0] if len(refs) == 1 else (refs or None),
        )
        filename = f"char{character['id']}_{seed}_{uuid4().hex[:6]}.png"
        (_CANDIDATE_DIR / filename).write_bytes(image)
        candidates.append({"path": f"outputs/manga/refs/candidates/{filename}", "seed": seed})
    return candidates


def register_reference(character_id: int, image_bytes: bytes, seed: int | None = None, view: str = "front") -> str:
    """
    画像をキャラの参照画像として保存・登録する(seed があれば基準シードにも)。保存先のパスを返す。
    view が back なら後ろ姿のコマ用の参照にする(基準シードは変えない)。
    """
    _REFERENCE_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"char{character_id}_{'back_' if view == 'back' else ''}{uuid4().hex[:8]}.png"
    (_REFERENCE_DIR / filename).write_bytes(image_bytes)
    path = f"outputs/manga/refs/{filename}"
    conn = get_connection()
    try:
        update_character_reference(conn, character_id, path, view)
        if seed is not None and view != "back":
            update_character_sheet(conn, character_id, {"seed": seed})
    finally:
        conn.close()
    return path


def _candidate_bytes(path: str) -> bytes:
    """候補の画像を読む。候補の置き場所の外は読まない。"""
    file = (_PROJECT_ROOT / path).resolve()
    if not file.is_relative_to(_CANDIDATE_DIR.resolve()) or not file.is_file():
        raise HTTPException(status_code=404, detail="その候補の画像が見つかりません。")
    return file.read_bytes()


@router.put("/characters/{character_id}/reference", status_code=204)
async def put_character_reference(character_id: int, req: MangaV2CharacterReferenceRequest) -> None:
    """キャラ参照の画像を登録する。アップロード画像・生成済みのコマの絵・参照の候補のどれかを使う。"""
    if req.candidate_path:
        image_bytes = _candidate_bytes(req.candidate_path)
    elif req.image:
        data = req.image.split(",", 1)[1] if req.image.startswith("data:") else req.image
        try:
            image_bytes = base64.b64decode(data)
        except ValueError:
            raise HTTPException(status_code=400, detail="画像を読み取れませんでした。")
    elif req.scene_id is not None:
        conn = get_connection()
        try:
            row = conn.execute("SELECT image_path FROM manga_panels WHERE scene_id = ?", (req.scene_id,)).fetchone()
        finally:
            conn.close()
        if row is None:
            raise HTTPException(status_code=404, detail="そのシーンにはまだコマの絵がありません。")
        image_bytes = (_PROJECT_ROOT / row["image_path"]).read_bytes()
    else:
        raise HTTPException(status_code=400, detail="image・scene_id・candidate_path のどれかを指定してください。")

    register_reference(character_id, image_bytes, req.seed, req.view)


@router.delete("/characters/{character_id}/reference", status_code=204)
async def delete_character_reference(character_id: int, view: Literal["front", "back"] = "front") -> None:
    conn = get_connection()
    try:
        update_character_reference(conn, character_id, None, view)
    finally:
        conn.close()


@router.put("/scenes/{scene_id}/sfx", status_code=204)
async def put_scene_sfx(scene_id: int, req: MangaV2SceneSfxRequest) -> None:
    sfx = None if req.sfx is None else [t.strip() for t in req.sfx if t.strip()]
    conn = get_connection()
    try:
        update_scene_sfx(conn, scene_id, sfx)
    finally:
        conn.close()


# ---- 効果音のAI提案 ----

# 1回に渡すシーン数と、1シーンあたりに送る本文の長さ。story.py のタグ付けと同じく、
# ローカルLLMのコンテキスト長(4096)に収まるよう絞っている。
_SFX_BATCH_SIZE = 8
_SFX_TEXT_CHARS = 200
_SFX_MAX_TOKENS = 512
_SFX_MAX_ATTEMPTS = 2
_SFX_PER_SCENE = 2
# 提案として受け付ける形(カナ・長音・促音・記号のみ、短いもの)
_SFX_ACCEPT_RE = re.compile(r"[ァ-ヶぁ-んー・…‥！？!?〜～]{1,10}")
# 擬音語らしい形。小さいモデル(qwen2.5:7b)は「ドア」のような普通の名詞や意味のない
# カナ列も返すので、促音・長音・三点リーダを含む/「ン」で終わる/繰り返す、のどれかを満たす
# ものだけ採用する(実機で「ドア」「ミソス」が返り、この条件で両方落ちる)。
_ONOMATOPOEIA_RE = re.compile(r".*[ッっーｰ…‥〜～].*|.*[ンん][！!…]*|.*(..?.?)\1.*")


def _sfx_json_schema(n_scenes: int) -> dict[str, Any]:
    return {
        "type": "object",
        "properties": {
            "scenes": {
                "type": "array",
                "minItems": n_scenes,
                "maxItems": n_scenes,
                "items": {
                    "type": "object",
                    "properties": {"sfx": {"type": "array", "items": {"type": "string"}, "maxItems": _SFX_PER_SCENE}},
                    "required": ["sfx"],
                },
            }
        },
        "required": ["scenes"],
    }


def _sfx_system_prompt(n_scenes: int) -> str:
    return (
        "あなたは日本の漫画の効果音(描き文字)を考えるアシスタントです。\n"
        "物語を場面ごとに分けた本文が渡されます。各場面のコマに描き文字として入れる"
        "擬音語・擬態語をJSON形式で返してください。\n\n"
        f"- scenes配列にちょうど{n_scenes}個の要素を、渡された場面の順番通りに含める\n"
        f"- sfx: その場面の効果音を0〜{_SFX_PER_SCENE}個。カタカナ(長音・促音・「…」「！」可)で10文字以内\n"
        "- 音や動き・空気感がはっきりある場面にだけ付ける。静かで何も起きない場面は空配列にする\n"
        "- 音そのもの・様子そのものを表す擬音語/擬態語だけ。物の名前(名詞)、セリフ、説明文、"
        "登場人物の名前は書かない\n"
        "  良い例: ガタッ, ドキッ, ザァァ…, シーン, ゴゴゴ, バタン！, ニャー, ザワザワ, ヒュウウ, コツコツ\n"
        "  悪い例: ドア, ネコ, ドアが開く, 驚いた, 「こんにちは」"
    )


def _format_scenes_for_sfx(texts: list[str]) -> str:
    return "\n\n".join(f"場面{i}:\n{t[:_SFX_TEXT_CHARS]}" for i, t in enumerate(texts, start=1))


def _parse_sfx(text: str, n_scenes: int) -> list[list[str]] | None:
    try:
        scenes = json.loads(text).get("scenes")
    except (json.JSONDecodeError, AttributeError):
        return None
    if not isinstance(scenes, list) or not scenes:
        return None
    result: list[list[str]] = []
    for scene in scenes[:n_scenes]:
        items = scene.get("sfx") if isinstance(scene, dict) else None
        cleaned: list[str] = []
        for item in items if isinstance(items, list) else []:
            word = str(item).strip().strip("「」『』\"'")
            if _SFX_ACCEPT_RE.fullmatch(word) and _ONOMATOPOEIA_RE.fullmatch(word) and word not in cleaned:
                cleaned.append(word)
        result.append(cleaned[:_SFX_PER_SCENE])
    return result


async def _suggest_sfx_batch(texts: list[str]) -> list[list[str]] | None:
    for _ in range(_SFX_MAX_ATTEMPTS):
        parts: list[str] = []
        async for delta in stream_llm_text(
            [
                {"role": "system", "content": _sfx_system_prompt(len(texts))},
                {"role": "user", "content": _format_scenes_for_sfx(texts)},
            ],
            max_tokens=_SFX_MAX_TOKENS,
            json_schema=_sfx_json_schema(len(texts)),
        ):
            parts.append(delta)
        parsed = _parse_sfx(strip_think_tags("".join(parts)), len(texts))
        if parsed is not None:
            return parsed
    return None


@router.post("/{story_id}/suggest-sfx", response_model=StoryJobResponse)
async def suggest_sfx(story_id: int, req: MangaV2SuggestSfxRequest) -> dict[str, Any]:
    """ローカルLLMにシーンごとの効果音を提案させ、シーンに保存する(バックグラウンドジョブ)。"""
    conn = get_connection()
    try:
        scenes = list_story_scenes(conn, story_id)
    finally:
        conn.close()
    if not scenes:
        raise HTTPException(status_code=404, detail="先にシーン分割を実行してください。")
    targets = [
        s
        for s in scenes
        if s["scene_index"] >= req.scene_from
        and (req.scene_to is None or s["scene_index"] <= req.scene_to)
        and (req.overwrite or s["sfx"] is None)
    ]
    if not targets:
        raise HTTPException(status_code=400, detail="対象のシーンがありません(範囲内は効果音を設定済みです)。")

    async def runner(job: _Job) -> None:
        batches = [targets[i : i + _SFX_BATCH_SIZE] for i in range(0, len(targets), _SFX_BATCH_SIZE)]
        job.total = len(batches)
        added = 0
        for index, batch in enumerate(batches, start=1):
            job.message = f"効果音を考えています {index}/{len(batches)}"
            suggestions = await _suggest_sfx_batch([s["novelai_text"] or s["draft_text"] for s in batch])
            if suggestions:
                conn = get_connection()
                try:
                    for scene, sfx in zip(batch, suggestions):
                        update_scene_sfx(conn, scene["id"], sfx)
                        added += len(sfx)
                finally:
                    conn.close()
            job.progress = index
        job.message = f"{len(targets)}シーンに効果音を{added}個提案しました"

    return _job_response(_start_job(story_id, "sfx", runner))


def _scene_panel_image(scene_id: int) -> Path:
    """シーンのコマの絵のファイル。まだ無ければ 404。"""
    conn = get_connection()
    try:
        row = conn.execute("SELECT image_path FROM manga_panels WHERE scene_id = ?", (scene_id,)).fetchone()
    finally:
        conn.close()
    path = _PROJECT_ROOT / row["image_path"] if row else None
    if path is None or not path.is_file():
        raise HTTPException(status_code=404, detail="このシーンにはまだコマの絵がありません。")
    return path


def _cutout_preview(image_path: Path, mask: Image.Image) -> str:
    """背景を消した絵(透明な PNG)を残し、その場所(画面で見せる)を返す。"""
    with Image.open(image_path) as source:
        picture = source.convert("RGBA")
    picture.putalpha(mask.resize(picture.size, Image.Resampling.LANCZOS))
    preview = image_path.with_name(f"{image_path.stem}.cutout-preview.png")
    picture.save(preview)
    return preview.relative_to(_PROJECT_ROOT).as_posix()


@router.post("/scenes/{scene_id}/cutout")
async def make_cutout(scene_id: int) -> dict[str, Any]:
    """シーンのコマの絵の背景を消す形(マスク)を、この PC で作る(無料)。合成のときにも無ければ作る。"""
    from ..manga_v2 import cutout

    image_path = _scene_panel_image(scene_id)
    mask = await asyncio.to_thread(cutout.local_mask, image_path)
    return {"method": "local", "preview_path": await asyncio.to_thread(_cutout_preview, image_path, mask)}


@router.post("/scenes/{scene_id}/cutout/novelai")
async def make_novelai_cutout(scene_id: int, client: ClientDep) -> dict[str, Any]:
    """
    NovelAI の背景の削除(ディレクターツール)で背景を消す形を作る。Anlas を使い、Opus でも無料にならない。
    合成では、これがあれば この PC で作ったものより優先する。
    """
    from ..manga_v2 import cutout

    image_path = _scene_panel_image(scene_id)
    try:
        images = await client.tools.remove_background(image_path.read_bytes())
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"NovelAI で背景を消せませんでした: {exc}")
    with Image.open(image_path) as source:
        size = source.size
    try:
        mask = cutout.mask_from_novelai(images, size)
    except ValueError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    cutout.save_mask(image_path, "novelai", mask)
    return {"method": "novelai", "preview_path": await asyncio.to_thread(_cutout_preview, image_path, mask)}


@router.get("/scenes/{scene_id}/cutout")
async def get_cutout(scene_id: int) -> dict[str, Any]:
    """そのシーンのコマの絵に、どの方法の切り抜きがあるか(NovelAI のものがあれば合成ではそちらを使う)。"""
    from ..manga_v2 import cutout

    image_path = _scene_panel_image(scene_id)
    made = [m for m in cutout.METHODS if cutout.mask_path(image_path, m).is_file()]
    preview = image_path.with_name(f"{image_path.stem}.cutout-preview.png")
    with Image.open(image_path) as source:
        width, height = source.size
    return {
        "methods": made,
        "preview_path": preview.relative_to(_PROJECT_ROOT).as_posix() if preview.is_file() else None,
        "width": width,
        "height": height,
        "upscaled": cutout.upscaled_path(image_path).is_file(),
    }


@router.post("/scenes/{scene_id}/upscale")
async def upscale_scene_panel(scene_id: int) -> dict[str, Any]:
    """
    シーンのコマの絵を AI で2倍に拡大して残す(この PC。無料、1枚40秒ほど)。背景を消したコマを合成するときに使う
    (大きく貼っても輪郭がくっきりする)。
    """
    from ..manga_v2 import cutout

    image_path = _scene_panel_image(scene_id)
    path = await asyncio.to_thread(cutout.make_upscaled, image_path)
    return {"upscaled_path": path.relative_to(_PROJECT_ROOT).as_posix()}


@router.delete("/scenes/{scene_id}/upscale", status_code=204)
async def delete_scene_upscale(scene_id: int) -> None:
    """AI で拡大した絵をやめる(合成では元の絵を使う)。"""
    from ..manga_v2 import cutout

    cutout.upscaled_path(_scene_panel_image(scene_id)).unlink(missing_ok=True)


@router.delete("/scenes/{scene_id}/cutout", status_code=204)
async def delete_novelai_cutout(scene_id: int) -> None:
    """NovelAI で作った切り抜きをやめる(この PC で作る切り抜きに戻す)。"""
    from ..manga_v2 import cutout

    image_path = _scene_panel_image(scene_id)
    cutout.mask_path(image_path, "novelai").unlink(missing_ok=True)
    image_path.with_name(f"{image_path.stem}.cutout-preview.png").unlink(missing_ok=True)


@router.put("/scenes/{scene_id}/dialogue", status_code=204)
async def put_scene_dialogue(scene_id: int, req: MangaV2SceneDialogueRequest) -> None:
    """
    シーンの吹き出しのセリフを決める([] で全部消す、null で本文の「」に戻す)。話し手は、いるキャラなら
    シーンにいなくても残す(合成でナレーションになる)。いないキャラなら話し手なしにする。
    """
    conn = get_connection()
    try:
        _scene_and_story(conn, scene_id)
        lines = None
        if req.dialogue is not None:
            lines = [
                {
                    "text": line.text.strip(),
                    "speaker_id": line.speaker_id
                    if line.speaker_id is not None and get_character(conn, line.speaker_id) is not None
                    else None,
                }
                for line in req.dialogue
                if line.text.strip()
            ]
        update_scene_dialogue(conn, scene_id, lines)
    finally:
        conn.close()


@router.put("/scenes/{scene_id}/narration", status_code=204)
async def put_scene_narration(scene_id: int, req: MangaV2SceneNarrationRequest) -> None:
    conn = get_connection()
    try:
        update_scene_narration(conn, scene_id, None if req.narration is None else req.narration.strip())
    finally:
        conn.close()


# ---- ナレーションのAI作成 ----

_NARRATION_TEXT_CHARS = 300
_NARRATION_MAX_CHARS = 40
_NARRATION_BATCH_SIZE = 6
_NARRATION_MAX_TOKENS = 768


def _narration_source(scene: dict[str, Any]) -> str:
    """セリフ(「」『』)と《効果音》を除いた地の文。"""
    text = scene["novelai_text"] or scene["draft_text"] or ""
    text = _SFX_MARK_RE.sub("", DIALOGUE_RE.sub("", text))
    return re.sub(r"\s+", " ", text).strip()


def _narration_json_schema(n_scenes: int) -> dict[str, Any]:
    return {
        "type": "object",
        "properties": {
            "scenes": {
                "type": "array",
                "minItems": n_scenes,
                "maxItems": n_scenes,
                "items": {
                    "type": "object",
                    "properties": {"narration": {"type": "string"}},
                    "required": ["narration"],
                },
            }
        },
        "required": ["scenes"],
    }


def _narration_system_prompt(n_scenes: int) -> str:
    return (
        "あなたは小説を漫画にするときの、ナレーション(コマの隅に入る四角い枠の文)を書くアシスタントです。\n"
        "場面ごとの地の文(セリフは除いてあります)が渡されます。各場面のナレーションをJSON形式で返してください。\n\n"
        f"- scenes配列にちょうど{n_scenes}個の要素を、渡された場面の順番通りに含める\n"
        f"- narration: 日本語で1〜2文、{_NARRATION_MAX_CHARS}文字以内。時間・場所・状況や心情を短く\n"
        "- 地の文に書かれていないことは足さない。絵を見ればわかる細かい描写は省く\n"
        "- 地の文がほとんど無い場面や、ナレーションが要らない場面は空文字にする\n"
        "  良い例: その日、私は廃校を訪れた。 / 夕暮れの庭に、見知らぬ少女が立っていた。"
    )


def _parse_narration(text: str, n_scenes: int) -> list[str] | None:
    try:
        scenes = json.loads(text).get("scenes")
    except (json.JSONDecodeError, AttributeError):
        return None
    if not isinstance(scenes, list) or not scenes:
        return None
    result: list[str] = []
    for scene in scenes[:n_scenes]:
        value = scene.get("narration") if isinstance(scene, dict) else ""
        narration = str(value or "").strip().strip("「」『』\"")
        # 長すぎるものは文の切れ目で詰める(枠に収まらないため)
        if len(narration) > _NARRATION_MAX_CHARS * 2:
            narration = narration[: _NARRATION_MAX_CHARS * 2].rsplit("。", 1)[0] + "。"
        result.append(narration)
    return result


async def _suggest_narration_batch(texts: list[str]) -> list[str] | None:
    for _ in range(_SFX_MAX_ATTEMPTS):
        parts: list[str] = []
        async for delta in stream_llm_text(
            [
                {"role": "system", "content": _narration_system_prompt(len(texts))},
                {
                    "role": "user",
                    "content": "\n\n".join(
                        f"場面{i}:\n{t[:_NARRATION_TEXT_CHARS] or '(地の文なし)'}" for i, t in enumerate(texts, 1)
                    ),
                },
            ],
            max_tokens=_NARRATION_MAX_TOKENS,
            json_schema=_narration_json_schema(len(texts)),
        ):
            parts.append(delta)
        parsed = _parse_narration(strip_think_tags("".join(parts)), len(texts))
        if parsed is not None:
            return parsed
    return None


@router.post("/{story_id}/suggest-narration", response_model=StoryJobResponse)
async def suggest_narration(story_id: int, req: MangaV2SuggestSfxRequest) -> dict[str, Any]:
    """ローカルLLMに地の文からナレーションを作らせ、シーンに保存する(バックグラウンドジョブ)。"""
    conn = get_connection()
    try:
        scenes = list_story_scenes(conn, story_id)
    finally:
        conn.close()
    if not scenes:
        raise HTTPException(status_code=404, detail="先にシーン分割を実行してください。")
    targets = [
        s
        for s in scenes
        if s["scene_index"] >= req.scene_from
        and (req.scene_to is None or s["scene_index"] <= req.scene_to)
        and (req.overwrite or s["narration"] is None)
    ]
    if not targets:
        raise HTTPException(status_code=400, detail="対象のシーンがありません(範囲内はナレーションを設定済みです)。")

    async def runner(job: _Job) -> None:
        batches = [targets[i : i + _NARRATION_BATCH_SIZE] for i in range(0, len(targets), _NARRATION_BATCH_SIZE)]
        job.total = len(batches)
        written = 0
        for index, batch in enumerate(batches, start=1):
            job.message = f"ナレーションを書いています {index}/{len(batches)}"
            results = await _suggest_narration_batch([_narration_source(s) for s in batch])
            if results:
                conn = get_connection()
                try:
                    for scene, narration in zip(batch, results):
                        update_scene_narration(conn, scene["id"], narration)
                        written += bool(narration)
                finally:
                    conn.close()
            job.progress = index
        job.message = f"{len(targets)}シーン中{written}シーンにナレーションを付けました"

    return _job_response(_start_job(story_id, "narration", runner))


@router.get("/{story_id}/panels", response_model=list[MangaV2Panel])
async def get_panels(story_id: int) -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        return list_manga_panels(conn, story_id)
    finally:
        conn.close()


@router.get("/{story_id}/speakers")
async def get_speakers(story_id: int) -> list[dict[str, Any]]:
    """
    シーンごとの吹き出しのセリフと、合成で使う話し手の判定結果。台本の確認用。
    speaker_id が null のセリフは、しっぽを一番近い顔へ向ける(話し手が分からない)。
    offpanel のセリフは、話し手がコマにいないので、合成でナレーション(名前「…」)にする。
    """
    conn = get_connection()
    try:
        scenes = list_story_scenes(conn, story_id)
        everyone = {c["id"]: c["name"] for c in list_characters(conn)}
    finally:
        conn.close()
    if not scenes:
        raise HTTPException(status_code=404, detail="story not found")
    result: list[dict[str, Any]] = []
    for scene in scenes:
        lines = _lettering(scene)[0]
        speakers, _ = _scene_speakers(scene)
        names = {c["id"]: c["name"] for c in scene.get("characters") or []}
        offpanel = dict(_offpanel_lines(scene))
        edited = _edited_lines(scene) if offpanel else []
        entries = []
        for index, (line, speaker) in enumerate(zip(lines, speakers or [None] * len(lines))):
            if index in offpanel:
                absent = edited[index]["speaker_id"]
                entries.append({"text": line, "speaker_id": absent, "speaker_name": everyone.get(absent), "offpanel": True})
            else:
                entries.append(
                    {"text": line, "speaker_id": speaker, "speaker_name": names.get(speaker) if speaker else None, "offpanel": False}
                )
        result.append({"scene_id": scene["id"], "scene_index": scene["scene_index"], "lines": entries})
    return result


@router.post("/{story_id}/panels", response_model=StoryJobResponse)
async def generate_panels(story_id: int, req: MangaV2PanelsRequest, client: ClientDep) -> dict[str, Any]:
    """
    シーンごとにコマの絵を生成する。生成サイズはテンプレート上でそのシーンが入るコマの
    形に合わせる(テンプレートを後で変えても、合成時に切り抜いて嵌め込む)。
    """
    _require_template(req.template)
    conn = get_connection()
    try:
        scenes = list_story_scenes(conn, story_id)
        # 描き直し待ち(絵のあとでタグ・登場人物を編集した)のコマは、生成済みを飛ばすときも描き直す
        existing = {p["scene_id"] for p in list_manga_panels(conn, story_id) if not p.get("stale")}
    finally:
        conn.close()
    if not scenes:
        raise HTTPException(status_code=404, detail="先にシーン分割を実行してください。")

    targets = [
        s
        for s in scenes
        if s["scene_index"] >= req.scene_from
        and (req.scene_to is None or s["scene_index"] <= req.scene_to)
        and not (req.skip_existing and s["id"] in existing)
    ]
    if not targets:
        raise HTTPException(status_code=400, detail="生成するシーンがありません(範囲内は生成済みです)。")
    if (req.prompt_tags is not None or req.absent_tags is not None) and len(targets) != 1:
        raise HTTPException(status_code=422, detail="作画タグを差し替えて描けるのは1シーンだけです。")

    # get_client はリクエスト終了時にクライアントを閉じるので、トークンだけ持ち出す
    api_key = client.api_key

    async def runner(job: _Job) -> None:
        await _run_panels(job, story_id, req, api_key, targets)

    return _job_response(_start_job(story_id, "panels", runner))


# 強調・抑制の書き方(1.4::タグ:: / -1::タグ::)の外側
_TAG_WEIGHT = re.compile(r"^-?\d+(\.\d+)?::|::$")
# 後ろ姿のコマで、後ろ姿の参照が無いキャラの正面の参照を弱める割合(正面の参照に引っ張られてこちらを向くため)
_BACK_VIEW_STRENGTH = 0.6


# 振り向いて顔を見せるタグ(looking back over shoulder のような言い回しも含めて、この語で始まるもの)
_FACE_SHOWN_PREFIXES = ("looking back", "looking at viewer")


def is_back_view(scene_tags: str, action_tags: str | None = None) -> bool:
    """後ろ姿のコマか(looking back・looking at viewer のような、振り向いて顔を見せるものは後ろ姿に数えない)。"""
    plain = {
        _TAG_WEIGHT.sub("", t.strip().lower()).strip()
        for t in f"{scene_tags or ''},{action_tags or ''}".split(",")
        if t.strip()
    }
    return bool(plain & vocab.words("panel.back_view_tags")) and not any(t.startswith(_FACE_SHOWN_PREFIXES) for t in plain)


def _scene_references(
    characters: list[dict[str, Any]], req: MangaV2PanelsRequest, scene_tags: str = ""
) -> list[CharacterReferenceInput]:
    """
    シーンに出るキャラのうち、参照画像があるもの全員分。以前は1人分(名前順で最初の1人)だけを
    使っていたため、二人の場面でもう一人の見た目まで最初の1人に寄ってしまっていた。
    後ろ姿のコマでは、後ろ姿の参照があればそれを使い、無ければ正面の参照を弱めて使う。
    """
    refs: list[CharacterReferenceInput] = []
    for character in characters:
        strength = req.reference_strength
        path = character.get("reference_image_path")
        if is_back_view(scene_tags, character.get("action_tags")):
            back = character.get("back_reference_image_path")
            if back and (_PROJECT_ROOT / back).is_file():
                path = back
            else:
                strength = round(strength * _BACK_VIEW_STRENGTH, 3)
        if path and (_PROJECT_ROOT / path).is_file():
            refs.append(
                CharacterReferenceInput(
                    image_b64=reference_image_b64((_PROJECT_ROOT / path).read_bytes()),
                    strength=strength,
                    fidelity=req.reference_fidelity,
                )
            )
    return refs


def back_view_cast(scene_tags: str, members: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    後ろ姿のキャラは、容姿から顔だけのタグ(beautiful face・face visible・目の色 など)を外す。キャラシートの
    「face visible」などがキャラごとのプロンプトに入ると、ネガティブに looking back を入れても振り向いて顔を見せる。
    """
    from ..character_sheet import drop_face_tags
    from ..framing_presets import drop_head_tags

    result = []
    for member in members:
        if is_headless(scene_tags, member.get("action_tags")):
            # 頭が入らない構図(お尻のアップなど)は、髪・頭まわりの小物・口の中まで外す。残っていると頭まで描く
            member = {
                **member,
                **{key: drop_head_tags(member.get(key))
                   for key in ("appearance_tags", "body_tags", "outfit_tags", "action_tags")},
                "negative_tags": join_tags(member.get("negative_tags"), "head, face"),
            }
        elif is_back_view(scene_tags, member.get("action_tags")):
            member = {**member, "appearance_tags": drop_face_tags(member.get("appearance_tags"))}
        result.append(member)
    return result


# 人数のタグ。一人ずつの容姿にある「1girl」「1boy」を数えて、二人以上の場面の全体のプロンプトに入れる
_COUNT_TAGS = {"1girl": "girls", "1boy": "boys", "1other": "others"}


def _cast_prompt(scene_characters: list[dict[str, Any]]) -> tuple[list[str], list[str], str]:
    """
    (キャラごとの容姿, キャラごとのネガティブ, 全体のプロンプトに足す人数タグ)。
    キャラごとの容姿には、そのシーンでのそのキャラの表情・動作(action_tags)も入れる。全体のタグに書くと
    仕草や表情が全員に付いてしまう(実機: 先生の「あごに手」を栄子もしていた)。
    一人なら従来どおり。二人以上なら各キャラの「solo」を外し(一人しか描かれなくなる)、
    「2girls」のような人数を全体に足す。
    """
    pairs = [
        (join_tags(character_prompt_tags(c), c.get("action_tags")), c.get("negative_tags") or "")
        for c in scene_characters
    ]
    pairs = [(tags, negative) for tags, negative in pairs if tags][:_MAX_CHARACTERS]
    if len(pairs) < 2:
        return [tags for tags, _ in pairs], [negative for _, negative in pairs], ""
    counts: dict[str, int] = {}
    stripped: list[str] = []
    for tags, _ in pairs:
        items = [t.strip() for t in tags.split(",") if t.strip()]
        for item in items:
            if item in _COUNT_TAGS:
                counts[item] = counts.get(item, 0) + 1
        stripped.append(", ".join(t for t in items if t != "solo"))
    count_tags = ", ".join(f"{n}{_COUNT_TAGS[tag]}" if n > 1 else tag for tag, n in counts.items())
    return stripped, [negative for _, negative in pairs], count_tags


async def _run_panels(
    job: _Job, story_id: int, req: MangaV2PanelsRequest, api_key: str, targets: list[dict[str, Any]]
) -> None:
    settings = req.settings
    # 性的な場面は場面ごとに未成年対策のネガティブを足すので、ここでは基本形だけ作る
    conn = get_connection()
    try:
        characters = characters_by_scene(conn, story_id)
        layouts = get_manga_v2_page_layouts(conn, story_id)
        story = get_story(conn, story_id)
        guard_text = minor_guard.story_text(story)
        # コマ・ページ・物語ごとに決めたネガティブ(決めていなければ生成の設定のもの)
        negatives = scene_negatives(conn, story, req.template, layouts) if story else {}
    finally:
        conn.close()
    # コマの生成サイズ: シーンで決めたもの、無ければ入る枠の形に一番近いもの(縦長・横長・正方形)
    auto = panel_size_kinds(story or {"scenes": []}, req.template, layouts)

    _PANEL_DIR.mkdir(parents=True, exist_ok=True)
    job.total = len(targets)
    blocked: list[int] = []
    softened: list[int] = []
    for i, scene in enumerate(targets, start=1):
        job.message = f"シーン{scene['scene_index'] + 1}のコマを生成中 ({i}/{len(targets)})"
        width, height = PANEL_SIZES[scene.get("panel_size") or auto.get(scene["id"], "portrait")]
        # そのシーンに出るキャラだけの容姿を渡す(v1はページ内の全員をまとめていた)
        # (キャラシートの普段の服装も含む)
        scene_characters = characters.get(scene["id"], [])
        # 未成年キャラの安全対策: 性的な場面に成人でないキャラがいれば止めるか、全年齢で描く(minor_guard.py)
        scene_tags = req.prompt_tags if req.prompt_tags is not None else scene["draft_prompt_tags"]
        absent = req.absent_tags if req.absent_tags is not None else scene.get("absent_tags")
        guard_negative = ""
        decision = minor_guard.decide(scene_tags, scene_characters, guard_text)
        place = f"漫画のコマ(シーン{scene['scene_index'] + 1})"
        if decision.action == minor_guard.BLOCK:
            minor_guard.record(minor_guard.BLOCK, place, decision.reasons, story_id)
            blocked.append(scene["scene_index"] + 1)
            # 前に描いたコマが残っていれば、合成に使われないよう外す(画像ファイルは残す)
            conn = get_connection()
            try:
                conn.execute("DELETE FROM manga_panels WHERE scene_id = ?", (scene["id"],))
                conn.commit()
            finally:
                conn.close()
            job.progress = i
            continue
        if decision.action == minor_guard.ALL_AGES:
            minor_guard.record(minor_guard.ALL_AGES, place, decision.reasons, story_id)
            softened.append(scene["scene_index"] + 1)
            scene_tags = minor_guard.all_ages_tags(scene_tags)
            scene_characters = minor_guard.all_ages_members(scene_characters)
            guard_negative = minor_guard.all_ages_negative()
        character_tags, character_negatives, count_tags = _cast_prompt(back_view_cast(scene_tags, scene_characters))
        headless = is_headless(scene_tags)
        if headless:
            # 頭が入らない構図では、横長で上下に黒帯を描かせる画風のタグ(anime screenshot)を外す
            scene_tags = drop_letterbox_tags(scene_tags)
        # 二人以上なら、キャラごとのネガティブはキャラの欄に分ける(全体にまとめると打ち消し合う)
        multiple = len(character_tags) > 1
        # シードの優先順: 設定で指定 > キャラシートの基準シード > シーンごとに変える
        seed = settings.seed
        if seed is None:
            seed = characters_seed(scene_characters)
        if seed is None:
            seed = story_id * 1000 + scene["scene_index"]
        elif req.vary_seed:
            seed = (seed + scene["scene_index"] * _SEED_STEP) % 4294967296
        references = _scene_references(scene_characters, req, scene_tags) if req.use_character_reference else []
        if references:
            job.message += f"(キャラ参照{len(references)}人・V4.5)"
        used_references = record_references(references)
        sexual = is_sexual(scene_tags)
        prompt = build_panel_prompt(
            join_tags(count_tags, scene_tags), color=req.color, complexity=settings.complexity, manga_style=req.manga_style,
            # 場面のキャラが全員、年齢を入れた成人なら、成人の衣装(制服のコスプレ など)のタグを除かない
            costume_ok=bool(scene_characters) and all(is_defined_adult(c) for c in scene_characters),
        )
        negative = join_tags(
            build_panel_negative(negatives.get(scene["id"]) or settings.negative_prompt, color=req.color, sexual=sexual),
            guard_negative,
            "" if multiple else characters_negative(scene_characters),
            # 出てはいけない物(まだもらっていない小物など)は、どのネガティブを使うときも足す
            absent or "",
            # 頭が入らない構図(お尻のアップなど)は、頭・顔・黒帯を打ち消す(framing_presets.py)
            HEADLESS_NEGATIVE if headless else "",
        )
        # 候補を描くときは、コマの絵は変えずに候補をシードをずらして何枚か描く
        as_candidate = req.candidates > 1 or req.as_candidate
        for k in range(req.candidates):
            draw_seed = seed if req.candidates == 1 else (seed + k * _CANDIDATE_SEED_STEP) % 4294967296
            if req.candidates > 1:
                job.message = f"シーン{scene['scene_index'] + 1}の候補を生成中 ({k + 1}/{req.candidates}枚目・{i}/{len(targets)})"
            image = await generate_image_v5(
                api_key,
                prompt,
                negative,
                model=_REFERENCE_MODEL if references else settings.model,
                width=width,
                height=height,
                steps=settings.steps,
                scale=settings.scale,
                sampler=settings.sampler,
                noise_schedule=settings.noise_schedule,
                cfg_rescale=settings.cfg_rescale,
                seed=draw_seed,
                character_tags=character_tags,
                character_reference=references,
                character_negatives=character_negatives if multiple else None,
                log_context={
                    "purpose": "panel_candidate" if as_candidate else "panel",
                    "story_id": story_id,
                    "scene_id": scene["id"],
                    "scene_index": scene["scene_index"],
                    "references": used_references,
                },
            )
            suffix = f"_c{k + 1}" if as_candidate else ""
            filename = f"story{story_id}_scene{scene['scene_index']}{suffix}_{uuid4().hex[:8]}.png"
            (_PANEL_DIR / filename).write_bytes(image)

            conn = get_connection()
            try:
                if as_candidate:
                    add_panel_candidate(
                        conn, story_id, scene["id"], f"outputs/manga/panels/{filename}", draw_seed, width, height,
                        used_references,
                    )
                else:
                    upsert_manga_panel(
                        conn, story_id, scene["id"], f"outputs/manga/panels/{filename}", draw_seed, width, height,
                        used_references,
                    )
            finally:
                conn.close()
        job.progress = i

    # 確かめのあとの描き直しでも呼ばれるので、最初の生成の知らせを消さない
    job.guard_note = guard_note(blocked, softened) or getattr(job, "guard_note", "")
    done = len(targets) - len(blocked)
    job.message = (
        f"{done}コマの候補を{req.candidates}枚ずつ生成しました(コマの絵はそのままです。候補から選んでください)"
        if req.candidates > 1 or req.as_candidate
        else f"{done}コマの絵を生成しました"
    ) + (f"。{job.guard_note}" if job.guard_note else "")


def guard_note(blocked: list[int], softened: list[int]) -> str:
    """未成年キャラの安全対策で止めた・全年齢にしたコマの知らせ(無ければ空)。"""
    parts = []
    if blocked:
        parts.append(f"性的な場面に成人でないキャラがいるため、シーン{'・'.join(map(str, blocked))}のコマは描きませんでした")
    if softened:
        parts.append(f"年齢区分が未定義のキャラがいるため、シーン{'・'.join(map(str, softened))}は全年齢で描きました")
    return "。".join(parts) + ("(管理ページのコンテンツガードに記録があります)" if parts else "")


def _compose_inputs(
    story_id: int, req: MangaV2ComposeRequest
) -> tuple[list[PanelContent], LetteringStyle, dict[str, int]]:
    """
    合成に渡すコマ(シーン順)と文字の設定を DB から組み立てる。合成とダウンロードで共用する。
    冒頭だけ試せるよう、絵がある最後のシーンまでを対象にする(途中の未生成コマは灰色)。
    3つ目は PanelContent.key(シーンID) → シーン番号(0始まり)。ダウンロードのファイル名に使う。
    """
    _require_template(req.template)
    conn = get_connection()
    try:
        scenes = list_story_scenes(conn, story_id)
        panels = {p["scene_id"]: p for p in list_manga_panels(conn, story_id)}
        overrides = get_manga_v2_overrides(conn, story_id)
        sfx_fonts = get_manga_v2_sfx_fonts(conn, story_id)
        stamp_paths = {
            word: _PROJECT_ROOT / stamp["image_path"]
            for word, stamp_id in get_manga_v2_sfx_stamps(conn, story_id).items()
            if (stamp := get_stamp(conn, stamp_id)) is not None
        }
        guard_text = minor_guard.story_text(get_story(conn, story_id))
        names = {c["id"]: c["name"] for c in list_characters(conn)}
    finally:
        conn.close()
    # 未成年キャラの安全対策で止める場面の絵は、前に描いたものが残っていても使わない
    for s in scenes:
        if s["id"] in panels and minor_guard.decide(
            s["draft_prompt_tags"], s.get("characters") or [], guard_text
        ).action == minor_guard.BLOCK:
            del panels[s["id"]]
    installed = {f.id: f.path for f in available_fonts()}
    style = LetteringStyle(
        font_path=resolve_font(req.font),
        sfx_font_path=resolve_font(req.sfx_font, DEFAULT_SFX_FONT_ID),
        bubble_opacity=req.bubble_opacity,
        overrides={key: (pos[0], pos[1]) for key, pos in overrides.items() if not key.startswith(_SCALE_PREFIX)},
        scales={key[len(_SCALE_PREFIX) :]: pos[0] for key, pos in overrides.items() if key.startswith(_SCALE_PREFIX)},
        text_scale=req.text_scale,
        sfx_scale=req.sfx_scale,
        # 消したフォントを指していても合成は止めず、既定の効果音フォントで描く
        sfx_font_paths={word: installed[fid] for word, fid in sfx_fonts.items() if fid in installed},
        sfx_stamps=stamp_paths,
        avoid_bodies=req.avoid_bodies,
    )
    if not panels:
        raise HTTPException(status_code=400, detail="先にコマの絵を生成してください。")

    last = max(s["scene_index"] for s in scenes if s["id"] in panels)
    contents: list[PanelContent] = []
    for s in scenes:
        if s["scene_index"] > last:
            continue
        speakers, cast = _scene_speakers(s)
        dialogue, sfx = _lettering(s)
        narration = s.get("narration") or ""
        # コマにいない人のセリフは、吹き出しにすると別の人の顔へしっぽが向くので、ナレーション(名前「…」)にする
        offpanel = _offpanel_lines(s)
        if offpanel:
            narration = "　".join(t for t in (narration.strip(), *(_named_line(names, s, i, t) for i, t in offpanel)) if t)
            moved = {i for i, _ in offpanel}
            keep = [i for i in range(len(dialogue)) if i not in moved]
            dialogue = [dialogue[i] for i in keep]
            speakers = [speakers[i] for i in keep] if speakers else speakers
        contents.append(
            PanelContent(
                _PROJECT_ROOT / panels[s["id"]]["image_path"] if s["id"] in panels else None,
                dialogue,
                sfx,
                key=str(s["id"]),
                narration=narration,
                speakers=speakers,
                cast=cast,
                monochrome=req.monochrome,
                overlays=overlay_pieces(s, panels),
            )
        )
    return contents, style, {str(s["id"]): s["scene_index"] for s in scenes}


def colored_scenes(story_id: int) -> list[int]:
    """色の付いているコマのシーン番号(1始まり)。モノクロの漫画で、白黒にして嵌めたコマを知らせる。"""
    from ..manga_v2.compose import is_colored

    conn = get_connection()
    try:
        scenes = {s["id"]: s["scene_index"] for s in list_story_scenes(conn, story_id)}
        panels = list_manga_panels(conn, story_id)
    finally:
        conn.close()
    found = []
    for panel in panels:
        path = _PROJECT_ROOT / panel["image_path"]
        if panel["scene_id"] in scenes and path.is_file() and is_colored(path):
            found.append(scenes[panel["scene_id"]] + 1)
    return sorted(found)
def overlay_pieces(scene: dict[str, Any], panels: dict[int, dict[str, Any]]) -> list[OverlayPiece]:
    """
    シーンの重ね(文字・別のコマの絵)を、貼る画像にする。貼れないもの(絵の無いコマ・消えたフォント)は飛ばす
    (合成は止めない)。
    """
    pieces: list[OverlayPiece] = []
    for item in scene.get("overlays") or []:
        try:
            quad = normalize_quad(item.get("quad"))
            if item.get("kind") == "text":
                if not (item.get("text") or "").strip():
                    continue
                image = render_text(
                    item["text"],
                    resolve_font(item.get("font")),
                    color=item.get("color"),
                    vertical=bool(item.get("vertical")),
                    stroke_color=item.get("stroke_color"),
                    stroke_width=float(item.get("stroke_width") or 0),
                )
                if item.get("keep_aspect", True):
                    image = fit_aspect(image, quad)
            elif item.get("kind") == "panel":
                source = panels.get(item.get("scene_id"))
                path = _PROJECT_ROOT / source["image_path"] if source else None
                if path is None or not path.is_file():
                    continue
                with Image.open(path) as src:
                    image = photo_print(src, float(item.get("frame") or 0))
            else:
                continue
        except (ValueError, OSError):
            logging.getLogger(__name__).warning("重ねを貼れませんでした: %s", item, exc_info=True)
            continue
        pieces.append(OverlayPiece(image, quad, float(item.get("opacity", 1.0))))
    return pieces


def _last_page(story_id: int, mode: str | None = None) -> tuple[str, Path | None]:
    """
    最後のページの扱い(合成の設定の last_page。mode を渡せばそれ)と、置くおまけ絵のファイル(作っていなければ None)。
    """
    conn = get_connection()
    try:
        settings = get_manga_v2_compose_settings(conn, story_id) or {}
        omake = get_manga_v2_omake(conn, story_id)
    finally:
        conn.close()
    chosen = mode or settings.get("last_page") or "fill"
    return chosen, (_PROJECT_ROOT / omake["image_path"]) if omake else None


def _page_layouts(story_id: int) -> list[Any]:
    conn = get_connection()
    try:
        return get_manga_v2_page_layouts(conn, story_id)
    finally:
        conn.close()


def scene_pages(story: dict[str, Any], template_id: str, layouts: list[Any]) -> dict[int, int]:
    """シーンID → 入るページの番号(0始まり)。合成と同じ割り付け(寄りのコマに分ける前の、シーンごとの並び)。"""
    scenes = story["scenes"]
    groups = [s["page_index"] for s in scenes] if story.get("custom_pages") else None
    pages: dict[int, int] = {}
    for number, plan in enumerate(plan_pages(template_id, len(scenes), layouts, groups)):
        for scene in scenes[plan.start : plan.end]:
            pages[scene["id"]] = number
    return pages


def scene_negatives(conn: Any, story: dict[str, Any], template_id: str, layouts: list[Any]) -> dict[int, str]:
    """
    シーンID → そのコマを描くときのネガティブ(コマ > ページ > 物語 の順で、入れてある細かい方)。どれも無いシーンは
    入れない(生成の設定のネガティブ、無ければ既定の品質タグを使う)。
    """
    saved = get_manga_v2_negatives(conn, story["id"])
    pages = scene_pages(story, template_id, layouts)
    result: dict[int, str] = {}
    for scene in story["scenes"]:
        chosen = (
            (scene.get("negative_prompt") or "").strip()
            or (saved["pages"].get(pages.get(scene["id"], -1)) or "").strip()
            or (saved["story"] or "").strip()
        )
        if chosen:
            result[scene["id"]] = chosen
    return result


def panel_size_kinds(story: dict[str, Any], template_id: str, layouts: list[Any]) -> dict[int, str]:
    """
    シーンごとの自動の生成サイズの種類(シーンID → portrait / landscape / square)。合成と同じ割り付けで、
    そのシーンが入る枠の形から決める(写したコマ割り・個別に決めたページの区切りにも従う)。
    """
    scenes = story["scenes"]
    groups = [s["page_index"] for s in scenes] if story.get("custom_pages") else None
    # 物語の行でない(編集画面で組み直した並びの)ときは、最後のページの扱いを見ない
    last_page = _last_page(story["id"])[0] if story.get("id") is not None else "fill"
    rects = slot_rects(template_id, len(scenes), layouts, groups, last_page)
    return {s["id"]: panel_size_kind(rect) for s, rect in zip(scenes, rects)}


def _page_groups(story_id: int, contents: list[PanelContent]) -> list[int] | None:
    """
    編集画面でページの区切りを個別に決めた物語なら、コマ(分けたコマも元のシーン)ごとのページ番号。
    決めていなければ None(テンプレートのコマ数で割り付ける)。
    """
    conn = get_connection()
    try:
        story = get_story(conn, story_id)
    finally:
        conn.close()
    if not story or not story.get("custom_pages"):
        return None
    pages = {str(s["id"]): s["page_index"] for s in story["scenes"]}
    return [pages.get(c.key, 0) for c in contents]


def _split(contents: list[PanelContent], max_lines: int, layouts: list[Any]) -> list[PanelContent]:
    """
    セリフの多いシーンを寄りのコマに分ける。写したコマ割りを使うときは分けない(コマが増えると、
    元の作品のページの切れ目とずれるため)。
    """
    return split_dense_panels(contents, 0 if layouts else max_lines)


@router.put("/{story_id}/page-layouts")
async def put_page_layouts(story_id: int, req: MangaV2PageLayoutsRequest) -> dict[str, Any]:
    """
    取り込んだ作品(/api/manga-import)のページごとのコマ割りを、この物語のコマ割りにする(import_id が
    null ならテンプレートに戻す)。シーンは先頭から順に、写したページのコマに入る。
    """
    from .manga_import import _page_path  # 取り込みのページ画像の場所(循環を避けて使うときに読む)

    conn = get_connection()
    try:
        if get_story(conn, story_id) is None:
            raise HTTPException(status_code=404, detail="story not found")
        if req.import_id is None:
            set_manga_v2_page_layouts(conn, story_id, None)
            return {"pages": 0, "panels": 0}
        item = get_manga_import(conn, req.import_id)
    finally:
        conn.close()
    if item is None:
        raise HTTPException(status_code=404, detail="import not found")
    pages = (item.get("analysis") or {}).get("pages") or []
    if not pages:
        raise HTTPException(status_code=409, detail="取り込んだ作品のコマをまだ読み取っていません。")
    layouts = []
    for index, page in enumerate(pages):
        # コマの枠の形(斜め・枠なし・裁ち落とし)と見開きかどうかは、ページの画像から読む
        with Image.open(_page_path(req.import_id, index)) as image:
            layout = trace_page(image, [tuple(p["box"]) for p in page["panels"]])
        if layout["panels"]:
            layouts.append(layout)
    conn = get_connection()
    try:
        set_manga_v2_page_layouts(conn, story_id, layouts)
    finally:
        conn.close()
    return {
        "pages": len(layouts),
        "panels": sum(len(layout["panels"]) for layout in layouts),
        "spreads": sum(1 for layout in layouts if layout["spread"]),
    }


def _page_layout_view(story: dict[str, Any], template: str, layouts: list[Any]) -> dict[str, Any]:
    """
    ページごとの割り付け(合成と同じ)を画面に出す形にする。シーンは先頭から順にページのコマに入る。
    tree があるページ(パターン・テンプレート)は、画面でドラッグして大きさを直せる。
    """
    scenes = story["scenes"]
    groups = [s["page_index"] for s in scenes] if story.get("custom_pages") and not layouts else None
    pages = []
    for plan in plan_pages(template, len(scenes), layouts, groups):
        gaps = dict(DEFAULT_GAPS)
        style = dict(DEFAULT_STYLE)
        floats: list[Any] = []
        if plan.layout is not None:
            source = layouts[plan.layout]
            tree = source.get("tree") if isinstance(source, dict) else None
            if tree is not None:
                gaps = normalize_gaps(source.get("gaps"))
                style = normalize_style(source.get("style"))
                floats = list(source.get("floats") or [])
            count = layout_size(source)
        else:
            tree = TEMPLATE_TREES.get(plan.template or "")
            count = plan.end - plan.start
        spec = plan.spec
        pages.append({
            "source": "layout" if plan.layout is not None else "template",
            "layout": plan.layout,
            "count": count,
            "scene_ids": [s["id"] for s in scenes[plan.start : plan.end]],
            "tree": tree,
            "gaps": gaps,
            "style": style,
            "floats": floats,
            "spread": spec.width > PAGE_WIDTH,
            # 各コマの輪郭(ページの幅・高さに対する割合)。斜めの枠もそのまま出す
            "panels": [
                [[round(x / spec.width, 4), round(y / spec.height, 4)] for x, y in shape.points] for shape in spec.panels
            ],
        })
    return {"explicit": bool(layouts), "template": template, "scenes": len(scenes), "pages": pages}


@router.get("/{story_id}/page-layout")
async def get_page_layout(story_id: int, template: str = "grid4") -> dict[str, Any]:
    """
    ページごとのコマ割りの確認用。ページごとのコマ割りを決めていなければ、テンプレート(個別に決めたページの区切りが
    あればそれ)で割り付けた結果を返す。
    """
    _require_template(template)
    conn = get_connection()
    try:
        story = get_story(conn, story_id)
        if story is None:
            raise HTTPException(status_code=404, detail="story not found")
        layouts = get_manga_v2_page_layouts(conn, story_id)
    finally:
        conn.close()
    return _page_layout_view(story, template, layouts)


# コマの絵がまだ無いシーンの縦横比(生成サイズの種類から)
_SIZE_ASPECTS = {"portrait": 832 / 1216, "landscape": 1216 / 832, "square": 1.0}


@router.get("/{story_id}/layout-suggestions")
async def get_layout_suggestions(story_id: int, template: str = "grid4", limit: int = 3) -> dict[str, Any]:
    """
    ページごとに、入るコマの絵の縦横比に合うコマ割りの候補を返す(枠と絵のずれ mismatch の小さい順)。ページの区切り
    (ページごとのコマ数)は今のまま。今のコマ割りのずれ(current_mismatch)も付ける。0.4 を超えると、絵の 3 割以上が
    切り落とされる(横長の絵を縦に細い枠に入れて、口元だけ残る など)。候補の tree は PUT page-layout にそのまま使える。
    """
    _require_template(template)
    limit = max(1, min(limit, 8))
    conn = get_connection()
    try:
        story = get_story(conn, story_id)
        if story is None:
            raise HTTPException(status_code=404, detail="story not found")
        layouts = get_manga_v2_page_layouts(conn, story_id)
        panels = {p["scene_id"]: p for p in list_manga_panels(conn, story_id)}
    finally:
        conn.close()
    known = {sid: p["width"] / p["height"] for sid, p in panels.items() if p.get("width") and p.get("height")}
    fallback = sorted(known.values())[len(known) // 2] if known else 1.0
    aspects = {
        s["id"]: known.get(s["id"]) or _SIZE_ASPECTS.get(s.get("panel_size") or "", fallback) for s in story["scenes"]
    }
    view = _page_layout_view(story, template, layouts)

    def suggest(page: dict[str, Any]) -> dict[str, Any]:
        pictures = [aspects[sid] for sid in page["scene_ids"]]
        width = PAGE_WIDTH * (2 if page["spread"] else 1)
        frames = [
            (max(x for x, _ in poly) - min(x for x, _ in poly)) * width
            / max((max(y for _, y in poly) - min(y for _, y in poly)) * PAGE_HEIGHT, 1.0)
            for poly in page["panels"]
        ]
        return {
            "scene_ids": page["scene_ids"],
            "pictures": [round(a, 3) for a in pictures],
            "current_mismatch": round(aspect_mismatch(frames, pictures), 4),
            "suggestions": aspect_layouts(pictures, limit, page.get("gaps")) if pictures else [],
        }

    pages = await asyncio.to_thread(lambda: [suggest(page) for page in view["pages"]])
    return {"template": template, "pages": pages}


@router.get("/{story_id}/negatives", response_model=MangaV2NegativesResponse)
async def get_negatives(story_id: int) -> dict[str, Any]:
    """コマを描くときのネガティブ(物語・ページごと・コマごと)。入れてあれば細かい方(コマ > ページ > 物語)を使う。"""
    conn = get_connection()
    try:
        story = get_story(conn, story_id)
        if story is None:
            raise HTTPException(status_code=404, detail="story not found")
        saved = get_manga_v2_negatives(conn, story_id)
    finally:
        conn.close()
    return {
        "story": saved["story"],
        "pages": {str(k): v for k, v in saved["pages"].items()},
        "scenes": {str(s["id"]): s["negative_prompt"] for s in story["scenes"] if s.get("negative_prompt")},
    }


@router.put("/{story_id}/negatives", response_model=MangaV2NegativesResponse)
async def put_negatives(story_id: int, req: MangaV2NegativesRequest) -> dict[str, Any]:
    """
    物語・ページごとのネガティブを保存する(送った項目だけ。pages は丸ごと置き換える)。scenes を送ると、そのシーンの
    コマのネガティブも書き換える(空文字で未設定に戻す)。絵は描き直さない(次に描くときから使う)。
    """
    conn = get_connection()
    try:
        story = get_story(conn, story_id)
        if story is None:
            raise HTTPException(status_code=404, detail="story not found")
        saved = get_manga_v2_negatives(conn, story_id)
        story_negative = req.story if req.story is not None else saved["story"]
        pages = {int(k): v for k, v in req.pages.items()} if req.pages is not None else saved["pages"]
        set_manga_v2_negatives(conn, story_id, story_negative, pages)
        ids = {s["id"] for s in story["scenes"]}
        for key, value in (req.scenes or {}).items():
            if int(key) not in ids:
                raise HTTPException(status_code=422, detail=f"この物語に無いシーンです: {key}")
            update_scene_negative(conn, int(key), value)
    finally:
        conn.close()
    return await get_negatives(story_id)
# ---- 重ね(コマの絵に文字・別のコマの絵を貼る) ----


def _scene_and_story(conn: Any, scene_id: int) -> tuple[dict[str, Any], dict[str, Any]]:
    row = conn.execute("SELECT story_id FROM story_scenes WHERE id = ?", (scene_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="scene not found")
    story = get_story(conn, row["story_id"])
    scene = next(s for s in story["scenes"] if s["id"] == scene_id)
    return scene, story


@router.get("/scenes/{scene_id}/overlays")
async def get_scene_overlays(scene_id: int) -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        scene, _ = _scene_and_story(conn, scene_id)
    finally:
        conn.close()
    return scene.get("overlays") or []


@router.put("/scenes/{scene_id}/overlays")
async def put_scene_overlays(scene_id: int, req: MangaV2OverlaysRequest) -> list[dict[str, Any]]:
    """
    コマの重ねを丸ごと置き換える(空の並びで消す)。写真にする別のコマは、同じ物語のほかのシーン。
    quad を省いた重ねは、コマの絵の白い空白(写真立ての枠の中など)を探して四隅を決める(near があれば、その点に近い空白)。
    絵は描き直さない(次に合成したときから貼る)。
    """
    conn = get_connection()
    try:
        _, story = _scene_and_story(conn, scene_id)
        ids = {s["id"] for s in story["scenes"]}
        regions: list[dict[str, Any]] | None = None
        items = []
        for overlay in req.overlays:
            if overlay.quad is None:
                if regions is None:
                    regions = _blank_regions_of(scene_id)
                chosen = pick_blank(regions, overlay.near)
                if chosen is None:
                    raise HTTPException(
                        status_code=422, detail="コマの絵に白い空白(枠の中)が見つかりません。quad で四隅を指定してください。"
                    )
                overlay = overlay.model_copy(update={"quad": chosen["quad"]})
            try:
                normalize_quad(overlay.quad)
            except ValueError as exc:
                raise HTTPException(status_code=422, detail=str(exc))
            if overlay.kind == "text" and not (overlay.text or "").strip():
                raise HTTPException(status_code=422, detail="文字の重ねには text を入れてください。")
            if overlay.kind == "panel" and (overlay.scene_id not in ids or overlay.scene_id == scene_id):
                raise HTTPException(status_code=422, detail="写真にするコマは、同じ物語のほかのシーンを選んでください。")
            items.append(overlay.model_dump(exclude_none=True, exclude={"near"}))
        set_scene_overlays(conn, scene_id, items)
    finally:
        conn.close()
    return items


def _blank_regions_of(scene_id: int) -> list[dict[str, Any]]:
    with Image.open(_scene_panel_image(scene_id)) as src:
        return blank_regions(src.convert("RGB"))


@router.get("/scenes/{scene_id}/blank-regions")
async def get_blank_regions(scene_id: int) -> list[dict[str, Any]]:
    """
    コマの絵の白い空白(写真立て・額・紙などの枠の中)の四隅を、大きい順に返す({quad, area, center})。
    重ねの quad にそのまま使える(重ねで quad を省いても、ここから選ぶ)。
    """
    return await asyncio.to_thread(_blank_regions_of, scene_id)


def _candidate_entries(scene_id: int) -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        _scene_and_story(conn, scene_id)
        rows = list_panel_candidates(conn, scene_id)
    finally:
        conn.close()
    return [
        {"id": r["id"], "number": n, "image_path": r["image_path"], "seed": r["seed"], "width": r["width"], "height": r["height"]}
        for n, r in enumerate(rows, start=1)
    ]


@router.get("/scenes/{scene_id}/candidates")
async def get_panel_candidates(scene_id: int) -> list[dict[str, Any]]:
    """コマの候補の絵(描いた順。number は一覧の画像に振った 1 始まりの番号)。"""
    return _candidate_entries(scene_id)


@router.get("/scenes/{scene_id}/candidates/sheet")
def get_panel_candidates_sheet(scene_id: int, tile: int = 360) -> Response:
    """候補を番号付きで並べた一覧の画像(JPEG)。いまのコマの絵も「今」として先頭に入れる。"""
    entries = _candidate_entries(scene_id)
    if not entries:
        raise HTTPException(status_code=404, detail="このコマの候補はありません。")
    conn = get_connection()
    try:
        panel = next((p for p in list_manga_panels(conn, _scene_and_story(conn, scene_id)[1]["id"]) if p["scene_id"] == scene_id), None)
    finally:
        conn.close()
    items = ([("今", _PROJECT_ROOT / panel["image_path"])] if panel else []) + [
        (str(e["number"]), _PROJECT_ROOT / e["image_path"]) for e in entries
    ]
    sheet = candidate_sheet([(label, path) for label, path in items if path.is_file()], max(120, min(tile, 640)))
    buf = io.BytesIO()
    sheet.save(buf, format="JPEG", quality=88)
    return Response(buf.getvalue(), media_type="image/jpeg", headers={"Cache-Control": "no-store"})


@router.post("/scenes/{scene_id}/candidates/{candidate_id}/adopt")
async def adopt_candidate(scene_id: int, candidate_id: int, discard_others: bool = False) -> dict[str, Any]:
    """
    候補をコマの絵にする。それまでの絵は候補に戻る(選び直せる)。discard_others なら残りの候補を消す
    (画像ファイルは残す)。重ねの置き場所はそのまま。
    """
    conn = get_connection()
    try:
        _scene_and_story(conn, scene_id)
        chosen = adopt_panel_candidate(conn, scene_id, candidate_id)
        if chosen is None:
            raise HTTPException(status_code=404, detail="その候補はこのコマにありません。")
        if discard_others:
            delete_panel_candidates(conn, scene_id)
    finally:
        conn.close()
    return {"image_path": chosen["image_path"], "seed": chosen["seed"], "remaining": len(_candidate_entries(scene_id))}


@router.delete("/scenes/{scene_id}/candidates")
async def discard_candidates(scene_id: int, candidate_id: int | None = None) -> dict[str, Any]:
    """コマの候補を消す(candidate_id でその1枚だけ)。画像ファイルは残す。"""
    conn = get_connection()
    try:
        _scene_and_story(conn, scene_id)
        removed = delete_panel_candidates(conn, scene_id, candidate_id)
    finally:
        conn.close()
    return {"removed": removed}


@router.post("/scenes/{scene_id}/mirror")
async def mirror_scene_panel(scene_id: int) -> dict[str, Any]:
    """
    コマの絵を左右反転する(片側だけの髪型・持ち手などを、ほかのコマにそろえる)。元の絵は残し、反転した絵を
    <元の名前>.mirrored.png に作って差し替える。反転した絵をもう一度反転すると、元の絵に戻す。
    重ねの四隅も一緒に反転する(文字は裏返さない)。人物の左右が入れ替わるので、話し手の吹き出しの向きも確かめる。
    """
    path = _scene_panel_image(scene_id)
    original = path.with_name(path.name.replace(".mirrored", "", 1))
    if path.stem.endswith(".mirrored") and original.is_file():
        target, mirrored = original, False
    else:
        target, mirrored = path.with_name(f"{path.stem}.mirrored{path.suffix}"), True

        def flip() -> None:
            with Image.open(path) as src:
                ImageOps.mirror(src).save(target)

        await asyncio.to_thread(flip)
    conn = get_connection()
    try:
        scene, _ = _scene_and_story(conn, scene_id)
        set_manga_panel_image(conn, scene_id, target.relative_to(_PROJECT_ROOT).as_posix())
        overlays = scene.get("overlays") or []
        if overlays:
            set_scene_overlays(conn, scene_id, [{**o, "quad": mirror_quad(o["quad"])} for o in overlays])
    finally:
        conn.close()
    return {"image_path": target.relative_to(_PROJECT_ROOT).as_posix(), "mirrored": mirrored}


def _overlay_preview_image(scene_id: int) -> Image.Image:
    """コマの絵(生成した元の絵)に、重ねを貼った絵。置き場所を確かめる用(吹き出しは描かない)。"""
    conn = get_connection()
    try:
        scene, story = _scene_and_story(conn, scene_id)
        panels = {p["scene_id"]: p for p in list_manga_panels(conn, story["id"])}
    finally:
        conn.close()
    if scene_id not in panels:
        raise HTTPException(status_code=400, detail="先にこのコマの絵を生成してください。")
    with Image.open(_PROJECT_ROOT / panels[scene_id]["image_path"]) as src:
        image = src.convert("RGB")
    size = image.size
    draw_pieces(image, overlay_pieces(scene, panels), lambda x, y: (x * size[0], y * size[1]))
    return image


@router.get("/scenes/{scene_id}/overlay-preview")
def get_overlay_preview(scene_id: int, max_size: int = 1024) -> Response:
    image = _overlay_preview_image(scene_id)
    image.thumbnail((max(64, min(max_size, 2048)),) * 2)
    return Response(page_png(image), media_type="image/png", headers={"Cache-Control": "no-store"})


@router.post("/overlay-text-preview")
def post_overlay_text_preview(req: MangaV2OverlaysRequest) -> Response:
    """文字の重ね(最初の1つ)を単体で作った画像(透明の地の PNG)。"""
    item = next((o for o in req.overlays if o.kind == "text" and (o.text or "").strip()), None)
    if item is None:
        raise HTTPException(status_code=422, detail="文字の重ねを1つ送ってください。")
    image = render_text(
        item.text or "", resolve_font(item.font), color=item.color, vertical=item.vertical,
        stroke_color=item.stroke_color, stroke_width=item.stroke_width,
    )
    return Response(page_png(image), media_type="image/png")


# ---- 成長段階(この巻で使う人物の年齢ごとのキャラシート) ----


def _growth_view(conn: Any, story_id: int) -> dict[str, Any]:
    """この巻の成長段階の設定と、物語に出る人物ごとの段階の候補・使う段階。"""
    growth = get_story_growth(conn, story_id)
    chosen = growth_choices(conn, story_id)
    rows = conn.execute(
        """
        SELECT DISTINCT c.id, c.growth_of FROM scene_characters sc
        JOIN story_scenes s ON s.id = sc.scene_id JOIN characters c ON c.id = sc.character_id
        WHERE s.story_id = ?
        """,
        (story_id,),
    ).fetchall()
    people = sorted({row["growth_of"] or row["id"] for row in rows})
    result = []
    for person_id in people:
        stages = conn.execute(
            "SELECT id, name, growth_label, growth_order, age FROM characters WHERE growth_of = ? ORDER BY age, growth_order",
            (person_id,),
        ).fetchall()
        if not stages:
            continue
        person = get_character(conn, person_id)
        result.append({
            "person_id": person_id,
            "name": person["name"] if person else str(person_id),
            "stages": [dict(s) for s in stages],
            "chosen_id": chosen[person_id]["id"] if person_id in chosen else None,
        })
    return {"age": growth["age"], "stages": {str(k): v for k, v in growth["stages"].items()}, "people": result}


@router.get("/{story_id}/growth")
async def get_growth(story_id: int) -> dict[str, Any]:
    conn = get_connection()
    try:
        if get_story(conn, story_id) is None:
            raise HTTPException(status_code=404, detail="story not found")
        return _growth_view(conn, story_id)
    finally:
        conn.close()


@router.put("/{story_id}/growth")
async def put_growth(story_id: int, req: MangaV2GrowthRequest) -> dict[str, Any]:
    """
    この巻で使う成長段階を決める。シーンに入れたキャラがその人物(元のキャラかどの段階)なら、選んだ段階の見た目
    (容姿・服装・ネガティブ・参照画像・年齢区分)で描く。名前と話し手はシーンのキャラのまま。
    絵は描き直さない(描き直すと選んだ段階で描く)。
    """
    conn = get_connection()
    try:
        if get_story(conn, story_id) is None:
            raise HTTPException(status_code=404, detail="story not found")
        stages: dict[int, int] = {}
        for person, stage_id in req.stages.items():
            stage = get_character(conn, stage_id)
            if stage is None or stage.get("growth_of") != int(person):
                raise HTTPException(status_code=422, detail=f"キャラ {stage_id} は人物 {person} の成長段階ではありません。")
            stages[int(person)] = stage_id
        set_story_growth(conn, story_id, req.age, stages)
        return _growth_view(conn, story_id)
    finally:
        conn.close()


def _save_page_layouts(story_id: int, template: str, layouts: list[Any] | None) -> int:
    """
    ページごとのコマ割りを保存し(None でテンプレートに戻す)、生成サイズ(縦長・横長・正方形)が変わるコマを
    描き直し待ちにする。描き直し待ちにしたコマの数を返す。
    """
    conn = get_connection()
    try:
        story = get_story(conn, story_id)
        if story is None:
            raise HTTPException(status_code=404, detail="story not found")
        before = panel_size_kinds(story, template, get_manga_v2_page_layouts(conn, story_id))
        set_manga_v2_page_layouts(conn, story_id, layouts)
        after = panel_size_kinds(story, template, layouts or [])
        sized = {s["id"] for s in story["scenes"] if s.get("panel_size")}
        images = {p["scene_id"]: (p["width"], p["height"]) for p in list_manga_panels(conn, story_id)}
        resized = [
            scene_id for scene_id, kind in after.items()
            if scene_id not in sized and needs_redraw(images.get(scene_id), before.get(scene_id), kind)
        ]
        stale = 0
        for scene_id in resized:
            stale += conn.execute("UPDATE manga_panels SET stale = 1 WHERE scene_id = ?", (scene_id,)).rowcount
        conn.commit()
    finally:
        conn.close()
    return stale


@router.put("/{story_id}/page-layout")
async def put_page_layout(story_id: int, req: MangaV2PageLayoutEditRequest) -> dict[str, Any]:
    """
    ページごとのコマ割りを保存する(パターンを選んだ・ドラッグで大きさを直した・コマ数を変えた)。シーンは先頭から順に
    ページのコマに入り、pages の後ろに続くシーンはテンプレートで続ける。写したコマ割りは layout の番号で残せる。
    """
    _require_template(req.template)
    conn = get_connection()
    try:
        current = get_manga_v2_page_layouts(conn, story_id)
    finally:
        conn.close()
    layouts: list[Any] = []
    for index, page in enumerate(req.pages, start=1):
        if page.tree is not None:
            try:
                layouts.append(tree_layout(normalize_tree(page.tree), page.gaps, page.style, page.floats))
            except ValueError as exc:
                raise HTTPException(status_code=422, detail=f"{index}ページ目: {exc}")
        elif page.layout is not None and page.layout < len(current):
            layouts.append(current[page.layout])
        else:
            raise HTTPException(status_code=422, detail=f"{index}ページ目のコマ割りがありません。")
    stale = _save_page_layouts(story_id, req.template, layouts)
    return {"pages": len(layouts), "stale_panels": stale}


@router.delete("/{story_id}/page-layout")
async def reset_page_layout(story_id: int, template: str = "grid4") -> dict[str, Any]:
    """ページごとのコマ割りをやめて、テンプレート(とページの区切り)の割り付けに戻す。"""
    _require_template(template)
    return {"stale_panels": _save_page_layouts(story_id, template, None)}


# ---- 最後のページのおまけ絵 ----

# おまけ絵の置き場所(利用者のフォルダの outputs/manga の下。ギャラリーの配信の対象)
_OMAKE_DIR = _MANGA_DIR / "omake"
# 登場キャラをデフォルメしたチビキャラが、ニコニコしていて周りにハートが2〜3個漂う絵(2026-11 ユーザーの希望)
# chibi に重みが無いと、キャラの容姿タグに負けて普通の頭身になる(2026-11 実機)
OMAKE_TAGS = (
    "1.6::chibi::, 1.4::super deformed::, 1.3::big head, small body, short limbs::, full body, smile, happy, "
    "blush stickers, 1.2::floating hearts::, three hearts, pink hearts around, cute, white background, simple background"
)
OMAKE_NEGATIVE = "text, speech bubble, frame, border, panel, comic, multiple views, realistic, 3d, sad, crying"
_OMAKE_MAX_CHARACTERS = 4


def _story_cast(story: dict[str, Any]) -> list[dict[str, Any]]:
    """物語のシーンに出てくるキャラ(出てくる順・重なりなし)。"""
    seen: dict[int, dict[str, Any]] = {}
    for scene in story["scenes"]:
        for member in scene.get("characters") or []:
            seen.setdefault(member["id"], member)
    return list(seen.values())


def _omake_size(story_id: int) -> str:
    """合成の設定のテンプレートで最後のページに空くマスの形(空かなければ横長)。"""
    conn = get_connection()
    try:
        settings = get_manga_v2_compose_settings(conn, story_id) or {}
        count = len(list_story_scenes(conn, story_id))
    finally:
        conn.close()
    template = settings.get("template") or "grid4"
    if template not in TEMPLATES:
        return "landscape"
    per_page = len(panel_rects(template))
    spare = unused_rect(template, count % per_page) if count % per_page else None
    return panel_size_kind(spare) if spare else "landscape"


@router.get("/{story_id}/omake")
async def get_omake(story_id: int) -> dict[str, Any] | None:
    """最後のページに置くおまけ絵(作っていなければ null)。"""
    conn = get_connection()
    try:
        return get_manga_v2_omake(conn, story_id)
    finally:
        conn.close()


@router.post("/{story_id}/omake")
async def make_omake(story_id: int, req: MangaV2OmakeRequest, client: ClientDep) -> dict[str, Any]:
    """
    最後のページの空いたマスに置くおまけ絵を作る: 登場キャラのチビキャラがニコニコしていて、周りにハートが漂う絵。
    合成の設定の last_page を omake にすると置かれる。作り直すと前の絵のファイルは残したまま差し替える。
    物語が成人向けでも、おまけ絵は全年齢で描く(全年齢のネガティブを入れる)。
    """
    conn = get_connection()
    try:
        story = get_story(conn, story_id)
        if story is None:
            raise HTTPException(status_code=404, detail="物語が見つかりません。")
        if req.character_ids:
            cast = [c for cid in req.character_ids if (c := get_character(conn, cid)) is not None]
        else:
            cast = _story_cast(story)
    finally:
        conn.close()
    cast = cast[:_OMAKE_MAX_CHARACTERS]
    if not cast:
        raise HTTPException(status_code=400, detail="おまけ絵に描くキャラがいません(シーンに登場キャラを入れてください)。")
    seed = req.seed if req.seed is not None else random.randrange(4294967296)
    size = req.size or _omake_size(story_id)
    width, height = PANEL_SIZES[size]
    prompt = join_tags(OMAKE_TAGS, req.extra_tags, "very aesthetic, masterpiece")
    # 体型はチビキャラにするので入れない(容姿と服装だけ)
    character_tags = [join_tags(c.get("appearance_tags"), c.get("outfit_tags"), "chibi") for c in cast]
    negative = join_tags(build_panel_negative(None, color=True), safe_negative(), OMAKE_NEGATIVE)
    image = await generate_image_v5(
        client.api_key,
        prompt,
        negative,
        model=_REFERENCE_MODEL,
        width=width,
        height=height,
        seed=seed,
        character_tags=character_tags,
        character_negatives=[c.get("negative_tags") or "" for c in cast],
        log_context={"story_id": story_id, "kind": "omake"},
    )
    _OMAKE_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"story{story_id}_omake_{seed}_{uuid4().hex[:6]}.png"
    (_OMAKE_DIR / filename).write_bytes(image)
    omake = {
        "image_path": (_OMAKE_DIR / filename).relative_to(_PROJECT_ROOT).as_posix(),
        "seed": seed,
        "prompt": prompt,
        "character_ids": [c["id"] for c in cast],
        "size": size,
    }
    conn = get_connection()
    try:
        # 生成した絵はギャラリーにも残す(生成の履歴に入れる。キャラごとのプロンプトもプロンプトに書き添える)
        history = record_generation(
            conn, join_tags(prompt, *(f"[{c['name']}] {t}" for c, t in zip(cast, character_tags))), negative,
            _REFERENCE_MODEL, f"{width}x{height}", 27, 7.0, seed, [], [omake["image_path"]],
        )
        omake["history_id"] = history["id"]
        set_manga_v2_omake(conn, story_id, omake)
    finally:
        conn.close()
    return omake


@router.get("/{story_id}/omake/candidates")
async def list_omake_candidates(story_id: int) -> list[dict[str, Any]]:
    """この物語で作ったおまけ絵(作り直す前のものも。新しい順)。PUT .../omake の gallery_key で選び直せる。"""
    files = sorted(_OMAKE_DIR.glob(f"story{story_id}_omake_*.png"), key=lambda f: f.stat().st_mtime, reverse=True)
    result = []
    for file in files:
        path = file.relative_to(_PROJECT_ROOT).as_posix()
        result.append({"gallery_key": f"file:{path}", "image_path": path})
    return result


@router.put("/{story_id}/omake")
async def select_omake(story_id: int, req: MangaV2OmakeSelectRequest) -> dict[str, Any]:
    """
    ギャラリーにある絵(キー。作り直す前のおまけ絵なら GET .../omake/candidates の gallery_key)をおまけ絵にする。
    絵はそのまま使う(写さない)。
    """
    from .library import find_image

    item = find_image(req.gallery_key)
    if item is None:
        raise HTTPException(status_code=404, detail="その画像が見つかりません。")
    omake: dict[str, Any] = {"image_path": item.path, "seed": item.seed, "gallery_key": item.key}
    if item.key.startswith("history:"):
        omake["history_id"] = int(item.key.split(":")[1])
    conn = get_connection()
    try:
        if get_story(conn, story_id) is None:
            raise HTTPException(status_code=404, detail="物語が見つかりません。")
        set_manga_v2_omake(conn, story_id, omake)
    finally:
        conn.close()
    return omake


@router.delete("/{story_id}/omake", status_code=204)
async def delete_omake(story_id: int) -> None:
    """おまけ絵を外す(絵のファイルは消さない。last_page が omake のままなら余白になる)。"""
    conn = get_connection()
    try:
        set_manga_v2_omake(conn, story_id, None)
    finally:
        conn.close()


# 画像処理で数秒かかるので、同期関数にしてスレッドプールで実行させる(イベントループを塞がない)
@router.post("/{story_id}/compose", response_model=MangaV2ComposeResponse)
def compose(story_id: int, req: MangaV2ComposeRequest) -> dict[str, Any]:
    """コマの絵をテンプレートに嵌め込み、セリフを吹き出しで描いてページにする。"""
    contents, style, _ = _compose_inputs(story_id, req)
    layouts = _page_layouts(story_id)
    split = _split(contents, req.max_lines_per_panel, layouts)
    last_page, omake = _last_page(story_id, req.last_page)
    plans = plan_pages(req.template, len(split), layouts, _page_groups(story_id, split), last_page, omake)
    composed = [compose_page(plan.spec, split[plan.start : plan.end], style) for plan in plans]
    pages = [page for page, _ in composed]
    tracks = _ugoira_tracks(story_id)

    _PAGE_DIR.mkdir(parents=True, exist_ok=True)
    token = uuid4().hex[:8]
    page_paths: list[str] = []
    for index, page in enumerate(pages):
        filename = f"story{story_id}_page{index}_{token}.png"
        (_PAGE_DIR / filename).write_bytes(page_png(page))
        page_paths.append(f"outputs/manga/v2/{filename}")
    animated_paths: list[str | None] = []
    for index, plan in enumerate(plans):
        frames = _animate_page(plan, split, style, tracks)
        if frames is None:
            animated_paths.append(None)
            continue
        filename = f"story{story_id}_page{index}_{token}.webp"
        (_PAGE_DIR / filename).write_bytes(ugoira.encode(frames, "webp")[0])
        animated_paths.append(f"outputs/manga/v2/{filename}")
    final_name = f"story{story_id}_final_{token}.png"
    (_PAGE_DIR / final_name).write_bytes(concat_pages(pages))
    final_path = f"outputs/manga/v2/{final_name}"

    conn = get_connection()
    try:
        update_story_final_image(conn, story_id, final_path)
        # ダウンロードやスタジオを開き直したときに、この見た目を再現できるよう物語ごとに残す
        set_manga_v2_compose_settings(conn, story_id, req.model_dump())
    finally:
        conn.close()
    return {
        "pages": page_paths,
        "final_image_path": final_path,
        "page_width": PAGE_WIDTH,
        "page_height": PAGE_HEIGHT,
        # 見開きのページは横2ページ分の幅になる
        "page_widths": [page.width for page in pages],
        "elements": [
            [
                {
                    "key": e.key,
                    "kind": e.kind,
                    "text": e.text,
                    "box": list(e.box),
                    "panel": list(e.panel),
                    "moved": e.key in style.overrides,
                    "scale": style.scales.get(e.key),
                }
                for e in elements
            ]
            for _, elements in composed
        ],
        "animated_pages": animated_paths,
        "colored_scenes": colored_scenes(story_id) if req.monochrome else [],
    }


# ---- 動くコマ(うごイラを嵌め込む) ----


def _ugoira_tracks(story_id: int) -> dict[str, list[dict[str, Any]]]:
    """PanelContent.key(シーンID) → 嵌め込むうごイラのコマ [{path, delay}]。消えたうごイラ・コマの無いものは飛ばす。"""
    conn = get_connection()
    try:
        links = get_manga_v2_ugoira(conn, story_id)
    finally:
        conn.close()
    tracks = {}
    for scene_id, project_id in links.items():
        project = ugoira.get_project(project_id)
        frames = [f for f in (project or {}).get("frames") or [] if (_PROJECT_ROOT / f["path"]).is_file()]
        if frames:
            tracks[str(scene_id)] = frames
    return tracks


def _animate_page(
    plan: PagePlan, split: list[PanelContent], style: Any, tracks: dict[str, list[dict[str, Any]]]
) -> list[tuple[Image.Image, int]] | None:
    """
    動くコマがあるページを、ページのコマ(merge_timeline の区切り)ごとに合成し直す。吹き出し・描き文字・ほかのコマは
    そのまま、動くコマの絵だけを替える。動くコマが無ければ None。
    """
    chunk = split[plan.start : plan.end]
    keys = list(dict.fromkeys(c.key for c in chunk if c.key in tracks and c.image_path is not None))
    if not keys:
        return None
    steps = merge_timeline([[int(f["delay"]) for f in tracks[key]] for key in keys])
    cache: dict[tuple[int, ...], Image.Image] = {}
    frames = []
    for indexes, duration in steps:
        if indexes not in cache:
            current = {key: _PROJECT_ROOT / tracks[key][i]["path"] for key, i in zip(keys, indexes)}
            contents = [replace(c, picture_path=current[c.key]) if c.key in current else c for c in chunk]
            cache[indexes] = compose_page(plan.spec, contents, style)[0]
        frames.append((cache[indexes], duration))
    return frames


def _ugoira_links(story_id: int) -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        if get_story(conn, story_id) is None:
            raise HTTPException(status_code=404, detail="story not found")
        links = get_manga_v2_ugoira(conn, story_id)
        panels = {p["scene_id"]: p for p in list_manga_panels(conn, story_id)}
    finally:
        conn.close()
    result = []
    for scene_id, project_id in sorted(links.items()):
        project = ugoira.get_project(project_id)
        panel = panels.get(scene_id)
        result.append({
            "scene_id": scene_id,
            "project_id": project_id,
            "name": project["name"] if project else None,
            "frames": len(project["frames"]) if project else 0,
            # うごイラが消えた・別の絵から作った・コマを描き直した後に作っていない
            "missing": project is None,
            "other_source": bool(project and panel and project["source_key"] != f"panel:{panel['id']}"),
            "stale": bool(project and panel and project["created_at"] < panel["created_at"]),
        })
    return result


@router.get("/{story_id}/ugoira")
async def get_ugoira_links(story_id: int) -> list[dict[str, Any]]:
    """シーンごとの、コマを動かすうごイラ。"""
    return _ugoira_links(story_id)


@router.put("/{story_id}/ugoira")
async def put_ugoira_link(story_id: int, req: MangaV2UgoiraLink) -> list[dict[str, Any]]:
    """シーンのコマを動かすうごイラを決める(project_id が null なら外す)。次に合成したときから動く。"""
    conn = get_connection()
    try:
        scenes = {s["id"] for s in list_story_scenes(conn, story_id)}
        if req.scene_id not in scenes:
            raise HTTPException(status_code=404, detail="scene not found")
        if req.project_id is not None and ugoira.get_project(req.project_id) is None:
            raise HTTPException(status_code=404, detail="うごイラが見つかりません。")
        links = get_manga_v2_ugoira(conn, story_id)
        if req.project_id is None:
            links.pop(req.scene_id, None)
        else:
            links[req.scene_id] = req.project_id
        set_manga_v2_ugoira(conn, story_id, links)
    finally:
        conn.close()
    return _ugoira_links(story_id)


def _animated_page_file(story_id: int, page: int) -> Path:
    conn = get_connection()
    try:
        story = get_story(conn, story_id)
    finally:
        conn.close()
    final = (story or {}).get("final_image_path") or ""
    match = re.fullmatch(rf"outputs/manga/v2/story{story_id}_final_([0-9a-f]+)\.png", final)
    path = _PAGE_DIR / f"story{story_id}_page{page}_{match.group(1)}.webp" if match else None
    if path is None or not path.is_file():
        raise HTTPException(status_code=404, detail="このページは動きません(動くコマを決めてから合成してください)。")
    return path


@router.get("/{story_id}/animated/{page}")
def download_animated_page(story_id: int, page: int, fmt: str = "webp", max_side: int | None = None) -> Response:
    """
    最後に合成した動くページを書き出す。fmt は webp・gif・zip(Pixiv のうごイラ用)。max_side で長い辺を縮める。
    Pixiv のうごイラは1投稿に1つなので、動くページは1ページずつ書き出す。
    """
    if max_side is not None and not 100 <= max_side <= 4000:
        raise HTTPException(status_code=400, detail="長い辺は 100〜4000 にしてください。")
    path = _animated_page_file(story_id, page)
    if fmt == "webp" and max_side is None:
        body, ext, mime = path.read_bytes(), "webp", "image/webp"
    else:
        frames = []
        with Image.open(path) as image:
            for index in range(getattr(image, "n_frames", 1)):
                image.seek(index)
                frame = image.convert("RGB")
                if max_side and max(frame.size) > max_side:
                    frame.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
                frames.append((frame, int(image.info.get("duration") or 100)))
        try:
            body, ext, mime = ugoira.encode(frames, fmt)
        except ugoira.UgoiraError as e:
            raise HTTPException(status_code=400, detail=str(e)) from e
    name = f"story{story_id}_page{page + 1}.{ext}"
    return Response(body, media_type=mime, headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})


# ---- ダウンロード ----

# zip 内のフォルダ名・PDF のファイル名
_DOWNLOAD_NAMES: dict[str, str] = {
    "pages": "pages",
    "pages_clean": "pages_no_text",
    "panels": "panels",
    "panels_clean": "panels_no_text",
}
# PDF の1ページの解像度(dpi)。ページ画像 1200×1700 px が A4 よりやや大きい程度になる。
_PDF_RESOLUTION = 150.0
_FILENAME_UNSAFE_RE = re.compile(r'[\\/:*?"<>|\x00-\x1f]')


def _download_images(
    kind: str,
    contents: list[PanelContent],
    style: LetteringStyle,
    scene_numbers: dict[str, int],
    req: MangaV2DownloadRequest,
    layouts: list[Any] | None = None,
    story_id: int | None = None,
) -> list[tuple[str, Image.Image]]:
    """ダウンロードの1種類分を (ファイル名, 画像) の並びで作る。ページ・コマの並びは合成と同じ。"""
    split = _split(contents, req.max_lines_per_panel, layouts or [])
    groups = _page_groups(story_id, split) if story_id is not None else None
    if kind in ("pages", "pages_clean"):
        if kind == "pages_clean":
            # 寄りのコマもセリフありと同じ並びにするため、分けた後で文字だけを外す
            split = [replace(c, dialogue=[], sfx=[], narration="") for c in split]
        last_page, omake = _last_page(story_id, req.last_page) if story_id is not None else ("fill", None)
        pages = [page for page, _ in compose_pages(req.template, split, style, layouts, groups, last_page, omake)]
        width = max(2, len(str(len(pages))))
        return [(f"page_{i + 1:0{width}d}.png", page) for i, page in enumerate(pages)]

    if kind == "panels_clean":
        result: list[tuple[str, Image.Image]] = []
        for name, path in _clean_panel_files(contents, scene_numbers):
            with Image.open(path) as src:
                result.append((name, src.convert("RGB")))
        return result
    width = _scene_number_width(scene_numbers)
    return [
        (
            f"scene_{scene_numbers[c.key] + 1:0{width}d}{f'_{c.zoom_step + 1}' if c.zoom_step else ''}.png",
            compose_panel(c, style),
        )
        for c in split
        if c.image_path is not None and c.image_path.is_file()
    ]


def _scene_number_width(scene_numbers: dict[str, int]) -> int:
    return max(2, len(str(max(scene_numbers.values()) + 1)))


def _clean_panel_files(contents: list[PanelContent], scene_numbers: dict[str, int]) -> list[tuple[str, Path]]:
    """生成したコマの絵そのもの(セリフなし)のファイル。シーンごとに1枚。"""
    width = _scene_number_width(scene_numbers)
    return [
        (f"scene_{scene_numbers[c.key] + 1:0{width}d}.png", c.image_path)
        for c in contents
        if c.image_path is not None and c.image_path.is_file()
    ]


def _pdf_bytes(images: list[Image.Image]) -> bytes:
    buf = io.BytesIO()
    images[0].save(buf, format="PDF", save_all=True, append_images=images[1:], resolution=_PDF_RESOLUTION)
    return buf.getvalue()


def _attachment_header(story_id: int, title: str | None, extension: str) -> str:
    """ASCII の filename と、日本語のタイトルを入れた filename*(RFC 5987)の両方を付ける。"""
    fallback = f"manga_story{story_id}.{extension}"
    name = _FILENAME_UNSAFE_RE.sub("_", (title or "").strip())[:80]
    if not name:
        return f'attachment; filename="{fallback}"'
    return f"attachment; filename=\"{fallback}\"; filename*=UTF-8''{quote(f'{name}.{extension}')}"


async def _check_context(story_id: int) -> tuple[set[str], list[dict[str, Any]], dict[int, Any], dict[int, Any], set[str]]:
    """コマの確かめに使うもの: 判定モデルの語彙、シーン、コマの絵、シーンごとの登場人物、確かめない状態のタグ。"""
    from ..panel_check import tagger_vocabulary
    from ..panel_states import state_match_tags

    vocabulary = await asyncio.to_thread(tagger_vocabulary)
    conn = get_connection()
    try:
        scenes = list_story_scenes(conn, story_id)
        panels = {p["scene_id"]: p for p in list_manga_panels(conn, story_id)}
        cast = characters_by_scene(conn, story_id)
        # 描き直しで作る状態(透明 など)のタグは、描いた時点では出ないので確かめない
        state_tags = state_match_tags(list_redraw_states(conn))
    finally:
        conn.close()
    return vocabulary, scenes, panels, cast, state_tags


def _check_inputs(
    scene: dict[str, Any], members: list[dict[str, Any]], vocabulary: set[str], state_tags: set[str], check_gaze: bool
) -> dict[str, Any]:
    """1コマの確かめの条件(確かめるタグ・人数・目線・出てはいけない物・後ろ姿・人数の重複)。"""
    from ..panel_check import checkable_tags, counts_to_check, is_back_view, is_conversation, is_person, unwanted_tags

    people = sum(1 for m in members if is_person(m.get("appearance_tags") or ""))
    negative = scene.get("negative_prompt") or ""
    drawn_tags = ", ".join([scene["draft_prompt_tags"] or "", *(m.get("action_tags") or "" for m in members)])
    return {
        "expected": checkable_tags(
            scene["draft_prompt_tags"] or "", [m.get("action_tags") or "" for m in members], vocabulary, state_tags
        ),
        "people": people,
        # シーンのネガティブで「こちらを見ない」と決めたコマは、セリフが無くても目線を確かめる
        "conversation": check_gaze
        and (is_conversation(bool(_lettering(scene)[0]), people, drawn_tags) or "looking at viewer" in negative.lower()),
        "absent": unwanted_tags(scene.get("absent_tags") or "", [m.get("state_remove_tags") or "" for m in members], vocabulary),
        "back_view": is_back_view(drawn_tags),
        "counts": counts_to_check([m.get("appearance_tags") or "" for m in members], drawn_tags),
    }


async def _check_image(path: str, inputs: dict[str, Any]) -> Any:
    from ..panel_check import check_panel, tag_probabilities

    with Image.open(_PROJECT_ROOT / path) as image:
        probabilities = await asyncio.to_thread(tag_probabilities, image.convert("RGB"))
    return check_panel(
        probabilities, inputs["expected"], inputs["people"], inputs["conversation"], inputs["absent"],
        inputs["back_view"], inputs["counts"],
    )


@router.post("/{story_id}/panel-report")
async def panel_report(story_id: int, req: MangaV2PanelReportRequest) -> dict[str, Any]:
    """
    コマの絵を確かめて、怪しいコマだけを返す(描き直さない。Anlas を使わない)。確かめるのは、作画タグ・人数・
    出てはいけない物・後ろ姿の向き・人数の重複と、check_gaze なら会話のコマの目線。scene_indexes(0始まり)で絞れる。
    """
    vocabulary, scenes, panels, cast, state_tags = await _check_context(story_id)
    if not scenes:
        raise HTTPException(status_code=404, detail="story not found")
    wanted = set(req.scene_indexes) if req.scene_indexes is not None else None
    targets = [s for s in scenes if s["id"] in panels and (wanted is None or s["scene_index"] in wanted)]
    flagged = []
    for scene in targets:
        result = await _check_image(
            panels[scene["id"]]["image_path"], _check_inputs(scene, cast.get(scene["id"], []), vocabulary, state_tags, req.check_gaze)
        )
        if not result.ok:
            flagged.append({"scene_index": scene["scene_index"], "scene_id": scene["id"], "problems": result.problems() or ["人数"]})
    return {"checked": len(targets), "flagged": flagged}


def _tagger_scores(path: str) -> tuple[dict[str, float], dict[str, float]]:
    """判定モデルの結果: (一般タグ → 確率, 年齢区分 → 確率)。"""
    from ..image_tagger import tag_image

    with Image.open(_PROJECT_ROOT / path) as image:
        scores = tag_image(image.convert("RGB"))
    general = {s.tag: s.probability for s in scores if s.category == "general"}
    ratings = {s.tag: s.probability for s in scores if s.category == "rating"}
    return general, ratings


@router.post("/panel-accuracy")
async def panel_accuracy(req: MangaV2PanelAccuracyRequest) -> dict[str, Any]:
    """
    コマの絵の精度を測る(Anlas を使わない)。物語ごとのコマを判定モデルにかけ、指定したタグの種類ごとの的中率・
    外れの多いタグ・出てはいけない物・年齢区分(物語・コマの意図との食い違い)をまとめて返す。panel_accuracy.py を参照。
    """
    from .. import content_guard
    from ..panel_accuracy import AccuracyReport, measure_panel
    from ..panel_check import tagger_vocabulary

    vocabulary = await asyncio.to_thread(tagger_vocabulary)
    conn = get_connection()
    try:
        marks = list_adult_marks(conn, "book")
        stories = []
        for story_id in dict.fromkeys(req.story_ids):
            scenes = list_story_scenes(conn, story_id)
            if not scenes:
                raise HTTPException(status_code=404, detail=f"物語 {story_id} がありません")
            panels = {p["scene_id"]: p for p in list_manga_panels(conn, story_id)}
            stories.append((story_id, scenes, panels, characters_by_scene(conn, story_id)))
    finally:
        conn.close()
    wanted = set(req.scene_indexes) if req.scene_indexes is not None and len(stories) == 1 else None
    report = AccuracyReport()
    for story_id, scenes, panels, cast in stories:
        # 成人向けか: 本棚で手で決めたものを優先し、無ければシーンのタグで判定する(本棚の自動判定と同じ語)
        adult = marks.get(str(story_id))
        if adult is None:
            adult = any(content_guard.tags_adult(s["draft_prompt_tags"]) for s in scenes)
        if adult:
            report.adult_stories.add(story_id)
        for scene in scenes:
            if scene["id"] not in panels or (wanted is not None and scene["scene_index"] not in wanted):
                continue
            general, ratings = await asyncio.to_thread(_tagger_scores, panels[scene["id"]]["image_path"])
            report.panels.append(
                measure_panel(story_id, scene, cast.get(scene["id"], []), vocabulary, general, ratings, bool(adult))
            )
    return report.to_dict(include_panels=req.include_panels)


async def _check_and_redraw(
    job: Any, story_id: int, req: MangaV2PanelsRequest, api_key: str, max_redraws: int, check_gaze: bool = True
) -> dict[str, Any]:
    """
    コマの絵を確かめ、外れたコマを描き直す(よくなったときだけ置き換える)。戻り値は {checked, flagged, fixed, unresolved}。
    unresolved は描き直してもそろわなかったコマ(シーン番号と、描かれなかったタグ・目線・出てはいけない物)。
    確かめるのは、作画タグ・人数に加えて、会話のコマの目線(こちらを見ていないか)、シーンのネガティブ・状態で外した
    タグが描かれていないか、後ろ姿のコマの向き、1〜2人のコマの人数の重複。
    """
    from ..character_sheet import join_tags
    from ..panel_check import redraw_tags

    vocabulary, scenes, panels, cast, state_tags = await _check_context(story_id)
    targets = [s for s in scenes if s["id"] in panels]
    summary: dict[str, Any] = {"checked": len(targets), "flagged": 0, "fixed": 0, "unresolved": []}
    for index, scene in enumerate(targets, start=1):
        job.message = f"コマの絵を確かめています {index}/{len(targets)}"
        inputs = _check_inputs(scene, cast.get(scene["id"], []), vocabulary, state_tags, check_gaze)
        people = inputs["people"]
        best_panel = panels[scene["id"]]
        best = await _check_image(best_panel["image_path"], inputs)
        if best.ok:
            continue
        summary["flagged"] += 1
        for attempt in range(1, max_redraws + 1):
            extra = redraw_tags(best, people, attempt)
            job.message = f"シーン{scene['scene_index'] + 1}を描き直しています({attempt}回目。強める: {', '.join(extra) or '人数'})"
            redraw = {**scene, "draft_prompt_tags": join_tags(scene["draft_prompt_tags"], ", ".join(extra))}
            seed = ((best_panel.get("seed") or story_id * 1000 + scene["scene_index"]) + attempt * 7919) % 4294967296
            redraw_req = req.model_copy(update={"settings": req.settings.model_copy(update={"seed": seed}), "vary_seed": False})
            await _run_panels(job, story_id, redraw_req, api_key, [redraw])
            conn = get_connection()
            try:
                drawn = next(p for p in list_manga_panels(conn, story_id) if p["scene_id"] == scene["id"])
            finally:
                conn.close()
            result = await _check_image(drawn["image_path"], inputs)
            if result.key() > best.key():
                best, best_panel = result, drawn
            else:
                # 描き直しの方がよくなければ、前の絵に戻す
                conn = get_connection()
                try:
                    upsert_manga_panel(
                        conn, story_id, scene["id"], best_panel["image_path"], best_panel.get("seed"),
                        best_panel["width"], best_panel["height"], panel_references(best_panel),
                    )
                finally:
                    conn.close()
            if best.ok:
                break
        if best.ok:
            summary["fixed"] += 1
        else:
            summary["unresolved"].append({"scene": scene["scene_index"] + 1, "missing": best.problems(), "people_ok": best.people_ok})
    return summary


def _png(image: Image.Image) -> bytes:
    buf = io.BytesIO()
    image.save(buf, "PNG")
    return buf.getvalue()


async def _redraw_states(job: Any, story_id: int, req: MangaV2PanelsRequest, api_key: str) -> dict[str, Any]:
    """
    状態(透明 など)の人物がいるコマを、その人物の範囲だけインペイントで描き直す。戻り値は {redrawn, skipped}。
    skipped は描き直せなかったコマ(シーン番号と理由)。
    """
    from ..manga_v2.detect import detect_heads
    from ..panel_states import find_targets, matched_state, redraw_scene_tags, target_mask

    conn = get_connection()
    try:
        states = list_redraw_states(conn)
        scenes = list_story_scenes(conn, story_id)
        panels = {p["scene_id"]: p for p in list_manga_panels(conn, story_id)}
        cast = characters_by_scene(conn, story_id)
        story = get_story(conn, story_id)
        guard_text = minor_guard.story_text(story)
        negatives = scene_negatives(conn, story, req.template, get_manga_v2_page_layouts(conn, story_id)) if story else {}
    finally:
        conn.close()
    summary: dict[str, Any] = {"redrawn": [], "skipped": []}
    if not states:
        return summary
    settings = req.settings
    client = None
    try:
        for scene in scenes:
            panel = panels.get(scene["id"])
            members = cast.get(scene["id"], [])
            # 状態の人物がいないコマは、頭の検出もしない
            if panel is None or not any(matched_state(m.get("action_tags") or "", states) for m in members):
                continue
            # 未成年キャラの安全対策(コマの生成と同じ判定)
            decision = minor_guard.decide(scene["draft_prompt_tags"] or "", members, guard_text)
            if decision.action == minor_guard.BLOCK:
                minor_guard.record(minor_guard.BLOCK, f"状態の描き直し(シーン{scene['scene_index'] + 1})", decision.reasons, story_id)
                summary["skipped"].append({"scene": scene["scene_index"] + 1, "reason": "性的な場面に成人でないキャラがいるため"})
                continue
            softened = decision.action == minor_guard.ALL_AGES
            path = _PROJECT_ROOT / panel["image_path"]
            heads = await asyncio.to_thread(detect_heads, path)
            with Image.open(path) as source:
                image = source.convert("RGB")
            targets, reason = find_targets(members, heads, image.size, states)
            if reason:
                summary["skipped"].append({"scene": scene["scene_index"] + 1, "reason": reason})
                continue
            for target in targets:
                if client is None:
                    from novelai import AsyncNovelAI

                    client = AsyncNovelAI(api_key=api_key)
                from novelai.types import GenerateImageParams, InpaintParams

                job.message = f"シーン{scene['scene_index'] + 1}の{target.character['name']}を「{target.state['name']}」に描き直しています"
                tags = redraw_scene_tags(scene["draft_prompt_tags"] or "", target)
                if softened:
                    tags = minor_guard.all_ages_tags(tags)
                seed = ((panel.get("seed") or story_id * 1000 + scene["scene_index"]) + 101) % 4294967296
                params = GenerateImageParams(
                    prompt=build_panel_prompt(
                        tags, color=req.color, complexity=settings.complexity, manga_style=req.manga_style,
                        costume_ok=bool(members) and all(is_defined_adult(c) for c in members),
                    ),
                    negative_prompt=join_tags(
                        build_panel_negative(negatives.get(scene["id"]) or settings.negative_prompt, color=req.color),
                        minor_guard.all_ages_negative() if softened else "",
                    ),
                    model=settings.model,
                    size=image.size,
                    steps=settings.steps,
                    scale=settings.scale,
                    sampler=settings.sampler,
                    noise_schedule=settings.noise_schedule,
                    n_samples=1,
                    seed=seed,
                    inpaint=InpaintParams(image=_png(image), mask=_png(target_mask(image.size, target.box)), strength=1.0, seed=seed + 1),
                )
                image = (await client.image.generate(params))[0].convert("RGB")
            if targets:
                filename = f"story{story_id}_scene{scene['scene_index']}_{uuid4().hex[:8]}.png"
                image.save(_PANEL_DIR / filename, "PNG")
                conn = get_connection()
                try:
                    # 一部を描き直した絵は同じ設定でも同じにならないが、元の絵を描いた参照は残す
                    upsert_manga_panel(
                        conn, story_id, scene["id"], f"outputs/manga/panels/{filename}", panel.get("seed"),
                        panel["width"], panel["height"], panel_references(panel),
                    )
                finally:
                    conn.close()
                summary["redrawn"].append(
                    {"scene": scene["scene_index"] + 1, "who": [f"{t.character['name']}({t.state['name']})" for t in targets]}
                )
    finally:
        if client is not None:
            await client.close()
    return summary


def redraw_summary_text(summary: dict[str, Any]) -> str:
    """状態の描き直しの結果を、画面に出す1文にする(何も無ければ空)。"""
    parts = []
    if summary["redrawn"]:
        parts.append("状態を描き直しました: " + "、".join(f"シーン{r['scene']} {'・'.join(r['who'])}" for r in summary["redrawn"]))
    if summary["skipped"]:
        parts.append("描き直せなかったコマ: " + "、".join(f"シーン{s['scene']}({s['reason']})" for s in summary["skipped"]))
    return "。".join(parts)


def check_summary_text(summary: dict[str, Any]) -> str:
    """確かめと描き直しの結果を、画面に出す1文にする。"""
    if not summary["flagged"]:
        return f"絵を確かめました({summary['checked']}コマ。ずれは見つかりませんでした)"
    text = f"絵を確かめ、ずれていた{summary['flagged']}コマのうち{summary['fixed']}コマを描き直しでそろえました"
    if summary["unresolved"]:
        rest = "、".join(
            f"シーン{u['scene']}({', '.join(u['missing']) or '人数'})" for u in summary["unresolved"]
        )
        text += f"。そろわなかったコマ: {rest}(物語のページで描き直せます)"
    return text


@router.get("/redraw-states")
async def get_redraw_states() -> list[dict[str, Any]]:
    """描き直しで作る人物の状態の一覧(透明・幽霊・石化 など)。"""
    conn = get_connection()
    try:
        return list_redraw_states(conn)
    finally:
        conn.close()


def _save_redraw_state(state_id: int | None, req: PanelRedrawStateRequest) -> dict[str, Any]:
    import sqlite3

    from ..dataset_variations import clean_value

    match = ", ".join(dict.fromkeys(clean_value(t) for t in req.match_tags.split(",") if clean_value(t)))
    redraw = ", ".join(dict.fromkeys(clean_value(t) for t in req.redraw_tags.split(",") if clean_value(t)))
    if not match or not redraw:
        raise HTTPException(status_code=422, detail="反応するタグと描き直しのタグを入れてください。")
    conn = get_connection()
    try:
        if state_id is not None and get_redraw_state(conn, state_id) is None:
            raise HTTPException(status_code=404, detail="state not found")
        try:
            return save_redraw_state(conn, state_id, req.name.strip(), match, redraw, req.look)
        except sqlite3.IntegrityError:
            raise HTTPException(status_code=409, detail=f"「{req.name.strip()}」という状態はもうあります。")
    finally:
        conn.close()


@router.post("/redraw-states")
async def post_redraw_state(req: PanelRedrawStateRequest) -> dict[str, Any]:
    return _save_redraw_state(None, req)


@router.put("/redraw-states/{state_id}")
async def put_redraw_state(state_id: int, req: PanelRedrawStateRequest) -> dict[str, Any]:
    return _save_redraw_state(state_id, req)


@router.delete("/redraw-states/{state_id}", status_code=204)
async def remove_redraw_state(state_id: int) -> None:
    conn = get_connection()
    try:
        if not delete_redraw_state(conn, state_id):
            raise HTTPException(status_code=404, detail="state not found")
    finally:
        conn.close()


@router.post("/{story_id}/redraw-states", response_model=StoryJobResponse)
async def redraw_states(story_id: int, req: MangaV2RedrawStatesRequest, client: ClientDep) -> dict[str, Any]:
    """状態(透明 など)の人物がいるコマを、その人物の範囲だけ描き直して、ページに合成し直す(ジョブ)。"""
    _require_template(req.compose.template)
    api_key = client.api_key

    async def runner(job: _Job) -> None:
        summary = await _redraw_states(job, story_id, req.panels, api_key)
        job.message = "ページに合成しています"
        await asyncio.to_thread(compose, story_id, req.compose)
        job.message = redraw_summary_text(summary) or "状態の人物のいるコマはありませんでした"

    return _job_response(_start_job(story_id, "redraw_states", runner))


def flow_panels(story: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """話のつながりの見直し(panel_check.review_flow)に渡すコマの並びと、登場人物の名前 → キャラID。"""
    names: dict[str, int] = {}
    panels = []
    for scene in story["scenes"]:
        cast = scene.get("characters") or []
        by_id = {c["id"]: c["name"] for c in cast}
        for c in cast:
            names.setdefault(c["name"], c["id"])
        if scene.get("dialogue") is not None:
            lines = [{"speaker": by_id.get(line.get("speaker_id")), "text": line["text"]} for line in _edited_lines(scene)]
        else:
            lines = [{"speaker": None, "text": text} for text in _lettering(scene)[0]]
        panels.append({
            "characters": [c["name"] for c in cast],
            "lines": lines,
            "narration": scene.get("narration") or "",
            "text": DIALOGUE_RE.sub("", _scene_text(scene)).strip(),
            "prompt_tags": scene["draft_prompt_tags"] or "",
        })
    return panels, names


@router.post("/{story_id}/review-flow")
async def review_story_flow(story_id: int, req: MangaV2FlowReviewRequest, client: ClientDep) -> dict[str, Any]:
    """
    台本(シーンの並び)を文章AIに読ませ、場所・時間・話題が説明なく飛ぶところに入れる「つなぎのコマ」の案を返す
    (書き込まない)。suggestions: [{after_index(0始まり。このシーンの後ろに入れる), reason, scenes: [台本の形のシーン]}]。
    """
    from ..panel_check import review_flow

    conn = get_connection()
    try:
        story = get_story(conn, story_id)
    finally:
        conn.close()
    if story is None:
        raise HTTPException(status_code=404, detail="story not found")
    if len(story["scenes"]) < 2:
        return {"suggestions": []}
    panels, names = flow_panels(story)
    episode = " / ".join(t for t in (story.get("title"), story.get("premise")) if t)
    try:
        suggestions = await review_flow(client.api_key, episode, panels, names, req.limit)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return {"suggestions": suggestions}


@router.post("/{story_id}/check-panels", response_model=StoryJobResponse)
async def check_panels(story_id: int, req: MangaV2CheckRequest, client: ClientDep) -> dict[str, Any]:
    """
    コマの絵を確かめて、外れたコマを描き直し、ページに合成し直す(ジョブ)。判定モデルで見分けられないもの(透明 など)は
    確かめられない。描き直しは NovelAI の画像生成を使う。
    """
    _require_template(req.compose.template)
    api_key = client.api_key

    async def runner(job: _Job) -> None:
        summary = await _check_and_redraw(job, story_id, req.panels, api_key, req.max_redraws, req.check_gaze)
        job.message = "ページに合成しています"
        await asyncio.to_thread(compose, story_id, req.compose)
        job.message = check_summary_text(summary)

    return _job_response(_start_job(story_id, "check_panels", runner))


@router.post("/{story_id}/make", response_model=StoryJobResponse)
async def make_manga(story_id: int, req: MangaV2MakeRequest, client: ClientDep) -> dict[str, Any]:
    """
    まだ絵の無いコマを生成し、続けてページに合成する(1つのジョブ)。コマの生成だけをジョブにして合成を
    画面から呼ぶと、生成中に画面を開き直したときに合成が行われないまま終わってしまう(実機で確認)。
    進捗は GET /api/story/{id}/job、できた漫画は物語の final_image_path で見る。
    """
    _require_template(req.panels.template)
    _require_template(req.compose.template)
    conn = get_connection()
    try:
        scenes = list_story_scenes(conn, story_id)
        existing = {p["scene_id"] for p in list_manga_panels(conn, story_id)}
    finally:
        conn.close()
    if not scenes:
        raise HTTPException(status_code=404, detail="story not found")
    targets = [s for s in scenes if s["id"] not in existing]
    api_key = client.api_key

    async def runner(job: _Job) -> None:
        if targets:
            await _run_panels(job, story_id, req.panels, api_key, targets)
        checked = ""
        if req.check_panels:
            checked = "。" + check_summary_text(await _check_and_redraw(job, story_id, req.panels, api_key, req.max_redraws))
        if req.redraw_states:
            redrawn = redraw_summary_text(await _redraw_states(job, story_id, req.panels, api_key))
            checked += f"。{redrawn}" if redrawn else ""
        job.message = "ページに合成しています"
        result = await asyncio.to_thread(compose, story_id, req.compose)
        job.message = f"漫画ができました({len(result['pages'])}ページ){checked}" + (f"。{job.guard_note}" if getattr(job, "guard_note", "") else "")

    return _job_response(_start_job(story_id, "manga", runner))


@router.post("/{story_id}/download")
def download(story_id: int, req: MangaV2DownloadRequest) -> Response:
    """
    最後に合成したときの設定でページ/コマを作り直し、PDF か zip にまとめて返す。DB や合成済みのページは変えない。
    まだ合成していない物語ではリクエストの設定を使う。
    zip は選んだ種類ごとのフォルダに PNG を入れる。PDF は1種類ならその PDF、複数なら PDF をまとめた zip。
    """
    conn = get_connection()
    try:
        story = get_story(conn, story_id)
        saved = get_manga_v2_compose_settings(conn, story_id)
    finally:
        conn.close()
    if saved:
        # 端末ごとの画面の設定ではなく、最後に合成したレイアウトにそろえる
        req = req.model_copy(update=MangaV2ComposeRequest.model_validate(saved).model_dump())
    contents, style, scene_numbers = _compose_inputs(story_id, req)
    layouts = _page_layouts(story_id)
    title = (story or {}).get("title")
    kinds = list(dict.fromkeys(req.contents))  # 重複を除き、選んだ順を保つ

    if req.format == "pdf" and len(kinds) == 1:
        images = _download_images(kinds[0], contents, style, scene_numbers, req, layouts, story_id)
        return Response(
            _pdf_bytes([image for _, image in images]),
            media_type="application/pdf",
            headers={"Content-Disposition": _attachment_header(story_id, title, "pdf")},
        )

    buf = io.BytesIO()
    # PNG/PDF は既に圧縮されているので、zip では圧縮し直さない
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as archive:
        for kind in kinds:
            folder = _DOWNLOAD_NAMES[kind]
            if req.format == "zip" and kind == "panels_clean":
                # 生成した PNG をそのまま入れる(作り直さないので速く、NovelAI の生成情報も残る)
                for name, path in _clean_panel_files(contents, scene_numbers):
                    archive.write(path, f"{folder}/{name}")
                continue
            images = _download_images(kind, contents, style, scene_numbers, req, layouts, story_id)
            if req.format == "pdf":
                archive.writestr(f"{folder}.pdf", _pdf_bytes([image for _, image in images]))
            else:
                for name, image in images:
                    archive.writestr(f"{folder}/{name}", page_png(image))
    return Response(
        buf.getvalue(),
        media_type="application/zip",
        headers={"Content-Disposition": _attachment_header(story_id, title, "zip")},
    )


# ---- 効果音ごとのフォント ----


@router.get("/{story_id}/sfx-fonts")
async def get_sfx_fonts(story_id: int) -> dict[str, str]:
    conn = get_connection()
    try:
        return get_manga_v2_sfx_fonts(conn, story_id)
    finally:
        conn.close()


@router.put("/{story_id}/sfx-fonts", status_code=204)
async def put_sfx_font(story_id: int, req: MangaV2SfxFontRequest) -> None:
    conn = get_connection()
    try:
        fonts = get_manga_v2_sfx_fonts(conn, story_id)
        if req.font:
            fonts[req.word] = req.font
        else:
            fonts.pop(req.word, None)
        set_manga_v2_sfx_fonts(conn, story_id, fonts)
    finally:
        conn.close()


_SFX_FONT_BATCH_SIZE = 20


def _sfx_font_system_prompt(fonts: list[Any]) -> str:
    catalog = "\n".join(f"- {f.id}: {f.mood}" for f in fonts)
    return (
        "あなたは漫画の描き文字(効果音)に合うフォントを選ぶアシスタントです。\n"
        "効果音の一覧が渡されます。それぞれに、次のフォントの中から最も雰囲気が合うものを1つ選び、"
        "JSON形式で返してください。fontには必ず下のIDのどれかを書くこと。\n\n"
        f"{catalog}"
    )


def _sfx_font_json_schema(font_ids: list[str]) -> dict[str, Any]:
    return {
        "type": "object",
        "properties": {
            "choices": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {"word": {"type": "string"}, "font": {"type": "string", "enum": font_ids}},
                    "required": ["word", "font"],
                },
            }
        },
        "required": ["choices"],
    }


async def _choose_sfx_fonts(words: list[str], fonts: list[Any]) -> dict[str, str]:
    font_ids = [f.id for f in fonts]
    for _ in range(_SFX_MAX_ATTEMPTS):
        parts: list[str] = []
        async for delta in stream_llm_text(
            [
                {"role": "system", "content": _sfx_font_system_prompt(fonts)},
                {"role": "user", "content": "効果音: " + "、".join(words)},
            ],
            max_tokens=_SFX_MAX_TOKENS,
            json_schema=_sfx_font_json_schema(font_ids),
        ):
            parts.append(delta)
        try:
            choices = json.loads(strip_think_tags("".join(parts))).get("choices")
        except (json.JSONDecodeError, AttributeError):
            continue
        if not isinstance(choices, list):
            continue
        result = {
            str(c.get("word", "")).strip(): str(c.get("font", ""))
            for c in choices
            if isinstance(c, dict) and str(c.get("word", "")).strip() in words and c.get("font") in font_ids
        }
        if result:
            return result
    return {}


_MONOCHROME_CACHE: dict[str, bool] = {}


def _stamp_is_monochrome(stamp: dict[str, Any]) -> bool:
    path = stamp["image_path"]
    if path not in _MONOCHROME_CACHE:
        try:
            with Image.open(_PROJECT_ROOT / path) as image:
                _MONOCHROME_CACHE[path] = is_monochrome(image)
        except OSError:
            _MONOCHROME_CACHE[path] = False
    return _MONOCHROME_CACHE[path]


def normalize_reading(text: str) -> str:
    """
    効果音の読みを比べるための正規化。ひらがな/カタカナ、促音・長音・三点リーダ・
    記号の違いは同じとみなす(「ギィ……」と「ぎぃ」、「ドキッ」と「ドキ」を同じ語として扱う)。
    """
    text = unicodedata.normalize("NFKC", text)
    text = "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in text)
    return re.sub(r"[っーｰ〜~…・.!！?？♥♡\s]", "", text)


@router.post("/{story_id}/suggest-sfx-fonts", response_model=StoryJobResponse)
async def suggest_sfx_fonts(story_id: int, req: MangaV2SuggestSfxRequest) -> dict[str, Any]:
    """
    範囲内のシーンの効果音それぞれの描き文字を決める。読みが一致するスタンプがあれば
    スタンプを割り当て、無ければダウンロード済みの描き文字フォントから合うものをAIに選ばせる。
    """
    fonts = [f for f in CATALOG if f.installed]
    conn = get_connection()
    try:
        scenes = list_story_scenes(conn, story_id)
        current_fonts = get_manga_v2_sfx_fonts(conn, story_id)
        current_stamps = get_manga_v2_sfx_stamps(conn, story_id)
        excluded = set() if req.include_adult else adult_stamp_sources(conn)
        labeled = [st for st in list_stamps(conn) if st["label"] and st["source_key"] not in excluded]
    finally:
        conn.close()
    words: list[str] = []
    for scene in scenes:
        if scene["scene_index"] < req.scene_from or (req.scene_to is not None and scene["scene_index"] > req.scene_to):
            continue
        for word in _lettering(scene)[1]:
            decided = word in current_fonts or word in current_stamps
            if word not in words and (req.overwrite or not decided):
                words.append(word)
    if not words:
        raise HTTPException(status_code=400, detail="描き文字を選ぶ効果音がありません(範囲内は選択済みです)。")

    # 読みが一致するスタンプ。表記まで同じもの(「ビクッ」に「ビクッ」)を優先し、無ければ
    # 正規化して一致するもの(「ビクッ」に「ビク」)。同じ読みが複数あれば先に取り込んだもの。
    # 色違いの素材集では同じ読みのスタンプが何十個もあるので、モノクロ漫画に合う
    # 無彩色(黒・白)のものを先に並べておく(先に見つかったものを採用するため)。
    stamp_by_label: dict[str, int] = {}
    stamp_by_reading: dict[str, int] = {}
    # 初回は画像を開いて判定するので、イベントループを塞がないようスレッドで並べ替える
    ordered = await asyncio.to_thread(sorted, labeled, key=lambda st: not _stamp_is_monochrome(st))
    for stamp in ordered:
        stamp_by_label.setdefault(stamp["label"], stamp["id"])
        stamp_by_reading.setdefault(normalize_reading(stamp["label"]), stamp["id"])
    stamp_choices = {
        w: stamp_by_label.get(w) or stamp_by_reading[normalize_reading(w)]
        for w in words
        if w in stamp_by_label or normalize_reading(w) in stamp_by_reading
    }
    font_words = [w for w in words if w not in stamp_choices]
    if font_words and not fonts:
        raise HTTPException(status_code=400, detail="一致するスタンプの無い効果音があります。先に描き文字フォントをダウンロードしてください。")

    async def runner(job: _Job) -> None:
        if stamp_choices:
            conn = get_connection()
            try:
                mapping = get_manga_v2_sfx_stamps(conn, story_id)
                mapping.update(stamp_choices)
                set_manga_v2_sfx_stamps(conn, story_id, mapping)
            finally:
                conn.close()
        batches = [font_words[i : i + _SFX_FONT_BATCH_SIZE] for i in range(0, len(font_words), _SFX_FONT_BATCH_SIZE)]
        job.total = len(batches)
        chosen = 0
        for index, batch in enumerate(batches, start=1):
            job.message = f"効果音のフォントを選んでいます {index}/{len(batches)}"
            result = await _choose_sfx_fonts(batch, fonts)
            if result:
                conn = get_connection()
                try:
                    mapping = get_manga_v2_sfx_fonts(conn, story_id)
                    mapping.update(result)
                    set_manga_v2_sfx_fonts(conn, story_id, mapping)
                    # フォントに決めた語は、以前のスタンプの割り当てを外す(上書き時)
                    stamps = get_manga_v2_sfx_stamps(conn, story_id)
                    for word in result:
                        stamps.pop(word, None)
                    set_manga_v2_sfx_stamps(conn, story_id, stamps)
                finally:
                    conn.close()
                chosen += len(result)
            job.progress = index
        job.message = (
            f"{len(words)}個の効果音のうち、スタンプ{len(stamp_choices)}個・フォント{chosen}個を選びました"
        )

    return _job_response(_start_job(story_id, "sfx_fonts", runner))


# 個別の大きさは、位置の手動配置と同じ保存先(stories.manga_v2_overrides)に、この接頭辞を付けたキーで持つ
_SCALE_PREFIX = "scale:"


@router.put("/{story_id}/scales", status_code=204)
async def put_scale(story_id: int, req: MangaV2ScaleRequest) -> None:
    """吹き出し/描き文字1つの大きさを保存する(scale が None なら自動に戻す)。"""
    conn = get_connection()
    try:
        overrides = get_manga_v2_overrides(conn, story_id)
        if req.scale is None:
            overrides.pop(_SCALE_PREFIX + req.key, None)
        else:
            overrides[_SCALE_PREFIX + req.key] = [round(req.scale, 3)]
        set_manga_v2_overrides(conn, story_id, overrides)
    finally:
        conn.close()


@router.put("/{story_id}/overrides", status_code=204)
async def put_override(story_id: int, req: MangaV2OverrideRequest) -> None:
    """吹き出し/描き文字を手で動かした位置を保存する(x, y が None なら自動配置に戻す)。"""
    conn = get_connection()
    try:
        overrides = get_manga_v2_overrides(conn, story_id)
        if req.x is None or req.y is None:
            overrides.pop(req.key, None)
        else:
            overrides[req.key] = [round(req.x, 4), round(req.y, 4)]
        set_manga_v2_overrides(conn, story_id, overrides)
    finally:
        conn.close()


@router.delete("/{story_id}/overrides", status_code=204)
async def clear_overrides(story_id: int) -> None:
    conn = get_connection()
    try:
        set_manga_v2_overrides(conn, story_id, {})
    finally:
        conn.close()
