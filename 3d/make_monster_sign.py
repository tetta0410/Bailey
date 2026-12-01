"""「Monster bitte nicht füttern」看板 — 「恐竜にえさをやらないで」サインのボーダーコリー版。Bambu Lab A1 mini。

絵はベイリー本人の横顔のシルエット（photos/bailey_dandelion.jpg: 口を開けて舌を出している写真）。
写真から犬の形だけを切り抜き（頭のタンポポは犬ではないので形に入れない）、輪郭をなめらかにしたもの。
禁止マークの斜線（左上→右下）が顔にかからないよう、左右反転して右向きにしている。

大きさ 150×178mm（A1 mini に収まる縦長）。上下のまん中にネジ穴（φ4.2）。
色は高さで分けているので、色替えは2回だけ:
  白 … 板（0〜3.2mm）
  黒 … シルエット・文字・赤い部分の土台（3.2〜3.8mm）
  赤 … ふち・丸・斜線（3.8〜4.6mm）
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
SIL = os.path.join(HERE, "photos", "bailey_dandelion_silhouette.png")   # 写真の半分の大きさの白黒マスク
WHITE_FIL, BLACK_FIL, RED_FIL = 1, 2, 3

W, H, CORNER = 150.0, 178.0, 8.0
T_BASE, T_BLACK, T_RED = 3.2, 0.6, 0.8
BORDER = 6.5                    # 赤いふちの幅
CY = H / 2 - 15.5 - 50.0        # 丸の中心（丸の上の端が板の上から 15.5mm）
R_OUT, RING = 50.0, 7.5         # 丸の外の半径と太さ
R_IN = R_OUT - RING
SLASH_W = 10.5
HOLE_R, HOLE_Y = 2.1, H / 2 - 11.0
INSET = 0.4                     # 赤の下の黒い土台を、赤より少し内側にする（横から黒が見えにくい）

LINES = ["Monster", "bitte nicht", "füttern"]
FONT_SIZE = 15.0
LINE_PITCH = 15.0
TEXT_TOP = CY - R_OUT - 3.0     # 文字の1行目の上

# シルエットの置き方（マスクの画素 → mm）
SIL_SCALE = 0.085               # mm / 画素（耳の先が丸の内側に収まる大きさ）
NOSE_X, NOSE_Y = 39.0, 1.0      # 鼻先の位置（丸の中心から）。顔が右上に来て、斜線は首〜胸を通る


def load_silhouette():
    m = cv2.imread(SIL, 0)
    # タンポポを除いたときに左耳の付け根にできたカギ形のくぼみを、耳のふちから頭へまっすぐつなぐ
    ys, xs = np.mgrid[0:m.shape[0], 0:m.shape[1]]
    line_x = 408 + (ys - 190) * (20 / 32)
    fill = (ys >= 190) & (ys <= 224) & (xs >= 385) & (xs < line_x)
    m[fill] = 255
    return m


def silhouette_poly():
    """ベイリーのシルエット（mm、左右反転して右向き、丸の中心が原点）。"""
    m = load_silhouette()
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)[:, 0, :].astype(float)
    g = Polygon(np.column_stack([-c[:, 0], -c[:, 1]]) * SIL_SCALE).buffer(0)   # 左右反転・上を +y に
    g = g.simplify(0.05)
    coords = np.array(g.exterior.coords)
    nose = coords[np.argmax(coords[:, 0])]                  # いちばん右の点 = 鼻先
    return affinity.translate(g, NOSE_X - nose[0], CY + NOSE_Y - nose[1])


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


def layout():
    plate = rounded_rect(W, H, CORNER)
    holes = shapely.union_all([Point(0, HOLE_Y).buffer(HOLE_R, quad_segs=32),
                               Point(0, -HOLE_Y).buffer(HOLE_R, quad_segs=32)])
    border = plate.difference(rounded_rect(W - 2 * BORDER, H - 2 * BORDER, max(CORNER - BORDER, 1.0)))
    ring = Point(0, CY).buffer(R_OUT, quad_segs=64).difference(Point(0, CY).buffer(R_IN, quad_segs=64))
    sl = slash(SLASH_W, R_IN + 0.5)
    red = shapely.union_all([border, ring, sl])
    dog = silhouette_poly().intersection(Point(0, CY).buffer(R_IN + INSET, quad_segs=64))
    text = text_block()
    pedestal = shapely.union_all([
        plate.buffer(-INSET).difference(rounded_rect(W - 2 * BORDER + 2 * INSET, H - 2 * BORDER + 2 * INSET,
                                                     max(CORNER - BORDER, 1.0))),
        Point(0, CY).buffer(R_OUT - INSET, quad_segs=64).difference(Point(0, CY).buffer(R_IN + INSET, quad_segs=64)),
        slash(SLASH_W - 2 * INSET, R_IN + 0.5),
    ])
    black = shapely.union_all([dog, text, pedestal]).buffer(0)
    return plate.difference(holes), black, red, dog, text, holes


def build():
    base2d, black2d, red2d, dog, text, holes = layout()
    base = extrude(base2d, T_BASE, 0)
    black = extrude(black2d.difference(holes), T_BLACK, T_BASE)
    red = extrude(red2d.difference(holes), T_RED, T_BASE + T_BLACK)
    return base, black, red


def preview_png(path):
    """上から見た色の見え方（赤が一番上、その下に黒、白）。"""
    base2d, black2d, red2d, *_ = layout()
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
    base, black, red = build()
    write_3mf(os.path.join(OUT, "monster_sign.3mf"),
              [("monster_sign", (90, 90), [("sign_white", base, WHITE_FIL), ("art_black", black, BLACK_FIL),
                                           ("frame_red", red, RED_FIL)])])
    preview_png(os.path.join(OUT, "preview_monster_sign.png"))
    for n, m in (("white", base), ("black", black), ("red", red)):
        print(f"{n}: {m.extents.round(2)} watertight={m.is_watertight} vol={m.volume / 1000:.1f}cm3")
    _, _, _, dog, text, _ = layout()
    print("text bounds", np.round(text.bounds, 1), "dog bounds", np.round(dog.bounds, 1))
    return base, black, red


if __name__ == "__main__":
    main()
