"""ペットゲート（木の折りたたみ式）の継ぎ目を固定するキャップ — Bambu Lab A1 mini、黒。

ゲートの横木の厚みは 11mm（ゲージで測り直し）。継ぎ目の2本の柱を、上からかぶせる U 字の溝でまとめて包み、蝶番が回らないようにする。
下は、ゲートが床に立っているので、同じ部品を逆さ（溝が上）にして床に置き、その中にゲートを立てる。
  straight … まっすぐの継ぎ目用（長さ 100mm）。上下2個 × 2か所 = 4個
  corner   … L字の角用（腕 130mm 相当: 各腕 65mm）。対角線で左右対称なので上下とも同じ形。2個
きつさは溝の幅そのもので合わせる（つめなし）。先に溝の幅 10 / 10.5 / 11 / 11.5 / 12 / 13mm の
短いテスト片（側面に幅の数字）を刷って、ちょうどきつめにはまる幅を選ぶ。本番はその幅で作る（GATE）。

印刷: 溝を上にしたまま、0.2mm Standard、サポートなし、黒。
出力: 3d/out/gate_clip_straight.3mf / gate_clip_corner.3mf / gate_clip_fittest.3mf
"""
import os
import sys

import numpy as np
import shapely
import trimesh
from shapely.geometry import box

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ittetsu"))
from make_bailey import extrude  # noqa: E402
from make_pencase import write_3mf  # noqa: E402

OUT = os.path.join(HERE, "out")
GATE = 11.5          # 溝の幅（テスト片で決めた値: 11.5mm がきつめにちょうどいい）
WALL = 2.4           # 溝の側の壁
BASE = 2.4           # 溝の底（上用なら天井、下用なら床に当たる面）
DEPTH = 20.0         # 溝の深さ
LIP = 0.0            # つめの出っ張り（片側）。幅で合わせるので 0
LEAD = 0.5           # 入口の面取り（片側）
STRAIGHT_L = 100.0
ARM = 65.0           # L字の各腕の長さ（外側の角から）
BLACK_FIL = 2


def half_gap(z, lip):
    """溝の高さ z（溝の底=0）での、溝の幅の増減（片側, mm）。入口近くで内側へつめ、入口は面取り。"""
    if z < DEPTH - 4.0:
        return 0.0
    if z < DEPTH - 3.0:                       # つめへの斜面
        return -lip * (z - (DEPTH - 4.0))
    if z < DEPTH - 2.0:                       # つめ
        return -lip
    if z < DEPTH - 1.0:                       # つめから戻る斜面
        return -lip + lip * (z - (DEPTH - 2.0))
    return LEAD * (z - (DEPTH - 1.0))         # 入口の面取り


def clip(footprint, channel, lip=LIP, step=0.2):
    if not lip:
        step = 1.0                            # つめがなければ細かく積む必要はない
    """外形 footprint と溝 channel（2D）から、底と壁を積み上げて作る。"""
    parts = [extrude(footprint, BASE, 0)]
    zs = np.arange(0, DEPTH, step)
    for z in zs:
        g = half_gap(z + step / 2, lip)
        ch = channel.buffer(g, join_style="mitre") if g else channel
        walls = footprint.difference(ch)
        parts.append(extrude(walls, step, BASE + z))
    m = trimesh.boolean.union(parts)
    return m


def straight(lip=LIP, length=STRAIGHT_L, gate=None):
    gate = gate or GATE
    w = gate + 2 * WALL
    footprint = box(0, 0, length, w)
    channel = box(-5, WALL, length + 5, WALL + gate)          # 両端は抜けている
    return clip(footprint, channel, lip)


def corner(lip=LIP, gate=None):
    """外側の角を原点に、腕を -x 方向と +y 方向に ARM ずつ。対角線（y = -x）で左右対称。"""
    gate = gate or GATE
    w = gate + 2 * WALL
    footprint = shapely.union_all([box(-ARM, 0, 0, w), box(-w, 0, 0, ARM)])
    channel = shapely.union_all([box(-ARM - 5, WALL, -WALL, WALL + gate),     # 腕A のゲート
                                 box(-WALL - gate, WALL, -WALL, ARM + 5)])    # 腕B のゲート
    return clip(footprint, channel, lip)


TEST_WIDTHS = (10.0, 10.5, 11.0, 11.5, 12.0, 13.0)


def side_label(text, length):
    """外側の側面（y=0 の面）に浮き出す数字。"""
    from make_bailey import text_poly
    t = text_poly(text, 5.0)
    m = extrude(t, 0.6, 0)
    v = m.vertices.copy()
    m.vertices = np.column_stack([v[:, 0] + length / 2, -v[:, 2] + 0.01, v[:, 1] + BASE + DEPTH / 2])
    m.fix_normals()
    return m


def fittest():
    """溝の幅違いのテスト片（長さ 20mm）。側面に幅の数字。"""
    pieces = []
    for gw in TEST_WIDTHS:
        p = straight(0.0, 20.0, gw)
        label = f"{gw:g}"
        pieces.append((gw, trimesh.boolean.union([p, side_label(label, 20.0)])))
    return pieces


def main():
    os.makedirs(OUT, exist_ok=True)
    s = straight()
    c = corner()
    write_3mf(os.path.join(OUT, "gate_clip_straight.3mf"),
              [(f"straight_{i + 1}", (90, 22 + i * 27), [("clip", s, BLACK_FIL)]) for i in range(4)])
    write_3mf(os.path.join(OUT, "gate_clip_corner.3mf"),
              [(f"corner_{i + 1}", (cx, 90), [("clip", c, BLACK_FIL)]) for i, cx in enumerate((50, 130))])
    t = fittest()
    write_3mf(os.path.join(OUT, "gate_clip_fittest.3mf"),
              [(f"test_{gw:g}mm", (55 + (i % 2) * 70, 45 + (i // 2) * 45), [("clip", p, BLACK_FIL)])
               for i, (gw, p) in enumerate(t)])
    for gw, p in t:
        print(f"test {gw:4g}mm {p.extents.round(1)} watertight={p.is_watertight}")
    for name, m in (("straight", s), ("corner", c)):
        print(f"{name:8s} {m.extents.round(1)} mm watertight={m.is_watertight} vol={m.volume / 1000:.1f}cm3")
    return s, c, t


if __name__ == "__main__":
    main()
