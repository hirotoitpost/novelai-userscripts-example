"""
下着・水着のコレクション/からかいコレクションのテンプレート(collection_templates.py)と、
好きなキャラで物語にする API(/api/collections)のテスト。NovelAI には接続しない。

実行方法:
  uv run pytest tests/test_collections.py -v
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from python import db  # noqa: E402
from python.collection_templates import TEASE_POSES, CollectionOptions, build_collection  # noqa: E402
from python.models import ScriptedStoryRequest  # noqa: E402
from python.routes import collections as collection_routes  # noqa: E402

PAIR = [{"id": 1, "name": "しらね"}, {"id": 2, "name": "あかね"}]


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(db, "_DB_PATH", tmp_path / "app.db")
    app = FastAPI()
    app.include_router(collection_routes.router)
    with TestClient(app) as test_client:
        yield test_client


def _character(name: str, age: int | None) -> int:
    conn = db.get_connection()
    try:
        character = db.save_character(conn, name, "1girl, silver hair")
        if age is not None:
            db.update_character_sheet(conn, character["id"], {"age": age})
        return character["id"]
    finally:
        conn.close()


def test_tease_collection_gives_every_pose_to_every_character() -> None:
    script = build_collection(PAIR, CollectionOptions(kind="tease_lingerie"))
    scenes = script["scenes"]
    # 最初と最後のみんなのコマ + ポーズ × キャラ
    assert len(scenes) == 2 + len(TEASE_POSES) * 2
    solo = scenes[1:-1]
    for pose in TEASE_POSES:
        cast = [s["character_ids"][0] for s in solo if s["narration"].startswith(pose.label + "　")]
        assert cast == [1, 2], pose.key
    # 台本の形として通る(セリフの話し手はコマにいるキャラ)
    ScriptedStoryRequest(title=script["title"], scenes=scenes)
    for s in solo:
        assert all(line["speaker_id"] in s["character_ids"] for line in s["dialogue"])


def test_wedgie_only_in_wedgie_poses_and_content_negatives_everywhere() -> None:
    scenes = build_collection(PAIR, CollectionOptions(kind="tease_swimsuit"))["scenes"]
    for s in scenes:
        negative = s["negative_prompt"]
        assert "nipples" in negative and "cameltoe" in negative and "genitals" in negative
        assert "nsfw" not in negative
        wedgie_pose = "wedgie" in ",".join(s["character_actions"].values())
        assert ("wedgie" in negative) is not wedgie_pose
        assert "explicit" in s["prompt_tags"]
    # 顔なしの後ろ姿は、振り向きを打ち消し、頭は枠の外
    away = next(s for s in scenes if (s["narration"] or "").startswith("四つんばい(背面・顔なし)"))
    assert "looking back" in away["negative_prompt"] and "head out of frame" in away["character_actions"][1]
    # 脚の間の頭は、股のぞきのポーズだけ
    for s in scenes[1:-1]:
        through = (s["narration"] or "").startswith("股のぞき")
        assert ("head between legs" in s["negative_prompt"]) is not through


def test_collection_options_pick_poses_themes_body_and_style() -> None:
    script = build_collection(PAIR[:1], CollectionOptions(
        kind="tease_lingerie", poses=["squat_away", "upside_down"], body="sheet", style_tags="flat color", lines=False,
    ))
    scenes = script["scenes"]
    assert len(scenes) == 4 and all("flat color" in s["prompt_tags"] for s in scenes)
    assert all(not s["dialogue"] for s in scenes)
    assert "curvy" not in scenes[1]["character_outfits"][1]
    normal = build_collection(PAIR, CollectionOptions(kind="swimsuit", themes=["ハイレグ"]))["scenes"]
    # みんな + テーマの見出し + 2人×(正面・背面) + みんな。体つきの既定はすらっと
    assert len(normal) == 7 and normal[1]["character_ids"] == [] and "slender" in normal[2]["character_outfits"][1]
    assert "front view" in normal[2]["character_actions"][1] and "from behind" in normal[3]["character_actions"][1]
    assert normal[3]["narration"].startswith("ハイレグ・後ろ")
    # 背面のポーズは順に回る。立位体前屈は顔を見せず、脚の間の頭も打ち消す
    backs = [s for s in build_collection(PAIR[:1], CollectionOptions(kind="lingerie"))["scenes"]
             if "・後ろ" in (s["narration"] or "")]
    bend = [s for s in backs if "standing forward bend" in s["character_actions"][1]]
    assert len(bend) == 1 and "head between legs" in bend[0]["negative_prompt"] and "looking back" in bend[0]["negative_prompt"]
    assert "three-quarter view" in bend[0]["negative_prompt"] and "directly behind" in bend[0]["character_actions"][1]
    # 頭がお尻の上に出る絵を打ち消す。まとめ髪でないキャラは容姿をそのまま使う
    assert "head above hips" in bend[0]["negative_prompt"] and "character_appearances" not in bend[0]
    # 前屈・股のぞきは正方形で描く(縦長だと脚が伸びる)。ほかのコマは枠の形から自動
    assert bend[0]["panel_size"] == "square" and backs[0]["panel_size"] is None
    tease = build_collection(PAIR[:1], CollectionOptions(kind="tease_swimsuit", poses=["through_legs", "lean_lips"]))["scenes"]
    assert [s["panel_size"] for s in tease[1:-1]] == ["square", None]
    # お尻を突き出す系は全身で描く(脚・足先が切れない)
    butt = build_collection(PAIR[:1], CollectionOptions(
        kind="tease_lingerie", poses=["bent_over", "all_fours_back", "hand_butt", "wedgie_bent", "wedgie_squat"]))["scenes"]
    assert all("full body" in s["prompt_tags"] and "cowboy shot" not in s["prompt_tags"] for s in butt[1:-1])
    # 足先まで入るよう強調し、足の切れを打ち消す(しゃがみはもともと全身)
    assert all("1.4::full body::" in s["prompt_tags"] and "feet out of frame" in s["negative_prompt"] for s in butt[1:-2])
    # キャラごとに違う衣装
    assert normal[2]["character_outfits"][1] != normal[4]["character_outfits"][2]
    with pytest.raises(ValueError):
        build_collection(PAIR, CollectionOptions(kind="tease_lingerie", poses=["nope"]))


def test_forward_bend_lets_tied_hair_down_for_that_panel_only() -> None:
    akane = {"id": 3, "name": "あかね", "appearance_tags": "1girl, silver hair, very long hair, high ponytail, yellow eyes"}
    scenes = build_collection([akane], CollectionOptions(kind="swimsuit"))["scenes"]
    bend = next(s for s in scenes if "standing forward bend" in ",".join(s["character_actions"].values()))
    assert bend["character_appearances"][3] == "1girl, silver hair, very long hair, yellow eyes, hair down, hair hanging down"
    assert "hair tie" in bend["negative_prompt"]
    # ほかのコマはキャラシートの容姿のまま
    assert sum("character_appearances" in s for s in scenes) == 1
    ScriptedStoryRequest(title="x", scenes=scenes)
    # 床へ垂れる髪は長い髪のキャラだけ(ボブに付けるとロングヘアになる)
    assert "hair hanging down to floor" in bend["character_actions"][3]
    bob = {"id": 4, "name": "こはく", "appearance_tags": "1girl, white hair, short hair, bob cut"}
    bob_bend = next(s for s in build_collection([bob], CollectionOptions(kind="lingerie"))["scenes"]
                    if "standing forward bend" in ",".join(s["character_actions"].values()))
    assert "hair hanging down" not in bob_bend["character_actions"][4] and "character_appearances" not in bob_bend


def test_api_makes_a_story_only_with_adult_characters(client: TestClient) -> None:
    adult = _character("しらね", 22)
    assert client.get("/api/collections").json()["kinds"][0]["id"] == "lingerie"
    res = client.post("/api/collections", json={"kind": "lingerie", "character_ids": [adult], "themes": ["白レース"]})
    assert res.status_code == 200, res.text
    story = res.json()
    assert story["n_scenes"] == 5 and story["title"] == "しらねの下着コレクション"
    # 台本の生成サイズはシーンに入る
    conn = db.get_connection()
    try:
        sizes = [s["panel_size"] for s in db.list_story_scenes(conn, story["id"])]
    finally:
        conn.close()
    assert sizes == [None] * 5
    res = client.post("/api/collections", json={"kind": "tease_swimsuit", "character_ids": [adult], "poses": ["through_legs"]})
    conn = db.get_connection()
    try:
        sizes = [s["panel_size"] for s in db.list_story_scenes(conn, res.json()["id"])]
    finally:
        conn.close()
    assert sizes == [None, "square", None]
    # 年齢を入れていないキャラ・未成年は作れない
    unknown_age = _character("だれか", None)
    res = client.post("/api/collections", json={"kind": "swimsuit", "character_ids": [adult, unknown_age]})
    assert res.status_code == 422 and "だれか" in res.json()["detail"]
    minor = _character("こども", 12)
    assert client.post("/api/collections", json={"kind": "tease_swimsuit", "character_ids": [minor]}).status_code == 422


def solo_scenes(scenes: list[dict]) -> list[dict]:
    """最初と最後のみんなのコマ・見出しの風景のコマを除いた、一人ずつのコマ。"""
    return [s for s in scenes[1:-1] if s["character_ids"]]


def test_nude_photobook_sets_poses_and_content_line() -> None:
    from python.collection_templates import NUDE_SETS

    script = build_collection(PAIR, CollectionOptions(kind="nude"))
    scenes = script["scenes"]
    n_poses = sum(len(s.poses) for s in NUDE_SETS)
    # みんな + 場所ごとの見出し + ポーズ × 2人 + みんな
    assert len(scenes) == 2 + len(NUDE_SETS) + n_poses * 2
    assert script["title"] == "しらね・あかね ヌード写真集"
    ScriptedStoryRequest(title=script["title"], scenes=scenes)
    for s in scenes:
        negative = s["negative_prompt"]
        # 乳首・性器はどのコマも打ち消し、湯気・モザイクで隠さない。explicit は足さない
        assert all(word in negative for word in ("nipples", "pussy", "genitals", "anus", "loli", "steam", "mosaic censoring"))
        assert "explicit" not in s["prompt_tags"]
        # 参照画像の服の色が肌に移る(赤・橙・黒の一色の肌)のを打ち消す
        assert "orange skin" in negative and "black skin" in negative
    # 腹筋の割れを抑え、なめらかなお腹にする(キャラシートの体型は外せないので)
    for s in solo_scenes(scenes):
        cid = s["character_ids"][0]
        assert "1.3::abs::" in s["negative_prompt"] and "smooth stomach" in s["character_outfits"][cid]
    # 滑らかでハリのあるツヤ肌(キャラシートに shiny skin が無いキャラもマットにしない)。最後のタオルのコマも
    for s in scenes:
        for outfit in s["character_outfits"].values():
            assert "shiny skin" in outfit and "firm skin" in outfit
        assert "matte skin" in s["negative_prompt"]
    # 下半身の影を打ち消し、肌を均一に明るく。逆光・シルエットのコマは影がわざと付くので足さない
    for s in solo_scenes(scenes):
        backlit = "silhouette" in s["prompt_tags"] or "backlighting" in s["prompt_tags"]
        assert ("even lighting" in s["prompt_tags"]) is not backlit
        assert ("shaded legs" in s["negative_prompt"]) is not backlit
    assert any("silhouette" in s["prompt_tags"] for s in solo_scenes(scenes))
    # 寝室の見出しは散らかった部屋にしない
    bed_heading = next(s for s in scenes if s["narration"] == "朝のベッド")
    assert "messy bed" not in bed_heading["prompt_tags"] and "clutter" in bed_heading["negative_prompt"]
    solo = [s for s in scenes[1:-1] if s["character_ids"]]
    for s in solo:
        outfit = s["character_outfits"][s["character_ids"][0]]
        assert "completely nude" in outfit
        # 前を向くコマは featureless、後ろ姿は背中
        assert "featureless" in outfit or "bare back" in outfit or "bare shoulders" in outfit
    # 脚を開くポーズだけ spread legs を打ち消さない
    def pose(label: str) -> dict:
        return next(s for s in solo if s["character_ids"] == [1] and label in s["character_actions"][1])
    assert "spread legs" not in pose("m legs")["negative_prompt"]
    assert "spread legs" in pose("hugging own knees")["negative_prompt"]
    # 顔なしの四つんばいは振り向きを打ち消し、膝が浮く絵も打ち消す
    away = pose("back of head")
    assert "looking back" in away["negative_prompt"] and "straight legs" in away["negative_prompt"]
    # 小物(シーツ)のコマはタオル・服を打ち消さない。ほかは打ち消す
    assert "towel" not in pose("holding white sheet")["negative_prompt"]
    assert "towel" in pose("hugging own knees")["negative_prompt"]
    # バスタブは濡れた肌で、泡を打ち消す
    bath = pose("one leg raised out of water")
    assert "wet skin" in bath["character_outfits"][1] and "foam" in bath["negative_prompt"]


def test_nude_photobook_options_and_hair_down_in_bed() -> None:
    yura = {"id": 5, "name": "ゆら", "appearance_tags": "1girl, pink hair, long hair, high ponytail, blue eyes"}
    scenes = build_collection([yura], CollectionOptions(
        kind="nude", themes=["スタジオ", "朝のベッド"], poses=["m_legs", "all_fours_away", "bed_back"], lines=False))["scenes"]
    # みんな + 見出し(スタジオ) + M字・四つんばい + 見出し(ベッド) + 二度寝 + みんな
    assert len(scenes) == 7 and all(not s["dialogue"] for s in scenes)
    assert [s["narration"] for s in scenes if not s["character_ids"]] == ["スタジオ", "朝のベッド"]
    # ベッドではまとめ髪を下ろす。ほかの場所はキャラシートの容姿のまま
    bed = scenes[5]
    assert bed["character_appearances"][5] == "1girl, pink hair, long hair, blue eyes, hair down, hair hanging down, messy hair"
    assert sum("character_appearances" in s for s in scenes) == 1
    with pytest.raises(ValueError):
        build_collection([yura], CollectionOptions(kind="nude", poses=["bent_over"]))
    with pytest.raises(ValueError):
        build_collection([yura], CollectionOptions(kind="nude", themes=["スタジオ"], poses=["bed_back"]))


def test_api_makes_nude_photobook_only_with_adults(client: TestClient) -> None:
    catalog = client.get("/api/collections").json()
    assert {"id": "nude", "label": "ヌード写真集"} in catalog["kinds"]
    assert catalog["themes"]["nude"][0] == "スタジオ" and catalog["nude_poses"][0]["set"] == "スタジオ"
    adult = _character("しらね", 22)
    res = client.post("/api/collections", json={"kind": "nude", "character_ids": [adult], "themes": ["窓辺の光"]})
    assert res.status_code == 200, res.text
    assert res.json()["n_scenes"] == 2 + 1 + 3
    minor = _character("こども", 12)
    assert client.post("/api/collections", json={"kind": "nude", "character_ids": [minor]}).status_code == 422


def test_nude2_travel_photobook_has_low_angles_hips_back_and_expressions() -> None:
    from python.collection_templates import NUDE2_SETS

    script = build_collection(PAIR[:1], CollectionOptions(kind="nude2"))
    scenes = script["scenes"]
    assert script["title"] == "しらね ヌード写真集 〜旅する素肌〜"
    assert [s.name for s in NUDE2_SETS] == ["和室の朝", "森の泉", "アトリエ", "夜景のペントハウス", "夜明けの砂丘"]
    assert len(scenes) == 2 + len(NUDE2_SETS) + sum(len(s.poses) for s in NUDE2_SETS)
    ScriptedStoryRequest(title=script["title"], scenes=scenes)
    solo = solo_scenes(scenes)
    actions = [s["character_actions"][1] for s in solo]
    # 下からの構図・お尻を突き出す・がに股スクワット・I字バランス・いろいろな表情
    assert sum("from below" in s["prompt_tags"] for s in solo) >= 5
    assert sum("pushing hips back" in a for a in actions) >= 4
    assert any("sumo squat" in a for a in actions) and any("standing split" in a for a in actions)
    for face in ("embarrassed", "excited", "upturned eyes", "rolling eyes"):
        assert any(face in a for a in actions), face
    # 1冊目と同じ線引き: 乳首・性器を打ち消し、ツヤ肌。脚を開くポーズは股の赤い印・筋も打ち消す
    for s in solo:
        assert "nipples" in s["negative_prompt"] and "genitals" in s["negative_prompt"]
        assert "shiny skin" in s["character_outfits"][1]
        if "spread legs" not in s["negative_prompt"]:
            assert "cleft of venus" in s["negative_prompt"] or "pushing hips back" in s["character_actions"][1]
    # 種類ごとのポーズだけ選べる
    with pytest.raises(ValueError):
        build_collection(PAIR[:1], CollectionOptions(kind="nude2", poses=["studio_stand"]))
    one = build_collection(PAIR[:1], CollectionOptions(kind="nude2", poses=["atelier_i_balance"]))["scenes"]
    assert len(one) == 4 and one[1]["narration"] == "アトリエ"


def test_catalog_lists_nude2_sets_and_poses_by_kind(client: TestClient) -> None:
    catalog = client.get("/api/collections").json()
    assert {"id": "nude2", "label": "ヌード写真集 〜旅する素肌〜"} in catalog["kinds"]
    assert catalog["themes"]["nude2"][0] == "和室の朝"
    kinds = {p["key"]: p["kind"] for p in catalog["nude_poses"]}
    assert kinds["studio_stand"] == "nude" and kinds["washitsu_squat"] == "nude2"
    adult = _character("しらね", 22)
    res = client.post("/api/collections", json={"kind": "nude2", "character_ids": [adult], "themes": ["夜明けの砂丘"]})
    assert res.status_code == 200, res.text


def test_nude2_squat_and_balance_from_every_angle() -> None:
    keys = {
        "washitsu_squat": "from front", "washitsu_squat_front_low": "from below", "washitsu_squat_back": "from behind",
        "washitsu_squat_back_low": "from below", "washitsu_squat_side": "from side",
        "atelier_i_balance": "from side", "atelier_i_balance_front_low": "from below",
        "atelier_i_balance_back": "from behind", "atelier_i_balance_back_low": "from below",
    }
    scenes = solo_scenes(build_collection(PAIR[:1], CollectionOptions(kind="nude2", poses=list(keys)))["scenes"])
    assert len(scenes) == len(keys)
    for s, view in zip(scenes, keys.values()):
        action = s["character_actions"][1]
        assert "sumo squat" in action or "standing split" in action
        assert view in s["prompt_tags"]
        # 脚を開くポーズ: 股の赤い印・筋を打ち消し、背面は振り向かない
        assert "cleft of venus" in s["negative_prompt"] and "spread legs" not in s["negative_prompt"]
        if "facing away" in action:
            assert "looking back" in s["negative_prompt"] and "from behind" in s["prompt_tags"]
    # 背面下からは、背面かつ下から
    back_low = [s for s in scenes if "from behind" in s["prompt_tags"] and "from below" in s["prompt_tags"]]
    assert len(back_low) == 2


# ---- はだかの一日(nude_day) ----


def test_nude_day_has_24_scenes_with_nipples_and_featureless_crotch() -> None:
    from python.collection_templates import DAY_SCENES

    character = {"id": 7, "name": "ちひろ", "appearance_tags": "milk tea hair, long hair, ponytail"}
    script = build_collection([character], CollectionOptions(kind="nude_day"))
    scenes = script["scenes"]
    assert len(scenes) == len(DAY_SCENES) == 24
    ScriptedStoryRequest(title=script["title"], scenes=scenes)
    for scene, day in zip(scenes, DAY_SCENES):
        outfit = scene["character_outfits"][7]
        assert "nipples" in outfit and "nude" in outfit
        # 乳首は打ち消さない。性器・赤ちゃんは打ち消す
        negative = {t.strip() for t in scene["negative_prompt"].split(",")}
        assert "nipples" not in negative and "areolae" not in negative
        assert {"pussy", "genitals", "baby", "sex"} <= negative
        assert ("featureless crotch" in outfit) == day.whole
    # お風呂の場面では、まとめ髪(ポニーテール)を下ろす
    bath = scenes[[d.key for d in DAY_SCENES].index("bath")]
    assert "ponytail" not in bath["character_appearances"][7] and "hair down" in bath["character_appearances"][7]


def test_nude_day_nipple_shapes_and_filters() -> None:
    from python.collection_templates import NIPPLE_SHAPES

    one = [{"id": 1, "name": "しらね"}]
    for key, shape in NIPPLE_SHAPES.items():
        scene = build_collection(one, CollectionOptions(kind="nude_day", nipple_shape=key, poses=["coffee"]))["scenes"][0]
        assert shape.tags in scene["character_outfits"][1]
    puffy = build_collection(one, CollectionOptions(kind="nude_day", nipple_shape="puffy", poses=["coffee"]))["scenes"][0]
    assert "puffy nipples" in puffy["character_outfits"][1] and "inverted nipples" in puffy["negative_prompt"]
    with pytest.raises(ValueError, match="乳首の形"):
        build_collection(one, CollectionOptions(kind="nude_day", nipple_shape="square"))
    # 時間帯で絞る・キャラ全員がそれぞれ演じる
    night = build_collection(PAIR, CollectionOptions(kind="nude_day", themes=["夜"]))["scenes"]
    assert len(night) == 5 * 2 and [s["character_ids"][0] for s in night[:2]] == [1, 2]


def test_nude_day_via_api(client: TestClient) -> None:
    catalog = client.get("/api/collections").json()
    assert {"id": "nude_day", "label": "はだかの一日"} in catalog["kinds"]
    assert {"id": "inverted", "label": "陥没"} in catalog["nipple_shapes"]
    assert catalog["themes"]["nude_day"][0] == "朝" and len(catalog["day_scenes"]) == 24
    adult = _character("ちひろ", 24)
    res = client.post("/api/collections", json={"kind": "nude_day", "character_ids": [adult], "nipple_shape": "puffy"})
    assert res.status_code == 200, res.text
    minor = _character("リン", 16)
    assert client.post("/api/collections", json={"kind": "nude_day", "character_ids": [minor]}).status_code == 422


def test_nude_day_one_story_per_nipple_shape(client: TestClient) -> None:
    from python.collection_templates import NIPPLE_SHAPES

    adult = _character("ちひろ", 24)
    res = client.post("/api/collections/nipple-shapes", json={"kind": "nude_day", "character_ids": [adult], "themes": ["朝"]})
    assert res.status_code == 200, res.text
    stories = res.json()
    assert len(stories) == len(NIPPLE_SHAPES)
    assert [s["title"].rsplit("(", 1)[1].rstrip(")") for s in stories] == [v.label for v in NIPPLE_SHAPES.values()]
    # 選んだ形だけ・題名を決めたとき
    two = client.post("/api/collections/nipple-shapes", json={
        "kind": "nude_day", "character_ids": [adult], "themes": ["朝"], "title": "休日", "nipple_shapes": ["puffy", "inverted"],
    }).json()
    assert [s["title"] for s in two] == ["休日(ぷっくり)", "休日(陥没)"]
    # はだかの一日のほかは作れない
    other = client.post("/api/collections/nipple-shapes", json={"kind": "nude", "character_ids": [adult]})
    assert other.status_code == 422


def test_nude_day_inverted_is_strong_and_nails_shows_the_brush() -> None:
    one = [{"id": 1, "name": "ゆら"}]
    inverted = build_collection(one, CollectionOptions(kind="nude_day", nipple_shape="inverted", poses=["coffee"]))["scenes"][0]
    assert "1.9::inverted nipples::" in inverted["character_outfits"][1]
    assert "protruding nipples" in inverted["negative_prompt"]
    # 半陥没(ぷっくり): 陥没から乳首の先が少しのぞき、乳輪ごと盛り上がる
    semi = build_collection(one, CollectionOptions(kind="nude_day", nipple_shape="puffy_inverted", poses=["coffee"]))["scenes"][0]
    assert "puffy areolae" in semi["character_outfits"][1] and "nipple tip peeking out" in semi["character_outfits"][1]
    nails = build_collection(one, CollectionOptions(kind="nude_day", poses=["nails"]))["scenes"][0]
    assert "painting toenails" in nails["character_actions"][1] and "from side" in nails["prompt_tags"]


def test_nude_day_erect_nipples_stand_out() -> None:
    one = [{"id": 1, "name": "あかね"}]
    erect = build_collection(one, CollectionOptions(kind="nude_day", nipple_shape="erect", poses=["coffee"]))["scenes"][0]
    assert "1.6::erect nipples::" in erect["character_outfits"][1]
    # 陥没にならないよう打ち消す
    assert "inverted nipples" in erect["negative_prompt"]


def test_nude_day_ring_piercing() -> None:
    one = [{"id": 1, "name": "栄子"}]
    ring = build_collection(one, CollectionOptions(kind="nude_day", nipple_shape="ring_piercing", poses=["coffee"]))["scenes"][0]
    assert "nipple rings" in ring["character_outfits"][1] and "nipple piercing" in ring["character_outfits"][1]
    # 細い針金のようにならないよう太く
    assert "thick nipple rings" in ring["character_outfits"][1] and "thin rings" in ring["negative_prompt"]


def test_nude_day_ring_cow_tag() -> None:
    one = [{"id": 1, "name": "栄子"}]
    tag = build_collection(one, CollectionOptions(kind="nude_day", nipple_shape="ring_cow_tag", poses=["coffee"]))["scenes"][0]
    assert "nipple rings" in tag["character_outfits"][1] and "cow tag" in tag["character_outfits"][1]
    # 牛柄・牛耳のコスプレにならないよう打ち消す
    assert "cow print" in tag["negative_prompt"]


# ---- 乳首を描くほかの場面集(温泉旅行・裸エプロン・アトリエ・季節・着替え) ----


def test_scene_books_build_with_nipples() -> None:
    from python.collection_templates import SCENE_BOOKS

    one = [{"id": 1, "name": "ちひろ"}]
    counts = {k: len(build_collection(one, CollectionOptions(kind=k))["scenes"]) for k in SCENE_BOOKS}
    assert counts == {"nude_day": 24, "nude_onsen": 18, "nude_apron": 16, "nude_atelier": 16, "nude_seasons": 12, "nude_strip": 30, "nude_wash": 25,
                      "nude_gravure": 34, "nude_pool": 18, "nude_lounge": 26, "nude_bath": 57,
                      "nude_afterbath": 71, "evening_relax": 54, "outing_prep": 56, "charm_poses": 22, "onsen_trip": 19, "milk_farm": 56,
                      "itchy_poses": 123}
    apron = build_collection(one, CollectionOptions(kind="nude_apron", poses=["egg"]))["scenes"][0]
    # 裸エプロン: エプロンは打ち消さず、乳首は描く
    assert "naked apron" in apron["character_outfits"][1] and "pink nipples" in apron["character_outfits"][1]
    assert "clothes" not in apron["negative_prompt"].split(", ")
    winter = build_collection(one, CollectionOptions(kind="nude_seasons", themes=["冬"]))["scenes"]
    assert len(winter) == 3


def test_strip_covers_nipples_until_topless() -> None:
    one = [{"id": 1, "name": "ちひろ"}]
    maid = build_collection(one, CollectionOptions(kind="nude_strip", themes=["メイド"]))["scenes"]
    assert len(maid) == 6
    # 着ている・下着のコマは乳首を打ち消す
    assert "maid" in maid[0]["character_outfits"][1] and "1.3::nipples::" in maid[0]["negative_prompt"]
    assert "1.3::nipples::" in maid[3]["negative_prompt"] and "pink nipples" not in maid[3]["character_outfits"][1]
    # 上を外す: 下着(下)は残し、乳首を描く
    assert "white lace panties" in maid[4]["character_outfits"][1] and "pink nipples" in maid[4]["character_outfits"][1]
    assert "bra" in maid[4]["negative_prompt"].split(", ")
    # ぜんぶ脱ぐ
    assert "completely nude" in maid[5]["character_outfits"][1] and "featureless crotch" in maid[5]["character_outfits"][1]


def test_scene_books_via_api(client: TestClient) -> None:
    catalog = client.get("/api/collections").json()
    assert {"id": "nude_onsen", "label": "はだかの温泉旅行"} in catalog["kinds"]
    assert len(catalog["book_scenes"]["nude_strip"]) == 30 and catalog["themes"]["nude_seasons"] == ["冬", "春", "夏", "秋"]
    adult = _character("ちひろ", 24)
    res = client.post("/api/collections", json={"kind": "nude_atelier", "character_ids": [adult], "nipple_shape": "erect"})
    assert res.status_code == 200, res.text
    shapes = client.post("/api/collections/nipple-shapes", json={
        "kind": "nude_seasons", "character_ids": [adult], "themes": ["夏"], "nipple_shapes": ["puffy", "small"]})
    assert shapes.status_code == 200 and len(shapes.json()) == 2
    minor = _character("リン", 16)
    assert client.post("/api/collections", json={"kind": "nude_onsen", "character_ids": [minor]}).status_code == 422


# ---- 体の洗い方(nude_wash) ----


def test_wash_hair_up_and_no_anus() -> None:
    one = [{"id": 1, "name": "ちひろ", "appearance_tags": "adult, long hair, low twin braids, loose braids, purple eyes"}]
    script = build_collection(one, CollectionOptions(kind="nude_wash"))["scenes"]
    # どの場面も髪をお団子にまとめる(三つ編みは外す)
    assert all(s["character_appearances"][1] == "adult, long hair, purple eyes, hair up, hair bun, updo" for s in script)
    crack = build_collection(one, CollectionOptions(kind="nude_wash", poses=["butt_crack"]))["scenes"][0]
    assert "anus" in crack["negative_prompt"].split(", ") and "spread ass" in crack["negative_prompt"]
    rinse = build_collection(one, CollectionOptions(kind="nude_wash", poses=["butt_rinse"]))["scenes"][0]
    assert "urine" in rinse["negative_prompt"]


def test_wash_peel_only_for_inverted_nipples() -> None:
    one = [{"id": 1, "name": "ちひろ"}]
    keys = lambda shape: [s["text"] for s in build_collection(one, CollectionOptions(kind="nude_wash", nipple_shape=shape))["scenes"]]  # noqa: E731
    normal, inverted = keys("normal"), keys("inverted")
    assert len(normal) == 25 and len(inverted) == 28
    assert any("顔を出させて" in t for t in inverted) and not any("顔を出させて" in t for t in normal)
    peel = build_collection(one, CollectionOptions(kind="nude_wash", nipple_shape="puffy_inverted", poses=["peel"]))["scenes"][0]
    # 剥いた乳首は半分勃起(形のタグの代わり)
    assert "half-erect nipple" in peel["character_outfits"][1] and "nipple tip peeking out" in peel["character_outfits"][1]
    pinch = build_collection(one, CollectionOptions(kind="nude_wash", nipple_shape="inverted", poses=["pinch"]))["scenes"][0]
    assert "long nipples" in pinch["character_outfits"][1] and "pinching own nipple" in pinch["character_actions"][1]


# ---- グラビア撮影会(nude_gravure) ----


def test_gravure_lowleg_cover_and_no_uniform() -> None:
    one = [{"id": 1, "name": "つぐみ"}]
    scenes = build_collection(one, CollectionOptions(kind="nude_gravure", nipple_shape="puffy_inverted"))["scenes"]
    assert len(scenes) == 34
    # どのコマも性器・肛門を打ち消す
    assert all("2::pussy::" in s["negative_prompt"] and "1.8::anus::" in s["negative_prompt"] for s in scenes)
    pick = lambda key: build_collection(one, CollectionOptions(kind="nude_gravure", nipple_shape="puffy_inverted", poses=[key]))["scenes"][0]  # noqa: E731
    # 浅履きは lowleg bikini。水着のコマは乳首を打ち消す
    back = pick("lowleg_back")
    assert "lowleg bikini" in back["character_outfits"][1] and "1.3::nipples::" in back["negative_prompt"]
    # はみ出しは水着のまま乳首の形を描く
    slip = pick("slip_squat")
    assert "areola slip" in slip["character_outfits"][1] and "nipple tip peeking out" in slip["character_outfits"][1]
    # つまむ: 水着を打ち消す(水着をつまむ絵にならないように)
    pinch = pick("pinch_both")
    assert "self nipple pinch" in pinch["character_actions"][1] and "bikini" in pinch["negative_prompt"].split(", ")
    # 股を開く裸は手かタオルで隠す
    assert "covering crotch" in pick("squat_hands")["character_actions"][1]
    towel = pick("squat_towel")
    assert "towel held over crotch" in towel["character_actions"][1] and "towel" not in towel["negative_prompt"].split(", ")
    assert "towel held over crotch" in pick("straddle_towel")["character_actions"][1]
    # 着替えは制服に見える物を打ち消す
    assert all("necktie" in pick(k)["negative_prompt"] for k in ("sofa", "closet", "unbutton", "bed_undress", "hotel", "locker"))


def test_gravure_only_for_adults(client: TestClient) -> None:
    assert client.get("/api/collections").json()["themes"]["nude_gravure"][0] == "水着"
    adult = _character("つぐみ", 20)
    res = client.post("/api/collections", json={"kind": "nude_gravure", "character_ids": [adult], "themes": ["スクワット"]})
    assert res.status_code == 200, res.text
    minor = _character("リン", 16)
    assert client.post("/api/collections", json={"kind": "nude_gravure", "character_ids": [minor]}).status_code == 422


def test_gravure_pregnancy_is_maternity_only() -> None:
    one = [{"id": 1, "name": "つぐみ"}]
    preg = build_collection(one, CollectionOptions(kind="nude_gravure", themes=["妊娠"]))["scenes"]
    assert [s["character_outfits"][1].count("pregnant") > 0 for s in preg] == [False, True, True, True]
    for s in preg:
        neg = s["negative_prompt"].split(", ")
        # 分娩・赤ちゃん・性的な場面は打ち消し、下は履いたまま
        assert {"labor", "baby", "delivery table", "sex"} <= set(neg) and "white panties" in s["character_outfits"][1]
    assert "dark areolae" in preg[3]["character_outfits"][1] and "maternity photo" not in preg[3]["character_outfits"][1]


# ---- プールとプールサイド(nude_pool) ----


def test_pool_alternates_swimsuit_and_top_off() -> None:
    one = [{"id": 1, "name": "あいり"}]
    scenes = build_collection(one, CollectionOptions(kind="nude_pool", nipple_shape="puffy_inverted"))["scenes"]
    pick = lambda key: build_collection(one, CollectionOptions(kind="nude_pool", nipple_shape="puffy_inverted", poses=[key]))["scenes"][0]  # noqa: E731
    # 1人なら全部1人ずつ(縦の既定サイズ)
    assert all(s["character_ids"] == [1] and s["panel_size"] is None for s in scenes)
    # 水着のコマは乳首を打ち消し、ずらした版は乳首の形を描く。下は履いたまま
    on, off = pick("float"), pick("float_off")
    assert "white string bikini" in on["character_outfits"][1] and "1.3::nipples::" in on["negative_prompt"]
    assert "top pulled aside" in off["character_outfits"][1] and "nipple tip peeking out" in off["character_outfits"][1]
    assert "bikini bottom" in off["character_outfits"][1]
    # はみ出しは水着のまま乳首の形を描き、胸を出しきらない
    slip = pick("slip")
    assert "areola slip" in slip["character_outfits"][1] and "topless" in slip["negative_prompt"].split(", ")
    # 縁に座る場面は水の中に座らない(2536)。どのコマも性器・肛門を打ち消す
    assert "partially submerged" in pick("msit")["negative_prompt"]
    assert all("2::pussy::" in s["negative_prompt"] and "1.8::anus::" in s["negative_prompt"] for s in scenes)


def test_pool_pair_draws_group_scenes_together_with_own_bikini_and_nipples() -> None:
    pair = [{"id": 1, "name": "あいり"}, {"id": 2, "name": "りこ"}]
    options = CollectionOptions(kind="nude_pool", nipple_shape="puffy_inverted", character_nipple_shapes={2: "erect"})
    scenes = build_collection(pair, options)["scenes"]
    together = [s for s in scenes if len(s["character_ids"]) == 2]
    # 並んで描く場面(縁・ずらした縁・水かけ・後ろ姿)は全員で1コマ、横長
    assert len(together) == 4 and all(s["panel_size"] == "landscape" for s in together)
    assert len(scenes) == 4 + (18 - 4) * 2
    edge_off = build_collection(pair, CollectionOptions(**{**options.__dict__, "poses": ["edge_off"]}))["scenes"][0]
    # 水着はキャラの順に白・黒。乳首の形はキャラごと
    assert "white string bikini top pulled aside" in edge_off["character_outfits"][1]
    assert "black frilled bikini top pulled up" in edge_off["character_outfits"][2]
    assert "nipple tip peeking out" in edge_off["character_outfits"][1] and "erect nipples" in edge_off["character_outfits"][2]
    # 形が違うときは、形の打ち消しを入れない(互いを打ち消すため)
    assert "erect nipples" not in edge_off["negative_prompt"] and "inverted nipples" not in edge_off["negative_prompt"]
    # 動作は役ごとに違う
    assert edge_off["character_actions"][1] != edge_off["character_actions"][2]
    # 1人ずつの場面は、それぞれ自分の形の打ち消し
    float_off = [s for s in build_collection(pair, CollectionOptions(**{**options.__dict__, "poses": ["float_off"]}))["scenes"]]
    assert "1.3::erect nipples::" in float_off[0]["negative_prompt"] and "1.4::inverted nipples::" in float_off[1]["negative_prompt"]


def test_pool_rejects_unknown_character_nipple_shape() -> None:
    with pytest.raises(ValueError):
        build_collection([{"id": 1, "name": "あいり"}], CollectionOptions(kind="nude_pool", character_nipple_shapes={1: "nope"}))


# ---- 下着と部屋着(nude_lounge) ----


def test_lounge_rotates_wardrobe_per_character_and_alternates_top_off() -> None:
    pair = [{"id": 1, "name": "あいり"}, {"id": 2, "name": "りこ"}]
    options = CollectionOptions(kind="nude_lounge", nipple_shape="puffy_inverted", character_nipple_shapes={2: "erect"})
    pick = lambda key: build_collection(pair, CollectionOptions(**{**options.__dict__, "poses": [key]}))["scenes"]  # noqa: E731
    # 1人ずつの場面: 服はキャラの順に白・黒の下着。服のコマは乳首を打ち消し、ずらした版は乳首の形を描く
    hair, hair_off = pick("hair"), pick("hair_off")
    assert "white lace lingerie" in hair[0]["character_outfits"][1] and "black lace lingerie" in hair[1]["character_outfits"][2]
    assert "1.3::nipples::" in hair[0]["negative_prompt"]
    assert "bra pulled down under breasts" in hair_off[0]["character_outfits"][1]
    assert "bra pulled up above breasts" in hair_off[1]["character_outfits"][2]
    assert "erect nipples" in hair_off[1]["character_outfits"][2] and "panties" in hair_off[1]["character_outfits"][2]
    # 置き場所の文字は残らない
    scenes = build_collection(pair, options)["scenes"]
    assert not any("{" in o for s in scenes for o in s["character_outfits"].values())
    # 部屋着・パジャマもキャラごと
    assert "pink fluffy hoodie" in pick("mug")[1]["character_outfits"][2]
    assert "oversized white t-shirt pulled up" in pick("fridge_off")[1]["character_outfits"][2]
    # 並ぶ場面は全員で1コマ(横長)、間を空け、胸を出すなら胸がくっつくのを打ち消す
    together = [s for s in scenes if len(s["character_ids"]) == 2]
    assert len(together) == 7 and all(s["panel_size"] == "landscape" for s in together)
    assert len(scenes) == 7 + (26 - 7) * 2
    pair_off = pick("pair_off")[0]
    assert "space between them" in pair_off["character_actions"][1]
    assert "breasts pressed together" in pair_off["negative_prompt"]
    # よだれの場面は舌とよだれ、どのコマも縁と性器・肛門を打ち消す
    drool = pick("drool")[0]
    assert "tongue out" in drool["character_actions"][1] and "drooling" in drool["character_actions"][1]
    assert all("black border" in s["negative_prompt"] and "2::pussy::" in s["negative_prompt"] for s in scenes)


def test_lounge_wardrobe_wraps_after_four_characters() -> None:
    four = [{"id": i, "name": f"c{i}"} for i in range(1, 5)]
    scenes = build_collection(four, CollectionOptions(kind="nude_lounge", poses=["hair"]))["scenes"]
    assert [next(iter(s["character_outfits"].values())).split("::")[1] for s in scenes] == [
        "white lace lingerie", "black lace lingerie", "lavender lace lingerie", "red lace lingerie"]


# ---- 脱いでお風呂(nude_bath) ----


def test_bath_strips_own_clothes_then_washes_nude_without_hiding() -> None:
    pair = [{"id": 1, "name": "あいり"}, {"id": 2, "name": "りこ"}]
    options = CollectionOptions(kind="nude_bath", nipple_shape="puffy_inverted", character_nipple_shapes={2: "erect"})
    pick = lambda key: build_collection(pair, CollectionOptions(**{**options.__dict__, "poses": [key]}))["scenes"]  # noqa: E731
    scenes = build_collection(pair, options)["scenes"]
    assert not any("{" in o for s in scenes for o in s["character_outfits"].values())
    # 脱ぐ服はキャラごと(白・黒の並び)
    top = pick("strip_top")
    assert "camisole up over head" in top[0]["character_outfits"][1] and "pink fluffy hoodie" in top[1]["character_outfits"][2]
    # お風呂は裸で乳首の形を描き、全身なら featureless crotch。湯気・泡・タオルで隠さない
    shampoo = pick("shampoo")[0]
    assert "completely nude" in shampoo["character_outfits"][1] and "featureless crotch" in shampoo["character_outfits"][1]
    assert {"steam", "towel", "green water"} <= set(shampoo["negative_prompt"].split(", "))
    # 並ぶ場面(ブラを外す・背中を流す・湯船に並ぶ・振り返る)は全員で1コマ
    together = [s for s in scenes if len(s["character_ids"]) == 2]
    assert len(together) == 15 and len(scenes) == 15 + (60 - 15) * 2
    wash = pick("backwash")[0]
    assert "getting back washed" in wash["character_actions"][1] and "washing the other girl's back" in wash["character_actions"][2]
    # 脱ぐ場面は緑のお湯を打ち消さない(お風呂ではない)。後ろ姿は正面を打ち消す
    assert "green water" not in top[0]["negative_prompt"].split(", ")
    assert "facing viewer" in pick("tub_back")[0]["negative_prompt"]
    # 湯船のM字は、手で隠す版と特徴なしの版。どちらも性器を打ち消す
    hand, plain = pick("tub_msit")[0], pick("tub_msit_plain")[0]
    assert "hand covering crotch" in hand["character_actions"][1] and "uncovered crotch" in hand["negative_prompt"]
    assert "featureless crotch" in plain["character_outfits"][1] and "hand on crotch" in plain["negative_prompt"]
    assert all("2::pussy::" in s["negative_prompt"] for s in (hand, plain))
    # 足を湯船の外に出して寝そべる
    out = pick("tub_legs_out")[0]
    assert "legs draped over bathtub rim" in out["character_actions"][1] and "feet in water" in out["negative_prompt"]
    # どの場面にも舌出し版・よだれ版が続く(並ぶ場面は全員の動作に足す)
    tongue, drool = pick("tub_msit_tongue")[0], pick("tub_msit_drool")[0]
    assert "tongue out" in tongue["character_actions"][1] and "drooling" not in tongue["character_actions"][1]
    assert "drooling" in drool["character_actions"][1] and "hand covering crotch" in drool["character_actions"][1]
    assert "closed mouth" in drool["negative_prompt"] and "uncovered crotch" in drool["negative_prompt"]
    # 湯船の四つん這いは1人ずつ横から。2人なら片方が湯に浸かり、もう一人が覆いかぶさる(1人なら描かない)
    fours = pick("tub_fours")
    assert len(fours) == 2 and "hands on bathtub rim" in fours[0]["character_actions"][1]
    over = pick("tub_fours_over_drool")[0]
    assert "on all fours above her" in over["prompt_tags"] and "side by side" not in over["prompt_tags"]
    assert "on all fours" in over["character_actions"][1] and "lying on back in bathtub" in over["character_actions"][2]
    assert all("drooling" in a for a in over["character_actions"].values()) and "kiss" in over["negative_prompt"]
    solo = build_collection(pair[:1], CollectionOptions(kind="nude_bath", poses=["tub_fours_over"]))["scenes"]
    assert solo == []
    pair_drool = pick("tub_pair_drool")[0]
    assert all("drooling" in a for a in pair_drool["character_actions"].values())


# ---- お風呂上がり(nude_afterbath) ----


def test_afterbath_dries_and_cares_with_tongue_and_drool_versions() -> None:
    pair = [{"id": 1, "name": "あいり"}, {"id": 2, "name": "りこ"}]
    options = CollectionOptions(kind="nude_afterbath", nipple_shape="puffy_inverted", character_nipple_shapes={2: "erect"})
    pick = lambda key, who=pair: build_collection(who, CollectionOptions(**{**options.__dict__, "poses": [key]}))["scenes"]  # noqa: E731
    scenes = build_collection(pair, options)["scenes"]
    # 1人の場面 23 x 3 版 x 2人 + 後頭部だけの後ろ姿 2 x 2人(舌・よだれ版なし) + 2人の場面 2 x 3 版
    assert len(scenes) == 23 * 3 * 2 + 2 * 2 + 2 * 3
    # 着替え: 下着・部屋着はキャラの順に変わり、ショーツを整える動作も服に合わせる(紐ショーツは紐を結ぶ)
    fix = pick("panties_fix")
    assert "finger under panty leg hem" in fix[0]["character_outfits"][1] and "tying side-tie panties" in fix[1]["character_outfits"][2]
    assert "1.3::nipples::" not in fix[0]["negative_prompt"] and "topless" in fix[0]["character_outfits"][1]
    dress = pick("dress_up")
    assert "pink pajama shirt" in dress[0]["character_outfits"][1] and "pulling shirt over head" in dress[1]["character_outfits"][2]
    # ブラの場面は胸を出さない。前屈みは extra nipples を打ち消し、ホックは後ろ姿
    bend, hook = pick("bra_bend")[0], pick("bra_hook")[0]
    assert "white lace bra" in bend["character_outfits"][1] and "extra nipples" in bend["negative_prompt"]
    assert "1.3::nipples::" in bend["negative_prompt"] and "from behind" in hook["prompt_tags"]
    # 胸を支えてカップに入れる場面は乳首を描く
    lift = pick("bra_lift")[0]
    assert "hand supporting breast from below" in lift["character_actions"][1] and "1.3::nipples::" not in lift["negative_prompt"]
    # 後頭部だけの後ろ姿には舌出し・よだれ版が無い。食い込みを直す場面は wedgie を打ち消さない
    from python.collection_templates import AFTER_SCENES

    keys = {d.key for d in AFTER_SCENES}
    assert {"hem_fix_back", "bulge_back", "wedgie_fix_drool", "panties_on_back_tongue"} <= keys
    assert not {"hem_fix_back_tongue", "bulge_back_drool"} & keys
    # 振り返る版には舌出し・よだれ版が付く
    assert {"hem_fix_back_look_tongue", "bulge_back_look_drool"} <= keys
    look = pick("hem_fix_back_look")[0]
    assert "looking back over shoulder" in look["character_actions"][1] and "facing away" not in look["prompt_tags"]
    hem, wedgie = pick("hem_fix_back")[0], pick("wedgie_fix")[0]
    assert "white lace panties" in hem["character_outfits"][1] and "black lace panties" in pick("hem_fix_back")[1]["character_outfits"][2]
    assert "looking back" in hem["negative_prompt"] and "facing away" in hem["prompt_tags"]
    assert "wedgie" not in wedgie["negative_prompt"].split(", ") and "fixing wedgie" in wedgie["character_actions"][1]
    assert "panty bulge between thighs" in pick("bulge_back")[0]["character_actions"][1]
    assert "{after" not in str(build_collection(pair, options))
    # ショーツをはく場面は全身で特徴なしの股
    assert "featureless crotch" in pick("panties_on")[0]["character_outfits"][1]
    # しゃがむのは脚を閉じた版と、脚を開いて特徴なしの股の版
    closed, opened = pick("squat")[0], pick("squat_open")[0]
    assert "spread legs" in closed["negative_prompt"].split(", ") and "knees together" in closed["character_actions"][1]
    assert "spread legs" in opened["character_actions"][1] and "featureless crotch" in opened["character_outfits"][1]
    assert "spread legs" not in opened["negative_prompt"].split(", ") and "2::pussy::" in opened["negative_prompt"]
    # タオルの場面はタオルを打ち消さない。股を拭く場面は特徴なしで、性器を打ち消す
    crotch = pick("towel_crotch")[0]
    assert "wiping crotch with towel" in crotch["character_actions"][1] and "featureless crotch" in crotch["character_outfits"][1]
    assert "towel" not in crotch["negative_prompt"].split(", ") and "2::pussy::" in crotch["negative_prompt"]
    assert "towel" in pick("lotion_body")[0]["negative_prompt"].split(", ")
    # 湯船から上がるのは片足を床に(縁に腰掛けない)
    assert "sitting" in pick("step_out")[0]["negative_prompt"].split(", ")
    # 2人の場面は全員で1コマ(1人なら描かない)。舌出し・よだれ版も
    hair = pick("duo_hair_drool")[0]
    assert len(hair["character_ids"]) == 2 and "drying the other girl's hair" in hair["prompt_tags"]
    assert all("drooling" in a for a in hair["character_actions"].values()) and "kiss" in hair["negative_prompt"]
    assert pick("duo_lotion", pair[:1]) == []
    milk = pick("milk_tongue")[0]
    assert "tongue out" in milk["character_actions"][1] and "drooling" not in milk["character_actions"][1]


# ---- お風呂上がりのまったり時間(evening_relax) ----


def test_evening_relax_has_solo_and_duo_scenes_in_roomwear() -> None:
    pair = [{"id": 1, "name": "あいり"}, {"id": 2, "name": "りこ"}]
    options = CollectionOptions(kind="evening_relax", themes=["テレビ", "お菓子", "ゲーム", "読書", "うとうと"])
    pick = lambda key, who=pair: build_collection(who, CollectionOptions(kind="evening_relax", poses=[key]))["scenes"]  # noqa: E731
    scenes = build_collection(pair, options)["scenes"]
    # 1人の場面 5 x 2人 + 2人の場面 5(全員で1コマ)
    assert len(scenes) == 5 * 2 + 5
    # 部屋着はキャラの順(1人目ピンクのパジャマ、2人目グレーのTシャツ)。胸は出さず、商品名も描かない
    tv = pick("tv")
    assert "pink pajamas" in tv[0]["character_outfits"][1] and "oversized grey t-shirt" in tv[1]["character_outfits"][2]
    assert "1.3::nipples::" in tv[0]["negative_prompt"] and "logo" in tv[0]["negative_prompt"]
    assert "{after" not in str(scenes)
    # 2人の場面は1コマに2人(1人なら描かない)。寝落ちは2人とも目を閉じる
    doze = pick("duo_doze")[0]
    assert doze["character_ids"] == [1, 2] and "both girls asleep" in doze["prompt_tags"]
    assert "open eyes" in doze["negative_prompt"] and "kiss" in doze["negative_prompt"]
    assert pick("duo_read", pair[:1]) == []


def test_evening_relax_underwear_part_has_chest_tongue_drool_and_bulge() -> None:
    pair = [{"id": 1, "name": "あいり"}, {"id": 2, "name": "りこ"}]
    pick = lambda key, who=pair: build_collection(who, CollectionOptions(kind="evening_relax", poses=[key]))["scenes"]  # noqa: E731
    uw = build_collection(pair, CollectionOptions(kind="evening_relax", themes=["下着でまったり"]))["scenes"]
    # 下着の場面 5 x 4版 x 2人 + 2人の場面 5 x 4版 + 後ろから股の丸み 2 x 2人 + 仰向け 3 x 4版 x 2人
    assert len(uw) == 5 * 4 * 2 + 5 * 4 + 2 * 2 + 3 * 4 * 2
    # 下着はキャラの順(白・黒のレース)。下着の版は胸を隠し、股は打ち消す
    tv = pick("uw_tv")
    assert "white lace bra" in tv[0]["character_outfits"][1] and "black lace bra" in tv[1]["character_outfits"][2]
    assert "1.3::nipples::" in tv[0]["negative_prompt"] and "cameltoe" in tv[0]["negative_prompt"]
    assert "cleavage" not in tv[0]["negative_prompt"]
    # 胸出し版: 1人はブラを下にずらす。2人のゲーム・寝落ちはブラを持ち上げる
    off = pick("uw_tv_off")[0]
    assert "bra pulled down under breasts" in off["character_actions"][1] and "covered nipples" in off["negative_prompt"]
    assert "1.3::nipples::" not in off["negative_prompt"]
    lift = pick("uw_duo_game_off")[0]
    assert all("bra lift" in a for a in lift["character_actions"].values())
    # 舌出し・よだれ版はブラを着けたまま
    drool = pick("uw_snack_drool")[0]
    assert "drooling" in drool["character_actions"][1] and "1.3::nipples::" in drool["negative_prompt"]
    # 後ろから股の丸み(1人ずつ)
    bulge = pick("uw_fours")
    assert len(bulge) == 2 and "panty bulge between thighs" in bulge[0]["character_actions"][1]
    assert pick("uw_duo_read_off", pair[:1]) == []
    # 仰向け: 脚を上げる場面はニーハイを打ち消す。胸出し版は乳首の形がキャラごと(半陥没・勃起)
    up = pick("uw_back_legs_up")[0]
    assert "panty bulge between thighs" in up["character_actions"][1] and "thighhighs" in up["negative_prompt"]
    shaped = build_collection(pair, CollectionOptions(kind="evening_relax", poses=["uw_back_legs_open_off"],
                                                      character_nipple_shapes={1: "puffy_inverted", 2: "erect"}))["scenes"]
    assert "puffy areolae" in shaped[0]["character_outfits"][1] and "erect nipples" in shaped[1]["character_outfits"][2]
    assert "bra pulled down under breasts" in shaped[0]["character_actions"][1]
    assert [s["character_ids"] for s in pick("uw_back_spread_drool")] == [[1], [2]]


def test_evening_relax_rear_closeup_part_is_headless() -> None:
    pair = [{"id": 1, "name": "あいり"}, {"id": 2, "name": "りこ"}]
    every = build_collection(pair, CollectionOptions(kind="evening_relax", themes=["お尻のアップ"]))["scenes"]
    # ショーツの5ポーズ x 2人 + 並んだ1コマ 5 + 下ろした版(3状態 x 2ポーズ + 脚を開く4ポーズ) x 2人
    assert len(every) == 5 * 2 + 5 + (3 * 2 + 4) * 2
    rear = [s for s in every if "bare ass" not in str(s["character_outfits"])]
    assert len(rear) == 5 * 2 + 5
    from python.framing_presets import is_headless

    for scene in rear:
        # 頭が入らない構図の印があり(コマの生成が顔・髪のタグを外す)、場所のタグにも髪は無い
        assert is_headless(scene["prompt_tags"]) and "hair" not in scene["prompt_tags"]
        assert "upper body" in scene["negative_prompt"] and "bra" in scene["negative_prompt"]
    solo = [s for s in rear if len(s["character_ids"]) == 1]
    # ショーツだけ(白・黒のレース)。股の丸みは描き、ブラは着けない
    assert "white lace panties" in solo[0]["character_outfits"][1] and "bra" not in solo[0]["character_outfits"][1]
    assert "panty bulge between thighs" in solo[0]["character_actions"][1]
    duo = [s for s in rear if len(s["character_ids"]) == 2]
    assert len(duo) == 5 and "lying on stomach side by side" in duo[0]["prompt_tags"]
    # 1人なら並んだコマは描かない
    assert len(build_collection(pair[:1], CollectionOptions(kind="evening_relax", themes=["お尻のアップ"]))["scenes"]) == 5 + 10
    pick = lambda key: build_collection(pair, CollectionOptions(kind="evening_relax", poses=[key]))["scenes"]  # noqa: E731
    # ショーツを片足に掛ける版: キャラの色のショーツ、脚を閉じ、股は featureless。性器・肛門は強く打ち消す
    oneleg = pick("bare_oneleg_stand")
    assert [s["character_ids"] for s in oneleg] == [[1], [2]]
    assert "white lace panties hanging on one leg" in oneleg[0]["character_outfits"][1]
    assert "black lace panties hanging on one leg" in oneleg[1]["character_outfits"][2]
    assert "legs together" in oneleg[0]["character_actions"][1] and "featureless crotch" in oneleg[0]["character_outfits"][1]
    assert is_headless(oneleg[0]["prompt_tags"])
    for scene in oneleg:
        assert all(t in scene["negative_prompt"] for t in ("2::pussy::", "1.8::anus::", "1.9::clitoris::", "pubic hair"))
    # 脚を開く版: なめらかで丸い股、脱いだショーツは傍に
    opened = pick("bare_open_kneel")[0]
    assert "thighs apart" in opened["character_actions"][1]
    assert "1.8::featureless crotch::" in opened["character_outfits"][1] and "round crotch" in opened["character_outfits"][1]
    assert "white lace panties on bed beside her" in opened["character_outfits"][1]


def test_evening_relax_sleeping_hug_part_is_duo_only_in_three_outfits() -> None:
    pair = [{"id": 1, "name": "あいり"}, {"id": 2, "name": "りこ"}]
    hugs = build_collection(pair, CollectionOptions(kind="evening_relax", themes=["抱き合って眠る"]))["scenes"]
    # 4構図 x 部屋着・下着・裸、どれも2人で1コマ(横長)
    assert len(hugs) == 4 * 3 and all(s["character_ids"] == [1, 2] for s in hugs)
    assert all(s["panel_size"] == "landscape" for s in hugs)
    # 1人なら描かない
    assert build_collection(pair[:1], CollectionOptions(kind="evening_relax", poses=["hug_face"]))["scenes"] == []
    pick = lambda key: build_collection(pair, CollectionOptions(kind="evening_relax", poses=[key]))["scenes"][0]  # noqa: E731
    for key in ("hug_face", "hug_chest_uw", "hug_morning_nude"):
        scene = pick(key)
        # 2人とも寝顔: 目を閉じるタグを強く、開いた目・片目つぶりを打ち消す。キスはしない
        assert "both eyes closed" in scene["prompt_tags"]
        assert all("1.8::closed eyes::" in a for a in scene["character_actions"].values())
        assert "1.6::open eyes::" in scene["negative_prompt"] and "one eye closed" in scene["negative_prompt"]
        assert "kiss" in scene["negative_prompt"]
    room = pick("hug_face")
    assert "nude" in room["negative_prompt"] and "nipples" not in room["character_outfits"][1]
    morning = pick("hug_morning_uw")
    assert "morning sunlight through curtains" in morning["prompt_tags"] and "night" not in morning["prompt_tags"]
    # 裸: 乳首を描き、股は featureless。性器・肛門は強く打ち消す
    nude = pick("hug_tangle_nude")
    assert "nude" in nude["character_outfits"][1] and "1.6::featureless crotch::" in nude["character_outfits"][2]
    assert all(t in nude["negative_prompt"] for t in ("2::pussy::", "1.8::anus::", "1.8::clitoris::", "pubic hair"))
    assert "legs intertwined" in nude["prompt_tags"]



# ---- お出かけの支度(outing_prep) ----


def test_outing_prep_runs_from_waking_up_to_leaving() -> None:
    pair = [{"id": 1, "name": "あいり"}, {"id": 2, "name": "りこ"}]
    scenes = build_collection(pair, CollectionOptions(kind="outing_prep"))["scenes"]
    # 1人の場面 46 x 2人 + 2人で1コマの場面 19
    assert len(scenes) == 46 * 2 + 19
    pick = lambda key: build_collection(pair, CollectionOptions(kind="outing_prep", poses=[key]))["scenes"]  # noqa: E731
    # 朝はパジャマ・部屋着、服選びは下着、出かけるのはキャラの順のお出かけ服。胸は出さない
    wake = pick("duo_wake")
    assert len(wake) == 1 and wake[0]["character_ids"] == [1, 2] and wake[0]["panel_size"] == "landscape"
    assert "pink pajamas" in wake[0]["character_outfits"][1] and "oversized grey t-shirt" in wake[0]["character_outfits"][2]
    assert "still sleeping" in wake[0]["character_actions"][2]
    change = pick("change")[0]
    assert "white lace bra" in change["character_outfits"][1] and "nipples" in change["negative_prompt"]
    go = pick("duo_go")[0]
    assert "beige trench coat" in go["character_outfits"][1] and "black leather jacket" in go["character_outfits"][2]
    assert "walking arm in arm" in go["prompt_tags"]
    # 朝ごはんは横から向かい合わせ、テーブル越しの脚を打ち消す
    assert "legs under table" in pick("duo_breakfast")[0]["negative_prompt"]
    # トイレは座った体勢だけ。排泄・下着を下ろした姿は打ち消し、トイレットペーパーは場所に入れない
    for key in ("toilet_front", "toilet_side", "toilet_phone"):
        for scene in pick(key):
            assert "sitting on toilet" in scene["character_actions"][scene["character_ids"][0]]
            assert all(t in scene["negative_prompt"] for t in ("peeing", "urine", "feces", "panties around legs", "pants down"))
            assert "toilet paper" not in scene["prompt_tags"]
            assert "trench coat" in str(scene["character_outfits"]) or "leather jacket" in str(scene["character_outfits"])
    knock = pick("knock")[0]
    assert "closed toilet door" in knock["prompt_tags"] and "open door" in knock["negative_prompt"]
    # 1人なら一緒の場面は描かない
    assert len(build_collection(pair[:1], CollectionOptions(kind="outing_prep"))["scenes"]) == 56


def test_outing_prep_toilet_undress_scenes_keep_the_crotch_featureless() -> None:
    four = [{"id": i, "name": f"c{i}"} for i in range(1, 5)]
    toilet = [s for s in build_collection(four, CollectionOptions(kind="outing_prep", themes=["トイレ"]))["scenes"]]
    undress = [s for s in toilet if "featureless crotch" in str(s["character_outfits"])]
    # 横から4・後ろ姿4・お尻のアップ3・股の丸み3・便器の中から2・便座の輪1・座った正面と見下ろし(履いたまま以外)6 を4人分
    assert len(undress) == 23 * 4
    for scene in undress:
        negative = scene["negative_prompt"]
        # 排泄・性器・肛門は描かない
        assert all(t in negative for t in ("peeing", "urine", "feces", "toilet paper", "1.9::vulva::", "1.8::anus::"))
        assert "toilet paper" not in scene["prompt_tags"]
        outfit = next(iter(scene["character_outfits"].values()))
        # コートは脱いでいる
        assert "coat" not in outfit and "jacket" not in outfit
    pick = lambda key: build_collection(four, CollectionOptions(kind="outing_prep", poses=[key]))["scenes"]  # noqa: E731
    # 服はキャラの順のお出かけ服を下ろした姿(スカート・タイツ・ジーンズ)
    down = [next(iter(s["character_outfits"].values())) for s in pick("toilet_down_side")]
    assert "long beige pleated skirt pulled down to thighs" in down[0] and "black tights pulled down to thighs" in down[1]
    assert "blue jeans pulled down to thighs" in down[2] and "red panties pulled down to thighs" in down[3]
    # 後ろ姿は振り返りを打ち消す。お尻・股のアップは頭なしの構図
    assert "1.9::looking back::" in pick("toilet_up_back")[0]["negative_prompt"]
    assert "out of frame" in pick("toilet_sit_round")[0]["prompt_tags"]
    assert "round crotch between thighs" in str(pick("toilet_sit_round")[0]["character_outfits"])
    # 便座の輪は、膝まで下ろしたショーツと太ももを入れ、股を覆うショーツを打ち消す
    ring = pick("toilet_seat_ring")
    assert "toilet seat ring" in ring[0]["prompt_tags"] and "out of frame" in ring[0]["prompt_tags"]
    assert "white lace panties around knees" in str(ring[0]["character_outfits"])
    assert "blue jeans around knees" in str(ring[2]["character_outfits"])
    assert "panties on crotch" in ring[0]["negative_prompt"]
    # 便座に座った正面・見下ろし。手は便座の脇、下の服は足首、ショーツは膝・足首・片足・履いたまま
    hip = pick("toilet_hip_closed")
    assert "hands resting on toilet seat beside hips" in hip[0]["character_actions"][1]
    assert "camera at hip height" in hip[0]["character_actions"][1]
    assert "white lace panties around knees" in hip[0]["character_outfits"][1]
    assert "blue jeans around ankles" in hip[2]["character_outfits"][3]
    assert "white lace panties around ankles" in pick("toilet_above_open")[0]["character_outfits"][1]
    assert "from above" in pick("toilet_above_open")[0]["character_actions"][1]
    assert "hanging on one leg" in pick("toilet_hip_oneleg")[0]["character_outfits"][1]
    worn = pick("toilet_above_worn")[0]
    assert "wearing white lace panties" in worn["character_outfits"][1] and "featureless crotch" not in worn["character_outfits"][1]
    assert "1.8::cameltoe::" in worn["negative_prompt"] and "panties pulled down" in worn["negative_prompt"]


def test_outing_prep_walk_escalator_and_inside_skirt_scenes() -> None:
    four = [{"id": i, "name": f"c{i}"} for i in range(1, 5)]
    pair = four[:2]
    pick = lambda key, chars=four: build_collection(chars, CollectionOptions(kind="outing_prep", poses=[key]))["scenes"]  # noqa: E731
    # 散歩は2人以上なら全員で1コマ、お出かけ服のまま外。1人ならその人だけ
    walk = pick("walk_avenue", pair)
    assert len(walk) == 1 and walk[0]["character_ids"] == [1, 2] and "walking arm in arm" in walk[0]["character_actions"][1]
    assert "beige trench coat" in walk[0]["character_outfits"][1] and "indoors" in walk[0]["negative_prompt"]
    assert len(pick("walk_avenue", pair[:1])) == 1
    # 靴を履く後ろ姿は2人目が前屈み、1人目は外で待つ。タイツ越しのショーツ
    shoes = pick("walk_shoes_peek", pair)[0]
    assert "bent over" in shoes["character_actions"][2] and "waiting" in shoes["character_actions"][1]
    assert "black lace panties under black pantyhose" in shoes["character_outfits"][2]
    assert "1.6::cameltoe::" in shoes["negative_prompt"] and "1.9::vulva::" in shoes["negative_prompt"]
    # スカートの中は頭なしの構図で、キャラの順の服のスカートとショーツ。ジーンズの服はデニムのスカートにする
    for key in ("skirt_center", "skirt_closed", "skirt_open", "skirt_rear", "skirt_hem"):
        scenes = pick(key)
        assert len(scenes) == 4
        for scene in scenes:
            assert "out of frame" in scene["prompt_tags"] and "view from inside skirt" in scene["prompt_tags"]
            assert all(t in scene["negative_prompt"] for t in ("1.9::vulva::", "1.8::anus::", "see-through panties", "no panties"))
        outfits = [next(iter(s["character_outfits"].values())) for s in scenes]
        assert "long beige pleated skirt" in outfits[0] and "white lace panties" in outfits[0]
        assert "black pantyhose" in outfits[1] and "blue denim long skirt" in outfits[2] and "jeans" not in outfits[2]
        assert "red plaid skirt" in outfits[3]
    # 服の名前の差し込みが残らない
    text = str(build_collection(four, CollectionOptions(kind="outing_prep"))["scenes"])
    assert not any(slot in text for slot in ("{upskirt_wear}", "{skirt_name}", "{panties_name}", "{legwear}"))
    assert "photo inset" in pick("skirt_inset")[0]["prompt_tags"]
    assert "panties visible" in pick("esc_talk", pair)[0]["character_actions"][2]


# ---- 魅力的なポーズ(charm_poses) ----


def test_charm_poses_places_beds_and_prone_views() -> None:
    four = [{"id": i, "name": f"c{i}"} for i in range(1, 5)]
    pair = four[:2]
    # 1人なら場所 10 + ベッド 12、2人なら場所は全員で1コマ 10 + ベッド 12 x 2 + 並んだ場面 4
    assert len(build_collection(pair[:1], CollectionOptions(kind="charm_poses"))["scenes"]) == 22
    assert len(build_collection(pair, CollectionOptions(kind="charm_poses"))["scenes"]) == 10 + 12 * 2 + 4
    pick = lambda key, chars=four: build_collection(chars, CollectionOptions(kind="charm_poses", poses=[key]))["scenes"]  # noqa: E731
    # 場所ごとの服はキャラの順に交互、胸は出さない
    beach = pick("beach")[0]
    assert beach["character_ids"] == [1, 2, 3, 4]
    assert "white bikini" in beach["character_outfits"][1] and "black bikini" in beach["character_outfits"][2]
    assert "white bikini" in beach["character_outfits"][3] and "1.9::vulva::" in beach["negative_prompt"]
    assert "nipples" in pick("cafe")[0]["negative_prompt"]
    # 胸を見せるのはキャラの順のルームウェア、乳首を描く
    show = [next(iter(s["character_outfits"].values())) for s in pick("show")]
    assert "pink pajama shirt unbuttoned" in show[0] and "grey t-shirt lifted" in show[1]
    assert "pulling own nipples outward" in pick("pinch")[0]["character_actions"][1]
    # 股はショーツ越しの丸みだけ。性器・肛門・ボディスーツは打ち消す
    for key in ("spread", "legs_up_hold", "legs_up_spread", "prone_away", "prone_hips"):
        for scene in pick(key):
            assert all(t in scene["negative_prompt"] for t in ("1.9::vulva::", "1.8::anus::", "no panties"))
    assert "2::bodysuit::" in pick("legs_up_spread")[0]["negative_prompt"]
    # 振り返らない後ろ姿は、振り返り・顔を打ち消す
    away = pick("prone_hips")[0]
    assert "2::looking back::" in away["negative_prompt"] and "back of head" in str(away["character_actions"])
    # 並んだ場面は2人以上のときだけ
    assert pick("duo_prone_close", pair[:1]) == [] and len(pick("duo_prone_close", pair)) == 1


# ---- 紅葉の温泉旅行(onsen_trip) ----


def test_onsen_trip_runs_from_arrival_to_poses() -> None:
    four = [{"id": i, "name": f"c{i}"} for i in range(1, 5)]
    pair = four[:2]
    # 1人なら旅 12 + ポーズ 7、2人なら旅は全員で1コマ 12 + ポーズ 7 x 2 + 並んだM字開脚 1
    assert len(build_collection(pair[:1], CollectionOptions(kind="onsen_trip"))["scenes"]) == 19
    assert len(build_collection(pair, CollectionOptions(kind="onsen_trip"))["scenes"]) == 12 + 7 * 2 + 1
    pick = lambda key, chars=four: build_collection(chars, CollectionOptions(kind="onsen_trip", poses=[key]))["scenes"]  # noqa: E731
    # 服はキャラの順(旅の私服・浴衣)。服の場面は乳首を打ち消す
    arrive = pick("arrive")[0]
    assert "beige knit cardigan" in arrive["character_outfits"][1] and "black denim jacket" in arrive["character_outfits"][2]
    assert "nipples" in arrive["negative_prompt"]
    assert "lavender yukata" in pick("room")[0]["character_outfits"][3]
    # 裸は湯気・泡・タオルで隠さず、性器・肛門を打ち消す
    soak = pick("soak")[0]
    assert all(t in soak["negative_prompt"] for t in ("steam", "foam", "1.9::vulva::", "1.8::anus::"))
    assert "completely nude" in soak["character_outfits"][1]
    # 後ろ姿は振り返り・正面を打ち消す
    walk = pick("walk")[0]
    assert "facing away" in walk["prompt_tags"] and "2::from front::" in walk["negative_prompt"]
    # 四つん這い・座りポーズは1人ずつで、股は featureless の丸み
    for key in ("fours_pov", "fours_under", "fours_rear", "wariza_tongue", "mlegs_drool"):
        scenes = pick(key)
        assert len(scenes) == 4
        assert all("1.8::featureless crotch::" in next(iter(s["character_outfits"].values())) for s in scenes)
    assert "1.8::upside-down::" in pick("fours_rear")[0]["negative_prompt"]
    assert "drooling" in str(pick("mlegs_drool")[0]["character_actions"])
    assert pick("duo_mlegs", pair[:1]) == [] and len(pick("duo_mlegs", pair)) == 1


# ---- 牧場の乳搾り(milk_farm) ----


def test_milk_farm_runs_from_cleavage_to_changing() -> None:
    four = [{"id": i, "name": f"c{i}"} for i in range(1, 5)]
    pair = four[:2]
    # 1人なら 56 場面。2人なら牛の乳搾り・後片付け2つ・着替え終わりは全員で1コマ。並んだ乳搾り9場面は2人以上だけ
    assert len(build_collection(pair[:1], CollectionOptions(kind="milk_farm"))["scenes"]) == 56
    assert len(build_collection(pair, CollectionOptions(kind="milk_farm"))["scenes"]) == 52 * 2 + 4 + 9
    pick = lambda key, chars=four: build_collection(chars, CollectionOptions(kind="milk_farm", poses=[key]))["scenes"]  # noqa: E731
    # 前屈みは服を着て、乳首を打ち消す。服はキャラの順
    deep = pick("bend_deep")
    assert "oversized white t-shirt" in deep[0]["character_outfits"][1] and "loose white tank top" in deep[1]["character_outfits"][2]
    assert "2::nipples::" in deep[0]["negative_prompt"] and "navel visible through the gap" in str(deep[0]["character_actions"])
    # 牛の乳搾りは全員で1コマ(作業着)
    cow = pick("cow_milk", pair)
    assert len(cow) == 1 and "denim overalls" in cow[0]["character_outfits"][1]
    # 牛柄ビキニはトップをずらして乳首を描き、尻尾はお尻の真ん中
    tail = pick("tail_rear")[0]
    assert "cow print bikini top pulled down" in tail["character_outfits"][1]
    assert "1.8::tail base at the center of the buttocks::" in tail["character_outfits"][1]
    # ボトムなしは股を featureless にして、ボトム・下着を打ち消す
    for key in ("bare_mlegs", "gani_under", "half_hip_rear", "ok_drool"):
        scene = pick(key, pair[:1])[0]
        assert "1.9::featureless crotch::" in scene["character_outfits"][1] and "bottomless" in scene["character_outfits"][1]
        assert "1.6::bikini bottom::" in scene["negative_prompt"] and "1.9::vulva::" in scene["negative_prompt"]
    # 中腰はしゃがみ込みを打ち消し、膝を外に向ける。手は3通り
    half = pick("half_head_diag", pair[:1])[0]
    assert "1.6::squatting::" in half["negative_prompt"] and "knees pointing outward" in half["character_actions"][1]
    assert "hands behind head" in half["character_actions"][1]
    # 後頭部だけのPOVは振り返り・顔を打ち消す
    assert "1.8::looking back::" in pick("bale_pov", pair[:1])[0]["negative_prompt"]
    # 着替え: ショーツ・トップス・私服はキャラの順
    assert "black lace panties" in pick("panties_on", pair)[1]["character_outfits"][2]
    # 並んだ乳搾り: 2人で1コマ(横長)。膝をつく搾乳器は牛舎を先頭に書き、白背景・四つん這いを打ち消す
    duo = pick("duo_kneel_front_above", pair)
    assert len(duo) == 1 and duo[0]["panel_size"] == "landscape"
    assert duo[0]["prompt_tags"].startswith("1.7::inside a wooden barn::") and "1.6::kneeling side by side::" in duo[0]["prompt_tags"]
    assert "1.6::white background::" in duo[0]["negative_prompt"] and "peace sign" in duo[0]["character_actions"][2]
    assert "1.8::looking back::" in pick("duo_kneel_back_below_away", pair)[0]["negative_prompt"]
    assert "milk spraying from nipple" in pick("duo_self", pair)[0]["character_actions"][2]
    # 1人なら並んだ場面は飛ばす
    assert pick("duo_self", pair[:1]) == []
    dressed = pick("dressed", pair)
    assert len(dressed) == 1 and "black leather jacket" in dressed[0]["character_outfits"][2]


# ---- かゆい日のポーズ集(itchy_poses) ----


def test_itchy_poses_runs_from_half_squat_to_face_down() -> None:
    pair = [{"id": 1, "name": "あいり"}, {"id": 2, "name": "りこ"}]
    # 1人なら 123 場面。全員で1コマの場面はないので、2人なら倍
    assert len(build_collection(pair[:1], CollectionOptions(kind="itchy_poses"))["scenes"]) == 123
    assert len(build_collection(pair, CollectionOptions(kind="itchy_poses"))["scenes"]) == 246
    pick = lambda key: build_collection(pair, CollectionOptions(kind="itchy_poses", poses=[key]))["scenes"]  # noqa: E731
    # どの場面も乳首を打ち消し、自慰・fingering を打ち消す
    for key in ("half_beach_look", "crotch_scratch_living_front", "leg_scratch_low", "fd_front_scratch_face_bare"):
        neg = pick(key)[0]["negative_prompt"]
        assert "nipples" in neg and "1.9::fingering::" in neg and "1.9::masturbation::" in neg
    # 服はキャラの順(白 → 黒)
    lift = pick("lift_street_look")
    assert "beige pleated mini skirt" in lift[0]["character_outfits"][1]
    assert "black pleated mini skirt" in lift[1]["character_outfits"][2]
    assert "1.8::skirt lift::" in lift[0]["character_actions"][1] and "1.8::grabbing own ass::" in lift[0]["character_actions"][1]
    # 振り返らない場面は振り返り・顔を打ち消す
    assert "1.8::looking back::" in pick("half_gym_away")[0]["negative_prompt"]
    assert "1.8::looking back::" in pick("fd_away_cover_below")[0]["negative_prompt"]
    # 脱いだ・片足に巻き付けた場面は股を featureless にして、性器・肛門を強く打ち消す
    for key in ("in_front_off", "uncover_morning_low", "leg_cover_front", "focus_mlegs_cover_front", "fd_grab_bare_side"):
        scene = pick(key)[0]
        assert "1.9::featureless crotch::" in scene["character_outfits"][1]
        assert "1.9::vulva::" in scene["negative_prompt"] and "1.9::anus::" in scene["negative_prompt"]
    # ショーツは片足に巻き付け(太もものショーツは打ち消す)
    leg = pick("leg_scratch_front")[0]
    assert "1.8::panties around one leg::" in leg["character_outfits"][1] and "panties around thighs" in leg["negative_prompt"]
    # 股を掻く手は下腹・腰に逃がさない
    assert "hand on stomach" in pick("crotch_grab_office_low")[0]["negative_prompt"]
    # 下着を履いた場面は股を featureless にしない
    assert "featureless crotch" not in pick("focus_squat_panties_below")[0]["character_outfits"][1]

