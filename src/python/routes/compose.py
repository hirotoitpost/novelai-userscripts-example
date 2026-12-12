"""
切り抜きと合成(image_compose.py)の API。

- POST /api/compose/cutout: ギャラリーの絵から人物だけを切り抜いた絵(透明 PNG)を返す(この PC、無料)
- POST /api/compose/render: 背景の絵の上に人物を並べて1枚にし、ギャラリーに残す。harmonize を付けると、
  その絵を NovelAI の img2img で弱めに描き直して(なじませて)、それもギャラリーに残す
"""

from __future__ import annotations

import asyncio
import base64
import io
import json
from typing import Any, Optional

from fastapi import APIRouter, HTTPException
from novelai.types import GenerateImageParams
from PIL import Image
from pydantic import BaseModel, Field, ValidationError

from .. import image_compose
from ..db import get_connection
from ..models import GenerateImageRequest
from .image import ClientDep, _build_kwargs, _guard_image, _http_status, _pil_to_b64, _png_bytes, save_generation

router = APIRouter(prefix="/api/compose", tags=["compose"])

# なじませるときに付けるキャラ参照の数の上限(多いと Anlas がかかる・効きが弱まる)
_MAX_REFERENCES = 4
# 切り抜きを返すときの長い辺の上限(画面で並べるため。合成には元の大きさを使う)
_PREVIEW_MAX = 1024


class CutoutRequest(BaseModel):
    key: str = Field(min_length=1, description="ギャラリーの画像のキー(file:<パス> も可)")


class LayerRequest(BaseModel):
    key: str = Field(min_length=1)
    x: float = Field(0.5, ge=-0.5, le=1.5)
    bottom: float = Field(0.95, ge=0.0, le=1.5)
    height: float = Field(0.75, gt=0.0, le=2.0)
    flip: bool = False
    shadow: bool = True


class HarmonizeRequest(BaseModel):
    strength: float = Field(image_compose.HARMONIZE_STRENGTH, ge=0.05, le=0.9)
    # 無ければ人物の絵のプロンプトから作る(image_compose.harmonize_prompt)
    prompt: Optional[str] = None
    negative_prompt: Optional[str] = None
    seed: Optional[int] = Field(None, ge=0, le=4294967295)
    # 人物の絵を描いたときのキャラ参照を引き継ぐ
    use_references: bool = True


class RenderRequest(BaseModel):
    # 背景の絵(無ければ単色)
    background_key: Optional[str] = None
    width: int = Field(1216, ge=256, le=2048)
    height: int = Field(832, ge=256, le=2048)
    # 後ろのものほど手前
    layers: list[LayerRequest] = Field(min_length=1, max_length=6)
    harmonize: Optional[HarmonizeRequest] = None


def _full_key(key: str) -> str:
    """"history:<履歴ID>"(ファイル名なし)なら、その履歴の1枚目のキーにする(MCP から履歴 ID で指せるように)。"""
    from .library import _history_key

    parts = key.split(":")
    if len(parts) != 2 or parts[0] != "history" or not parts[1].isdigit():
        return key
    conn = get_connection()
    try:
        row = conn.execute("SELECT image_paths FROM generation_history WHERE id = ?", (int(parts[1]),)).fetchone()
    finally:
        conn.close()
    paths = json.loads(row["image_paths"] or "[]") if row else []
    return _history_key(int(parts[1]), paths[0]) if paths else key


def _load(key: str) -> tuple[Any, Any, bytes]:
    """ギャラリーの画像(GalleryImage)・実ファイル・中身。無ければ 404。"""
    from .library import _served_path, find_image

    item = find_image(_full_key(key))
    if item is None:
        raise HTTPException(status_code=404, detail=f"画像が見つかりません: {key}")
    path = _served_path(item.path)
    return item, path, path.read_bytes()


def _saved_key(entry_id: int) -> tuple[str, str]:
    from .library import _history_key

    conn = get_connection()
    try:
        row = conn.execute("SELECT image_paths FROM generation_history WHERE id = ?", (entry_id,)).fetchone()
    finally:
        conn.close()
    path = json.loads(row["image_paths"])[0]
    return _history_key(entry_id, path), path


def _references(keys: list[str]) -> list[dict[str, Any]]:
    """人物の絵を描いたときのキャラ参照(同じ画像は1つに)。ギャラリーの生成履歴の絵だけ。"""
    from .library import _served_path

    found: list[dict[str, Any]] = []
    seen: set[str] = set()
    conn = get_connection()
    try:
        for key in keys:
            if not key.startswith("history:"):
                continue
            row = conn.execute(
                "SELECT character_references FROM generation_history WHERE id = ?", (int(key.split(":")[1]),)
            ).fetchone()
            for ref in json.loads(row["character_references"] or "[]") if row else []:
                path = ref.get("image_path")
                if not path or path in seen:
                    continue
                try:
                    data = _served_path(path).read_bytes()
                except HTTPException:
                    continue
                seen.add(path)
                found.append({
                    "image": base64.b64encode(data).decode(), "type": ref.get("type") or "character",
                    "fidelity": ref.get("fidelity", 1.0), "strength": ref.get("strength", 0.5),
                })
    finally:
        conn.close()
    return found[:_MAX_REFERENCES]


@router.get("/item")
async def image_item(key: str) -> dict[str, Any]:
    """合成に使う画像のキー・パス・大きさ("history:<履歴ID>" のキーも、ギャラリーのキーに直して返す)。"""
    item, _, _ = _load(key)
    return {"key": item.key, "path": item.path, "width": item.width, "height": item.height, "adult": getattr(item, "adult", False)}


@router.post("/cutout")
async def cutout_image(req: CutoutRequest) -> dict[str, Any]:
    """ギャラリーの絵から人物だけを切り抜く(透明 PNG の base64。人物の範囲で切り詰めたもの)。"""
    _, path, _ = _load(req.key)
    try:
        person = await asyncio.to_thread(image_compose.figure, path)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    width, height = person.size
    preview = person.copy()
    preview.thumbnail((_PREVIEW_MAX, _PREVIEW_MAX))
    buf = io.BytesIO()
    preview.save(buf, "PNG")
    return {"key": req.key, "width": width, "height": height, "image": base64.b64encode(buf.getvalue()).decode()}


@router.post("/render")
async def render_image(req: RenderRequest, client: ClientDep) -> dict[str, Any]:
    """
    背景の上に人物を並べた絵を作ってギャラリーに残す(key・path を返す)。harmonize があれば、その絵を NovelAI の
    img2img でなじませた絵も作って残す(合成した絵を元にした画像として記録する)。
    """
    size = (req.width, req.height)
    if req.harmonize is not None:
        try:
            image_compose.check_size(*size)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc))
    from ..nai_metadata import generation_settings

    people: list[tuple[Image.Image, image_compose.Placement]] = []
    settings: list[dict[str, Any]] = []
    prompts: list[str] = []
    for layer in req.layers:
        item, path, data = _load(layer.key)
        with Image.open(io.BytesIO(data)) as opened:
            source = opened.convert("RGB")
        # 未成年キャラの安全対策(画質向上と同じ判定)。NovelAI で描き直すときも、合成だけのときも同じ
        await asyncio.to_thread(_guard_image, data, item.prompt, source, item.key)
        try:
            person = await asyncio.to_thread(image_compose.figure, path)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=f"{layer.key}: {exc}")
        placement = image_compose.Placement(layer.x, layer.bottom, layer.height, layer.flip, layer.shadow)
        people.append((person, placement))
        setting = generation_settings(data) or {}
        settings.append(setting)
        prompts.append(str(setting.get("prompt") or item.prompt or ""))
    background = None
    background_prompt = ""
    if req.background_key:
        bg_item, _, data = _load(req.background_key)
        with Image.open(io.BytesIO(data)) as opened:
            background = opened.convert("RGB")
        background_prompt = str((generation_settings(data) or {}).get("prompt") or bg_item.prompt or "")
    composite = await asyncio.to_thread(image_compose.render, background, size, people)

    prompt = image_compose.harmonize_prompt(background_prompt, prompts, len(people))
    record = GenerateImageRequest(prompt=f"[合成] {prompt}", size=list(size))
    saved = save_generation(record, [_png_bytes(composite)], source_key=_full_key(req.layers[0].key))
    key, path = _saved_key(saved["id"])
    result: dict[str, Any] = {"composite": {"key": key, "path": path, "history_id": saved["id"]}, "harmonized": None}
    if req.harmonize is None:
        return result

    options = req.harmonize
    references = _references([_full_key(layer.key) for layer in req.layers]) if options.use_references else []
    placements = [placement for _, placement in people]
    fields: dict[str, Any] = {
        "prompt": options.prompt or prompt,
        "negative_prompt": options.negative_prompt or next((s.get("negative_prompt") for s in settings if s.get("negative_prompt")), None),
        "size": list(size),
        # 28 ステップまでなら Opus で Anlas がかからない
        "steps": 28,
        "seed": options.seed,
        "i2i": {"image": base64.b64encode(_png_bytes(composite)).decode(), "strength": options.strength, "noise": 0.0,
                "seed": options.seed},
        "characters": image_compose.layer_characters(settings, prompts, placements) or None,
        "character_references": references or None,
    }
    try:
        gen = GenerateImageRequest(**fields)
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    try:
        generated = await client.image.generate(GenerateImageParams(**_build_kwargs(gen)))
    except Exception as exc:
        raise HTTPException(status_code=_http_status(exc), detail=str(exc))
    images = [base64.b64decode(b) for b in _pil_to_b64(generated, "png")]
    harmonized = save_generation(gen, images, based_on=saved["id"], source_key=key)
    h_key, h_path = _saved_key(harmonized["id"])
    result["harmonized"] = {
        "key": h_key, "path": h_path, "history_id": harmonized["id"], "strength": options.strength,
        "prompt": gen.prompt, "characters": len(gen.characters or []), "references": len(references),
    }
    return result
