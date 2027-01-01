"""お客様駐車場の看板「CUSTOMER PARKING」— Bambu Lab A1 mini のプレートいっぱい（179×179mm）。

絵は ChatGPT で作ってもらった絵（illust/customer_parking_green_window.png: 赤い車をベイリーが運転、窓の中は濃い緑）。
絵の色を 濃い緑・白・黒・赤 の4色に分け、色ごとに高さを変えて凹凸をつける:
  緑 … 下地の板（0〜3.0mm）。一番低い
  黒 … 車のふち・タイヤ・ベイリーの黒い毛など（3.0〜3.6mm）
  赤 … 車の体・ベイリーの舌（3.6〜4.2mm）
  白 … 文字・ふち・P・ライト・ベイリーの白い毛など（4.2〜5.0mm）。一番高く、文字がくっきり浮き出る
色は高さで分けているので、色替えは3回だけ（緑→黒→赤→白）。
上の色の下には、下の色を土台として入れる（上の色より 0.4mm 内側にして、正面からは見えにくくする）。
四隅にワイヤー用の穴（φ3mm）。

色: base_green=4(緑), art_black=2(黒), art_red=3(赤), art_white=1(白)。
0.2mm Standard、絵の面を上、サポートなし、プライムタワーはオフ（板がプレートいっぱい）。
赤を使わない3色の版も作る（parking_sign_3color.3mf）: 赤だった車の体・ミラー・舌は白、車のほっぺ（赤に囲まれた白い丸）は緑。
  緑 0〜3.0 → 黒 〜3.8 → 白 〜5.0。色替え2回。
出力: 3d/out/parking_sign.3mf / parking_sign_3color.3mf / preview_parking_sign.png / preview_parking_sign_3color.png
"""
import os
import sys

import cv2
import numpy as np
import shapely
import trimesh
from shapely.geometry import Point, Polygon, box

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ittetsu"))
from make_bailey import extrude  # noqa: E402
from make_pencase import write_3mf  # noqa: E402

OUT = os.path.join(HERE, "out")
ART = os.path.join(HERE, "illust", "customer_parking_green_window.png")
WHITE_FIL, BLACK_FIL, RED_FIL, GREEN_FIL = 1, 2, 3, 4

SIZE = 179.0            # A1 mini のプレート 180mm 角いっぱい
CORNER = 4.0            # 板の角の丸み
Z_BASE, T_BLACK, T_RED, T_WHITE = 3.0, 0.6, 0.6, 0.8
INSET = 0.4             # 上の色の下の土台を、上の色より内側にする量
HOLE_R, HOLE_IN = 1.5, 5.5          # 四隅の穴（φ3mm）と、板の端からの位置
UP = 4                  # 輪郭をなめらかにするため、色分けしたあと4倍に拡大してから形にする
MIN_AREA = 0.3          # これより小さい色のかけら（mm²）は消す（にじみのごみ）

# 絵の4色（RGB）。画素ごとに一番近い色に分ける
PALETTE = {"green": (1, 77, 45), "white": (254, 254, 254), "black": (0, 3, 2), "red": (241, 41, 41)}


def color_masks():
    """絵 → 色ごとのマスク（拡大した画素、行0が上）と、1画素の大きさ (mm)。"""
    im = cv2.cvtColor(cv2.imread(ART), cv2.COLOR_BGR2RGB).astype(float)
    names = list(PALETTE)
    d = np.stack([np.linalg.norm(im - np.array(PALETTE[n], float), axis=2) for n in names])
    lab = d.argmin(0)
    px = SIZE / im.shape[1] / UP
    masks = {}
    for i, n in enumerate(names):
        m = (lab == i).astype(np.float32)
        m = cv2.resize(m, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
        m = (cv2.GaussianBlur(m, (0, 0), UP * 0.6) > 0.5).astype(np.uint8)
        # にじみの小さなかけらと、小さな穴をなくす
        n_, cc, st, _ = cv2.connectedComponentsWithStats(m, connectivity=4)
        small = np.isin(cc, np.nonzero(st[:, cv2.CC_STAT_AREA] * px * px < MIN_AREA)[0])
        m[small & (cc > 0)] = 0
        inv = 1 - m
        n_, cc, st, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
        small = np.isin(cc, np.nonzero(st[:, cv2.CC_STAT_AREA] * px * px < MIN_AREA)[0])
        m[small & (cc > 0)] = 1
        masks[n] = m.astype(bool)
    return masks, px


def support(mask, px):
    """mask（上の色）の下に入れる土台: INSET だけ内側。INSET より細い所は、そのままの幅で支える。"""
    r = max(1, int(round(INSET / px)))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    m = mask.astype(np.uint8)
    inner = cv2.erode(m, k)
    covered = cv2.dilate(inner, k)
    thin = m & (1 - covered)
    return (inner | thin).astype(bool)


def to_shape(mask, px):
    """マスク → shapely の形（mm、y は上向き、板の左下が原点）。"""
    m = mask.astype(np.uint8)
    cs, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if hier is None:
        return Polygon()
    hier = hier[0]
    H = m.shape[0]

    def ring(c):
        c = c[:, 0, :].astype(float)
        return np.column_stack([(c[:, 0] + 0.5) * px, (H - c[:, 1] - 0.5) * px])
    polys = []
    for i, c in enumerate(cs):
        if hier[i][3] != -1 or len(c) < 3:
            continue                                       # 外側の輪郭だけ（穴は下で足す）
        holes = []
        j = hier[i][2]
        while j != -1:
            if len(cs[j]) >= 3:
                holes.append(ring(cs[j]))
            j = hier[j][0]
        p = Polygon(ring(c), holes).buffer(0)
        if p.area > MIN_AREA:
            polys.append(p)
    return shapely.union_all(polys).simplify(0.03).buffer(0)


def clean(g, min_hole=0.1):
    """ごく小さな穴（色の境目のにじみでできる）を埋めて、閉じた立体にできる形にする。"""
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.area < MIN_AREA:
            continue
        keep = [r for r in p.interiors if Polygon(r).area >= min_hole]
        out.append(Polygon(p.exterior, keep).buffer(0))
    return shapely.union_all(out)


def holes():
    pts = [(HOLE_IN, HOLE_IN), (SIZE - HOLE_IN, HOLE_IN), (HOLE_IN, SIZE - HOLE_IN), (SIZE - HOLE_IN, SIZE - HOLE_IN)]
    return shapely.union_all([Point(x, y).buffer(HOLE_R, quad_segs=24) for x, y in pts])


def cheeks(W, R):
    """白のかたまりのうち、まわりがほとんど赤だけのもの（車のほっぺの白い丸）。"""
    n, cc, st, _ = cv2.connectedComponentsWithStats(W.astype(np.uint8), connectivity=8)
    k = np.ones((7, 7), np.uint8)
    out = np.zeros(W.shape, bool)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        sl = (slice(max(y - 6, 0), y + h + 6), slice(max(x - 6, 0), x + w + 6))
        m = cc[sl] == i
        ring = cv2.dilate(m.astype(np.uint8), k).astype(bool) & ~m
        if ring.any() and R[sl][ring].mean() > 0.9:
            out[sl] |= m
    return out


def layers(variant="4color"):
    """各色の形（mm）: 上の色の土台を含めた、その高さで刷る範囲。
    variant="3color": 赤を使わない版。赤だった所（車の体・ミラー・舌）は白に、
    赤に囲まれていた白（車のほっぺ）は緑（下地まで凹んだ丸）にする。"""
    masks, px = color_masks()
    W, R, K = masks["white"], masks["red"], masks["black"]
    if variant == "3color":
        W = (W & ~cheeks(W, R)) | R
        R = np.zeros_like(R)
    red_layer = R | support(W, px)
    black_layer = K | support(R, px) | support(W, px)
    plate = box(CORNER, CORNER, SIZE - CORNER, SIZE - CORNER).buffer(CORNER, quad_segs=16)
    hl = holes()
    clip = lambda g: clean(g.intersection(plate).difference(hl.buffer(0.6)).buffer(0))   # 穴のまわりは何も載せない
    return {"plate": plate.difference(hl), "black": clip(to_shape(black_layer, px)),
            "red": clip(to_shape(red_layer, px)), "white": clip(to_shape(W, px)), "px": px}


def build():
    L = layers()
    z1 = Z_BASE
    z2 = z1 + T_BLACK
    z3 = z2 + T_RED
    base = extrude(L["plate"], Z_BASE, 0)
    black = extrude(L["black"], T_BLACK, z1)
    red = extrude(L["red"], T_RED, z2)
    white = extrude(L["white"], T_WHITE, z3)
    return base, black, red, white, L


T3_BLACK, T3_WHITE = 0.8, 1.2       # 3色の版: 黒 3.0〜3.8、白 3.8〜5.0（白は下地より 2.0mm 高い。4色の版と同じ）


def build_3color():
    L = layers("3color")
    base = extrude(L["plate"], Z_BASE, 0)
    black = extrude(L["black"], T3_BLACK, Z_BASE)
    white = extrude(L["white"], T3_WHITE, Z_BASE + T3_BLACK)
    return base, black, white, L


def preview(L, path, s=6.0):
    """上から見た色（一番上にある色）。"""
    n = int(SIZE * s)
    img = np.full((n, n, 3), 230, np.uint8)

    def fill(g, col):
        for p in getattr(g, "geoms", [g]):
            if p.is_empty:
                continue
            m = np.zeros((n, n), np.uint8)
            cv2.fillPoly(m, [np.array([(x * s, n - y * s) for x, y in p.exterior.coords], np.int32)], 1)
            for r in p.interiors:
                cv2.fillPoly(m, [np.array([(x * s, n - y * s) for x, y in r.coords], np.int32)], 0)
            img[m.astype(bool)] = col
    fill(L["plate"], (45, 77, 1))
    fill(L["black"], (20, 20, 20))
    fill(L["red"], (41, 41, 230))
    fill(L["white"], (250, 250, 250))
    cv2.imwrite(path, img)


def main():
    os.makedirs(OUT, exist_ok=True)
    base, black, red, white, L = build()
    write_3mf(os.path.join(OUT, "parking_sign.3mf"),
              [("parking_sign", (90, 90), [("base_green", base, GREEN_FIL), ("art_black", black, BLACK_FIL),
                                           ("art_red", red, RED_FIL), ("art_white", white, WHITE_FIL)])])
    preview(L, os.path.join(OUT, "preview_parking_sign.png"))
    for nme, m in (("green", base), ("black", black), ("red", red), ("white", white)):
        print(f"{nme:5s} {m.extents.round(2)} watertight={m.is_watertight} vol={m.volume / 1000:.1f}cm3 faces={len(m.faces)}")
    # 赤を使わない3色の版
    base3, black3, white3, L3 = build_3color()
    write_3mf(os.path.join(OUT, "parking_sign_3color.3mf"),
              [("parking_sign_3color", (90, 90), [("base_green", base3, GREEN_FIL), ("art_black", black3, BLACK_FIL),
                                                  ("art_white", white3, WHITE_FIL)])])
    preview(L3, os.path.join(OUT, "preview_parking_sign_3color.png"))
    for nme, m in (("green", base3), ("black", black3), ("white", white3)):
        print(f"3color {nme:5s} {m.extents.round(2)} watertight={m.is_watertight} vol={m.volume / 1000:.1f}cm3")
    return base, black, red, white


if __name__ == "__main__":
    main()
