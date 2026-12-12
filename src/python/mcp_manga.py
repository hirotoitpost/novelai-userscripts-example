"""
漫画作成(物語 → 漫画v2)の MCP ツール群。Claude 等が台本を書いてそのまま漫画にできるようにする。

漫画作りで毎回くり返していた作業を道具にしたもの:
- 台本(1シーン=1コマ: セリフ・作画タグ・登場キャラ・ナレーション・効果音)から物語/シリーズの巻を作る
- 合成と同じ規則で、セリフの話し手の判定を確かめる(しっぽの向き先になる)
- コマを生成する。シーンごとにシードをずらせる(同じシードだと全コマ同じ構図になるため)
- 1コマだけ描き直す・コマの絵を見る・合成してページを見る
- シリーズの巻のあらすじを付ける(次の巻を作るときの前提になる)
- ページのコマ割り(パターン・形・斜めの境目・間隔/余白・色・重ねて置くコマ・重なり順)と、コマの背景を消す
- シーンの状態・シチュエーション・この場面の服装、1行ずつのセリフと話し手、コマの生成サイズ

コマの生成ジョブや合成はバックエンド(FastAPI)の処理をそのまま使うため、ここからは HTTP で
バックエンドを呼ぶ。バックエンドを起動しておくこと(.env の MANGA_BACKEND_URL で接続先を変えられる)。
"""

from __future__ import annotations

import asyncio
import base64
import io
import os
import re
import ssl
from pathlib import Path
from typing import Any

import httpx
from mcp.server.mcpserver import MCPServer
from mcp.types import ImageContent, TextContent
from PIL import Image

from . import mcp_identity, title_styles
from .db import user_files

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
# バックエンドが返す outputs/ のパスの基準(multi では MCP サーバーの利用者のフォルダ。db.UserPath)
_USER_ROOT = user_files()
# manga_reference_candidates で描いた候補(キャラID → [{path, seed}])。manga_pick_reference_candidate で番号から選ぶ
_reference_candidates: dict[int, list[dict[str, Any]]] = {}
# バックエンドは dev-ctl.ps1 の既定で https(-Http なら http)。証明書は宅内 CA(homeca)のルート
# (data/certs/home-root-ca.pem)か、scripts/make_lan_cert.py の自前の認証局(ca.crt)で確かめる
_CERT_DIR = _PROJECT_ROOT / "data" / "certs"
_CA_FILES = (_CERT_DIR / "home-root-ca.pem", _CERT_DIR / "ca.crt")
_SCHEME_FILE = _PROJECT_ROOT / "data" / "run" / "backend.scheme"


def _default_backend() -> str:
    """dev-ctl.ps1 がバックエンドを起動したときの方式(data/run/backend.scheme)。無ければ既定の http。"""
    try:
        scheme = _SCHEME_FILE.read_text(encoding="utf-8-sig").strip()
    except OSError:
        scheme = ""
    if scheme not in ("http", "https"):
        scheme = "http"
    return f"{scheme}://127.0.0.1:8000"
# 同じシードだと構図が似るので、シーンごとにこの間隔でずらす
_SEED_STEP = 37
# プリセットのうち、コマの生成設定(MangaImageSettings)に使う項目
_PRESET_KEYS = ("model", "steps", "scale", "sampler", "noise_schedule", "cfg_rescale", "complexity", "negative_prompt")
_JOB_POLL_SECONDS = 4


def _backend() -> str:
    return os.environ.get("MANGA_BACKEND_URL", _default_backend()).rstrip("/")


def _verify() -> ssl.SSLContext | bool:
    """
    https のバックエンドの証明書を、LAN の認証局(homeca のルート、無ければ自前の ca.crt)で確かめる。
    接続先は 127.0.0.1 だが、homeca の中間 CA は名前を lan / home.arpa / 192.168.0.0/24 に制限していて、
    証明書に 127.0.0.1 を入れられない。そのため、自分の PC へつなぐときだけ名前の照合を外す(発行元は確かめる)。
    """
    ca_file = next((f for f in _CA_FILES if f.exists()), None)
    if ca_file is None:
        return True
    ctx = ssl.create_default_context(cafile=str(ca_file))
    host = httpx.URL(_backend()).host
    if host in ("127.0.0.1", "localhost", "::1"):
        ctx.check_hostname = False
    return ctx


async def _call(method: str, path: str, body: Any = None, timeout: float = 120) -> Any:
    async with httpx.AsyncClient(base_url=_backend(), timeout=timeout, verify=_verify()) as client:
        try:
            # multi では MCP サーバーの利用者のセッションで呼ぶ(期限が切れていたら作り直して 1 回だけやり直す)
            response = await client.request(method, path, json=body, cookies=mcp_identity.backend_cookies())
            if response.status_code == 401 and mcp_identity.user_id() is not None:
                response = await client.request(
                    method, path, json=body, cookies=mcp_identity.backend_cookies(renew=True)
                )
        except httpx.ConnectError as exc:
            raise RuntimeError(f"バックエンド({_backend()})に接続できません。起動しているか確認してください。") from exc
    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        raise RuntimeError(f"{method} {path} が失敗しました({response.status_code}): {detail}")
    return response.json() if response.content else None


async def _call_bytes(method: str, path: str, body: Any = None, timeout: float = 600) -> bytes:
    """JSON でない応答(PDF など)を受け取る。"""
    async with httpx.AsyncClient(base_url=_backend(), timeout=timeout, verify=_verify()) as client:
        response = await client.request(method, path, json=body, cookies=mcp_identity.backend_cookies())
        if response.status_code == 401 and mcp_identity.user_id() is not None:
            response = await client.request(method, path, json=body, cookies=mcp_identity.backend_cookies(renew=True))
    if response.status_code >= 400:
        raise RuntimeError(f"{method} {path} が失敗しました({response.status_code}): {response.text[:300]}")
    return response.content


# 物語の編集画面の内容(GET /edit のシーン)を、保存(PUT /edit)に送る形にするときに写す項目
_EDIT_KEYS = ("id", "title", "text", "prompt_tags", "narration", "sfx", "page_index", "characters", "panel_size")


def _edit_item(scene: dict[str, Any]) -> dict[str, Any]:
    """GET /edit のシーンを PUT /edit の形に(決めていたセリフ・コマのネガティブ・出てはいけない物はそのまま送り直す)。"""
    item = {k: scene[k] for k in _EDIT_KEYS}
    item["dialogue"] = scene["dialogue"] if scene["dialogue_custom"] else None
    for key in ("negative_prompt", "absent_tags"):
        if key in scene:
            item[key] = scene[key]
    return item


def _script_to_edit(scene: dict[str, Any], page_index: int) -> dict[str, Any]:
    """台本の形のシーン(manga_create_scripted_story)を、PUT /edit の新しいシーンにする。"""
    actions = {int(k): v for k, v in (scene.get("character_actions") or {}).items()}
    outfits = {int(k): v for k, v in (scene.get("character_outfits") or {}).items()}
    looks = {int(k): v for k, v in (scene.get("character_appearances") or {}).items()}
    item: dict[str, Any] = {
        "id": None,
        "title": scene.get("title"),
        "text": scene.get("text") or "",
        "prompt_tags": scene.get("prompt_tags") or "",
        "narration": scene.get("narration"),
        "sfx": scene.get("sfx") or [],
        "page_index": page_index,
        "panel_size": scene.get("panel_size"),
        "dialogue": scene.get("dialogue"),
        "characters": [
            {
                "id": cid, "action_tags": actions.get(cid, ""), "outfit_tags": outfits.get(cid, ""), "state_id": None,
                "appearance_tags": looks.get(cid, ""),
            }
            for cid in scene.get("character_ids") or []
        ],
    }
    for key in ("negative_prompt", "absent_tags"):
        if scene.get(key):
            item[key] = scene[key]
    return item


async def _put_edit(story_id: int, data: dict[str, Any], scenes: list[dict[str, Any]]) -> dict[str, Any]:
    body = {
        "title": data["title"],
        "panels_per_page": data["panels_per_page"],
        "custom_pages": data["custom_pages"],
        "scenes": scenes,
    }
    return await _call("PUT", f"/api/story/{story_id}/edit", body)
async def _scene_id(scene_id: int | None, story_id: int | None, scene_index: int | None) -> int:
    """
    シーンの指定(scene_id か、story_id + scene_index(0始まり))を scene_id にする。両方渡したときは食い違いを確かめる
    (scene_id を推し量って別の物語のシーンを書き換えないように。2026-10 実機で起きた)。
    """
    if story_id is None:
        if scene_id is None:
            raise ValueError("scene_id か、story_id と scene_index を渡してください")
        if scene_index is not None:
            raise ValueError("scene_index を使うときは story_id も渡してください")
        return scene_id
    story = await _call("GET", f"/api/story/{story_id}")
    scenes = story.get("scenes") or []
    if scene_index is None:
        if scene_id is None:
            raise ValueError("story_id には scene_index(0始まり)を添えてください")
        if all(s["id"] != scene_id for s in scenes):
            raise ValueError(f"シーン {scene_id} は物語 {story_id} のシーンではありません")
        return scene_id
    found = next((s["id"] for s in scenes if s["scene_index"] == scene_index), None)
    if found is None:
        raise ValueError(f"物語 {story_id} にシーン番号 {scene_index}(0始まり)はありません(全 {len(scenes)} シーン)")
    if scene_id is not None and scene_id != found:
        raise ValueError(f"物語 {story_id} のシーン番号 {scene_index} は シーン {found} です(scene_id {scene_id} と食い違います)")
    return found


async def _overlay_preview(scene_id: int, max_size: int) -> ImageContent:
    """重ねを貼ったコマの絵(バックエンドが PNG で返す)を、縮めた JPEG にする。"""
    async with httpx.AsyncClient(base_url=_backend(), timeout=120, verify=_verify()) as client:
        response = await client.get(
            f"/api/manga-v2/scenes/{scene_id}/overlay-preview",
            params={"max_size": max_size},
            cookies=mcp_identity.backend_cookies(),
        )
    if response.status_code >= 400:
        raise RuntimeError(f"重ねの確認ができません({response.status_code}): {response.text[:300]}")
    with Image.open(io.BytesIO(response.content)) as src:
        image = src.convert("RGB")
    buf = io.BytesIO()
    image.save(buf, format="JPEG", quality=85)
    return ImageContent(type="image", data=base64.b64encode(buf.getvalue()).decode(), mime_type="image/jpeg")


def _face_grid(entries: list[dict[str, Any]], tile: int) -> ImageContent:
    """顔・表情シートの絵を、名前つきで格子に並べた1枚にする。"""
    from .manga_v2.lettering import resolve_font
    from PIL import ImageDraw, ImageFont

    tile = max(128, min(tile, 512))
    columns = min(6, max(1, len(entries)))
    rows = (len(entries) + columns - 1) // columns
    label_h = 28
    sheet = Image.new("RGB", (columns * tile, rows * (tile + label_h)), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(str(resolve_font(None)), 18)
    for index, entry in enumerate(entries):
        x, y = (index % columns) * tile, (index // columns) * (tile + label_h)
        with Image.open(_project_file(entry["path"])) as src:
            image = src.convert("RGB")
        image.thumbnail((tile, tile))
        sheet.paste(image, (x + (tile - image.width) // 2, y + label_h + (tile - image.height) // 2))
        draw.text((x + 6, y + 4), entry["label"], fill=(0, 0, 0), font=font)
    buf = io.BytesIO()
    sheet.save(buf, format="JPEG", quality=85)
    return ImageContent(type="image", data=base64.b64encode(buf.getvalue()).decode(), mime_type="image/jpeg")


def _image_content(path: Path, max_size: int) -> ImageContent:
    """画像を縮めて JPEG で返す(元の大きさだと応答が重くなる)。"""
    with Image.open(path) as src:
        image = src.convert("RGB")
    image.thumbnail((max_size, max_size))
    buf = io.BytesIO()
    image.save(buf, format="JPEG", quality=85)
    return ImageContent(type="image", data=base64.b64encode(buf.getvalue()).decode(), mime_type="image/jpeg")


def _project_file(relative: str) -> Path:
    """バックエンドが返す outputs/ 配下のパスを実ファイルにする(それ以外は拒否)。"""
    path = (_USER_ROOT / relative).resolve()
    path.relative_to((_USER_ROOT / "outputs").resolve())
    if not path.is_file():
        raise ValueError(f"ファイルが見つかりません: {relative}")
    return path


async def _export_pdf(story_id: int) -> Path:
    """合成したページを PDF にして outputs/manga/exports/ に保存し、そのパスを返す。"""
    content = await _call_bytes("POST", f"/api/manga-v2/{story_id}/download", {"format": "pdf", "contents": ["pages"]})
    story = await _call("GET", f"/api/story/{story_id}")
    name = re.sub(r'[\\/:*?"<>|\s]+', "_", (story.get("title") or "").strip())[:60] or "manga"
    folder = _USER_ROOT / "outputs" / "manga" / "exports"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"story{story_id}_{name}.pdf"
    path.write_bytes(content)
    return path


async def _wait_job(story_id: int, timeout_seconds: float) -> dict[str, Any]:
    """物語のジョブ(コマの生成など)が終わるまで待つ。"""
    elapsed = 0.0
    while True:
        job = await _call("GET", f"/api/story/{story_id}/job")
        if not job or job["status"] != "running":
            return job or {}
        if elapsed >= timeout_seconds:
            return job
        await asyncio.sleep(_JOB_POLL_SECONDS)
        elapsed += _JOB_POLL_SECONDS


async def _speaker_report(story_id: int) -> list[dict[str, Any]]:
    """話し手の判定を、読みやすい形(シーン番号・セリフ・話し手の名前)にする。"""
    scenes = await _call("GET", f"/api/manga-v2/{story_id}/speakers")
    return [
        {
            "scene_index": s["scene_index"],
            "lines": [
                f"{line['speaker_name'] or '(不明)'}: {line['text']}"
                + ("(コマにいない → ナレーションにする)" if line.get("offpanel") else "")
                for line in s["lines"]
            ],
        }
        for s in scenes
        if s["lines"]
    ]


async def _wait_model_3d(character_id: int, info: dict[str, Any], base_id: int | None, timeout_seconds: float) -> dict[str, Any]:
    """素体の 3D の仕事が終わるまで待ち、その素体の状態を返す(base_id を省くとキャラに当てた素体)。"""
    def pick(data: dict[str, Any]) -> dict[str, Any]:
        bases = data["bases"]
        return next((b for b in bases if b["base_id"] == base_id), None) or next((b for b in bases if b["assigned"]), bases[0])

    entry = pick(info)
    elapsed = 0.0
    while (entry.get("job") or {}).get("status") == "running" and elapsed < timeout_seconds:
        await asyncio.sleep(_JOB_POLL_SECONDS)
        elapsed += _JOB_POLL_SECONDS
        entry = pick(await _call("GET", f"/api/lora-dataset/character/{character_id}/model-3d"))
    return entry


async def _panel_settings(
    preset_id: int | None,
    model: str | None,
    steps: int | None,
    scale: float | None,
    cfg_rescale: float | None,
    negative_prompt: str | None,
) -> dict[str, Any]:
    """コマの生成の設定(プリセットの値に、渡した値を上書き)。"""
    settings: dict[str, Any] = {}
    if preset_id is not None:
        presets = {p["id"]: p for p in await _call("GET", "/api/image/presets")}
        if preset_id not in presets:
            raise ValueError(f"プリセット {preset_id} がありません")
        settings |= {k: v for k, v in presets[preset_id]["settings"].items() if k in _PRESET_KEYS and v is not None}
    overrides = {
        "model": model,
        "steps": steps,
        "scale": scale,
        "cfg_rescale": cfg_rescale,
        "negative_prompt": negative_prompt,
    }
    return settings | {k: v for k, v in overrides.items() if v is not None}


async def _candidate_number(scene_id: int, number: int) -> dict[str, Any]:
    """一覧の番号(1始まり)の候補。"""
    entries = await _call("GET", f"/api/manga-v2/scenes/{scene_id}/candidates")
    entry = next((e for e in entries if e["number"] == number), None)
    if entry is None:
        raise ValueError(f"候補 {number} はありません(候補は {len(entries)} 枚)")
    return entry


async def _candidate_report(scene_id: int, max_size: int) -> list[TextContent | ImageContent]:
    """コマの候補の番号・シードと、番号付きの一覧の画像(「今」はいまのコマの絵)。"""
    entries = await _call("GET", f"/api/manga-v2/scenes/{scene_id}/candidates")
    if not entries:
        return [TextContent(type="text", text="このコマの候補はありません。")]
    data = await _call_bytes("GET", f"/api/manga-v2/scenes/{scene_id}/candidates/sheet?tile={max(120, min(max_size // 3, 640))}")
    with Image.open(io.BytesIO(data)) as src:
        image = src.convert("RGB")
    image.thumbnail((max_size, max_size))
    buf = io.BytesIO()
    image.save(buf, format="JPEG", quality=85)
    lines = "\n".join(f"{e['number']}: seed {e['seed']}" for e in entries)
    return [
        TextContent(type="text", text=f"候補 {len(entries)} 枚(「今」はいまのコマの絵)。\n{lines}"),
        ImageContent(type="image", data=base64.b64encode(buf.getvalue()).decode(), mime_type="image/jpeg"),
    ]


def register_manga_tools(mcp: MCPServer) -> None:
    """漫画作成のツールを MCP サーバーに登録する。"""

    @mcp.tool()
    async def manga_list_characters() -> list[dict[str, Any]]:
        """
        キャラシートの一覧(ID・名前・容姿/服装タグ・基準シード・参照画像の有無・成人/未成年フラグ)。
        成長段階(同じ人物の年齢ごとのキャラシート)は growth_of(元のキャラの ID)・growth_label・growth_order を持つ。
        元のキャラには、その段階の一覧(stages)を付ける。巻の時期に合う段階のキャラをシーンに入れる。
        """
        characters = await _call("GET", "/api/story/characters")
        stages: dict[int, list[dict[str, Any]]] = {}
        for c in characters:
            if c.get("growth_of") is not None:
                stages.setdefault(c["growth_of"], []).append(c)
        result = []
        for c in characters:
            item = {
                "id": c["id"],
                "name": c["name"],
                "appearance_tags": c["appearance_tags"],
                "outfit_tags": c.get("outfit_tags"),
                "seed": c.get("seed"),
                "has_reference_image": bool(c.get("reference_image_path")),
                "has_back_reference_image": bool(c.get("back_reference_image_path")),
                "is_adult": c.get("is_adult", False),
                "is_minor": c.get("is_minor", False),
                "age": c.get("age"),
                "notes": c.get("notes"),
            }
            if c.get("growth_of") is not None:
                item.update(growth_of=c["growth_of"], growth_label=c.get("growth_label"), growth_order=c.get("growth_order"))
            if c["id"] in stages:
                ordered = sorted(
                    stages[c["id"]],
                    key=lambda s: (s.get("age") is None, s.get("age") or 0, s.get("growth_order") is None, s.get("growth_order") or 0),
                )
                item["stages"] = [
                    {"id": s["id"], "name": s["name"], "growth_label": s.get("growth_label"), "age": s.get("age")} for s in ordered
                ]
            result.append(item)
        return result

    @mcp.tool()
    async def manga_set_reference(
        character_id: int, story_id: int, scene_index: int, view: str = "front"
    ) -> dict[str, Any]:
        """
        生成済みのコマの絵を、キャラ参照の画像にする。view="back" なら後ろ姿のコマ(from behind・facing away・
        back view などのタグ)用の参照にする。後ろ姿の参照が無いキャラは、後ろ姿のコマで正面の参照を 0.6 倍に弱めて使う
        (正面の参照に引っ張られて、後ろ姿のはずがこちらを向きやすいため)。そのキャラ一人がうまく描けたコマを選ぶ。
        """
        if view not in ("front", "back"):
            raise ValueError("view は front か back にしてください")
        scene_id = await _scene_id(None, story_id, scene_index)
        await _call("PUT", f"/api/manga-v2/characters/{character_id}/reference", {"scene_id": scene_id, "view": view})
        return {"character_id": character_id, "view": view, "scene_id": scene_id}

    @mcp.tool()
    async def manga_reference_candidates(
        character_id: int, view: str = "front", count: int = 4, style: str = "manga", back_reference_strength: float = 0.35
    ) -> list[TextContent | ImageContent]:
        """
        キャラシートから参照画像の候補を count 枚(1〜4)描いて、番号付きの一覧で見る。NovelAI の Anlas を使う。
        view="back" なら後ろ姿のコマ用の候補(顔だけのタグを外し、後ろ向きで描く。正面の参照を
        back_reference_strength に弱めて使い、髪型・服を寄せる)。style は manga(コマと同じ)か illustration。
        気に入った番号を manga_pick_reference_candidate で登録する。
        """
        if view not in ("front", "back"):
            raise ValueError("view は front か back にしてください")
        made: list[dict[str, Any]] = []
        for _ in range(max(1, min(count, 4))):
            made += await _call(
                "POST", f"/api/manga-v2/characters/{character_id}/reference-candidates",
                {"count": 1, "style": style, "view": view, "back_reference_strength": back_reference_strength},
                timeout=300,
            )
        _reference_candidates[character_id] = made
        lines = [f"{i}: {c['path']} (seed {c['seed']})" for i, c in enumerate(made, start=1)]
        grid = _face_grid([{"path": c["path"], "label": str(i)} for i, c in enumerate(made, start=1)], 384)
        return [TextContent(type="text", text="\n".join(lines)), grid]

    @mcp.tool()
    async def manga_pick_reference_candidate(character_id: int, number: int, view: str = "front") -> dict[str, Any]:
        """
        manga_reference_candidates で描いた候補の番号(1始まり)を、キャラの参照画像にする。
        view="front" なら基準シードにも入れる。view="back" なら後ろ姿のコマ用の参照にする(基準シードは変えない)。
        """
        made = _reference_candidates.get(character_id) or []
        if not 1 <= number <= len(made):
            raise ValueError("先に manga_reference_candidates で候補を描いてください(番号は1始まり)")
        picked = made[number - 1]
        body: dict[str, Any] = {"candidate_path": picked["path"], "view": view}
        if view == "front":
            body["seed"] = picked["seed"]
        await _call("PUT", f"/api/manga-v2/characters/{character_id}/reference", body)
        return {"character_id": character_id, "view": view, "path": picked["path"]}

    @mcp.tool()
    async def manga_create_character(
        name: str,
        appearance_tags: str = "",
        outfit_tags: str | None = None,
        negative_tags: str | None = None,
        notes: str | None = None,
        is_adult: bool | None = None,
        is_minor: bool | None = None,
        growth_of: int | None = None,
        growth_label: str | None = None,
        growth_order: int | None = None,
        age: int | None = None,
        style_set_id: int | None = None,
    ) -> dict[str, Any]:
        """
        キャラシートを新しく作る(同じ名前があれば作らない)。age(歳)を入れると、18 歳未満は未成年・以上は成人になる。
        style_set_id は絵柄セット(manga_list_style_sets)。選ぶと参照画像の候補などキャラの絵がその絵柄になる。
        appearance_tags は変えない容姿(顔・髪・目)、outfit_tags はふだんの服装(シーンの character_outfits で差し替えられる。
        眼鏡のように外す場面がある物はこちらに入れる)。is_minor は未成年(性的な場面には描かない)、is_adult は成人。
        growth_of に元のキャラの ID を渡すと、その人物の成長段階(growth_label: 新生児・1歳 など、growth_order: 幼い順の番号)
        になる。元のキャラが未成年なら段階も未成年になる。
        """
        body: dict[str, Any] = {"name": name, "appearance_tags": appearance_tags}
        for key, value in (
            ("outfit_tags", outfit_tags), ("negative_tags", negative_tags), ("notes", notes), ("is_adult", is_adult),
            ("is_minor", is_minor), ("growth_of", growth_of), ("growth_label", growth_label), ("growth_order", growth_order),
            ("age", age), ("style_set_id", style_set_id),
        ):
            if value is not None:
                body[key] = value
        return await _call("POST", "/api/story/characters/new", body)

    @mcp.tool()
    async def manga_list_style_sets() -> list[dict[str, Any]]:
        """
        絵柄セットの一覧(ID・名前・強さ・忠実度・絵柄タグ・ネガティブ・そのセットのキャラ)。絵柄セットは「絵柄だけ」の
        参照画像を保存したもので、キャラに選ばせる(manga_create_character / manga_update_character の style_set_id)と、
        参照画像の候補・generate_image_tool(reference_character_id か style_set_id)がその絵柄で描く。漫画のコマには足さない。
        """
        sets = await _call("GET", "/api/style-sets")
        return [
            {k: s[k] for k in ("id", "name", "strength", "fidelity", "style_tags", "negative_tags", "notes")}
            | {"members": [{"id": m["id"], "name": m["name"]} for m in s["members"]]}
            for s in sets
        ]

    @mcp.tool()
    async def manga_update_character(character_id: int, sheet: dict[str, Any]) -> dict[str, Any]:
        """
        キャラシートを書き換える(sheet に渡した項目だけ)。項目: appearance_tags・outfit_tags・body_tags・style_tags・
        negative_tags・seed・style_set_id(絵柄セット。null でなし)・is_adult・is_minor・growth_of(null で成長段階から外す)・growth_label・growth_order・
        age(歳。入れると年齢区分はそれで決まる)。
        未成年の定義を外すこと(年齢を 18 歳以上に上げることを含む)はここではできない(コンテンツガードのパスワードが
        要るので、画面で行う)。
        """
        return await _call("PUT", f"/api/story/characters/{character_id}/sheet", sheet)

    @mcp.tool()
    async def manga_list_series() -> list[dict[str, Any]]:
        """シリーズの一覧。各巻の物語ID・タイトル・状態・シーン数・あらすじと、シリーズのメモリ(設定)を含む。"""
        return await _call("GET", "/api/series")

    @mcp.tool()
    async def manga_get_story(story_id: int) -> dict[str, Any]:
        """
        物語の中身。シーンごとに本文・作画タグ・登場キャラ・ナレーション・効果音と、コマの絵の有無を返す。
        既存の巻の作風(セリフの長さ・タグの書き方)を真似るときに読む。
        """
        story = await _call("GET", f"/api/story/{story_id}")
        panels = {p["scene_id"] for p in await _call("GET", f"/api/manga-v2/{story_id}/panels")}
        return {
            "id": story["id"],
            "title": story["title"],
            "premise": story["premise"],
            "status": story["status"],
            "panels_per_page": story["panels_per_page"],
            "compose_settings": story.get("manga_v2_compose_settings"),
            "final_image_path": story.get("final_image_path"),
            "scenes": [
                {
                    "scene_id": s["id"],
                    "scene_index": s["scene_index"],
                    "title": s["draft_title"],
                    "text": s["novelai_text"] or s["draft_text"],
                    "prompt_tags": s["draft_prompt_tags"],
                    "characters": [
                        {"id": c["id"], "name": c["name"], "action_tags": c.get("action_tags")} for c in s["characters"]
                    ],
                    "narration": s.get("narration"),
                    "sfx": s.get("sfx"),
                    "has_panel": s["id"] in panels,
                }
                for s in story["scenes"]
            ],
        }

    @mcp.tool()
    async def manga_create_collection(
        kind: str,
        character_ids: list[int],
        title: str | None = None,
        body: str | None = None,
        style_tags: str = "",
        explicit: bool = True,
        poses: list[str] | None = None,
        themes: list[str] | None = None,
        lines: bool = True,
        nipple_shape: str = "normal",
        title_style: str | None = None,
        character_nipple_shapes: dict[int, str] | None = None,
    ) -> dict[str, Any]:
        """
        下着・水着のコレクション/からかいコレクション/ヌード写真集/はだかの一日の漫画(物語)を、選んだ成人キャラで作る。
        絵は manga_generate_panels。
        kind: lingerie(下着)/ swimsuit(水着)/ tease_lingerie(からかい下着)/ tease_swimsuit(からかい水着)/
              nude(ヌード写真集。乳首・性器は描かない featureless。撮影場所ごとにポーズを演じる。explicit は足さない)/
              nude2(ヌード写真集 〜旅する素肌〜。和室・森の泉・アトリエ・夜景・砂丘。下からの構図・お尻を突き出す・表情多め)/
              nude_day(はだかの一日。休日に部屋で服を着ずに過ごす朝から夜までの24場面。乳首を描き、性器は描かない)/
              乳首を描くほかの場面集: nude_onsen(温泉旅行)/ nude_apron(裸エプロン)/ nude_atelier(ヌードモデルのアトリエ)/
              nude_seasons(季節のはだか 1〜12月)/ nude_strip(着替え。衣装ごとに少しずつ脱ぐ)/
              nude_wash(体の洗い方。陥没系の乳首なら剥いて・つまんで洗う場面が入る。乳首のアップは reference_strength 0.45 前後)
              nude_gravure(グラビア撮影会。ローレッグの水着・半ケツ・下からの見上げ・乳輪のはみ出し・部屋着の着替え・
              乳首をつまむ・はだかのスクワット。股を開く裸は手かタオルで隠す)/
              nude_pool(プールとプールサイド。縁・浮き輪・水かけ・はしご・デッキチェアなど。水着の場面の合間にトップスを
              ずらした版が来る。水着の色はキャラの順に白・黒フリル・コーラル・水色。2人以上なら並んで描く場面(横長)がある)/
              nude_lounge(下着と部屋着。寝室の下着・リビングの部屋着・朝のパジャマ・夜のベッド。場面の合間にトップスを
              ずらした版。夜は乳首をつまむ・舌を出す・よだれを垂らす。服はキャラの順に白・黒・ラベンダー・赤の下着など)/
              nude_bath(脱いでお風呂。部屋着・下着を脱ぐ・洗い場で髪と体を洗う・背中を流す・湯船のいろいろな構図(M字は手で隠す版と特徴なしの版、足を湯船の外に出して寝そべる、四つん這い。2人なら片方が覆いかぶさる)。どの場面にも舌出し版・よだれ版が続く。
              性器は描かず、湯気・泡で隠さない)・
              nude_afterbath(お風呂上がり。湯船から上がる・髪と体と股をタオルで拭く・脚と体と顔のスキンケア・しゃがむ(脚を閉じる/開いて特徴なし)・ドライヤー・牛乳・着替え(ショーツをはく/整える、後ろ姿で前屈み・食い込みを直す・お尻側の縁を直す・股の膨らみ(後頭部だけの2場面は舌出し・よだれ版なし。振り返る別版あり)、前屈みでブラのカップに収める、胸を手で支えてカップに入れる、カップを整える、後ろ姿でホック、部屋着を着る。下着・部屋着はキャラごと)。
              2人なら髪を拭いてあげる・背中にローションを塗ってあげる。どの場面にも舌出し版・よだれ版が続く)・
              evening_relax(お風呂上がりのまったり時間。部屋着でテレビ・お菓子・ゲーム・読書・うとうと。2人以上なら体を寄せ合う場面も。部屋着では胸は出さない。「下着でまったり」では同じ場面を下着で描き、胸を出した版(ブラをずらす)・舌出し版・よだれ版が続く。後ろから股の丸みが見える2場面(四つん這い・うつ伏せ)と、仰向けで股の丸みが見える3場面(脚を伸ばして開く・脚を上げて閉じる・脚を上げて開く。胸出し・舌出し・よだれ版つき)。「お尻のアップ」は顔・頭の入らないお尻と太ももだけの5ポーズ(うつ伏せ・四つん這い・膝立ちで前屈み・横向き・立って前屈み。ショーツだけ。2人以上なら並んだ1コマも。コマの生成が顔・髪のタグを外す)。続けて1人ずつ、ショーツを太ももまで下ろす・片足の太ももに掛ける・脱いで傍に置く版(うつ伏せ・立って前屈み。脚を閉じる)と、脚を開いた版(股は featureless のなめらかな丸み。四つん這い・うつ伏せ・膝立ち・立って前屈み)。「抱き合って眠る」は2人以上のときだけ、向かい合って・胸に頭をのせて・脚を絡めて・朝日の中での4構図を部屋着・下着・裸で(寝顔。裸は乳首を描き股は featureless))・
              outing_prep(お出かけの支度。起床・洗顔と歯磨き・朝ごはん・メイク・着替え(下着で服選び → お出かけ服)・トイレ(服を着て洋式に座る体勢と、服を太ももまで下ろす → 座りかける → 立ち上がる → 服を上げるを横から・便器側からの後ろ姿・お尻のアップ・股の丸み・便器の中から・便座の輪で。便座に座ったところを腰の高さから正面・上から見下ろして、足を閉じる/開く/ショーツを片足だけ通す/履いたままでも。股はなめらかな丸みだけ。排泄・性器は描かない)・ノック・靴・出発・散歩(玄関から外を歩く8場面と、玄関で靴を履く前屈みの後ろ姿を下から。タイツ越しのショーツ)・エスカレーター(下の段から見上げる・スカートの中・股下の丸み)・スカートの中(頭なしの構図でショーツを真ん中に大きく・足を閉じる/開く・お尻側・裾の外の景色がちらっと見える・スカートの中のアップと全身の差し込み。ジーンズの服はデニムのロングスカートに)。2人以上なら一緒に支度する場面も。胸は出さない。服はキャラの順にパジャマ → 下着 → 冬のお出かけ服)
              charm_poses(魅力的なポーズ。カフェ・ビーチ・桜・夜景・ソファ・紅葉・雨・プール・スタジオ・花火で服を着たポーズ(2人以上なら全員で1コマ。服は場所ごとの2着をキャラの順に交互に)と、ベッドでルームウェア・下着の胸を見せる・乳首をつまんで引っ張る・仰向けで脚を開く/脚を上げる・お尻を突き出す・うつ伏せを足の方から/足を外してお尻を大きく/振り返らず脚を開く/腰を少し上げて股の丸み。2人なら並んだ場面も。股はショーツ越しの丸みだけ)
              onsen_trip(紅葉の温泉旅行。旅館に到着・和室で浴衣・脱衣所・露天風呂へ歩く後ろ姿・かけ湯・足先・胸まで浸かる・岩に腰掛ける・背中を流す・夜の露天風呂でお酒・はだけた浴衣で布団・朝風呂の後ろ姿(2人以上なら全員で1コマ)と、1人ずつ四つん這い(POV・体の真下から・後ろの低い位置から)・女の子座りとM字開脚の舌出し/よだれ。乳首を描き、股は featureless)
              milk_farm(牧場の乳搾り。服を着て前屈み(谷間・垂れた胸の間からおへそ・四つん這い・お辞儀。乳首なし)・牛の乳搾り(2人以上なら全員で1コマ)・牛柄ビキニで自分の乳搾り(2人以上なら並んで)・2人以上なら並んで膝をついて搾乳器(前・斜め前の上/下、後ろの上/下の振り返りあり/なし)・搾乳器で四つん這い(膝をつく/膝を伸ばして横・斜め前・お尻側・POV・真下から)・尻尾付きビキニ・ボトムを脱いだM字開脚/四つん這い/うつ伏せ/干し草の上・がに股(正面・下から・後ろ・後ろの下から・真下から股を覗く)・中腰のがに股を手3通り×画角5通り・顔の前でOKサイン(笑顔/舌出し/よだれ)・後片付け・ビキニを脱いで私服に着替える(後片付けと着替え終わりは2人以上なら全員で1コマ)。乳首を描き、股は featureless)
              itchy_poses(かゆい日のポーズ集。中腰のがに股を後ろから・お尻を指が食い込むほど掴む・スカートを捲って掴む・お尻を掻く・股下の丸みを掻く(後ろから/手を後ろに回して前から)・手を前にして股を掻く/掴む・中腰/しゃがみ/四つん這い/仰向け/M字開脚/うつ伏せ・下着の中に手を入れる/ずらす/脱ぐ・股を隠さない・ショーツを片足に巻き付けて掻く/手で覆う・股にフォーカス・突っ伏し(後ろから振り返りなし/お尻を掴む/真正面の上から)。乳首なし、股は featureless、自慰・fingering は打ち消す)
        nipple_shape: はだかの一日など(nude_ で始まる場面集)の乳首の形。normal / puffy(ぷっくり)/ inverted(陥没)/ puffy_inverted(半陥没・ぷっくり)/ erect(勃起)/ ring_piercing(大きなリングピアス)/ ring_cow_tag(リングピアス・カウタグ)/ large_areolae(大きめの乳輪)/ small。
            all(全部の形)か "puffy,inverted" のようにカンマで並べると、形ごとに別の物語を作る(stories で返す)
        character_nipple_shapes: キャラごとの乳首の形({キャラID: 形})。無いキャラは nipple_shape。場面集だけ
        body: sheet(キャラシートのまま)/ slender / curvy(省略時はコレクションが slender、からかいが curvy、ヌードが sheet)
        poses: からかいのポーズのキー、nude / nude2 ならその種類のヌードのポーズのキー(nude_poses の kind)、
               nude_day などの場面集なら場面のキー(book_scenes)。省略で全部。キャラ全員がそれぞれ演じる
        themes: テーマの名前(nude / nude2 なら撮影場所の名前、nude_day などの場面集なら区切り(時間帯・季節・衣装。catalog の themes)。省略で全部)
        style_tags: 全コマの作画タグに足す画風。種類・テーマ・ポーズの一覧は manga_collection_catalog。
        title_style: 作品風テンプレートのキー(manga_title_styles)。作品タグと雰囲気を style_tags に足す
                     (衣装は場面が決めるので足さない)。
        """
        if title_style:
            style_tags = title_styles.join_tags(style_tags, title_styles.require(title_style).style_tags())
        req = {
            "kind": kind, "character_ids": character_ids, "title": title, "body": body, "style_tags": style_tags,
            "explicit": explicit, "poses": poses or [], "themes": themes or [], "lines": lines,
            "nipple_shape": nipple_shape,
            "character_nipple_shapes": {str(k): v for k, v in (character_nipple_shapes or {}).items()},
        }
        if kind.startswith("nude_") and (nipple_shape == "all" or "," in nipple_shape):
            # 形ごとに別の物語(all は全部の形)
            shapes = [] if nipple_shape == "all" else [s.strip() for s in nipple_shape.split(",") if s.strip()]
            stories = await _call("POST", "/api/collections/nipple-shapes", {**req, "nipple_shape": "normal", "nipple_shapes": shapes}, timeout=900)
            return {"stories": [{"story_id": s["id"], "title": s.get("title"), "scenes": s.get("n_scenes")} for s in stories]}
        story = await _call("POST", "/api/collections", req, timeout=600)
        return {"story_id": story["id"], "title": story.get("title"), "scenes": story.get("n_scenes")}

    @mcp.tool()
    async def manga_title_styles() -> list[dict[str, Any]]:
        """
        作品風テンプレートの一覧(ブルーアーカイブ・NIKKE・原神・ウマ娘・葬送のフリーレンなど、よく画像生成で使われる
        ゲーム/アニメの立ち絵・画面の雰囲気)。キー・作品タグ・雰囲気(look)・衣装の例(outfit)・ネガティブ・傾向(notes)。
        自作キャラに作品の絵柄・塗り・衣装の方向を借りるためのもの(既存キャラを描くものではない)。
        使い方: generate_image_tool の title_style、manga_create_collection の title_style、
        またはキャラシートの style_tags に style_tags を入れる。作品タグは作品のキャラの特徴を混ぜることがあるので、
        キャラの髪色・髪型・目のタグを強めにする。
        """
        return title_styles.catalog()

    @mcp.tool()
    async def manga_collection_catalog() -> dict[str, Any]:
        """manga_create_collection で選べる種類・テーマ・からかいのポーズ(キー)・ヌードのポーズ(nude_poses)・体つきの一覧。"""
        return await _call("GET", "/api/collections")

    @mcp.tool()
    async def manga_create_scripted_story(
        title: str,
        scenes: list[dict[str, Any]],
        premise: str | None = None,
        panels_per_page: int = 4,
        series_id: int | None = None,
        volume_no: int | None = None,
    ) -> dict[str, Any]:
        """
        台本から物語を作り、合成で使う話し手の判定結果も返す(誤りがあれば manga_update_scene で本文を直す)。

        scenes の各要素(1シーン=1コマ):
          title: 見出し(任意) / text: セリフ「…」・心の声（…）だけの行と、話し手の手がかりになる地の文
          prompt_tags: コマの作画タグ(英語の danbooru タグ。人数・表情・場所・構図。キャラの容姿はキャラシートから入る)
          character_ids: このコマに描くキャラ(コマでは名前順に左から並ぶ) / narration: ナレーション(80字まで)
          character_actions: {キャラID: そのキャラの表情・動作の英語タグ}。キャラごとのプロンプトに入るので、
              表情や仕草は prompt_tags ではなくここに書く(全体に書くと全員に付いてしまう)。
              prompt_tags には人数・場所・時間帯・構図・二人の位置関係など全体のことだけを書く
          sfx: 描き文字の効果音のリスト
          character_outfits: {キャラID: この場面の服装の英語タグ}。キャラシートのふだんの服装の代わりに使う(水着・浴衣など)
          character_appearances: {キャラID: この場面の容姿(顔・髪・目)の英語タグ}。キャラシートの容姿の代わりに使う
              (髪を下ろす など。後ろ姿のコマでは顔のタグは自動で外れる)
          dialogue: [{"text": "…", "speaker_id": キャラID か null}, …]。あれば本文の「」の代わりにこれを吹き出しにし、
              話し手を推定しない。地の文に名前が出ない話し手(幼い子など)のセリフに使う。（…）で囲むと心の声
          negative_prompt: このコマのネガティブ(ページ・物語のネガティブより優先。manga_set_negatives)
          absent_tags: このコマに出てはいけない物の英語タグ(もらう前の小物など。ネガティブに足し、確かめでも見る)
        会話のコマは、相手を見る目線(looking to the side / looking at each other など)を character_actions に書く
        (書かないと、こちらを見る絵になりやすい)。場面・時間が飛ぶときは、つなぎのコマを入れる。
        話し手は「〜が言った/〜は笑った」などの地の文・呼びかけ・会話の交互から判定する。地の文は吹き出しにならない。
        series_id と volume_no を渡すと、そのシリーズの巻にする。
        """
        body = {
            "title": title,
            "premise": premise,
            "panels_per_page": panels_per_page,
            "scenes": scenes,
            "series_id": series_id,
            "volume_no": volume_no,
        }
        story = await _call("POST", "/api/story/scripted", body)
        return {
            "story_id": story["id"],
            "scenes": [{"scene_index": s["scene_index"], "scene_id": s["id"]} for s in story["scenes"]],
            "speakers": await _speaker_report(story["id"]),
        }

    @mcp.tool()
    async def manga_update_scene(
        scene_id: int | None = None,
        title: str | None = None,
        text: str | None = None,
        prompt_tags: str | None = None,
        character_ids: list[int] | None = None,
        character_actions: dict[int, str] | None = None,
        narration: str | None = None,
        sfx: list[str] | None = None,
        character_outfits: dict[int, str] | None = None,
        character_states: dict[int, int | None] | None = None,
        negative_prompt: str | None = None,
        absent_tags: str | None = None,
        story_id: int | None = None,
        scene_index: int | None = None,
        dialogue: list[dict[str, Any]] | None = None,
        character_appearances: dict[int, str] | None = None,
    ) -> str:
        """
        シーンを手直しする(渡した項目だけ)。シーンは scene_id か、story_id + scene_index(0始まり)で指定する
        (両方渡すと食い違いを確かめる)。narration を空文字にするとナレーションを消す。
        dialogue: 吹き出しのセリフ [{"text": "…", "speaker_id": キャラID か null}, …]。[] で吹き出しを全部消す
        (text・narration を変えても、決めてあるセリフは消えない。セリフをナレーションに移すときは dialogue=[] も渡す)。
        話し手がコマにいないセリフは、合成でナレーション(名前「…」)になる。
        negative_prompt はこのコマのネガティブ(ページ・物語より優先。空文字で未設定に戻す)。
        absent_tags はこのコマに出てはいけない物(英語タグ。ネガティブに足し、manga_check_panels で確かめる)。
        character_actions(キャラID → 表情・動作の英語タグ)を変えるときは character_ids も渡す。
        character_outfits(キャラID → この場面の服装の英語タグ。空ならキャラシートのふだんの服装)と
        character_states(キャラID → 状態の ID。manga_list_scene_presets。null でふだん)、
        character_appearances(キャラID → この場面の容姿の英語タグ。空ならキャラシートの容姿)も同じ。
        絵に効く項目(prompt_tags・character_ids・character_actions・服装・状態)を変えたら manga_generate_panels で描き直す。
        """
        per_character = (character_actions, character_outfits, character_states, character_appearances)
        if any(v is not None for v in per_character) and character_ids is None:
            raise ValueError("キャラごとの項目を変えるときは character_ids も渡してください")
        scene_id = await _scene_id(scene_id, story_id, scene_index)
        fields = {"title": title, "text": text, "prompt_tags": prompt_tags}
        if any(v is not None for v in fields.values()):
            await _call("PATCH", f"/api/story/scenes/{scene_id}", {k: v for k, v in fields.items() if v is not None})
        if character_ids is not None:
            body: dict[str, Any] = {"character_ids": character_ids}
            if character_actions is not None:
                body["actions"] = character_actions
            if character_outfits is not None:
                body["outfits"] = character_outfits
            if character_states is not None:
                body["states"] = character_states
            if character_appearances is not None:
                body["appearances"] = character_appearances
            await _call("PUT", f"/api/story/scenes/{scene_id}/characters", body)
        if narration is not None:
            await _call("PUT", f"/api/manga-v2/scenes/{scene_id}/narration", {"narration": narration})
        if sfx is not None:
            await _call("PUT", f"/api/manga-v2/scenes/{scene_id}/sfx", {"sfx": sfx})
        if negative_prompt is not None:
            await _call("PATCH", f"/api/story/scenes/{scene_id}", {"negative_prompt": negative_prompt})
        if absent_tags is not None:
            await _call("PATCH", f"/api/story/scenes/{scene_id}", {"absent_tags": absent_tags})
        if dialogue is not None:
            lines = [{"text": str(line.get("text") or ""), "speaker_id": line.get("speaker_id")} for line in dialogue]
            await _call("PUT", f"/api/manga-v2/scenes/{scene_id}/dialogue", {"dialogue": lines})
        return f"シーン {scene_id} を更新しました"

    @mcp.tool()
    async def manga_apply_scene_range(
        story_id: int,
        from_scene: int,
        to_scene: int,
        character_id: int | None = None,
        state_id: int | None = None,
        clear_state: bool = False,
        outfit: str | None = None,
        absent_tags: str | None = None,
    ) -> str:
        """
        シーンの範囲(from_scene〜to_scene。ほかのツールと同じ 0 始まりのシーン番号、両端を含む)にまとめて書き込み、
        続き具合をそろえる。
        - state_id: character_id のキャラの状態(manga_list_scene_presets)。clear_state=True で状態なしに戻す
        - outfit: character_id のキャラの服装(英語タグ。空文字でふだんの服装)
        - absent_tags: 範囲の全シーンの「出てはいけない物」(例: もらう前の小物。空文字で無し)。
          描くときネガティブに足し、manga_check_panels で描かれていないかを確かめる
        状態・服装は、そのキャラが出ているシーンだけ。書き換えたら manga_generate_panels(skip_existing=False)で描き直す。
        """
        # API は画面と同じ 1 始まり
        body: dict[str, Any] = {"from_scene": from_scene + 1, "to_scene": to_scene + 1, "character_id": character_id}
        if state_id is not None or clear_state:
            body["state_id"] = None if clear_state else state_id
        if outfit is not None:
            body["outfit"] = outfit
        if absent_tags is not None:
            body["absent_tags"] = absent_tags
        result = await _call("POST", f"/api/story/{story_id}/scene-range", body)
        return f"{len(result['scene_ids'])}シーンを書き換えました(シーンID: {result['scene_ids']})"

    @mcp.tool()
    async def manga_set_negatives(
        story_id: int, story: str | None = None, pages: dict[int, str] | None = None
    ) -> dict[str, Any]:
        """
        コマを描くときのネガティブを、物語全体(story)とページごと(pages: {ページ番号(0始まり): 文})に決める。
        入れてあれば細かい方(コマ > ページ > 物語 > manga_generate_panels の negative_prompt)を使う。
        コマごとは manga_update_scene の negative_prompt。pages は丸ごと置き換える(空の辞書で全ページ消す)。
        品質・文字を描かせない・モノクロ・未成年対策のネガティブは、どれを選んでも足される。
        """
        body: dict[str, Any] = {}
        if story is not None:
            body["story"] = story
        if pages is not None:
            body["pages"] = {str(k): v for k, v in pages.items()}
        return await _call("PUT", f"/api/manga-v2/{story_id}/negatives", body)

    @mcp.tool()
    async def manga_check_speakers(story_id: int) -> list[dict[str, Any]]:
        """シーンごとの吹き出しのセリフと、合成で使う話し手の判定(しっぽの向き先)。(不明) は一番近い顔へ向く。"""
        return await _speaker_report(story_id)

    @mcp.tool()
    async def manga_generate_panels(
        story_id: int,
        scene_indexes: list[int] | None = None,
        template: str | None = None,
        color: bool = False,
        use_character_reference: bool = False,
        reference_strength: float = 1.0,
        preset_id: int | None = None,
        model: str | None = None,
        steps: int | None = None,
        scale: float | None = None,
        cfg_rescale: float | None = None,
        negative_prompt: str | None = None,
        seed_base: int | None = None,
        timeout_seconds: int = 1200,
        manga_style: bool = True,
    ) -> dict[str, Any]:
        """
        コマの絵を生成し(既にあれば描き直し)、終わるまで待つ。NovelAI の Anlas を使う。
        生成サイズはコマが入る枠の形(縦長・横長・正方形)か、manga_edit_scenes で決めたもの。

        scene_indexes: 対象のシーン番号(0始まり)。省略で全シーン。
        template: コマの形を決めるテンプレート(vertical4 / grid4 など)。省略時は前回の合成設定、無ければ grid4。
        preset_id: 画像生成のプリセット(/api/image/presets)の値を使う。model 等を渡すとそれで上書き。
        negative_prompt: 全体のネガティブ(省略時は品質タグの既定値)。
        seed_base: 渡すとシーンごとに seed_base + シーン番号×37 のシードで1コマずつ生成する
                   (省略時はキャラの基準シード→物語ごとの既定の順。基準シードだと全コマ似た構図になりやすい)。
        use_character_reference: キャラシートの参照画像を使う(V4.5 で生成、1人あたり +Anlas)。
        manga_style: False ならプロンプトの先頭に manga style を付けない(画風がイラスト寄りになる)。
        """
        story = await _call("GET", f"/api/story/{story_id}")
        indexes = sorted(scene_indexes) if scene_indexes is not None else [s["scene_index"] for s in story["scenes"]]
        settings = await _panel_settings(preset_id, model, steps, scale, cfg_rescale, negative_prompt)
        chosen = template or (story.get("manga_v2_compose_settings") or {}).get("template") or "grid4"
        base = {
            "template": chosen,
            "skip_existing": False,
            "color": color,
            "manga_style": manga_style,
            "use_character_reference": use_character_reference,
            "reference_strength": reference_strength,
        }

        # シードをずらすときと、とびとびのシーンを選んだときは1コマずつ。続いた範囲ならまとめて1回
        contiguous = indexes == list(range(indexes[0], indexes[-1] + 1)) if indexes else True
        batches = [[i] for i in indexes] if seed_base is not None or not contiguous else ([indexes] if indexes else [])
        messages: list[str] = []
        for batch in batches:
            batch_settings = dict(settings)
            if seed_base is not None:
                batch_settings["seed"] = (seed_base + batch[0] * _SEED_STEP) % 4294967296
            await _call(
                "POST",
                f"/api/manga-v2/{story_id}/panels",
                {**base, "scene_from": batch[0], "scene_to": batch[-1], "settings": batch_settings},
            )
            job = await _wait_job(story_id, timeout_seconds)
            if job.get("status") == "error":
                raise RuntimeError(f"シーン{batch[0]}〜{batch[-1]}の生成に失敗しました: {job.get('detail')}")
            if job.get("status") == "running":
                return {"status": "running", "message": f"時間内に終わりませんでした({job.get('message')})"}
            messages.append(job.get("message", ""))
        panels = await _call("GET", f"/api/manga-v2/{story_id}/panels")
        return {
            "status": "done",
            "template": chosen,
            "generated_scene_indexes": indexes,
            "messages": messages,
            "panels": [
                {"scene_index": p["scene_index"], "image_path": p["image_path"], "seed": p["seed"]}
                for p in panels
                if p["scene_index"] in indexes
            ],
        }

    @mcp.tool()
    async def manga_generate_candidates(
        story_id: int,
        scene_index: int,
        count: int = 4,
        template: str | None = None,
        color: bool = False,
        use_character_reference: bool = False,
        reference_strength: float = 1.0,
        preset_id: int | None = None,
        model: str | None = None,
        steps: int | None = None,
        scale: float | None = None,
        cfg_rescale: float | None = None,
        negative_prompt: str | None = None,
        seed: int | None = None,
        timeout_seconds: int = 1200,
        manga_style: bool = True,
        max_size: int = 1200,
    ) -> list[TextContent | ImageContent]:
        """
        1コマに候補の絵を count 枚(2〜8)描き、番号付きの一覧の画像を返す。コマの絵は変えない。
        気に入った番号を manga_pick_candidate で選ぶ(それまでの絵は候補に戻る)。Anlas は枚数分かかる。
        seed: 1枚目のシード(2枚目からは +1009 ずつ)。省略時は manga_generate_panels と同じ決め方。
        ほかの引数は manga_generate_panels と同じ。
        """
        if not 2 <= count <= 8:
            raise ValueError("count は 2〜8 にしてください")
        story = await _call("GET", f"/api/story/{story_id}")
        scene_id = await _scene_id(None, story_id, scene_index)
        settings = await _panel_settings(preset_id, model, steps, scale, cfg_rescale, negative_prompt)
        if seed is not None:
            settings["seed"] = seed % 4294967296
        chosen = template or (story.get("manga_v2_compose_settings") or {}).get("template") or "grid4"
        await _call(
            "POST",
            f"/api/manga-v2/{story_id}/panels",
            {
                "template": chosen,
                "skip_existing": False,
                "color": color,
                "manga_style": manga_style,
                "use_character_reference": use_character_reference,
                "reference_strength": reference_strength,
                "scene_from": scene_index,
                "scene_to": scene_index,
                "candidates": count,
                "settings": settings,
            },
        )
        job = await _wait_job(story_id, timeout_seconds)
        if job.get("status") == "error":
            raise RuntimeError(f"シーン{scene_index}の候補の生成に失敗しました: {job.get('detail')}")
        if job.get("status") == "running":
            return [TextContent(type="text", text=f"時間内に終わりませんでした({job.get('message')})")]
        return [TextContent(type="text", text=job.get("message", "")), *await _candidate_report(scene_id, max_size)]

    @mcp.tool()
    async def manga_view_candidates(story_id: int, scene_index: int, max_size: int = 1200) -> list[TextContent | ImageContent]:
        """コマの候補の絵を、番号付きの一覧の画像で見る(「今」はいまのコマの絵)。"""
        return await _candidate_report(await _scene_id(None, story_id, scene_index), max_size)

    @mcp.tool()
    async def manga_pick_candidate(story_id: int, scene_index: int, number: int, discard_others: bool = False) -> dict[str, Any]:
        """
        一覧の番号(1始まり)の候補をコマの絵にする。それまでの絵は候補に戻る(番号は振り直し)。
        discard_others なら残りの候補を消す(画像ファイルは残る)。選んだら manga_compose で合成し直す。
        """
        scene_id = await _scene_id(None, story_id, scene_index)
        entry = await _candidate_number(scene_id, number)
        suffix = "?discard_others=true" if discard_others else ""
        return await _call("POST", f"/api/manga-v2/scenes/{scene_id}/candidates/{entry['id']}/adopt{suffix}")

    @mcp.tool()
    async def manga_discard_candidates(story_id: int, scene_index: int, number: int | None = None) -> dict[str, Any]:
        """コマの候補を消す(number でその1枚だけ)。コマの絵はそのまま。画像ファイルは残る。"""
        scene_id = await _scene_id(None, story_id, scene_index)
        query = f"?candidate_id={(await _candidate_number(scene_id, number))['id']}" if number is not None else ""
        return await _call("DELETE", f"/api/manga-v2/scenes/{scene_id}/candidates{query}")

    @mcp.tool()
    async def manga_get_panel_image(story_id: int, scene_index: int, max_size: int = 768) -> ImageContent:
        """生成したコマの絵(吹き出しなし)を見る。構図・キャラの描き分け・不適切な描写がないかの確認用。"""
        panels = await _call("GET", f"/api/manga-v2/{story_id}/panels")
        panel = next((p for p in panels if p["scene_index"] == scene_index), None)
        if panel is None:
            raise ValueError(f"シーン{scene_index}のコマの絵はまだありません")
        return _image_content(_project_file(panel["image_path"]), max_size)

    @mcp.tool()
    async def manga_compose(
        story_id: int,
        template: str | None = None,
        max_lines_per_panel: int | None = None,
        font: str | None = None,
        text_scale: float | None = None,
        monochrome: bool | None = None,
        avoid_bodies: bool | None = None,
        last_page: str | None = None,
        show_pages: bool = True,
        page_max_size: int = 900,
    ) -> list[TextContent | ImageContent]:
        """
        コマの絵をテンプレートに嵌め、吹き出し・ナレーション・効果音を描いてページにする。
        省略した項目は前回の合成設定を使う。show_pages で全ページの画像も返す(読み味・吹き出しの確認用)。
        monochrome: True でコマの絵を白黒にしてから嵌める(モノクロの漫画。色の残ったコマのシーン番号も知らせる)。
        avoid_bodies: 吹き出しを人物の体にも掛からない所へ置く(既定 True。手で動かした吹き出しはそのまま)。
        last_page: 最後のページのコマが足りないとき。fill(少ないコマのテンプレートに切り替える。既定)/
            blank(テンプレートのマスのまま空きを余白にする)/ omake(余白に manga_make_omake のおまけ絵を置く)。
        """
        story = await _call("GET", f"/api/story/{story_id}")
        body = dict(story.get("manga_v2_compose_settings") or {})
        given = {
            "template": template,
            "max_lines_per_panel": max_lines_per_panel,
            "font": font,
            "text_scale": text_scale,
            "monochrome": monochrome,
            "avoid_bodies": avoid_bodies,
            "last_page": last_page,
        }
        body |= {k: v for k, v in given.items() if v is not None}
        result = await _call("POST", f"/api/manga-v2/{story_id}/compose", body, timeout=600)
        colored = result.get("colored_scenes") or []
        note = f"\n色の付いていたコマ(シーン{'・'.join(map(str, colored))})は白黒にして嵌めました。" if colored else ""
        content: list[TextContent | ImageContent] = [
            TextContent(
                type="text",
                text=f"{len(result['pages'])}ページを合成しました。全体: {result['final_image_path']}\n"
                + "\n".join(result["pages"])
                + note,
            )
        ]
        if show_pages:
            content.extend(_image_content(_project_file(p), page_max_size) for p in result["pages"])
        return content

    @mcp.tool()
    async def manga_make_omake(
        story_id: int,
        extra_tags: str = "",
        character_ids: list[int] | None = None,
        seed: int | None = None,
        size: str | None = None,
    ) -> list[TextContent | ImageContent]:
        """
        最後のページの空いたマスに置くおまけ絵を作る(NovelAI の Anlas を使う): 登場キャラのチビキャラがニコニコしていて、
        周りにハートが2〜3個漂う絵。全年齢で描く。生成の履歴(ギャラリー)にも残る。
        extra_tags: 足す英語のタグ(holding baby など、キャラシートに無いもの)。character_ids: 描くキャラ(省略で物語の
        登場キャラ、4人まで)。size: portrait / landscape / square(省略で最後のページに空くマスの形)。
        置くには manga_compose / manga_finish で last_page="omake" にする。作り直すと差し替わる(前の絵は残る)。
        """
        body: dict[str, Any] = {"extra_tags": extra_tags}
        if character_ids:
            body["character_ids"] = character_ids
        if seed is not None:
            body["seed"] = seed
        if size:
            body["size"] = size
        omake = await _call("POST", f"/api/manga-v2/{story_id}/omake", body, timeout=300)
        return [
            TextContent(
                type="text",
                text=f"おまけ絵を作りました: {omake['image_path']} (seed {omake['seed']}, 履歴 {omake.get('history_id')})",
            ),
            _image_content(_project_file(omake["image_path"]), 640),
        ]

    @mcp.tool()
    async def manga_set_omake(story_id: int, gallery_key: str | None = None, number: int | None = None) -> dict[str, Any]:
        """
        既にある絵をおまけ絵にする(作り直す前のおまけ絵に戻す など)。number はこの物語で作ったおまけ絵の新しい順の
        番号(1始まり。number も gallery_key も省くと一覧を返すだけ)、gallery_key はギャラリーの画像のキー
        (history:{履歴ID}:{n} など)。置くには manga_compose / manga_finish で last_page="omake" にする。
        """
        candidates = await _call("GET", f"/api/manga-v2/{story_id}/omake/candidates")
        if gallery_key is None and number is None:
            return {"candidates": [{"number": i + 1, **c} for i, c in enumerate(candidates)]}
        if gallery_key is None:
            if not 1 <= int(number or 0) <= len(candidates):
                raise ValueError(f"おまけ絵は {len(candidates)} 枚です")
            gallery_key = candidates[int(number or 1) - 1]["gallery_key"]
        return await _call("PUT", f"/api/manga-v2/{story_id}/omake", {"gallery_key": gallery_key})

    @mcp.tool()
    async def manga_set_page_layouts(story_id: int, import_id: int | None) -> dict[str, Any]:
        """
        取り込んだ作品(作品の取り込みページ / /api/manga-import)のページごとのコマ割りを、この物語のコマ割りにする。
        シーンは先頭から順に、写したページのコマに入る(足りない分はテンプレート)。import_id が null なら
        テンプレートに戻す。写したコマ割りでは、セリフの多いシーンを寄りのコマに分けない。
        コマの形が変わるので、写した後は manga_generate_panels で描き直してから manga_compose する。
        """
        return await _call("PUT", f"/api/manga-v2/{story_id}/page-layouts", {"import_id": import_id})

    @mcp.tool()
    async def manga_set_overlays(
        overlays: list[dict[str, Any]],
        scene_id: int | None = None,
        story_id: int | None = None,
        scene_index: int | None = None,
        max_size: int = 768,
    ) -> list[TextContent | ImageContent]:
        """
        コマの絵に重ねるもの(重ね)を決め、貼った絵を返す(丸ごと置き換え。空の並びで消す)。合成のたびに貼る。
        シーンは scene_id か、story_id + scene_index(0始まり)で指定する。
        AI では読める字にならない文字(命名書・手紙・看板)や、写真立てに入れる写真(別のコマの絵)に使う。
        各要素: {"kind": "text" | "panel", "quad": [[x, y]×4](左上・右上・右下・左下。コマの絵に対する割合 0〜1)}
          text: "text"(改行で列・行を分ける), "font"(フォントID), "color"("#rrggbb"), "vertical"(縦書き),
                "stroke_color", "stroke_width"(縁取り。文字の大きさに対する割合), "keep_aspect"(既定 true。文字の形を保つ)
          panel: "scene_id"(写真にする同じ物語のシーンID。story_id を渡したときは "scene_index"(0始まり)でもよい),
                 "frame"(白い縁。短い辺に対する割合)
          共通: "opacity"(0〜1)
        四隅に合わせて拡大・縮小・回転・遠近の変形をする(写真立ての枠の四隅に合わせると、斜めの写真立てにも嵌まる)。
        四隅の位置は、まず manga_get_panel_image でコマの絵を見て決める。quad を省くと、コマの絵の白い空白(写真立て・額・
        紙の枠の中)を探して合わせる("near": [x, y] でその点に近い空白。候補は manga_blank_regions)。
        写真を嵌めるなら、枠の中を白く空けて描く(作画タグに "blank photo frame, white photo" など)と見つけやすい。
        """
        scene_id = await _scene_id(scene_id, story_id, scene_index)
        if story_id is not None:
            items = []
            for overlay in overlays:
                overlay = dict(overlay)
                if "scene_index" in overlay:
                    overlay["scene_id"] = await _scene_id(overlay.get("scene_id"), story_id, overlay.pop("scene_index"))
                items.append(overlay)
            overlays = items
        await _call("PUT", f"/api/manga-v2/scenes/{scene_id}/overlays", {"overlays": overlays})
        return [
            TextContent(type="text", text=f"シーン {scene_id} に重ねを {len(overlays)} 個決めました(次の合成から貼ります)"),
            await _overlay_preview(scene_id, max_size),
        ]

    @mcp.tool()
    async def manga_preview_overlays(
        scene_id: int | None = None, story_id: int | None = None, scene_index: int | None = None, max_size: int = 768
    ) -> ImageContent:
        """コマの絵に、決めてある重ねを貼った絵を見る(吹き出しなし)。シーンは scene_id か、story_id + scene_index(0始まり)。"""
        return await _overlay_preview(await _scene_id(scene_id, story_id, scene_index), max_size)

    @mcp.tool()
    async def manga_blank_regions(
        scene_id: int | None = None, story_id: int | None = None, scene_index: int | None = None
    ) -> list[dict[str, Any]]:
        """
        コマの絵の白い空白(写真立て・額・紙などの枠の中)の四隅を、大きい順に返す({quad, area, center}。割合 0〜1)。
        manga_set_overlays の quad にそのまま使える。シーンは scene_id か、story_id + scene_index(0始まり)。
        """
        scene_id = await _scene_id(scene_id, story_id, scene_index)
        return await _call("GET", f"/api/manga-v2/scenes/{scene_id}/blank-regions")

    @mcp.tool()
    async def manga_mirror_panel(
        scene_id: int | None = None, story_id: int | None = None, scene_index: int | None = None
    ) -> str:
        """
        コマの絵を左右反転する(片側だけの髪型・持ち手・向きを、ほかのコマにそろえる)。元の絵は残り、反転した絵を
        もう一度反転すると元に戻る。重ねの四隅も一緒に反転する。人物の左右が入れ替わるので、合成して吹き出しを確かめる。
        シーンは scene_id か、story_id + scene_index(0始まり)。反映は次の manga_compose から。
        """
        scene_id = await _scene_id(scene_id, story_id, scene_index)
        result = await _call("POST", f"/api/manga-v2/scenes/{scene_id}/mirror")
        state = "左右反転しました(元の絵は残っています)" if result["mirrored"] else "元の向きに戻しました"
        return f"シーン {scene_id} の絵を{state}: {result['image_path']}"

    @mcp.tool()
    async def manga_set_growth(story_id: int, age: float | None = None, stages: dict[int, int] | None = None) -> dict[str, Any]:
        """
        この巻で使う成長段階(同じ人物の年齢ごとのキャラシート)を決める。シーンに入れたキャラがその人物(元のキャラか
        どの段階)なら、選んだ段階の見た目で描く(名前・話し手はそのまま)。
        stages: {人物のID(元のキャラ): 段階のキャラID} で直接選ぶ。age(歳)を入れると、選んでいない人物はその年齢以下で
        一番大きい段階を使う。返り値の people に、物語に出る人物ごとの段階の候補と、使う段階(chosen_id)が入る。
        決めた後に描いたコマから効く(描いてあるコマは manga_generate_panels で描き直す)。
        """
        body = {"age": age, "stages": {str(k): v for k, v in (stages or {}).items()}}
        return await _call("PUT", f"/api/manga-v2/{story_id}/growth", body)

    @mcp.tool()
    async def manga_face_sheet(
        character_id: int,
        keys: list[str] | None = None,
        group: str | None = None,
        use_reference: bool = False,
        tile_size: int = 256,
    ) -> list[TextContent | ImageContent]:
        """
        キャラシートの顔・表情シートを描き(NovelAI の Anlas を使う)、一覧の画像を返す。
        keys: 描く項目(manga_face_sheet_presets のキー)。省略なら group の項目全部。group: "angle"(顔の向き) /
        "expression"(表情) / 省略で全部。描いてある項目は描き直す。キャラの描き分けを、漫画に使う前に確かめる用。
        """
        presets = await _call("GET", "/api/lora-dataset/face-sheet/presets")
        chosen = keys or [p["key"] for p in presets if group is None or p["group"] == group]
        async with httpx.AsyncClient(base_url=_backend(), timeout=1800, verify=_verify()) as client:
            response = await client.post(
                f"/api/lora-dataset/character/{character_id}/face-sheet",
                json={"keys": chosen, "use_reference": use_reference},
                cookies=mcp_identity.backend_cookies(),
            )
        if response.status_code >= 400:
            raise RuntimeError(f"顔・表情シートを描けませんでした({response.status_code}): {response.text[:300]}")
        errors = [line for line in response.text.splitlines() if '"status": "error"' in line]
        entries = await _call("GET", f"/api/lora-dataset/character/{character_id}/face-sheet")
        shown = [e for e in entries if e["key"] in chosen and e["path"]]
        note = f"{len(shown)}/{len(chosen)} 枚を描きました" + (f"(失敗 {len(errors)} 枚)" if errors else "")
        return [TextContent(type="text", text=note), _face_grid(shown, tile_size)]

    @mcp.tool()
    async def manga_view_face_sheet(character_id: int, group: str | None = None, tile_size: int = 256) -> list[TextContent | ImageContent]:
        """描いてある顔・表情シートを一覧の画像で見る(描かない)。group: "angle" / "expression" / 省略で全部。"""
        entries = await _call("GET", f"/api/lora-dataset/character/{character_id}/face-sheet")
        shown = [e for e in entries if e["path"] and (group is None or e["group"] == group)]
        if not shown:
            return [TextContent(type="text", text="まだ描いた項目はありません(manga_face_sheet で描けます)")]
        return [TextContent(type="text", text=f"{len(shown)} 枚"), _face_grid(shown, tile_size)]

    @mcp.tool()
    async def manga_model_3d(character_id: int, base_id: int | None = None) -> dict[str, Any]:
        """
        キャラの素体の 3D モデル(漫画のポーズの参考)の状態: 作れる素体ごとの、送る絵(正面・横・後ろ)・作ったファイル・
        素体の絵との重なりのチェック・動いている仕事・描いたポーズの絵。ポーズ・カメラ・絵の種類の名前(pose_options)も返す。
        base_id を渡すと、その素体だけ。
        """
        info = await _call("GET", f"/api/lora-dataset/character/{character_id}/model-3d")
        if base_id is not None:
            info["bases"] = [b for b in info["bases"] if b["base_id"] == base_id]
        return info

    @mcp.tool()
    async def manga_make_model_3d(
        character_id: int, base_id: int | None = None, seed: int = 12345, wait: bool = True, timeout_seconds: float = 1200,
    ) -> dict[str, Any]:
        """
        素体の正面・横・後ろの絵から 3D の形を作る(Colab の GPU で 3〜6 分。notebooks/model3d_colab.ipynb を動かし、.env に
        MODEL3D_BASE_URL・MODEL3D_TOKEN を書いておく)。手元の Blender で整え、骨と人形の手を入れるところまで続けて行う。
        base_id を省くとキャラに当てた素体。wait=True なら終わるまで待って、その素体の状態を返す。
        """
        info = await _call("POST", f"/api/lora-dataset/character/{character_id}/model-3d", {"base_id": base_id, "seed": seed})
        return await _wait_model_3d(character_id, info, base_id, timeout_seconds if wait else 0)

    @mcp.tool()
    async def manga_model_3d_pose(
        character_id: int,
        pose: str,
        cameras: list[str] | None = None,
        style: str = "shade",
        base_id: int | None = None,
        tile_size: int = 384,
    ) -> list[TextContent | ImageContent]:
        """
        骨を入れた素体の 3D にポーズを当て、カメラの向きごとに漫画のコマの参考の絵を描いて、並べた画像を返す(GPU は使わない。
        1枚 3〜5 秒)。pose・cameras・style の名前は manga_model_3d の pose_options(例: pose "sit_chair"、cameras
        ["front", "three_quarter", "low"]、style "shade"(灰色の陰影)か "line"(線画風))。
        """
        cameras = cameras or ["front", "three_quarter", "side"]
        body = {"base_id": base_id, "pose": pose, "cameras": cameras, "style": style}
        info = await _call("POST", f"/api/lora-dataset/character/{character_id}/model-3d/pose", body)
        entry = await _wait_model_3d(character_id, info, base_id, 600)
        names = {f"poses/{pose}_{camera}_{style}.png": camera for camera in cameras}
        shown = []
        for item in entry["poses"]:
            if item["name"] in names:
                data = await _call_bytes(
                    "GET", f"/api/lora-dataset/character/{character_id}/model-3d/file?base_id={entry['base_id']}&name={item['name']}"
                )
                with Image.open(io.BytesIO(data)) as src:
                    shown.append((names[item["name"]], src.convert("RGB")))
        if not shown:
            raise RuntimeError(f"ポーズの絵を描けませんでした: {(entry.get('job') or {}).get('error')}")
        tile = max(128, min(tile_size, 768))
        sheet = Image.new("RGB", (tile * len(shown), round(tile * 1216 / 832)), (255, 255, 255))
        for i, (_, image) in enumerate(shown):
            image.thumbnail((tile, sheet.height))
            sheet.paste(image, (i * tile, 0))
        buf = io.BytesIO()
        sheet.save(buf, format="JPEG", quality=85)
        note = f"{pose}・{style}: " + "・".join(camera for camera, _ in shown)
        return [
            TextContent(type="text", text=note),
            ImageContent(type="image", data=base64.b64encode(buf.getvalue()).decode(), mime_type="image/jpeg"),
        ]

    @mcp.tool()
    async def manga_face_sheet_presets() -> list[dict[str, str]]:
        """顔・表情シートの項目(キー・名前・顔の向き angle か表情 expression か・足すタグ)。"""
        return await _call("GET", "/api/lora-dataset/face-sheet/presets")

    @mcp.tool()
    async def manga_set_recap(story_id: int, recap: str) -> str:
        """シリーズの巻のあらすじを付ける。次の巻を作るときの前提(これまでの話)として使われる。"""
        await _call("PUT", f"/api/series/volumes/{story_id}/recap", {"recap": recap})
        return f"物語 {story_id} のあらすじを保存しました"

    @mcp.tool()
    async def manga_list_scene_presets() -> dict[str, Any]:
        """
        シーンに使える状態(容姿を一時的に変える: 食べ過ぎでお腹が出る など)とシチュエーション(場所・服装・ポーズの
        ひとまとまり)の一覧。adult_only があるものは成人キャラにだけ使える。状態は manga_update_scene の
        character_states で、シチュエーションは manga_apply_situation でシーンに使う。
        """
        states = await _call("GET", "/api/lora-dataset/states")
        situations = await _call("GET", "/api/lora-dataset/situations")
        return {
            "states": [{k: s[k] for k in ("id", "name", "add_tags", "adult_only")} for s in states],
            "situations": [
                {k: s[k] for k in ("id", "name", "framings", "poses", "outfits", "expressions", "locations", "extra_tags", "adult_only")}
                for s in situations
            ],
        }

    @mcp.tool()
    async def manga_apply_situation(
        situation_id: int,
        scene_id: int | None = None,
        choices: dict[str, str] | None = None,
        story_id: int | None = None,
        scene_index: int | None = None,
    ) -> str:
        """
        シチュエーションのタグをシーンに書き込む(構図・場所はシーンのタグに、服装は登場キャラ全員のこの場面の服装に、
        ポーズ・表情は全員の動作に足す)。choices で軸(framings/poses/outfits/expressions/locations)ごとの値を選ぶ
        (省略した軸は最初の値)。書き込んだあとは manga_update_scene で直せる。
        シーンは scene_id か、story_id + scene_index(0始まり)。
        """
        scene_id = await _scene_id(scene_id, story_id, scene_index)
        await _call("POST", f"/api/story/scenes/{scene_id}/situation", {"situation_id": situation_id, "choices": choices or {}})
        return f"シーン {scene_id} にシチュエーションを書き込みました"

    @mcp.tool()
    async def manga_edit_scenes(story_id: int, scenes: dict[int, dict[str, Any]]) -> dict[str, Any]:
        """
        シーンごとの、1行ずつのセリフと話し手・コマの生成サイズを決める(編集画面と同じ保存。ほかの項目は変えない)。

        scenes: {シーン番号(0始まり): {"dialogue": [{"text": "…", "speaker_id": キャラID か null}, …],
                                        "panel_size": "portrait" | "landscape" | "square" | null}}
          dialogue を渡すと、本文の「」の代わりにその並びを吹き出しにする(（…）で囲むと心の声)。null で本文に戻す。
          panel_size は生成サイズ(縦長 832×1216 / 横長 1216×832 / 正方形 1024×1024)。null でコマの枠の形から自動。
        生成サイズが変わったコマの絵は描き直し待ちになる(manga_generate_panels で描き直す)。
        """
        data = await _call("GET", f"/api/story/{story_id}/edit")
        body_scenes = []
        for index, scene in enumerate(data["scenes"]):
            # 決めていたセリフ・コマのネガティブ・出てはいけない物はそのまま、本文から取り出していたものは本文のまま
            item = _edit_item(scene)
            change = scenes.get(index) or scenes.get(str(index))  # type: ignore[call-overload]
            if change:
                for key in ("dialogue", "panel_size"):
                    if key in change:
                        item[key] = change[key]
            body_scenes.append(item)
        return await _put_edit(story_id, data, body_scenes)

    @mcp.tool()
    async def manga_insert_scenes(story_id: int, after_index: int, scenes: list[dict[str, Any]]) -> dict[str, Any]:
        """
        巻の途中にシーン(コマ)を差し込む。after_index のシーンの後ろに入れる(-1 で先頭)。既存のシーンと絵はそのまま。
        scenes の各要素は manga_create_scripted_story と同じ形(title・text・prompt_tags・character_ids・character_actions・
        character_outfits・narration・sfx・dialogue・negative_prompt)。差し込んだシーンの絵は manga_generate_panels で描く。
        ページのコマ割りを決めてある巻は、コマ数が変わるので manga_save_page_layout で割り直す。
        """
        data = await _call("GET", f"/api/story/{story_id}/edit")
        current = [_edit_item(s) for s in data["scenes"]]
        if not -1 <= after_index < len(current):
            raise ValueError(f"after_index は -1〜{len(current) - 1} で指定してください")
        page = current[after_index]["page_index"] if after_index >= 0 else 0
        new = [_script_to_edit(s, page) for s in scenes]
        body_scenes = current[: after_index + 1] + new + current[after_index + 1 :]
        result = await _put_edit(story_id, data, body_scenes)
        return {**result, "inserted_scene_indexes": list(range(after_index + 1, after_index + 1 + len(new)))}

    @mcp.tool()
    async def manga_review_flow(story_id: int, apply: bool = False, limit: int = 6) -> dict[str, Any]:
        """
        台本を文章AIに読ませ、場所・時間・話題が説明なく飛ぶところ(唐突な場面転換・人物の紹介なし・回想の出入り)に
        入れる「つなぎのコマ」の案を返す。suggestions: [{after_index(0始まり), reason, scenes(台本の形)}]。
        apply=True で、案のシーンをすべて差し込む(後ろから入れるので、after_index は今の番号のまま)。案を選ぶなら
        apply=False で見てから manga_insert_scenes で入れる。差し込んだコマは manga_generate_panels で描き、
        ページのコマ割りを決めてある巻は manga_suggest_layouts などで割り直す。
        """
        result = await _call("POST", f"/api/manga-v2/{story_id}/review-flow", {"limit": limit}, timeout=300)
        suggestions = result.get("suggestions") or []
        if not apply or not suggestions:
            return {"suggestions": suggestions}
        data = await _call("GET", f"/api/story/{story_id}/edit")
        current = [_edit_item(s) for s in data["scenes"]]
        for item in sorted(suggestions, key=lambda s: s["after_index"], reverse=True):
            at = item["after_index"]
            new = [_script_to_edit(s, current[at]["page_index"]) for s in item["scenes"]]
            current = current[: at + 1] + new + current[at + 1 :]
        saved = await _put_edit(story_id, data, current)
        inserted, shift = [], 0
        for item in sorted(suggestions, key=lambda s: s["after_index"]):
            start = item["after_index"] + 1 + shift
            inserted += list(range(start, start + len(item["scenes"])))
            shift += len(item["scenes"])
        return {"suggestions": suggestions, "inserted_scene_indexes": inserted, **saved}

    @mcp.tool()
    async def manga_reorder_scenes(story_id: int, order: list[int]) -> dict[str, Any]:
        """
        シーンの並びを変える。order は今のシーン番号(0始まり)を新しい順に全部並べたもの。絵はシーンについて動く
        (入る枠の形が変わったコマは描き直し待ちになる)。
        """
        data = await _call("GET", f"/api/story/{story_id}/edit")
        current = [_edit_item(s) for s in data["scenes"]]
        if sorted(order) != list(range(len(current))):
            raise ValueError(f"order には 0〜{len(current) - 1} を1回ずつ並べてください")
        return await _put_edit(story_id, data, [current[i] for i in order])

    @mcp.tool()
    async def manga_remove_scenes(story_id: int, scene_indexes: list[int]) -> dict[str, Any]:
        """シーン(コマ)を消す。scene_indexes は今のシーン番号(0始まり)。コマの絵はこの物語から外れる(画像ファイルは残る)。"""
        data = await _call("GET", f"/api/story/{story_id}/edit")
        current = [_edit_item(s) for s in data["scenes"]]
        drop = set(scene_indexes)
        if not drop <= set(range(len(current))):
            raise ValueError(f"scene_indexes は 0〜{len(current) - 1} で指定してください")
        if len(drop) >= len(current):
            raise ValueError("全部のシーンは消せません")
        return await _put_edit(story_id, data, [s for i, s in enumerate(current) if i not in drop])

    @mcp.tool()
    async def manga_reorder_volumes(series_id: int, story_ids: list[int]) -> list[dict[str, Any]]:
        """
        シリーズの巻番号を付け直す。story_ids(シリーズの巻の物語IDをすべて)の順に 1巻・2巻… にする。
        後から作った巻を途中に入れるときは、最後の巻として作ってからこれで並べ替える。
        """
        series = await _call("PUT", f"/api/series/{series_id}/volume-order", {"story_ids": story_ids})
        return [{"volume_no": v["volume_no"], "story_id": v["story_id"], "title": v["title"]} for v in series["volumes"]]

    @mcp.tool()
    async def manga_export_pdf(story_id: int) -> str:
        """
        合成したページ(最後に合成したときの設定)を PDF にして保存し、そのパスを返す(outputs/manga/exports/)。
        先に manga_compose しておく。
        """
        return str(await _export_pdf(story_id))

    @mcp.tool()
    async def manga_finish(
        story_id: int,
        template: str | None = None,
        max_lines_per_panel: int | None = None,
        monochrome: bool | None = None,
        avoid_bodies: bool | None = None,
        last_page: str | None = None,
        reset_bubbles: bool = False,
        report_panels: bool = True,
        show_pages: bool = False,
        page_max_size: int = 900,
    ) -> list[TextContent | ImageContent]:
        """
        仕上げを1回で: 合成(manga_compose と同じ。省略した項目は前回の合成設定)→ PDF に書き出し(manga_export_pdf)→
        怪しいコマの知らせ(manga_report_panels。描き直さない)。PDF のパスとページ数・怪しいコマを返す。
        reset_bubbles: 手で動かした吹き出しの位置・大きさを消してから合成する(体を避ける自動の置き方に任せ直す)。
        last_page: 最後のページのコマが足りないとき fill / blank / omake(manga_compose と同じ)。
        show_pages で全ページの画像も返す。
        """
        if reset_bubbles:
            await _call("DELETE", f"/api/manga-v2/{story_id}/overrides")
        story = await _call("GET", f"/api/story/{story_id}")
        body = dict(story.get("manga_v2_compose_settings") or {})
        given = {
            "template": template,
            "max_lines_per_panel": max_lines_per_panel,
            "monochrome": monochrome,
            "avoid_bodies": avoid_bodies,
            "last_page": last_page,
        }
        body |= {k: v for k, v in given.items() if v is not None}
        result = await _call("POST", f"/api/manga-v2/{story_id}/compose", body, timeout=900)
        pdf = await _export_pdf(story_id)
        lines = [f"{len(result['pages'])}ページを合成し、PDF に書き出しました: {pdf}"]
        colored = result.get("colored_scenes") or []
        if colored:
            lines.append(f"色の付いていたコマ(シーン{'・'.join(map(str, colored))})は白黒にして嵌めました。")
        if report_panels:
            try:
                report = await _call("POST", f"/api/manga-v2/{story_id}/panel-report", {}, timeout=600)
            except RuntimeError as exc:
                lines.append(f"コマの確かめはできませんでした: {exc}")
            else:
                flagged = report.get("flagged") or []
                lines.append(f"怪しいコマ {len(flagged)}/{report.get('checked', 0)}")
                lines.extend(f"- シーン{f['scene_index']}(0始まり): {', '.join(f['problems'])}" for f in flagged)
        content: list[TextContent | ImageContent] = [TextContent(type="text", text="\n".join(lines))]
        if show_pages:
            content.extend(_image_content(_project_file(p), page_max_size) for p in result["pages"])
        return content

    @mcp.tool()
    async def manga_check_panels(
        story_id: int,
        max_redraws: int = 2,
        check_gaze: bool = True,
        color: bool = False,
        use_character_reference: bool = False,
        reference_strength: float = 1.0,
        template: str | None = None,
        timeout_seconds: int = 1800,
    ) -> str:
        """
        コマの絵を自動で確かめ、外れたコマを描き直して合成し直す(NovelAI の Anlas を使う)。作画タグのうち判定モデルで
        見分けられるもの(人物の有無・表情・物など)と、描く人数(三つ子・描き忘れ)を確かめ、外れたコマは描かれなかった
        タグを強めてシードを変えて描き直す(よくなったときだけ置き換える)。結果の要約を返す。
        check_gaze なら、会話のコマで人物がこちらを見ていないか(目線)も確かめる(作画タグに looking at viewer・pov が
        あるコマは除く)。シーンの absent_tags と、状態で外したタグ(シュシュ など)が描かれていないかも見る。
        color・use_character_reference・reference_strength は描いたときと同じにする。
        """
        story = await _call("GET", f"/api/story/{story_id}")
        compose = dict(story.get("manga_v2_compose_settings") or {})
        chosen = template or compose.get("template") or "grid4"
        compose["template"] = chosen
        panels = {
            "template": chosen,
            "skip_existing": False,
            "color": color,
            "use_character_reference": use_character_reference,
            "reference_strength": reference_strength,
        }
        await _call(
            "POST",
            f"/api/manga-v2/{story_id}/check-panels",
            {"panels": panels, "compose": compose, "max_redraws": max_redraws, "check_gaze": check_gaze},
        )
        job = await _wait_job(story_id, timeout_seconds)
        if job.get("status") == "error":
            raise RuntimeError(f"確かめに失敗しました: {job.get('detail')}")
        return str(job.get("message", ""))

    @mcp.tool()
    async def manga_report_panels(
        story_id: int, scene_indexes: list[int] | None = None, check_gaze: bool = False
    ) -> dict[str, Any]:
        """
        コマの絵を自動で確かめ、怪しいコマだけを返す(描き直さない・Anlas を使わない)。生成のあと、1枚ずつ見る前に使う。
        確かめるのは、作画タグ(判定モデルで見分けられるもの)・人数・absent_tags と状態で外したタグ・後ろ姿のコマ
        (from behind など)がこちらを向いていないか・1〜2人のコマで同じキャラが重複していないか。check_gaze なら
        会話のコマの目線も。肌の色の異常は判定できないので、見て確かめる。
        戻り値: {checked, flagged: [{scene_index(0始まり), problems}]}
        """
        body = {"scene_indexes": scene_indexes, "check_gaze": check_gaze}
        return await _call("POST", f"/api/manga-v2/{story_id}/panel-report", body, timeout=600)

    @mcp.tool()
    async def manga_panel_accuracy(
        story_ids: list[int], scene_indexes: list[int] | None = None, include_panels: bool = False
    ) -> dict[str, Any]:
        """
        コマの絵の精度を数字で測る(描き直さない・Anlas を使わない。1コマ数秒)。story_ids の物語をまとめて集計する。
        指定したタグ(作画タグ・動作・服装・容姿・体型。塗りのタグは除く)の、種類ごと(容姿・服・ポーズ・構図・場所・
        表情・体型・性的な描写)の的中率と、外れの多いタグ、出てはいけない物(ネガティブ・absent_tags 等)が描かれたコマ、
        年齢区分(general / sensitive / questionable / explicit)の内訳と、物語・コマの意図との食い違いを返す。
        設定(参照の強さ・塗りのタグなど)を変えた物語どうしを比べるのに使う。include_panels で1コマずつの結果も返す。
        """
        body = {"story_ids": story_ids, "scene_indexes": scene_indexes, "include_panels": include_panels}
        return await _call("POST", "/api/manga-v2/panel-accuracy", body, timeout=1800)

    @mcp.tool()
    async def manga_layout_patterns(count: int) -> list[dict[str, Any]]:
        """コマ数 count(1〜12)のページのコマ割りの候補(id・名前・分割の木)。manga_save_page_layout の tree に使う。"""
        patterns = await _call("GET", f"/api/manga-v2/layout-patterns?count={count}")
        return [{k: p[k] for k in ("id", "label", "tree")} for p in patterns]

    @mcp.tool()
    async def manga_get_page_layout(story_id: int, template: str = "grid4") -> dict[str, Any]:
        """
        ページごとのコマ割り(合成と同じ割り付け)。ページごとに、入るシーンのID・コマ数・分割の木(tree)・
        間隔と余白(gaps)・地の色と枠線(style)・重ねたコマ(floats)を返す。決めていなければ template で割り付けた結果。
        """
        view = await _call("GET", f"/api/manga-v2/{story_id}/page-layout?template={template}")
        for page in view["pages"]:
            page.pop("panels", None)
        return view

    @mcp.tool()
    async def manga_save_page_layout(story_id: int, pages: list[dict[str, Any]], template: str = "grid4") -> dict[str, Any]:
        """
        ページごとのコマ割りを保存する。シーンは読む順にコマへ入り、pages の後ろに続くシーンは template で続ける。
        保存すると合成・コマの生成サイズが従い、形が変わったコマは描き直し待ちになる(manga_generate_panels で描き直す)。

        pages の各要素: {"tree": 分割の木, "gaps": {...}, "style": {...}, "floats": [...]} か、写したページを残す {"layout": 番号}
          tree: 葉 "panel"(ふつうのコマ)か {"shape": "rect"|"ellipse"|"triangle"|"polygon", "point": "up"|"down"|"left"|"right"(三角),
                 "points": [[x, y], …](多角形、枠に対する割合), "border": false(枠線なし), "border_color": "#rrggbb",
                 "border_width": 0〜20, "z": 重なり順, "cutout": {"outline": bool, "outline_color": "#rrggbb", "outline_width": 1〜40,
                 "fit": "cover"(枠いっぱい・はみ出しは切る)|"contain"(人物全体を収め足元を下にそろえる), "fade": bool(下端をぼかす)}}、
                 分割は {"dir": "rows"(上から)|"cols"(右から左), "sizes": [割合…], "tilts": [境目の傾き -0.25〜0.25…], "items": [子…]}。
                 manga_layout_patterns の木を土台にするとよい
          gaps: {"gutter_x": 横の間隔, "gutter_y": 縦の間隔, "margin": 余白}(ピクセル。0 でコマが接する・裁ち落とし。既定 16/28/50)
          style: {"background": 地の色, "border_color": 枠線の色, "border_width": 太さ}(既定 #ffffff/#000000/4。回想は黒地に白線など)
          floats: マス目とは別に重ねて置くコマ [{"rect": [x0, y0, x1, y1](ページに対する割合), "after": 読む順でマス目の何コマ目の後ろか,
                  "z": 重なり順(既定 1。前面), 葉と同じ形・枠線・cutout}]。cutout(背景を消す)なら人物だけを見せる
        """
        return await _call("PUT", f"/api/manga-v2/{story_id}/page-layout", {"template": template, "pages": pages})

    @mcp.tool()
    async def manga_suggest_layouts(story_id: int, template: str | None = None, apply: bool = False) -> dict[str, Any]:
        """
        ページごとに、コマの絵の縦横比に合うコマ割りを探す(ページの区切りは今のまま)。ページごとに今のずれ
        (current_mismatch)と候補(tree・mismatch、小さい順)を返す。ずれ 0.4 超は絵の 3 割以上が切り落とされる
        (横長の絵を縦に細い枠へ入れると口元だけ残る など)。apply=True で、各ページを一番ずれの小さい候補にして保存する
        (今より良くなるページだけ。間隔・地の色・重ねたコマはそのまま)。保存後は manga_compose で確かめる。
        """
        story = await _call("GET", f"/api/story/{story_id}")
        chosen = template or (story.get("manga_v2_compose_settings") or {}).get("template") or "grid4"
        result = await _call("GET", f"/api/manga-v2/{story_id}/layout-suggestions?template={chosen}")
        pages = [
            {
                "page": index,
                "scene_ids": page["scene_ids"],
                "current_mismatch": page["current_mismatch"],
                "suggestions": [{k: s[k] for k in ("label", "mismatch", "tree")} for s in page["suggestions"]],
            }
            for index, page in enumerate(result["pages"])
        ]
        if not apply:
            return {"template": chosen, "pages": pages}
        view = await _call("GET", f"/api/manga-v2/{story_id}/page-layout?template={chosen}")
        body, changed = [], []
        for index, (page, current) in enumerate(zip(result["pages"], view["pages"])):
            best = page["suggestions"][0] if page["suggestions"] else None
            if best is not None and best["mismatch"] < page["current_mismatch"]:
                body.append({"tree": best["tree"], "gaps": current["gaps"], "style": current["style"], "floats": current["floats"]})
                changed.append(index)
            elif current["tree"] is not None:
                body.append({"tree": current["tree"], "gaps": current["gaps"], "style": current["style"], "floats": current["floats"]})
            else:
                body.append({"layout": current["layout"]})
        saved = await _call("PUT", f"/api/manga-v2/{story_id}/page-layout", {"template": chosen, "pages": body}) if changed else {}
        return {"template": chosen, "pages": pages, "changed_pages": changed, "stale_panels": saved.get("stale_panels", 0)}

    @mcp.tool()
    async def manga_reset_page_layout(story_id: int, template: str = "grid4") -> dict[str, Any]:
        """ページごとのコマ割りをやめて、テンプレートの割り付けに戻す。"""
        return await _call("DELETE", f"/api/manga-v2/{story_id}/page-layout?template={template}")

    @mcp.tool()
    async def manga_cutout(
        scene_id: int | None = None,
        method: str = "local",
        max_size: int = 512,
        story_id: int | None = None,
        scene_index: int | None = None,
    ) -> list[TextContent | ImageContent]:
        """
        シーンのコマの絵の背景を消した結果を作って見せる(ページのコマ割りで cutout を付けたコマに使われる)。
        method: "local"(この PC、無料。合成のときにも無ければ作る) / "novelai"(NovelAI の背景の削除。約 65 Anlas、
        Opus でも無料にならない。作ると local より優先される)。シーンは scene_id か、story_id + scene_index(0始まり)。
        """
        if method not in ("local", "novelai"):
            raise ValueError("method は local か novelai です")
        scene_id = await _scene_id(scene_id, story_id, scene_index)
        path = f"/api/manga-v2/scenes/{scene_id}/cutout" + ("/novelai" if method == "novelai" else "")
        result = await _call("POST", path, timeout=600)
        return [
            TextContent(type="text", text=f"{method} で背景を消しました: {result['preview_path']}"),
            _image_content(_project_file(result["preview_path"]), max_size),
        ]

    @mcp.tool()
    async def compose_images(
        layers: list[dict[str, Any]],
        background: str | None = None,
        width: int = 1216,
        height: int = 832,
        harmonize: bool = True,
        strength: float = 0.45,
        prompt: str | None = None,
        negative_prompt: str | None = None,
        seed: int | None = None,
        use_references: bool = True,
        max_size: int = 768,
    ) -> list[TextContent | ImageContent]:
        """
        ギャラリーの絵から人物を切り抜き、背景の絵の上に並べて1枚にする(切り抜きはこの PC、無料)。2人以上が並ぶ絵を
        1回の生成で描くと背景が消えたり向きがそろわないときに、1人ずつ描いた絵を並べるのに使う。
        layers: 人物の並び(後ろのものほど手前)。1つは {"key": "history:<履歴ID>" かギャラリーのキー, "x": 左右の真ん中
        (0〜1), "bottom": 足元(1 が下端。はみ出してよい), "height": 高さ(絵の高さに対する割合), "flip": 左右反転,
        "shadow": 足元の影}。x / bottom / height / flip / shadow は省略可(0.5 / 0.95 / 0.75 / false / true)。
        background: 背景の絵(履歴 ID なら "history:<ID>")。無ければ単色。背景は "no humans, scenery" で描いておく。
        width / height: 合成する絵の大きさ(なじませるなら 64 の倍数・1MP まで)。
        harmonize: 合成した絵を NovelAI の img2img で描き直して光と輪郭をなじませる。strength は強さ
        (0.45 が自然。0.3 はほぼ合成のまま、上げると顔・小物が描き変わる)。prompt が無ければ人物の絵のプロンプトから作り、
        use_references なら人物の絵のキャラ参照を引き継ぐ。合成した絵・なじませた絵はどちらもギャラリーに残る。
        """
        body: dict[str, Any] = {"background_key": background, "width": width, "height": height, "layers": layers}
        if harmonize:
            body["harmonize"] = {"strength": strength, "prompt": prompt, "negative_prompt": negative_prompt, "seed": seed,
                                 "use_references": use_references}
        result = await _call("POST", "/api/compose/render", body, timeout=600)
        composite = result["composite"]
        content: list[TextContent | ImageContent] = [
            TextContent(type="text", text=f"合成した絵: 履歴 {composite['history_id']}({composite['key']})"),
            _image_content(_project_file(composite["path"]), max_size),
        ]
        harmonized = result.get("harmonized")
        if harmonized:
            content.append(TextContent(
                type="text",
                text=(f"なじませた絵(強さ {harmonized['strength']}、キャラ {harmonized['characters']} 人、"
                      f"参照 {harmonized['references']} 枚): 履歴 {harmonized['history_id']}({harmonized['key']})"),
            ))
            content.append(_image_content(_project_file(harmonized["path"]), max_size))
        return content

    @mcp.tool()
    async def manga_upscale_panel(
        scene_id: int | None = None, story_id: int | None = None, scene_index: int | None = None
    ) -> str:
        """
        シーンのコマの絵を AI で2倍に拡大して残す(この PC、無料、1枚40秒ほど)。背景を消したコマ(cutout)を合成するときに
        使われ、大きく貼っても輪郭がくっきりする。シーンは scene_id か、story_id + scene_index(0始まり)。
        """
        scene_id = await _scene_id(scene_id, story_id, scene_index)
        result = await _call("POST", f"/api/manga-v2/scenes/{scene_id}/upscale", timeout=600)
        return f"拡大しました: {result['upscaled_path']}"

    @mcp.tool()
    async def manga_get_job(story_id: int) -> dict[str, Any] | None:
        """物語で動いているジョブ(コマの生成など)の状態。manga_generate_panels が時間切れのときに確かめる。"""
        return await _call("GET", f"/api/story/{story_id}/job")
