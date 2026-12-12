"""
切り抜きと合成(image_compose と /api/compose)のテスト。切り抜きのモデル・判定モデル・画像生成は差し替える。

実行方法:
  uv run pytest tests/test_image_compose.py -v
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from python import db, image_compose  # noqa: E402
from python.image_compose import Placement  # noqa: E402


def _person_picture(path: Path) -> None:
    """白い背景の真ん中に赤い四角(人物の代わり)。"""
    image = Image.new("RGB", (200, 300), "white")
    ImageDraw.Draw(image).rectangle((50, 60, 149, 279), fill="red")
    image.save(path)


def _fake_mask(path: Path) -> Image.Image:
    """赤い所を人物とみなすマスク(anime_seg の代わり)。"""
    with Image.open(path) as opened:
        rgb = opened.convert("RGB")
    return Image.eval(rgb.split()[1], lambda g: 255 if g < 128 else 0)


def test_figure_trims_to_the_person(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "p.png"
    _person_picture(path)
    monkeypatch.setattr(image_compose.cutout, "best_mask", _fake_mask)
    person = image_compose.figure(path)
    # 縁を少し削るので、四角(100x220)より少し小さい
    assert 95 <= person.width <= 100 and 215 <= person.height <= 220
    assert person.mode == "RGBA" and person.getpixel((person.width // 2, person.height // 2)) == (255, 0, 0, 255)
    # 人物が無ければエラー
    Image.new("RGB", (50, 50), "white").save(tmp_path / "empty.png")
    with pytest.raises(ValueError):
        image_compose.figure(tmp_path / "empty.png")


def test_render_places_people_by_ratio() -> None:
    person = Image.new("RGBA", (100, 200), (255, 0, 0, 255))
    background = Image.new("RGB", (600, 400), (0, 0, 255))
    out = image_compose.render(background, (1200, 800), [(person, Placement(x=0.25, bottom=1.0, height=0.5, shadow=False))])
    assert out.size == (1200, 800)
    # 高さ 400、幅 200、真ん中が x=300、足元が下端
    assert out.getpixel((300, 700)) == (255, 0, 0) and out.getpixel((300, 300)) == (0, 0, 255)
    assert out.getpixel((150, 700)) == (0, 0, 255) and out.getpixel((205, 700)) == (255, 0, 0)
    # 背景が無ければ単色。左右反転・影
    half = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
    half.paste((0, 255, 0, 255), (0, 0, 50, 100))
    flipped = image_compose.render(None, (400, 400), [(half, Placement(x=0.5, bottom=0.5, height=0.25, flip=True, shadow=True))])
    assert flipped.getpixel((5, 5)) == image_compose.FALLBACK_BACKGROUND
    assert flipped.getpixel((220, 150)) == (0, 255, 0) and flipped.getpixel((180, 150)) != (0, 255, 0)
    assert flipped.getpixel((200, 201)) != image_compose.FALLBACK_BACKGROUND  # 足元の影


def test_harmonize_prompt_and_characters() -> None:
    # 全体は人数 + 背景のプロンプト(人のいない絵のタグを外す)。背景が無ければ1枚目の人物の絵
    assert image_compose.harmonize_prompt("1.6::no humans::, scenery, barn, hay", ["1girl, solo, red hair"], 2) == "2girls, barn, hay"
    assert image_compose.harmonize_prompt("", ["", "solo, park"], 1) == "1girl, solo, park"
    # キャラのプロンプトがあればそれ、無ければ全体のプロンプトから人数のタグを外したもの
    settings = [{"characters": [{"prompt": "girl A", "negative": "fang"}]}, {}, {}]
    prompts = ["2girls, x", "", "1girl, solo, girl C, barn"]
    placements = [Placement(x=0.3, bottom=0.9, height=0.6), Placement(), Placement(x=0.72, bottom=1.2, height=0.8)]
    assert image_compose.layer_characters(settings, prompts, placements) == [
        {"prompt": "girl A", "negative_prompt": "fang", "position": (0.3, 0.7)},
        {"prompt": "girl C, barn", "negative_prompt": "", "position": (0.7, 0.7)},
    ]
    image_compose.check_size(1216, 832)
    for size in ((1200, 832), (1280, 1024)):
        with pytest.raises(ValueError):
            image_compose.check_size(*size)


def _gallery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[int, int, int]:
    """生成履歴に人物の絵2枚(1枚目はキャラ参照つき)と背景を入れて、その履歴 ID を返す。"""
    from python.routes import image, library

    monkeypatch.setattr(db, "_DB_PATH", tmp_path / "app.db")
    monkeypatch.setattr(library, "_PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(image, "_HISTORY_DIR", tmp_path / "outputs" / "history")
    history = tmp_path / "outputs" / "history"
    history.mkdir(parents=True)
    _person_picture(history / "a.png")
    _person_picture(history / "b.png")
    Image.new("RGB", (64, 64), "red").save(history / "ref.png")
    Image.new("RGB", (1216, 832), (0, 0, 255)).save(history / "bg.png")
    ids = []
    conn = db.get_connection()
    try:
        for name, prompt, refs in (
            ("a.png", "1girl, solo, barn", [{"image_path": "outputs/history/ref.png", "type": "character", "fidelity": 1.0,
                                             "strength": 0.5}]),
            ("b.png", "1girl, solo, barn", None),
            ("bg.png", "no humans, scenery, barn", None),
        ):
            row = db.record_generation(
                conn, prompt=prompt, negative_prompt=None, model="nai-diffusion-4-5-full", size="[200, 300]", steps=28,
                scale=5.0, seed=1, chunk_ids=[], image_paths=[f"outputs/history/{name}"], character_references=refs,
            )
            ids.append(row["id"])
    finally:
        conn.close()
    monkeypatch.setattr(library, "_served_path", lambda path: tmp_path / path)
    monkeypatch.setattr("python.image_tagger.tag_image", lambda img: [])
    monkeypatch.setattr(image_compose.cutout, "best_mask", _fake_mask)
    return ids[0], ids[1], ids[2]


def _client(seen: list):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from python.client import get_client
    from python.routes import compose

    class FakeImage:
        async def generate(self, params):
            seen.append(params)
            return [Image.new("RGB", params.size, "green")]

    class FakeClient:
        image = FakeImage()

    app = FastAPI()
    app.include_router(compose.router)
    app.dependency_overrides[get_client] = lambda: FakeClient()
    return TestClient(app)


def test_cutout_api_returns_a_transparent_png(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    a, _, _ = _gallery(tmp_path, monkeypatch)
    client = _client([])
    res = client.post("/api/compose/cutout", json={"key": f"history:{a}"})
    assert res.status_code == 200, res.text
    assert 95 <= res.json()["width"] <= 100
    assert client.post("/api/compose/cutout", json={"key": "history:999"}).status_code == 404
    # 履歴 ID だけのキーも、ギャラリーのキーとパスに直す
    item = client.get(f"/api/compose/item?key=history:{a}").json()
    assert item["key"] == f"history:{a}:a.png" and item["path"] == "outputs/history/a.png"


def test_render_saves_composite_and_harmonized(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    a, b, bg = _gallery(tmp_path, monkeypatch)
    seen: list = []
    client = _client(seen)
    layers = [{"key": f"history:{a}", "x": 0.3, "height": 0.7}, {"key": f"history:{b}", "x": 0.7, "height": 0.7, "flip": True}]
    # 合成だけ: NovelAI を呼ばず、合成した絵をギャラリーに残す
    res = client.post("/api/compose/render", json={"background_key": f"history:{bg}", "layers": layers})
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["harmonized"] is None and not seen
    with Image.open(tmp_path / body["composite"]["path"]) as made:
        assert made.size == (1216, 832) and made.convert("RGB").getpixel((5, 5)) == (0, 0, 255)
    # なじませる: img2img で、2人分のキャラのプロンプト(なし)・1枚目のキャラ参照を引き継ぐ
    res = client.post("/api/compose/render", json={
        "background_key": f"history:{bg}", "layers": layers, "harmonize": {"strength": 0.45, "seed": 5},
    })
    assert res.status_code == 200, res.text
    body = res.json()
    params = seen[0]
    assert params.i2i is not None and params.i2i.strength == 0.45 and params.seed == 5
    assert params.prompt == "2girls, barn" and len(params.character_references) == 1
    assert [c.prompt for c in params.characters] == ["barn", "barn"]
    assert body["harmonized"]["references"] == 1
    # なじませた絵は、合成した絵を元にした画像として残る
    conn = db.get_connection()
    try:
        row = conn.execute("SELECT based_on_id FROM generation_history WHERE id = ?", (body["harmonized"]["history_id"],)).fetchone()
    finally:
        conn.close()
    assert row["based_on_id"] == body["composite"]["history_id"]
    # 大きさが 64 の倍数でなければ、なじませられない
    bad = client.post("/api/compose/render", json={"layers": layers, "width": 1200, "harmonize": {}})
    assert bad.status_code == 422
    assert json.loads(bad.text)["detail"].startswith("幅と高さ")
