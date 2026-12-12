"""
切り抜きと合成: ギャラリーの絵から人物だけを切り抜き、背景の絵の上に並べて1枚にする。

2人以上が並ぶ絵(四つん這いで並ぶ・斜め前から並ぶなど)は、1回の生成だと背景が消えたり向きがそろわなかったり
しやすい。1人ずつ描いた絵から人物を切り抜いて背景に並べ、NovelAI の img2img で弱めに描き直すと(なじませる)、
光と輪郭がそろった1枚になる(2026-12-12 の試し描きで、強さ 0.45 が一番自然だった。0.3 はほぼ合成のまま)。

- 切り抜きはこの PC(anime_seg)で作る。コマの合成(manga_v2.cutout)と同じマスクを使い、絵の隣に残す
- 置き方は、絵の大きさに対する割合(左右の真ん中・足元・高さ)。足元に影を付けられる
- NovelAI を呼ぶのは routes/compose.py(ここは絵の処理だけ)
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFilter

from .manga_v2 import cutout
from .region_redraw import _snap

# なじませるときの既定の強さ
HARMONIZE_STRENGTH = 0.45
# 背景が無いときの色(牛舎のような暖色の暗め)
FALLBACK_BACKGROUND = (64, 52, 40)
# 影の濃さ(0〜255)と色
_SHADOW_ALPHA = 110
_SHADOW_COLOR = (40, 25, 10, 255)


@dataclass(frozen=True)
class Placement:
    """人物の置き方(合成する絵の大きさに対する割合)。"""

    # 人物の左右の真ん中(0 が左端、1 が右端)
    x: float = 0.5
    # 足元(人物の下端。1 が下端。1 より大きいと下にはみ出す)
    bottom: float = 0.95
    # 人物の高さ(絵の高さに対する割合)
    height: float = 0.75
    # 左右を反転する
    flip: bool = False
    # 足元に影を付ける
    shadow: bool = True


def figure(image_path: Path) -> Image.Image:
    """
    絵から人物だけを切り抜く(人物の外は透明、人物の範囲で切り詰める)。境目に背景の色がにじまないよう、
    縁を少し内側に削ってから軽くぼかす。人物が見つからなければ ValueError。
    """
    mask = cutout.best_mask(image_path)
    with Image.open(image_path) as opened:
        image = opened.convert("RGBA")
    edge = max(1, round(image.width / 832))
    mask = mask.resize(image.size, Image.Resampling.LANCZOS)
    mask = mask.filter(ImageFilter.MinFilter(edge * 2 + 1)).filter(ImageFilter.GaussianBlur(edge * 0.8))
    image.putalpha(mask)
    box = mask.point(lambda v: 255 if v > 24 else 0).getbbox()
    if box is None:
        raise ValueError("絵の中に人物が見つかりませんでした。")
    return image.crop(box)


def cover(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    """絵を size いっぱいに広げて、はみ出した所を切る(真ん中を残す)。"""
    scale = max(size[0] / image.width, size[1] / image.height)
    width, height = max(size[0], round(image.width * scale)), max(size[1], round(image.height * scale))
    resized = image.resize((width, height), Image.Resampling.LANCZOS)
    left, top = (width - size[0]) // 2, (height - size[1]) // 2
    return resized.crop((left, top, left + size[0], top + size[1]))


def place(canvas: Image.Image, person: Image.Image, placement: Placement) -> tuple[int, int, int, int]:
    """人物を canvas(RGBA)に貼る。貼った範囲 (左, 上, 右, 下) を返す。"""
    height = max(1, round(canvas.height * placement.height))
    width = max(1, round(person.width * height / person.height))
    picture = person.resize((width, height), Image.Resampling.LANCZOS)
    if placement.flip:
        picture = picture.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    left = round(canvas.width * placement.x - width / 2)
    bottom = round(canvas.height * placement.bottom)
    top = bottom - height
    if placement.shadow:
        shade = Image.new("L", canvas.size, 0)
        ImageDraw.Draw(shade).ellipse(
            (left + width * 0.05, bottom - height * 0.04, left + width * 0.95, bottom + height * 0.03), fill=_SHADOW_ALPHA
        )
        shade = shade.filter(ImageFilter.GaussianBlur(max(1.0, height * 0.03)))
        canvas.paste(Image.new("RGBA", canvas.size, _SHADOW_COLOR), (0, 0), shade)
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    layer.paste(picture, (left, top))
    canvas.alpha_composite(layer)
    return left, top, left + width, bottom


def render(background: Image.Image | None, size: tuple[int, int], people: list[tuple[Image.Image, Placement]]) -> Image.Image:
    """背景(無ければ単色)の上に、人物を順に重ねる(後ろのものほど手前)。"""
    if background is not None:
        canvas = cover(background.convert("RGBA"), size)
    else:
        canvas = Image.new("RGBA", size, (*FALLBACK_BACKGROUND, 255))
    for person, placement in people:
        place(canvas, person, placement)
    return canvas.convert("RGB")


_COUNT_TAG = re.compile(r"^\s*(?:\d+\s*(?:girls?|boys?)|solo|1other|multiple girls)\s*$", re.IGNORECASE)
# 背景の絵のプロンプトから外すタグ(人のいない絵として描いたときのもの)
_SCENERY_TAG = re.compile(r"^\s*(?:[\d.]+::)?(?:no humans|scenery|empty)(?:::)?\s*$", re.IGNORECASE)


def _tags(prompt: str, drop: re.Pattern[str]) -> list[str]:
    return [t.strip() for t in prompt.split(",") if t.strip() and not drop.match(t)]


def person_prompt(prompt: str) -> str:
    """人物の絵のプロンプトから人数のタグ(1girl・solo など)を外したもの。"""
    return ", ".join(_tags(prompt, _COUNT_TAG))


def harmonize_prompt(background_prompt: str, person_prompts: list[str], count: int) -> str:
    """
    なじませるときの全体のプロンプト。人数のタグ + 背景の絵のプロンプト(no humans・scenery を外す)。
    背景の絵が無い(プロンプトが無い)ときは、1枚目の人物の絵のプロンプトを使う。キャラごとの見た目は
    キャラごとのプロンプト(layer_characters)に入る。
    """
    head = "1girl, solo" if count <= 1 else f"{count}girls"
    tags = _tags(background_prompt, _SCENERY_TAG)
    if not tags:
        tags = _tags(next((p for p in person_prompts if p.strip()), ""), _COUNT_TAG)
    tags = [t for t in tags if not _COUNT_TAG.match(t)]
    return ", ".join([head, *tags])


def layer_characters(settings: list[dict[str, Any]], prompts: list[str], placements: list[Placement]) -> list[dict[str, Any]]:
    """
    人物ごとのキャラのプロンプト。元の絵にキャラのプロンプトがあればその1人目、無ければ(1人の絵で全体の
    プロンプトに見た目を書いた絵)全体のプロンプトから人数のタグを外したもの。位置は合成した絵の中の位置
    (人物の真ん中)にする。どちらも無い人物は飛ばす。
    """
    result: list[dict[str, Any]] = []
    for setting, prompt, placement in zip(settings, prompts, placements):
        found = next((c for c in setting.get("characters") or [] if str(c.get("prompt") or "").strip()), None)
        text = str(found["prompt"]) if found else person_prompt(prompt)
        if not text:
            continue
        negative = (found.get("negative") or found.get("negative_prompt") or "") if found else ""
        y = placement.bottom - placement.height / 2
        result.append({
            "prompt": text, "negative_prompt": negative,
            "position": (_snap(min(max(placement.x, 0.0), 1.0)), _snap(min(max(y, 0.0), 1.0))),
        })
    return result


def check_size(width: int, height: int) -> None:
    """NovelAI で描き直せる大きさか(64 の倍数、1MP まで)。だめなら ValueError。"""
    if width % 64 or height % 64:
        raise ValueError("幅と高さは 64 の倍数にしてください。")
    if width < 256 or height < 256 or width * height > 1024 * 1024:
        raise ValueError("大きさは 256 以上、幅×高さが 1024×1024 までにしてください。")
