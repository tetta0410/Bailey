"""門扉の看板「PLEASE KEEP GATE CLOSED」— Bambu Lab A1 mini で刷れる最大の幅（179mm）。

絵は用意してもらった絵（illust/gate_closed_sign.png: 黒地に赤い肉球・文字・ふち）。
絵の色を黒と赤に分け、赤を浮き出させる:
  黒 … 下地の板（0〜3.0mm）
  赤 … 肉球・文字・ふち・四隅の四角（3.0〜4.2mm、下地より 1.2mm 高い）
色替えは1回だけ。
四隅の赤い四角の中を、結束バンドやワイヤーを通す細長い穴にする（赤い四角は穴のふちとして残る）。

色: board_black=2(黒), art_red=3(赤)。0.2mm Standard、絵の面を上、サポートなし。
出力: 3d/out/gate_sign.3mf / preview_gate_sign.png / preview_gate_sign_3d.png
"""
import os
import sys

import cv2
import numpy as np
import shapely
from shapely.geometry import box

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ittetsu"))
import make_parking_sign as ps  # noqa: E402  （絵の形をなめらかな輪郭にする関数を使う）
from make_bailey import extrude  # noqa: E402
from make_pencase import write_3mf  # noqa: E402

OUT = os.path.join(HERE, "out")
ART = os.path.join(HERE, "illust", "gate_closed_sign.png")
BLACK_FIL, RED_FIL = 2, 3
WIDTH = 179.0
T_BASE, T_RED = 3.0, 1.2
UP = 3                  # 輪郭をなめらかにするため、色分けしたあと拡大してから形にする
SLOT_RIM = 1.0          # 四隅の四角の中の穴のまわりに残す赤いふち
CORNER_MARK = (60, 140)  # 四隅の四角の大きさの範囲（絵の画素。これに入る赤いかたまりを四隅の印とみなす）


def red_mask():
    """絵 → 赤のマスク（拡大した画素）と 1画素の大きさ (mm)、絵の高さ (mm)。"""
    im = cv2.cvtColor(cv2.imread(ART), cv2.COLOR_BGR2RGB).astype(float)
    d_red = np.linalg.norm(im - np.array([247, 35, 41.0]), axis=2)
    d_blk = np.linalg.norm(im, axis=2)
    m = (d_red < d_blk).astype(np.float32)
    px = WIDTH / im.shape[1] / UP
    m = cv2.resize(m, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    m = (cv2.GaussianBlur(m, (0, 0), UP * 0.6) > 0.5)
    return m, px, im.shape[0] * WIDTH / im.shape[1]


def corner_marks(m, px):
    """四隅の赤い四角（mm の箱のリスト）。"""
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    H = m.shape[0]
    marks = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if CORNER_MARK[0] * UP <= w <= CORNER_MARK[1] * UP and h < w and a > 0.8 * w * h:
            marks.append((x * px, (H - y - h) * px, (x + w) * px, (H - y) * px))
    return marks


def build():
    m, px, height = red_mask()
    marks = corner_marks(m, px)
    slots = shapely.union_all([box(x0 + SLOT_RIM, y0 + SLOT_RIM, x1 - SLOT_RIM, y1 - SLOT_RIM) for x0, y0, x1, y1 in marks])
    board = box(0, 0, WIDTH, height).difference(slots)
    red = ps.clean(ps.to_shape(m, px).intersection(box(0, 0, WIDTH, height)).difference(slots).buffer(0))
    base = extrude(board, T_BASE, 0)
    art = extrude(red, T_RED, T_BASE)
    return base, art, board, red, marks, height


def preview(board, red, height, path, s=8.0):
    w, h = int(WIDTH * s), int(height * s)
    img = np.full((h, w, 3), 205, np.uint8)

    def fill(g, col):
        for p in getattr(g, "geoms", [g]):
            if p.is_empty:
                continue
            mm = np.zeros((h, w), np.uint8)
            cv2.fillPoly(mm, [np.array([(x * s, h - y * s) for x, y in p.exterior.coords], np.int32)], 1)
            for r in p.interiors:
                cv2.fillPoly(mm, [np.array([(x * s, h - y * s) for x, y in r.coords], np.int32)], 0)
            img[mm.astype(bool)] = col
    fill(board, (20, 20, 20))
    fill(red, (41, 35, 235))
    cv2.imwrite(path, img)


def main():
    os.makedirs(OUT, exist_ok=True)
    base, art, board, red, marks, height = build()
    write_3mf(os.path.join(OUT, "gate_sign.3mf"),
              [("gate_sign", (90, 70), [("board_black", base, BLACK_FIL), ("art_red", art, RED_FIL)])])
    preview(board, red, height, os.path.join(OUT, "preview_gate_sign.png"))
    print(f"sign {WIDTH:.0f} x {height:.1f} mm; slots: {[tuple(round(v, 1) for v in b) for b in marks]}")
    for n, mm in (("black", base), ("red", art)):
        print(f"{n:5s} {mm.extents.round(2)} watertight={mm.is_watertight} vol={mm.volume / 1000:.1f}cm3 faces={len(mm.faces)}")
    return base, art


if __name__ == "__main__":
    main()
