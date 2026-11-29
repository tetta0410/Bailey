"""油ボトルの受け皿 — Bambu Lab A1 mini、黒（PLA）。

ボトルの底は直径 80mm。真ん中の台（直径 76mm）にボトルを乗せ、ボトルのふちが台から 2mm はみ出すようにする。
ガラスを伝ってきた油は、そのはみ出しから下の溝に落ちてたまり、ボトルの底は油に浸からない。
溝のすみは丸くして拭きやすく、まわりのフチは上を丸めてある。

出力: 3d/out/oil_tray.3mf
"""
import os
import sys

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ittetsu"))
from make_pencase import write_3mf  # noqa: E402

OUT = os.path.join(HERE, "out")
BOTTLE_D = 80.0
PED_R = BOTTLE_D / 2 - 2.0      # ボトルを乗せる台の半径（ボトルのふちが 2mm はみ出す）
MOAT = 9.0                      # 溝の幅（台のふちから外のフチまで）
WALL = 2.6                      # 外のフチの厚み
FLOOR = 2.0                     # 溝の底の厚み
PED_H = 3.0                     # 台の高さ（溝の底から）
RIM_H = 9.0                     # 外のフチの高さ（溝の底から）
FILLET = 3.0                    # 溝のすみの丸み
BLACK_FIL = 2


def arc(cx, cy, r, a0, a1, n=12):
    t = np.linspace(np.radians(a0), np.radians(a1), n)
    return [(cx + r * np.cos(a), cy + r * np.sin(a)) for a in t]


def profile():
    """回転させる断面 (半径, 高さ)。軸から始まり軸で終わる。"""
    r_in = PED_R + MOAT
    r_out = r_in + WALL
    top = FLOOR + RIM_H
    pts = [(0.0, 0.0), (r_out - 1.0, 0.0)]
    pts += arc(r_out - 1.0, 1.0, 1.0, -90, 0, 6)                     # 底の外側の角を少し丸く
    pts += [(r_out, top - WALL / 2)]
    pts += arc(r_in + WALL / 2, top - WALL / 2, WALL / 2, 0, 180, 12)  # フチの上を丸く
    pts += [(r_in, FLOOR + FILLET)]
    pts += arc(r_in - FILLET, FLOOR + FILLET, FILLET, 0, -90, 10)      # 溝の外側のすみ
    pts += [(PED_R + FILLET, FLOOR)]
    pts += arc(PED_R + FILLET, FLOOR + FILLET, FILLET, -90, -180, 10)  # 溝の内側のすみ（台の根元）
    pts += [(PED_R, FLOOR + PED_H - 0.8)]
    pts += arc(PED_R - 0.8, FLOOR + PED_H - 0.8, 0.8, 0, 90, 6)       # 台のふちを少し丸く
    pts += [(0.0, FLOOR + PED_H)]
    return np.array(pts)


def build():
    m = trimesh.creation.revolve(profile(), sections=180)
    if m.volume < 0:
        m.invert()
    return m


def main():
    os.makedirs(OUT, exist_ok=True)
    m = build()
    write_3mf(os.path.join(OUT, "oil_tray.3mf"), [("oil_tray", (90, 90), [("tray", m, BLACK_FIL)])])
    r_in = PED_R + MOAT
    cap = np.pi * (r_in ** 2 - PED_R ** 2) * PED_H / 1000
    print(f"tray {m.extents.round(1)} mm watertight={m.is_watertight} vol={m.volume / 1000:.1f}cm3; "
          f"moat holds ~{cap:.1f} ml before reaching the pedestal top")
    return m


if __name__ == "__main__":
    main()
