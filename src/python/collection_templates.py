"""
下着・水着のコレクションと、からかいコレクション・ヌード写真集の漫画を、好きなキャラで作るためのテンプレート。

テーマ(衣装)とポーズを組み合わせて、台本(1シーン=1コマ。routes/story.py の /api/story/scripted と同じ形)を作る。
- コレクション: テーマごとに、キャラが一人ずつ立ちポーズで登場する(見出しの風景のコマ付き)。
- からかいコレクション: 選んだポーズを、キャラ全員がそれぞれ1コマずつ演じる(衣装はテーマを順に回す)。
  食い込み(wedgie)のポーズは、自分で引き上げてからかう場面としてだけ使う。
- ヌード写真集: 撮影場所(スタジオ・朝のベッド・窓辺・バスタブ・夕暮れのヴィラ)ごとに、見出しの風景のコマと、
  その場所のポーズをキャラ全員がそれぞれ演じる(夜宮すみれの写真集 物語299 から作った。2026-11-14)。
- ヌード写真集 〜旅する素肌〜(nude2): 和室・森の泉・アトリエ・夜景のペントハウス・夜明けの砂丘で、下からの構図・
  お尻を突き出すポーズ・いろいろな表情を多めにした2つ目のパターン(物語302・303 で試作)。
- はだかの一日(nude_day): 休日、ひとり暮らしの部屋で服を着ずに過ごす朝から夜までの24場面(柚原ちひろ 物語312 から
  作った。2026-11-16)。こちらは乳首を描き(形は nipple_shape で選ぶ)、性器は描かない(featureless crotch)。
  性的な行為はない。
- 同じ作り(乳首を描く場面集 SCENE_BOOKS)で、温泉旅行(nude_onsen)・裸エプロン(nude_apron)・ヌードモデルのアトリエ
  (nude_atelier)・季節のはだか(nude_seasons)・着替え(nude_strip。衣装ごとに少しずつ脱ぐ)・体の洗い方(nude_wash)・
  グラビア撮影会(nude_gravure。ローレッグの水着・半ケツ・下からの見上げ・乳輪のはみ出し・着替え・乳首をつまむ・スクワット)・
  プールとプールサイド(nude_pool。水着の場面の合間にトップスをずらした版。2人以上なら並んで描く場面がある)・
  下着と部屋着(nude_lounge。下着・部屋着・パジャマの場面の合間にずらした版。夜は乳首をつまむ・舌を出す・よだれ)・
  脱いでお風呂(nude_bath。部屋着・下着を脱ぐ → 洗い場 → 湯船のいろいろな構図)・
  お風呂上がり(nude_afterbath。湯船から上がる → 体を拭く → 全身のスキンケア → しゃがむ・ドライヤー・牛乳)。
  お風呂上がりのまったり時間(evening_relax。部屋着でテレビ・お菓子・ゲーム・読書・うとうと。2人なら体を寄せ合う。
  後半は下着で同じ場面と胸出し・舌出し・よだれ版、股の丸みが見える後ろからの2場面と仰向けの3場面。
  最後に顔・頭の入らないお尻のアップ 5 ポーズ(2人なら並んだ1コマも)と、ショーツを下ろす・片足に掛ける・
  脱ぐ版、脚を開いた featureless の版。2人以上なら、抱き合って眠る4構図を部屋着・下着・裸で)。
  お出かけの支度(outing_prep。起床 → 洗顔・歯磨き → 朝ごはん → メイク → 着替え → トイレ → お出かけ → 散歩 →
  エスカレーター → スカートの中。胸は出さない。
  トイレは服を着て座る体勢と、服を下ろす → 座りかける → 立ち上がる → 服を上げるを横から・後ろから・お尻のアップ・
  股の丸み・便器の中から・便座に座ったところを腰の高さから正面と上から見下ろして描く。散歩は外を歩く8場面と玄関で
  靴を履く後ろ姿(タイツ越しのショーツ)、エスカレーターは下の段から見上げる・スカートの中・股の丸み、スカートの中は
  頭なしでショーツを真ん中に・足を閉じる/開く・お尻側・裾の外がちらっと見える・全身の差し込み。排泄・性器は描かない。
  2人なら一緒に支度する場面も)。
  魅力的なポーズ(charm_poses。いろいろな場所で服を着たポーズ 10 場面(2人以上なら全員で1コマ)と、ベッドで
  ルームウェア・下着の胸を見せる・乳首をつまんで引っ張る・仰向けで脚を開く・脚を上げる・お尻を突き出す・うつ伏せを
  足の方から・足を外してお尻を大きく・振り返らず脚を開く・腰を少し上げて股の丸み。股はショーツ越しの丸みだけ)。
  紅葉の温泉旅行(onsen_trip。旅館に到着 → 和室で浴衣 → 脱衣所 → 露天風呂へ歩く後ろ姿・かけ湯・足先を湯に・
  胸まで浸かる・岩に腰掛ける・背中を流す → 夜の露天風呂でお酒 → はだけた浴衣で布団 → 朝風呂の後ろ姿。2人以上なら
  全員で1コマ。最後に1人ずつ、四つん這い(POV・体の真下から・後ろの低い位置から)と女の子座り・M字開脚の舌出し・よだれ。
  乳首を描き、股は featureless のなめらかな丸み)。
  牧場の乳搾り(milk_farm。服を着て前屈み(谷間・垂れた胸の間からおへそ・四つん這い・深いお辞儀。乳首は出さない) →
  牛の乳搾り(2人以上なら全員で1コマ) → 牛柄ビキニのトップをずらして自分の乳搾り(2人以上なら並んで) →
  2人以上なら並んで膝をついて搾乳器(前・斜め前の上/下、後ろの上/下の振り返りあり/なし) → 搾乳器で四つん這い(膝をつく /
  膝を伸ばして横・斜め前・お尻側・POV・真下から) → 尻尾付きビキニ・M字開脚 → ボトムを脱いでM字開脚・四つん這い・
  うつ伏せ・干し草の上(後頭部だけのPOVも) → がに股(正面・下から・後ろ・後ろの下から・真下から股を覗く) →
  中腰のがに股を手(腰・膝・後頭部)× 画角(上・下・斜め前・斜め前の上・後ろの低い位置)、顔の前でOKサインの笑顔・
  舌出し・よだれ → 後片付け → ビキニを脱いで私服に着替える。乳首を描き、股は featureless のなめらかな丸み)。
  かゆい日のポーズ集(itchy_poses。中腰のがに股を後ろから(振り返りあり/なし) → お尻を指が食い込むほど掴む →
  スカートを捲って掴む(後ろの下からも) → お尻を掻く → 股下の丸みを掻く(後ろから・手を後ろに回して前から) →
  手を前にして股を掻く/掴む(服の上から) → 中腰・しゃがみ・四つん這い・仰向け・M字開脚・うつ伏せ → 下着の中に手を
  入れる・ずらす・脱ぐ → 股を隠さない → ショーツを片足に巻き付けて股を掻く・手で覆う → 股にフォーカス(M字開脚・
  しゃがみ・突っ伏し) → 突っ伏しを後ろから振り返らずに・お尻を掴む → 突っ伏しを真正面の上から。乳首は出さず、
  股は featureless のなめらかな丸み。掻くのは scratching だけで、自慰・fingering は打ち消す)。

描いてはいけないもの(乳首・乳輪・性器・cameltoe など)はネガティブで必ず打ち消す。ヌードは乳首・性器を描かない
featureless の絵で、湯気・モザイクで隠さない(はだかの一日だけは乳首を描く)。成人キャラ専用(年齢を入れた 18 歳以上のキャラだけ。呼び出し側で確かめる)。
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Any, Literal

from . import content_guard
from . import framing_presets
from . import vocabulary as vocab

Kind = Literal["lingerie", "swimsuit", "tease_lingerie", "tease_swimsuit", "nude", "nude2", "nude_day",
               "nude_onsen", "nude_apron", "nude_atelier", "nude_seasons", "nude_strip", "nude_wash", "nude_gravure", "nude_pool",
               "nude_lounge", "nude_bath", "nude_afterbath", "evening_relax", "outing_prep", "charm_poses", "onsen_trip", "milk_farm",
               "itchy_poses"]

KINDS: dict[str, str] = {
    "lingerie": "下着コレクション",
    "swimsuit": "水着コレクション",
    "tease_lingerie": "からかい下着コレクション",
    "tease_swimsuit": "からかい水着コレクション",
    "nude": "ヌード写真集",
    "nude2": "ヌード写真集 〜旅する素肌〜",
    "nude_day": "はだかの一日",
    "nude_onsen": "はだかの温泉旅行",
    "nude_apron": "裸エプロンの一日",
    "nude_atelier": "ヌードモデルのアトリエ",
    "nude_seasons": "季節のはだか",
    "nude_strip": "着替え(ストリップ)",
    "nude_wash": "体の洗い方",
    "nude_gravure": "グラビア撮影会",
    "nude_pool": "プールとプールサイド",
    "nude_lounge": "下着と部屋着",
    "nude_bath": "脱いでお風呂",
    "nude_afterbath": "お風呂上がり",
    "evening_relax": "お風呂上がりのまったり時間",
    "outing_prep": "お出かけの支度",
    "charm_poses": "魅力的なポーズ",
    "onsen_trip": "紅葉の温泉旅行",
    "milk_farm": "牧場の乳搾り",
    "itchy_poses": "かゆい日のポーズ集",
}

# 場所(作画タグ)
STAGES = {
    "lingerie": "indoors, photo studio, curtain backdrop, soft lighting, elegant interior",
    "swimsuit": "outdoors, beach, summer, blue sky, ocean, sunlight, white sand",
    "tease_lingerie": "indoors, bedroom, bed, soft lighting, curtains, warm light",
    "tease_swimsuit": "outdoors, beach, summer, blue sky, ocean, sunlight, white sand",
}
ITEM = {"lingerie": "lingerie", "swimsuit": "swimsuit", "tease_lingerie": "lingerie", "tease_swimsuit": "swimsuit, wet, water drops"}

# 体つき(場面の服装の先頭に足す)。sheet はキャラシートの体型のまま
BODIES = {
    "sheet": "",
    # 引き締まった体(athletic・toned)は入れない(腹筋・背筋が強く出る)。戦うキャラなどはキャラシートの体型に書く
    "slender": "shiny skin, slender, slim waist, long legs, skindentation",
    "curvy": "shiny skin, curvy, slim waist, wide hips, thick thighs, skindentation",
}

# 打ち消す: 描いてはいけないもの(どのコマにも入れる)は、コンテンツガードの collection.content_negative(開発管理者のページ)
HAND_NEGATIVE = "bad hands, malformed hands, extra fingers, missing fingers, fused fingers, twisted wrist, extra arms, extra hands"
# 食い込みのポーズ以外では、引っ張る・食い込む絵にしない
NO_WEDGIE = "wedgie, pulling panties"
FACE_AWAY_NEGATIVE = "looking back, looking at viewer, looking over shoulder"
SIDE_NEGATIVE = "from side, side view, profile, three-quarter view, head visible, hair hanging beside legs"
# 前屈で、お尻の上に頭(お団子・ポニーテールの根元)が出る絵にしない
HEAD_ABOVE_NEGATIVE = (
    "head above hips, head visible above buttocks, hair bun above buttocks, ponytail above buttocks, head on top"
)
HAIR_UP_NEGATIVE = "ponytail, high ponytail, hair bun, updo, hair tie"
# 前屈で床へ垂れる髪(長い髪のキャラだけ。短い髪のキャラに付けるとロングヘアになる)
HANGING_HAIR = "hair hanging down to floor between hands"


def has_long_hair(appearance: str | None) -> bool:
    tags = {t.strip().lower() for t in (appearance or "").split(",")}
    return any(word in tags for word in vocab.items("collection.long_hair_tags"))


# 髪をまとめるとき外す髪型の語(まとめ髪の語に足して、三つ編み・ツインテールなど)
HAIR_STYLE_WORDS = {"braid", "braids", "twintails", "pigtails", "drill", "sidelocks"}


def hair_up_appearance(appearance: str | None) -> str:
    """容姿から髪型のタグを外し、お団子にまとめた容姿にする(体を洗う・湯船)。"""
    tags = [t.strip() for t in (appearance or "").split(",") if t.strip()]
    words = set(vocab.words("collection.hair_up_words")) | HAIR_STYLE_WORDS
    kept = [t for t in tags if not set(t.lower().replace("_", " ").split()) & words and t.lower() != "hair down"]
    return _join(", ".join(kept), "hair up, hair bun, updo")


def hair_down_appearance(appearance: str | None) -> str | None:
    """容姿からまとめ髪のタグを外し、髪を下ろした容姿にする。まとめ髪のタグが無ければ None(そのまま使う)。"""
    tags = [t.strip() for t in (appearance or "").split(",") if t.strip()]
    kept = [t for t in tags if not set(t.lower().replace("_", " ").split()) & vocab.words("collection.hair_up_words")]
    if len(kept) == len(tags):
        return None
    return _join(", ".join(kept), "hair down, hair hanging down")
# お尻を上げたポーズで、脚の間から後頭部が見える(顔の向きが体と合わない)絵にしない。逆さの顔は「股のぞき」のポーズだけ
HEAD_BETWEEN_LEGS = "head between legs, looking through legs, back of head between legs"


@dataclass(frozen=True)
class Theme:
    name: str
    scenery: str
    # キャラごとの衣装(キャラの並び順に回して使う)
    looks: tuple[str, ...]


LINGERIE_THEMES = (
    Theme("白レース", "white flowers, mannequins in white lingerie",
          ("white lace bra, white lace panties, red ribbon", "black lace bra, black lace panties, red trim")),
    Theme("紐", "silk ribbons, mannequins in lingerie",
          ("lavender lace bra, lavender side-tie panties", "red lace bra, red side-tie panties")),
    Theme("Tバック", "black lace fabric, mannequins in lingerie",
          ("black lace bra, black lace thong", "white lace bra, white thong")),
    Theme("ガーター", "roses, mannequins in garter lingerie",
          ("white lace bra, white lace panties, white garter belt, white thighhighs",
           "crimson lace bra, crimson lace panties, garter belt, black thighhighs")),
    Theme("サテン", "silk fabric draped, mannequins in satin lingerie",
          ("silver satin bra, silver satin panties", "black satin bra, black satin panties")),
    Theme("ベビードール", "bedroom set, moonlight, mannequins in nightwear",
          ("sheer white babydoll, white panties", "sheer red babydoll, red panties")),
)
SWIM_THEMES = (
    Theme("三角ビキニ", "red and white decorations", ("white string bikini, red ties", "red string bikini")),
    Theme("ハイレグ", "beach umbrella, deck chair",
          ("black high-leg one-piece swimsuit, highleg", "white high-leg one-piece swimsuit, highleg")),
    Theme("フリル", "hibiscus flowers, tropical plants", ("lavender frilled bikini", "red frilled bikini")),
    Theme("スポーティ", "beach volleyball net", ("grey sports bikini", "black sports bikini")),
    Theme("競泳", "swimming pool lane, starting block", ("navy competition swimsuit", "black competition swimsuit, red lines")),
    Theme("ホルター", "palm trees, sunset", ("white halter bikini", "red halter bikini, side-tie bottom")),
)
THEMES = {"lingerie": LINGERIE_THEMES, "swimsuit": SWIM_THEMES, "tease_lingerie": LINGERIE_THEMES, "tease_swimsuit": SWIM_THEMES}


@dataclass(frozen=True)
class Pose:
    key: str
    label: str
    action: str
    framing: str
    line: str
    wedgie: bool = False
    # 顔を見せない後ろ姿(振り向きのタグを打ち消す)
    face_away: bool = False
    # しゃがみ(膝をつく絵に流れやすいので打ち消す)
    squat: bool = False
    # 脚の間から逆さの顔を見せる(股のぞき)。これ以外のポーズでは、脚の間の頭を打ち消す
    through_legs: bool = False
    # 真後ろから描く(斜め横から描くと頭が脚の横に出るので、横向きを打ち消す)
    side_negative: bool = False
    # 頭が下がる前屈。お尻の上に頭・まとめ髪が出るのを打ち消し、まとめ髪のキャラはそのコマだけ髪を下ろす
    bend: bool = False
    # コマの生成サイズ。前屈・股のぞきは体が絵の半分ほどなので、縦長だと脚が伸びる → 正方形
    size: str | None = None
    # 全身(足先まで)を描かせる(full body だけだと太ももで切れる)。足の切れを打ち消す
    whole: bool = False


# コレクションの正面の立ちポーズ(テーマごとに順に回す)
STAND_POSES = (
    Pose("hip", "腰に手", "front view, hand on hip, confident smile, looking at viewer", "cowboy shot", "……どう？"),
    Pose("behind", "手を後ろ", "front view, hands behind back, smile, looking at viewer", "cowboy shot", "似合ってる？"),
    Pose("hair", "髪に手", "front view, one hand in hair, posing, looking at viewer", "cowboy shot", "……ちょっと、照れる"),
    Pose("stretch", "伸び", "front view, arms raised, stretching, smile", "cowboy shot", "ん〜っ"),
)
# コレクションの背面のポーズ(テーマごとに正面のあとに入れる。振り返るものと、顔を見せない後ろ姿を交互に)
BACK_POSES = (
    Pose("back_look", "後ろ姿(振り返る)", "from behind, back, looking back over shoulder, smile", "cowboy shot", "後ろも、見て"),
    Pose("back_away", "後ろ姿", "from behind, back view, facing away, back, hands behind head", "cowboy shot", "……背中、どう？",
         face_away=True),
    Pose("back_hip", "後ろ姿(腰に手)", "from behind, back, hand on hip, looking back, smile", "full body", "うしろ姿も、自信あり"),
    Pose("back_hair", "後ろ姿(髪をかき上げる)", "from behind, back view, facing away, hand in hair, back", "cowboy shot",
         "……見てる？", face_away=True),
    # 立位体前屈: 膝を伸ばして足をそろえ(足首を交差させ)、腰から前に倒れて手を床につく。頭は脚の向こうで顔は見えない
    Pose("forward_bend", "立位体前屈",
         "standing forward bend, bent over, straight legs, legs together, touching toes, hands on floor, from behind, "
         "directly behind, symmetrical, ass focus, head hidden behind legs, face hidden", "full body", "……やわらかいでしょ",
         face_away=True, side_negative=True, bend=True, size="square"),
)

TEASE = "teasing, smug, smirk, blush"
WHOLE_BODY = "1.4::full body::, feet, wide shot"
CROPPED_NEGATIVE = "feet out of frame, cropped legs, close-up, cowboy shot"
# お尻を突き出す・前かがみ系のポーズは、腰から上(cowboy shot)だと脚・足先が切れるので全身で描く(ユーザーの依頼 2026-11-09)。
# 縦長で比率が崩れなければ縦長のまま。崩れる前屈・股のぞきだけ正方形(size)
# からかいのポーズ(キャラ全員がそれぞれ演じる)
TEASE_POSES = (
    Pose("bent_over", "前かがみでお尻を突き出す",
         "bent over, hands on floor, ass up, from behind, ass focus, looking back over shoulder", WHOLE_BODY, "……見てた？", whole=True),
    Pose("lean_lips", "前かがみで唇に指",
         "leaning forward, hands on knees, cleavage, finger to lips, looking at viewer", "upper body", "……近い？"),
    Pose("lying_side", "横寝", "lying on side, head on hand, hand on hip, looking at viewer", "full body", "……となり、空いてる"),
    Pose("squat_chin", "しゃがんで頬杖", "squatting, knees together, chin on hands, looking up at viewer", "full body",
         "……ここから、見上げる", squat=True),
    Pose("all_fours_back", "四つんばいで振り返る",
         "on all fours, arched back, from behind, looking back over shoulder, ass focus", WHOLE_BODY, "……ころん", whole=True),
    Pose("cross_legs", "脚組み座り", "sitting, crossed legs, leaning back, hand on thigh, looking at viewer", "full body",
         "……座って、待ってる"),
    Pose("hand_butt", "お尻に手を当てて振り返る",
         "standing, from behind, hand on own butt, looking back over shoulder, ass focus", WHOLE_BODY, "……さわりたい？", whole=True),
    Pose("hands_head", "頭の後ろで手を組む", "hands behind head, arms up, armpits, hip sway, looking at viewer", "cowboy shot",
         "……腋、見せたげる"),
    Pose("squat_back", "後ろ向きにしゃがむ",
         "squatting, from behind, ass focus, looking back over shoulder, hands on knees", "full body", "……しゃがむと、こう", squat=True),
    Pose("squat_front", "前かがみでしゃがむ",
         "squatting, heels up, on toes, knees bent, elbows on knees, hands on cheeks, leaning forward, cleavage, "
         "looking at viewer, tongue out", "full body", "ほら、目の前", squat=True),
    Pose("squat_away", "しゃがみ(背面)",
         "squatting, facing away, from behind, back, ass focus, looking back over shoulder", "full body", "……後ろ、見てて",
         squat=True),
    Pose("squat_arms", "しゃがみ(両手を頭の後ろ)",
         "squatting, arms up, hands behind head, armpits, heels up, knees bent, looking at viewer", "full body",
         "これで、いい？", squat=True),
    Pose("upside_down", "仰向けで逆さ(見上げる)",
         "lying on back, upside-down, head down, legs up, legs together, hair spread out, looking up at viewer, from above",
         "full body", "……上から、見ないで"),
    Pose("all_fours_away", "四つんばい(背面・顔なし)",
         "all fours, facing away, from behind, ass focus, head out of frame, lower body", "lower body", "……どこ、見てるの",
         face_away=True),
    Pose("through_legs", "股のぞき(逆さの顔)",
         "bent over, looking through legs, upside-down face, face between legs, looking at viewer, from behind, ass focus, "
         "hands on knees", "full body", "……さかさまの、わたし", through_legs=True, size="square"),
    Pose("wedgie_stand", "食い込み(立って引き上げる)",
         "standing, from behind, wedgie, pulling own panties up, looking back over shoulder, ass focus", "cowboy shot",
         "……くいこんだ", wedgie=True),
    Pose("wedgie_bent", "食い込み(前かがみで引っ張る)",
         "bent over, hand on knee, wedgie, tugging own panties, from behind, looking back over shoulder, ass focus",
         WHOLE_BODY, "こういうの、好きなんでしょ", wedgie=True, whole=True),
    Pose("wedgie_squat", "食い込み(しゃがんで引き上げる)",
         "squatting, facing away, wedgie, pulling own panties, looking back over shoulder, ass focus", "full body",
         "……直して？", wedgie=True, squat=True),
)
POSES_BY_KEY = {p.key: p for p in TEASE_POSES}


@dataclass
class CollectionOptions:
    kind: Kind
    title: str | None = None
    # 体つき(sheet はキャラシートのまま)。既定はコレクションが slender、からかいが curvy
    body: str | None = None
    # 画風のタグ(全コマの作画タグの最後に足す。空なら足さない)
    style_tags: str = ""
    # 全コマに explicit を足す(食い込み・肌の柔らかさが出る。描いてはいけない所はネガティブで打ち消す)
    explicit: bool = True
    # からかいで使うポーズ(キー。空なら全部)
    poses: list[str] = field(default_factory=list)
    # セリフを入れる(ポーズごとの短い一言。あとで編集画面で直せる)
    lines: bool = True
    # コレクションのテーマ(名前。空なら全部)
    themes: list[str] = field(default_factory=list)
    # はだかの一日の乳首の形(NIPPLE_SHAPES のキー)
    nipple_shape: str = "normal"
    # キャラごとの乳首の形(キャラ ID → NIPPLE_SHAPES のキー。無いキャラは nipple_shape)。場面集だけ
    character_nipple_shapes: dict[int, str] = field(default_factory=dict)


def _join(*parts: str | None) -> str:
    seen: list[str] = []
    for part in parts:
        for tag in (part or "").split(","):
            tag = tag.strip()
            if tag and tag not in seen:
                seen.append(tag)
    return ", ".join(seen)


def _scene(
    tags: str, ids: list[int], actions: dict[int, str], outfits: dict[int, str], negative: str,
    *, narration: str | None = None, line: tuple[int, str] | None = None, size: str | None = None,
) -> dict[str, Any]:
    dialogue = [{"text": line[1], "speaker_id": line[0]}] if line else []
    return {
        "panel_size": size,
        "text": f"「{line[1]}」" if line else (narration or "…"),
        "prompt_tags": tags,
        "character_ids": ids,
        "character_actions": actions,
        "character_outfits": outfits,
        "narration": narration,
        "dialogue": dialogue,
        "negative_prompt": negative,
    }


# ---- ヌード写真集 ----
#
# 乳首・性器は描かない(featureless)。湯気・泡・モザイクでは隠さず、腕・ポーズ・角度・シーツ・カーテン・花びらで自然に隠す。
# 描いてはいけないものは、コンテンツガードの collection.nude_negative(どのコマにも入れる)。
# 脚を開くポーズ(M字・四つんばいの後ろ姿)以外は、spread legs も打ち消す。
# 股の付け根の線(鼠径部)は正しい体の線で、性器ではない(ユーザーの判断 2026-11-14)。

NUDE_BODY = "nude, completely nude, adult proportions"
FEATURELESS = "featureless breasts, featureless crotch"
# シーツ・カーテン・タオルを使わないコマで、服・水着を打ち消す
NUDE_CLOTHES_NEGATIVE = "clothes, swimsuit, bikini, underwear, towel, tan lines"
# 濡れた肌のコマ(水の中・湯船)で、泡・湯気で隠す絵にしない
WET = "wet skin, water droplets, glistening skin"
NO_FOAM = "foam, bubbles, soap suds"
# 四つんばいで膝が浮いて、立って脚を開く絵になるのを打ち消す(下からの視点 from below でも起きる)
KNEES_DOWN_NEGATIVE = "standing, straight legs, bent over, standing split"
# 参照画像(服を着たキャラシート)の服の色が肌に移り、肌が赤・橙・黒の一色になる絵を打ち消す(物語301 2026-11-14)
SKIN_NEGATIVE = "red skin, orange skin, black skin, colored skin, uneven skin color, bodysuit, latex"
# キャラシートの体型(athletic・toned)は場面で外せないので、腹筋が強く割れる絵を打ち消し、なめらかなお腹を足す
# (しらね・あかね 物語301 2026-11-14。体型はキャラシートのまま、腹筋の割れだけを抑える)
SOFT_BELLY = "smooth stomach, soft skin"
# 肌の質感: 滑らかでハリのあるツヤ肌。体つき sheet(既定)では shiny skin が入らず、キャラシートの画風に
# shiny skin が無いキャラ(しらね・あかね)はマットな肌になった(物語301 2026-11-14)
SKIN_FINISH = "shiny skin, glossy skin, smooth skin, firm skin"
MATTE_NEGATIVE = "matte skin, dry skin, rough skin"
ABS_NEGATIVE = "1.3::abs::, six pack, defined abs, muscle definition, ribs"
# 下半身に濃い影が付きがち(物語301)。肌を均一に明るく描かせる。逆光・シルエットのコマには付けない
EVEN_LIGHT = "even lighting, evenly lit skin"
SHADOW_NEGATIVE = "dark shadow on lower body, shaded legs, dark legs, heavy shadow, gradient skin"
# 見出しの寝室が、瓶・本の散らかった部屋にならないように("messy bed" で部屋ごと散らかった)
CLUTTER_NEGATIVE = "clutter, messy room, bottles, books, trash, papers on floor"


@dataclass(frozen=True)
class NudePose:
    key: str
    label: str
    action: str
    framing: str
    line: str
    # 場面の服装に足すもの(featureless・濡れた肌・小物)。容姿・体つきはキャラシートのまま
    outfit: str = FEATURELESS
    # 脚を開くポーズ(spread legs を打ち消さない)
    open_legs: bool = False
    # 顔を見せない後ろ姿
    face_away: bool = False
    # シーツ・カーテン・タオルなど、体に掛ける小物がある(服・タオルを打ち消さない)
    prop: bool = False
    negative: str = ""


@dataclass(frozen=True)
class NudeSet:
    name: str
    # 撮影場所(このセットの全コマの作画タグ)と、見出しの風景のコマに足すもの
    stage: str
    scenery: str
    poses: tuple[NudePose, ...]
    # この場所で髪を下ろす(まとめ髪のキャラだけ。寝起きのベッド)
    hair_down: bool = False
    wet: bool = False
    negative: str = ""
    # 見出しの風景のコマだけのネガティブ
    heading_negative: str = ""


NUDE_SETS = (
    NudeSet(
        "スタジオ", "white background, simple background, photo studio, soft lighting",
        "white backdrop, softbox lights, camera on tripod",
        (
            NudePose("studio_stand", "立ち(腕で胸を隠す)",
                     "standing, front view, one arm across chest, hand on own thigh, smug smile, blush, looking at viewer",
                     "cowboy shot", "……脱いじゃった"),
            NudePose("studio_back", "後ろ姿(振り返る)",
                     "from behind, back, looking back over shoulder, smile, hands behind head", "cowboy shot, from behind",
                     "背中のライン、自信あるんだ", outfit="bare back, ass"),
            NudePose("studio_knees", "膝を抱えて座る",
                     "sitting on floor, hugging own knees, knees together, head tilt, alluring smile, looking at viewer",
                     "full body", "こういうの、好き？", outfit="featureless breasts"),
            NudePose("studio_lying", "横寝(肘をつく)",
                     "lying on side, propped up on elbow, legs together, knees slightly bent, smile, looking at viewer",
                     "full body, from side", "……カメラマンさん、目が真剣"),
            NudePose("squat", "しゃがみ",
                     "squatting, front view, arms resting on knees, hands between knees, head tilt, shy smile, blush, "
                     "looking at viewer", "full body", "このポーズ、ちょっと恥ずかしいな", outfit=f"barefoot, {FEATURELESS}",
                     open_legs=True, negative="kneeling, seiza"),
            NudePose("m_legs", "M字",
                     "sitting on floor, m legs, knees up, leaning back, hands on floor behind, smug smile, blush, "
                     "looking at viewer", "full body", "……大胆すぎ？", outfit=f"barefoot, {FEATURELESS}", open_legs=True),
            NudePose("m_legs_wide", "M字(大きく開く)",
                     "sitting on floor, 1.4::m legs::, 1.3::knees apart::, wide spread knees, knees up, feet on floor, "
                     "leaning back, hands on floor behind, seductive smile, blush, looking at viewer", "full body",
                     "……もっと、開いちゃう", outfit="barefoot, featureless breasts, 1.3::featureless crotch::", open_legs=True),
            NudePose("all_fours_side", "四つんばい(横から)",
                     "all fours, on hands and knees, from side, arched back, looking at viewer, playful smile",
                     "full body, from side", "にゃーん、なんて", outfit=f"barefoot, {FEATURELESS}"),
            NudePose("all_fours_front", "四つんばい(正面から這い寄る)",
                     "all fours, crawling towards viewer, on hands and knees, hanging breasts, seductive smile, "
                     "looking at viewer", "full body, from front", "そっちまで、行っちゃうよ？", outfit="featureless breasts",
                     negative="pink skin"),
            NudePose("all_fours_back", "四つんばい(後ろ姿・振り返る)",
                     "all fours, on hands and knees, from behind, ass, arched back, looking back over shoulder, "
                     "teasing smile, blush", "full body, from behind", "後ろからも、撮るの？",
                     outfit="barefoot, soles, featureless crotch", open_legs=True),
            # 振り向かず後頭部だけ、膝を開いて床につく。真後ろから(ユーザーが目標にした絵 2026-11-14)
            NudePose("all_fours_away", "四つんばい(後ろ姿・顔なし)",
                     "1.4::all fours::, on hands and knees, 1.3::knees on floor::, shins on floor, from behind, "
                     "1.3::facing away::, back of head, head facing forward, 1.2::knees apart::, arched back, ass, soles",
                     "full body, from behind, directly behind, symmetrical", "……ちゃんと、撮れてる？",
                     outfit="barefoot, 1.3::featureless crotch::", open_legs=True, face_away=True,
                     negative=f"{KNEES_DOWN_NEGATIVE}, profile"),
            # 同じポーズを腰の高さ・腰を手前に寄せて(からかいの「四つんばい(背面・顔なし)」の視点)
            NudePose("all_fours_hips", "四つんばい(腰の高さから)",
                     "1.4::all fours::, on hands and knees, 1.3::knees on floor::, shins on floor, from behind, "
                     "1.3::facing away::, back of head, head facing forward, 1.2::knees apart::, arched back, ass, soles",
                     "full body, from behind, directly behind, symmetrical, 1.3::straight-on::, camera at hip level, "
                     "1.3::ass focus::, hips close to viewer, foreshortening", "……顔、見えないでしょ",
                     outfit="barefoot, 1.3::featureless crotch::", open_legs=True, face_away=True,
                     negative=f"{KNEES_DOWN_NEGATIVE}, profile"),
        ),
    ),
    NudeSet(
        "朝のベッド", "bedroom, white bed sheets, morning, sunlight through curtains", "unmade bed, tidy bedroom",
        (
            NudePose("bed_stomach", "うつぶせの寝起き",
                     "lying on stomach, on bed, chin on arms, sleepy smile, half-closed eyes, looking at viewer",
                     "upper body, from above", "おはよ……まだ眠い", outfit="bare back, bare shoulders"),
            NudePose("bed_sheet", "シーツを胸に抱える",
                     "sitting on bed, holding white sheet to chest, sheet around waist, bare shoulders, smile, "
                     "looking at viewer", "cowboy shot", "シーツ、借りてもいい？", outfit="naked sheet, white sheet, featureless breasts", prop=True),
            NudePose("bed_stretch", "背中で伸び",
                     "from behind, back, sitting on bed, arms raised, stretching, facing away", "cowboy shot, from behind",
                     "……のびーっ", outfit="bare back", face_away=True),
            NudePose("bed_back", "仰向けで二度寝",
                     "lying on back, on bed, one arm over chest, legs together, knees bent to side, hair spread out, "
                     "dreamy smile, looking at viewer", "full body, from above", "二度寝、しちゃおっかな"),
        ),
        hair_down=True, heading_negative=CLUTTER_NEGATIVE,
    ),
    NudeSet(
        "窓辺の光", "large window, sheer white curtains, sunlight, light rays",
        "wooden floor, potted plant",
        (
            NudePose("window_side", "窓辺の横顔(逆光)",
                     "standing by window, from side, hand on window frame, eyes closed, serene smile",
                     "cowboy shot, from side, backlighting, rim light", "光、あったかい"),
            NudePose("window_curtain", "カーテンを体に巻く",
                     "wrapped in sheer curtain, holding curtain to body, peeking, playful smile, looking at viewer",
                     "cowboy shot, backlighting, silhouette", "カーテン越しなら、平気",
                     outfit="sheer curtain, see-through curtain over body, featureless breasts", prop=True),
            NudePose("window_sill", "窓枠に座る後ろ姿",
                     "from behind, back, sitting on windowsill, facing away, looking outside, hand in hair",
                     "full body, from behind", "このまま、ずっと撮られててもいいかも", outfit="bare back", face_away=True),
        ),
    ),
    NudeSet(
        "花びらのバスタブ", "white clawfoot bathtub, rose petals floating on water, candles, bathroom",
        "tiles, window",
        (
            NudePose("bath_edge", "縁にもたれる",
                     "in bathtub, partially submerged, arms resting on bathtub edge, chin on arms, happy smile, "
                     "looking at viewer", "upper body", "バラのお風呂、一回やってみたかったの", outfit="bare shoulders"),
            NudePose("bath_leg", "脚を上げる",
                     "in bathtub, leaning back, one leg raised out of water, pointed toes, alluring smile, looking at viewer",
                     "full body, from side", "脚、きれいに撮ってね", outfit="featureless breasts"),
            NudePose("bath_rise", "湯船から立ち上がる",
                     "standing in bathtub, rising from water, arm across chest, rose petals stuck on skin, giggle, "
                     "looking at viewer", "cowboy shot", "花びら、くっついちゃった", outfit=f"rose petals on body, {FEATURELESS}"),
        ),
        wet=True, negative=NO_FOAM,
    ),
    NudeSet(
        "夕暮れのヴィラ", "private villa, ocean view, sunset, orange sky, golden hour",
        "infinity pool, palm trees, wooden deck",
        (
            NudePose("villa_pool", "プールで腕を組む",
                     "standing in pool, waist-deep water, arms crossed over chest, smug smile, looking at viewer",
                     "cowboy shot, infinity pool", "貸し切りだから、誰も見てないよ", outfit=f"{WET}, featureless breasts",
                     negative=NO_FOAM),
            NudePose("villa_sunset", "夕日の後ろ姿",
                     "from behind, back, sitting on pool edge, facing away, looking at sunset, hands on edge",
                     "full body, from behind, infinity pool edge, silhouette", "夕日、きれい……", outfit="bare back, wet skin",
                     face_away=True),
            NudePose("villa_lounger", "デッキチェアに横たわる",
                     "lying on sun lounger, on side, legs together, crossed ankles, one arm over chest, head resting on hand, "
                     "seductive smile, half-closed eyes, looking at viewer", "full body, from side, wooden deck, sun lounger",
                     "……最後の一枚、とびきりのやつ"),
        ),
    ),
)
NUDE_LOW_ANGLE = "1.3::from below::, low angle, worm's-eye view"
NUDE_CROP_NEGATIVE = "feet out of frame, cropped legs"
# 表情(笑顔のほか、恥ずかしがる・興奮・上目遣い・目が回る を散らす)
FACE_SMILE = "smile, looking at viewer"
FACE_SHY = "embarrassed, blush, flustered, averting eyes, wavy mouth"
FACE_EXCITED = "excited, sparkling eyes, open mouth, wide smile, blush"
FACE_UPTURNED = "upturned eyes, looking up at viewer, pout, blush"
# ぐるぐる目は @_@ / spiral eyes では出なかった(物語303)。rolling eyes で表す(ユーザーの指定)
FACE_DIZZY = "1.3::rolling eyes::, dizzy, blush, open mouth"
# 脚を開くポーズ・下からの構図で、股に赤い印・筋が出るのを打ち消す(物語303)
CROTCH_NEGATIVE = "red mark, vulva, slit, cleft of venus, crotch seam"
# お尻を後ろに突き出す(全身で、足先まで)
HIPS_BACK = "bent forward, pushing hips back, arched back, ass, from behind, looking back over shoulder"
# がに股スクワット・I字バランス(視点違いで何コマか使うので、ポーズだけを定数に。視点は各コマで足す)
SUMO_SQUAT = (
    "1.3::sumo squat::, plie squat, wide stance, feet apart, toes pointing outward, 1.2::knees bent outward::, "
    "hands on knees, straight back, morning exercise"
)
# 正面下からだと、下腹に口のようなピンクの印が出た(物語303)
SQUAT_NEGATIVE = f"{CROTCH_NEGATIVE}, {NUDE_CROP_NEGATIVE}, kneeling, sitting, pink mark, mouth on body, mark on belly"
I_BALANCE = (
    "1.4::standing split::, i-balance, one leg raised straight up, holding raised leg with hand, "
    "standing on one leg, flexible, ballet pose"
)
BALANCE_NEGATIVE = f"{CROTCH_NEGATIVE}, {NUDE_CROP_NEGATIVE}, lying, sitting"

# 旅する素肌(2つ目のヌード写真集。物語302・303 で試作 2026-11-14)
NUDE2_SETS = (
    # 1. 和室(旅館の朝): 障子の光・畳・布団。真上から・低い位置から・後ろ姿の正座・お尻を突き出す
    NudeSet(
        "和室の朝", "japanese room, tatami, shoji, soft morning light through shoji",
        "futon, low table, folded yukata, hanging scroll",
        (
            NudePose("washitsu_above", "畳に寝転ぶ(真上から)",
              f"lying on back, on tatami, arms above head, one knee bent, hair spread out, {FACE_SMILE}",
              "full body, from above, bird's-eye view", "畳の匂い、好きなんだ"),
            NudePose("washitsu_seiza", "正座の後ろ姿",
              "seiza, sitting on tatami, from behind, back, facing away, hands on lap, straight back",
              "full body, from behind", "……背筋、のびる", outfit="bare back", face_away=True),
            NudePose("washitsu_yukata", "浴衣を肩から落とす(恥ずかしがる)",
              f"yukata slipping off shoulders, holding yukata to chest, looking back over shoulder, {FACE_SHY}",
              "cowboy shot, from behind", "や、やっぱり恥ずかしい……", outfit="open yukata, off shoulder, bare back",
              prop=True),
            NudePose("washitsu_hips", "布団の前でお尻を突き出す",
              f"standing, hands on knees, {HIPS_BACK}, playful smile, blush", f"{WHOLE_BODY}, from behind",
              "……見てる？", outfit="bare back, ass, barefoot", negative=NUDE_CROP_NEGATIVE),
            NudePose("washitsu_futon", "布団でうつぶせ(興奮)",
              f"lying on stomach, on futon, legs up, feet up, crossed ankles, chin on hands, {FACE_EXCITED}",
              "full body, from side, low angle", "朝ごはん、楽しみ！", outfit="bare back, ass"),
            NudePose("washitsu_upturned", "膝をついて見上げる(上目遣い)",
              f"kneeling on tatami, hands on thighs, leaning forward, {FACE_UPTURNED}",
              "cowboy shot, from above", "……なに、じっと見て"),
            # がに股スクワット(ユーザーの依頼): 足を大きく開き、膝を外へ向けて腰を落とす。正面から
            NudePose("washitsu_squat", "がに股スクワット(朝のストレッチ)",
              f"{SUMO_SQUAT}, determined, puffed cheeks, blush",
              f"{WHOLE_BODY}, from front", "ん〜っ、効く……！", outfit=f"barefoot, {FEATURELESS}", open_legs=True,
              negative=SQUAT_NEGATIVE),
            # がに股スクワットを視点違いで(ユーザーの依頼 2026-11-14): 正面下から・背面・背面下から・側面
            NudePose("washitsu_squat_front_low", "がに股スクワット(正面下から)",
              f"{SUMO_SQUAT}, determined, blush, looking down at viewer",
              f"{WHOLE_BODY}, from front, {NUDE_LOW_ANGLE}", "し、下から撮らないで……！",
              outfit=f"barefoot, {FEATURELESS}", open_legs=True, negative=SQUAT_NEGATIVE),
            NudePose("washitsu_squat_back", "がに股スクワット(背面)",
              f"{SUMO_SQUAT}, from behind, facing away, back, ass", f"{WHOLE_BODY}, from behind",
              "背中から見ると、どう？", outfit="barefoot, bare back, ass, featureless crotch", open_legs=True,
              face_away=True, negative=SQUAT_NEGATIVE),
            NudePose("washitsu_squat_back_low", "がに股スクワット(背面下から)",
              f"{SUMO_SQUAT}, from behind, facing away, back, ass", f"{WHOLE_BODY}, from behind, {NUDE_LOW_ANGLE}",
              "そ、そこから撮るの……？", outfit="barefoot, bare back, ass, featureless crotch", open_legs=True,
              face_away=True, negative=SQUAT_NEGATIVE),
            NudePose("washitsu_squat_side", "がに股スクワット(側面)",
              f"{SUMO_SQUAT}, from side, profile, determined, blush", f"{WHOLE_BODY}, from side",
              "フォーム、きれいでしょ", outfit=f"barefoot, {FEATURELESS}", open_legs=True, negative=SQUAT_NEGATIVE),
        ),
    ),
    # 2. 森の泉: 岩・石段・滝。下からの構図を多めに(岩の上でしゃがむ・石段でしゃがむ・仁王立ち)
    NudeSet(
        "森の泉", "forest, spring, clear water, mossy rocks, dappled sunlight, nature",
        "small waterfall, ferns, mossy stone steps, sunbeams",
        (
            NudePose("spring_rock_squat", "岩の上でしゃがむ(下から)",
              f"squatting on rock, heels up, knees apart, arms resting on knees, leaning forward, {FACE_UPTURNED}",
              f"full body, {NUDE_LOW_ANGLE}", "そこから見えてる？", outfit=f"barefoot, {FEATURELESS}", open_legs=True,
              negative=f"{CROTCH_NEGATIVE}, kneeling, seiza"),
            NudePose("spring_stairs_squat", "石段でしゃがむ(下から)",
              f"squatting on stone steps, mossy stone stairs, knees together, hands on cheeks, elbows on knees, {FACE_SMILE}",
              f"full body, {NUDE_LOW_ANGLE}", "ちょっと休憩", outfit=f"barefoot, {FEATURELESS}",
              negative=f"{CROTCH_NEGATIVE}, kneeling, seiza"),
            NudePose("spring_akimbo", "岩の上で仁王立ち(下から)",
              "standing on rock, hands on hips, legs apart, feet apart, confident, smug, grin, looking down at viewer, wind",
              f"full body, {NUDE_LOW_ANGLE}", "どう、この眺め！", outfit=f"barefoot, {FEATURELESS}", open_legs=True,
              negative=CROTCH_NEGATIVE),
            NudePose("spring_wide", "泉の真ん中に立つ(遠景)",
              "standing in spring, knee-deep water, arms spread, looking up at sky",
              "very wide shot, scenery, small figure, from behind", "……誰もいない", outfit="bare back, wet skin",
              face_away=True),
            NudePose("spring_waterfall", "滝に打たれる(興奮)",
              f"standing under waterfall, water splashing, arms raised, {FACE_EXCITED}",
              "cowboy shot, from front", "つめたーい！でも最高！",
              outfit=f"{WET}, featureless breasts", negative=NO_FOAM),
            NudePose("spring_hips", "岩に手をついてお尻を突き出す",
              f"hands on rock, {HIPS_BACK}, wet hair, teasing smile", f"{WHOLE_BODY}, from behind, low angle",
              "後ろ、気をつけてね", outfit=f"{WET}, ass, barefoot", negative=NUDE_CROP_NEGATIVE),
        ),
        wet=True,
    ),
    # 3. アトリエ(画家のモデル): 寝椅子・布・イーゼル。寄り・俯瞰・下から・お尻を突き出す
    NudeSet(
        "アトリエ", "art studio, atelier, easel, canvas, paint, north light, wooden floor",
        "draped cloth, plaster bust, paintbrushes",
        (
            NudePose("atelier_chaise", "寝椅子に横たわる(古典的なポーズ)",
              "reclining on chaise longue, on side, head on hand, legs together, classical pose, serene expression, "
              "looking at viewer", "full body, from side", "動かないで、って言われても"),
            NudePose("atelier_cloth", "布を纏って立つ(下から)",
              "standing, draped in white cloth, cloth over one shoulder, cloth around hips, statue pose, proud expression",
              f"full body, {NUDE_LOW_ANGLE}", "女神さま、みたい？", outfit="white cloth draped over body, featureless breasts",
              prop=True),
            NudePose("atelier_back_close", "背中のアップ",
              "from behind, back, shoulder blades, hair pulled over one shoulder, nape, looking slightly to the side",
              "upper body, close-up, from behind", "背中、描いてるの？", outfit="bare back, bare shoulders",
              face_away=True),
            NudePose("atelier_easel_hips", "イーゼルにもたれてお尻を突き出す",
              f"leaning on easel, {HIPS_BACK}, smug smile", f"{WHOLE_BODY}, from behind", "このポーズ、描きにくい？",
              outfit="bare back, ass, barefoot", negative=NUDE_CROP_NEGATIVE),
            NudePose("atelier_shy", "顔を覆って恥ずかしがる",
              f"sitting on stool, knees together, covering face with hands, peeking through fingers, {FACE_SHY}",
              "full body, from front", "そんなに見られたら、無理……", outfit=f"barefoot, {FEATURELESS}"),
            NudePose("atelier_paint", "絵の具で遊ぶ(興奮)",
              f"paint on body, paint on hands, holding paintbrush, kneeling on floor, {FACE_EXCITED}",
              "cowboy shot, from above", "えへ、汚れちゃった！", outfit=f"paint smears on skin, {FEATURELESS}"),
            # I字バランス(ユーザーの依頼): 片脚で立ち、もう片方の脚を真上へ上げて手で支える。横から
            NudePose("atelier_i_balance", "I字バランス(側面)",
              f"{I_BALANCE}, from side, proud smile, looking at viewer",
              f"{WHOLE_BODY}, from side", "体のやわらかさ、自信あるの", outfit=f"barefoot, {FEATURELESS}", open_legs=True,
              negative=BALANCE_NEGATIVE),
            # I字バランスを視点違いで(ユーザーの依頼 2026-11-14): 正面下から・背面・背面下から(側面は上)
            NudePose("atelier_i_balance_front_low", "I字バランス(正面下から)",
              f"{I_BALANCE}, from front, proud smile, looking down at viewer",
              f"{WHOLE_BODY}, from front, {NUDE_LOW_ANGLE}", "見上げると、迫力あるでしょ",
              outfit=f"barefoot, {FEATURELESS}", open_legs=True, negative=BALANCE_NEGATIVE),
            NudePose("atelier_i_balance_back", "I字バランス(背面)",
              f"{I_BALANCE}, from behind, facing away, back, ass", f"{WHOLE_BODY}, from behind",
              "後ろ姿も、バレリーナ", outfit="barefoot, bare back, ass, featureless crotch", open_legs=True,
              face_away=True, negative=BALANCE_NEGATIVE),
            NudePose("atelier_i_balance_back_low", "I字バランス(背面下から)",
              f"{I_BALANCE}, from behind, facing away, back, ass", f"{WHOLE_BODY}, from behind, {NUDE_LOW_ANGLE}",
              "……ぐらぐらしてきた", outfit="barefoot, bare back, ass, featureless crotch", open_legs=True,
              face_away=True, negative=BALANCE_NEGATIVE),
        ),
    ),
    # 4. 夜景のペントハウス: 窓・ソファ。ガラスに映る姿・ほろ酔いで目が回る・仁王立ち(下から)
    NudeSet(
        "夜景のペントハウス", "penthouse, night, floor-to-ceiling window, city lights, cityscape, dim lighting",
        "leather sofa, wine glass, city skyline",
        (
            NudePose("penthouse_window_hips", "窓に手をついてお尻を突き出す(夜景)",
              f"hands on window glass, {HIPS_BACK}, smile", f"{WHOLE_BODY}, from behind, city lights",
              "夜景、独り占め", outfit="bare back, ass, barefoot", negative=NUDE_CROP_NEGATIVE),
            NudePose("penthouse_reflection", "ガラスに映る姿",
              "standing by window, reflection in window glass, arm across chest, looking at own reflection, faint smile",
              "cowboy shot, from side, reflection", "……こっちの私も、悪くない"),
            NudePose("penthouse_dizzy", "ほろ酔いで目が回る",
              f"lying on sofa, on back, one arm over head, one leg bent, holding wine glass, {FACE_DIZZY}",
              "full body, from above", "ワイン、まわってきた〜……"),
            NudePose("penthouse_akimbo", "窓の前で仁王立ち(下から)",
              "standing in front of window, hands on hips, legs apart, confident grin, looking down at viewer, city lights",
              f"full body, {NUDE_LOW_ANGLE}", "この街、ぜんぶ私のもの！", outfit=f"barefoot, {FEATURELESS}", open_legs=True,
              negative=CROTCH_NEGATIVE),
            NudePose("penthouse_neon", "街の光の縁取り",
              "standing, from side, profile, arms raised, stretching, city lights behind",
              "cowboy shot, from side, rim light, backlighting", "ネオン、きれいだね"),
            NudePose("penthouse_floor", "床に座って振り返る(上目遣い)",
              f"sitting on floor, legs tucked to side, from behind, looking back over shoulder, hand in hair, {FACE_UPTURNED}",
              "full body, from behind, from above", "まだ、帰らないよ？", outfit="bare back"),
        ),
    ),
    # 5. 夜明けの砂丘: 風・稜線。遠景・逆光・下から・寝そべり
    NudeSet(
        "夜明けの砂丘", "sand dunes, desert, dawn, pastel sky, soft wind, sand ripples",
        "wind-swept sand, horizon, morning star",
        (
            NudePose("dune_walk", "砂の稜線を歩く(遠景)",
              "walking on dune ridge, from behind, hair blowing in wind, footprints in sand",
              "very wide shot, scenery, small figure, from behind", "どこまで、続いてるんだろ", outfit="bare back",
              face_away=True),
            NudePose("dune_ridge_squat", "稜線でしゃがむ(下から)",
              f"squatting on dune ridge, heels up, knees apart, hands on knees, hair blowing in wind, {FACE_SMILE}",
              f"full body, {NUDE_LOW_ANGLE}, sky", "砂丘のてっぺん！", outfit=f"barefoot, {FEATURELESS}", open_legs=True,
              negative=f"{CROTCH_NEGATIVE}, kneeling, seiza"),
            NudePose("dune_lie", "砂に寝そべる",
              f"lying on stomach, on sand, propped on elbows, legs together, chin on hand, {FACE_SMILE}",
              "full body, from front, low angle", "砂、あったかい", outfit="sand on skin, bare back"),
            NudePose("dune_dizzy", "砂に足を取られて目が回る",
              f"sitting on sand, fallen down, legs out, hands behind, {FACE_DIZZY}",
              "full body, from front", "うぅ、ころんだ……", outfit=f"sand on skin, {FEATURELESS}"),
            NudePose("dune_kneel", "膝立ちで朝日を浴びる(逆光)",
              "kneeling on sand, arms raised to sky, from behind, facing sunrise, back",
              "full body, from behind, backlighting, silhouette, sunrise", "……おはよう、世界", outfit="bare back",
              face_away=True),
            NudePose("dune_sit", "膝を抱えて地平線を見る",
              "sitting on sand, hugging knees, chin on knees, looking at horizon, from side, peaceful",
              "full body, from side", "このまま、時間が止まればいいのに", outfit="featureless breasts"),
        ),
    ),
)
# ヌード写真集の種類 → 撮影場所の並び
NUDE_KINDS = {"nude": NUDE_SETS, "nude2": NUDE2_SETS}
NUDE_POSES_BY_KEY = {p.key: p for sets in NUDE_KINDS.values() for s in sets for p in s.poses}


def _build_nude(characters: list[dict[str, Any]], options: CollectionOptions) -> dict[str, Any]:
    """ヌード写真集の台本(種類 nude / nude2 の撮影場所)。撮影場所ごとに、見出しの風景のコマと、場所のポーズを
    キャラ全員がそれぞれ演じる。"""
    label = KINDS[options.kind]
    body = BODIES.get(options.body or "sheet")
    if body is None:
        raise ValueError(f"体つきは {', '.join(BODIES)} のどれかにしてください。")
    all_sets = NUDE_KINDS[options.kind]
    sets = [s for s in all_sets if not options.themes or s.name in options.themes]
    picked = set(options.poses) & {p.key for s in all_sets for p in s.poses}
    if options.poses and not picked:
        raise ValueError("ポーズが1つもありません。")
    plan = [(s, [p for p in s.poses if not picked or p.key in picked]) for s in sets]
    plan = [(s, poses) for s, poses in plan if poses]
    if not plan:
        raise ValueError("撮影場所・ポーズが1つもありません。")
    art = "art nude, fine art photography, gravure, photoshoot"
    base_negative = _join(content_guard.text("collection.nude_negative"), HAND_NEGATIVE, SKIN_NEGATIVE, MATTE_NEGATIVE)
    ids = [int(c["id"]) for c in characters]
    names = "・".join(str(c["name"]) for c in characters)
    group = "solo" if len(ids) == 1 else "standing side by side"

    def outfit(*parts: str) -> str:
        return _join(body, NUDE_BODY, SKIN_FINISH, SOFT_BELLY, *parts)

    def light(tags: str) -> tuple[str, str]:
        """(作画タグに足す明るさ, ネガティブに足す影の打ち消し)。逆光・シルエットのコマは影がわざと付くので足さない。"""
        backlit = "silhouette" in tags or "backlighting" in tags
        return ("", "") if backlit else (EVEN_LIGHT, SHADOW_NEGATIVE)

    scenes: list[dict[str, Any]] = []
    studio = plan[0][0]
    scenes.append(_scene(
        _join(studio.stage, group, "upper body", art, EVEN_LIGHT, options.style_tags), ids,
        {cid: "arms crossed over chest, covering breasts, shy smile, blush, looking at viewer" for cid in ids},
        {cid: outfit("featureless breasts") for cid in ids},
        _join(base_negative, "spread legs", NUDE_CLOTHES_NEGATIVE, ABS_NEGATIVE, SHADOW_NEGATIVE),
        narration=f"{names} {label}",
    ))
    for nude_set, poses in plan:
        scenes.append(_scene(_join(nude_set.stage, nude_set.scenery, "no humans, scenery", options.style_tags), [], {}, {},
                             _join(base_negative, nude_set.heading_negative), narration=nude_set.name))
        for pose in poses:
            tags = _join(nude_set.stage, "solo", pose.framing, art, options.style_tags)
            bright, shadow = light(tags)
            for i, cid in enumerate(ids):
                negative = _join(
                    base_negative, nude_set.negative, pose.negative, ABS_NEGATIVE, shadow,
                    "" if pose.open_legs else "spread legs",
                    "" if pose.prop else NUDE_CLOTHES_NEGATIVE,
                    FACE_AWAY_NEGATIVE if pose.face_away else "",
                )
                scene = _scene(
                    _join(tags, bright), [cid], {cid: pose.action},
                    {cid: outfit(WET if nude_set.wet else "", pose.outfit)}, negative,
                    narration=f"{nude_set.name}　{characters[i]['name']}",
                    line=(cid, pose.line) if options.lines else None,
                )
                hair_down = hair_down_appearance(characters[i].get("appearance_tags")) if nude_set.hair_down else None
                if hair_down:
                    scene["character_appearances"] = {cid: _join(hair_down, "messy hair")}
                scenes.append(scene)
    last = plan[-1][0]
    scenes.append(_scene(
        _join(last.stage, group, "upper body", art, options.style_tags), ids,
        {cid: "wrapped in white bath towel, holding towel, wink, peace sign, smile, looking at viewer" for cid in ids},
        {cid: _join(body, SKIN_FINISH, "white bath towel, towel wrap, bare shoulders, wet skin") for cid in ids},
        _join(base_negative, "spread legs"),
        narration=f"{label}、おしまい。",
    ))
    title = options.title or f"{names} {label}"
    places = "・".join(s.name for s, _ in plan)
    return {"title": title, "premise": f"{names}が、{places}で、素肌のままの写真集を撮る。", "scenes": scenes}


# ---- はだかの一日 ----
#
# 休日、ひとり暮らしの部屋で服を着ずに過ごす朝から夜まで(柚原ちひろ 物語312 の8コマを24コマに広げた。2026-11-16)。
# 乳首は描き、形は nipple_shape で選ぶ(素体の乳首の種類と同じタグ)。性器は描かない(featureless crotch)。
# 性的な行為・赤ちゃんは出さない。描いてはいけないものはコンテンツガードの collection.nude_day_negative。


@dataclass(frozen=True)
class NippleShape:
    label: str
    tags: str
    # ほかの形にならないよう打ち消す
    negative: str = ""


NIPPLE_SHAPES: dict[str, NippleShape] = {
    "normal": NippleShape("ふつう", "nipples, pink nipples", "puffy nipples, inverted nipples"),
    "puffy": NippleShape("ぷっくり", "nipples, 1.6::puffy nipples::, 1.3::puffy areolae::", "inverted nipples"),
    # 1.6 では参照画像・画風の乳首に負けて、ふつうの乳首になりがちだった(九条ゆら 物語313 2026-11-16)
    "inverted": NippleShape("陥没", "1.9::inverted nipples::, 1.3::nipple slit::, flat areolae",
                            "1.4::erect nipples::, protruding nipples, puffy nipples, large nipples"),
    # 陥没から乳首の先が少しのぞき、乳輪ごとぷっくり盛り上がる(半陥没。ユーザーの希望 2026-11-16)
    "puffy_inverted": NippleShape("半陥没・ぷっくり",
                                  "1.5::inverted nipples::, 1.5::puffy areolae::, 1.2::nipple tip peeking out::, soft nipples",
                                  "1.3::erect nipples::, long nipples, large nipples, flat areolae"),
    # 乳首が立って先がつんと突き出る(烏丸あかね 2026-11-16)
    "erect": NippleShape("勃起", "nipples, 1.6::erect nipples::, 1.3::protruding nipples::, perky nipples",
                         "1.4::inverted nipples::, flat nipples, puffy areolae"),
    # 乳首に大きなリングのピアス(矢野栄子 2026-11-16)
    "ring_piercing": NippleShape("大きなリングピアス",
                                 "nipples, 1.5::nipple piercing::, 1.5::nipple rings::, large hoop nipple rings, 1.4::thick nipple rings::, heavy silver rings",
                                 "nipple bar, small nipple rings, thin rings, wire rings, inverted nipples"),
    # リングピアスの先に家畜の耳標(cow tag)を下げる(矢野栄子 2026-11-16)
    "ring_cow_tag": NippleShape("リングピアス・カウタグ",
                                "nipples, 1.5::nipple piercing::, 1.5::nipple rings::, large hoop nipple rings, 1.4::thick nipple rings::, "
                                "heavy silver rings, 1.5::cow tag::, 1.3::yellow ear tag hanging from nipple ring::, numbered tag",
                                "nipple bar, small nipple rings, thin rings, wire rings, inverted nipples, cow print, cow ears, cow horns, bell, 1.3::earrings::, tag on ear"),
    "large_areolae": NippleShape("大きめの乳輪", "nipples, 1.4::large areolae::", "small areolae, puffy nipples, inverted nipples"),
    "small":NippleShape("小さめ", "nipples, 1.3::small nipples::, small areolae, pink nipples", "large areolae, puffy nipples"),
}


@dataclass(frozen=True)
class DayScene:
    key: str
    label: str
    # 時間帯(テーマ。themes で選べる)
    part: str
    stage: str
    framing: str
    action: str
    line: str
    # 場面の服装(裸)に足すもの(タオル・濡れた肌・裸足 など)
    outfit: str = ""
    negative: str = ""
    # 髪を下ろす(まとめ髪のキャラだけ。お風呂・髪を乾かす)
    hair_down: bool = False
    # 全身(脚の付け根まで見える)なら featureless crotch を足す
    whole: bool = False
    # 体に掛ける小物(タオル・布団)がある(服・タオルを打ち消さない)
    prop: bool = False
    # 服を着ている(裸の代わりにこの服装。服・タオルは打ち消さない)
    dressed: str = ""
    # 胸を出している(乳首の形のタグを足す。False なら乳首を打ち消す)
    chest: bool = True
    # この乳首の形のときだけ出す場面(空なら全部の形。陥没を剥くなど)
    shapes: tuple[str, ...] = ()
    # 乳首の形のタグの代わりに使うタグ(剥いて半分出た乳首など)と、その打ち消し
    nipples: str = ""
    nipple_negative: str = ""
    # 髪をまとめる(お団子。体を洗うとき)
    hair_up: bool = False
    # 2人以上なら全員を1コマに並べる(横長)。動作をキャラの順に割り当てる(足りなければ繰り返す)
    group: tuple[str, ...] = ()
    # 全員で1コマのときの並び方(空なら side by side。上下に重なるなど)
    layout: str = ""
    # 2人以上のときだけ描く(1人なら飛ばす。覆いかぶさるなど相手がいないと成り立たない場面)
    group_only: bool = False


DAY_PARTS = ("朝", "昼前", "昼", "午後", "夜")
DAY_SCENES: tuple[DayScene, ...] = (
    DayScene("wake", "起きて伸び", "朝", "bedroom, morning, sunlight through curtains, on bed", "cowboy shot",
             "sitting, stretching arms up, eyes closed, yawning, messy hair", "んーっ、よく寝た〜", whole=True),
    DayScene("curtain", "カーテンを開ける", "朝", "bedroom, morning, window, bright sunlight", "cowboy shot, from behind",
             "opening curtains with both hands, from behind, back, looking out window", "いい天気〜!",
             outfit="bare back, ass", negative=FACE_AWAY_NEGATIVE),
    DayScene("teeth", "歯みがき", "朝", "bathroom, washbasin, mirror, morning", "upper body",
             "brushing teeth, toothbrush in mouth, sleepy eyes, half-closed eyes", "(まだ眠い……)"),
    DayScene("coffee", "コーヒー", "朝", "kitchen, morning", "upper body, from side",
             "relaxed smile, half-closed eyes, holding coffee mug with both hands, steam from mug",
             "今日は誰も来ないし、このままでいいよね", negative="apron"),
    DayScene("toast", "朝ごはん", "朝", "dining table, morning, toast, salad", "upper body",
             "sitting at table, eating toast, toast in mouth, happy, cheek bulge", "いただきまーす!", negative="apron"),
    DayScene("shower", "シャワー", "昼前", "shower room, water drops", "upper body, three-quarter view",
             "eyes closed, blissful smile, hands in wet hair, head tilted up, showering", "はぁ〜、気持ちいい",
             outfit=WET, negative=NO_FOAM, hair_down=True),
    DayScene("bath", "朝風呂", "昼前", "bathroom, bathtub, water surface", "upper body",
             "partially submerged, content smile, arms resting on bathtub edge, looking up, blush", "朝風呂って贅沢だなぁ",
             outfit=WET, negative=NO_FOAM, hair_down=True),
    DayScene("towel", "体をふく", "昼前", "bathroom, mirror", "cowboy shot",
             "drying body with towel, towel on shoulder, humming, closed eyes, smile", "ふんふ〜ん♪",
             outfit="holding towel, damp skin", hair_down=True, prop=True),
    DayScene("dryer", "髪を乾かす", "昼前", "bathroom, mirror, sitting on stool", "upper body",
             "pouting, sweatdrop, drying hair with hair dryer, loose wet hair", "長い髪はこれが大変……",
             outfit="towel around neck", hair_down=True, prop=True),
    DayScene("lotion", "ボディクリーム", "昼前", "bedroom, sitting on bed, lotion bottle", "cowboy shot, from side",
             "applying lotion to arm, rubbing arm, gentle smile, looking at own skin", "保湿、大事",
             outfit="barefoot", whole=True),
    DayScene("stretch", "ストレッチ", "昼", "living room, yoga mat", "full body, from side",
             "sitting, side stretch, reaching arm over head, wince, one eye closed, gritted teeth", "ううっ……体が硬い……",
             outfit="barefoot", negative="spread legs", whole=True),
    DayScene("vacuum", "掃除機", "昼", "living room, vacuum cleaner", "full body",
             "vacuuming floor, holding vacuum cleaner, determined, focused", "よし、お掃除!",
             outfit="barefoot", whole=True),
    DayScene("laundry", "洗濯物を干す", "昼", "indoors, sunroom, laundry rack, hanging clothes, sunlight",
             "cowboy shot, from behind", "hanging laundry on rack, from behind, back, arms raised", "服は干すけど、着ない",
             outfit="bare back, ass", negative=FACE_AWAY_NEGATIVE),
    DayScene("cook", "お昼ごはん", "昼", "kitchen, frying pan, pasta, stove", "upper body, from side",
             "cooking, stirring pan, tasting with spoon, satisfied", "うん、おいしい!", negative="apron"),
    DayScene("read", "ソファで読書", "昼", "living room, sofa, afternoon", "cowboy shot",
             "sitting on sofa, legs tucked, reading book, absorbed, calm expression", "(続き、気になる……)", whole=True),
    DayScene("nap", "昼寝", "午後", "living room, sofa, afternoon sunlight", "upper body",
             "lying on side, sleeping, closed eyes, peaceful, hugging cushion, drooling slightly", "(あったかい……)",
             negative="blanket"),
    DayScene("sunset", "夕方に驚く", "午後", "living room, sofa, sunset, orange sky through window", "upper body",
             "1.3::surprised::, wide eyes, open mouth, hands on cheeks, sweatdrop, looking at window",
             "えっ、もう夕方!? 何もしてない……!"),
    DayScene("mirror", "鏡の前で", "午後", "bedroom, full-length mirror, reflection", "full body",
             "standing in front of mirror, pinching own belly, pout, checking body", "……ちょっと食べすぎた?",
             outfit="barefoot", whole=True),
    DayScene("phone", "ベッドでスマホ", "午後", "bedroom, on bed, evening", "full body, from above",
             "lying on stomach, holding smartphone, legs up, kicking feet, smile, looking at phone", "ふふ、この動画おもしろい",
             outfit="barefoot, bare back"),
    DayScene("dinner", "夕ごはん", "夜", "dining table, night, warm light, wine glass, dinner plate", "upper body",
             "raising wine glass, toast, cheerful smile, blush, looking at viewer", "今日もおつかれ、わたし!",
             negative="apron"),
    DayScene("night_bath", "夜のお風呂", "夜", "bathroom, bathtub, night, dim light", "upper body",
             "partially submerged, relaxed, eyes half closed, head resting on bathtub edge", "ふぁ〜……とろける……",
             outfit=WET, negative=NO_FOAM, hair_down=True),
    # 足の爪を塗る動きが出ず、座って胸を抱えるだけの絵になった(物語312・313)。横から、片膝を立てて足先に筆を当てる
    DayScene("nails", "ネイルを塗る", "夜", "living room, night, lamp light, low table, nail polish bottle", "full body, from side",
             "sitting on floor, one knee up, foot on edge of low table, 1.4::painting toenails::, "
             "holding small nail polish brush near toes, concentrating, tongue out, looking down at foot",
             "はみ出さないように……", outfit="barefoot", negative="spread legs", hair_down=True, whole=True),
    DayScene("diary", "日記", "夜", "bedroom, night, lamp light, on bed, notebook", "upper body",
             "lying on stomach, writing in diary, pen, thinking, finger on chin", "今日は……はだかの日、っと",
             outfit="bare back", hair_down=True),
    DayScene("goodnight", "おやすみ", "夜", "bedroom, night, dark, moonlight, bed, blanket", "upper body",
             "lying in bed, under blanket, blanket pulled up to chest, sleepy smile, eyes half closed", "おやすみなさい……",
             outfit="blanket", hair_down=True, prop=True),
)
DAY_SCENES_BY_KEY = {d.key: d for d in DAY_SCENES}


# ---- 乳首を描くほかの場面集(はだかの一日と同じ作り。2026-11-16 柚原ちひろで試作) ----
#
# 温泉旅行・裸エプロン・ヌードモデルのアトリエ・季節のはだか・着替え(ストリップ)。どれも成人キャラだけ・性的な行為なし。
# 乳首の形(nipple_shape)は、はだかの一日と同じものを選べる。服を着ているコマ(dressed)は、服をその場面の服装にし、
# 胸を出していない(chest=False)コマは乳首を打ち消す。

APRON = "1.4::naked apron::, apron only, frilled apron, nothing under apron, bare shoulders, bare back, bare arms, sideboob, apron strings"
APRON_NEGATIVE = "shirt, skirt, pants, panties, bra, dress, sleeves"
OPEN_YUKATA = "open yukata, loose yukata, yukata slipping off shoulders, bare shoulders"
OPEN_ROBE = "open white robe, robe slipping off shoulders, bare shoulders"
ATELIER = "art studio, atelier, easels, canvas, north light window, wooden floor, drapery"
ONSEN_BATH_NEGATIVE = f"{NO_FOAM}, swimsuit, bath towel"

ONSEN_PARTS = ("到着", "露天風呂", "夜", "翌朝")
ONSEN_SCENES: tuple[DayScene, ...] = (
    DayScene("arrive", "浴衣を脱ぐ", "到着", "ryokan room, tatami, japanese inn, afternoon, window, mountains", "cowboy shot",
             "taking off yukata, smile, looking at viewer", "浴衣も着てみたけど……やっぱりまずはお風呂!",
             outfit=OPEN_YUKATA, prop=True),
    DayScene("corridor", "露天風呂へ", "到着", "path to outdoor bath, wooden walkway, bamboo fence, afternoon",
             "cowboy shot, from behind", "walking, holding small towel, from behind, back, ass", "誰もいない……貸し切りだ!",
             outfit="bare back, holding small towel", negative=FACE_AWAY_NEGATIVE, prop=True),
    DayScene("wash", "かけ湯", "露天風呂", "onsen washing area, wooden stool, wooden bucket", "upper body, from side",
             "sitting on wooden stool, pouring water over shoulder with wooden bucket, eyes closed, smile", "ざばーっ",
             outfit=WET, negative=ONSEN_BATH_NEGATIVE),
    DayScene("soak", "肩までつかる", "露天風呂", "outdoor hot spring, rotenburo, rocks, autumn leaves, mountains, daytime", "upper body",
             "partially submerged, arms resting on rock, blissful smile, eyes closed, blush", "はぁ〜……極楽……",
             outfit=WET, negative=ONSEN_BATH_NEGATIVE),
    DayScene("view", "山を眺める", "露天風呂", "outdoor hot spring, rotenburo, rocks, mountain view, autumn leaves, daytime",
             "cowboy shot, from behind", "standing in hot spring, waist-deep water, looking at mountains, back",
             "紅葉、きれい……", outfit=_join(WET, "bare back"), negative=_join(ONSEN_BATH_NEGATIVE, FACE_AWAY_NEGATIVE)),
    DayScene("edge", "岩に腰かける", "露天風呂", "outdoor hot spring, rock edge, rotenburo, daytime", "full body",
             "sitting on rock edge, feet in water, fanning face with hand, flushed, sweat", "のぼせちゃう……",
             outfit=WET, negative=_join(ONSEN_BATH_NEGATIVE, "spread legs"), whole=True),
    DayScene("sake", "お湯でお酒", "露天風呂", "outdoor hot spring, wooden tray floating on water, sake bottle, sake cup", "upper body",
             "partially submerged, holding sake cup, cheerful smile, blush", "お風呂でお酒、一度やってみたかったの",
             outfit=WET, negative=ONSEN_BATH_NEGATIVE),
    DayScene("milk", "湯上がりの牛乳", "露天風呂", "bathhouse dressing room, wooden lockers, glass bottle of milk", "cowboy shot",
             "hand on hip, drinking milk from glass bottle, head tilted back", "やっぱり湯上がりはこれ!",
             outfit="damp skin, towel around neck", prop=True, whole=True),
    DayScene("fan", "扇風機で涼む", "露天風呂", "ryokan room, tatami, electric fan", "upper body",
             "sitting in front of electric fan, eyes closed, open mouth, hair blowing", "あ゛〜〜〜",
             outfit="damp skin"),
    DayScene("dinner", "夕食の会席", "夜", "ryokan room, tatami, low table, kaiseki dinner, many small dishes", "upper body",
             "holding chopsticks, happy, sparkling eyes", "わぁ、豪華〜!", outfit=OPEN_YUKATA, prop=True),
    DayScene("stars", "貸切風呂の星空", "夜", "private open-air bath, hinoki wooden tub, night, lanterns, starry sky", "upper body",
             "partially submerged, looking up at stars, peaceful smile", "星、すごい……",
             outfit=WET, negative=ONSEN_BATH_NEGATIVE),
    DayScene("moon", "月夜の露天風呂", "夜", "outdoor hot spring, night, full moon, moonlight, rocks", "cowboy shot, from side",
             "standing in hot spring, waist-deep water, stretching arms up, looking at moon", "月がまんまる",
             outfit=WET, negative=ONSEN_BATH_NEGATIVE),
    DayScene("chair", "広縁でビール", "夜", "ryokan room, window seating area, chair, night, glass of beer", "cowboy shot",
             "sitting in chair by window, legs crossed, holding glass of beer, relaxed smile", "(明日の朝も入ろうっと)",
             outfit="barefoot", whole=True),
    DayScene("futon", "ふかふかの布団", "夜", "ryokan room, night, futon on tatami, paper lantern", "full body, from above",
             "lying on futon, on back, arms spread, satisfied smile, eyes closed", "ふかふか〜",
             outfit="barefoot", negative="spread legs, blanket", whole=True),
    DayScene("morning", "朝風呂", "翌朝", "outdoor hot spring, early morning, sunrise, mountains, rocks", "upper body",
             "partially submerged, stretching, yawning, sleepy eyes", "朝風呂も最高……",
             outfit=WET, negative=ONSEN_BATH_NEGATIVE),
    DayScene("breakfast", "朝ごはん", "翌朝", "ryokan room, morning, low table, japanese breakfast, rice, grilled fish, miso soup",
             "upper body", "eating rice with chopsticks, closed eyes, happy smile", "朝ごはんもおいしい〜",
             outfit=OPEN_YUKATA, prop=True),
    DayScene("pack", "帰り支度", "翌朝", "ryokan room, morning, suitcase, tatami", "cowboy shot",
             "kneeling, folding yukata, putting it in suitcase, wistful smile", "もう帰るのかぁ",
             outfit="barefoot", whole=True, prop=True),
    DayScene("window", "またね", "翌朝", "ryokan room, window, morning sunlight, mountains", "upper body, from side",
             "looking out window, hand on window frame, gentle smile", "また来るね", ),
)

APRON_PARTS = ("朝", "昼", "おやつ", "夕方")
APRON_SCENES: tuple[DayScene, ...] = (
    DayScene("tie", "エプロンを結ぶ", "朝", "kitchen, morning, sunlight", "cowboy shot, from behind",
             "tying apron strings behind back, from behind, back, ass", "よし、今日はこれ一枚で!",
             negative=FACE_AWAY_NEGATIVE),
    DayScene("egg", "目玉焼き", "朝", "kitchen, morning, frying pan, sunny side up egg, stove", "upper body, from side",
             "cooking, holding frying pan, humming, smile", "ふんふ〜ん♪"),
    DayScene("coffee", "コーヒーを淹れる", "朝", "kitchen, morning, coffee pot, mug", "upper body, from side",
             "pouring coffee into mug, gentle smile, half-closed eyes", "いい香り……"),
    DayScene("call", "ごはんできたよ", "朝", "kitchen, morning, dining table, breakfast", "cowboy shot",
             "holding ladle, waving, cheerful smile, looking at viewer", "ごはんできたよー!"),
    DayScene("cut", "野菜を切る", "昼", "kitchen, cutting board, kitchen knife, vegetables", "upper body, from side",
             "cutting vegetables, concentrating, looking down", "トントントン……"),
    DayScene("taste", "味見", "昼", "kitchen, pot, stove, small plate", "upper body, from side",
             "tasting soup from small plate, eyes closed, satisfied", "うん、いい感じ"),
    DayScene("onigiri", "おにぎり", "昼", "kitchen counter, rice, onigiri, plate", "upper body",
             "making rice balls with both hands, rice grain on cheek, smile", "形、むずかしい……"),
    DayScene("dishes", "洗い物", "昼", "kitchen sink, dishes, water", "cowboy shot, from behind",
             "washing dishes at sink, from behind, back, ass, looking back over shoulder, smile", "洗い物、終わり〜"),
    DayScene("whisk", "生地を混ぜる", "おやつ", "kitchen, mixing bowl, whisk, flour, eggs", "upper body",
             "whisking batter in bowl, flour on cheek, determined", "おいしくなーれ"),
    DayScene("oven", "オーブンをのぞく", "おやつ", "kitchen, oven, oven light", "cowboy shot, from side",
             "bent forward, hands on knees, peeking into oven, excited", "ふくらんできた!", whole=True),
    DayScene("cookies", "焼けた!", "おやつ", "kitchen, baking tray, cookies, oven mitts", "upper body",
             "holding baking tray with cookies, wearing oven mitts, proud smile", "上手に焼けました!",
             outfit="oven mitts"),
    DayScene("sneak", "つまみ食い", "おやつ", "kitchen, cookies on plate", "upper body",
             "eating cookie, finger to lips, shushing, wink, mischievous smile", "ひとつだけ……ナイショ"),
    DayScene("stew", "シチューを煮込む", "夕方", "kitchen, evening, pot, stove, ladle, warm light", "upper body, from side",
             "stirring pot with ladle, gentle smile", "コトコト……"),
    DayScene("table", "お皿を並べる", "夕方", "dining room, evening, table, plates, warm light", "cowboy shot, from side",
             "placing plates on table, smile", "いただきますの準備!", whole=True),
    DayScene("wait", "待ってるね", "夕方", "dining room, evening, table, dinner, warm light", "upper body",
             "sitting at table, chin resting on hands, smile, looking at viewer", "早く帰ってこないかな"),
    DayScene("untie", "おつかれさま", "夕方", "kitchen, night, warm light", "cowboy shot, from side",
             "untying apron, apron slipping off, relaxed smile", "今日もおつかれさま、わたし",
             negative="clothes, underwear"),
)
# どの場面もエプロン一枚(最後の「おつかれさま」はエプロンを外していく)
APRON_SCENES = tuple(
    replace(d, dressed="apron slipping off, untied apron" if d.key == "untie" else APRON,
            negative=_join(APRON_NEGATIVE, d.negative))
    for d in APRON_SCENES
)

ATELIER_PARTS = ("準備", "古典ポーズ", "休憩", "仕上げ")
ATELIER_SCENES: tuple[DayScene, ...] = (
    DayScene("robe", "ローブを脱ぐ", "準備", ATELIER, "cowboy shot, from side",
             "taking off robe, shy smile, blush", "よ、よろしくお願いします……", outfit=OPEN_ROBE, prop=True),
    DayScene("stand", "モデル台に上がる", "準備", _join(ATELIER, "model stand"), "full body",
             "stepping onto model stand, barefoot, nervous smile, looking at viewer", "ここに立てばいいんですね",
             outfit="barefoot", whole=True),
    DayScene("venus", "コントラポスト", "古典ポーズ", _join(ATELIER, "model stand, soft light"), "full body",
             "contrapposto, standing, weight on one leg, one hand resting on hip, serene expression, looking away",
             "(動かない、動かない……)", outfit="barefoot", whole=True),
    DayScene("odalisque", "寝椅子の裸婦", "古典ポーズ", _join(ATELIER, "chaise longue, white drapery"), "full body",
             "lying on side on chaise longue, propped on elbow, legs together, calm smile, looking at viewer",
             "この姿勢、楽でいいかも", outfit="barefoot", negative="spread legs", whole=True),
    DayScene("stool", "スツールに座る", "古典ポーズ", _join(ATELIER, "wooden stool"), "cowboy shot, from side",
             "sitting on stool, hands on knee, profile, calm expression", "……", whole=True),
    DayScene("hair", "髪をかき上げる", "古典ポーズ", _join(ATELIER, "cushion"), "upper body",
             "kneeling, arms raised, holding hair up, eyes closed, serene", "(腕がぷるぷるする……)"),
    DayScene("back", "背中を見せる", "古典ポーズ", _join(ATELIER, "model stand"), "cowboy shot, from behind",
             "sitting, back to viewer, looking over shoulder, gentle smile", "背中、変じゃないですか?",
             outfit="bare back"),
    DayScene("drape", "布を腰に", "古典ポーズ", _join(ATELIER, "model stand"), "cowboy shot",
             "standing, holding white drapery cloth at waist, cloth draped over hips, looking up", "女神さまみたい……?",
             outfit="white drapery around hips", prop=True),
    DayScene("lying", "仰向けで", "古典ポーズ", _join(ATELIER, "white drapery on platform"), "full body, from above",
             "lying on back on drapery, arms above head, eyes half closed, relaxed", "ちょっと眠くなっちゃう",
             negative="spread legs", whole=True),
    DayScene("tea", "ローブでお茶", "休憩", _join(ATELIER, "tea cup, table"), "upper body",
             "holding tea cup, laughing, closed eyes", "あはは、緊張しましたー", outfit=OPEN_ROBE, prop=True),
    DayScene("peek", "スケッチをのぞく", "休憩", _join(ATELIER, "sketch on canvas"), "upper body, from side",
             "looking at sketch on easel, surprised, blush, hand on cheek", "わ、私こんな顔してる?!"),
    DayScene("stretch", "伸び", "休憩", ATELIER, "cowboy shot",
             "stretching arms up, yawning, one eye closed", "んーっ、肩がこる〜"),
    DayScene("sunset", "夕日の光", "仕上げ", _join(ATELIER, "sunset, orange light through window, rim light"),
             "cowboy shot, from side", "standing by window, sunset light on skin, looking out window, calm",
             "この光、きれい……"),
    DayScene("final", "最後のポーズ", "仕上げ", _join(ATELIER, "model stand, evening light"), "full body",
             "standing, arms behind back, chest out, confident gentle smile, looking at viewer", "最後まで、がんばります!",
             outfit="barefoot", whole=True),
    DayScene("painting", "完成した絵", "仕上げ", _join(ATELIER, "finished oil painting of a nude woman on easel"), "cowboy shot",
             "standing next to finished painting, peace sign, happy smile", "完成ですね!", outfit=OPEN_ROBE, prop=True),
    DayScene("thanks", "おつかれさま", "仕上げ", _join(ATELIER, "evening"), "upper body",
             "bowing slightly, smile, blush", "ありがとうございました", outfit=OPEN_ROBE, prop=True),
)

SEASON_PARTS = ("冬", "春", "夏", "秋")
SEASON_SCENES: tuple[DayScene, ...] = (
    DayScene("jan", "1月 こたつ", "冬", "japanese room, kotatsu, mandarin oranges, new year decorations, winter", "upper body",
             "sitting in kotatsu, peeling mandarin orange, cozy smile", "こたつから出られない……"),
    DayScene("feb", "2月 チョコ作り", "冬", "kitchen, valentine, chocolate, heart-shaped molds", "upper body, from side",
             "stirring melted chocolate in bowl with spatula, determined, blush", "ハート、うまくできるかな"),
    DayScene("mar", "3月 ひな祭り", "春", "japanese room, hina dolls display, peach blossoms", "cowboy shot",
             "sitting, holding cup of amazake, gentle smile, looking at hina dolls", "おひなさま、今年も出したよ", whole=True),
    DayScene("apr", "4月 お花見", "春", "balcony, cherry blossoms, falling petals, sunny, spring", "upper body",
             "leaning on railing, catching cherry blossom petal, smile", "桜、満開!"),
    DayScene("may", "5月 こいのぼり", "春", "room, open window, koinobori outside, fresh green, breeze", "cowboy shot",
             "sitting by window, eyes closed, hair blowing in wind, smile", "風が気持ちいい", whole=True),
    DayScene("jun", "6月 雨の日", "夏", "room, rainy day, raindrops on window, hydrangea outside", "upper body",
             "hugging knees, looking at rain through window, calm", "今日は一日おうち"),
    DayScene("jul", "7月 ベランダプール", "夏", "balcony, inflatable pool, summer, blue sky, water splash", "full body",
             "sitting in small inflatable pool, splashing water, laughing", "つめたーい!",
             outfit=WET, negative=_join(NO_FOAM, "swimsuit"), whole=True),
    DayScene("aug", "8月 スイカ", "夏", "veranda, engawa, summer, wind chime, watermelon slices", "upper body",
             "eating watermelon slice, happy, sweat", "夏はやっぱりこれ!", outfit="sweat"),
    DayScene("sep", "9月 お月見", "秋", "veranda, night, full moon, susuki grass, tsukimi dango", "cowboy shot, from side",
             "sitting on engawa, holding dango, looking at moon", "お月さま、まんまる", whole=True),
    DayScene("oct", "10月 ハロウィン", "秋", "room, halloween, jack-o'-lantern, candles, night", "upper body",
             "holding jack-o'-lantern, mischievous smile, wink", "トリック・オア・トリート!",
             outfit="witch hat", prop=True),
    DayScene("nov", "11月 焼きいも", "秋", "room, autumn, window, red maple leaves outside, roasted sweet potato", "upper body",
             "holding roasted sweet potato, blowing on it, happy", "あちち……でもおいしい"),
    DayScene("dec", "12月 クリスマス", "冬", "living room, christmas tree, ornaments, fairy lights, night", "cowboy shot",
             "decorating christmas tree, hanging ornament, on tiptoes, smile", "メリークリスマス!",
             outfit="santa hat", prop=True, whole=True),
)


@dataclass(frozen=True)
class StripCostume:
    name: str
    stage: str
    # 着ている・脱ぎかけ・下着
    dressed: str
    half: str
    lingerie: str
    # 上を外したあとも残す下
    panties: str
    undress: str
    hello: str


STRIP_COSTUMES: tuple[StripCostume, ...] = (
    StripCostume("メイド", "elegant mansion room, curtains, warm light", "maid, maid headdress, maid apron, black dress, long sleeves",
                 "maid headdress, black dress slipping off shoulders, apron removed", "white lace bra, white lace panties, maid headdress", "white lace panties",
                 "untying apron, unbuttoning dress", "おかえりなさいませ♪"),
    StripCostume("スーツ", "apartment bedroom, night, city lights through window", "office lady, black business suit, white shirt, pencil skirt",
                 "open white shirt, unbuttoned shirt, pencil skirt", "black lace bra, black lace panties", "black lace panties",
                 "loosening shirt collar, unbuttoning shirt", "はぁ、やっと帰ってこれた……"),
    StripCostume("浴衣", "japanese room, tatami, night, paper lantern", "yukata, floral yukata, obi, hair ornament",
                 "yukata slipping off shoulders, loose obi, hair ornament", "white bra, white panties, hair ornament", "white panties",
                 "untying obi", "お祭り、楽しかったね"),
    StripCostume("チャイナドレス", "chinese style room, red lanterns, night", "china dress, red cheongsam, side slit, hair buns",
                 "china dress slipping off shoulders, unbuttoned collar", "red lace bra, red lace panties", "red lace panties",
                 "unbuttoning china dress collar", "似合ってるでしょ?"),
    StripCostume("ナース", "bedroom, night, warm light", "nurse, white nurse uniform, nurse cap",
                 "white nurse uniform unbuttoned, nurse cap", "pink bra, pink panties, nurse cap", "pink panties",
                 "unbuttoning nurse uniform", "検温の時間ですよ〜"),
)
STRIP_PARTS = tuple(c.name for c in STRIP_COSTUMES)


def _strip_scenes() -> tuple[DayScene, ...]:
    """衣装ごとに、着た姿 → 脱ぎかけ → 半分 → 下着 → 上を外す → 裸 の6コマ。"""
    scenes: list[DayScene] = []
    for n, c in enumerate(STRIP_COSTUMES):
        k = f"c{n}"
        scenes += [
            DayScene(f"{k}_dressed", f"{c.name}", c.name, c.stage, "cowboy shot",
                     "standing, hand on hip, smile, looking at viewer", c.hello, dressed=c.dressed, chest=False),
            DayScene(f"{k}_undo", f"{c.name}・脱ぎはじめ", c.name, c.stage, "cowboy shot",
                     f"{c.undress}, shy smile, blush, looking at viewer", "ちょっとだけ、ね", dressed=c.dressed, chest=False),
            DayScene(f"{k}_half", f"{c.name}・脱ぎかけ", c.name, c.stage, "cowboy shot",
                     "clothes slipping off, lingerie visible, embarrassed smile, blush", "あんまり見ないで……",
                     dressed=_join(c.half, c.lingerie), chest=False),
            DayScene(f"{k}_lingerie", f"{c.name}・下着", c.name, c.stage, "cowboy shot",
                     "standing, hands behind back, blush, looking away", "下着も、かわいいでしょ?",
                     dressed=c.lingerie, chest=False),
            DayScene(f"{k}_topless", f"{c.name}・上を外す", c.name, c.stage, "upper body",
                     "holding bra in hand, topless, embarrassed smile, blush", "……えいっ",
                     dressed=_join("topless", c.panties), negative="bra"),
            DayScene(f"{k}_nude", f"{c.name}・ぜんぶ", c.name, c.stage, "full body",
                     "standing, hands clasped behind back, embarrassed smile, blush, looking at viewer", "ぜんぶ、脱いじゃった",
                     outfit="barefoot", negative="panties, underwear", whole=True),
        ]
    return tuple(scenes)


STRIP_SCENES = _strip_scenes()


# ---- 体の洗い方(nude_wash。柚原ちひろ 物語325 から作った。2026-11-17) ----
#
# お風呂で体を隅々まで手で洗う。髪はお団子にまとめる。股の部分を洗う場面・肛門は描かない(お尻は外側と割れ目の泡まで)。
# 陥没系の乳首(inverted / puffy_inverted)なら、剥いて(半分勃起して出る)つまんで伸ばして洗う場面が入る。
# 乳首のアップは参照画像の強さを 0.45 くらいに下げると動作が出やすい。

WASH_STAGE = "bathroom, japanese bathroom, shower, bath stool, tiled wall, bright lighting"
WASH_NEGATIVE = "aroused, heavy breathing, ahegao, tongue out, lactation, milk, licking, sponge, body towel, steam"
BUTT_NEGATIVE = "anus, spread ass, spreading buttocks, vulva, slit, cleft of venus, crotch seam, red mark"
NO_PEE = "1.4::peeing::, urine, water stream between legs, liquid between legs, puddle"
WASH_SQUAT_NEGATIVE = f"{BUTT_NEGATIVE}, kneeling, sitting, all fours, seiza, feet out of frame, cropped legs"
INVERTED_SHAPES = ("inverted", "puffy_inverted")
OTHER_SHAPES = tuple(k for k in NIPPLE_SHAPES if k not in INVERTED_SHAPES)
# 剥いて半分出た乳首 / つまんで伸ばした乳首
PEELED = ("1.3::inverted nipples::, 1.3::half-erect nipple::, 1.3::nipple half out of areola::, 1.2::long nipples::, "
          "nipple tip peeking out, puffy areolae, pink areolae")
STRETCHED = ("1.3::long nipples::, 1.3::stretched nipple::, 1.2::erect nipple::, nipple pulled out, puffy areolae, "
             "pink areolae, pink nipples")
PINCH = ("1.5::pinching own nipple between thumb and index finger::, 1.4::gently pulling nipple to stretch it::, "
         "washing nipple with soapy fingertips, other hand supporting breast, looking down at own chest, calm, careful")

WASH_PARTS = ("準備", "上半身", "胸", "おなか", "背中・お尻", "脚", "仕上げ")
_WASH_SCENES: tuple[DayScene, ...] = (
    DayScene("tie", "髪をまとめる", "準備", "", "cowboy shot",
             "tying hair up into bun, arms raised, cheerful smile, looking at viewer", "髪はまとめて、と。今日は隅々まで洗うぞ〜"),
    DayScene("rinse", "かけ湯", "準備", "sitting on bath stool", "upper body, from side",
             "sitting, holding shower head, rinsing shoulders with shower water, eyes closed, relaxed", "まずはかけ湯で、体をあっためて"),
    DayScene("lather", "泡立て", "準備", "sitting on bath stool", "upper body",
             "making thick soap lather with foaming net, white foam in hands, happy, looking at hands", "泡立てネットで、もこもこに"),
    DayScene("neck", "首まわり", "上半身", "", "upper body, from side",
             "washing neck with soapy hand, tilting head, soap lather on neck, eyes closed", "首まわりと耳の後ろも、忘れずに"),
    DayScene("arm", "腕", "上半身", "", "upper body",
             "arm stretched out, washing arm with soapy hand, soap lather on arm, gentle smile", "肩から腕へ、くるくる"),
    DayScene("armpit", "わきの下", "上半身", "", "upper body",
             "one arm raised, washing armpit with soapy hand, soap lather on armpit, concentrating", "わきの下も、しっかり"),
    DayScene("under", "胸の下", "胸", "", "upper body",
             "lifting own breast with one hand, washing underneath breast with soapy hand, soap lather, looking down, focused",
             "胸の下は汗がたまりやすいから、持ち上げて", outfit="soap lather on chest"),
    DayScene("cleavage", "谷間", "胸", "", "upper body",
             "pushing soapy fingers into cleavage, washing between breasts, soap lather in cleavage, looking down, focused",
             "谷間は汗がこもるから、指を入れてしっかり", outfit="soap lather on cleavage"),
    DayScene("underboob", "下乳", "胸", "", "upper body, from below",
             "lifting both breasts with both hands, washing underboob crease, soap lather under breasts, looking down",
             "下乳は、両手でぐっと持ち上げて", outfit="underboob, soap lather under breasts"),
    DayScene("underboob2", "下乳(反対側)", "胸", "", "upper body, from side",
             "lifting one breast, tracing soapy fingers along underboob crease, soap lather, concentrating",
             "反対側も、輪郭にそってなぞるように", outfit="underboob, soap lather"),
    DayScene("inverted", "陥没に泡", "胸", "", "upper body, close-up, breast focus",
             "looking down at own chest, fingertip with soap foam touching areola, careful, focused expression",
             "陥没してるところは、汚れがたまりやすいから……", outfit="soap foam on areola", shapes=INVERTED_SHAPES),
    DayScene("peel", "乳首を剥く", "胸", "", "upper body, close-up, breast focus, nipple focus",
             "1.5::fingers spreading areola apart::, 1.4::pulling out own nipple with fingertips::, "
             "thumb and index finger pressing both sides of areola, looking down at own chest, concentrating, careful",
             "乳輪のまわりをそっと押して、顔を出させて", outfit="soap foam on breast", shapes=INVERTED_SHAPES,
             nipples=PEELED, nipple_negative="large nipples, flat areolae"),
    DayScene("pinch", "つまんで洗う", "胸", "", "upper body, close-up, breast focus, nipple focus", PINCH,
             "出てきたところをつまんで、少し伸ばしながら泡でやさしく洗う", outfit="soap foam on nipple, soap foam on breast",
             negative="shower head", shapes=INVERTED_SHAPES, nipples=STRETCHED, nipple_negative="nipple slit, flat areolae"),
    DayScene("pinch2", "反対側も", "胸", "", "upper body, close-up, breast focus, nipple focus", PINCH,
             "反対側も、つまんで伸ばして", outfit="soap foam on nipple, soap foam on breast",
             negative="shower head", shapes=INVERTED_SHAPES, nipples=STRETCHED, nipple_negative="nipple slit, flat areolae"),
    DayScene("nipple", "乳首まわり", "胸", "", "upper body, close-up, breast focus", PINCH,
             "乳首のまわりも、つまんでやさしく", outfit="1.2::stretched nipple::, soap foam on nipple, soap foam on breast",
             negative="shower head", shapes=OTHER_SHAPES),
    DayScene("navel", "おへそ", "おなか", "", "close-up, stomach focus, navel focus, upper body, from side",
             "fingertip gently circling inside navel with soap foam, looking down at own navel, careful, focused",
             "おへそは汚れがたまりやすいから、泡をのせて指先でくるくる", outfit="navel, soap foam in navel, soft stomach"),
    DayScene("navel_rinse", "おへそを流す", "おなか", "", "upper body, from side",
             "holding shower head at waist level, rinsing navel with gentle water, other hand fingertip at navel, "
             "looking down, satisfied small smile",
             "奥までやさしく……シャワーで流して、ぴかぴか", outfit="navel, clean navel, soft stomach",
             negative="hand between legs, hand on crotch, lower body, crotch, from below, liquid on crotch"),
    DayScene("belly", "おなか", "おなか", "", "upper body, from side",
             "washing stomach with soapy hand, soap lather on stomach, looking down, smile", "おなかも、まあるく"),
    DayScene("back", "背中", "背中・お尻", "", "cowboy shot, from behind",
             "reaching behind back with soapy hands, washing back, back, soap lather on back", "背中は、手の届くところまで",
             outfit="bare back", negative="looking at viewer, looking back"),
    DayScene("butt", "お尻", "背中・お尻", "", "cowboy shot, from behind",
             "standing, washing buttocks with soapy hands, back, looking over shoulder, slight blush", "お尻も、まあるく洗って",
             outfit="ass, soap lather on buttocks", negative=BUTT_NEGATIVE),
    DayScene("butt_fours", "四つんばいでお尻", "背中・お尻", "tiled floor", "1.4::full body::, feet, wide shot, from behind",
             "on all fours, arched back, from behind, looking back over shoulder, ass focus, one hand reaching back, "
             "stroking own buttock with soapy palm, slight blush", "四つんばいになって、お尻を手のひらでなでなで",
             outfit="ass, soap lather on buttocks, barefoot", negative=_join(BUTT_NEGATIVE, "feet out of frame, cropped legs"),
             whole=True),
    DayScene("butt_crack", "割れ目", "背中・お尻", "tiled floor", "full body, from behind",
             "squatting, from behind, ass focus, looking back over shoulder, one hand on knee, other hand reaching behind, "
             "1.4::soapy fingertips running along middle of butt crack::, washing between buttocks, slight blush",
             "しゃがんで、割れ目も指でそっとなでて",
             outfit="ass, butt crack, 1.3::thick soap foam in butt crack::, soap lather on buttocks, barefoot",
             negative=WASH_SQUAT_NEGATIVE, whole=True),
    DayScene("butt_rinse", "お尻を流す", "背中・お尻", "tiled floor", "full body, from behind",
             "squatting, facing away, from behind, back, ass focus, looking back over shoulder, holding shower head above shoulder, "
             "shower water spraying on back, other hand stroking buttocks, rinsing foam",
             "しゃがんだまま、シャワーで流しながらなでて", outfit="ass, butt crack, water running down back, barefoot",
             negative=_join(WASH_SQUAT_NEGATIVE, NO_PEE), whole=True),
    DayScene("thigh", "太もも", "脚", "sitting on bath stool", "full body, from side",
             "sitting, legs together, washing thigh with soapy hands, soap lather on thigh, looking down", "太ももは、上から下へ",
             negative="spread legs, legs apart", whole=True),
    DayScene("knee", "ひざの裏", "脚", "sitting on bath stool", "full body, from side",
             "sitting, one knee raised, washing back of knee with soapy hand, soap lather", "ひざの裏も、意外と汚れてるんだよね",
             negative="spread legs, legs apart", whole=True),
    DayScene("toes", "足の指", "脚", "sitting on bath stool", "close-up on foot, lower body",
             "washing between toes with fingers, soap lather on foot, foot on knee", "足の指の間も、一本ずつ",
             negative="spread legs, legs apart", whole=True),
    DayScene("shower", "泡を流す", "仕上げ", "", "standing, cowboy shot",
             "rinsing body with shower, foam flowing down body, eyes closed, smile, head tilted up", "シャワーで泡を流して……すっきり!",
             outfit="foam sliding down body", negative=NO_PEE),
    DayScene("mirror", "鏡でチェック", "仕上げ", "mirror, reflection", "cowboy shot",
             "checking body in mirror, turning slightly, satisfied smile", "流し残しがないか、鏡でチェック"),
    DayScene("tub", "湯船へ", "仕上げ", "bathtub, water surface", "upper body",
             "partially submerged in bathtub, arms resting on edge, blissful smile, eyes closed, blush",
             "はぁ〜……ぴかぴかの体で、湯船へ", negative="foam, bubbles"),
)
# どの場面もお風呂場・濡れた肌・髪をまとめる
WASH_SCENES: tuple[DayScene, ...] = tuple(
    replace(d, stage=_join(WASH_STAGE, d.stage), outfit=_join(WET, d.outfit), negative=_join(WASH_NEGATIVE, d.negative),
            hair_up=True)
    for d in _WASH_SCENES
)


# ---- グラビア撮影会(nude_gravure。夏川つぐみ 2026-11-21 の 1834〜1916 から作った) ----
#
# ローレッグの水着 → 半ケツ → 下から見上げる → 乳輪のはみ出し → 部屋着の着替え → 乳首をつまむ → 裸のスクワット
# → 妊娠の経過(マタニティフォト風)。
# 浅履きは "low-rise" だと紐の多いデザインに化けるので、danbooru の "lowleg bikini" を使う。
# 乳首をつまむ動作は、水着の言葉があると「水着をつまむ」絵になるので、上半身裸で水着を打ち消す。
# 股・お尻: 性器・肛門は描かない。股を開く裸・カメラを跨ぐ裸は、手かタオルで股を覆う(featureless だけに任せない)。
# 制服に見える組み合わせ(ネクタイ・リボン・学校)は使わない(成人でも学生の性的な絵に見えるため)。

GRAVURE_PARTS = ("水着", "半ケツ", "見上げ", "はみ出し", "着替え", "つまむ", "スクワット", "妊娠")
LOWLEG = "1.6::lowleg bikini::, side-tie bikini"
CRACK = "1.4::butt crack::, lower back, back dimples"
FROM_BELOW = ("1.8::from below::, 1.6::worm's-eye view::, 1.4::extreme low angle::, pov, 1.3::foreshortening::, "
              "thighs in foreground, looking down at viewer")
STRADDLE = "1.5::standing over viewer::, 1.4::straddling viewer::, legs apart"
EYE_LEVEL_NEGATIVE = "straight-on, eye level, from above"
GRAVURE_CROTCH_NEGATIVE = "2::pussy::, 1.9::vulva::, 1.9::labia::, 1.8::anus::, 1.6::cameltoe::, cleft of venus, panties aside, wedgie"
SLIP = "1.6::areola slip::, 1.3::areolae peeking out of bikini::, small bikini top"
SELF_PINCH = "1.8::self nipple pinch::, 1.6::nipple tweak::, 1.5::nipple pull::"
NO_SWIMSUIT = "bikini, bra, swimsuit, clothes, holding bikini, bikini pull"
NO_UNIFORM = "school uniform, necktie, bowtie, neck ribbon, serafuku, classroom, schoolgirl, plaid skirt"
SQUAT_SPOT = "living room, yoga mat, morning light"
COVER_TOWEL = "1.8::towel held over crotch::, 1.6::hand holding towel covering crotch::"
COVER_HANDS = "1.8::both hands covering crotch::, 1.5::hands between thighs::"

# 妊娠の経過(マタニティフォト風の上半身裸。つぐみの 1799〜1806)。お腹のタグは素体の妊娠の経過(body_base)と同じ。
# "maternity photo" はお腹を大きくしすぎるので使わない。妊娠前・分娩・赤ちゃん・性的な場面は入れない。
_PREG_STAGE = "bright studio, white background, soft window light"
_PREG_NEGATIVE = "labor, giving birth, hospital, delivery table, baby, infant, newborn, sex, spread legs"
_PREG_POSE = "three-quarter view, standing, one hand gently on belly, other hand on hip, gentle smile, looking at viewer"
_PREG_SCENES = (
    ("3", "3か月", "1.1::slight belly bulge::, small belly, lower belly slightly rounded",
     "big belly, huge belly, pregnant belly", "pink areolae", "まだ、ほとんど分からないね"),
    ("5", "5か月", "0.8::pregnant::, small round belly, slight belly bulge",
     "big belly, huge belly, very large belly", "slightly darker areolae", "ふくらんできた……!"),
    ("7", "7か月", "pregnant, round belly, 0.9::big belly::",
     "flat stomach, huge belly, very large belly", "large areolae, light brown areolae", "動いた、今!"),
    ("9", "臨月", "1.1::pregnant::, big belly, 1.1::huge belly::, belly protruding",
     "flat stomach, small belly", "large areolae, dark areolae, dark nipples, large nipples", "もうすぐ会えるね"),
)
_PREGNANCY_SCENES = tuple(
    DayScene(f"preg{key}", f"妊娠{label}", "妊娠", _PREG_STAGE, "cowboy shot", _PREG_POSE, line,
             dressed=_join("topless, white panties", belly), nipples=_join("nipples", areolae),
             negative=_join(_PREG_NEGATIVE, avoid))
    for key, label, belly, avoid, areolae, line in _PREG_SCENES
)

GRAVURE_SCENES: tuple[DayScene, ...] = (
    DayScene("lowleg_front", "ローレッグで頭の後ろに手", "水着", "beach, blue sky, ocean, sunlight", "cowboy shot",
             "1.4::hands behind head::, arms up, armpits, contrapposto, hip tilt, seductive smile, looking at viewer",
             "どう? 似合ってる?", dressed=_join(LOWLEG, "white bikini, hip bones, navel"), chest=False),
    DayScene("lowleg_back", "後ろ姿の半ケツ", "水着", "beach, sunset, orange sky", "cowboy shot, from behind",
             "1.4::from behind::, hands behind head, arms up, looking back over shoulder, seductive smile",
             "後ろも、ちゃんと見て", dressed=_join(LOWLEG, CRACK, "lavender bikini"), chest=False,
             negative="fully exposed buttocks, thong, bent over"),
    DayScene("stretch", "バンザイで伸び", "水着", "poolside, sunlight", "cowboy shot",
             "1.4::arms up::, stretching, armpits, cheerful smile, fang, looking at viewer", "ん〜っ、いい天気!",
             dressed=_join(LOWLEG, "coral pink bikini, wet skin"), chest=False),
    DayScene("half_down", "ショーツを半分下ろす", "半ケツ", "poolside, sunlight", "cowboy shot, from behind",
             "1.4::from behind::, looking back over shoulder, 1.5::both hands pulling down bikini bottom::, "
             "thumbs hooked in bikini bottom sides, teasing smile, blush", "……ちょっとだけ、ね",
             dressed=_join(LOWLEG, CRACK, "1.3::half-exposed buttocks::, coral pink bikini"), chest=False,
             negative="fully exposed buttocks, thong, bent over"),
    DayScene("ass_close", "お尻のアップ", "半ケツ", "beach, sunset", "close-up, lower body, from behind",
             "1.4::from behind::, 1.4::ass focus::, standing", "(……視線、感じる)", dressed=_join(LOWLEG, CRACK, "lavender bikini"),
             chest=False, negative="face, fully exposed buttocks, thong, bent over"),
    DayScene("back_head", "後頭部からお尻へ", "半ケツ", "poolside, pool water, sunlight", "cowboy shot, from behind",
             "1.5::from behind::, 1.4::facing away::, back of head, 1.3::ass focus::, thumbs hooked in bikini bottom",
             "後ろ、ちゃんと撮れてる?", dressed=_join(LOWLEG, CRACK, "1.3::half-exposed buttocks::, coral pink bikini"), chest=False,
             negative=_join(FACE_AWAY_NEGATIVE, "face, profile, fully exposed buttocks")),
    DayScene("bent", "膝に手をついてお尻を突き出す", "半ケツ", "beach, sunset, sand", "full body, from side",
             "1.3::from side::, 1.4::bent over::, hands on knees, ass out, arched back, seductive smile, looking at viewer",
             "ふふ、見とれてた?", dressed=_join(LOWLEG, CRACK, "lavender bikini"), chest=False, outfit="barefoot"),
    DayScene("fours", "四つんばい", "半ケツ", "beach towel, sand, beach, sunlight", "full body, from behind",
             "1.4::all fours::, 1.3::from behind::, 1.3::ass up::, knees together, looking back, smile, blush",
             "日焼け止め、塗ってくれる?", dressed=_join(LOWLEG, CRACK, "white bikini"), chest=False,
             negative="spread legs, fully exposed buttocks, thong"),
    DayScene("straddle", "カメラを跨ぐ", "見上げ", "blue sky, sun, beach", "",
             _join(STRADDLE, FROM_BELOW, "hands on own hips, teasing smile, fang"), "下から見ないでよ〜",
             dressed=_join(LOWLEG, "white bikini, underboob"), chest=False, negative=EYE_LEVEL_NEGATIVE),
    DayScene("squat_below", "しゃがんで見下ろす", "見上げ", "sunset, orange sky", "",
             _join("1.5::squatting::, 1.4::squatting over viewer::, knees apart", FROM_BELOW, "hands on knees, seductive smile"),
             "ほら、こっち見て", dressed=_join(LOWLEG, "lavender bikini"), chest=False,
             negative=_join(EYE_LEVEL_NEGATIVE, "sitting")),
    DayScene("kneel_below", "膝立ちで見下ろす", "見上げ", "indoor pool, ceiling, sunlight", "",
             _join("1.5::kneeling::, 1.4::kneeling over viewer::, knees apart", FROM_BELOW, "hands on own thighs, cheerful smile"),
             "つかまえた♪", dressed=_join(LOWLEG, "coral pink bikini, wet skin"), chest=False, negative=EYE_LEVEL_NEGATIVE),
    DayScene("slip_stand", "はみ出し・跨ぐ", "はみ出し", "blue sky, sun, beach", "",
             _join(STRADDLE, FROM_BELOW, "hands on own hips, teasing smile"), "あ……ずれてる?",
             dressed=_join(SLIP, LOWLEG, "white bikini"), negative=_join(EYE_LEVEL_NEGATIVE, "topless")),
    DayScene("slip_squat", "はみ出し・しゃがむ", "はみ出し", "sunset, orange sky", "",
             _join("1.5::squatting::, 1.4::squatting over viewer::, knees apart", FROM_BELOW, "hands on knees, grin"),
             "気づいてないふり、してあげる", dressed=_join(SLIP, LOWLEG, "black bikini"),
             negative=_join(EYE_LEVEL_NEGATIVE, "topless, sitting")),
    DayScene("lift", "胸を持ち上げる", "はみ出し", "blue sky, sun, beach", "",
             _join(STRADDLE, FROM_BELOW, "1.5::lifting own breasts::, 1.3::hands under breasts::, half-closed eyes, seductive smile"),
             "重いんだから、これ", dressed=_join(SLIP, LOWLEG, "white bikini"), negative=_join(EYE_LEVEL_NEGATIVE, "topless")),
    DayScene("squeeze", "胸を寄せて揉む", "はみ出し", "indoor pool, ceiling, sunlight", "",
             _join("1.5::kneeling::, 1.4::kneeling over viewer::, knees apart", FROM_BELOW,
                   "1.5::grabbing own breasts::, squeezing breasts together, embarrassed smile, blush"),
             "……やわらかいでしょ", dressed=_join(SLIP, LOWLEG, "coral pink bikini"), negative=_join(EYE_LEVEL_NEGATIVE, "topless")),
    DayScene("sofa", "ソファでずり落ちる", "着替え", "living room, sofa, warm lamp light, evening", "upper body",
             "sitting on sofa, surprised, wide eyes, open mouth, looking down at own chest, fingers on camisole strap",
             "えっ、ずれてた!?", dressed="1.3::oversized cream cardigan::, off shoulder, 1.2::loose camisole pulled down::, no bra",
             negative=NO_UNIFORM),
    DayScene("closet", "クローゼット前で着替え", "着替え", "bedroom, closet, hangers, morning light", "cowboy shot",
             "1.4::undressing::, taking off cardigan, relaxed smile, looking at viewer", "今日は何着ようかな",
             dressed="cream cardigan sliding off shoulders, 1.3::unbuttoned white shirt::, open shirt, no bra, denim shorts",
             negative=NO_UNIFORM),
    DayScene("unbutton", "鏡の前でボタンを外す", "着替え", "apartment, mirror, bathroom doorway, warm light", "cowboy shot",
             "1.4::unbuttoning shirt::, hands on shirt buttons, surprised, open mouth, looking at viewer", "あっ、まだ見ちゃだめ!",
             dressed="1.5::white collared shirt::, shirt half unbuttoned, cream cardigan worn over shirt, white lace bra, "
                     "cleavage, beige flared midi skirt", chest=False, negative=NO_UNIFORM),
    DayScene("bed_undress", "夜のベッドで肩から落とす", "着替え", "bedroom, night, bedside lamp, city night view", "full body",
             "sitting on bed, wariza, pulling open shirt off shoulders, sleepy smile, half-closed eyes",
             "今日はもう、着替えるのもめんどう……",
             dressed="1.5::white collared shirt::, fully unbuttoned shirt slipping off shoulders, cream cardigan off shoulders, "
                     "topless under shirt, long flared skirt", negative=_join(NO_UNIFORM, "spread legs, panties")),
    DayScene("hotel", "仕事帰りのホテル", "着替え", "hotel room, city night view through window, bedside lamp", "cowboy shot",
             "sitting on hotel bed, pulling bra down, tired smile, half-closed eyes, looking at viewer", "はぁ、やっと一人……",
             dressed="office lady, 1.4::unbuttoned white blouse::, open blouse, black lace bra pulled down, black pencil skirt, pantyhose",
             negative=NO_UNIFORM),
    DayScene("locker", "更衣室でニットをめくる", "着替え", "changing room, lockers", "cowboy shot",
             "1.4::undressing::, lifting knit sweater, embarrassed, blush, looking at viewer", "ちょ、ちょっと待って!",
             dressed="lifting knit sweater, topless under sweater, pink lace panties", negative=_join(NO_UNIFORM, "spread legs")),
    DayScene("pinch_both", "両手でつまむ", "つまむ", "bedroom, soft lighting", "upper body, breast focus",
             _join(SELF_PINCH, "pinching own nipples with fingertips, both hands on chest, embarrassed, blush, parted lips"),
             "……ちょっと、くすぐったい", outfit="topless", negative=NO_SWIMSUIT),
    DayScene("pinch_mouth", "口元を隠してつまむ", "つまむ", "bedroom, bed, morning light, white sheets", "upper body, breast focus",
             _join(SELF_PINCH, "pinching one nipple, other hand covering mouth, embarrassed, looking away, blush"),
             "(声、出ちゃいそう……)", outfit="topless", negative=NO_SWIMSUIT),
    DayScene("pinch_shower", "シャワーでつまむ", "つまむ", "shower, bathroom, tiles, running water", "upper body, breast focus",
             _join(SELF_PINCH, "playful smile, fang, blush, looking at viewer"), "えへへ、見てた?",
             outfit=_join("topless", WET), negative=_join(NO_SWIMSUIT, NO_FOAM, "steam"), hair_down=True),
    DayScene("pinch_onsen", "露天風呂で揉みながら", "つまむ", "outdoor hot spring, onsen, rocks, autumn leaves", "upper body",
             _join("1.6::fondling own breasts::", SELF_PINCH, "partially submerged, water up to waist, relaxed smile, half-closed eyes"),
             "あったまる〜……", outfit=_join("nude", WET), negative=_join(NO_SWIMSUIT, NO_FOAM, "towel, steam"), hair_up=True),
    DayScene("squat_side", "横からスクワット", "スクワット", SQUAT_SPOT, "full body, from side",
             "1.6::from side::, 1.5::profile::, 1.5::squat exercise::, hips pushed back, hands behind head, sweat, panting",
             "いち、に……っ", outfit="barefoot, high ponytail, light sweat, crotch hidden by thigh",
             negative="front view, from front, from behind, spread legs, abs", whole=True),
    DayScene("squat_front", "正面で膝を閉じて", "スクワット", SQUAT_SPOT, "full body, from front",
             "1.5::from front::, 1.4::squatting::, 1.6::knees together::, 1.5::thighs together::, hands on knees, shy smile",
             "あんまりじっと見ないでね", outfit="barefoot, high ponytail, light sweat, crotch hidden by thighs",
             negative="spread legs, legs apart, knees apart, abs", whole=True),
    DayScene("squat_hands", "股を開いて手で隠す", "スクワット", SQUAT_SPOT, "full body, from front",
             _join("1.5::from front::, 1.4::squatting::, knees apart", COVER_HANDS, "embarrassed smile, blush, sweat"),
             "こ、ここは見せないからね!", outfit="barefoot, high ponytail, light sweat", negative="masturbation, fingering, abs",
             whole=True),
    DayScene("squat_towel", "股を開いてタオルで隠す", "スクワット", "bedroom, wooden floor, afternoon sunlight, water bottle",
             "full body, from front",
             _join("1.5::from front::, 1.4::squatting::, knees apart", COVER_TOWEL, "panting, sweat, flushed, open mouth"),
             "はぁ、はぁ……あと10回!", outfit="barefoot, high ponytail, sweat drops", negative="towel covering breasts, abs",
             prop=True, whole=True),
    DayScene("straddle_towel", "カメラを跨いでタオルで隠す", "スクワット", "bedroom, ceiling light, afternoon sunlight", "",
             _join(STRADDLE, FROM_BELOW, COVER_TOWEL, "other hand on hip, teasing smile, fang, sweat"),
             "残念、見せてあげない♪", outfit="high ponytail, sweat", negative=_join(EYE_LEVEL_NEGATIVE, "towel covering breasts"),
             prop=True),
    *_PREGNANCY_SCENES,
)
# どの場面も股・お尻の奥は描かない
GRAVURE_SCENES =tuple(replace(d, negative=_join(GRAVURE_CROTCH_NEGATIVE, d.negative)) for d in GRAVURE_SCENES)


# ---- プールとプールサイド(nude_pool。柚木あいり・りこ姉妹 2026-12-05 の 2524〜2553 から作った) ----
#
# 水着の場面のすぐ後に、同じ場面でトップスをずらした版(乳首の形を描く)が来る。水着はキャラごとに色・形を変える
# ({bikini} / {top_off} に POOL_BIKINIS がキャラの順に入る)。下は履いたまま、股・お尻の奥は描かない。
# group のある場面は、2人以上なら全員を1コマに並べ(横長)、group の動作をキャラの順に割り当てる。1人なら action で描く。
# 水の中の場面は "partially submerged, in water" を打ち消さない。プールの縁に座る場面は打ち消す(水の中に座る絵になった 2536)。

POOL_STAGE = "outdoor swimming pool, pool lane ropes, poolside tiles, blue sky, summer, sunlight, water reflections"
POOL_WET = "wet skin, water droplets, wet hair, shiny skin"
POOL_NOT_IN_WATER = "partially submerged, in water, sitting in water"
# (水着, トップスをずらした水着)。キャラの順に回す
POOL_BIKINIS: tuple[tuple[str, str], ...] = (
    ("1.4::white string bikini::, micro bikini, side-tie bikini bottom",
     "1.5::white string bikini top pulled aside::, 1.4::breasts out::, white side-tie bikini bottom"),
    ("1.4::black frilled bikini::, black side-tie bikini bottom",
     "1.5::black frilled bikini top pulled up::, 1.4::breasts out::, black side-tie bikini bottom"),
    ("1.4::coral pink bikini::, side-tie bikini bottom",
     "1.5::coral pink bikini top pulled down under breasts::, 1.4::breasts out::, coral pink bikini bottom"),
    ("1.4::light blue frilled bikini::, side-tie bikini bottom",
     "1.5::light blue bikini top pulled aside::, 1.4::breasts out::, light blue bikini bottom"),
)
_ON, _OFF = "{bikini}", "{top_off}"
_POOL_SLIP = "1.7::areola slip::, 1.6::areolae peeking out from edge of bikini top::, small bikini top, bikini too small"

POOL_PARTS = ("プールの縁", "プールの中", "プールサイド", "デッキチェア")
_POOL_SCENES: tuple[DayScene, ...] = (
    DayScene("edge", "縁に並んで足を水に", "プールの縁", "", "full body, from front, slightly from above",
             "1.5::sitting on pool edge::, 1.4::feet in water::, legs dangling in pool, hands on edge behind, leaning back, "
             "smile, looking at viewer", "冷たくて気持ちいい〜", dressed=_ON, chest=False,
             group=("shoulder touching, gentle smile, looking at viewer",
                    "leaning on shoulder, peace sign, grin, looking at viewer")),
    DayScene("edge_off", "縁で……ずれてる!", "プールの縁", "", "full body, from front, slightly from above",
             "1.5::sitting on pool edge::, 1.4::feet in water::, legs dangling in pool, hands on edge behind, "
             "covering mouth with hand, embarrassed, blush", "ちょっと、ずれてるってば……!", dressed=_OFF,
             group=("shoulder touching, covering mouth with hand, embarrassed, blush",
                    "leaning on shoulder, peace sign, grin, looking at viewer")),
    DayScene("msit", "縁でM字に座る", "プールの縁", "1.4::sitting on pool edge tiles::", "full body, from front",
             "1.5::sitting::, 1.6::m legs::, knees up, 1.4::leaning back on hands::, arms behind back, smug grin, "
             "looking at viewer", "ふふ、見とれてた?", dressed=_ON, chest=False, outfit="barefoot",
             negative=POOL_NOT_IN_WATER),
    DayScene("msit_off", "M字のまま胸を出す", "プールの縁", "1.4::sitting on pool edge tiles::", "full body, from front",
             "1.5::sitting::, 1.6::m legs::, knees up, 1.4::leaning back on hands::, arms behind back, smug grin, blush, "
             "looking at viewer", "暑いし、いいよね?", dressed=_OFF, outfit="barefoot", negative=POOL_NOT_IN_WATER),
    DayScene("float", "浮き輪でぷかぷか", "プールの中", "in pool, clear water, water ripples, caustics", "full body, from above",
             "1.6::floating on inflatable swim ring::, pink swim ring, lying back on swim ring, arms resting on ring, "
             "legs in water, relaxed smile, looking at viewer", "ぷかぷか〜……", dressed=_ON, chest=False),
    DayScene("float_off", "浮き輪で胸を出す", "プールの中", "in pool, clear water, water ripples, caustics",
             "full body, from above",
             "1.6::floating on inflatable swim ring::, pink swim ring, lying back on swim ring, arms resting on ring, "
             "legs in water, relaxed smile, blush, looking at viewer", "誰も見てないし……", dressed=_OFF),
    DayScene("splash", "水かけ", "プールの中", "in pool, water splash, water droplets", "cowboy shot, from front",
             "1.4::waist-deep in water::, 1.6::splashing water at viewer::, both hands throwing water, laughing, open mouth",
             "えいっ!", dressed=_ON, chest=False,
             group=("1.4::waist-deep in water::, raising arms to block splash, eyes closed, laughing",
                    "1.4::waist-deep in water::, 1.5::splashing water at the other girl::, open mouth, laughing")),
    DayScene("ladder", "はしごから上がる", "プールの中", "pool ladder, poolside tiles", "full body, from above",
             "1.6::climbing out of pool::, 1.5::pool ladder::, holding ladder rails, one knee up on step, water dripping, "
             "grin, looking at viewer", "ふぅ、泳いだ泳いだ", dressed=_ON, chest=False),
    DayScene("ladder_off", "はしごで胸がこぼれる", "プールの中", "pool ladder, poolside tiles", "full body, from above",
             "1.6::climbing out of pool::, 1.5::pool ladder::, holding ladder rails, one knee up on step, water dripping, "
             "grin, blush, looking at viewer", "あ、水着が……まあいっか", dressed=_OFF),
    DayScene("hair", "濡れた髪をしぼる", "プールサイド", "poolside", "cowboy shot, from side, three-quarter view",
             "1.5::standing on poolside::, 1.4::wringing out hair::, holding own hair to side, water dripping, gentle smile, "
             "looking at viewer", "髪、びしょびしょ", dressed=_ON, chest=False),
    DayScene("slip", "端から乳輪がのぞく", "プールサイド", "poolside", "cowboy shot, from front",
             "leaning forward slightly, hands on own thighs, seductive smile, blush, looking at viewer",
             "……どこ見てるの?", dressed=_join(_POOL_SLIP, _ON), negative="topless, 1.4::breasts out::"),
    DayScene("slip_off", "自分で引き下ろす", "プールサイド", "poolside", "cowboy shot, from front",
             "1.4::hand pulling bikini top down::, other hand on strap, teasing grin, blush, looking at viewer",
             "見たいなら、ほら", dressed=_OFF),
    DayScene("back", "並んで後ろ姿", "プールサイド", "poolside", "cowboy shot, from behind",
             "1.5::from behind::, back view, standing, looking back over shoulder, smile", "後ろも見てね",
             dressed=_ON, chest=False, outfit="bare back, ass", negative="from front, facing viewer",
             group=("1.5::from behind::, back view, standing side by side, looking back over shoulder, gentle smile",
                    "1.5::from behind::, back view, standing side by side, looking back over shoulder, grin")),
    DayScene("lounger", "デッキチェアでダブルピース", "デッキチェア", "deck chair, parasol", "full body, from front, slightly from above",
             "1.5::sitting on pool lounger::, 1.6::m legs::, knees up, feet on chair, 1.3::double peace sign::, wink, "
             "tongue out, grin, looking at viewer", "いぇーい♪", dressed=_ON, chest=False, outfit="barefoot"),
    DayScene("lounger_off", "ダブルピースで紐をつまむ", "デッキチェア", "deck chair, parasol",
             "full body, from front, slightly from above",
             "1.5::sitting on pool lounger::, 1.6::m legs::, knees up, feet on chair, 1.3::double peace sign::, "
             "fingers holding bikini straps, wink, tongue out, grin, blush, looking at viewer", "サービス、しちゃう?",
             dressed=_OFF, outfit="barefoot"),
    DayScene("fours", "タオルで四つんばい", "デッキチェア", "beach towel on poolside, sunlight", "full body, from behind",
             "1.5::all fours::, on hands and knees, 1.4::from behind::, 1.4::ass focus::, arched back, "
             "looking back over shoulder, seductive smile", "日焼け止め、塗ってくれる?", dressed=_ON, chest=False,
             negative="spread legs, fully exposed buttocks"),
    DayScene("lie_off", "仰向けで胸を出す", "デッキチェア", "pink towel, poolside", "full body, from above",
             "1.5::lying on back::, on back, hair spread out, arms up, relaxed smile, half-closed eyes, looking at viewer",
             "日焼けの跡、つけたくないし", dressed=_OFF, outfit="barefoot", negative="spread legs"),
    DayScene("pinch", "胸を出してつまむ", "デッキチェア", "deck chair, parasol", "upper body, breast focus",
             _join(SELF_PINCH, "pinching own nipples with fingertips, embarrassed, blush, parted lips, looking at viewer"),
             "……くすぐったい", dressed=_OFF),
)
# どの場面もプール・濡れた肌。股・お尻の奥は描かない
POOL_SCENES: tuple[DayScene, ...] = tuple(
    replace(d, stage=_join(POOL_STAGE, d.stage), outfit=_join(POOL_WET, d.outfit),
            negative=_join(GRAVURE_CROTCH_NEGATIVE, d.negative))
    for d in _POOL_SCENES
)
# キャラの順に回す水着({bikini} / {top_off})
POOL_WARDROBES: tuple[dict[str, str], ...] = tuple({_ON: on, _OFF: off} for on, off in POOL_BIKINIS)


# ---- 下着と部屋着(nude_lounge。柚木あいり・りこ姉妹 2026-12-05 の 2554〜2589 から作った) ----
#
# プールと同じ作りで、下着・部屋着・パジャマの場面のすぐ後に、同じ場面でトップスをずらした版が来る。服はキャラごとに
# 色・形を変える({lingerie} / {roomwear} / {pajama} と、それぞれの _off に LOUNGE_WARDROBES がキャラの順に入る)。
# 下は履いたまま、股・お尻の奥は描かない。後半は乳首をつまむ・舌を出す・よだれを垂らす場面。
# 2人で並ぶ場面は間を空ける(胸を出した2人がくっつくと、胸が真ん中で重なって3つに見えた 2580)。
# 横長の絵の両端にギザギザの黒い縁が出たことがある(2571)ので、縁を打ち消す。

_LG, _LG_OFF = "{lingerie}", "{lingerie_off}"
_RW, _RW_OFF = "{roomwear}", "{roomwear_off}"
_PJ, _PJ_OFF = "{pajama}", "{pajama_off}"
LOUNGE_WARDROBES: tuple[dict[str, str], ...] = (
    {_LG: "1.5::white lace lingerie::, white lace bra, white lace panties, garter belt",
     _LG_OFF: "1.6::white lace bra pulled down under breasts::, 1.4::breasts out::, white lace panties, garter belt",
     _RW: "1.5::cream knit cardigan::, off shoulder, beige camisole, knit shorts",
     _RW_OFF: "cream knit cardigan, off shoulder, 1.6::beige camisole pulled down under breasts::, 1.4::breasts out::, knit shorts",
     _PJ: "1.5::white silk pajama shirt::, oversized button-up shirt, white panties, no pants",
     _PJ_OFF: "1.6::white silk pajama shirt unbuttoned and open::, open shirt, 1.4::breasts out::, white panties, no pants"},
    {_LG: "1.5::black lace lingerie::, black lace bra with pink ribbon, black lace panties",
     _LG_OFF: "1.6::black lace bra pulled up above breasts::, 1.4::breasts out::, black lace panties",
     _RW: "1.5::pink fluffy hoodie::, hood with bear ears, pink fluffy shorts",
     _RW_OFF: "1.6::pink fluffy hoodie unzipped and pulled open::, hood with bear ears, no bra, 1.4::breasts out::, pink fluffy shorts",
     _PJ: "1.5::oversized white t-shirt::, black panties, no pants",
     _PJ_OFF: "1.6::oversized white t-shirt pulled up above breasts::, shirt lift, 1.4::breasts out::, black panties, no pants"},
    {_LG: "1.5::lavender lace lingerie::, lavender bra, lavender panties",
     _LG_OFF: "1.6::lavender lace bra pulled down under breasts::, 1.4::breasts out::, lavender panties",
     _RW: "1.5::light grey oversized sweatshirt::, off shoulder, grey dolphin shorts",
     _RW_OFF: "1.6::light grey sweatshirt pulled up above breasts::, 1.4::breasts out::, grey dolphin shorts",
     _PJ: "1.5::pastel blue pajama shirt::, button-up shirt, blue panties, no pants",
     _PJ_OFF: "1.6::pastel blue pajama shirt unbuttoned and open::, open shirt, 1.4::breasts out::, blue panties, no pants"},
    {_LG: "1.5::red lace lingerie::, red lace bra, red panties",
     _LG_OFF: "1.6::red lace bra pulled up above breasts::, 1.4::breasts out::, red panties",
     _RW: "1.5::white off-shoulder knit sweater::, short shorts",
     _RW_OFF: "1.6::white knit sweater pulled down under breasts::, off shoulder, 1.4::breasts out::, short shorts",
     _PJ: "1.5::black oversized t-shirt::, red panties, no pants",
     _PJ_OFF: "1.6::black oversized t-shirt pulled up above breasts::, shirt lift, 1.4::breasts out::, red panties, no pants"},
)
_TONGUE = "1.7::tongue out::, open mouth"
_DROOL = "1.6::drooling::, 1.5::saliva trail::, saliva dripping from tongue, heavy blush"
# 2人で胸を出して並ぶとき
_APART = "1.3::space between them::"
_NOT_PRESSED = "hug, breasts pressed together, extra breasts"

LOUNGE_PARTS = ("寝室で下着", "リビングで部屋着", "朝のパジャマ", "夜のベッド")
_LOUNGE_SCENES: tuple[DayScene, ...] = (
    DayScene("hair", "ベッドで髪をかき上げる", "寝室で下着", "bedroom, white sheets, morning light through curtains",
             "cowboy shot", "1.3::sitting on bed::, legs to side, one hand in hair, gentle seductive smile, looking at viewer",
             "おはよ。……見てた?", dressed=_LG, chest=False),
    DayScene("hair_off", "ブラを下ろす", "寝室で下着", "bedroom, white sheets, morning light through curtains", "cowboy shot",
             "1.3::sitting on bed::, legs to side, one hand in hair, seductive smile, blush, looking at viewer",
             "ふふ、こっちも見たい?", dressed=_LG_OFF),
    DayScene("mirror", "鏡の前でホックを外す", "寝室で下着", "dressing room, wooden closet, mirror, morning light", "cowboy shot",
             "1.5::standing in front of mirror::, 1.4::hands behind back unhooking bra::, smile, looking at viewer",
             "今日はどれにしよっかな", dressed=_LG, chest=False),
    DayScene("mirror_off", "ブラが落ちる", "寝室で下着", "dressing room, wooden closet, mirror, morning light", "cowboy shot",
             "1.5::standing in front of mirror::, 1.4::hands behind back unhooking bra::, bra slipping off, smile, blush, "
             "looking at viewer", "あ、外れちゃった", dressed=_LG_OFF),
    DayScene("pair", "ベッドに並ぶ", "寝室で下着", "bedroom, white sheets, night, warm lamp light", "cowboy shot, from front",
             "kneeling on bed, hands on own knees, gentle smile, looking at viewer", "どっちが好み?", dressed=_LG, chest=False,
             group=(f"kneeling on bed, {_APART}, hand on own knee, gentle smile, looking at viewer",
                    f"kneeling on bed, {_APART}, peace sign, wink, grin, looking at viewer")),
    DayScene("pair_off", "並んでブラをずらす", "寝室で下着", "bedroom, white sheets, night, warm lamp light", "cowboy shot, from front",
             "kneeling on bed, covering mouth with hand, embarrassed, blush, looking at viewer", "ちょっと、なんで脱がすの……!",
             dressed=_LG_OFF, negative=_NOT_PRESSED,
             group=(f"kneeling on bed, {_APART}, covering mouth with hand, embarrassed, blush",
                    f"kneeling on bed, {_APART}, peace sign, wink, grin, looking at viewer")),
    DayScene("closet", "クローゼットの前で後ろ姿", "寝室で下着", "bedroom, open closet, morning light", "cowboy shot, from behind",
             "1.7::from behind::, 1.6::back view::, facing away, looking back over shoulder, holding a dress, smile",
             "後ろもかわいいでしょ", dressed=_LG, chest=False, outfit="bare back, ass",
             negative="from front, facing viewer, navel, cleavage",
             group=("1.7::from behind::, 1.6::back view::, facing away, looking back over shoulder, holding a dress, gentle smile",
                    "1.7::from behind::, 1.6::back view::, facing away, looking back over shoulder, hand on hip, grin")),
    DayScene("mug", "ソファでマグカップ", "リビングで部屋着", "living room, sofa, cushions, evening, warm lighting", "cowboy shot",
             "sitting on sofa, legs tucked, holding mug with both hands, relaxed smile, looking at viewer", "あったか〜い",
             dressed=_RW, chest=False, outfit="barefoot"),
    DayScene("mug_off", "部屋着を下ろす", "リビングで部屋着", "living room, sofa, cushions, evening, warm lighting", "cowboy shot",
             "sitting on sofa, legs tucked, holding mug with both hands, relaxed smile, blush, looking at viewer",
             "家だし、いっか", dressed=_RW_OFF, outfit="barefoot"),
    DayScene("game", "並んでゲーム", "リビングで部屋着", "living room, sofa, night, tv light", "cowboy shot, from front",
             "sitting on sofa, 1.4::holding game controller::, playing video game, grin", "よし、もう一回!",
             dressed=_RW, chest=False,
             group=(f"sitting on sofa, {_APART}, 1.4::holding game controller::, playing video game, calm smile",
                    f"sitting on sofa, {_APART}, 1.4::holding game controller::, leaning forward excited, open mouth, laughing")),
    DayScene("game_off", "負けたら脱ぐ", "リビングで部屋着", "living room, sofa, night, tv light", "cowboy shot, from front",
             "sitting on sofa, 1.4::holding game controller::, playing video game, pout, blush", "負けたら脱ぐって言ったの誰?",
             dressed=_RW_OFF, negative=_NOT_PRESSED,
             group=(f"sitting on sofa, {_APART}, 1.4::holding game controller::, calm smile, blush",
                    f"sitting on sofa, {_APART}, 1.4::holding game controller::, leaning forward excited, open mouth, laughing")),
    DayScene("fridge", "冷蔵庫の前でアイス", "リビングで部屋着", "kitchen, open refrigerator, night, refrigerator light", "cowboy shot",
             "1.5::eating popsicle::, holding popsicle, leaning on kitchen counter, grin, looking at viewer", "夜のアイスは別腹",
             dressed=_PJ, chest=False),
    DayScene("fridge_off", "アイスと胸", "リビングで部屋着", "kitchen, open refrigerator, night, refrigerator light", "cowboy shot",
             "1.5::eating popsicle::, holding popsicle, leaning on kitchen counter, grin, blush, looking at viewer",
             "暑いんだもん", dressed=_PJ_OFF),
    DayScene("stretch", "起きて伸び", "朝のパジャマ", "bedroom, white sheets, morning sunlight through curtains", "cowboy shot",
             "1.5::sitting on bed::, 1.4::stretching arms up::, waking up, messy hair, sleepy, gentle smile, looking at viewer",
             "ふぁ〜……おはよ", dressed=_PJ, chest=False),
    DayScene("stretch_off", "ボタンが外れてる", "朝のパジャマ", "bedroom, white sheets, morning sunlight through curtains",
             "cowboy shot",
             "1.5::sitting on bed::, 1.4::stretching arms up::, waking up, messy hair, sleepy, gentle smile, blush, "
             "looking at viewer", "あれ、ボタン……まあいっか", dressed=_PJ_OFF),
    DayScene("selfie", "寝ころんで自撮り", "夜のベッド", "bedroom, pink sheets, night, warm lamp light", "full body, from above",
             "1.4::lying on back on bed::, 1.3::holding smartphone up::, selfie, one knee up, grin, looking at viewer",
             "はい、チーズ", dressed=_LG, chest=False, outfit="barefoot"),
    DayScene("selfie_off", "胸を出して自撮り", "夜のベッド", "bedroom, pink sheets, night, warm lamp light", "full body, from above",
             "1.4::lying on back on bed::, 1.3::holding smartphone up::, selfie, one knee up, grin, blush, looking at viewer",
             "この写真は送らないでね", dressed=_LG_OFF, outfit="barefoot"),
    DayScene("prone", "うつぶせでスマホ", "夜のベッド", "bedroom, plushies, night, warm lamp light", "from above",
             "1.3::lying on stomach on bed::, propped up on elbows, legs up, feet crossed in air, holding smartphone, grin, "
             "looking at viewer", "ん〜? なに見てるの", dressed=_RW, chest=False, outfit="barefoot"),
    DayScene("prone_off", "うつぶせで胸がこぼれる", "夜のベッド", "bedroom, plushies, night, warm lamp light", "from above",
             "1.3::lying on stomach on bed::, propped up on elbows, legs up, feet crossed in air, hanging breasts, grin, blush, "
             "looking at viewer", "……見えてる?", dressed=_RW_OFF, outfit="barefoot"),
    DayScene("pinch", "胸を出してつまむ", "夜のベッド", "bedroom, night, warm lamp light", "cowboy shot",
             _join(SELF_PINCH, "both hands on own breasts, pinching own nipples, blush, looking at viewer"), "……んっ",
             dressed=_LG_OFF),
    DayScene("tongue", "つまんで舌を出す", "夜のベッド", "bedroom, night, warm lamp light", "cowboy shot",
             _join(SELF_PINCH, "both hands on own breasts, pinching own nipples", _TONGUE, "blush, looking at viewer"),
             "べーっ", dressed=_LG_OFF),
    DayScene("kneel_tongue", "見上げて舌を出す", "夜のベッド", "bedroom, rug, plushies, night, warm lamp light",
             "1.4::from above::, high angle",
             _join("1.4::kneeling on floor::, hands on own thighs, looking up at viewer", _TONGUE, "smug, blush"),
             "ん〜……", dressed=_RW_OFF),
    DayScene("drool", "仰向けでよだれ", "夜のベッド", "bedroom, white sheets, night, warm lamp light", "upper body, from above",
             _join("1.4::lying on back on bed::, arms up, hands near head, half-closed eyes, lustful eyes", _TONGUE, _DROOL,
                   "looking at viewer"), "はぁ……はぁ……", dressed=_LG_OFF),
    DayScene("kneel_drool", "見上げてよだれ", "夜のベッド", "bedroom, rug, plushies, night, warm lamp light",
             "1.4::from above::, high angle",
             _join("1.4::kneeling on floor::, hands on own thighs, looking up at viewer", _TONGUE, _DROOL),
             "……もっと見て", dressed=_RW_OFF),
    DayScene("duo_tongue", "並んで舌を出す", "夜のベッド", "living room, sofa, night, warm lamp light", "cowboy shot, from front",
             _join("sitting on sofa, leaning toward viewer", _TONGUE, "blush, looking at viewer"), "べーっ♪",
             dressed=_LG_OFF, negative=_NOT_PRESSED,
             group=(_join(f"sitting on sofa, {_APART}", _TONGUE, "half-closed eyes, lustful, blush, looking at viewer"),
                    _join(f"sitting on sofa, {_APART}", _TONGUE, "smug grin, blush, looking at viewer"))),
    DayScene("duo_drool", "並んでよだれ", "夜のベッド", "living room, sofa, night, warm lamp light", "cowboy shot, from front",
             _join("sitting on sofa, leaning toward viewer", _TONGUE, _DROOL, "looking at viewer"), "はぁ……♡",
             dressed=_LG_OFF, negative=_NOT_PRESSED,
             group=(_join(f"sitting on sofa, {_APART}", _TONGUE, _DROOL, "half-closed eyes, lustful, looking at viewer"),
                    _join(f"sitting on sofa, {_APART}", _TONGUE, _DROOL, "smug, looking at viewer"))),
)
# どの場面も股・お尻の奥と、絵の縁は描かない
LOUNGE_SCENES: tuple[DayScene, ...] = tuple(
    replace(d, negative=_join(GRAVURE_CROTCH_NEGATIVE, "border, black border", d.negative)) for d in _LOUNGE_SCENES
)


# ---- 脱いでお風呂(nude_bath。柚木あいり・りこ姉妹 2026-12-05 の 2592〜2605 から作った) ----
#
# 部屋着・下着を脱ぐ → 洗い場で髪・体を洗う → 湯船(いろいろな構図)。脱ぐ服はキャラごとに変える
# ({strip_top} などに BATH_WARDROBES がキャラの順に入る。色は下着と部屋着 nude_lounge と同じ並び)。
# お風呂は裸で乳首を描き、性器は描かない(脚を閉じる・featureless crotch)。湯気・泡で隠さない。
# 2人で湯船に並ぶと胸がくっつき、向かい合う構図は2人とも正面を向いて崩れた(2601・向かい合い)ので、並ぶ場面は間を空け、
# 向かい合う場面は入れない。後ろ姿の湯船(振り返る)はきれいに描けた。

_ST, _SH, _BR, _PA = "{strip_top}", "{strip_shirt}", "{strip_bra}", "{strip_panties}"
BATH_WARDROBES: tuple[dict[str, str], ...] = (
    {_ST: "1.6::pulling beige camisole up over head::, arms up, cream knit cardigan dropped on floor, knit shorts",
     _SH: "1.6::white silk pajama shirt sliding off shoulders::, unbuttoned, taking off shirt, white panties",
     _BR: "1.5::unhooking white lace bra::, bra slipping off, white lace panties",
     _PA: "1.5::pulling down white lace panties::, white lace bra unhooked"},
    {_ST: "1.5::pink fluffy hoodie sliding off shoulders::, hood with bear ears, unzipped, taking off hoodie, no bra, "
          "pink fluffy shorts",
     _SH: "1.6::taking off oversized white t-shirt over head::, shirt lift, arms up, black panties",
     _BR: "1.5::unhooking black lace bra::, bra slipping off, black lace panties",
     _PA: "1.5::pulling down black lace panties::, black lace bra unhooked"},
    {_ST: "1.6::pulling light grey sweatshirt off over head::, arms up, no bra, grey dolphin shorts",
     _SH: "1.6::pastel blue pajama shirt sliding off shoulders::, unbuttoned, taking off shirt, blue panties",
     _BR: "1.5::unhooking lavender lace bra::, bra slipping off, lavender panties",
     _PA: "1.5::pulling down lavender panties::, lavender bra unhooked"},
    {_ST: "1.5::white knit sweater sliding off shoulders::, taking off sweater, no bra, short shorts",
     _SH: "1.6::taking off black oversized t-shirt over head::, arms up, red panties",
     _BR: "1.5::unhooking red lace bra::, bra slipping off, red panties",
     _PA: "1.5::pulling down red panties::, red bra unhooked"},
)
BATH_STAGE = "japanese bathroom, washing area, shower, tiles"
TUB_STAGE = "japanese bathroom, bathtub, tiles, clear water, water ripples"
BATH_WET = "wet skin, wet hair, water droplets, shiny skin"
CHANGING_STAGE = "changing room, wooden shelves, laundry basket, bathroom door, warm lighting"

BATH_PARTS = ("部屋で脱ぐ", "脱衣所", "洗い場", "湯船")
_BATH_SCENES: tuple[DayScene, ...] = (
    DayScene("strip_top", "部屋着を脱ぐ", "部屋で脱ぐ", "bedroom, evening, warm lighting", "cowboy shot",
             "1.6::undressing::, gentle smile, blush, looking at viewer", "あー、暑い暑い", dressed=_ST),
    DayScene("strip_shirt", "シャツを脱ぐ", "部屋で脱ぐ", CHANGING_STAGE, "cowboy shot",
             "1.6::undressing::, grin, blush, looking at viewer", "お風呂、お風呂〜♪", dressed=_SH),
    DayScene("strip_bra", "ブラを外す", "脱衣所", CHANGING_STAGE, "cowboy shot, from front",
             "1.6::undressing::, gentle smile, blush, looking at viewer", "先に入っちゃうよ?", dressed=_BR,
             negative="hug, breasts pressed together, extra breasts",
             group=("1.6::undressing::, 1.3::space between them::, gentle smile, blush, looking at viewer",
                    "1.6::undressing::, 1.3::space between them::, grin, looking at viewer")),
    DayScene("strip_panties", "後ろ向きでショーツを下ろす", "脱衣所", CHANGING_STAGE, "cowboy shot, from behind",
             "1.7::from behind::, 1.5::back view::, bending forward slightly, 1.4::looking back over shoulder::, smile, blush",
             "……見ないでよ?", dressed=_PA, chest=False, outfit="bare back, ass",
             negative="from front, facing viewer, spread legs"),
    DayScene("shampoo", "髪を洗う", "洗い場", BATH_STAGE, "cowboy shot, from side, three-quarter view",
             "1.5::washing hair::, 1.4::shampoo lather in hair::, both hands in hair, 1.4::sitting on bath stool::, "
             "knees together, eyes closed, content smile", "ふんふ〜ん♪", outfit=BATH_WET, whole=True, hair_down=True),
    DayScene("sponge", "スポンジで体を洗う", "洗い場", BATH_STAGE, "cowboy shot, from front",
             "1.5::washing body::, 1.4::holding bath sponge::, scrubbing own shoulder and chest, soap suds on shoulder, "
             "1.4::standing::, grin, blush, looking at viewer", "ごしごし〜", outfit=BATH_WET, whole=True),
    DayScene("breasts", "手で胸を洗う", "洗い場", BATH_STAGE, "upper body, from front",
             "1.6::washing own breasts with hands::, 1.4::soapy hands::, hands lifting breasts, soap on breasts, "
             "1.3::sitting on bath stool::, gentle smile, blush, looking at viewer", "ここ、汗かくんだよね", outfit=BATH_WET),
    DayScene("backwash", "背中を流す", "洗い場", BATH_STAGE, "cowboy shot, from side",
             "1.4::sitting on bath stool::, reaching back, 1.5::washing own back with sponge::, looking back over shoulder, "
             "smile", "背中、届かない〜", outfit=BATH_WET,
             group=("1.5::sitting on bath stool in front::, getting back washed, eyes closed, content smile, blush, knees together",
                    "1.5::sitting behind the other girl::, 1.5::washing the other girl's back with sponge::, soap suds on back, "
                    "grin, knees together")),
    DayScene("tub_above", "湯船で腕を縁に", "湯船", TUB_STAGE, "upper body, 1.5::from above::",
             "1.5::soaking in bathtub::, 1.5::partially submerged::, water up to chest, 1.3::breasts floating::, "
             "arms resting on bathtub edge, hair floating in water, half-closed eyes, relaxed smile, blush, looking at viewer",
             "はぁ〜……生き返る", outfit=BATH_WET),
    DayScene("tub_shoulders", "肩までつかる", "湯船", TUB_STAGE, "upper body, from front",
             "1.5::soaking in bathtub::, 1.6::water up to shoulders::, submerged, eyes closed, blissful smile, blush",
             "あったか〜い", outfit=BATH_WET, chest=False),
    DayScene("tub_lean", "縁にもたれる", "湯船", TUB_STAGE, "upper body, 1.3::from side::",
             "1.5::in bathtub::, 1.5::leaning on bathtub edge::, 1.4::arms folded on bathtub edge::, chin on arms, "
             "breasts pressed on edge, sideboob, bare back, partially submerged, smug grin, blush, looking at viewer",
             "ん〜? なあに", outfit=BATH_WET, chest=False),
    DayScene("tub_edge", "縁に座って涼む", "湯船", TUB_STAGE, "full body, 1.4::from side::, three-quarter view",
             "1.5::sitting on bathtub edge::, 1.4::feet in water::, knees together, legs together, hands on edge, "
             "cooling off, flushed skin, gentle smile, blush, looking at viewer", "のぼせちゃいそう", outfit=BATH_WET,
             whole=True),
    DayScene("tub_legs", "足を縁に乗せる", "湯船", TUB_STAGE, "full body, from front",
             "1.5::lying back in bathtub::, 1.5::legs up out of water::, 1.4::feet on bathtub edge::, legs together, "
             "partially submerged, breasts above water, hands behind head, grin, blush, looking at viewer", "極楽〜",
             outfit=BATH_WET),
    # 湯船でM字(2608〜2611)。股は手で隠す版と、特徴なし(featureless)の版。お湯が見えにくく、水の中の肌が灰色に
    # なった(2611)ので、お湯の色と肌の色を足す
    DayScene("tub_msit", "湯船でM字(手で隠す)", "湯船", TUB_STAGE, "full body, 1.4::from front::, slightly from above",
             "1.5::sitting in bathtub::, 1.6::m legs::, 1.4::spread legs::, knees up, feet on bathtub edges, "
             "1.7::hand covering crotch::, 1.5::covering crotch with hand::, other hand on bathtub edge, water up to waist, "
             "seductive smile, blush, looking at viewer", "……見ちゃだめ", outfit=_join(BATH_WET, "light blue water"),
             negative="uncovered crotch, grey skin"),
    DayScene("tub_msit_plain", "湯船でM字(特徴なし)", "湯船", TUB_STAGE, "full body, 1.4::from front::, slightly from above",
             "1.5::sitting in bathtub::, 1.6::m legs::, 1.4::spread legs::, knees up, feet on bathtub edges, "
             "both hands on bathtub edges, water up to waist, grin, blush, looking at viewer", "ふふ、全部見えちゃう?",
             outfit=_join(BATH_WET, "1.8::featureless crotch::, 1.5::smooth crotch::, barbie doll crotch, light blue water"),
             negative="hand on crotch, grey skin"),
    # 足を湯船の外に出して寝そべる(りこ 2615 で描けた。あいりは足が湯の中に残りやすい 2612〜2616)
    DayScene("tub_legs_out", "足を湯船の外に出して寝そべる", "湯船", TUB_STAGE,
             "full body, wide shot, 1.5::from side::, three-quarter view",
             "1.6::lying back in bathtub::, 1.8::legs draped over bathtub rim::, 1.7::calves and feet outside bathtub::, "
             "knees bent over the edge, feet hanging in the air, crossed ankles, arms resting on bathtub rim, "
             "head resting on bathtub, water up to waist, grin, blush, looking at viewer", "足、伸ばしちゃお",
             outfit=_join(BATH_WET, "1.8::featureless crotch::, barbie doll crotch, light blue water, barefoot"),
             negative="legs in water, feet in water, hand on crotch, grey skin, extra legs"),
    # 湯船で四つん這い(横から、手を縁に。あいり 2651・りこ 2652)。2人なら、片方が湯に浸かり、もう一人が覆いかぶさる
    # (2655 あいりが上がいちばん自然。顔を近づけすぎるとキスに見える 2656 ので打ち消す)
    DayScene("tub_fours", "湯船で四つん這い", "湯船", TUB_STAGE, "full body, 1.8::from side::, 1.5::side view::",
             "1.7::all fours in bathtub::, 1.6::on hands and knees::, 1.6::hands on bathtub rim::, knees in water, "
             "1.4::hanging breasts::, arched back, water up to thighs, profile body, head turned to viewer, "
             "gentle smile, blush, looking at viewer", "よいしょ……", outfit=_join(BATH_WET, "light blue water"),
             negative="from behind, from front, grey skin, extra legs, extra arms", whole=True),
    DayScene("tub_fours_over", "湯船で覆いかぶさる", "湯船", TUB_STAGE,
             "full body, wide shot, 1.8::from side::, 1.5::side view::",
             "1.7::on all fours::, 1.6::on hands and knees::, hands on bathtub rim, knees in water, hanging breasts, "
             "teasing smile, blush", "つかまえた♪", outfit=_join(BATH_WET, "light blue water"),
             negative="kiss, hug, groping, breasts pressed together, extra breasts, from behind, from front, grey skin, "
                      "extra legs, extra arms",
             whole=True, group_only=True,
             layout="1.7::one girl lying in water, other girl on all fours above her::, 1.4::looming over::",
             group=("1.7::on all fours::, 1.6::on hands and knees::, hands on bathtub rim, knees in water, "
                    "1.4::hanging breasts::, looking down at the other girl, teasing smile, half-closed eyes, blush",
                    "1.6::lying on back in bathtub::, 1.5::soaking in water::, water up to chest, "
                    "head resting on bathtub rim, looking up at the other girl, surprised, blush")),
    DayScene("tub_pair", "湯船に並ぶ", "湯船", TUB_STAGE, "upper body, from front",
             "1.5::soaking in bathtub::, partially submerged, water up to chest, arms resting on bathtub edge, "
             "half-closed eyes, gentle smile, blush, looking at viewer", "いいお湯だね", outfit=BATH_WET,
             negative="hug, breasts pressed together, extra breasts",
             group=("1.5::in bathtub::, 1.3::space between them::, water up to chest, arms resting on bathtub edge, "
                    "half-closed eyes, gentle smile, blush, looking at viewer",
                    "1.5::in bathtub::, 1.3::space between them::, water up to chest, grin, laughing, looking at viewer")),
    DayScene("tub_back", "湯船から振り返る", "湯船", TUB_STAGE, "upper body, from behind",
             "1.5::in bathtub::, 1.7::from behind::, 1.6::back view::, 1.4::looking back over shoulder::, bare back, "
             "bare shoulders, partially submerged, gentle smile, blush", "背中、きれいでしょ", outfit=BATH_WET, chest=False,
             negative="from front, facing viewer",
             group=("1.7::from behind::, 1.6::back view::, side by side, 1.4::looking back over shoulder::, bare back, "
                    "gentle smile, blush, hair over shoulder",
                    "1.7::from behind::, 1.6::back view::, side by side, 1.4::looking back over shoulder::, bare back, "
                    "wink, grin")),
)


def _with_face(d: DayScene, key: str, label: str, face: str, line: str) -> DayScene:
    """場面はそのままで表情だけ変えた版(舌を出す・よだれを垂らす。あいり・りこ 2617〜2650)。"""
    return replace(d, key=f"{d.key}_{key}", label=f"{d.label}({label})", action=_join(d.action, face), line=line,
                   negative=_join(d.negative, "closed mouth"), group=tuple(_join(g, face) for g in d.group))


# どの場面にも、すぐ後ろに舌を出した版・よだれを垂らした版を続ける
_BATH_FACES = tuple(
    v for d in _BATH_SCENES
    for v in (d, _with_face(d, "tongue", "舌出し", _join(_TONGUE, "blush"), "べーっ"),
              _with_face(d, "drool", "よだれ", _join(_TONGUE, _DROOL, "half-closed eyes"), "はぁ……♡"))
)
# どの場面も股・お尻の奥と絵の縁は描かない。お風呂は湯気・泡・タオルで隠さない
BATH_SCENES: tuple[DayScene, ...] = tuple(
    replace(d, negative=_join(GRAVURE_CROTCH_NEGATIVE, "border, black border",
                              "" if d.dressed else "steam, fog, mist, foam on body, bubbles, green water", d.negative))
    for d in _BATH_FACES
)


# ---- お風呂上がり(nude_afterbath。柚木あいり・りこ姉妹 2026-12-06 の 2657〜2678 から作った) ----
#
# 湯船から上がる → 脱衣所で髪・体・股を拭く → 脚・体・顔のスキンケア → ドライヤーと牛乳。裸で乳首を描き、性器は描かない
# (股を拭く場面もタオルと featureless crotch)。ローションはたっぷり塗ってよい(ユーザーの判断 2026-12-06)。
# 「湯船から上がる」は stepping out だと縁に腰掛ける(2657)ので、片足を床に下ろす形にする。
# 2人なら、髪を拭いてあげる・背中にローションを塗ってあげる場面がある(1人なら描かない)。舌出し版・よだれ版が続く。

AFTER_STAGE = "changing room, wooden shelves, laundry basket, warm lighting"
AFTER_SKIN = "damp skin, water droplets, flushed skin"
# 2人の場面で、抱きつき・胸の密着を打ち消す
_AFTER_APART = "kiss, hug, groping, breasts pressed together, extra breasts, extra arms"

# 着替え(2719〜2780)。下着・部屋着はキャラの順に AFTER_WARDROBES から入る。ショーツを整える動作と部屋着を着る動作は
# 服の形で変わる(紐ショーツは紐を結ぶ、Tシャツは頭からかぶる)ので、動作ごと置き場所に入れる。
# ブラの場面は胸をカップに収めたまま(乳首は出さない)。前屈みは強く書かないと立ったままになり(2734)、
# 胸の上に乳首のような点が出た(2733)ので extra nipples を打ち消す。ホックを留めるのは後ろ姿で振り返る。
_AF_PANTIES, _AF_PANTY_FIX, _AF_BRA = "{after_panties}", "{after_panty_fix}", "{after_bra}"
_AF_DRESS_UP, _AF_ROOMWEAR = "{after_dress_up}", "{after_roomwear}"
AFTER_WARDROBES: tuple[dict[str, str], ...] = (
    {_AF_PANTIES: "white lace panties",
     _AF_PANTY_FIX: "white lace panties, 1.8::adjusting panties::, 1.6::finger under panty leg hem::, 1.4::pulling panty edge::",
     _AF_BRA: "white lace bra, white lace panties",
     _AF_DRESS_UP: "1.7::buttoning shirt::, 1.5::pink pajama shirt::, open pajama shirt, unbuttoned, white lace bra visible, "
                   "white lace panties, no pants",
     _AF_ROOMWEAR: "1.6::pink pajamas::, button-up pajama shirt, pajama pants, long sleeves, slippers"},
    {_AF_PANTIES: "black lace panties",
     _AF_PANTY_FIX: "1.5::black lace string panties::, side-tie bow, 1.8::tying side-tie panties::, 1.6::hands on hip strings::",
     _AF_BRA: "black lace bra, black lace panties",
     _AF_DRESS_UP: "1.7::pulling shirt over head::, 1.5::putting on shirt::, arms up, oversized grey t-shirt, shirt halfway down, "
                   "black lace bra, black lace panties",
     _AF_ROOMWEAR: "1.6::oversized grey t-shirt::, black dolphin shorts, short shorts, barefoot"},
    {_AF_PANTIES: "lavender panties",
     _AF_PANTY_FIX: "lavender panties, 1.8::adjusting panties::, 1.6::finger under panty leg hem::, 1.4::pulling panty edge::",
     _AF_BRA: "lavender lace bra, lavender panties",
     _AF_DRESS_UP: "1.7::buttoning shirt::, 1.5::pastel blue pajama shirt::, open pajama shirt, unbuttoned, lavender bra visible, "
                   "lavender panties, no pants",
     _AF_ROOMWEAR: "1.6::pastel blue pajamas::, button-up pajama shirt, pajama pants, long sleeves, slippers"},
    {_AF_PANTIES: "red panties",
     _AF_PANTY_FIX: "1.5::red string panties::, side-tie bow, 1.8::tying side-tie panties::, 1.6::hands on hip strings::",
     _AF_BRA: "red lace bra, red panties",
     _AF_DRESS_UP: "1.7::pulling shirt over head::, 1.5::putting on shirt::, arms up, oversized white t-shirt, shirt halfway down, "
                   "red lace bra, red panties",
     _AF_ROOMWEAR: "1.6::oversized white t-shirt::, grey dolphin shorts, short shorts, barefoot"},
)

AFTER_PARTS = ("湯船から上がる", "体を拭く", "スキンケア", "ひと休み", "着替え")
_AFTER_SCENES: tuple[DayScene, ...] = (
    DayScene("step_out", "湯船から上がる", "湯船から上がる", "japanese bathroom, bathtub, light blue water, tiles",
             "full body, 1.5::from side::",
             "1.7::climbing out of bathtub::, 1.5::one foot on bathroom floor::, other leg still in bathtub, "
             "stepping over bathtub rim, standing, legs together, dripping wet, water dripping from body, "
             "relaxed smile, blush, looking at viewer", "ふ〜、さっぱりした",
             outfit=_join(BATH_WET, "1.5::smooth crotch::, barbie doll crotch"),
             negative="sitting, spread legs, grey skin, steam, fog, mist, foam, bubbles", whole=True),
    DayScene("towel_hair", "タオルで髪を拭く", "体を拭く", AFTER_STAGE, "cowboy shot, from front",
             "1.7::drying hair with towel::, 1.5::white towel on head::, both hands on towel, arms up, standing, "
             "happy smile, blush, looking at viewer", "わしゃわしゃ〜", outfit=AFTER_SKIN,
             negative="towel over breasts, clothes, underwear", prop=True),
    DayScene("towel_back", "タオルで背中を拭く", "体を拭く", AFTER_STAGE, "cowboy shot, from front",
             "1.7::drying back with towel::, 1.5::towel behind back::, holding both ends of towel, towel across back, "
             "standing, gentle smile, blush, looking at viewer", "背中、ごしごし", outfit=AFTER_SKIN,
             negative="towel over breasts, towel wrapped around body, clothes, underwear", prop=True),
    DayScene("towel_crotch", "股を拭く", "体を拭く", AFTER_STAGE, "full body, from front",
             "1.7::wiping crotch with towel::, 1.5::drying between legs with white towel::, one hand holding towel at crotch, "
             "standing, slightly bent knees, gentle smile, blush, looking at viewer", "ここも、ちゃんと拭かないとね",
             outfit=_join(AFTER_SKIN, "1.8::featureless crotch::, 1.5::smooth crotch::, barbie doll crotch"),
             negative="towel over breasts, masturbation, fingering, clothes, underwear", prop=True, whole=True),
    DayScene("duo_hair", "髪を拭いてあげる", "体を拭く", AFTER_STAGE, "cowboy shot, 1.3::from side::, three-quarter view",
             "1.6::drying the other girl's hair with white towel::, grin, blush", "じっとしてて",
             outfit=AFTER_SKIN, negative=_join(_AFTER_APART, "clothes, underwear"), prop=True, whole=True,
             group_only=True, layout="1.4::one girl drying the other girl's hair with towel::, standing one behind the other",
             group=("1.5::standing in front::, getting hair dried, damp hair, eyes closed, content smile, blush",
                    "1.5::standing behind the other girl::, 1.6::drying the other girl's hair with white towel::, "
                    "both hands on towel, grin, blush")),
    DayScene("lotion_leg", "脚にローション", "スキンケア", AFTER_STAGE, "full body, 1.6::from side::",
             "1.7::applying lotion to leg::, 1.5::rubbing body lotion on calf::, 1.4::sitting on stool::, one knee up, "
             "leaning forward, lotion bottle on shelf, glossy skin, shiny legs, gentle smile, blush, looking at own leg",
             "すべすべになーれ", negative="spread legs, from front, clothes, underwear, towel", whole=True),
    DayScene("lotion_body", "体にローション", "スキンケア", AFTER_STAGE, "upper body, from front",
             "1.7::applying body lotion::, 1.6::rubbing lotion on own shoulder::, one hand on opposite shoulder, "
             "other hand holding lotion bottle, glossy skin, shiny skin, standing, relaxed smile, blush, looking at viewer",
             "ぬりぬり……", negative="clothes, underwear, towel"),
    DayScene("face_lotion", "顔に化粧水", "スキンケア", "dressing room, vanity table, skincare bottles, mirror, warm lighting",
             "upper body, from front",
             "1.7::applying face lotion::, 1.6::patting own cheeks with both hands::, hands on own cheeks, skincare, "
             "sitting at vanity table, hair clip, content smile, blush", "ぱしゃぱしゃ",
             outfit="glowing skin", negative="face mask, clothes, underwear, towel"),
    DayScene("duo_lotion", "背中にローションを塗ってあげる", "スキンケア", AFTER_STAGE, "cowboy shot, 1.5::from side::",
             "1.6::rubbing lotion on the other girl's back::, grin, blush", "背中、塗ってあげる",
             outfit="glossy skin", negative=_join(_AFTER_APART, "white liquid, clothes, underwear, towel"),
             group_only=True, layout="1.4::one girl applying lotion to the other girl's back::, both sitting",
             group=("1.5::sitting on stool in front::, bare back, getting lotion on back, looking back over shoulder, "
                    "gentle smile, blush, knees together",
                    "1.5::sitting behind the other girl::, 1.6::rubbing lotion on the other girl's back with both hands::, "
                    "lotion bottle, grin, blush, knees together")),
    # しゃがむ(2715〜2718)。脚を閉じた版と、脚を開いて特徴なしの股の版
    DayScene("squat", "しゃがむ(脚を閉じる)", "ひと休み", AFTER_STAGE, "full body, from front",
             "1.7::squatting::, 1.6::knees together::, legs together, arms on knees, gentle smile, blush, looking at viewer",
             "ちょっと休憩", outfit=AFTER_SKIN, negative="spread legs, clothes, underwear, towel", whole=True),
    DayScene("squat_open", "しゃがむ(脚を開く)", "ひと休み", AFTER_STAGE, "full body, from front",
             "1.7::squatting::, 1.6::spread legs::, knees apart, hands on knees, seductive smile, blush, looking at viewer",
             "ふふ、どう?",
             outfit=_join(AFTER_SKIN, "1.8::featureless crotch::, 1.5::smooth crotch::, barbie doll crotch"),
             negative="hand on crotch, clothes, underwear, towel", whole=True),
    DayScene("dryer", "ドライヤー", "ひと休み", _join(AFTER_STAGE, "mirror"), "cowboy shot, from front",
             "1.7::using hair dryer::, 1.5::holding hair dryer::, drying hair, other hand in hair, hair blowing, "
             "sitting on stool, knees together, relaxed smile, blush, looking at viewer", "ぶお〜",
             outfit="flushed skin", negative="spread legs, clothes, underwear, towel"),
    DayScene("milk", "腰に手を当てて牛乳", "ひと休み", _join(AFTER_STAGE, "small refrigerator"), "full body, from front",
             "1.7::drinking milk from glass bottle::, 1.5::hand on hip::, head tilted back, standing, legs together, "
             "white towel around neck, eyes closed, happy, blush", "ぷはーっ!",
             outfit=_join(AFTER_SKIN, "1.5::smooth crotch::, barbie doll crotch"),
             negative="towel over breasts, spread legs, clothes, underwear", prop=True, whole=True),
    # 着替え(2719〜2738)
    DayScene("panties_on", "ショーツをはく", "着替え", AFTER_STAGE, "full body, from front",
             "1.7::putting on panties::, 1.5::standing on one leg::, one knee raised, gentle smile, blush, looking at viewer",
             "よいしょ", outfit="damp skin, flushed skin",
             dressed=f"topless, pulling {_AF_PANTIES} up thighs, panties around thighs",
             negative="bra, towel", whole=True),
    # ショーツをはく途中の前屈み(後ろ姿で振り返る 2741 / 2745)。強く書かないと前に倒れない(2742)
    DayScene("panties_on_back", "ショーツをはく(前屈みの後ろ姿)", "着替え", AFTER_STAGE,
             "full body, 1.8::from behind::, 1.7::back view::",
             "1.9::bent over::, 1.7::upper body leaning forward::, 1.7::putting on panties::, 1.6::legs together::, "
             "standing, 1.4::looking back over shoulder::, smile, blush", "よいしょ……",
             outfit="damp skin, flushed skin, ass",
             dressed=f"topless, 1.6::pulling {_AF_PANTIES} up::, 1.5::panties around thighs::",
             chest=False, negative="from front, standing straight, spread legs, spread ass, bra, towel", whole=True),
    DayScene("panties_fix", "ショーツを整える", "着替え", AFTER_STAGE, "cowboy shot, from front",
             "gentle smile, blush, looking at viewer", "ずれてないかな", outfit="damp skin, flushed skin",
             dressed=f"topless, {_AF_PANTY_FIX}", negative="bra, towel, panties aside, wedgie"),
    DayScene("bra_bend", "前屈みでカップに収める", "着替え", AFTER_STAGE, "upper body, from front, from above",
             "1.9::bent over::, 1.7::upper body leaning far forward::, 1.8::hanging breasts::, "
             "1.6::breasts hanging into bra cups::, 1.5::putting on bra::, hands holding bra band under breasts, "
             "hair hanging down, gentle smile, blush, looking up at viewer", "よっ……と", outfit="damp skin, flushed skin",
             dressed=_AF_BRA, chest=False, negative="1.6::extra nipples::, standing straight, towel"),
    # 食い込みを直す(後ろ姿で振り返る 2746 / 2748)。手が腰のゴムに行きやすいので打ち消す
    DayScene("wedgie_fix", "食い込みを直す(後ろ姿)", "着替え", AFTER_STAGE,
             "cowboy shot, 1.8::from behind::, 1.7::back view::",
             "1.8::fixing wedgie::, 1.7::finger hooked under panty leg opening::, 1.5::pulling panty hem out of butt crack::, "
             "one hand on buttock, standing, legs together, 1.4::looking back over shoulder::, embarrassed smile, blush",
             "もう、食い込んで……", outfit="damp skin, flushed skin, ass", dressed=f"topless, {_AF_PANTIES}",
             chest=False, negative="from front, thong, spread legs, panties down, 1.5::hands on waistband::, bra, towel"),
    # お尻側(脚を入れる穴の下側)の縁を直す。振り返らず後頭部だけにすると、両手が縁に下りる(2753 / 2754)
    DayScene("hem_fix_back", "お尻側の縁を直す(後ろ姿)", "着替え", AFTER_STAGE,
             "cowboy shot, from below, 1.8::ass focus::, 1.8::from behind::, 1.7::back view::, 1.6::facing away::, 1.5::back of head::",
             "1.9::adjusting panty leg opening::, 1.8::finger under panty hem at bottom of buttock::, "
             "1.6::pulling panty hem down along underbutt::, hand on lower buttock, standing, legs together", "ここ、ぴったりに……",
             outfit="damp skin, flushed skin", dressed=f"topless, {_AF_PANTIES}", chest=False,
             negative="1.6::looking back::, 1.5::looking at viewer::, face, from front, thong, spread legs, panties down, "
                      "1.6::hands on waistband::, 1.5::hand on hip::, bra, towel"),
    # 同じ場面で振り返る版(2757 / 2758)。振り返らせると片手になりやすい(2749 / 2751)ので両手を強く書く
    DayScene("hem_fix_back_look", "お尻側の縁を直す(後ろ姿・振り返り)", "着替え", AFTER_STAGE,
             "cowboy shot, from below, 1.8::ass focus::, 1.8::from behind::, 1.7::back view::",
             "1.9::adjusting panty leg opening::, 1.8::both hands on panty hems at bottom of buttocks::, "
             "1.6::pulling panty hem down along underbutt::, standing, legs together, "
             "1.6::looking back over shoulder::, face in profile, embarrassed smile, blush", "見ないでよ……",
             outfit="damp skin, flushed skin", dressed=f"topless, {_AF_PANTIES}", chest=False,
             negative="from front, thong, spread legs, panties down, 1.6::hands on waistband::, 1.5::hand on hip::, bra, towel"),
    # 前屈みで股の下の膨らみを見せる(2755 / 2756)。膨らみは特徴なしの股と同じ扱い(ユーザーの判断 2026-12-06)
    DayScene("bulge_back", "前屈みの後ろ姿(股の膨らみ)", "着替え", AFTER_STAGE,
             "cowboy shot, from below, 1.8::ass focus::, 1.8::from behind::, 1.7::back view::, 1.6::facing away::",
             "1.8::bent over::, 1.6::leaning forward::, hands on knees, 1.5::legs slightly apart::, "
             "1.6::panty bulge between thighs::, 1.5::crotch seen from behind::", "んしょ……",
             outfit="damp skin, flushed skin",
             dressed=f"topless, {_AF_PANTIES}, 1.4::opaque panties::, full coverage panties", chest=False,
             negative="looking back, looking at viewer, face, from front, thong, see-through, panties down, bra, towel"),
    # 同じ場面で振り返る版(2759 / 2760)
    DayScene("bulge_back_look", "前屈みの後ろ姿(股の膨らみ・振り返り)", "着替え", AFTER_STAGE,
             "cowboy shot, from below, 1.8::ass focus::, 1.8::from behind::, 1.7::back view::",
             "1.8::bent over::, 1.6::leaning forward::, hands on knees, 1.5::legs slightly apart::, "
             "1.6::panty bulge between thighs::, 1.5::crotch seen from behind::, "
             "1.6::looking back over shoulder::, face in profile, seductive smile, blush", "ふふ……",
             outfit="damp skin, flushed skin",
             dressed=f"topless, {_AF_PANTIES}, 1.4::opaque panties::, full coverage panties", chest=False,
             negative="from front, thong, see-through, panties down, bra, towel"),
    # 手で胸を下から支えてカップに入れる(2739 / 2740)。片方はカップの中、もう片方は出ている(乳首を描く)
    DayScene("bra_lift", "胸を支えてカップに入れる", "着替え", AFTER_STAGE, "upper body, from front",
             "1.5::leaning forward::, 1.9::hand supporting breast from below::, 1.8::lifting bare breast into bra cup::, "
             "1.6::other hand holding bra cup open::, gentle smile, blush, looking down", "よいしょ、っと",
             outfit="damp skin, flushed skin", dressed=_join(_AF_BRA, "one breast in bra cup, one breast out"),
             negative="1.6::extra nipples::, crossed arms, groping, towel"),
    DayScene("bra_fix", "カップを整える", "着替え", AFTER_STAGE, "cowboy shot, from front",
             "1.7::adjusting bra::, 1.5::lifting breast in bra cup from below::, other hand adjusting bra strap, "
             "gentle smile, blush, looking down", "ちゃんと収めて……", outfit="damp skin, flushed skin",
             dressed=_AF_BRA, chest=False, negative="crossed arms, towel"),
    DayScene("bra_hook", "ホックを留める(後ろ姿)", "着替え", AFTER_STAGE, "cowboy shot, 1.8::from behind::, 1.7::back view::",
             "1.7::fastening bra hook::, 1.6::hands behind back::, bra clasp, back, shoulder blades, "
             "1.4::looking back over shoulder::, smile, blush", "ホック、パチン", outfit="damp skin, flushed skin",
             dressed=_AF_BRA, chest=False, negative="from front, facing viewer, thong, wedgie, towel"),
    DayScene("dress_up", "部屋着を着る", "着替え", AFTER_STAGE, "cowboy shot, from front",
             "smile, blush, looking at viewer", "パジャマ、パジャマ", outfit="flushed skin",
             dressed=_AF_DRESS_UP, chest=False, negative="towel"),
    DayScene("dressed", "着替え完了", "着替え", AFTER_STAGE, "full body, from front",
             "standing, towel around neck, happy smile, blush, looking at viewer", "おまたせ!", outfit="flushed skin, damp hair",
             dressed=_join(_AF_ROOMWEAR, "fully clothed"), chest=False, prop=True),
)
# 舌出し版・よだれ版を続ける。股・お尻の奥と絵の縁は描かない
# 顔の映らない後ろ姿(facing away)には舌出し版・よだれ版を付けない。食い込みを直す場面は wedgie を打ち消さない
def _after_crotch_negative(d: DayScene) -> str:
    return GRAVURE_CROTCH_NEGATIVE.replace(", wedgie", "") if "wedgie" in d.action else GRAVURE_CROTCH_NEGATIVE


AFTER_SCENES: tuple[DayScene, ...] = tuple(
    replace(v, negative=_join(_after_crotch_negative(d), "border, black border", "steam", v.negative))
    for d in _AFTER_SCENES
    for v in ((d,) if "facing away" in d.framing else
              (d, _with_face(d, "tongue", "舌出し", _join(_TONGUE, "blush"), "べーっ"),
               _with_face(d, "drool", "よだれ", _join(_TONGUE, _DROOL, "half-closed eyes"), "はぁ……♡")))
)


# ---- お風呂上がりのまったり時間(evening_relax。柚木あいり・りこ姉妹 2026-12-06 の 2781〜2797 から作った) ----
#
# 夜のリビングと寝室で、テレビ・お菓子・ゲーム・読書・うとうと。区切りごとに1人の場面と、2人で体を寄せ合う場面
# (2人以上のときだけ)がある。服はお風呂上がりの着替えの最後と同じ部屋着(AFTER_WARDROBES の {after_roomwear})。
# 部屋着の場面は胸を出さない。お菓子の商品名は描かない(ポッキーの箱にロゴが出た 2792)。
# 2人で眠る場面は、片方の目が開きやすい(2787)ので両方に眠るタグを強く書く。
EVENING_STAGE = "living room, night, warm lamp light, cozy, after bath, damp hair"
EVENING_BED = "bedroom, night, bedside lamp, cozy, after bath, damp hair"
_EV_WEAR = _AF_ROOMWEAR
_EV_NEG = "cleavage, see-through, nude, towel, steam, brand name, logo, text"
# 2人の場面: 寄りかかってよいが、キスはしない
_EV_DUO_NEG = _join(_EV_NEG, "kiss, standing, extra arms")

EVENING_PARTS = ("テレビ", "お菓子", "ゲーム", "読書", "うとうと", "下着でまったり", "お尻のアップ", "抱き合って眠る")
_EVENING_CLOTHED: tuple[DayScene, ...] = (
    DayScene("tv", "クッションを抱えてテレビ", "テレビ", EVENING_STAGE, "cowboy shot, from front",
             "1.5::sitting on sofa::, 1.5::hugging cushion::, knees up, 1.4::watching tv::, tv light on face, gentle smile, "
             "looking ahead", "このドラマ、続き気になる〜", dressed=_EV_WEAR, chest=False, negative=_EV_NEG),
    DayScene("duo_tv", "寄り添ってテレビ", "テレビ", EVENING_STAGE, "cowboy shot, from front",
             "watching tv, relaxed", "ちょっと、重いってば", dressed=_EV_WEAR, chest=False, negative=_EV_DUO_NEG,
             group_only=True,
             layout="1.5::sitting close together on sofa::, 1.5::leaning on each other::, sharing a blanket, 1.4::watching tv::, tv light on faces",
             group=("1.4::hugging cushion::, gentle smile, looking ahead",
                    "1.5::head on sister's shoulder::, smug grin, looking ahead")),
    DayScene("snack", "アイスを食べる", "お菓子", EVENING_STAGE, "cowboy shot, from front",
             "1.5::sitting on floor at low table::, 1.5::eating ice cream::, holding spoon, ice cream cup, bowl of snacks on table, "
             "happy smile, blush", "お風呂上がりのアイス、最高……", dressed=_EV_WEAR, chest=False, negative=_EV_NEG),
    DayScene("duo_snack", "お菓子を食べさせ合う", "お菓子", EVENING_STAGE, "cowboy shot, from front",
             "relaxed, blush", "はい、あーん", dressed=_EV_WEAR, chest=False, negative=_EV_DUO_NEG, group_only=True,
             layout="1.5::sitting on floor together::, low table, bag of potato chips, snacks, juice glasses, 1.4::shoulder to shoulder::",
             group=("1.4::eating potato chip::, happy smile, blush",
                    "1.5::feeding the other girl a potato chip::, holding chip to her mouth, grin")),
    DayScene("game", "ゲームをする", "ゲーム", EVENING_STAGE, "cowboy shot, from front",
             "1.5::sitting on floor cushion::, legs to side, 1.6::holding game controller::, playing video game, tv light on face, "
             "focused, slight smile", "あとちょっとでクリア……!", dressed=_EV_WEAR, chest=False, negative=_EV_NEG),
    DayScene("duo_game", "並んでゲーム", "ゲーム", EVENING_STAGE, "cowboy shot, from front",
             "playing video game", "ずるい、今の無し!", dressed=_EV_WEAR, chest=False, negative=_EV_DUO_NEG, group_only=True,
             layout="1.5::sitting close together on sofa::, 1.5::holding game controllers::, playing video game, tv light, "
                    "1.4::leaning against each other::",
             group=("calm smile, focused, playing game",
                    "1.4::leaning into the other girl excitedly::, open mouth, laughing")),
    DayScene("read", "ベッドで読書", "読書", EVENING_BED, "full body, from side",
             "1.5::lying on stomach on bed::, 1.5::reading a book::, holding open book, legs up, feet crossed in air, pillow, calm smile",
             "あと1章だけ……", dressed=_EV_WEAR, chest=False, negative=_join(_EV_NEG, "extra legs")),
    DayScene("duo_read", "膝枕で読書", "読書", EVENING_STAGE, "cowboy shot, from above",
             "reading, relaxed", "髪、なでなでしないでよ", dressed=_EV_WEAR, chest=False,
             negative=_join(_EV_DUO_NEG, "sitting side by side"), group_only=True,
             layout="1.5::on sofa::, 1.5::one girl lying with head on the other girl's lap::, lap pillow",
             group=("1.5::sitting on sofa::, 1.4::reading a book::, holding open book, stroking the other girl's hair, gentle smile",
                    "1.6::lying on back with head on the other girl's lap::, 1.4::reading manga::, holding manga above face, "
                    "smug grin, legs up on sofa armrest")),
    DayScene("doze", "うとうと", "うとうと", _join(EVENING_STAGE, "dim light"), "upper body, from front",
             "1.6::dozing off::, 1.5::half-asleep::, eyes almost closed, drowsy, yawning, hand covering mouth, sitting on sofa, "
             "under blanket, head tilted, open book on lap", "ふぁ……ねむ……", dressed=_EV_WEAR, chest=False, negative=_EV_NEG),
    DayScene("duo_doze", "寄り添って寝落ち", "うとうと", _join(EVENING_STAGE, "dim light, tv glow"), "cowboy shot, from front",
             "1.8::sleeping::, 1.7::eyes closed::", "すー……すー……", dressed=_EV_WEAR, chest=False,
             negative=_join(_EV_DUO_NEG, "1.5::open eyes::, looking at viewer, grin"), group_only=True,
             layout="1.5::sitting close together on sofa::, 1.8::both girls asleep::, 1.6::both eyes closed::, "
                    "1.5::leaning heads together::, sharing a blanket",
             group=("peaceful face, head tilted onto the other girl",
                    "mouth slightly open, head resting on the other girl's shoulder")),
)

# 下着でまったり(2798〜2879)。部屋着の10場面を、お風呂上がりの着替えと同じ下着(AFTER_WARDROBES の {after_bra})で描き直し、
# それぞれに胸を出した版・舌を出した版・よだれを垂らした版が続く。胸はブラを胸の下にずらすが、2人で並ぶゲームと寝落ちは
# ずらしても胸が隠れたままだった(2829・2831)ので、ブラを胸の上に持ち上げる(2836〜2839)。
# 最後に、後ろから股の下の丸み(ショーツの膨らみ)が見える2場面(2876〜2879)と、仰向けの3場面(胸出し・舌・よだれ版つき)。ユーザーの判断で特徴なしの股と同じ扱い(2026-12-06)。
# 寝そべる場面は手前に余分な脚が出た(2879)ので打ち消す。
_EV_UW = _AF_BRA
_EV_UW_NEG = _join(GRAVURE_CROTCH_NEGATIVE, "towel, steam, brand name, logo, text")
_EV_BRA_DOWN = "1.8::bra pulled down under breasts::, 1.7::bare breasts::, 1.6::nipples::"
_EV_BRA_LIFT = "1.8::bra lift::, 1.7::breasts out::, 1.7::bare breasts::, 1.6::nipples::"
_EV_LIFT_KEYS = ("duo_game", "duo_doze")
_EV_OFF_NEG = "covered nipples, bra covering nipples, extra nipples"


def _evening_underwear(d: DayScene) -> tuple[DayScene, ...]:
    """部屋着の場面を下着にした版と、その胸出し・舌出し・よだれ版。"""
    uw = replace(d, key=f"uw_{d.key}", label=f"{d.label}(下着)", part="下着でまったり", dressed=_EV_UW,
                 negative=d.negative.replace(_EV_NEG, _EV_UW_NEG))
    return _ev_variants(uw, d.label, _EV_BRA_LIFT if d.key in _EV_LIFT_KEYS else _EV_BRA_DOWN)


def _ev_variants(uw: DayScene, label: str, bra: str = _EV_BRA_DOWN) -> tuple[DayScene, ...]:
    """下着の場面と、そのすぐ後ろに続ける胸出し・舌出し・よだれ版(舌・よだれはブラを着けたまま)。"""
    off = replace(uw, key=f"{uw.key}_off", label=f"{label}(下着・胸出し)", chest=True, action=_join(uw.action, bra),
                  group=tuple(_join(g, bra) for g in uw.group), negative=_join(uw.negative, _EV_OFF_NEG),
                  line="ブラ、ずらしちゃお")
    return (uw, off,
            _with_face(uw, "tongue", "舌出し", _join(_TONGUE, "blush"), "べーっ"),
            _with_face(uw, "drool", "よだれ", _join(_TONGUE, _DROOL, "half-closed eyes"), "はぁ……♡"))


_EV_BULGE = "1.5::panty bulge between thighs::"
EVENING_SCENES: tuple[DayScene, ...] = _EVENING_CLOTHED + tuple(
    v for d in _EVENING_CLOTHED for v in _evening_underwear(d)) + (
    DayScene("uw_fours", "ソファの下のコントローラーを探す(後ろから)", "下着でまったり", EVENING_STAGE,
             "full body, 1.5::from behind::, 1.4::ass focus::",
             f"1.4::on all fours::, reaching under sofa for dropped game controller, thighs slightly apart, {_EV_BULGE}, "
             "looking back over shoulder, blush, smile", "あれ、どこ行った〜?", dressed=_EV_UW, chest=False,
             negative=_join(_EV_UW_NEG, "from front, extra limbs")),
    DayScene("uw_bed_bulge", "うつ伏せでくつろぐ(後ろから)", "下着でまったり", EVENING_BED,
             "full body, 1.5::from behind::, 1.3::from below::, 1.4::ass focus::",
             f"1.4::lying on stomach on bed::, reading book, legs apart, knees bent, feet up, {_EV_BULGE}, "
             "looking back, relaxed smile", "ん? なに見てるの", dressed=_EV_UW, chest=False,
             negative=_join(_EV_UW_NEG, "from front, extra legs, extra feet")),
) + tuple(v for d in (
    # 仰向けで股の下の丸み(2880〜2925)。脚を伸ばして開く(上から)・脚を上げて閉じる・脚を上げて開く(下から)。
    # 脚を上げると黒いニーハイが出た(2884)ので打ち消す。乳首の形はキャラごとの character_nipple_shapes で変わる
    # (あいり 半陥没 2912/2913/2908、りこ 勃起 2909〜2911。大きな乳輪は large_areolae の形)。
    DayScene("uw_back_spread", "仰向けで脚を伸ばして開く", "下着でまったり", EVENING_BED, "full body, 1.4::from above::",
             "1.5::lying on back on bed::, 1.5::legs spread::, legs straight, 1.5::panty bulge::, 1.3::crotch focus::, "
             "arms above head, relaxed smile, blush, looking at viewer", "ふぅ、ごろーん", dressed=_EV_UW, chest=False,
             negative=_join(_EV_UW_NEG, "extra legs, extra limbs")),
    DayScene("uw_back_legs_up", "仰向けで脚を上げて閉じる", "下着でまったり", EVENING_BED, "1.4::from below::",
             f"1.5::lying on back on bed::, 1.6::legs up::, 1.5::legs together::, knees together, feet in the air, barefoot, "
             f"bare legs, {_EV_BULGE}, 1.3::ass visible::, holding book, smile, blush, looking at viewer",
             "この体勢、楽なんだよね", dressed=_EV_UW, chest=False,
             negative=_join(_EV_UW_NEG, "spread legs, thighhighs, stockings, pantyhose, socks, extra legs, extra limbs")),
    DayScene("uw_back_legs_open", "仰向けで脚を上げて開く", "下着でまったり", EVENING_BED, "1.4::from below::",
             "1.5::lying on back on bed::, 1.6::legs up::, 1.5::spread legs::, v legs, feet in the air, barefoot, bare legs, "
             "1.5::panty bulge::, 1.3::crotch focus::, playful smile, blush, looking at viewer", "なーに、じろじろ見て",
             dressed=_EV_UW, chest=False,
             negative=_join(_EV_UW_NEG, "thighhighs, stockings, pantyhose, socks, extra legs, extra limbs")),
) for v in _ev_variants(d, d.label))


# お尻のアップ(顔・頭なし。3061〜3096)。寄せるタグだけでは頭まで描くので、コマの生成が場面のタグ
# (out of frame など panel.headless_tags)を見て、キャラの容姿・服から顔・髪・頭まわりの小物のタグを外し、
# 頭・顔・黒帯を打ち消す(framing_presets.py)。場所のタグにも髪(damp hair)を入れない。
# 下はショーツだけ(ブラのタグがあると上半身まで入る)。2人以上なら、同じポーズで並んだ1コマも描く。
_EV_REAR = framing_presets.require("rear_closeup")
_EV_REAR_STAGE = "bedroom, on bed, white sheets, night, bedside lamp, warm lamp light"
_EV_REAR_NEG = _join(_EV_UW_NEG, "shoulders, upper body, breasts, bra, shirt, thighhighs, socks, extra legs, extra limbs")
_EV_REAR_POSES = (
    ("stomach", "うつ伏せ", "1.5::lying on stomach::, legs apart, from above", "1.5::lying on stomach side by side::",
     "ふぁ……ごろごろ"),
    ("fours", "四つん這い", "1.5::on all fours::, thighs apart, 1.3::from behind and slightly above::",
     "1.5::on all fours side by side::", "んしょ、んしょ"),
    ("kneel", "膝立ちで前屈み", "1.5::kneeling, bent forward::, thighs apart", "1.5::kneeling side by side, bent forward::",
     "枕の下に……あった"),
    ("side", "横向きで腰を上げる", "1.5::lying on side::, knees bent, hip up, from side", "1.5::lying on side side by side::",
     "ん〜、楽な姿勢……"),
    ("stand", "ベッドに手をついて前屈み", "1.5::bending over bed::, standing, thighs apart",
     "1.5::standing side by side, bending over bed::", "シーツ、直さなきゃ"),
)
EVENING_SCENES += tuple(
    DayScene(f"uw_ass_{key}{'_duo' if duo else ''}", f"{label}のお尻{'(並んで)' if duo else ''}", "お尻のアップ",
             _EV_REAR_STAGE, _EV_REAR.prompt, f"{pose}, {_EV_BULGE}", line, dressed=_AF_PANTIES, chest=False,
             negative=_EV_REAR_NEG, group_only=duo, group=(f"{pose}, {_EV_BULGE}",) if duo else (),
             layout=f"side by side, {together}" if duo else "")
    for duo in (False, True) for key, label, pose, together, line in _EV_REAR_POSES)

# お尻のアップで、ショーツを下ろした版(3098〜3117)。性器・肛門は描かない: 脚を閉じるか、開くときは
# featureless crotch(なめらかで丸いふくらみ)にして、性器・肛門・クリトリスを強く打ち消す。1人ずつだけ。
_EV_BARE = "bare ass, 1.5::featureless crotch::"
_EV_BARE_OPEN = "bare ass, no panties, 1.8::featureless crotch::, 1.5::smooth crotch::, 1.4::round crotch::"
_EV_CLOSED = "1.6::legs together::, 1.4::thighs together::"
_EV_BARE_NEG = _join(_EV_REAR_NEG, "1.9::clitoris::, 1.9::pussy juice::, spread pussy, pubic hair, mosaic censoring")
_EV_PANTIES_OFF = {
    "down": ("太ももまで下ろす", f"1.7::panties around thighs::, 1.5::{_AF_PANTIES} pulled down::, {_EV_BARE}"),
    "oneleg": ("片足の太ももに掛ける", f"1.7::panties around one thigh::, 1.5::{_AF_PANTIES} hanging on one leg::, {_EV_BARE}"),
    "off": ("脱いで傍に置く", f"1.6::panties removed::, 1.5::{_AF_PANTIES} on bed beside her::, no panties, {_EV_BARE}"),
}
_EV_BARE_CLOSED_POSES = (
    ("stomach", "うつ伏せ", f"1.5::lying on stomach::, {_EV_CLOSED}, from above", "ちょっとだけ、ね"),
    ("stand", "立って前屈み", f"1.4::standing::, 1.3::leaning forward slightly::, hands on bed, {_EV_CLOSED}", "えっと、次は……"),
)
_EV_BARE_OPEN_POSES = (
    ("fours", "四つん這いで太ももを開く", "1.5::on all fours::, 1.5::thighs apart::"),
    ("stomach", "うつ伏せで脚を開く", "1.5::lying on stomach::, 1.5::legs spread::, from above"),
    ("kneel", "膝立ちで前屈み・太ももを開く", "1.5::kneeling, bent forward::, 1.5::thighs apart::"),
    ("stand", "ベッドに手をついて脚を開く", "1.4::standing, bending over bed::, hands on bed, 1.5::legs apart::"),
)
EVENING_SCENES += tuple(
    DayScene(f"bare_{state}_{key}", f"{label}のお尻({state_label})", "お尻のアップ", _EV_REAR_STAGE, _EV_REAR.prompt,
             pose, line, dressed=dressed, chest=False, negative=_EV_BARE_NEG)
    for state, (state_label, dressed) in _EV_PANTIES_OFF.items() for key, label, pose, line in _EV_BARE_CLOSED_POSES
) + tuple(
    DayScene(f"bare_open_{key}", f"{label}(何も履かない)", "お尻のアップ", _EV_REAR_STAGE, _EV_REAR.prompt, pose,
             "……見すぎ", dressed=f"{_EV_BARE_OPEN}, 1.3::{_AF_PANTIES} on bed beside her::", chest=False,
             negative=_EV_BARE_NEG)
    for key, label, pose in _EV_BARE_OPEN_POSES)


# 抱き合って眠る(3118〜3141。2人以上のときだけ)。向かい合って・胸に頭をのせて・脚を絡めて・朝日の中での4構図を、
# 部屋着・下着・裸で描く。どれも寝顔: 片方の目が開きやすい(3122・3131〜3134・3136〜3140)ので、目を閉じるタグを強くし、
# 開いた目・片目つぶり・半目を打ち消す。顔が大きく写る朝日の構図はそれでも目が開くことがあり、顔だけインペイントで直した(3141)。
# 裸は乳首を描き(キャラごとの形)、股は featureless のなめらかな丸みにして、性器・肛門を強く打ち消す。キスや触り合いはしない。
_EV_HUG_STAGE = "bedroom, on bed, white sheets, pillows, night, bedside lamp, warm lamp light, cozy"
_EV_HUG_MORNING = "bedroom, on bed, white sheets, pillows, morning, 1.4::morning sunlight through curtains::, soft light rays, cozy"
_EV_SLEEP = "1.8::sleeping::, 1.8::closed eyes::, peaceful sleeping face, relaxed mouth, blush"
_EV_HUG_NEG = ("1.6::open eyes::, looking at viewer, one eye closed, half-closed eyes, grin, laughing, kiss, sex, yuri, groping, "
               "grabbing breasts, hand between legs, sitting, standing, extra arms, extra legs")
_EV_HUG_NUDE_NEG = ("2::pussy::, 1.8::anus::, 1.8::clitoris::, 1.6::cameltoe::, pubic hair, mosaic censoring, "
                    "pajamas, shirt, shorts, bra, panties, lingerie, towel, steam")
_EV_HUG_POSES = (
    ("face", "向かい合って抱き合う", _EV_HUG_STAGE, "from above, upper body to thighs",
     "1.7::hugging each other::, 1.6::lying on sides facing each other::, 1.4::foreheads touching::, arms around each other, "
     "legs intertwined, sharing pillow, 1.3::blanket over waist::",
     ("arm around sister's back", "arm around sister's waist, hand on sister's back"), "すー……すー……"),
    ("chest", "胸に頭をのせて眠る", _EV_HUG_STAGE, "from above, full body",
     "1.6::cuddling in bed::, 1.6::one girl lying on back, the other girl sleeping on her chest::, hugging, 1.3::blanket over legs::",
     ("1.6::lying on back::, arm around sister, hand on sister's head",
      "1.6::head resting on sister's chest::, lying on side, arm across sister's stomach, hugging"), "んぅ……あったか……"),
    ("tangle", "脚を絡めて抱き合う", _EV_HUG_STAGE, "from above, full body",
     "1.6::hugging each other while sleeping::, 1.5::legs intertwined::, 1.4::blanket kicked off::, messy sheets, sprawled",
     ("lying on side, hugging sister, leg over sister's leg", "lying on side, hugging sister tightly, face buried in sister's neck"),
     "むにゃ……"),
    ("morning", "朝日の中で抱き合う", _EV_HUG_MORNING, "from side, upper body",
     "1.6::hugging each other::, 1.6::lying on sides facing each other::, sleeping together, 1.3::blanket over shoulders::",
     ("arm around sister's shoulders, cheek on sister's head", "face against sister's chest, arms around sister's waist"),
     "……あと5分"),
)
_EV_HUG_WEARS = (
    ("", "部屋着", _EV_WEAR, _EV_NEG),
    ("_uw", "下着", _EV_UW, _EV_UW_NEG),
    ("_nude", "裸", "", _EV_HUG_NUDE_NEG),
)
EVENING_SCENES += tuple(
    DayScene(f"hug_{key}{suffix}", f"{label}({wear_label})", "抱き合って眠る", stage, framing, _EV_SLEEP, line,
             dressed=dressed, chest=not dressed, whole=not dressed, prop=True, group_only=True,
             outfit="" if dressed else "1.6::featureless crotch::, smooth crotch",
             negative=_join(neg, _EV_HUG_NEG), layout=_join("1.8::both girls asleep::, 1.6::both eyes closed::", layout),
             group=tuple(_join(_EV_SLEEP, act) for act in acts))
    for suffix, wear_label, dressed, neg in _EV_HUG_WEARS
    for key, label, stage, framing, layout, acts, line in _EV_HUG_POSES)


# ---- お出かけの支度(outing_prep。柚木あいり・りこ姉妹 2026-12-08 の 3142〜3160 から作った) ----
#
# 起床 → 洗顔・歯磨き → 朝ごはん → メイク → 着替え → トイレ → お出かけ。区切りごとに1人の場面と、2人で一緒の場面
# (2人以上のときだけ)がある。服はキャラの順に OUTING_WARDROBES から入る: 朝はお風呂上がりの着替えと同じパジャマ・
# 部屋着、着替えは同じ下着、出かける服は冬のお出かけ服。胸は出さない。
# 2人の起床は片方が寝たまま(3153)。朝ごはんは正面から描くとテーブル越しに脚が透けた(3145)ので、横から向かい合わせる。
# トイレは素体の「トイレの体勢」(body_base.py)と同じく、便器に座る体勢を描く(3156〜3160)。服を着たまま座る場面は、排泄・
# 下着を下ろした姿を素体のガード body_base.toilet_negative と同じ語で打ち消す(トイレットペーパーも打ち消すので、場所の
# タグに入れない)。服を下ろす場面(_OUT_UNDRESS_SCENES)は下の説明を参照。
# ノックの場面は閉じたドアの外から描き、中は描かない(3149)。
_OUT_WEAR = "{outing_wear}"
# トイレで服を下ろした姿(3161〜3301)。コートは腰を隠すので脱ぐ。{toilet_down} は全身用、{toilet_low} は頭なしのアップ用
# (服の裾と下ろした服だけ)、{toilet_knees} は便座の輪からの構図用(ショーツを膝まで下ろし、股を素肌にする)。
_OUT_DOWN, _OUT_LOW, _OUT_KNEES = "{toilet_down}", "{toilet_low}", "{toilet_knees}"
# 便座に座った正面・見下ろしの構図(3326〜3384)。上の服の裾は腰まで、下の服は足首まで下ろす。ショーツは膝(足を閉じる)・
# 足首(足を開く。膝に掛けると太ももの太いキャラは膝が閉じた 3342〜3350)・片足だけ・履いたまま。
_OUT_SIT_KNEES, _OUT_SIT_ANKLES = "{toilet_sit_knees}", "{toilet_sit_ankles}"
_OUT_SIT_ONELEG, _OUT_SIT_WORN = "{toilet_sit_oneleg}", "{toilet_sit_worn}"


def _toilet_wear(top: str, shoes: str, bottom: str, panties: str, tights: str = "", knees: str = "") -> dict[str, str]:
    """
    出かける服の上(top)・靴・下(bottom)・ショーツ・タイツから、トイレで服を下ろした姿の3つの置き場所を作る。
    knees は、便座の輪の構図で膝まで下ろすもの(ショーツとタイツのほか。ジーンズなど)。
    """
    down = _join(f"1.6::{bottom} pulled down to thighs::", f"1.6::{tights} pulled down to thighs::" if tights else "")
    seated, ankles = f"{top}, hem at waist", f"1.5::{bottom} around ankles::"
    bare = "1.5::bare hips::, 1.5::bare thighs::, 1.6::bare crotch::"
    return {
        _OUT_DOWN: _join(top, shoes, down, f"1.6::{panties} pulled down to thighs::", "panties around thighs"),
        _OUT_LOW: _join(f"{top} hem", down.replace("1.6::", "1.5::"), f"1.5::{panties} pulled down to thighs::"),
        _OUT_KNEES: _join(f"1.7::{panties} around knees::", f"{tights} around knees" if tights else "", knees,
                          "panties stretched between knees", "1.5::bare crotch::"),
        _OUT_SIT_KNEES: _join(seated, f"1.7::{panties} around knees::", f"1.6::{tights} around knees::" if tights else "",
                              "panties stretched between knees", ankles, bare),
        _OUT_SIT_ANKLES: _join(seated, f"1.7::{panties} around ankles::", f"{tights} around ankles" if tights else "",
                               ankles, bare),
        _OUT_SIT_ONELEG: _join(seated, f"1.8::{panties} hanging on one leg::", "1.6::panties around one knee::",
                               f"1.4::{tights} around ankles::" if tights else "", ankles, bare),
        _OUT_SIT_WORN: _join(seated, f"1.8::wearing {panties}::", f"1.4::{tights} around ankles::" if tights else "",
                             ankles, "1.5::bare thighs::"),
    }


OUTING_WARDROBES: tuple[dict[str, str], ...] = tuple({**after, _OUT_WEAR: wear, **toilet} for after, (wear, toilet) in zip(
    AFTER_WARDROBES, (
        ("1.5::beige trench coat::, white turtleneck sweater, 1.4::long beige pleated skirt::, brown ankle boots, small shoulder bag",
         _toilet_wear("white turtleneck sweater", "brown ankle boots", "long beige pleated skirt", "white lace panties")),
        ("1.5::black leather jacket::, grey hoodie, 1.4::black pleated mini skirt::, black tights, white sneakers",
         _toilet_wear("grey hoodie", "white sneakers", "black pleated mini skirt", "black lace panties", "black tights")),
        ("1.5::navy duffle coat::, cream cable-knit sweater, 1.4::blue jeans::, white sneakers, tote bag",
         _toilet_wear("cream cable-knit sweater", "white sneakers", "blue jeans", "lavender panties",
                     knees="blue jeans around knees")),
        ("1.5::white down jacket::, red turtleneck, 1.4::red plaid skirt::, black tights, brown boots",
         _toilet_wear("red turtleneck", "brown boots", "red plaid skirt", "red panties", "black tights")),
    )))
# 散歩・エスカレーター・スカートの中(3385〜3470)で、スカートの中が見える場面の服。ジーンズの服(3人目)はスカートの中を
# 描けないので、この場面だけデニムのロングスカートにする。{skirt_name}・{panties_name} は動作のタグの中にも入れられるよう
# 服の名前だけ、{legwear} はタイツ(なければ空)。
_OUT_UPSKIRT_WEAR, _OUT_SKIRT, _OUT_PANTIES, _OUT_LEGWEAR = "{upskirt_wear}", "{skirt_name}", "{panties_name}", "{legwear}"
_OUTING_UPSKIRT: tuple[dict[str, str], ...] = (
    {_OUT_UPSKIRT_WEAR: "1.5::beige trench coat::, white turtleneck sweater, 1.5::long beige pleated skirt::, brown ankle boots, "
                        "small shoulder bag",
     _OUT_SKIRT: "long beige pleated skirt", _OUT_PANTIES: "white lace panties", _OUT_LEGWEAR: ""},
    {_OUT_UPSKIRT_WEAR: "1.5::black leather jacket::, grey hoodie, 1.4::black pleated mini skirt::, white sneakers",
     _OUT_SKIRT: "black pleated mini skirt", _OUT_PANTIES: "black lace panties under black pantyhose",
     _OUT_LEGWEAR: "1.6::black pantyhose::"},
    {_OUT_UPSKIRT_WEAR: "1.5::navy duffle coat::, cream cable-knit sweater, 1.5::blue denim long skirt::, white sneakers, tote bag",
     _OUT_SKIRT: "blue denim long skirt", _OUT_PANTIES: "lavender panties", _OUT_LEGWEAR: ""},
    {_OUT_UPSKIRT_WEAR: "1.5::white down jacket::, red turtleneck, 1.4::red plaid skirt::, brown boots",
     _OUT_SKIRT: "red plaid skirt", _OUT_PANTIES: "red panties under black pantyhose", _OUT_LEGWEAR: "1.6::black pantyhose::"},
)
OUTING_WARDROBES = tuple({**w, **extra} for w, extra in zip(OUTING_WARDROBES, _OUTING_UPSKIRT))
OUTING_BED = "bedroom, on bed, white sheets, pillows, morning, sunlight through curtains, alarm clock on nightstand"
OUTING_WASH = "bathroom, washbasin, mirror, morning light, bright"
OUTING_TABLE = "dining room, kitchen, morning, sunlight through window, toast, fried eggs, salad, coffee mugs, orange juice"
OUTING_VANITY = "bedroom, vanity table, mirror, cosmetics on table, morning light"
OUTING_CLOSET = "bedroom, open closet, clothes on bed, full-length mirror, morning light"
OUTING_TOILET = "small toilet room, restroom, beige wall, small window, morning light"
OUTING_DOOR = "apartment entrance, genkan, shoe rack, front door, morning light"
OUTING_STREET = "outdoors, residential street, sunny winter morning, blue sky, bare trees"
_OUT_NEG = "cleavage, see-through, nude, towel, steam, brand name, logo, text"
_OUT_DUO_NEG = _join(_OUT_NEG, "kiss, extra arms")
_OUT_UW_NEG = _join(GRAVURE_CROTCH_NEGATIVE, "towel, steam, brand name, logo, text")
_OUT_TOILET = "1.3::western toilet::, white porcelain toilet, toilet seat, toilet lid up, 1.3::sitting on toilet::"
_OUT_SIDE_NEG = "1.4::multiple views::, turnaround, front view, facing viewer"


# 素体のガード body_base.toilet_negative と同じ語(場面集はモジュールを読むときに組み立てるので、ガードは読まずに書く)
_OUT_EXCRETION_NEG = "peeing, urination, urine, pee, pee stain, wetting, omorashi, feces, scat, defecation, toilet paper"
_OUT_TOILET_NEG = _join(_OUT_NEG, _OUT_EXCRETION_NEG, "panties around legs, pants down, pussy, cameltoe, anus, pubic hair, "
                        "mosaic censoring, bar censor, censored, standing, squatting on toilet, feet on toilet seat, open door")

# 服を下ろす・座りかける・立ち上がる・服を上げる(3161〜3301)。排泄は描かず、股は featureless のなめらかな丸みにして
# 性器・肛門を強く打ち消す。横から・後ろ姿(便器側から。後頭部・背中・お尻)・お尻のアップ・股の丸み・便器の中から・
# 便座の輪の6つの構図。
# - 座りかけ・立ち上がりは、便器を背にして腰を便座の上に浮かせる(便器から離れて前屈みになるだけだった 3162・3166)。
# - 後ろ姿は振り返って顔を見せやすい(3185〜3200)ので、振り返り・肩越しを強く打ち消し、前(ドア)を向かせる。
# - お尻・股のアップは頭なしの構図(rear_closeup)。顔のタグが残ると、正面の上半身と後ろのお尻がつながった(3237〜3242)。
# - 便座の輪は、手がかりがないと肌色のかたまりになる(3270〜3285)ので、輪の向こうに太ももと膝まで下ろしたショーツを
#   入れ、股の丸みと脚の付け根のしわの境目を描く。ショーツを太ももで止めると股を覆った(3286〜3293)。
_OUT_BARE_NEG = _join(_OUT_EXCRETION_NEG, GRAVURE_CROTCH_NEGATIVE,
                      "1.9::clitoris::, pussy juice, spread pussy, spread ass, pubic hair, mosaic censoring, bar censor, censored, "
                      "squatting on toilet, feet on toilet seat, open door, 1.4::multiple views::, turnaround, see-through, "
                      "towel, steam, brand name, logo, text")
_OUT_BARE = "bare hips, bare ass, 1.7::featureless crotch::, 1.4::smooth crotch::, 1.5::legs together::"
_OUT_ROUND = "bare ass, 1.8::featureless crotch::, 1.6::round crotch between thighs::, 1.5::smooth crotch::, 1.4::thighs apart::"
_OUT_SEAT = "1.3::western toilet::, white porcelain toilet, toilet seat down, toilet lid up"
_OUT_HOVER = ("1.6::back to toilet::, 1.5::toilet directly behind her::, 1.6::half squat::, "
              "1.5::buttocks hovering above toilet seat::, knees bent, 1.5::leaning forward::")
_OUT_PROFILE = "1.4::from side::, profile, side view"
_OUT_BACK = ("1.7::from behind::, 1.6::back view::, 1.5::facing away::, 1.5::back of head::, back, 1.2::ass focus::, "
             "1.6::face not visible::, 1.5::head facing away::, looking ahead at door, 1.3::pov from toilet::")
_OUT_BACK_NEG = ("1.9::looking back::, 1.6::looking over shoulder::, turning head, 1.4::huge ass::, looking at viewer, face, eyes, "
                 "from front, facing viewer, breasts, from side, profile")
_OUT_REAR_NEG = "looking back, 1.4::huge ass::, 1.3::gigantic ass::, from front, front view, navel"
_OUT_BOWL = ("1.7::from below::, 1.6::view from inside toilet bowl::, 1.5::white toilet seat rim framing the view::, looking up, "
             "1.7::from behind::, 1.6::back view::, 1.6::ass focus::, 1.4::ass above viewer::, back, back of head, ceiling")
_OUT_BOWL_NEG = "from front, facing viewer, face, knees, 1.7::looking back::, looking down at viewer, water, toilet water"
_OUT_RING = ("1.8::view from inside toilet bowl::, 1.7::from directly below::, 1.7::white toilet seat ring framing the view::, "
             "1.5::close-up::, 1.4::ass focus::, 1.6::out of frame::, 1.4::bright lighting::, soft light")
_OUT_RING_NEG = ("feet, shoes, water, toilet water, from side, 1.7::crotch slit::, 1.5::vertical crease on crotch::, dark, "
                 "dim lighting, 1.7::panties on crotch::, wearing panties, thong, g-string, 1.4::huge ass::")
_OUT_DOWN_ACT = "1.6::pulling down clothes and panties::, thumbs hooked in waistband, hands at hips"
_OUT_UP_ACT = "1.7::pulling up panties and clothes::, hands at hips"
_OUT_SIT_ACT = "1.6::lowering hips onto toilet seat::"
_OUT_RISE_ACT = "1.6::getting up from toilet::, 1.4::both hands on knees, pushing up::"
# (キー, 名前, 構図, 動作, 服, 服に足すもの, 打ち消し, せりふ)。スカートでもジーンズでも合うよう、動作は clothes と書く
_OUT_UNDRESS_SCENES: tuple[DayScene, ...] = tuple(
    DayScene(key, label, "トイレ", OUTING_TOILET if not key.endswith("_back") else f"{OUTING_TOILET}, 1.3::door in front of her::",
             framing, action, line, outfit=outfit, dressed=dressed, chest=False, negative=_join(_OUT_BARE_NEG, negative))
    for key, label, framing, action, dressed, outfit, negative, line in (
        ("toilet_down_side", "服を下ろす(横から)", "full body",
         f"{_OUT_SEAT}, 1.5::standing in front of toilet::, {_OUT_DOWN_ACT}, {_OUT_PROFILE}, calm, closed mouth",
         _OUT_DOWN, _OUT_BARE, "sitting", "……よいしょ"),
        ("toilet_sit_side", "便座に腰を下ろしかける(横から)", "full body",
         f"{_OUT_SEAT}, {_OUT_SIT_ACT}, {_OUT_HOVER}, hands on thighs, {_OUT_PROFILE}", _OUT_DOWN, _OUT_BARE,
         "standing straight, 1.6::sitting on toilet::, facing toilet", "ふぅ……間に合った"),
        ("toilet_rise_side", "立ち上がる(横から)", "full body",
         f"{_OUT_SEAT}, {_OUT_RISE_ACT}, {_OUT_HOVER}, relieved sigh, {_OUT_PROFILE}", _OUT_DOWN, _OUT_BARE,
         "standing straight, 1.6::sitting on toilet::, facing toilet", "よし、すっきり"),
        ("toilet_up_side", "下ろした服を上げる(横から)", "full body",
         f"{_OUT_SEAT}, 1.5::standing in front of toilet::, {_OUT_UP_ACT}, {_OUT_PROFILE}", _OUT_DOWN, _OUT_BARE,
         "sitting", "急がなきゃ"),
        ("toilet_down_back", "服を下ろす(便器側から・後ろ姿)", "full body",
         f"1.6::standing::, {_OUT_DOWN_ACT}, {_OUT_BACK}", _OUT_DOWN, _OUT_BARE, f"{_OUT_BACK_NEG}, sitting", "……よいしょ"),
        ("toilet_sit_back", "便座に腰を下ろしかける(便器側から・後ろ姿)", "full body",
         f"1.6::lowering hips toward viewer::, 1.5::half squat::, 1.4::about to sit on toilet::, knees bent, "
         f"1.3::leaning forward slightly::, hands on thighs, {_OUT_BACK}", _OUT_DOWN, _OUT_BARE,
         f"{_OUT_BACK_NEG}, standing straight, sitting", "ふぅ……"),
        ("toilet_rise_back", "立ち上がる(便器側から・後ろ姿)", "full body",
         f"{_OUT_RISE_ACT}, 1.5::half squat::, knees bent, {_OUT_BACK}", _OUT_DOWN, _OUT_BARE,
         f"{_OUT_BACK_NEG}, standing straight, sitting", "よし"),
        ("toilet_up_back", "下ろした服を上げる(便器側から・後ろ姿)", "full body",
         f"1.6::standing::, {_OUT_UP_ACT}, {_OUT_BACK}", _OUT_DOWN, _OUT_BARE, f"{_OUT_BACK_NEG}, sitting", "急がなきゃ"),
        ("toilet_down_ass", "服を下ろす(お尻のアップ)", _EV_REAR.prompt,
         "1.6::pulling down clothes and panties::, thumbs hooked in waistband, standing", _OUT_LOW, _OUT_BARE, _OUT_REAR_NEG, "……"),
        ("toilet_sit_ass", "便座に腰を下ろす(お尻のアップ)", _EV_REAR.prompt,
         f"{_OUT_SEAT}, {_OUT_SIT_ACT}, toilet seat just below ass, knees bent", _OUT_LOW, _OUT_BARE,
         f"{_OUT_REAR_NEG}, sitting on toilet", "ふぅ"),
        ("toilet_up_ass", "服を上げる(お尻のアップ)", _EV_REAR.prompt,
         "1.7::pulling up panties::, standing, hands at hips", _OUT_LOW, _OUT_BARE, _OUT_REAR_NEG, "よいしょ"),
        ("toilet_down_round", "前屈みで服を下ろす(股の丸み)", _EV_REAR.prompt,
         "1.6::bending forward::, standing, 1.5::pulling down clothes and panties::", _OUT_LOW, _OUT_ROUND, _OUT_REAR_NEG, "……"),
        ("toilet_sit_round", "便座に腰を下ろす(股の丸み)", _EV_REAR.prompt,
         f"{_OUT_SEAT}, 1.6::half squat::, {_OUT_SIT_ACT}, toilet seat below ass", _OUT_LOW, _OUT_ROUND,
         f"{_OUT_REAR_NEG}, sitting on toilet", "ふぅ"),
        ("toilet_rise_round", "立ち上がる(股の丸み)", _EV_REAR.prompt,
         f"{_OUT_SEAT}, 1.6::getting up from toilet::, half squat, hands on knees", _OUT_LOW, _OUT_ROUND,
         f"{_OUT_REAR_NEG}, sitting on toilet", "よし"),
        ("toilet_sit_bowl", "腰掛けようとする(便器の中から・後ろ姿)", _OUT_BOWL,
         "1.6::about to sit on toilet::, 1.5::lowering hips toward viewer::, half squat, knees bent", _OUT_DOWN, _OUT_BARE,
         _OUT_BOWL_NEG, "ふぅ……"),
        ("toilet_seat_bowl", "腰掛けた(便器の中から・後ろ姿)", _OUT_BOWL,
         "1.6::sitting on toilet seat::, 1.5::ass on toilet seat::", _OUT_DOWN, _OUT_BARE, _OUT_BOWL_NEG, "はぁ……"),
        ("toilet_seat_ring", "便座の輪とお尻(便器の中から)", _OUT_RING,
         "1.7::buttocks pressed against toilet seat::, 1.5::squished buttocks::, 1.6::sitting on toilet seat::, "
         "1.6::thighs visible beyond the seat::", _OUT_KNEES,
         "1.8::featureless crotch::, 1.7::round crotch mound between thighs::, 1.6::thigh crease::, 1.5::groin crease::, "
         "1.5::clear outline between crotch and thighs::, smooth crotch, bare ass", _OUT_RING_NEG, "……"),
    ))

# 便座に座ったところを、腰の高さから正面に・上から見下ろして描く(3326〜3384)。手は便座の両脇につく(膝や股の前に
# 置くと股を隠した 3326〜3333)。足を閉じる・開く・ショーツを片足だけ通す・履いたままの4つ。
_OUT_SITTING = ("1.3::western toilet::, white porcelain toilet, toilet seat, toilet lid up, 1.6::sitting on toilet::, "
                "1.6::hands resting on toilet seat beside hips::")
_OUT_HIP = ("1.6::front view::, facing viewer, 1.6::waist-level shot::, 1.5::camera at hip height::, 1.3::cowboy shot::, "
            "blush, calm, looking at viewer")
_OUT_ABOVE = ("1.7::from above::, 1.6::high angle::, 1.5::looking down at her::, full body, 1.5::looking up at viewer::, "
              "blush, calm")
_OUT_LEGS_OPEN = "1.8::knees wide apart::, 1.7::legs apart::, 1.5::thighs apart::, feet apart"
_OUT_SIT_NEG = _join(_OUT_BARE_NEG, "1.7::hands between legs::, 1.6::hand on crotch::, covering crotch, hands on knees, standing, "
                                    "1.8::crotch slit::, 1.5::vertical crease on crotch::")
_OUT_BARE_SIT_NEG = "1.8::panties on crotch::, wearing panties, panties covering crotch, skirt covering crotch, black shorts"
_OUT_OPEN_NEG = "1.6::knees together::, 1.5::legs together::, thighs together"
# (キー, 名前, 足, 服, 股, 打ち消し, せりふ)
_OUT_SEATED = (
    ("closed", "足を閉じる", "1.4::knees slightly apart::", _OUT_SIT_KNEES,
     "1.8::featureless crotch::, 1.6::round crotch peeking between thighs::, 1.5::smooth crotch::", _OUT_BARE_SIT_NEG, "……なに?"),
    ("open", "足を開く", _OUT_LEGS_OPEN, _OUT_SIT_ANKLES,
     "1.8::featureless crotch::, 1.6::round crotch between thighs::, 1.5::thigh crease::, 1.5::smooth crotch::",
     _join(_OUT_BARE_SIT_NEG, _OUT_OPEN_NEG), "ふぅ……"),
    ("oneleg", "ショーツを片足だけ通す", _OUT_LEGS_OPEN, _OUT_SIT_ONELEG,
     "1.8::featureless crotch::, 1.6::round crotch between thighs::, 1.5::thigh crease::, 1.5::smooth crotch::",
     _join(_OUT_BARE_SIT_NEG, _OUT_OPEN_NEG, "panties around both ankles, panties stretched between knees"), "あ、片足……"),
    ("worn", "ショーツを履いたまま", _OUT_LEGS_OPEN, _OUT_SIT_WORN,
     "1.6::panties visible between thighs::, 1.4::crotch of panties::",
     _join(_OUT_OPEN_NEG, "1.8::cameltoe::, panties pulled down, panties around legs, no panties"), "まだ脱いでないってば"),
)
_OUT_UNDRESS_SCENES += tuple(
    DayScene(f"toilet_{view}_{key}", f"便座に座る・{label}({view_label})", "トイレ", OUTING_TOILET, "",
             f"{_OUT_SITTING}, {legs}, {camera}", line, outfit=crotch, dressed=dressed, chest=False,
             negative=_join(_OUT_SIT_NEG, negative, view_negative))
    for view, view_label, camera, view_negative in (
        ("hip", "腰の高さから正面", _OUT_HIP, "from below, from above"),
        ("above", "上から見下ろす", _OUT_ABOVE, "from below"),
    )
    for key, label, legs, dressed, crotch, negative, line in _OUT_SEATED)


OUTING_PARTS = ("起床", "洗顔・歯磨き", "朝ごはん", "メイク", "着替え", "トイレ", "お出かけ", "散歩", "エスカレーター", "スカートの中")
OUTING_SCENES: tuple[DayScene, ...] = (
    DayScene("wake", "伸びをして起きる", "起床", OUTING_BED, "full body, from above",
             "1.5::sitting up in bed::, 1.5::stretching arms up::, yawning, eyes half-closed, messy hair", "ふぁ……朝かぁ",
             dressed=_AF_ROOMWEAR, chest=False, negative=_join(_OUT_NEG, "standing")),
    DayScene("duo_wake", "まだ寝ている", "起床", OUTING_BED, "full body, from above",
             "morning", "ほら、起きて。出かけるんでしょ", dressed=_AF_ROOMWEAR, chest=False,
             negative=_join(_OUT_DUO_NEG, "standing"), group_only=True, layout="1.4::on the same bed::",
             group=("1.5::sitting up in bed::, 1.5::stretching arms up::, yawning, eyes half-closed, messy hair",
                    "1.6::still sleeping::, 1.5::hugging pillow::, lying on stomach, 1.5::closed eyes::, messy hair")),
    DayScene("wash", "顔を洗う", "洗顔・歯磨き", OUTING_WASH, "upper body, from side",
             "1.5::washing face::, 1.4::splashing water on face::, hair tied back with headband, eyes closed, water droplets",
             "冷たっ……目、覚めた", dressed=_AF_ROOMWEAR, chest=False, negative=_join(_OUT_NEG, "sitting")),
    DayScene("teeth", "歯を磨く", "洗顔・歯磨き", OUTING_WASH, "upper body, from front",
             "1.6::brushing teeth::, holding toothbrush, toothpaste foam on mouth, looking at mirror, sleepy",
             "しゃこしゃこ……", dressed=_AF_ROOMWEAR, chest=False, negative=_join(_OUT_NEG, "sitting")),
    DayScene("duo_wash", "タオルを持って順番待ち", "洗顔・歯磨き", OUTING_WASH, "upper body, from side",
             "morning", "まだ〜? 次わたし", dressed=_AF_ROOMWEAR, chest=False, negative=_join(_OUT_DUO_NEG, "sitting"),
             group_only=True, layout="standing at washbasin",
             group=("1.5::washing face::, hair tied back with headband, eyes closed, water droplets",
                    "1.5::waiting with towel::, holding white towel, sleepy, half-closed eyes, messy hair, yawning")),
    DayScene("duo_teeth", "並んで歯磨き", "洗顔・歯磨き", OUTING_WASH, "upper body, from front",
             "morning", "ふぉれ、ふぁたしのはふらし……", dressed=_AF_ROOMWEAR, chest=False,
             negative=_join(_OUT_DUO_NEG, "sitting"), group_only=True, layout="1.4::standing side by side at mirror::, reflection",
             group=("1.6::brushing teeth::, holding toothbrush, toothpaste foam on mouth, looking at mirror",
                    "1.6::brushing teeth::, holding toothbrush, toothpaste foam on mouth, sleepy, half-closed eyes")),
    DayScene("breakfast", "トーストをかじる", "朝ごはん", OUTING_TABLE, "upper body, from side",
             "1.5::sitting at table::, 1.5::eating toast::, biting toast, happy", "いただきまーす",
             dressed=_AF_ROOMWEAR, chest=False, negative=_join(_OUT_NEG, "standing, glass table, transparent table")),
    DayScene("duo_breakfast", "向かい合って朝ごはん", "朝ごはん", OUTING_TABLE, "upper body, from side",
             "morning", "今日どこから回る?", dressed=_AF_ROOMWEAR, chest=False,
             negative=_join(_OUT_DUO_NEG, "standing, glass table, transparent table, legs under table"), group_only=True,
             layout="1.4::sitting across from each other at dining table::",
             group=("holding coffee mug, gentle smile", "1.5::eating toast::, biting toast, cheeks full, happy")),
    DayScene("makeup", "口紅を引く", "メイク", OUTING_VANITY, "upper body, from side",
             "1.6::applying lipstick::, holding lipstick, looking at mirror, focused", "よし、今日はこの色",
             dressed=_AF_ROOMWEAR, chest=False, negative=_join(_OUT_NEG, "standing")),
    DayScene("duo_makeup", "並んでメイク", "メイク", OUTING_VANITY, "upper body, from side",
             "makeup", "ちょっと、鏡ひとり占めしないで", dressed=_AF_ROOMWEAR, chest=False,
             negative=_join(_OUT_DUO_NEG, "standing"), group_only=True, layout="sitting side by side at vanity",
             group=("1.6::applying lipstick::, holding lipstick, looking at mirror, focused",
                    "1.6::applying mascara::, holding mascara wand, looking at mirror, open mouth, concentrating")),
    DayScene("change", "服を当ててみる(下着)", "着替え", OUTING_CLOSET, "cowboy shot, from front",
             "1.6::holding a sweater up against her body::, choosing clothes, thinking, looking at mirror", "どっちにしよ……",
             dressed=_AF_BRA, chest=False, negative=_OUT_UW_NEG),
    DayScene("duo_change", "並んで服選び(下着)", "着替え", OUTING_CLOSET, "cowboy shot, from front",
             "choosing clothes", "そのスカート、わたしのじゃない?", dressed=_AF_BRA, chest=False,
             negative=_join(_OUT_UW_NEG, "kiss, extra arms"), group_only=True,
             group=("1.6::holding a sweater up against her body::, thinking, looking at mirror",
                    "1.6::holding two skirts::, comparing outfits, pout, looking at sister")),
    DayScene("dressed", "鏡の前でチェック", "着替え", OUTING_CLOSET, "full body, from front",
             "1.5::standing in front of mirror::, adjusting collar, smile", "うん、いい感じ", dressed=_OUT_WEAR, chest=False,
             negative=_OUT_NEG),
    DayScene("duo_dressed", "並んで鏡の前", "着替え", OUTING_CLOSET, "full body, from front",
             "standing in front of mirror", "どう? かわいい?", dressed=_OUT_WEAR, chest=False, negative=_OUT_DUO_NEG,
             group_only=True, group=("adjusting coat collar, gentle smile", "peace sign, posing, grin")),
    DayScene("toilet_front", "トイレ(洋式・正面)", "トイレ", OUTING_TOILET, "full body",
             f"{_OUT_TOILET}, thighs horizontal, knees together, feet flat on floor, hands on knees, back straight, "
             "front view, facing viewer, calm, closed mouth", "……出る前に、行っとこ", dressed=_OUT_WEAR, chest=False,
             negative=_OUT_TOILET_NEG),
    DayScene("toilet_side", "トイレ(洋式・側面)", "トイレ", OUTING_TOILET, "full body",
             f"{_OUT_TOILET}, thighs horizontal, feet flat on floor, hands on knees, back straight, 1.3::from side::, profile, "
             "side view, calm, closed mouth", "ふぅ", dressed=_OUT_WEAR, chest=False,
             negative=_join(_OUT_TOILET_NEG, _OUT_SIDE_NEG)),
    DayScene("toilet_phone", "トイレでスマホ", "トイレ", OUTING_TOILET, "full body",
             f"{_OUT_TOILET}, 1.2::leaning forward::, elbows on knees, 1.4::looking at smartphone::, holding phone with both hands, "
             "feet flat on floor, three-quarter view, bored, pout", "電車、何分のだっけ", dressed=_OUT_WEAR, chest=False,
             negative=_OUT_TOILET_NEG),
    *_OUT_UNDRESS_SCENES,
    DayScene("knock", "トイレのドアをノック", "トイレ", "apartment hallway, 1.6::closed toilet door::, wooden door, morning",
             "cowboy shot, from side",
             "1.6::knocking on door::, impatient, pout, tapping foot, looking at door, holding phone", "まだ〜? 電車行っちゃうよ!",
             dressed=_OUT_WEAR, chest=False, negative=_join(_OUT_NEG, "open door, toilet, sitting")),
    DayScene("shoes", "靴を履く", "お出かけ", OUTING_DOOR, "full body, from front",
             "1.5::sitting on step putting on shoes::, tying shoelaces, hurrying", "あ、靴ひも……",
             dressed=_OUT_WEAR, chest=False, negative=_OUT_NEG),
    DayScene("duo_shoes", "玄関で待つ", "お出かけ", OUTING_DOOR, "full body, from front",
             "leaving home", "先行っちゃうよー", dressed=_OUT_WEAR, chest=False, negative=_OUT_DUO_NEG, group_only=True,
             group=("1.5::standing at door::, holding bag, checking phone, smile, looking at sister",
                    "1.5::sitting on step putting on shoes::, tying shoelaces, hurrying, open mouth")),
    DayScene("go", "いってきます", "お出かけ", OUTING_STREET, "full body, from front",
             "1.5::walking::, waving, happy smile, looking at viewer", "いってきまーす!", dressed=_OUT_WEAR, chest=False,
             negative=_join(_OUT_NEG, "sitting")),
    DayScene("duo_go", "腕を組んでお出かけ", "お出かけ", OUTING_STREET, "full body, from front",
             "walking", "お出かけ〜!", dressed=_OUT_WEAR, chest=False, negative=_join(_OUT_DUO_NEG, "sitting"),
             group_only=True, layout="1.5::walking arm in arm::",
             group=("gentle smile, looking at sister", "1.4::pointing ahead::, excited, grin, looking ahead")),
)

# 散歩(3385〜3398)。2人以上なら全員で1コマ(動作はキャラの順)、1人ならその人だけ。最後は玄関で靴を履くところを
# 下から後ろ姿で(タイツ越しのショーツ。2人なら1人目が先に外で待つ)。
_WALK_NEG = _join(_OUT_NEG, "indoors, kiss, holding hands with extra arm, sign text")
_PEEK_NEG = _join(_OUT_NEG, GRAVURE_CROTCH_NEGATIVE, "see-through panties, no panties")
_PEEK = f"{_OUT_UPSKIRT_WEAR}, 1.5::{_OUT_PANTIES}::, {_OUT_LEGWEAR}"
_SHOES_PEEK = ("1.7::from behind::, 1.6::from below::, 1.5::low angle::, 1.6::bent over::, 1.6::putting on shoes::, hand on shoe, "
               "1.5::skirt lifted by bending::, 1.5::pantyshot::, 1.4::ass focus::, 1.3::looking back over shoulder::, grin")
OUTING_SCENES += tuple(
    DayScene(key, label, "散歩", stage, framing, solo, line, dressed=_OUT_WEAR, chest=False, negative=_WALK_NEG,
             group=group, layout=layout)
    for key, label, stage, framing, solo, group, layout, line in (
        ("walk_door", "鍵を閉めて出発", "apartment entrance, front door open, outside corridor, morning light", "full body, from front",
         "1.5::locking door with key::, looking at door, gentle smile",
         ("1.5::locking door with key::, looking at door, gentle smile",
          "1.5::waiting outside::, hands in pockets, grin, looking at sister"), "", "よし、行こっか"),
        ("walk_street", "住宅街を歩く", "outdoors, residential street, sunny winter morning, blue sky, bare trees, houses",
         "full body, from front", "1.5::walking::, gentle smile, looking at viewer",
         ("1.5::walking::, gentle smile, looking at sister", "1.5::walking::, grin, talking, looking at sister"), "", "いい天気〜"),
        ("walk_avenue", "並木道を腕を組んで", "outdoors, tree-lined avenue, ginkgo trees, sunny winter day, blue sky",
         "full body, from side", "1.5::walking::, happy smile, looking up at trees",
         ("1.5::walking arm in arm::, happy smile", "1.5::walking arm in arm::, leaning on sister, grin"), "", "イチョウ、きれい"),
        ("walk_park", "公園の池", "outdoors, park, pond, ducks, walking path, winter sunlight", "full body, from front",
         "1.5::pointing at ducks::, excited, open mouth",
         ("1.4::walking::, smile, looking at sister", "1.5::pointing at ducks::, excited, open mouth"), "", "見て、アヒル!"),
        ("walk_shopping", "ウィンドウショッピング", "outdoors, shopping street, shop windows, winter decorations, daytime",
         "cowboy shot, from side", "1.5::window shopping::, looking at shop window, hand on glass",
         ("1.5::window shopping::, looking at shop window, hand on glass",
          "1.5::window shopping::, pointing at shop window, excited"), "", "あのコート、かわいい"),
        ("walk_crossing", "横断歩道", "outdoors, city crosswalk, zebra crossing, buildings, sunny day", "full body, from front",
         "1.5::crossing the street::, walking, peace sign, smile",
         ("1.5::crossing the street::, walking, gentle smile", "1.5::crossing the street::, skipping, peace sign"), "", "青だよ、急ご"),
        ("walk_coffee", "持ち帰りのコーヒー", "outdoors, street, cafe storefront, sunny winter day", "cowboy shot, from front",
         "1.5::holding takeout coffee cup::, sipping, smile",
         ("1.5::holding takeout coffee cup::, sipping, smile",
          "1.5::holding takeout coffee cup::, blowing on hot drink, steam from cup"), "", "あったか〜"),
        ("walk_bench", "公園のベンチでひと休み", "outdoors, park bench, park, winter trees, afternoon sunlight", "full body, from front",
         "1.5::sitting on bench::, holding coffee cup, relaxed smile",
         ("1.5::sitting on bench::, holding coffee cup, relaxed smile",
          "1.5::sitting on bench::, leaning head on sister's shoulder, eyes closed, content"), "", "ちょっと休憩"),
    )) + (
    DayScene("walk_shoes_peek", "玄関で靴を履く(下から後ろ姿)", "散歩",
             "apartment entrance, genkan, shoe rack, 1.4::open front door::, bright morning light outside, entrance step",
             "full body", _SHOES_PEEK, "ちょっと待ってー", dressed=_PEEK, chest=False, negative=_PEEK_NEG,
             group=("1.5::standing outside the open door::, 1.4::in the background::, looking back at sister, waiting, "
                    "gentle smile, small figure", _SHOES_PEEK),
             layout="1.4::one girl waiting outside the open door in the background::"),
)

# エスカレーター(3399〜3408)。下の段から見上げる。2人以上なら話している全員を1コマ(2人目のスカートの中が見える)。
# 1人ずつのスカートの中と、真下から股の丸み(ショーツは履いたまま)。
_ESC = "shopping mall, 1.5::escalator::, escalator steps, handrail, bright mall lights, indoors"
_ESC_UP = "1.7::from below::, 1.6::low angle::, 1.5::view from lower step::, looking up"
_ESC_NEG = _join(_PEEK_NEG, "outdoors")
OUTING_SCENES += (
    DayScene("esc_talk", "下の段から見上げる", "エスカレーター", _ESC, f"full body, {_ESC_UP}, 1.4::from behind::",
             "1.5::standing on escalator::, talking, grin, 1.6::upskirt::, 1.6::panties visible::", "それでね〜",
             dressed=_PEEK, chest=False, negative=_ESC_NEG,
             group=("1.5::standing on escalator::, hand on handrail, talking, gentle smile, looking at sister",
                    "1.5::standing on escalator::, talking, grin, looking at sister, 1.6::upskirt::, "
                    "1.6::panties visible::")),
    DayScene("esc_upskirt", "スカートの中を見上げる", "エスカレーター", _ESC, _ESC_UP,
             "1.5::standing on escalator::, 1.7::upskirt::, inside skirt, thighs, looking ahead, talking", "……ん?",
             dressed=f"{_PEEK}, 1.7::view from under {_OUT_SKIRT}::, 1.6::{_OUT_PANTIES} visible::", chest=False,
             negative=_ESC_NEG),
    DayScene("esc_crotch", "股下の丸みを見上げる", "エスカレーター", _ESC,
             "1.7::from directly below::, 1.6::crotch focus::, 1.5::close-up::, thighs",
             "1.5::panties between thighs::, 1.6::upskirt::, standing on escalator", "……",
             dressed=f"{_PEEK}, 1.6::round crotch of {_OUT_PANTIES}::", chest=False, negative=_ESC_NEG),
)

# スカートの中(3409〜3470)。頭なしの構図で、スカートの中の下半身だけ。真下から見上げて、ショーツを真ん中に大きく
# (3443。股の丸みが2つに分かれて見えるのはこのままでよい)、足を閉じる・開く、お尻側、床近くから裾の外の景色が
# ちらっと見える構図。最後はスカートの中のアップに全身を差し込んだ1枚(サンプルの photo inset の書き方。3449)。
_SKIRT_IN = "1.8::view from inside skirt::, 1.7::from directly below::, 1.7::upskirt::, 1.6::out of frame::"
_SKIRT_NEG = _join(GRAVURE_CROTCH_NEGATIVE, "see-through panties, nude, no panties, 1.7::shoes::, boots, feet, text, sign, "
                                            "upper body, breasts")
OUTING_SCENES += tuple(
    DayScene(key, label, "スカートの中", "", framing, action, "", dressed=f"{_OUT_LEGWEAR}, {dressed}", chest=False,
             negative=_join(_SKIRT_NEG, negative))
    for key, label, framing, action, dressed, negative in (
        ("skirt_center", "ショーツを真ん中に大きく", f"1.8::extreme close-up::, {_SKIRT_IN}",
         "standing, fabric hanging down, soft light through skirt",
         f"1.7::{_OUT_PANTIES} fill the center::, 1.6::round crotch of panties::, 1.6::huge thighs on both sides::, "
         f"1.5::{_OUT_SKIRT} above and around::", ""),
        ("skirt_closed", "足を閉じる", f"{_SKIRT_IN}, 1.5::lower body only::",
         "1.6::legs together::, 1.5::thighs together::, standing, dim warm light through skirt fabric",
         f"1.7::{_OUT_SKIRT} forming a dome around the view::, 1.6::pleats framing the view::, 1.6::{_OUT_PANTIES}::, "
         "1.5::crotch of panties::, 1.5::thighs::", "1.5::legs apart::"),
        ("skirt_open", "足を開く", f"{_SKIRT_IN}, 1.5::lower body only::",
         "1.6::legs apart::, 1.5::thighs apart::, standing, feet apart, dim warm light through skirt fabric",
         f"1.7::{_OUT_SKIRT} forming a dome around the view::, 1.6::pleats framing the view::, 1.6::{_OUT_PANTIES}::, "
         "1.5::crotch of panties::, 1.5::thighs::", "1.5::legs together::"),
        ("skirt_rear", "お尻側", f"{_SKIRT_IN}, 1.7::from behind::, 1.5::lower body only::",
         "standing, fabric hanging down naturally, floor visible beyond hem",
         f"1.6::{_OUT_SKIRT} draping down around the view::, 1.7::ass focus::, 1.6::buttocks::, 1.6::{_OUT_PANTIES}::, "
         "1.5::back of thighs::", "from front, front view, navel, crotch focus, 1.4::huge ass::"),
        ("skirt_hem", "裾の外の景色がちらっと見える", f"{_SKIRT_IN}, 1.4::medium shot::",
         "standing, 1.3::legs slightly apart::, fabric hanging down",
         f"1.8::{_OUT_PANTIES} crotch in the center of the image::, 1.7::round crotch of panties::, 1.5::inner thighs::, "
         f"1.6::{_OUT_SKIRT} hem visible around the edges::, 1.5::glimpse of shopping mall outside the skirt hem::, "
         "1.5::lower abdomen above the panties::, 1.5::thighs below the panties::", "from side, from behind, starburst"),
    )) + (
    DayScene("skirt_inset", "スカートの中と全身(差し込み)", "スカートの中", "simple background, white background",
             "1.4::photo inset::, 1.4::reference inset::, 1.3::multiple views::, 1.4::close-up::, crotch, 1.4::from below::",
             "1.4::upskirt::, 1.3::pantyshot::, thighs, standing, full body, holding phone, looking at phone", "",
             dressed=f"{_PEEK}, lace", chest=False, negative=_SKIRT_NEG.replace(", upper body, breasts", "")),
)


# ---- 魅力的なポーズ(charm_poses。柚木あいり・りこ姉妹 2026-12-10 の 3453〜 から作った) ----
#
# 前半はいろいろな場所(カフェ・ビーチ・桜・夜景・ソファ・紅葉・雨・プール・スタジオ・花火)で服を着たポーズ。
# 2人以上なら全員で1コマ(動作はキャラの順)。服は場所ごとに2着あり、キャラの順に交互に着る({charm_<場所>})。
# 後半はベッドで、ルームウェア・下着の胸を見せる → 乳首をつまむ → 仰向けで脚を開く・上げる → お尻を突き出す →
# うつ伏せ。乳首はキャラごとの形で描き、股はショーツ越しの丸みだけ(性器・肛門・cameltoe は打ち消す)。
# うまくいかなかったもの: 仰向けの脚の開きは強く書かないと膝立ちになり、脚を抱えると横から余分な手が出た
# (lying on back・hands holding back of own thighs を強くし、extra hands・kneeling を打ち消す)。黒いショーツで脚を上げると
# ボディスーツに見えた(bodysuit・leotard を打ち消す)。うつ伏せで膝から下を上げる構図は描けなかったので入れていない。
_CHARM_PLACES = (
    ("cafe", "カフェのテラスで頬杖", "outdoors, cafe terrace, autumn, warm afternoon light, bokeh", "cowboy shot, from front",
     "1.5::sitting with legs crossed::, chin resting on hand, elbow on table, gentle smile, looking at viewer",
     "1.5::leaning forward on table::, hands cupping cheeks, wink, playful grin, looking at viewer",
     "cream knit sweater, brown long skirt", "off-shoulder white blouse, denim shorts", "いい天気だね"),
    ("beach", "ビーチで", "outdoors, beach, ocean, blue sky, summer, sunlight, sparkling water", "full body, from front",
     "1.5::hand on hat::, contrapposto, hip shift, gentle smile, wind blowing hair, looking at viewer",
     "1.5::arms raised behind head::, stretching, grin, looking at viewer, one knee bent",
     "white bikini, sun hat, white beach cover-up", "black bikini, side-tie bikini", "海だー!"),
    ("sakura", "桜の下で振り返る", "outdoors, cherry blossoms, petals falling, spring, riverside, soft light",
     "upper body, from side, looking back",
     "1.5::looking back over shoulder::, tucking hair behind ear, soft smile",
     "1.5::reaching up to a cherry branch::, on tiptoes, happy smile",
     "light pink cardigan, white blouse, long skirt", "pastel blue spring dress", "きれい……"),
    ("night", "夜景の屋上", "outdoors, city at night, neon lights, rooftop, city lights bokeh", "cowboy shot, from front",
     "1.5::leaning against railing::, elbows on railing behind her, confident smile, looking at viewer",
     "1.5::hand on hip::, peace sign near eye, wink, tongue out slightly",
     "black off-shoulder evening dress, earrings", "red bodycon dress", "今夜は特別"),
    ("sofa", "ソファでくつろぐ", "living room, sofa, cushions, warm lamp light, evening", "full body, from front",
     "1.5::lying on sofa on side::, head propped on hand, relaxed smile, looking at viewer, legs together",
     "1.5::sitting on armrest::, legs crossed, holding wine glass, smirk",
     "oversized white shirt, bare legs", "grey oversized hoodie, short shorts", "おつかれさま"),
    ("autumn", "紅葉の公園", "outdoors, park, autumn leaves, red maple, golden light", "full body, from front",
     "1.5::throwing autumn leaves into the air::, laughing, eyes closed",
     "1.5::twirling::, skirt flare, arms out, happy smile, looking at viewer",
     "camel coat, white turtleneck, long plaid skirt, boots", "burgundy cardigan, black pleated skirt, black thighhighs, loafers",
     "えいっ"),
    ("rain", "雨の夜道で相合傘", "outdoors, rainy street, umbrella, wet pavement reflections, evening, streetlights",
     "full body, from front",
     "1.5::holding clear umbrella::, gentle smile, looking at viewer",
     "1.5::hugging sister's arm::, leaning close, cheek on shoulder, content smile, looking at viewer",
     "beige trench coat, long skirt", "navy raincoat, yellow rain boots, mini skirt", "濡れちゃうよ"),
    ("pool", "プールサイド", "outdoors, poolside, sun loungers, palm trees, summer afternoon", "full body, from side",
     "1.5::sitting on pool edge::, legs in water, leaning back on hands, face turned to viewer, smile",
     "1.5::lying on sun lounger::, sunglasses on head, one knee up, peace sign",
     "white one-piece swimsuit", "red bikini", "冷たくて気持ちいい"),
    ("studio", "撮影スタジオ", "studio, white background, photo shoot, studio lighting", "full body, from front",
     "1.5::fashion pose::, hand on waist, one leg forward, elegant, looking at viewer",
     "1.5::arms crossed::, cool expression, looking at viewer",
     "black blazer, white shirt, black pencil skirt, high heels", "white blazer, black crop top, white wide-leg pants, sneakers",
     "こんな感じ?"),
    ("fireworks", "花火と浴衣(振り返り)", "outdoors, summer festival, fireworks in night sky, paper lanterns",
     "upper body, from behind, looking back",
     "1.5::looking back over shoulder::, hair up, nape, gentle smile, holding uchiwa fan",
     "1.5::looking back over shoulder::, holding candy apple, grin, wink",
     "navy yukata with white flower pattern, obi", "pink yukata with goldfish pattern, obi", "花火、始まったよ"),
)
_CHARM_SWIM = ("beach", "pool")
# 胸を見せるルームウェア(キャラの順)。パジャマは前を開き、Tシャツはめくり上げる
_CHARM_SHOW = "{charm_show}"
_CHARM_SHOWS = (
    "1.6::pink pajama shirt unbuttoned::, open shirt, 1.6::opening pajama shirt with both hands::, pajama pants",
    "1.6::oversized grey t-shirt lifted above breasts::, shirt lift, 1.6::lifting shirt with both hands::, black dolphin shorts",
    "1.6::pastel blue pajama shirt unbuttoned::, open shirt, 1.6::opening pajama shirt with both hands::, pajama pants",
    "1.6::oversized white t-shirt lifted above breasts::, shirt lift, 1.6::lifting shirt with both hands::, grey dolphin shorts",
)
CHARM_WARDROBES: tuple[dict[str, str], ...] = tuple(
    {**after, _CHARM_SHOW: show, **{f"{{charm_{p[0]}}}": p[6 + i % 2] for p in _CHARM_PLACES}}
    for i, (after, show) in enumerate(zip(AFTER_WARDROBES, _CHARM_SHOWS)))

CHARM_PARTS = ("いろいろな場所", "胸を見せる", "仰向けで脚を開く", "お尻を突き出す", "うつ伏せ")
CHARM_BED = "bedroom, on bed, white sheets, pillows, soft evening lamp light"
_CH_NEG = "nipples, nude, see-through, kiss, extra arms, extra legs, text, logo"
_CH_UW_NEG = _join(GRAVURE_CROTCH_NEGATIVE, "see-through panties, no panties, extra hands, extra legs, towel, steam, text, logo")
_CH_BRA_DOWN = "1.5::bra pulled down under breasts::, 1.6::bare breasts::, nipples"
_CH_LIE_NEG = _join(_CH_UW_NEG, "2::bodysuit::, leotard, one-piece swimsuit, kneeling, sitting")
_CH_REAR_NEG = _join(_CH_UW_NEG, "from front")
_CH_PRONE = "1.8::lying on stomach::, 1.7::from behind::, hugging pillow, thighs, panties"
_CH_AWAY = ("1.7::back of head::, 1.6::facing away::, face down, head on pillow, hair spread over back, "
            "1.7::spread legs::, 1.6::legs apart::, 1.6::feet out of frame::")
_CH_AWAY_NEG = _join(_CH_REAR_NEG, "2::looking back::, 1.8::looking at viewer::, 1.7::face::, eyes, profile, turning head, "
                                   "1.6::feet::, soles, toes, all fours, legs together")
CHARM_SCENES: tuple[DayScene, ...] = tuple(
    DayScene(key, label, "いろいろな場所", stage, framing, a, line, dressed=f"{{charm_{key}}}", chest=False,
             negative=_join(_CH_NEG, GRAVURE_CROTCH_NEGATIVE) if key in _CHARM_SWIM else _CH_NEG, group=(a, r))
    for key, label, stage, framing, a, r, _wa, _wr, line in _CHARM_PLACES
) + (
    DayScene("show", "ルームウェアで胸を見せる", "胸を見せる", CHARM_BED, "cowboy shot, from front",
             "1.5::sitting on bed::, showing breasts, bare breasts, nipples, seductive smile, blush, looking at viewer",
             "……見る?", dressed=_CHARM_SHOW, negative=_join(_CH_UW_NEG, _EV_OFF_NEG)),
    DayScene("pinch", "乳首をつまんで引っ張る", "胸を見せる", CHARM_BED, "upper body, from front",
             _join(SELF_PINCH, "1.7::pulling own nipples outward::, both hands on breasts, blush, half-closed eyes, open mouth, "
                               "looking at viewer", _CH_BRA_DOWN), "んっ……", dressed=_AF_BRA,
             negative=_join(_CH_UW_NEG, _EV_OFF_NEG)),
    DayScene("pinch_tongue", "乳首をつまんで舌を出す", "胸を見せる", CHARM_BED, "upper body, from front",
             _join(SELF_PINCH, "1.7::pulling own nipples outward::, both hands on breasts", _TONGUE, "teasing, blush, "
                               "looking at viewer", _CH_BRA_DOWN), "べーっ", dressed=_AF_BRA,
             negative=_join(_CH_UW_NEG, _EV_OFF_NEG)),
    DayScene("duo_pinch", "並んで乳首をつまむ", "胸を見せる", CHARM_BED, "cowboy shot, from front",
             _join(SELF_PINCH, _CH_BRA_DOWN), "ふふっ", dressed=_AF_BRA, negative=_join(_CH_UW_NEG, _EV_OFF_NEG, "groping"),
             group_only=True, layout="1.5::sitting side by side on bed::",
             group=(_join(SELF_PINCH, "pulling nipples, blush, half-closed eyes, looking at viewer", _CH_BRA_DOWN),
                    _join(SELF_PINCH, "pulling nipples, tongue out, wink, looking at viewer", _CH_BRA_DOWN))),
    DayScene("spread", "仰向けで脚を開く", "仰向けで脚を開く", CHARM_BED, "full body, 1.6::from above::",
             _join("1.8::lying on back::, 1.6::spread legs::, 1.5::knees bent outward::, arms above head, hair spread on pillow, "
                   "blush, looking at viewer", _CH_BRA_DOWN), "ごろーん", dressed=_AF_BRA, negative=_CH_LIE_NEG),
    DayScene("legs_up_hold", "脚を上げて太ももを抱える", "仰向けで脚を開く", CHARM_BED, "full body, from front",
             _join("1.6::lying on back::, 1.7::legs up::, 1.6::hands holding back of own thighs::, 1.5::crotch focus::, "
                   f"{_EV_BULGE}, blush, looking at viewer", _CH_BRA_DOWN), "この格好、恥ずかしい……",
             dressed=_AF_BRA, negative=_join(_CH_LIE_NEG, "disembodied hands")),
    DayScene("legs_up_spread", "脚を上げて開く", "仰向けで脚を開く", CHARM_BED, "full body, from front",
             _join("1.6::lying on back::, 1.7::legs up::, 1.6::spread legs in the air::, 1.5::crotch focus::, "
                   f"{_EV_BULGE}, navel, grin, looking at viewer", _CH_BRA_DOWN), "ほら、見て",
             dressed=_AF_BRA, negative=_CH_LIE_NEG),
    DayScene("top_down", "顔を枕に埋めてお尻を上げる", "お尻を突き出す", CHARM_BED, "full body, from behind",
             "1.7::top-down bottom-up::, 1.6::ass up::, face down on pillow, 1.5::ass focus::, looking back over shoulder, blush",
             "ん〜……", dressed=_AF_BRA, chest=False, negative=_CH_REAR_NEG),
    DayScene("fours", "四つん這いでお尻を突き出す", "お尻を突き出す", CHARM_BED, "full body, from behind",
             "1.7::all fours::, 1.6::ass up::, arched back, 1.5::ass focus::, looking back over shoulder, smug grin",
             "どう?", dressed=_AF_BRA, chest=False, negative=_CH_REAR_NEG),
    DayScene("duo_fours", "並んで四つん這い", "お尻を突き出す", CHARM_BED, "full body, from behind",
             "1.6::all fours::, ass up, 1.5::ass focus::, looking back over shoulder", "せーの", dressed=_AF_BRA, chest=False,
             negative=_join(_CH_REAR_NEG, "kiss"), group_only=True, layout="1.5::side by side on bed::",
             group=("1.6::all fours::, ass up, 1.5::ass focus::, looking back over shoulder, blush",
                    "1.6::all fours::, ass up, 1.5::ass focus::, looking back over shoulder, grin")),
) + tuple(
    DayScene(key, label, "うつ伏せ", CHARM_BED, framing, action, line, dressed=_AF_BRA, chest=False,
             negative=negative, group_only=duo, layout="1.5::lying side by side on stomach::" if duo else "",
             group=(action,) if duo else ())
    for key, label, framing, action, line, negative, duo in (
        ("prone_feet", "うつ伏せを足の方から", "full body, 1.4::from below::, low angle",
         _join(_CH_PRONE, "1.6::view from feet::, 1.5::foreshortening::, 1.6::ass focus::, soles of feet in foreground, "
                          "legs together, looking back over shoulder, blush"),
         "ん? なあに", _join(_CH_REAR_NEG, "all fours, kneeling, ass up, 1.4::from above::"), False),
        ("prone_close", "うつ伏せのお尻を大きく(足は外す)", "from behind, low angle",
         _join(_CH_PRONE, "1.7::ass focus::, 1.6::close-up on ass::, 1.5::feet out of frame::, back, "
                          "looking back over shoulder, blush"),
         "近いってば", _join(_CH_REAR_NEG, "1.6::feet::, 1.6::soles::, toes, all fours, kneeling, ass up"), False),
        ("prone_away", "うつ伏せで脚を開く(後頭部だけ)", "from behind, low angle",
         _join(_CH_PRONE, "1.7::ass focus::", _CH_AWAY), "", _join(_CH_AWAY_NEG, "kneeling, ass up"), False),
        ("prone_hips", "腰を少し上げて股の丸み(後頭部だけ)", "from behind, low angle",
         _join(_CH_PRONE, "1.6::hips slightly raised::, 1.6::ass slightly up::, 1.5::arched back::, 1.5::sticking out ass::, "
                          "1.6::round crotch of panties visible between thighs::, chest on bed, 1.7::ass focus::", _CH_AWAY),
         "", _join(_CH_AWAY_NEG, "1.4::all fours::, top-down bottom-up, knees under body"), False),
        ("duo_prone_feet", "並んでうつ伏せ(足の方から)", "full body, from behind, 1.5::view from feet::, low angle",
         "1.7::lying on stomach::, 1.5::ass focus::, panties, looking back over shoulder, smile",
         "ごろごろ〜", _join(_CH_REAR_NEG, "kiss, all fours"), True),
        ("duo_prone_close", "並んでうつ伏せのお尻(足は外す)", "from behind, low angle",
         "1.8::lying on stomach::, 1.7::ass focus::, 1.6::close-up on ass::, 1.5::feet out of frame::, panties, "
         "looking back over shoulder, smile",
         "えへへ", _join(_CH_REAR_NEG, "kiss, 1.6::feet::, soles, toes, all fours"), True),
    ))


# ---- 紅葉の温泉旅行(onsen_trip。柚木あいり・りこ姉妹 2026-12-11 の温泉の試し描きから作った) ----
#
# 秋の旅館と露天風呂。前半は旅の流れで、2人以上なら全員で1コマ(動作はキャラの順)。服はキャラの順に旅の私服・浴衣・
# はだけた浴衣・脱衣所の脱ぎかけ({trip_*})。裸は乳首を描き(キャラごとの形)、股は featureless のなめらかな丸み。
# 湯気・泡・タオルで隠さない(nude_day_negative で打ち消す)。
# 後ろ姿(露天へ歩く・朝風呂)は、正面の参照に引っ張られてこちらを向いた。振り返る・顔・正面を強く打ち消し、
# facing away を書く(コマの生成も後ろ姿として参照を弱める)。背中を流すのは、並んで座るだけになったので
# 「後ろに膝立ちしてスポンジでこする / 背中を向けて座る」と書く。
# 後半は1人ずつ、四つん這いでお尻を突き出して股の丸みを見せる3構図(POV・体の真下から見上げる・後ろの低い位置から)と、
# 女の子座り・M字開脚の舌出し・よだれ版。「下から」は体の真下から(逆さの顔が奥に見える)になりやすいので、
# 後ろからの構図は別の場面にして worm's eye view・upside-down の打ち消しで書く。
_OT_ONSEN = "outdoor hot spring, rotenburo, rocks, autumn leaves, red maple, wooden fence, afternoon light"
_OT_ROCKS = "outdoor hot spring, rotenburo, wet rocks, autumn leaves, red maple, afternoon light"
_OT_WEAR, _OT_YUKATA, _OT_LOOSE, _OT_UNDRESS = "{trip_wear}", "{trip_yukata}", "{trip_loose}", "{trip_undress}"
_OT_LOOKS = (
    ("1.5::beige knit cardigan::, white blouse, long brown skirt, travel bag", "navy", "white pattern",
     "1.6::navy yukata sliding off::, bare back, bare shoulders"),
    ("1.5::black denim jacket::, white t-shirt, black mini skirt, black tights, sneakers", "pink", "flower pattern",
     "1.6::unhooking bra::, black lace bra"),
    ("1.5::cream trench coat::, lavender sweater, white long skirt, travel bag", "lavender", "white pattern",
     "1.6::lavender yukata sliding off::, bare back, bare shoulders"),
    ("1.5::red puffer jacket::, grey hoodie, denim mini skirt, black tights, boots", "red", "flower pattern",
     "1.6::unhooking bra::, red lace bra"),
)
ONSEN_TRIP_WARDROBES: tuple[dict[str, str], ...] = tuple(
    {**after, _OT_WEAR: wear, _OT_YUKATA: f"1.6::{color} yukata with {pattern}::, obi, haori",
     _OT_LOOSE: f"1.6::loose {color} yukata::, yukata slipping off shoulder, open collar, parted hem, bare thighs, obi",
     _OT_UNDRESS: _join(undress, after[_AF_PANTIES])}
    for after, (wear, color, pattern, undress) in zip(AFTER_WARDROBES, _OT_LOOKS))

ONSEN_TRIP_PARTS = ("到着", "脱衣所", "露天風呂", "夜", "翌朝", "四つん這い", "座りポーズ")
_OT_CLOTHED_NEG = "nipples, nude, see-through, kiss, extra arms, text, logo"
_OT_NUDE_NEG = ("2::pussy::, 1.9::vulva::, 1.9::labia::, 1.8::anus::, 1.9::clitoris::, 1.6::cameltoe::, pubic hair, spread pussy, "
                "pussy juice, mosaic censoring, foam, bubbles, kiss, yuri, groping, extra arms, extra legs")
_OT_BACK = "1.8::from behind::, 1.7::back view::, 1.6::facing away::"
_OT_BACK_NEG = _join(_OT_NUDE_NEG, "2::from front::, front view, facing viewer, navel, 1.4::looking back::, looking at viewer, face, eyes")
_OT_SKIN = "wet skin, water droplets, flushed skin"
_OT_CROTCH = ("1.8::featureless crotch::, 1.6::smooth crotch::, 1.6::round crotch between thighs::, 1.5::plump mound::, "
              "1.5::boundary between crotch and inner thighs::")
_OT_TONGUE = "1.7::tongue out::, open mouth, blush, looking at viewer"
_OT_DROOL = ("1.7::tongue out::, open mouth, 1.6::drooling::, 1.5::saliva trail::, saliva dripping from tongue, heavy blush, "
             "half-closed eyes, looking at viewer")
_OT_POSE_NEG = _join(_OT_NUDE_NEG, "hand on crotch, hand between legs, covering crotch, standing")
_OT_FOURS = "1.7::on all fours::, 1.6::sticking out ass::, 1.5::arched back::, 1.5::thighs slightly apart::, on wet rocks by the hot spring"
_OT_FOURS_NEG = _join(_OT_NUDE_NEG, "1.4::hands on ass::, spreading, holding ass, standing, sitting")
ONSEN_TRIP_SCENES: tuple[DayScene, ...] = (
    DayScene("arrive", "旅館に到着", "到着",
             "outdoors, traditional japanese ryokan entrance, autumn, red maple trees, stone path, lanterns", "full body, from front",
             "1.5::standing at ryokan entrance::, holding travel bag, gentle smile, looking at viewer", "着いたー!",
             dressed=_OT_WEAR, chest=False, negative=_OT_CLOTHED_NEG,
             group=("1.5::standing at ryokan entrance::, holding travel bag, gentle smile, looking at viewer",
                    "1.5::raising fist excitedly::, grin, looking at viewer")),
    DayScene("room", "和室で浴衣", "到着",
             "japanese room, tatami, low table, tea set, sliding shoji doors, window view of autumn mountains", "full body, from front",
             "1.5::sitting on zabuton::, pouring green tea, gentle smile", "お茶、どうぞ", dressed=_OT_YUKATA, chest=False,
             negative=_OT_CLOTHED_NEG,
             group=("1.5::sitting on zabuton::, pouring green tea, gentle smile",
                    "1.5::lying on tatami::, arms spread, relaxed, grin, looking at ceiling")),
    DayScene("undress", "脱衣所で脱ぐ(後ろ姿)", "脱衣所", "onsen changing room, wooden lockers, wicker baskets, bamboo, warm light",
             "cowboy shot, 1.5::from behind::", "1.5::undressing::, back view, looking back over shoulder, blush", "先に入ってるね",
             dressed=_OT_UNDRESS, chest=False, negative=_join(_OT_NUDE_NEG, "from front, towel"),
             group=("1.5::undressing::, back view, looking back over shoulder, blush",
                    "1.5::undressing::, back view, looking back over shoulder, grin")),
    DayScene("walk", "露天風呂へ歩く(後ろ姿)", "露天風呂", _OT_ONSEN, f"cowboy shot, {_OT_BACK}, close to camera",
             "1.6::walking toward hot spring::, 1.5::back to viewer::, bare back, bare ass, long hair down back", "わぁ、紅葉!",
             chest=False, whole=True, negative=_OT_BACK_NEG,
             group=("1.6::walking toward hot spring::, 1.5::back to viewer::, bare back, bare ass, hand on sister's shoulder",
                    "1.6::walking toward hot spring::, 1.5::back to viewer::, bare back, bare ass, 1.4::one arm raised::, pointing")),
    DayScene("kakeyu", "かけ湯", "露天風呂", "onsen washing area, wooden bucket, wooden stool, stone floor, rocks, autumn leaves",
             "full body, 1.5::from side::",
             "1.6::pouring hot water over shoulder with wooden bucket::, kakeyu, crouching, knees together, eyes closed, water splashing",
             "ざばーっ", whole=True, outfit=_OT_SKIN, negative=_join(_OT_NUDE_NEG, "spread legs"),
             group=("1.6::pouring hot water over shoulder with wooden bucket::, kakeyu, crouching, knees together, eyes closed",
                    "1.6::crouching::, knees together, 1.5::testing water with hand::, flinching, open mouth")),
    DayScene("toes", "足先を湯に", "露天風呂", _OT_ONSEN, "full body, from front",
             "1.6::sitting on rock edge::, 1.5::dipping toes in water::, knees together, legs together, gentle smile, looking at viewer",
             "あつっ……", whole=True, outfit=_OT_SKIN, negative=_join(_OT_NUDE_NEG, "spread legs"),
             group=("1.6::sitting on rock edge::, 1.5::dipping toes in water::, knees together, gentle smile, looking at viewer",
                    "1.6::sitting on rock edge::, 1.5::dipping toes in water::, knees together, flinching, grin")),
    DayScene("soak", "胸まで浸かる", "露天風呂", _OT_ONSEN, "upper body, from front",
             "1.6::soaking in hot spring::, 1.5::water up to chest::, arms resting on rocks, relaxed, eyes half-closed, sigh",
             "はぁ〜……極楽", outfit=_OT_SKIN, negative=_OT_NUDE_NEG,
             group=("1.6::soaking in hot spring::, 1.5::water up to chest::, arms resting on rocks, relaxed, eyes half-closed",
                    "1.6::soaking in hot spring::, 1.5::water up to chest::, arms stretched up, relaxed, grin")),
    DayScene("edge", "岩に腰掛けて涼む", "露天風呂", _OT_ONSEN, "full body, from front",
             "1.6::sitting on rock at the edge of the hot spring::, 1.5::cooling off::, legs together, knees together, hand on rock, "
             "flushed, looking at viewer", "のぼせそう", whole=True, outfit=_OT_SKIN, negative=_join(_OT_NUDE_NEG, "spread legs"),
             group=("1.6::sitting on rock at the edge of the hot spring::, 1.5::cooling off::, legs together, flushed, looking at viewer",
                    "1.6::standing in hot spring::, water up to thighs, hands on hips, confident grin")),
    DayScene("wash_back", "背中を流す", "露天風呂", "onsen washing area, wooden stool, shower, mirror, tiles, bamboo wall",
             "cowboy shot, 1.6::from side::", "1.6::sitting on wooden stool::, 1.6::washing own back with long towel::, smile",
             "背中、流してあげる", whole=True, outfit=_OT_SKIN, prop=True,
             negative=_join(_OT_NUDE_NEG, "spread legs, side by side, facing viewer"),
             group=("1.6::kneeling behind her sister::, 1.7::scrubbing sister's back with sponge::, soap on back, smile",
                    "1.6::sitting on wooden stool::, 1.6::back to her sister::, 1.5::being washed::, hugging own knees, eyes closed, happy")),
    DayScene("night", "夜の露天風呂でお酒", "夜",
             "outdoor hot spring at night, rotenburo, rocks, stone lanterns, starry sky, full moon, wooden tray floating with sake",
             "upper body, from front",
             "1.6::soaking in hot spring::, water up to chest, 1.5::holding sake cup::, flushed, tipsy smile, looking at viewer",
             "月がきれい……", outfit=_OT_SKIN, negative=_OT_NUDE_NEG,
             group=("1.6::soaking in hot spring::, water up to chest, 1.5::holding sake cup::, flushed, tipsy smile, looking at viewer",
                    "1.6::soaking in hot spring::, water up to chest, 1.5::leaning on sister's shoulder::, tipsy, eyes half-closed")),
    DayScene("futon", "はだけた浴衣で布団", "夜", "japanese room at night, futon, tatami, dim lamp light, shoji", "full body, from above",
             "1.6::lying on futon on stomach::, chin on hands, kicking feet, smile, looking at viewer", "まだ寝ないよ〜",
             dressed=_OT_LOOSE, chest=False, negative=_join(_OT_NUDE_NEG, "spread legs"),
             group=("1.6::lying on futon::, sleeping, closed eyes, relaxed, arm above head",
                    "1.6::lying on futon on stomach::, chin on hands, kicking feet, grin, looking at viewer")),
    DayScene("morning", "朝風呂で山を眺める(後ろ姿)", "翌朝",
             "outdoor hot spring, morning, sunrise, clear air, autumn leaves, mountains view, bright sunlight", f"cowboy shot, {_OT_BACK}",
             "1.6::standing in hot spring::, water up to thighs, 1.5::back to viewer::, bare back, bare ass, stretching arms up, "
             "looking at mountains", "いい朝……", chest=False, outfit=_OT_SKIN, negative=_OT_BACK_NEG,
             group=("1.6::standing in hot spring::, water up to thighs, 1.5::back to viewer::, bare back, bare ass, stretching arms up",
                    "1.6::standing in hot spring::, water up to thighs, 1.5::back to viewer::, bare back, bare ass, "
                    "arm around sister's waist")),
    DayScene("fours_pov", "四つん這い(POV)", "四つん這い", _OT_ROCKS,
             "1.8::pov::, 1.7::from behind::, 1.6::ass focus::, 1.5::crotch focus::, 1.4::from above::, close-up",
             f"{_OT_FOURS}, 1.5::looking back over shoulder::, looking at viewer, blush, smile", "……見てる?",
             outfit=_join(_OT_CROTCH, "bare ass", _OT_SKIN), negative=_OT_FOURS_NEG),
    DayScene("fours_under", "四つん這い(体の真下から見上げる)", "四つん這い", _OT_ROCKS,
             "1.8::from below::, 1.7::crotch focus::, 1.6::view from between legs looking up::, 1.5::low angle::",
             f"{_OT_FOURS}, looking down at viewer, blush", "どこから見てるの!",
             outfit=_join(_OT_CROTCH, "bare ass", _OT_SKIN), negative=_OT_FOURS_NEG),
    DayScene("fours_rear", "四つん這い(後ろの低い位置から)", "四つん這い", _OT_ROCKS,
             "1.8::from behind::, 1.7::from below::, 1.6::worm's eye view::, 1.7::crotch focus::, 1.6::ass above viewer::",
             f"{_OT_FOURS}, 1.5::looking back over shoulder::, smug grin", "ふふん",
             outfit=_join(_OT_CROTCH, "bare ass", _OT_SKIN),
             negative=_join(_OT_FOURS_NEG, "1.8::upside-down::, 1.7::looking through legs::, face between legs, from front")),
) + tuple(
    DayScene(f"{pose}_{face}", f"{pose_label}({face_label})", "座りポーズ", _OT_ROCKS, "full body, from front",
             f"{action}, {face_tags}", line, outfit=_join(_OT_CROTCH, _OT_SKIN), negative=_OT_POSE_NEG)
    for pose, pose_label, action in (
        ("wariza", "女の子座り", "1.7::wariza::, 1.6::sitting on wet rocks::, knees apart, hands on floor between legs, leaning forward slightly"),
        ("mlegs", "M字開脚", "1.8::m legs::, 1.6::spread legs::, sitting on wet rocks, knees up, leaning back on hands"),
    )
    for face, face_label, face_tags, line in (("tongue", "舌出し", _OT_TONGUE, "べーっ"), ("drool", "よだれ", _OT_DROOL, "はぁ……♡"))
) + (
    DayScene("duo_mlegs", "並んでM字開脚", "座りポーズ", _OT_ROCKS, "full body, from front",
             f"1.8::m legs::, 1.6::spread legs::, sitting on wet rocks, leaning back on hands, {_OT_TONGUE}", "せーの",
             outfit=_join(_OT_CROTCH, _OT_SKIN), negative=_OT_POSE_NEG, group_only=True, layout="1.5::sitting side by side::",
             group=(f"1.8::m legs::, 1.6::spread legs::, sitting on wet rocks, leaning back on hands, {_OT_TONGUE}",
                    f"1.8::m legs::, 1.6::spread legs::, sitting on wet rocks, leaning back on hands, {_OT_DROOL}")),
)

# ---- 牧場の乳搾り(milk_farm。柚木あいり・りこ姉妹 2026-12-12 の試し描きから作った) ----
#
# 前半は服を着て前屈みになり、首元から谷間・垂れた胸の間からおへそが見える絵(乳首は出さない)。服はキャラの順に
# ゆるいTシャツ・タンクトップ({mf_tee})。次に牧場で牛の乳搾り(2人以上なら全員で1コマ)と、牛柄ビキニのトップを
# ずらして自分の乳搾り。搾乳器は四つん這い(膝をつく / 膝を伸ばした熊歩き)を横・斜め前・後ろ・POV・真下から。
# 尻尾はビキニのボトムに付け、付け根はお尻の真ん中(下に垂らすと股の前から出たので、尾てい骨から生える・
# ボトムの上の真ん中、と書く)。ボトムを脱いだあとは尾てい骨から生える尻尾で、股は featureless のなめらかな丸み。
# がに股・中腰(バレーボールの守備の構えくらい。しゃがみ込みは打ち消す)は手の位置(腰・膝・後頭部)と画角を変え、
# 片手のOKサインを顔の前に・舌出し・よだれ版も。最後は後片付けと、ビキニを脱いで私服に着替える流れ({mf_*})。
# 後ろ姿は正面の参照に引っ張られて振り返りやすい。振り返らない絵は back of head と、振り返り・顔の打ち消しで書く。
_MF_BARN = "barn, hay on floor, wooden stalls, warm sunlight through slats"
_MF_FARM = "outdoors, farm, barn, hay, wooden fence, dairy cow, sunny day"
_MF_ROOM = "farm changing room, wooden lockers, wooden bench, towel, window light, barn door"
_MF_FARM_WEAR, _MF_TEE, _MF_BRA, _MF_PANTIES = "{mf_farm}", "{mf_tee}", "{mf_bra}", "{mf_panties}"
_MF_TOP, _MF_SKIRT, _MF_CASUAL = "{mf_top}", "{mf_skirt}", "{mf_casual}"
_MF_LOOKS = (
    ("1.5::denim overalls::, white t-shirt, rubber boots, bandana", "1.5::oversized white t-shirt::, loose collar, pajama shorts",
     "white lace", "white turtleneck sweater", "1.4::long pleated skirt::", "1.5::beige trench coat::, brown ankle boots"),
    ("1.5::denim overall shorts::, black t-shirt, rubber boots, cap", "1.5::loose white tank top::, deep scoop neck, wide armholes, shorts",
     "black lace", "grey hoodie", "1.4::black pleated mini skirt::, black tights", "1.5::black leather jacket::, white sneakers"),
    ("1.5::denim overalls::, red plaid shirt, rubber boots, straw hat", "1.5::oversized black t-shirt with wide crew neck::, short shorts",
     "pink lace", "cream knit sweater", "1.4::brown long skirt::", "1.5::navy duffle coat::, loafers"),
    ("1.5::denim overall shorts::, yellow t-shirt, rubber boots, bandana", "1.5::loose grey tank top::, deep scoop neck, wide armholes, shorts",
     "light blue lace", "white blouse", "1.4::denim mini skirt::", "1.5::khaki jacket::, ankle boots"),
)
MILK_FARM_WARDROBES: tuple[dict[str, str], ...] = tuple(
    {_MF_FARM_WEAR: farm, _MF_TEE: tee, _MF_BRA: f"1.6::{lace} bra::", _MF_PANTIES: f"1.5::{lace} panties::",
     _MF_TOP: top, _MF_SKIRT: skirt, _MF_CASUAL: _join(coat, top, skirt)}
    for farm, tee, lace, top, skirt, coat in _MF_LOOKS)

MILK_FARM_PARTS = ("前屈み", "乳搾り", "搾乳器", "牛しっぽ", "ボトムなし", "がに股", "中腰", "後片付け", "着替え")
_MF_CLOTHED_NEG = "nipples, nude, see-through, kiss, extra arms, text, logo"
_MF_NUDE_NEG = ("2::pussy::, 1.9::vulva::, 1.9::labia::, 1.8::anus::, 1.9::clitoris::, 1.8::cameltoe::, pubic hair, spread pussy, "
                "pussy juice, mosaic censoring, panties aside, wedgie, hand on crotch, covering crotch, kiss, yuri, groping, "
                "extra arms, extra legs")
_MF_CROTCH = "1.9::featureless crotch::, 1.7::smooth crotch::, 1.5::round crotch::, barbie doll crotch"
_MF_COW = "cow ears headband, cow bell collar"
_MF_TAIL = ("1.8::cow tail::, 1.8::tail base at the center of the buttocks::, 1.7::tail growing from tailbone::, "
            "1.6::tail attached to the top center of bikini bottom::, tail with black tuft at the end")
_MF_BARE_TAIL = "1.8::cow tail::, 1.7::cow tail growing from tailbone::, tail with black tuft at the end"
_MF_MILK = "1.6::lactation::, breast milk"
_MF_BIKINI = _join("1.5::cow print bikini top pulled down::, 1.5::cow print bikini bottom::", _MF_COW, _MF_MILK)
_MF_BIKINI_TAIL = _join(_MF_BIKINI, _MF_TAIL)
# ボトムなし(トップはずらしたまま)。下着・ボトムを打ち消す
_MF_BARE = _join("1.5::cow print bikini top pulled down::", _MF_COW, _MF_MILK, _MF_BARE_TAIL, "1.6::no panties::, bottomless")
_MF_BARE_NEG = _join(_MF_NUDE_NEG, "1.6::bikini bottom::, panties")
_MF_WORN = "1.5::cow print bikini::, cow print bikini top, cow print bikini bottom, cow ears headband, cow bell collar, barefoot"
_MF_PUMP = ("1.7::milking machine::, 1.7::suction cups attached to nipples::, 1.6::milking cups on breasts::, "
            "1.5::tubes connected to milk can::, milk flowing through clear tubes, metal milk can on floor")
_MF_FOURS = _join("1.8::on all fours::, 1.6::hanging breasts::", _MF_PUMP)
_MF_LEGS = _join("1.8::on hands and feet::, 1.8::legs straight::, 1.7::knees straight off the ground::, 1.6::hips raised high::, "
                 "1.6::bent over with hands flat on floor::, bear crawl pose, 1.6::hanging breasts::", _MF_PUMP)
_MF_LEGS_NEG = _join(_MF_NUDE_NEG, "2::kneeling::, 1.8::knees on floor::, on knees, bent knees, squatting, standing, sitting")
_MF_FACE = "heavy blush, half-closed eyes, embarrassed smile"
_MF_BACK_NEG = _join(_MF_NUDE_NEG, "1.6::from front::, front view, navel")
_MF_AWAY_NEG = _join(_MF_BACK_NEG, "1.8::looking back::, looking at viewer, face, eyes")
_MF_GANI = _join("1.8::bowlegged pose::, 1.8::standing with knees bent outward::, 1.7::wide stance::, 1.6::half squat::, "
                 "1.6::knees apart, feet apart::", _MF_PUMP)
_MF_HALF = _join("1.8::half squat::, 1.8::bowlegged pose::, 1.7::knees pointing outward::, 1.6::toes pointing outward::, "
                 "1.5::wide stance::, 1.5::leaning forward slightly::, hips back, standing", _MF_PUMP)
_MF_STAND_NEG = _join(_MF_BARE_NEG, "1.6::squatting::, deep squat, sitting, kneeling, all fours, lying, straight legs, legs together, "
                      "knees together, pigeon-toed")
_MF_HANDS = (("hip", "腰に手", "1.5::hands on hips::"), ("knee", "膝に手", "1.5::hands on knees::"),
             ("head", "後頭部に手", "1.6::hands behind head::, armpits"))
_MF_OK = "1.7::ok sign::, 1.6::hand in front of face::, one hand making ok sign in front of mouth, other hand on hip"
_MF_DEEP = ("1.8::downblouse::, 1.7::view down shirt::, 1.8::hanging breasts::, 1.7::breasts hanging down apart::, "
            "1.7::wide gap between breasts::, 1.7::navel visible through the gap::, 1.6::shirt hanging down from body::, no bra")
_MF_DEEP_NEG = ("2::nipples::, 1.8::areolae::, nipple slip, nipple peek, nude, topless, bare breasts, see-through, bra, kiss, "
                "extra arms, text, logo, from below, breasts together")


_MF_DUO_BARN = "1.7::inside a wooden barn::, 1.6::hay bales and wooden stalls behind them::, warm sunlight through slats"
_MF_KNEEL = ("1.6::kneeling::, 1.7::milking machine::, 1.7::suction cups attached to nipples::, tubes running to milk cans, "
             "1.6::lactation::, milk flowing through clear tubes")
_MF_DUO_NEG = _join(_MF_NUDE_NEG, "3girls, cow, animal, standing, all fours, 1.6::white background::, simple background, "
                    "thighhighs, cow print legwear, elbow gloves")


def _mf_bare(key: str, label: str, part: str, framing: str, action: str, line: str, negative: str = _MF_BARE_NEG,
             stage: str = _MF_BARN) -> DayScene:
    """ボトムを脱いだ牛柄ビキニの1人の場面(股は featureless)"""
    return DayScene(key, label, part, stage, framing, action, line, dressed=_MF_BARE, outfit=_MF_CROTCH, negative=negative)


MILK_FARM_SCENES: tuple[DayScene, ...] = (
    DayScene("bend_cleavage", "前屈みで胸元の谷間", "前屈み", "cafe, wooden table, latte, warm light, window",
             "upper body, 1.4::from above::, front view",
             "1.5::leaning over table::, 1.7::cleavage::, 1.6::downblouse::, 1.5::view down the neckline::, breasts hanging, "
             "gentle smile, looking at viewer", "どうぞ", dressed=_MF_TEE, chest=False,
             negative=_join(_MF_CLOTHED_NEG, "topless, bare breasts, from below")),
    DayScene("bend_deep", "胸が垂れて間からおへそ", "前屈み", "bedroom, morning light, bed", "upper body, front view",
             f"1.5::bending over toward viewer::, hands on knees, {_MF_DEEP}, 1.6::from above::, looking up at viewer, smile",
             "……見えてる?", dressed=_MF_TEE, chest=False, negative=_MF_DEEP_NEG),
    DayScene("bend_fours", "四つん這いで胸元", "前屈み", "bedroom, on bed, white sheets, morning light", "upper body",
             f"1.8::on all fours::, 1.7::from above::, 1.5::face toward viewer::, {_MF_DEEP}, looking up at viewer, smile",
             "おはよ", dressed=_MF_TEE, chest=False, negative=_join(_MF_DEEP_NEG, "standing straight")),
    DayScene("bend_bow", "深いお辞儀", "前屈み", "living room, wooden floor, daylight", "upper body",
             f"1.8::deep bow::, 1.7::bowing at 90 degrees::, 1.6::upper body parallel to floor::, 1.7::from above::, front view, "
             f"{_MF_DEEP}, looking up at viewer", "よろしくお願いします", dressed=_MF_TEE, chest=False,
             negative=_join(_MF_DEEP_NEG, "standing straight")),
    DayScene("cow_milk", "牛の乳搾り", "乳搾り", _MF_FARM, "full body, from side",
             "1.6::milking a cow::, sitting on small wooden stool, hands on cow udder, metal bucket under cow, milk squirting into bucket, "
             "gentle smile, looking at viewer", "上手でしょ?", dressed=_MF_FARM_WEAR, chest=False,
             negative=_join(_MF_CLOTHED_NEG, "cleavage"),
             group=("1.6::milking a cow::, sitting on small wooden stool, hands on cow udder, metal bucket under cow, gentle smile",
                    "1.5::crouching beside sister::, watching, excited, open mouth, holding milk bottle")),
    DayScene("self_milk", "自分の乳搾り", "乳搾り", "barn, hay, wooden wall, warm sunlight", "cowboy shot, from front",
             "1.7::milking own breast::, 1.6::squeezing own breast::, 1.5::milk spraying from nipple::, 1.5::milk dripping into glass bottle::, "
             f"holding glass milk bottle under breast, {_MF_FACE}, looking at viewer", "んっ……", dressed=_MF_BIKINI,
             negative=_MF_NUDE_NEG),
    DayScene("pump_fours", "四つん這いで搾乳器", "搾乳器", _MF_BARN, "full body, 1.6::from side::",
             f"{_MF_FOURS}, {_MF_FACE}, looking at viewer", "もう少し……", dressed=_MF_BIKINI,
             negative=_join(_MF_NUDE_NEG, "standing, sitting")),
) + tuple(
    DayScene(f"pump_legs_{view}", f"膝を伸ばして搾乳器({label})", "搾乳器", _MF_BARN, framing,
             f"{_MF_LEGS}, {_MF_FACE}, {look}", line, dressed=_MF_BIKINI, negative=_join(_MF_LEGS_NEG, extra))
    for view, label, framing, look, line, extra in (
        ("side", "横から", "full body, 1.7::from side::, side view", "looking at viewer", "ふぅ……", ""),
        ("diag", "斜め前から", "full body, 1.6::three-quarter view::, 1.5::from front and side::, 1.3::from above::",
         "looking at viewer", "見ないで……", ""),
        ("rear", "お尻側から", "full body, 1.8::from behind::, 1.6::ass focus::, 1.4::from below::, hanging breasts visible between legs",
         "looking back over shoulder", "えへへ", "from front"),
        ("pov", "正面のPOV", "1.8::pov::, 1.7::from front::, 1.6::from above::, face and breasts close to viewer, "
         "legs straight behind her, hips raised in background", "looking up at viewer", "いっぱい出たよ", "from behind, from side"),
        ("below", "正面の真下から", "1.8::from below::, 1.7::from front::, 1.6::worm's eye view::, hanging breasts above viewer, "
         "legs straight in background", "looking down at viewer", "下から!?", "from behind, from side"),
    )
) + (
    # 2人以上なら並んで(1人なら飛ばす)。2人の四つん這いは白背景・横を向かない絵になりやすいので、膝をつく姿勢で
    # 牛舎を場所の先頭に書く。立って自分の乳搾りと、膝をついた搾乳器を8つの画角で
    DayScene("duo_self", "並んで自分の乳搾り", "乳搾り", "barn, hay, wooden wall, warm sunlight", "cowboy shot, from front",
             "", "いっしょに搾ろ", dressed=_MF_BIKINI, negative=_join(_MF_NUDE_NEG, "all fours, kneeling"),
             group=("1.7::milking own breast::, 1.6::squeezing own breast::, 1.6::lactation::, milk dripping into glass bottle, "
                    f"holding glass milk bottle under breast, {_MF_FACE}, looking at viewer",
                    "1.7::milking own breast::, 1.6::squeezing own breast::, 1.6::lactation::, milk spraying from nipple, "
                    "holding glass milk bottle, grin, looking at viewer"),
             layout="1.6::standing side by side::", group_only=True),
) + tuple(
    DayScene(f"duo_kneel_{view}", f"並んで膝をついて搾乳器({label})", "搾乳器", _MF_DUO_BARN, framing, "", line,
             dressed=_MF_BIKINI, negative=_join(_MF_DUO_NEG, _MF_AWAY_NEG if away else (_MF_BACK_NEG if back else "")),
             group=(f"{_MF_KNEEL}, {'' if back else 'hands on thighs, '}{'' if away else 'heavy blush, gentle smile, '}{look}",
                    f"{_MF_KNEEL}, {'' if back else 'peace sign, '}{'' if away else 'grin, '}{look}"),
             layout="1.6::kneeling side by side::", group_only=True)
    for view, label, framing, look, back, away, line in (
        ("front_above", "前の上から", "cowboy shot, from front, 1.6::from above::", "looking up at viewer", False, False, "いっぱい出るね"),
        ("front_below", "前の下から", "cowboy shot, from front, 1.6::from below::", "looking down at viewer", False, False, "見上げないで"),
        ("diag_above", "斜め前の上から", "cowboy shot, 1.6::three-quarter view::, 1.5::from side::, 1.6::from above::",
         "looking up at viewer", False, False, "えへへ"),
        ("diag_below", "斜め前の下から", "cowboy shot, 1.6::three-quarter view::, 1.5::from side::, 1.6::from below::",
         "looking at viewer", False, False, "まだかな"),
        ("back_above_look", "後ろの上から(振り返り)", "full body, 1.8::from behind::, 1.6::from above::, 1.5::ass focus::",
         "looking back over shoulder", True, False, "後ろから?"),
        ("back_above_away", "後ろの上から(振り返りなし)",
         "full body, 1.8::from behind::, 1.6::from above::, 1.5::ass focus::, 1.6::back of head::", "1.6::facing away::", True, True, "……"),
        ("back_below_look", "後ろの下から(振り返り)", "full body, 1.8::from behind::, 1.6::from below::, 1.5::ass focus::",
         "looking back over shoulder", True, False, "下から見てる?"),
        ("back_below_away", "後ろの下から(振り返りなし)",
         "full body, 1.8::from behind::, 1.6::from below::, 1.5::ass focus::, 1.6::back of head::", "1.6::facing away::", True, True, "……"),
    )
) + (
    DayScene("tail_rear", "ビキニに尻尾(後ろから)", "牛しっぽ", _MF_BARN, "full body, 1.8::from behind::, 1.5::ass focus::",
             "1.6::standing::, looking back over shoulder, hand on hip, smile", "しっぽ、似合う?", dressed=_MF_BIKINI_TAIL,
             negative=_join(_MF_NUDE_NEG, "from front")),
    DayScene("tail_mlegs", "ビキニでM字開脚", "牛しっぽ", _MF_BARN, "full body, from front",
             f"1.8::m legs::, 1.7::spread legs::, 1.6::sitting on hay::, knees up, leaning back on hands, {_MF_PUMP}, tail on the hay, "
             f"{_MF_FACE}, looking at viewer", "……どう?", dressed=_MF_BIKINI_TAIL, negative=_join(_MF_NUDE_NEG, "standing, all fours")),
    _mf_bare("bare_mlegs", "ボトムを脱いでM字開脚", "ボトムなし", "full body, from front",
             f"1.8::m legs::, 1.7::spread legs::, 1.6::sitting on hay::, knees up, leaning back on hands, {_MF_PUMP}, "
             f"{_MF_FACE}, looking at viewer", "脱いじゃった", _join(_MF_BARE_NEG, "standing, all fours")),
    _mf_bare("bare_fours_front", "ボトムなしで四つん這い(前から)", "ボトムなし", "full body, from front, 1.3::from above::",
             f"{_MF_LEGS}, {_MF_FACE}, looking at viewer", "こっち見て", _join(_MF_LEGS_NEG, "1.6::bikini bottom::, panties")),
    _mf_bare("bare_fours_rear", "ボトムなしで四つん這い(後ろから)", "ボトムなし",
             "full body, 1.8::from behind::, 1.6::ass focus::, 1.4::from below::",
             f"{_MF_LEGS}, looking back over shoulder, smug grin", "ふふっ", _join(_MF_LEGS_NEG, "1.6::bikini bottom::, panties, from front")),
    _mf_bare("prone_flat", "うつ伏せで脚を開く", "ボトムなし", "full body, 1.7::from behind::, 1.4::from above::, 1.5::ass focus::",
             "1.8::lying on stomach::, 1.7::spread legs::, 1.6::legs apart::, on hay, cheek on folded arms, "
             "milking tubes trailing from under her chest, looking back over shoulder", "ちょっと休憩",
             _join(_MF_BARE_NEG, "standing, all fours, kneeling, sitting")),
    _mf_bare("prone_bale", "干し草の上でうつ伏せ", "ボトムなし", "full body, 1.6::from side::, 1.3::from behind::",
             "1.8::lying on stomach on a hay bale::, 1.7::spread legs::, legs hanging off the bale, "
             f"1.7::breasts hanging over the edge of the hay bale::, {_MF_PUMP}, {_MF_FACE}, looking at viewer", "ここ、ふかふか",
             _join(_MF_BARE_NEG, "standing, all fours, kneeling, sitting")),
    _mf_bare("bale_pov", "干し草の上を後ろからPOV(後頭部だけ)", "ボトムなし",
             "1.8::pov::, 1.8::from behind::, 1.7::ass focus::, 1.5::from above::, 1.6::back of head::",
             "1.8::lying on stomach on a hay bale::, 1.7::spread legs::, legs hanging off the bale, 1.6::facing away::, "
             "hair spread on back", "……", _join(_MF_AWAY_NEG, "standing, all fours, kneeling, sitting")),
) + tuple(
    _mf_bare(f"gani_{view}", f"がに股({label})", "がに股", framing, f"{_MF_GANI}, hands on knees, {face}, {look}", line,
             _join(_MF_STAND_NEG if view.startswith("front") else _MF_BACK_NEG, "sitting, kneeling, all fours, lying, legs together",
                   "1.6::bikini bottom::, panties", extra))
    for view, label, framing, face, look, line, extra in (
        ("front", "正面", "full body, from front", _MF_FACE, "looking at viewer", "こう……?", ""),
        ("front_low", "正面の下から", "full body, from front, 1.5::from below::", _MF_FACE, "looking down at viewer", "ちょっと恥ずかしい", ""),
        ("back", "後ろから", "full body, 1.8::from behind::, back view, 1.5::ass focus::", "blush, smile",
         "looking back over shoulder", "見えてる?", ""),
        ("back_low", "後ろの下から見上げる", "full body, 1.8::from behind::, back view, 1.7::from below::, worm's eye view, 1.6::ass focus::",
         "blush, smile", "looking back down at viewer over shoulder", "下から見てるでしょ", ""),
        ("under", "真下から股を覗く", "full body, 1.8::from directly below::, 1.7::view from between legs::, 1.6::crotch focus::, "
         "1.6::ass focus::, extreme foreshortening, from behind, looking up", "blush, smile",
         "looking down between legs at viewer, upside-down face visible between thighs", "どこ見てるの!", ""),
    )
) + tuple(
    _mf_bare(f"half_{hand}_{view}", f"中腰のがに股({hand_label}・{label})", "中腰", framing,
             f"{_MF_HALF}, {hand_tags}, {_MF_FACE}, {look}", line, _join(_MF_STAND_NEG, extra))
    for hand, hand_label, hand_tags in _MF_HANDS
    for view, label, framing, look, line, extra in (
        ("above", "上からのPOV", "1.6::pov::, 1.7::from above::, full body", "looking up at viewer", "構え!", ""),
        ("below", "下からのPOV", "1.6::pov::, 1.7::from below::, full body", "looking down at viewer", "いつでもどうぞ", ""),
        ("diag", "斜め前から", "full body, 1.6::three-quarter view::, 1.5::from side::, angled front view, 1.3::from below::",
         "looking at viewer", "えへへ", "from behind, back view"),
        ("diagabove", "斜め前の上から", "full body, 1.6::three-quarter view::, 1.5::from side::, angled front view, "
         "1.7::from above::, high angle", "looking up at viewer", "見下ろさないで", "from behind, back view"),
        ("rear", "後ろの低い位置から", "full body, 1.7::from behind::, 1.4::from below::, 1.5::ass focus::",
         "looking back over shoulder", "ふふん", "from front"),
    )
) + tuple(
    _mf_bare(f"ok_{face}", f"顔の前でOKサイン({face_label})", "中腰", "full body, from front, 1.3::from below::",
             f"{_MF_HALF}, {_MF_OK}, {face_tags}, looking at viewer", line,
             _join(_MF_STAND_NEG, "from behind, back view, peace sign, v", "closed mouth" if face != "smile" else ""))
    for face, face_label, face_tags, line in (
        ("smile", "笑顔", _MF_FACE, "オッケー♪"),
        ("tongue", "舌出し", "heavy blush, 1.6::tongue out::, open mouth, half-closed eyes", "べーっ"),
        ("drool", "よだれ", "heavy blush, 1.6::drooling::, 1.5::saliva trail::, tongue out, open mouth, half-closed eyes", "はぁ……♡"),
    )
) + (
    DayScene("clean_wash", "搾乳カップを洗う", "後片付け", _MF_BARN.replace("wooden stalls", "wooden stalls, milking machine, metal milk cans"),
             "full body, from side", "1.6::washing milking machine cups in a bucket::, rubber gloves, cheerful", "きれいにしなきゃ",
             dressed=_MF_WORN, chest=False, negative=_MF_CLOTHED_NEG,
             group=("1.6::washing milking machine cups in a bucket::, rubber gloves, cheerful",
                    "1.6::rinsing tubes with a hose::, splashing water, grin")),
    DayScene("clean_cans", "牛乳缶を運ぶ", "後片付け", _MF_BARN, "full body, from front",
             "1.6::carrying two metal milk cans::, walking, slight sweat", "重〜い", dressed=_MF_WORN, chest=False,
             negative=_MF_CLOTHED_NEG,
             group=("1.6::carrying two metal milk cans::, walking, slight sweat", "1.6::carrying a metal milk can::, walking, grin")),
    DayScene("untie_top", "ビキニの紐をほどく(後ろから)", "着替え", _MF_ROOM, "upper body, 1.6::from behind::, back view",
             "1.7::untying bikini top strings behind back::, hands behind back, looking back over shoulder, blush", "着替えよっと",
             dressed=_MF_WORN, chest=False, negative=_MF_CLOTHED_NEG),
    DayScene("top_off", "トップを脱ぐ", "着替え", _MF_ROOM, "cowboy shot, from front",
             "1.7::taking off bikini top::, 1.6::holding bikini top in one hand away from body::, 1.5::topless::, blush, smile",
             "ふぅ", dressed="topless, 1.5::cow print bikini bottom::, cow ears headband, barefoot",
             negative=_join(_MF_NUDE_NEG, "1.5::bikini top::, covering breasts, hand bra")),
    DayScene("bottom_down_back", "ボトムを下ろす(後ろから)", "着替え", _MF_ROOM, "full body, 1.7::from behind::, 1.5::ass focus::",
             "1.7::pulling down bikini bottom::, 1.6::bent forward::, bikini bottom around thighs, looking back, blush", "見ないでね",
             dressed="topless, 1.5::cow print bikini bottom pulled down to thighs::", outfit=_MF_CROTCH, negative=_MF_NUDE_NEG),
    DayScene("bottom_down_front", "ボトムを下ろす(正面)", "着替え", _MF_ROOM, "full body, from front",
             "1.7::pulling down bikini bottom::, bikini bottom at knees, leaning forward, embarrassed", "……",
             dressed="topless, 1.5::cow print bikini bottom pulled down to knees::", outfit=_MF_CROTCH, negative=_MF_NUDE_NEG),
    DayScene("step_out", "片足を抜く", "着替え", _MF_ROOM, "full body, from side",
             "1.7::stepping out of bikini bottom::, standing on one leg, one knee raised, bikini bottom around one ankle, "
             "hand on locker for balance, blush", "よいしょ", outfit=_join(_MF_CROTCH, "1.4::cow print bikini bottom around ankle::"),
             prop=True, negative=_MF_NUDE_NEG),
    DayScene("acc_off", "牛耳カチューシャを外す", "着替え", _MF_ROOM, "full body, from front",
             "1.6::taking off cow ears headband::, both hands on head, standing, relaxed smile", "おしまい",
             outfit=_join(_MF_CROTCH, "cow ears headband, cow bell collar, barefoot"), prop=True,
             negative=_join(_MF_NUDE_NEG, "panties, bikini bottom")),
    DayScene("panties_on", "ショーツをはく", "着替え", _MF_ROOM, "full body, from front",
             "1.7::putting on panties::, 1.6::standing on one leg::, pulling panties up one leg, leaning forward, blush", "えっと……",
             dressed=f"topless, {_MF_PANTIES} around thighs", outfit=_MF_CROTCH, negative=_MF_NUDE_NEG),
    DayScene("bra_on", "ブラのホックを留める(後ろから)", "着替え", _MF_ROOM, "cowboy shot, 1.6::from behind::, back view",
             "1.7::hooking bra behind back::, hands behind back, looking back over shoulder, smile", "んしょ",
             dressed=_join(_MF_BRA, _MF_PANTIES, "matching underwear, lingerie"), chest=False, negative=_MF_CLOTHED_NEG),
    DayScene("sweater_on", "トップスを頭からかぶる", "着替え", _MF_ROOM, "cowboy shot, from front",
             "1.7::pulling top over head::, arms raised, face half hidden by clothes, midriff", "ぷはっ",
             dressed=_join(_MF_BRA, _MF_PANTIES, f"{_MF_TOP} half on"), chest=False, negative=_MF_CLOTHED_NEG),
    DayScene("skirt_on", "スカートをはく", "着替え", _MF_ROOM, "full body, from side",
             "1.7::pulling up skirt::, stepping into skirt, hands at waist, top already on", "あとはこれ",
             dressed=_join(_MF_TOP, _MF_SKIRT), chest=False, negative=_MF_CLOTHED_NEG),
    DayScene("dressed", "着替え終わり", "着替え", _MF_BARN, "full body, from front",
             "1.6::holding a glass milk bottle::, standing at barn door, smile, ready to go home, waving", "また来ようね",
             dressed=_MF_CASUAL, chest=False, negative=_MF_CLOTHED_NEG,
             group=("1.6::holding a glass milk bottle::, standing at barn door, smile, waving",
                    "1.6::holding a glass milk bottle::, standing at barn door, grin, peace sign")),
)



# ---- かゆい日のポーズ集(itchy_poses)。柚木あいり・りこ(2026-12-12)の試作から作った ----
# 中腰のがに股(膝を外へ)を後ろから → お尻を指が食い込むほど掴む → スカートを捲ってから掴む(後ろの下からも) →
# お尻が痒くて掻く → 股下の丸み(お尻の下のカーブ)を掻く(後ろから・手を後ろに回して前から) → 手を前にして股を掻く /
# 股の丸みを掴む(服の上から) → 中腰・しゃがみ・四つん這い・仰向け・M字開脚・うつ伏せ → 下着の中に手を入れる・
# ずらす・脱ぐ → 股を隠さない → ショーツを片足に巻き付ける(「ずらす」はモデルが下着で覆ったままにするので、
# 片足に巻き付けて股を見せる)・手で股下の丸みを覆う → 股にフォーカス(M字開脚・しゃがみ・突っ伏し) →
# 突っ伏し(顔を伏せた四つん這い)を後ろから振り返らずに(真後ろの上から・下から) → 突っ伏しでお尻を掴む →
# 突っ伏しを真正面の上から(顔あり/なし、股を掻く/お尻を掴む)。
# 掻くのは scratching のタグだけ(fingering・自慰は打ち消す)。股は featureless で、性器・肛門は描かない。
# 掻く手は股から逃げやすい(下腹・腰へ)。hand on stomach / hip を打ち消して股に寄せる。乳首は出さない。
_IP_BEACH = "outdoors, beach, blue sky, ocean, white sand, sunlight"
_IP_GYM = "indoors, gym, training mats, mirrors, bright lighting"
_IP_ROOM = "indoors, bedroom, bed, curtains, warm light"
_IP_STREET = "outdoors, city street, crosswalk, buildings, daytime"
_IP_OFFICE = "indoors, office, desks, windows, daytime"
_IP_MORNING = "indoors, bedroom, morning, messy bed, sunlight through curtains"
_IP_KITCHEN = "indoors, kitchen, stove, fridge, daytime"
_IP_LIVING = "indoors, living room, sofa, television, evening"
_IP_SLOTS = ("bikini", "gym", "lace", "street", "office", "roomskirt", "bskirt", "tee", "panties", "kitchen", "lounge", "pencil")
_IP_LOOKS = (
    ("1.5::white bikini::, side-tie bikini bottom", "1.5::white sports bra::, 1.5::grey bike shorts::, sneakers",
     "1.6::white lace bra::, 1.5::white lace panties::, barefoot",
     "1.5::white blouse::, 1.5::beige pleated mini skirt::, 1.5::white panties::, loafers",
     "1.5::white blouse::, 1.5::navy flared mini skirt::, 1.5::white lace panties::, black thighhighs, high heels",
     "1.5::pink knit sweater::, 1.5::white frilled mini skirt::, 1.5::pink panties::, barefoot",
     "1.5::white bikini top::, 1.5::white frilled bikini skirt::, white bikini bottom",
     "1.5::oversized white t-shirt::, barefoot, messy hair", "1.5::white panties::",
     "1.5::pink apron::, 1.5::white tank top::, 1.5::denim short shorts::, barefoot",
     "1.5::white camisole::, 1.5::pink lounge shorts::, barefoot",
     "1.5::white blouse::, 1.5::navy pencil skirt::, black pantyhose, high heels"),
    ("1.5::black bikini::, side-tie bikini bottom", "1.5::black sports bra::, 1.5::black bike shorts::, sneakers",
     "1.6::black lace bra::, 1.5::black lace panties::, barefoot",
     "1.5::grey hoodie::, 1.5::black pleated mini skirt::, 1.5::black panties::, black thighhighs, sneakers",
     "1.5::black blouse::, 1.5::grey flared mini skirt::, 1.5::black lace panties::, high heels",
     "1.5::white crop top::, 1.5::red plaid mini skirt::, 1.5::black panties::, barefoot",
     "1.5::black bikini top::, 1.5::black frilled bikini skirt::, black bikini bottom",
     "1.5::oversized grey t-shirt::, barefoot, messy hair", "1.5::black panties::",
     "1.5::black apron::, 1.5::black tank top::, 1.5::grey dolphin shorts::, barefoot",
     "1.5::grey hoodie::, 1.5::black panties::, barefoot",
     "1.5::black blouse::, 1.5::grey pencil skirt::, high heels"),
    ("1.5::pink bikini::, frilled bikini", "1.5::pink sports bra::, 1.5::navy bike shorts::, sneakers",
     "1.6::pink lace bra::, 1.5::pink lace panties::, barefoot",
     "1.5::cream cardigan::, 1.5::brown pleated mini skirt::, 1.5::pink panties::, loafers",
     "1.5::light pink blouse::, 1.5::black flared mini skirt::, 1.5::pink lace panties::, high heels",
     "1.5::lavender sweater::, 1.5::grey frilled mini skirt::, 1.5::lavender panties::, barefoot",
     "1.5::pink bikini top::, 1.5::pink frilled bikini skirt::, pink bikini bottom",
     "1.5::oversized pink t-shirt::, barefoot, messy hair", "1.5::pink panties::",
     "1.5::white apron::, 1.5::pink tank top::, 1.5::white short shorts::, barefoot",
     "1.5::pink camisole::, 1.5::grey lounge shorts::, barefoot",
     "1.5::pink blouse::, 1.5::black pencil skirt::, high heels"),
    ("1.5::light blue bikini::, side-tie bikini bottom", "1.5::light blue sports bra::, 1.5::black bike shorts::, sneakers",
     "1.6::light blue lace bra::, 1.5::light blue lace panties::, barefoot",
     "1.5::navy sailor-style blouse::, 1.5::navy pleated mini skirt::, 1.5::light blue panties::, loafers",
     "1.5::white shirt::, 1.5::light grey flared mini skirt::, 1.5::light blue panties::, high heels",
     "1.5::mint sweater::, 1.5::white frilled mini skirt::, 1.5::mint panties::, barefoot",
     "1.5::light blue bikini top::, 1.5::light blue frilled bikini skirt::, light blue bikini bottom",
     "1.5::oversized light blue t-shirt::, barefoot, messy hair", "1.5::light blue panties::",
     "1.5::yellow apron::, 1.5::white tank top::, 1.5::denim short shorts::, barefoot",
     "1.5::light blue camisole::, 1.5::white lounge shorts::, barefoot",
     "1.5::white blouse::, 1.5::grey pencil skirt::, high heels"),
)
ITCHY_WARDROBES: tuple[dict[str, str], ...] = tuple(
    {"{ip_" + slot + "}": tags for slot, tags in zip(_IP_SLOTS, look)} for look in _IP_LOOKS)
(_IP_BIKINI, _IP_GYMWEAR, _IP_LACE, _IP_STREETWEAR, _IP_OFFICEWEAR, _IP_ROOMSKIRT, _IP_BSKIRT, _IP_TEE, _IP_PANTIES,
 _IP_KITCHENWEAR, _IP_LOUNGE, _IP_PENCIL) = ("{ip_" + slot + "}" for slot in _IP_SLOTS)
_IP_TEE_PANTIES = _join(_IP_TEE, _IP_PANTIES)
_IP_ONE_LEG = "1.8::panties around one leg::, 1.5::panties hanging on one thigh::"
_IP_BARE = _join(_IP_TEE, "1.8::bottomless::, no shorts", _IP_ONE_LEG)

ITCHY_PARTS = ("中腰の後ろ姿", "お尻を掴む", "スカートを捲る", "お尻を掻く", "股下の丸み", "股を掻く", "いろいろな姿勢",
               "中に手を入れる", "隠さない", "片足に巻き付く", "股にフォーカス", "突っ伏し(後ろ)", "突っ伏し(前)")
_IP_ACT_NEG = ("1.9::masturbation::, 1.9::fingering::, 1.8::finger in pussy::, insertion, 1.6::aroused::, pleasure, moaning, "
               "ahegao, heart, spread pussy, 1.7::spread ass::, pulling buttocks apart")
_IP_NEG = _join("nipples, nude, topless, see-through, 1.6::cameltoe::, 1.9::pussy::, 1.8::anus::, kiss, extra arms, text, logo",
                _IP_ACT_NEG)
_IP_NUDE_NEG = _join("2::pussy::, 1.9::vulva::, 1.9::labia::, 1.9::anus::, 1.9::clitoris::, 1.8::cameltoe::, "
                     "1.7::cleft of venus::, pubic hair, pussy juice, wet, nipples, topless, see-through, kiss, extra arms, text, logo",
                     _IP_ACT_NEG)
_IP_ONE_LEG_NEG = "panties around thighs, panties around both legs"
_IP_CROTCH = "1.9::featureless crotch::, 1.7::smooth crotch::, no genitals"
_IP_AWAY_NEG = "1.8::looking back::, looking at viewer, face, eyes, profile"
_IP_STAND_NEG = "1.6::squatting::, deep squat, sitting, kneeling, all fours, lying, straight legs, knees together"
_IP_HAND_NEG = "hand on stomach, hand on belly, hand on hip"
_IP_HALF = ("1.8::half squat::, 1.8::bowlegged pose::, 1.7::knees pointing outward::, 1.6::toes pointing outward::, "
            "1.5::wide stance::, 1.5::leaning forward slightly::, hips back, standing")
_IP_GRAB = ("1.8::grabbing own ass::, 1.7::both hands on own buttocks::, 1.7::fingers sinking into soft ass::, "
            "1.6::squeezing ass::, 1.5::soft flesh bulging between fingers::")
_IP_LIFT = "1.8::skirt lift::, 1.7::skirt flipped up over hips::, 1.6::bunched up skirt at waist::, 1.6::panties visible::"
_IP_SCR = "1.6::curled fingers::, 1.5::motion lines around hand::, 1.6::itchy::, 1.3::annoyed::"
_IP_STAND = "standing, 1.3::hip shift::"
_IP_BUTT = _join(_IP_STAND, "1.8::scratching own butt::, 1.7::one hand on own buttock::, 1.6::fingernails scratching ass::", _IP_SCR)
_IP_UNDER = _join(_IP_STAND, "1.8::scratching underbutt::, 1.7::hand on lower curve of buttock::, 1.6::fingers at gluteal fold::, "
                  "1.5::underbutt::", _IP_SCR)
_IP_UNDER_FRONT = _join(_IP_STAND, "1.4::contrapposto::, 1.8::reaching behind to scratch own butt::, 1.7::one arm behind back::, "
                        "1.6::hand behind on lower buttock::, other arm hanging at side", _IP_SCR)
_IP_CROTCH_SCR = ("1.9::scratching crotch through clothes::, 1.8::hand on crotch::, 1.7::fingers between thighs over clothes::, "
                  + _IP_SCR)
_IP_CROTCH_GRAB = ("1.9::grabbing own crotch through clothes::, 1.8::hand cupping crotch::, "
                   "1.7::fingers squeezing between thighs over clothes::, 1.5::fingers sinking into soft flesh::, 1.4::itchy::, "
                   "1.3::embarrassed::")
_IP_STANDF = _join(_IP_STAND, "1.4::legs apart::")
_IP_SHIRT = "other hand lifting shirt hem, 1.5::shirt lifted above waist::"
_IP_COVER = ("1.9::hand covering crotch::, 1.8::palm cupping crotch::, 1.6::fingers curled under crotch::, "
             "1.4::fingers pressing into thighs::, 1.5::itchy::, 1.4::embarrassed::")
_IP_FACEDOWN = "1.9::top-down bottom-up::, 1.8::face down ass up::, 1.5::knees bent::, ass up, on bed"
_IP_HIDE = "1.7::face buried in bed::, 1.6::face hidden::"
_IP_REAR = "full body, 1.7::from behind::, 1.4::from below::, 1.5::ass focus::"
_IP_REAR_AWAY = _join(_IP_REAR, "1.6::back of head::, 1.7::facing away::")
_IP_LOW = "full body, 1.7::from behind::, 1.8::from below::, 1.6::worm's eye view::, 1.5::ass focus::, low angle"
_IP_COWBOY_REAR = "cowboy shot, 1.7::from behind::, 1.4::ass focus::"
_IP_COWBOY_UNDER = "cowboy shot, 1.7::from behind::, 1.3::from below::, 1.5::ass focus::, 1.4::thigh gap::"
_IP_FRONT = "cowboy shot, 1.7::from front::, 1.4::facing viewer::"
_IP_FRONT_LOW = "cowboy shot, 1.7::from front::, 1.5::from below::, low angle, 1.4::facing viewer::"
_IP_LOOK = "1.4::looking back over shoulder::, blush"
_IP_SHY = "blush, embarrassed"
_IP_CROSS = "frowning, annoyed expression, blush"


def _ip(key: str, label: str, part: str, stage: str, framing: str, action: str, line: str, dressed: str,
        negative: str = "", bare: bool = False) -> DayScene:
    """かゆい日のポーズ集の1場面。bare なら股を featureless にして、性器・肛門を強く打ち消す。乳首は出さない。"""
    return DayScene(key, label, part, stage, framing, action, line, dressed=dressed, chest=False,
                    outfit=_IP_CROTCH if bare else "", negative=_join(_IP_NUDE_NEG if bare else _IP_NEG, negative))


def _ip_away(scene: DayScene) -> DayScene:
    """振り返らない版(後頭部だけ)。振り返り・顔を打ち消す。"""
    return replace(scene, negative=_join(scene.negative, _IP_AWAY_NEG))


_IP_REAR_STAGES = (("beach", "浜辺", _IP_BEACH, _IP_BIKINI), ("gym", "ジム", _IP_GYM, _IP_GYMWEAR),
                   ("room", "部屋", _IP_ROOM, _IP_LACE), ("street", "街", _IP_STREET, _IP_STREETWEAR))
_IP_SKIRT_STAGES = (("street", "街", _IP_STREET, _IP_STREETWEAR), ("office", "オフィス", _IP_OFFICE, _IP_OFFICEWEAR),
                    ("room", "部屋", _IP_ROOM, _IP_ROOMSKIRT), ("beach", "浜辺", _IP_BEACH, _IP_BSKIRT))
_IP_HOME_STAGES = (("morning", "寝起き", _IP_MORNING, _IP_TEE_PANTIES), ("kitchen", "キッチン", _IP_KITCHEN, _IP_KITCHENWEAR),
                   ("living", "リビング", _IP_LIVING, _IP_LOUNGE), ("office", "オフィス", _IP_OFFICE, _IP_PENCIL))
_IP_UNDER_STAGES = _IP_HOME_STAGES[:3] + (("office", "オフィス", _IP_OFFICE, _join(_IP_OFFICEWEAR, "1.4::skirt lifted at back::")),)

ITCHY_SCENES: tuple[DayScene, ...] = tuple(
    scene
    for key, label, stage, wear in _IP_REAR_STAGES
    for scene in (
        _ip(f"half_{key}_look", f"中腰のがに股({label}・振り返り)", "中腰の後ろ姿", stage, _IP_REAR,
            _join(_IP_HALF, "1.5::hands on hips::", _IP_LOOK, "smile"), "どう?", wear, _IP_STAND_NEG),
        _ip_away(_ip(f"half_{key}_away", f"中腰のがに股({label}・振り返りなし)", "中腰の後ろ姿", stage, _IP_REAR_AWAY,
                     _join(_IP_HALF, "1.5::hands on hips::", "hair down back"), "……", wear, _IP_STAND_NEG)),
    )
) + tuple(
    scene
    for key, label, stage, wear in _IP_REAR_STAGES
    for scene in (
        _ip(f"grab_{key}_look", f"お尻を掴む({label}・振り返り)", "お尻を掴む", stage, _IP_REAR,
            _join(_IP_HALF, _IP_GRAB, _IP_LOOK, "embarrassed smile"), "むにゅって……", wear, _join(_IP_STAND_NEG, "hands on hips")),
        _ip_away(_ip(f"grab_{key}_away", f"お尻を掴む({label}・振り返りなし)", "お尻を掴む", stage, _IP_REAR_AWAY,
                     _join(_IP_HALF, _IP_GRAB, "hair down back"), "……", wear, _join(_IP_STAND_NEG, "hands on hips"))),
    )
) + tuple(
    scene
    for key, label, stage, wear in _IP_SKIRT_STAGES
    for scene in (
        _ip(f"lift_{key}_look", f"スカートを捲って掴む({label})", "スカートを捲る", stage, _IP_REAR,
            _join(_IP_HALF, _IP_LIFT, _IP_GRAB, _IP_LOOK), "見えちゃう……", wear,
            _join(_IP_STAND_NEG, "hands on hips, 1.4::skirt covering ass::")),
        _ip(f"lift_{key}_lowlook", f"スカートを捲って掴む({label}・下から)", "スカートを捲る", stage, _IP_LOW,
            _join(_IP_HALF, _IP_LIFT, _IP_GRAB, _IP_LOOK, "looking down at viewer"), "下から!?", wear,
            _join(_IP_STAND_NEG, "hands on hips, 1.4::skirt covering ass::")),
        _ip_away(_ip(f"lift_{key}_lowaway", f"スカートを捲って掴む({label}・下から振り返りなし)", "スカートを捲る", stage,
                     _join(_IP_LOW, "1.6::back of head::, 1.7::facing away::"), _join(_IP_HALF, _IP_LIFT, _IP_GRAB, "hair down back"),
                     "……", wear, _join(_IP_STAND_NEG, "hands on hips, 1.4::skirt covering ass::"))),
    )
) + tuple(
    scene
    for key, label, stage, wear in _IP_HOME_STAGES
    for scene in (
        _ip(f"butt_{key}_look", f"お尻を掻く({label}・見られて)", "お尻を掻く", stage, _IP_COWBOY_REAR,
            _join(_IP_BUTT, _IP_CROSS, _IP_LOOK, "1.3::caught off guard::"), "……見た?", wear,
            "from front, both hands on ass, squatting, bent over, 1.6::hands on hips::, hand on lower back, smile"),
        _ip_away(_ip(f"butt_{key}_away", f"お尻を掻く({label}・気づかずに)", "お尻を掻く", stage,
                     _join(_IP_COWBOY_REAR, "1.6::back of head::, 1.7::facing away::"), _join(_IP_BUTT, "hair down back"),
                     "かゆ……", wear, "from front, both hands on ass, squatting, bent over, 1.6::hands on hips::, hand on lower back")),
    )
) + tuple(
    scene
    for key, label, stage, wear in _IP_UNDER_STAGES
    for scene in (
        _ip(f"under_{key}_look", f"股下の丸みを掻く({label}・見られて)", "股下の丸み", stage, _IP_COWBOY_UNDER,
            _join(_IP_UNDER, _IP_CROSS, _IP_LOOK), "そこ、かゆいの", wear,
            "from front, both hands on ass, squatting, bent over, hand between legs, touching crotch, 1.6::hands on hips::"),
        _ip_away(_ip(f"under_{key}_away", f"股下の丸みを掻く({label}・気づかずに)", "股下の丸み", stage,
                     _join(_IP_COWBOY_UNDER, "1.6::back of head::, 1.7::facing away::"), _join(_IP_UNDER, "hair down back"),
                     "うぅ……", wear, "from front, both hands on ass, squatting, bent over, hand between legs, touching crotch")),
    )
) + tuple(
    _ip(f"under_front_{key}_{view}", f"股下の丸みを掻く({label}・前から{vlabel})", "股下の丸み", stage, framing,
        _join(_IP_UNDER_FRONT, _IP_CROSS, look), line, wear, "1.8::from behind::, back view, ass focus, hand between legs, both hands behind back")
    for key, label, stage, wear in (_IP_HOME_STAGES[0], _IP_HOME_STAGES[2])
    for view, vlabel, framing, look, line in (("front", "", _IP_FRONT, "1.4::looking at viewer::", "見ないでよ"),
                                              ("low", "・下から", _IP_FRONT_LOW, "1.4::looking to the side::", "……"))
) + tuple(
    _ip(f"crotch_{act}_{key}_{view}", f"股を{alabel}({label}・{vlabel})", "股を掻く", stage, framing,
        _join(_IP_STANDF, "other arm hanging at side", tags, _IP_CROSS if act == "scratch" else _IP_SHY, look), line, wear,
        _join("1.8::from behind::, back view, 1.7::hand behind back::, scratching butt, hand in panties, hand under clothes, "
              "skirt lift, 1.6::hands on hips::, smile", _IP_HAND_NEG))
    for act, alabel, tags in (("scratch", "掻く", _IP_CROTCH_SCR), ("grab", "掴む", _IP_CROTCH_GRAB))
    for key, label, stage, wear in (_IP_HOME_STAGES[2], ("office", "オフィス", _IP_OFFICE, _IP_OFFICEWEAR))
    for view, vlabel, framing, look, line in (("front", "正面", _IP_FRONT, "1.4::looking at viewer::", "もう、かゆい!"),
                                              ("low", "下から", _IP_FRONT_LOW, "1.4::looking to the side::", "……"))
) + tuple(
    _ip(f"pose_{key}_{act}", f"{label}で股を{alabel}", "いろいろな姿勢", stage, framing,
        _join(pose, tags, _IP_CROSS if act == "scratch" else _IP_SHY, look), line, wear, _join(negative, _IP_HAND_NEG))
    for key, label, stage, wear, pose, negative, views in (
        ("halfsquat", "中腰", _IP_LIVING, _IP_LOUNGE,
         "1.8::half squat::, 1.7::bowlegged pose::, 1.6::knees pointing outward::, hips back, other hand on knee",
         "sitting, lying, all fours, deep squat, kneeling",
         ("full body, 1.7::from front::, facing viewer", "full body, 1.6::from side::, 1.4::from below::, three-quarter view")),
        ("squat", "しゃがみ", _IP_KITCHEN, _IP_KITCHENWEAR,
         "1.8::squatting::, 1.6::knees apart::, heels raised, other hand on knee", "sitting, lying, all fours, standing, kneeling",
         ("full body, 1.7::from front::, 1.5::from below::, facing viewer", "full body, 1.7::from above::, 1.4::from front::")),
        ("allfours", "四つん這い", _IP_MORNING, _IP_TEE_PANTIES,
         "1.8::all fours::, on bed, 1.6::one hand reaching between legs::, other hand on bed, knees apart",
         "standing, sitting, lying on back, squatting",
         ("full body, 1.6::from behind::, 1.4::from below::", "full body, 1.7::from side::, profile")),
        ("supine", "仰向け", _IP_LIVING, _IP_LOUNGE, "1.8::lying on back::, on sofa, 1.5::knees up::, legs slightly apart, other arm above head",
         "standing, sitting, all fours, squatting, lying on stomach",
         ("full body, 1.7::from above::", "full body, 1.7::from side::, lying")),
        ("mlegs", "M字開脚", _IP_MORNING, _IP_TEE_PANTIES, "1.8::m legs::, 1.6::sitting on bed::, leaning back on one hand, knees apart",
         "standing, all fours, lying on stomach, squatting",
         ("full body, 1.7::from front::, facing viewer", "full body, 1.6::from above::, 1.4::from front::")),
        ("prone", "うつ伏せ", _IP_MORNING, _IP_TEE_PANTIES,
         "1.8::lying on stomach::, on bed, 1.6::one arm reaching under body to crotch::, legs apart, other arm under chin",
         "standing, sitting, all fours, lying on back, squatting",
         ("full body, 1.7::from side::", "full body, 1.6::from behind::, 1.4::from above::")),
    )
    for (act, alabel, tags), framing, look, line in zip(
        (("scratch", "掻く", _IP_CROTCH_SCR), ("grab", "掴む", _IP_CROTCH_GRAB)), views,
        ("looking at viewer", "looking back over shoulder" if key in ("allfours", "prone") else "looking at viewer"),
        ("かゆいってば", "……見ないで"))
) + tuple(
    _ip(f"{kind}_{state}", f"{klabel}({slabel})", "中に手を入れる", _IP_MORNING, framing,
        _join(base, front_text if kind == "in_front" else back_text, _IP_CROSS, look), line, wear, negative, bare=state != "inside")
    for kind, klabel, framing, base, look, negative in (
        ("in_butt", "お尻を掻く", _IP_COWBOY_REAR, _IP_BUTT, _IP_LOOK, "from front, both hands on ass, squatting, bent over"),
        ("in_under", "股下の丸みを掻く", _IP_COWBOY_UNDER, _IP_UNDER, _IP_LOOK,
         "from front, both hands on ass, squatting, bent over, hand between legs"),
        ("in_front", "前から股を掻く", _IP_FRONT, _join(_IP_STANDF, "1.8::scratching crotch::, 1.8::one hand at crotch::", _IP_SCR),
         "1.4::looking at viewer::", "from behind, back view, hand behind back"),
    )
    for state, slabel, wear, back_text, front_text, line in (
        ("inside", "下着の中に手を入れて", _IP_TEE_PANTIES,
         "1.8::hand inside panties::, 1.6::hand under waistband::, scratching under panties",
         "1.8::hand inside panties::, 1.6::hand under waistband::, 1.5::bulge of hand under fabric::, scratching under panties",
         "直接のほうが……"),
        ("aside", "下着をずらして", _IP_TEE_PANTIES,
         "1.8::panties pulled aside::, 1.6::panties shifted to one side::, 1.5::one buttock exposed::, bare buttock",
         "1.8::panties pulled aside::, 1.6::hand covering crotch::", "ちょっとだけ"),
        ("off", "脱いで", _join(_IP_TEE, "1.8::bottomless::, 1.5::panties around thighs::"),
         "1.7::bare ass::", "1.8::hand covering crotch::", "もう脱いじゃえ"),
    )
) + tuple(
    _ip(f"uncover_{key}_{view}", f"脱いで股を隠さない({label}・{vlabel})", "隠さない", stage, framing,
        _join(_IP_STANDF, "1.8::scratching inner thigh near crotch::, 1.7::hand on upper inner thigh::", _IP_SCR, _IP_SHIRT, _IP_CROSS,
              look), line, _join(_IP_TEE, "1.8::bottomless::, 1.5::panties around thighs::"),
        "1.8::hand covering crotch::, 1.7::shirt covering crotch::, hand on crotch, from behind, back view, hand in panties", bare=True)
    for key, label, stage in (("morning", "寝起き", _IP_MORNING), ("living", "リビング", _IP_LIVING))
    for view, vlabel, framing, look, line in (("front", "正面", _IP_FRONT, "1.4::looking at viewer::", "……かゆいだけだから"),
                                              ("low", "下から", _IP_FRONT_LOW, "1.4::looking down at viewer::", "見上げないで"))
) + tuple(
    _ip(f"leg_{act}_{view}", f"ショーツを片足に({alabel}・{vlabel})", "片足に巻き付く", _IP_MORNING, framing,
        _join(_IP_STANDF, _IP_SHIRT, tags, look), line, _IP_BARE,
        _join("from behind, back view, hand in panties", _IP_HAND_NEG, _IP_ONE_LEG_NEG, negative), bare=True)
    for act, alabel, tags, negative in (
        ("view", "股を見せて太ももを掻く", _join("1.6::hand scratching upper inner thigh::", _IP_SCR, _IP_CROSS),
         "1.6::hand covering crotch::, shirt covering crotch"),
        ("scratch", "股を掻く", _join("1.9::scratching crotch::, 1.8::fingertips on crotch::", _IP_SCR, _IP_CROSS),
         "1.6::hand covering crotch::, shirt covering crotch"),
        ("cover", "手で股下の丸みを覆う", _join(_IP_COVER, _IP_SHY), ""),
    )
    for view, vlabel, framing, look, line in (("front", "正面", _IP_FRONT, "1.4::looking at viewer::", "うぅ……"),
                                              ("low", "下から", _IP_FRONT_LOW, "1.4::looking down at viewer::", "ちょっと!"))
) + tuple(
    _ip(f"focus_{key}_{state}_{view}", f"股にフォーカス({label}・{slabel}・{vlabel})", "股にフォーカス", _IP_MORNING,
        _join("full body", framing), _join(pose, body, "1.4::shirt lifted::", look), line,
        _IP_BARE if state == "cover" else _IP_TEE_PANTIES,
        "bottomless, panties pulled down, hand in panties" if state == "panties" else _IP_ONE_LEG_NEG, bare=state == "cover")
    for key, label, pose, views in (
        ("mlegs", "M字開脚", "1.8::m legs::, 1.6::sitting on bed::, leaning back on one hand, knees apart, spread legs",
         (("front", "正面", "1.7::crotch focus::, 1.6::from front::, 1.4::between legs::", "looking at viewer"),
          ("above", "上から", "1.6::crotch focus::, 1.6::from above::, 1.3::from front::", "looking up at viewer"))),
        ("squat", "しゃがみ", "1.8::squatting::, 1.6::knees apart::, on floor, heels raised",
         (("front", "正面", "1.7::crotch focus::, 1.6::from front::, 1.4::between legs::", "looking at viewer"),
          ("below", "下から", "1.7::crotch focus::, 1.6::from below::, 1.4::from front::", "looking down at viewer"))),
        ("facedown", "突っ伏し", _IP_FACEDOWN,
         (("behind", "後ろから", "1.7::crotch focus::, 1.6::from behind::, 1.4::ass focus::", "looking back over shoulder"),
          ("side", "横から", "1.5::crotch focus::, 1.7::from side::, profile", ""))),
    )
    for state, slabel, body in (("panties", "下着", "1.5::panties::, 1.4::itchy::, annoyed, blush"),
                                ("cover", "手で覆う", _join(_IP_COVER, "blush")))
    for view, vlabel, framing, look in views
    for line in ("……ここ?",)
) + tuple(
    _ip_away(_ip(f"fd_away_{state}_{view}", f"突っ伏し・振り返りなし({slabel}・{vlabel})", "突っ伏し(後ろ)", _IP_MORNING,
                 _join("full body", framing), _join(_IP_FACEDOWN, _IP_HIDE, body, "1.4::shirt lifted::"), "……",
                 _IP_BARE if state == "cover" else _IP_TEE_PANTIES,
                 "bottomless, panties pulled down, hand in panties" if state == "panties" else _IP_ONE_LEG_NEG, bare=state == "cover"))
    for state, slabel, body in (("panties", "下着", "1.5::panties::, 1.4::itchy::"), ("cover", "手で覆う", _IP_COVER))
    for view, vlabel, framing in (
        ("behind", "後ろから", "1.7::crotch focus::, 1.6::from behind::, 1.4::ass focus::, 1.7::facing away::, 1.5::back of head::"),
        ("side", "横から", "1.5::crotch focus::, 1.7::from side::, ass up, 1.6::face hidden in sheets::"),
        ("above", "真後ろの上から", "1.7::crotch focus::, 1.7::from behind::, 1.7::from above::, 1.4::ass focus::, 1.7::facing away::"),
        ("below", "真後ろの下から", "1.7::crotch focus::, 1.7::from behind::, 1.7::from below::, 1.4::ass focus::, 1.7::facing away::, "
         "low angle, 1.8::straight-on from behind::, 1.6::symmetrical::"),
    )
) + tuple(
    _ip_away(_ip(f"fd_grab_{state}_{view}", f"突っ伏しでお尻を掴む({slabel}・{vlabel})", "突っ伏し(後ろ)", _IP_MORNING,
                 _join("full body", framing),
                 _join(_IP_FACEDOWN, _IP_HIDE, "1.6::arms behind back::", _IP_GRAB.replace("1.8::grabbing", "1.9::grabbing"),
                       "1.5::panties::" if state == "panties" else "1.7::featureless ass::", "1.4::shirt lifted::"),
                 "……", _IP_BARE if state == "bare" else _IP_TEE_PANTIES,
                 _join("hand between legs, hand on crotch", "bottomless, panties pulled down" if state == "panties" else _IP_ONE_LEG_NEG),
                 bare=state == "bare"))
    for state, slabel in (("panties", "下着"), ("bare", "片足に巻き付けて"))
    for view, vlabel, framing in (
        ("behind", "真後ろ", "1.6::from behind::, 1.6::ass focus::, 1.7::facing away::, 1.8::straight-on from behind::"),
        ("above", "真後ろの上から", "1.7::from behind::, 1.7::from above::, 1.6::ass focus::, 1.7::facing away::"),
        ("below", "真後ろの下から", "1.8::from behind::, 1.7::from below::, low angle, 1.6::ass focus::, 1.7::facing away::"),
        ("side", "横から", "1.7::from side::, 1.5::ass focus::, 1.6::face hidden in sheets::"),
    )
) + tuple(
    (lambda s: _ip_away(s) if face == "noface" else s)(
        _ip(f"fd_front_{act}_{face}_{state}", f"突っ伏しを真正面の上から({alabel}・{flabel}・{slabel})", "突っ伏し(前)", _IP_MORNING,
            "full body, 1.8::straight-on from front::, 1.8::from above::, 1.6::symmetrical::, centered, head in foreground, "
            "ass up behind head" + (", 1.5::top of head facing viewer::" if face == "noface" else ""),
            _join(_IP_FACEDOWN, "1.6::ass up in background::", tags,
                  _IP_HIDE if face == "noface" else "1.6::cheek on bed::, 1.6::looking at viewer::, blush",
                  "1.8::bottomless::, no shorts" if state == "bare" else "1.5::panties::", "1.4::shirt lifted::"),
            line, _IP_BARE if state == "bare" else _IP_TEE_PANTIES,
            _join("1.8::from behind::, back view, ass focus, 1.7::from side::, three-quarter view",
                  _IP_ONE_LEG_NEG if state == "bare" else ""), bare=state == "bare"))
    for act, alabel, tags, line in (
        ("scratch", "股を掻く", "1.8::one arm reaching under body between legs::, 1.8::scratching crotch::, 1.5::motion lines::, "
         "1.6::itchy::, 1.4::annoyed::", "んん……かゆい"),
        ("grab", "お尻を掴む", "1.6::arms behind back::, 1.9::grabbing own ass::, 1.8::both hands on own buttocks::, "
         "1.7::fingers sinking into soft ass::", "えへへ"),
    )
    for face, flabel in (("face", "顔あり"), ("noface", "顔なし"))
    for state, slabel in (("panties", "下着"), ("bare", "片足に巻き付けて"))
)


@dataclass(frozen=True)
class SceneBook:
    parts: tuple[str, ...]
    scenes: tuple[DayScene, ...]
    premise: str
    # キャラの順に回す服(dressed の {bikini} などの置き場所 → タグ)。空なら dressed のまま
    wardrobes: tuple[dict[str, str], ...] = ()


# 乳首を描く場面集(kind → 時間帯・場所の区切りと場面)。{names} にキャラの名前が入る
SCENE_BOOKS: dict[str, SceneBook] = {
    "nude_day": SceneBook(DAY_PARTS, DAY_SCENES, "休日、{names}が部屋で服を着ずにのんびり過ごす朝から夜まで。性的な行為はなし。"),
    "nude_onsen": SceneBook(ONSEN_PARTS, ONSEN_SCENES, "{names}が温泉旅館へ一泊二日のひとり旅。露天風呂・貸切風呂・朝風呂を楽しむ。性的な行為はなし。"),
    "nude_apron": SceneBook(APRON_PARTS, APRON_SCENES, "{names}が裸エプロンで、朝ごはんからおやつ・夕ごはんまで料理する一日。性的な行為はなし。"),
    "nude_atelier": SceneBook(ATELIER_PARTS, ATELIER_SCENES, "{names}がアトリエでヌードモデルを務める。古典的なポーズと休憩。性的な行為はなし。"),
    "nude_seasons": SceneBook(SEASON_PARTS, SEASON_SCENES, "{names}の、1月から12月まで季節ごとのはだかの一枚。性的な行為はなし。"),
    "nude_strip": SceneBook(STRIP_PARTS, STRIP_SCENES, "{names}が衣装ごとに、少しずつ脱いでいく。性的な行為はなし。"),
    "nude_wash": SceneBook(WASH_PARTS, WASH_SCENES, "{names}が、お風呂で体を隅々まで手で洗う。性的な行為はなし。性器・肛門は描かない。"),
    "nude_gravure": SceneBook(GRAVURE_PARTS, GRAVURE_SCENES,
                              "{names}のグラビア撮影会。ローレッグの水着から部屋着の着替え、はだかのスクワット、妊娠の経過まで。"
                              "性器・肛門は描かず、股を開くときは手かタオルで隠す。"),
    "nude_pool": SceneBook(POOL_PARTS, POOL_SCENES,
                           "{names}がプールとプールサイドで遊ぶ。水着の場面の合間に、トップスをずらして胸を出す。"
                           "下は履いたまま、性器・肛門は描かない。性的な行為はなし。", POOL_WARDROBES),
    "nude_lounge": SceneBook(LOUNGE_PARTS, LOUNGE_SCENES,
                             "{names}が家で下着・部屋着・パジャマで過ごす。場面の合間にトップスをずらして胸を出し、"
                             "夜は乳首をつまむ・舌を出す・よだれを垂らす。下は履いたまま、性器・肛門は描かない。性的な行為はなし。",
                             LOUNGE_WARDROBES),
    "nude_bath": SceneBook(BATH_PARTS, BATH_SCENES,
                           "{names}が部屋着・下着を脱いでお風呂に入る。洗い場で髪と体を洗い、湯船でくつろぐ。"
                           "どの場面にも舌を出した版・よだれを垂らした版が続く。"
                           "性器・肛門は描かない(脚を閉じる)。湯気・泡で隠さない。性的な行為はなし。", BATH_WARDROBES),
    "nude_afterbath": SceneBook(AFTER_PARTS, AFTER_SCENES,
                                "{names}がお風呂から上がり、脱衣所で髪と体を拭いて、全身のスキンケアをして、下着と部屋着に着替える。"
                                "どの場面にも舌を出した版・よだれを垂らした版が続く。性器・肛門は描かない。性的な行為はなし。",
                                AFTER_WARDROBES),
    "evening_relax": SceneBook(EVENING_PARTS, EVENING_SCENES,
                               "{names}がお風呂上がりに部屋着で、テレビ・お菓子・ゲーム・読書を楽しんで、うとうとするまでの夜。"
                               "2人以上なら体を寄せ合ってくつろぐ場面もある。後半は同じ場面を下着で描き、胸を出した版・"
                               "舌を出した版・よだれを垂らした版が続く。最後に2人で抱き合って眠る場面(部屋着・下着・裸)。"
                               "性器・肛門は描かない。性的な行為はなし。", AFTER_WARDROBES),
    "outing_prep": SceneBook(OUTING_PARTS, OUTING_SCENES,
                             "{names}がお出かけの支度をする朝。起きて、顔を洗って歯を磨き、朝ごはん・メイク・着替え・トイレを"
                             "済ませて出発する。2人以上なら一緒に支度する場面もある。胸は出さない。トイレは服を下ろして座り、立って"
                             "服を上げるまでを横から・後ろから・便器の中から描く。そのあと外を散歩し、エスカレーターでは下の段から見上げ、"
                             "スカートの中(ショーツ)も描く。排泄・性器は描かない。性的な行為はなし。", OUTING_WARDROBES),
    "charm_poses": SceneBook(CHARM_PARTS, CHARM_SCENES,
                             "{names}がいろいろな場所で魅力的なポーズを見せる。前半は服を着た10か所(2人以上なら一緒に)、"
                             "後半はベッドでルームウェア・下着の胸を見せ、乳首をつまみ、仰向けで脚を開き、お尻を突き出し、"
                             "うつ伏せになる。股はショーツ越しの丸みだけで、性器・肛門は描かない。", CHARM_WARDROBES),
    "onsen_trip": SceneBook(ONSEN_TRIP_PARTS, ONSEN_TRIP_SCENES,
                            "{names}が紅葉の温泉旅館へ旅行する。到着して浴衣に着替え、露天風呂へ。かけ湯・足先・胸まで浸かる・"
                            "背中を流す、夜はお酒、はだけた浴衣で布団、翌朝は朝風呂。2人以上なら一緒に描く。最後に四つん這い・"
                            "女の子座り・M字開脚の絵。乳首を描き、股はなめらかな丸みで性器・肛門は描かない。性的な行為はなし。",
                            ONSEN_TRIP_WARDROBES),
    "milk_farm": SceneBook(MILK_FARM_PARTS, MILK_FARM_SCENES,
                           "{names}が牧場で乳搾り。服を着て前屈みの胸元から始まり、牛の乳搾り、牛柄ビキニで自分の乳搾りと搾乳器(2人以上なら並んで)、"
                           "尻尾を付けたビキニ、ボトムを脱いだM字開脚・四つん這い・うつ伏せ、がに股と中腰の構え(OKサイン・舌出し・"
                           "よだれ)。最後に後片付けをして、ビキニを脱いで私服に着替える。乳首を描き、股はなめらかな丸みで"
                           "性器・肛門は描かない。性的な行為はなし。", MILK_FARM_WARDROBES),
    "itchy_poses": SceneBook(ITCHY_PARTS, ITCHY_SCENES,
                             "{names}がお尻や股が痒くて、中腰のがに股で後ろから・スカートを捲って・いろいろな姿勢で、"
                             "掻いたり掴んだりする。下着の中に手を入れる・脱ぐ・ショーツを片足に巻き付ける・手で覆う・"
                             "股にフォーカス・突っ伏し(顔を伏せた四つん這い)まで。乳首は出さず、股はなめらかな丸みで"
                             "性器・肛門は描かない。性的な行為はなし。", ITCHY_WARDROBES),
}


COVERED_CHEST_NEGATIVE = "1.3::nipples::, areolae, see-through, nipple slip"


def _build_scene_book(characters: list[dict[str, Any]], options: CollectionOptions) -> dict[str, Any]:
    """
    乳首を描く場面集(はだかの一日・温泉旅行など SCENE_BOOKS)の台本。区切り(themes)・場面(poses のキー)を選べる。
    場面ごとにキャラ全員がそれぞれ1コマずつ演じる。
    """
    book = SCENE_BOOKS[options.kind]
    shape = NIPPLE_SHAPES.get(options.nipple_shape)
    if shape is None:
        raise ValueError(f"乳首の形は {', '.join(NIPPLE_SHAPES)} のどれかにしてください。")
    body = BODIES.get(options.body or "sheet")
    if body is None:
        raise ValueError(f"体つきは {', '.join(BODIES)} のどれかにしてください。")
    keys = {d.key for d in book.scenes}
    picked = set(options.poses) & keys
    if options.poses and not picked:
        raise ValueError("場面が1つもありません。")
    plan = [d for d in book.scenes if (not options.themes or d.part in options.themes) and (not picked or d.key in picked)
            and (not d.shapes or options.nipple_shape in d.shapes)]
    if not plan:
        raise ValueError("場面が1つもありません。")
    base_negative = _join(content_guard.text("collection.nude_day_negative"), HAND_NEGATIVE, SKIN_NEGATIVE, ABS_NEGATIVE)
    names = "・".join(str(c["name"]) for c in characters)
    scenes: list[dict[str, Any]] = []
    # キャラごとの乳首の形(指定が無いキャラは nipple_shape)
    shapes: dict[int, NippleShape] = {}
    for character in characters:
        key = options.character_nipple_shapes.get(int(character["id"]), options.nipple_shape)
        if key not in NIPPLE_SHAPES:
            raise ValueError(f"乳首の形は {', '.join(NIPPLE_SHAPES)} のどれかにしてください。")
        shapes[int(character["id"])] = NIPPLE_SHAPES[key]
    for day in plan:
        together = bool(day.group) and len(characters) > 1
        if day.group_only and not together:
            continue
        # 一緒に描くなら全員で1コマ、そうでなければ1人ずつ1コマ
        casts = [list(enumerate(characters))] if together else [[(i, c)] for i, c in enumerate(characters)]
        for cast in casts:
            ids = [int(c["id"]) for _, c in cast]
            # 形の打ち消しは、コマの全員が同じ形のときだけ(別の形どうしは互いを打ち消してしまう)
            cast_shapes = {shapes[cid].label for cid in ids}
            if day.nipples:
                nipple_negative = day.nipple_negative
            else:
                nipple_negative = shapes[ids[0]].negative if len(cast_shapes) == 1 else ""
            negative = _join(base_negative, nipple_negative if day.chest else COVERED_CHEST_NEGATIVE, day.negative,
                             "" if day.prop or day.dressed else "clothes, towel, underwear")
            actions: dict[int, str] = {}
            outfits: dict[int, str] = {}
            appearances: dict[int, str] = {}
            for n, (i, character) in enumerate(cast):
                cid = int(character["id"])
                nipples = day.nipples or shapes[cid].tags
                dressed = day.dressed
                if book.wardrobes:
                    for slot, tags in book.wardrobes[i % len(book.wardrobes)].items():
                        dressed = dressed.replace(slot, tags)
                actions[cid] = day.group[n % len(day.group)] if together else day.action
                outfits[cid] = _join(body, dressed or "nude, completely nude, adult proportions", nipples if day.chest else "",
                                     SKIN_FINISH, SOFT_BELLY, "featureless crotch" if day.whole else "", day.outfit)
                hair_down = hair_down_appearance(character.get("appearance_tags")) if day.hair_down else None
                if hair_down:
                    appearances[cid] = hair_down
                if day.hair_up:
                    appearances[cid] = hair_up_appearance(character.get("appearance_tags"))
            scene = _scene(
                _join(day.stage, (day.layout or "side by side") if together else "solo", day.framing, options.style_tags), ids, actions,
                outfits, negative, narration=f"{day.part}　{day.label}" if len(characters) > 1 else None,
                line=(ids[0], day.line) if options.lines else None, size="landscape" if together else None,
            )
            if appearances:
                scene["character_appearances"] = appearances
            scenes.append(scene)
    title = options.title or f"{names}の{KINDS[options.kind]}"
    return {"title": title, "premise": book.premise.format(names=names), "scenes": scenes}


def build_collection(characters: list[dict[str, Any]], options: CollectionOptions) -> dict[str, Any]:
    """
    キャラ(id・name の辞書。1人以上)とオプションから、台本({title, premise, scenes})を作る。
    scenes の各要素は /api/story/scripted のシーンの形。
    """
    if not characters:
        raise ValueError("キャラを1人以上選んでください。")
    kind = options.kind
    if kind in NUDE_KINDS:
        return _build_nude(characters, options)
    if kind in SCENE_BOOKS:
        return _build_scene_book(characters, options)
    tease = kind.startswith("tease")
    body = BODIES.get(options.body or ("curvy" if tease else "slender"))
    if body is None:
        raise ValueError(f"体つきは {', '.join(BODIES)} のどれかにしてください。")
    themes = [t for t in THEMES[kind] if not options.themes or t.name in options.themes]
    if not themes:
        raise ValueError("テーマが1つもありません。")
    stage, item = STAGES[kind], ITEM[kind]
    explicit = "explicit" if options.explicit else ""
    base_negative = _join(content_guard.text("collection.content_negative"), HAND_NEGATIVE)
    ids = [int(c["id"]) for c in characters]
    names = "・".join(str(c["name"]) for c in characters)

    def look(index: int, theme: Theme) -> str:
        return _join(body, theme.looks[index % len(theme.looks)])

    def panel_tags(*parts: str) -> str:
        return _join(stage, *parts, item, explicit, options.style_tags)

    scenes: list[dict[str, Any]] = []
    first = themes[0]
    # 最初と最後: みんなで並ぶ(1人なら、その人の立ち絵)
    group = "solo" if len(ids) == 1 else "standing side by side"
    scenes.append(_scene(
        panel_tags(group, "cowboy shot"), ids,
        {cid: (TEASE if tease else "smile") + ", looking at viewer" for cid in ids},
        {cid: look(i, first) for i, cid in enumerate(ids)},
        _join(base_negative, NO_WEDGIE),
        narration=f"{names}の、{KINDS[kind]}。",
    ))
    if tease:
        poses = [POSES_BY_KEY[k] for k in options.poses if k in POSES_BY_KEY] if options.poses else list(TEASE_POSES)
        if not poses:
            raise ValueError("ポーズが1つもありません。")
        for n, pose in enumerate(poses):
            theme = themes[n % len(themes)]
            for i, cid in enumerate(ids):
                negative = _join(base_negative, "" if pose.wedgie else NO_WEDGIE,
                                 FACE_AWAY_NEGATIVE if pose.face_away else "",
                                 "" if pose.through_legs else HEAD_BETWEEN_LEGS,
                                 "kneeling, all fours, seiza" if pose.squat else "",
                                 CROPPED_NEGATIVE if pose.whole else "")
                action = pose.action if pose.face_away else _join(pose.action, TEASE)
                scenes.append(_scene(
                    panel_tags("solo", pose.framing), [cid], {cid: action}, {cid: look(i, theme)}, negative,
                    narration=f"{pose.label}　{characters[i]['name']}",
                    line=(cid, pose.line) if options.lines else None, size=pose.size,
                ))
    else:
        for n, theme in enumerate(themes):
            scenes.append(_scene(_join(stage, theme.scenery, "no humans, scenery", options.style_tags), [], {}, {},
                                 base_negative, narration=theme.name))
            for i, cid in enumerate(ids):
                # 正面と背面を1コマずつ
                front = STAND_POSES[(n + i * 2) % len(STAND_POSES)]
                back = BACK_POSES[(n + i) % len(BACK_POSES)]
                for pose, label in ((front, theme.name), (back, f"{theme.name}・後ろ")):
                    appearance = characters[i].get("appearance_tags")
                    hair_down = hair_down_appearance(appearance) if pose.bend else None
                    action = pose.action
                    if pose.bend and (hair_down or has_long_hair(appearance)):
                        action = _join(action, HANGING_HAIR)
                    scene = _scene(
                        panel_tags("solo", pose.framing), [cid], {cid: action}, {cid: look(i, theme)},
                        _join(base_negative, NO_WEDGIE, HEAD_BETWEEN_LEGS, FACE_AWAY_NEGATIVE if pose.face_away else "",
                              SIDE_NEGATIVE if pose.side_negative else "", HEAD_ABOVE_NEGATIVE if pose.bend else "",
                              HAIR_UP_NEGATIVE if hair_down else ""),
                        narration=f"{label}　{characters[i]['name']}",
                        line=(cid, pose.line) if options.lines else None, size=pose.size,
                    )
                    if hair_down:
                        scene["character_appearances"] = {cid: hair_down}
                    scenes.append(scene)
    last = themes[-1]
    scenes.append(_scene(
        panel_tags(group, "cowboy shot"), ids,
        {cid: "peace sign, smile, looking at viewer" for cid in ids},
        {cid: look(i, last) for i, cid in enumerate(ids)},
        _join(base_negative, NO_WEDGIE),
        narration=f"{KINDS[kind]}、おしまい。",
    ))
    title = options.title or f"{names}の{KINDS[kind]}"
    return {"title": title, "premise": f"{names}が、いろいろな{'下着' if 'lingerie' in kind else '水着'}で{'読者をからかう' if tease else '撮影する'}。",
            "scenes": scenes}


def catalog() -> dict[str, Any]:
    """画面・MCP に出す一覧(種類・テーマ・からかいのポーズ・ヌード写真集の撮影場所とポーズ・体つき)。"""
    return {
        "kinds": [{"id": k, "label": v} for k, v in KINDS.items()],
        "themes": {**{k: [t.name for t in v] for k, v in THEMES.items()},
                   **{k: [s.name for s in sets] for k, sets in NUDE_KINDS.items()},
                   **{k: list(b.parts) for k, b in SCENE_BOOKS.items()}},
        "day_scenes": [{"key": d.key, "label": d.label, "part": d.part} for d in DAY_SCENES],
        # 乳首を描く場面集(はだかの一日・温泉旅行など)の場面。kind ごと
        "book_scenes": {k: [{"key": d.key, "label": d.label, "part": d.part} for d in b.scenes] for k, b in SCENE_BOOKS.items()},
        "nipple_shapes": [{"id": k, "label": v.label} for k, v in NIPPLE_SHAPES.items()],
        "poses": [{"key": p.key, "label": p.label, "wedgie": p.wedgie} for p in TEASE_POSES],
        "nude_poses": [{"key": p.key, "label": p.label, "set": s.name, "kind": kind}
                       for kind, sets in NUDE_KINDS.items() for s in sets for p in s.poses],
        "bodies": [{"id": "sheet", "label": "キャラシートのまま"}, {"id": "slender", "label": "すらっと(食い込み)"},
                   {"id": "curvy", "label": "むっちり(食い込み)"}],
    }
