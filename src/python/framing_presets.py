"""
構図のプリセット(framing_presets)。今は「お尻のアップ(顔・頭なし)」だけ。

「head out of frame」「ass close-up」のような寄せるタグだけでは、NovelAI は頭まで描いてしまう
(実機 2026-12-07、生成履歴 #2992〜#3048: 振り返りの顔・後頭部が残った)。決め手は次の3つだった(#3061〜#3096):
- 顔・髪のタグ(目・表情・赤面・髪色・髪の長さ、チョーカー・ピアスなど頭まわりの小物)をプロンプトから外す。
  これが残っていると、顔を描くために頭まで入れる。キャラ参照は付けたままでも顔は出ない(絵柄・下着が寄る)。
- 寄せるタグを close-up・ass focus・buttocks・out of frame・lower body にする(from below は頭まで入りやすい)。
- 頭・顔・髪をネガティブで打ち消す。anime screenshot は横長で上下に黒帯(レターボックス)を描くので外して打ち消す。

漫画のコマ(manga_v2)は、場面のタグに panel.headless_tags の語があれば、キャラの容姿・服・動作から
頭まわりのタグを外し(drop_head_tags)、HEADLESS_NEGATIVE を足す。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from . import vocabulary as vocab
from .title_styles import join_tags

# 頭が画面に入らない構図の打ち消し(漫画のコマ・画像生成で共通)。黒帯は anime screenshot の横長で出た
HEADLESS_NEGATIVE = (
    "1.8::head::, 1.8::face::, eyes, mouth, hair, back of head, looking back, looking at viewer, full body, "
    "1.6::letterboxed::, black bars, pillarboxed"
)
# 黒帯(レターボックス)を描かせる画風のタグ。頭なしの構図では外す
_LETTERBOX_TAGS = frozenset({"anime screenshot"})


@dataclass(frozen=True)
class FramingPreset:
    key: str
    label: str
    prompt: str
    negative: str
    notes: str = ""


FRAMING_PRESETS: tuple[FramingPreset, ...] = (
    FramingPreset(
        "rear_closeup",
        "お尻のアップ(顔・頭なし)",
        "1.8::close-up::, 1.7::ass focus::, 1.6::buttocks::, thighs, 1.6::out of frame::, 1.5::lower body::, "
        "1.4::from behind::",
        join_tags(HEADLESS_NEGATIVE, "shoulders, upper body, breasts, shirt"),
        "プロンプトから顔・髪・頭まわりの小物のタグを外して、お尻と太ももだけの構図にします。"
        "ポーズ(lying on stomach / on all fours / kneeling, bent forward など)と下着のタグは残ります",
    ),
)


def catalog() -> list[dict[str, Any]]:
    return [{"key": p.key, "label": p.label, "prompt": p.prompt, "negative": p.negative, "notes": p.notes}
            for p in FRAMING_PRESETS]


def require(key: str) -> FramingPreset:
    for preset in FRAMING_PRESETS:
        if preset.key == key:
            return preset
    raise ValueError(f"構図のプリセットは {', '.join(p.key for p in FRAMING_PRESETS)} のどれかにしてください。")


def _plain(tag: str) -> str:
    from .character_sheet import _plain as plain

    return plain(tag)


def _words(tag: str) -> set[str]:
    return set(_plain(tag).replace("(", " ").replace(")", " ").replace("-", " ").split())


def is_head_tag(tag: str) -> bool:
    """頭・顔・髪に効くタグか(目・表情・髪・チョーカーやピアスなど頭まわりの小物)。"""
    words = _words(tag)
    return bool(words & (vocab.words("sheet.face_only_words") | vocab.words("panel.head_words")))


def drop_head_tags(tags: str | None) -> str:
    """タグの列から頭・顔・髪に効くタグを外す(体型・服・ポーズ・人数は残す)。"""
    return ", ".join(t.strip() for t in (tags or "").split(",") if t.strip() and not is_head_tag(t))


def is_headless(*tag_lists: str | None) -> bool:
    """頭が画面に入らない構図か(タグ1つがまるごと panel.headless_tags の語のとき)。"""
    marks = vocab.words("panel.headless_tags")
    return any(_plain(t) in marks for tags in tag_lists for t in (tags or "").split(",") if t.strip())


def drop_letterbox_tags(tags: str) -> str:
    """黒帯(レターボックス)を描かせる画風のタグ(anime screenshot)を外す。頭なしの構図で使う。"""
    return ", ".join(t.strip() for t in (tags or "").split(",") if t.strip() and _plain(t) not in _LETTERBOX_TAGS)


def apply(prompt: str, negative: str | None, key: str | None) -> tuple[str, str | None]:
    """
    プロンプトに構図のプリセットを足す(key が無ければそのまま)。頭なしの構図なので、プロンプトの
    顔・髪のタグと黒帯の出る画風のタグ(anime screenshot)を外す。
    """
    if not key:
        return prompt, negative
    preset = require(key)
    kept = ", ".join(t.strip() for t in (prompt or "").split(",")
                     if t.strip() and not is_head_tag(t) and _plain(t) not in _LETTERBOX_TAGS)
    return join_tags(kept, preset.prompt), join_tags(negative or "", preset.negative) or None
