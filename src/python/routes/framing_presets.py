"""構図のプリセットの API(framing_presets.py)。一覧と、プロンプトへの当てはめ。"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from .. import framing_presets

router = APIRouter(prefix="/api/framing-presets", tags=["framing-presets"])


class ApplyFramingRequest(BaseModel):
    key: str
    prompt: str = ""
    negative: str = ""


@router.get("")
def list_framing_presets() -> list[dict[str, Any]]:
    return framing_presets.catalog()


@router.post("/apply")
def apply_framing_preset(req: ApplyFramingRequest) -> dict[str, str]:
    """プロンプトとネガティブに構図を当てはめる(顔・髪のタグを外し、寄せるタグと打ち消しを足す)。"""
    try:
        prompt, negative = framing_presets.apply(req.prompt, req.negative, req.key)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    return {"prompt": prompt, "negative": negative or ""}
