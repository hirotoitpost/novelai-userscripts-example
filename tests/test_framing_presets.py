"""構図のプリセット(framing_presets.py)と、頭が入らないコマの組み立て(manga_v2.back_view_cast)。"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from python import framing_presets  # noqa: E402
from python.routes import framing_presets as framing_routes  # noqa: E402
from python.routes.manga_v2 import back_view_cast  # noqa: E402

AIRI = (
    "1girl, adult woman, 1.3::ash brown hair::, 1.2::long straight hair::, grey-blue eyes, 1.4::half-closed eyes::, "
    "gentle seductive smile, blush, 1.3::huge breasts::, 1.3::wide hips::, 1.3::thick thighs::, clover necklace"
)


def test_drop_head_tags_keeps_body_and_count() -> None:
    kept = framing_presets.drop_head_tags(AIRI + ", black choker, ear piercing, 1.3::visible fang::, white lace panties")
    assert kept == "1girl, adult woman, 1.3::huge breasts::, 1.3::wide hips::, 1.3::thick thighs::, white lace panties"


def test_apply_rear_closeup_strips_face_and_letterbox_tags() -> None:
    prompt, negative = framing_presets.apply(
        AIRI + ", lying on stomach, anime screenshot, anime coloring", "lowres", "rear_closeup")
    assert "eyes" not in prompt and "hair" not in prompt and "smile" not in prompt
    assert "anime screenshot" not in prompt and "anime coloring" in prompt
    assert "lying on stomach" in prompt and "1.7::ass focus::" in prompt and "1.6::out of frame::" in prompt
    assert negative is not None and negative.startswith("lowres") and "1.8::face::" in negative
    assert "letterboxed" in negative and "upper body" in negative
    # 構図を選ばなければそのまま
    assert framing_presets.apply("a, b", None, None) == ("a, b", None)
    with pytest.raises(ValueError):
        framing_presets.apply("a", None, "nope")


def test_is_headless_reads_weighted_tags() -> None:
    assert framing_presets.is_headless("bedroom, 1.6::out of frame::, from behind")
    assert not framing_presets.is_headless("bedroom, from behind, hand out of frame")


def test_back_view_cast_drops_head_tags_for_headless_panels() -> None:
    member = {"name": "あいり", "appearance_tags": AIRI, "body_tags": "", "outfit_tags": "glasses, white lace panties",
              "action_tags": "lying on stomach, smile", "negative_tags": "fang"}
    [cast] = back_view_cast("bedroom, 1.6::out of frame::, 1.4::from behind::", [member])
    assert "hair" not in cast["appearance_tags"] and "1.3::thick thighs::" in cast["appearance_tags"]
    assert cast["outfit_tags"] == "white lace panties" and cast["action_tags"] == "lying on stomach"
    assert cast["negative_tags"] == "fang, head, face"
    # ふつうの後ろ姿は、顔だけのタグを外して髪は残す(今までどおり)
    [back] = back_view_cast("bedroom, from behind", [member])
    assert "1.3::ash brown hair::" in back["appearance_tags"] and "eyes" not in back["appearance_tags"]
    assert back["outfit_tags"] == member["outfit_tags"]


def test_framing_presets_route() -> None:
    app = FastAPI()
    app.include_router(framing_routes.router)
    client = TestClient(app)
    listed = client.get("/api/framing-presets")
    assert [p["key"] for p in listed.json()] == ["rear_closeup"]
    applied = client.post("/api/framing-presets/apply", json={"key": "rear_closeup", "prompt": AIRI, "negative": ""}).json()
    assert "hair" not in applied["prompt"] and "1.8::head::" in applied["negative"]
    assert client.post("/api/framing-presets/apply", json={"key": "nope"}).status_code == 400
