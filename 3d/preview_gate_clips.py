"""ゲートのキャップの見え方: 部品だけ（斜め）と、ゲートに付けたところ（上と下）。"""
import importlib.util
import os
import sys

import numpy as np
import trimesh
from PIL import Image
from shapely.geometry import box

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_gate_clips as g  # noqa: E402
from make_gate_clips import extrude  # noqa: E402

_spec = importlib.util.spec_from_file_location("ittetsu_preview", os.path.join(HERE, "ittetsu", "preview.py"))
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

BLACK, WOOD = np.array([0.16, 0.16, 0.18]), np.array([0.42, 0.30, 0.22])
s, c = g.straight(), g.corner()


def scene(parts):
    ms = [m for m, _ in parts]
    cols = np.vstack([np.tile(col, (len(m.faces), 1)) for m, col in parts])
    return trimesh.util.concatenate(ms), cols


def flipped(m, dz):
    m = m.copy()
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
    m.apply_translation([0, 0, dz])
    return m


# ゲートの継ぎ目（2本の柱と上下の横木）を簡単な箱で
H = 120.0
w = g.GATE + 2 * g.WALL
gate = trimesh.util.concatenate([
    extrude(box(-60, g.WALL, -1, g.WALL + g.GATE), H, 0),
    extrude(box(1, g.WALL, 60, g.WALL + g.GATE), H, 0)])
gate.apply_translation([50, 0, g.BASE])
gate = gate.slice_plane([0, 0, 0], [0, 0, 1])
top = flipped(s, H + 2 * g.BASE)
top.apply_translation([0, w, 0])
bottom = s.copy()
mounted, mc = scene([(gate, WOOD), (top, BLACK), (bottom, BLACK)])
views = [_mod.render(s, 30, 35, np.tile(BLACK, (len(s.faces), 1)), size=420, scale=3.4),
         _mod.render(c, -45, 40, np.tile(BLACK, (len(c.faces), 1)), size=420, scale=4.2),
         _mod.render(mounted, 25, 15, mc, size=420, scale=2.4)]
sheet = Image.new("RGB", (420 * 3, 420), (242, 240, 236))
for i, v in enumerate(views):
    sheet.paste(v, (420 * i, 0))
sheet.save(os.path.join(g.OUT, "preview_gate_clips.png"))
