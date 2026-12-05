"""「It’s a dangerous monster.」看板 — 「恐竜にえさをやらないで」サインのボーダーコリー版。Bambu Lab A1 mini。

絵はベイリーのイラスト（illust/bailey_tongue_illust.png、正面・舌ぺろ）の影（シルエット）。
イラストは背景が透明なので、その輪郭をそのまま使い、毛先のギザギザだけ少しなめらかにする。イラストを黒く塗りつぶし、左右まん中・耳の先を丸の上に合わせて大きく置く（体の下は丸で切れる）。

大きさ 150×178mm（A1 mini に収まる縦長）。上下のまん中にネジ穴（φ4.2）。
白い下地が一番低く、黒と赤が浮き出ている。色は高さで分けているので、色替えは2回だけ:
  白 … 板（0〜3.2mm）
  黒 … 影・文字・赤い部分の土台（3.2〜4.2mm、白より 1.0mm 高い）
  赤 … ふち・丸・斜線（4.2〜5.0mm、白より 1.8mm 高い）
フィラメント: 1=白, 2=黒, 3=赤。絵の面を上にして、サポートなし。板がプレートいっぱいなのでプライムタワーはオフ。

出力: 3d/out/monster_sign.3mf / preview_monster_sign.png
"""
import os
import sys

import cv2
import numpy as np
import shapely
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from shapely import affinity
from shapely.geometry import Point, Polygon, box

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ittetsu"))
from make_bailey import BOLD, extrude  # noqa: E402
from make_pencase import write_3mf  # noqa: E402

OUT = os.path.join(HERE, "out")
ILLUST = os.path.join(HERE, "illust", "bailey_tongue_illust.png")   # 背景が透明なイラスト（正面）
PROFILE = os.path.join(HERE, "photos", "bailey_highfive_silhouette.png")   # 横顔の写真の影（bailey_silhouette.py で作る）
WHITE_FIL, BLACK_FIL, RED_FIL = 1, 2, 3

W, H, CORNER = 150.0, 178.0, 8.0
T_BASE, T_BLACK, T_RED = 3.2, 1.0, 0.8
BORDER = 6.5                    # 赤いふちの幅
CY = H / 2 - 15.5 - 50.0        # 丸の中心（丸の上の端が板の上から 15.5mm）
R_OUT, RING = 50.0, 7.5         # 丸の外の半径と太さ
R_IN = R_OUT - RING
SLASH_W = 10.5
HOLE_R, HOLE_Y = 2.1, H / 2 - 11.0
INSET = 0.4                     # 赤の下の黒い土台を、赤より少し内側にする（横から黒が見えにくい）

LINES = ["It’s a", "dangerous", "monster."]
FONT_SIZE = 15.0
LINE_PITCH = 15.5              # dangerous の g の下と次の行がぶつからない間隔
TEXT_TOP = CY - R_OUT - 3.0     # 文字の1行目の上

# 影の置き方（イラストの画素 → mm）
SIL_SCALE = 0.09                # mm / 画素
EAR_TOP = 29.5                  # 耳の先の高さ（丸の中心から）。耳の先が丸の内側に収まり、体の下は丸で切れる


def silhouette_mask():
    """イラストの透明でない所 = 犬の形。毛先のギザギザを少しなめらかにする。"""
    a = cv2.imread(ILLUST, cv2.IMREAD_UNCHANGED)[..., 3]
    m = (a > 128).astype(np.uint8) * 255
    b = (cv2.GaussianBlur(m.astype(float) / 255, (0, 0), 5) > 0.5).astype(np.uint8) * 255
    b = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(b)
    b = np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
    ff = b.copy()
    cv2.floodFill(ff, None, (0, 0), 128)
    b[ff == 0] = 255                                           # 中の穴を埋める
    return b


# 横顔の影の置き方: 影の画像（写真の半分の大きさ）のどこを丸の中心にし、何画素を丸の内側の半径にするか。
# 頭が丸の右上に来て、斜線は首の後ろを通る。両耳・鼻先は丸の内側に収まり、上げた前足は丸から外へ出る。
PROFILE_CENTER = (201.6, 529.2)
PROFILE_R_PX = 378.0

# 白地に黒の影の絵（Gemini で作ってもらったもの。スマホの画面から絵の部分だけ切り出した）。
# (ファイル, 丸の中心にする画素, 丸の内側の半径にする画素数)。犬が丸の中で大きく見えるよう拡大して置く。
#   shadow_highfive … ハイタッチ（人の手も入っている）。腕が絵の右端で切れているので、そこが丸に入らない範囲で拡大
#   shadow_sit      … おすわりの横顔。頭が丸の右上、斜線は首から胸を通る
SHADOWS = {
    "shadow_highfive": (os.path.join(HERE, "illust", "bailey_shadow_highfive.png"), (460, 250), 370),
    "shadow_sit": (os.path.join(HERE, "illust", "bailey_shadow_sit.png"), (250, 560), 440),
}
SHADOW_PAD = 700


def shadow_mask(path):
    """白地に黒の影の絵 → 犬の形のマスク。端で切れている所は外へのばす（丸で切ったときに直線が出ないように）。"""
    a = cv2.imread(path).astype(int)
    mx, mn = a.max(2), a.min(2)
    m = ((mx < 110) & ((mx - mn) < 40)).astype(np.uint8) * 255      # 黒い所（画面の青い矢印は除く）
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
    m = cv2.copyMakeBorder(m, SHADOW_PAD, SHADOW_PAD, SHADOW_PAD, SHADOW_PAD, cv2.BORDER_REPLICATE)
    b = (cv2.GaussianBlur(m.astype(float) / 255, (0, 0), 2.5) > 0.5).astype(np.uint8) * 255   # 細い毛先をならす
    b = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(b)
    b = np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
    ff = b.copy()
    cv2.floodFill(ff, None, (0, 0), 128)
    b[ff == 0] = 255
    return b


def silhouette_poly(art="front"):
    """ベイリーの影（mm、丸の中心が (0, CY)）。front: イラストの正面、profile: ハイタッチの写真の横顔。"""
    if art in SHADOWS:
        path, (cx, cy), r_px = SHADOWS[art]
        m = shadow_mask(path)
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)[:, 0, :].astype(float) - SHADOW_PAD
        k = R_IN / r_px
        g = Polygon(np.column_stack([(c[:, 0] - cx) * k, (cy - c[:, 1]) * k + CY])).buffer(0)
        return g.simplify(0.05)
    if art == "profile":
        m = cv2.imread(PROFILE, 0)
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)[:, 0, :].astype(float)
        k = R_IN / PROFILE_R_PX
        cx, cy = PROFILE_CENTER
        g = Polygon(np.column_stack([(c[:, 0] - cx) * k, (cy - c[:, 1]) * k + CY])).buffer(0)
        return g.simplify(0.05)
    m = silhouette_mask()
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)[:, 0, :].astype(float)
    g = Polygon(np.column_stack([c[:, 0], -c[:, 1]]) * SIL_SCALE).buffer(0).simplify(0.05)   # 上を +y に
    x0, y0, x1, y1 = g.bounds
    return affinity.translate(g, -(x0 + x1) / 2, CY + EAR_TOP - y1)            # 左右はまん中、耳の先を EAR_TOP に


def text_line(s, size):
    """ベースラインが y=0、横はまん中そろえの文字。"""
    tp = TextPath((0, 0), s, size=size, prop=BOLD)
    rings = [Polygon(r) for r in tp.to_polygons() if len(r) >= 3]
    g = rings[0]
    for r in rings[1:]:
        g = g.symmetric_difference(r)
    x0, _, x1, _ = g.bounds
    return affinity.translate(g.buffer(0), -(x0 + x1) / 2, 0)


def text_block():
    cap = text_line("M", FONT_SIZE).bounds[3]
    lines = []
    for i, s in enumerate(LINES):
        base = TEXT_TOP - cap - i * LINE_PITCH
        lines.append(affinity.translate(text_line(s, FONT_SIZE), 0, base))
    return shapely.union_all(lines)


def rounded_rect(w, h, r):
    return box(-w / 2 + r, -h / 2 + r, w / 2 - r, h / 2 - r).buffer(r, quad_segs=24)


def slash(width, r_clip):
    a = np.radians(-45)
    d = np.array([np.cos(a), np.sin(a)])
    n = np.array([-d[1], d[0]])
    L = 2 * R_OUT
    pts = [(-d * L + n * width / 2), (d * L + n * width / 2), (d * L - n * width / 2), (-d * L - n * width / 2)]
    s = Polygon([(p[0], p[1] + CY) for p in pts])
    return s.intersection(Point(0, CY).buffer(r_clip, quad_segs=64))


def layout(art="front"):
    plate = rounded_rect(W, H, CORNER)
    holes = shapely.union_all([Point(0, HOLE_Y).buffer(HOLE_R, quad_segs=32),
                               Point(0, -HOLE_Y).buffer(HOLE_R, quad_segs=32)])
    border = plate.difference(rounded_rect(W - 2 * BORDER, H - 2 * BORDER, max(CORNER - BORDER, 1.0)))
    ring = Point(0, CY).buffer(R_OUT, quad_segs=64).difference(Point(0, CY).buffer(R_IN, quad_segs=64))
    sl = slash(SLASH_W, R_IN + 0.5)
    red = shapely.union_all([border, ring, sl])
    dog = silhouette_poly(art).intersection(Point(0, CY).buffer(R_IN + INSET, quad_segs=64))
    text = text_block()
    pedestal = shapely.union_all([
        plate.buffer(-INSET).difference(rounded_rect(W - 2 * BORDER + 2 * INSET, H - 2 * BORDER + 2 * INSET,
                                                     max(CORNER - BORDER, 1.0))),
        Point(0, CY).buffer(R_OUT - INSET, quad_segs=64).difference(Point(0, CY).buffer(R_IN + INSET, quad_segs=64)),
        slash(SLASH_W - 2 * INSET, R_IN + 0.5),
    ])
    black = shapely.union_all([dog, text, pedestal]).buffer(0)
    return plate.difference(holes), black, red, dog, text, holes


def clean(g, min_hole=0.05, min_area=0.2):
    """ごく小さな穴やかけら（影と丸のふちがほとんど接する所にできる）を取り除いて、閉じた立体にできる形にする。"""
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.area < min_area:
            continue
        holes = [r for r in p.interiors if Polygon(r).area >= min_hole]
        out.append(Polygon(p.exterior, holes).buffer(0))
    return shapely.union_all(out)


def build(art="front"):
    base2d, black2d, red2d, dog, text, holes = layout(art)
    base = extrude(base2d, T_BASE, 0)
    black = extrude(clean(black2d.difference(holes)), T_BLACK, T_BASE)
    red = extrude(clean(red2d.difference(holes)), T_RED, T_BASE + T_BLACK)
    return base, black, red


def preview_png(path, art="front"):
    """上から見た色の見え方（赤が一番上、その下に黒、白）。"""
    base2d, black2d, red2d, *_ = layout(art)
    s = 6.0
    w, h = int(W * s) + 40, int(H * s) + 40
    img = np.full((h, w, 3), 236, np.uint8)

    def px(coords):
        a = np.array(coords)
        return np.column_stack([(a[:, 0] + W / 2) * s + 20, (H / 2 - a[:, 1]) * s + 20]).astype(np.int32)

    def mask(g):
        m = np.zeros((h, w), np.uint8)
        for p in getattr(g, "geoms", [g]):
            if p.is_empty:
                continue
            pm = np.zeros((h, w), np.uint8)
            cv2.fillPoly(pm, [px(p.exterior.coords)], 1)
            for r in p.interiors:
                cv2.fillPoly(pm, [px(r.coords)], 0)
            m |= pm
        return m.astype(bool)
    img[mask(base2d)] = (250, 250, 248)
    img[mask(black2d)] = (25, 25, 25)
    img[mask(red2d)] = (40, 40, 215)           # BGR
    cv2.imwrite(path, img)


def main():
    os.makedirs(OUT, exist_ok=True)
    for art, name in (("front", "monster_sign"), ("profile", "monster_sign_profile"),
                      ("shadow_highfive", "monster_sign_highfive"), ("shadow_sit", "monster_sign_sit")):
        base, black, red = build(art)
        write_3mf(os.path.join(OUT, f"{name}.3mf"),
                  [(name, (90, 90), [("sign_white", base, WHITE_FIL), ("art_black", black, BLACK_FIL),
                                     ("frame_red", red, RED_FIL)])])
        preview_png(os.path.join(OUT, f"preview_{name}.png"), art)
        for n, m in (("white", base), ("black", black), ("red", red)):
            print(f"{name} {n}: {m.extents.round(2)} watertight={m.is_watertight} vol={m.volume / 1000:.1f}cm3")
        _, _, _, dog, text, _ = layout(art)
        print(f"{name} dog bounds", np.round(dog.bounds, 1))


if __name__ == "__main__":
    main()
