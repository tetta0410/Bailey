"""フェンスに掛けるペットボトルホルダー（犬のおしっこ流し用の水・500ml 丸ボトル）— Bambu Lab A1 mini、白（PLA）。

カップ（内径 70mm・深さ 70mm、底に水抜き穴）にボトルを立てて入れる。
フェンスへは「くら型」で掛ける: 手前の脚（カップが付いた背板）と奥の脚で、フェンスの横の棒をまたぐ。
  - 奥の脚が床（ベッド）まであるので、サポートなしで立てたまま印刷できる
  - またいでいるので、犬がぶつかっても上に持ち上げない限り外れない

2種類:
  gate … 門扉の上の太いパイプ（実測 φ40mm）用。内側の天井が 45° の山形で、パイプが真ん中に収まる（φ38〜43mm まで入る）。
          金網はパイプの真下にあるので、手前の脚の下に「つっかえ」を付けて、金網に当てて背板がまっすぐ立つようにする。
  mesh … ジグザグに折れた金網パネル用（2部品）。いちばん上の針金のすぐ下は奥へ引っ込み、17cm 下でまた出ている。
          奥の脚を下まで伸ばすと引っ込んだ金網に当たるので、奥は短いつめにして、ハンガーを寝かせて印刷する（サポート不要・層の向きで強い）。
          手前の長い脚が次の出っ張りまで届き、上の針金と下の出っ張りの2か所に当たってまっすぐ立つ。
          カップは別に立てて印刷し、脚の下の台にのせる（底の溝に台の出っ張りがはまる）。横幅 40mm、縦の針金のあいだに掛ける。

印刷: gate はカップの底を下に立てたまま。mesh はハンガーを寝かせ、カップを立てて、1枚のプレートに並べてある。
      0.2mm Standard、サポートなし、白（フィラメント1）。
出力: 3d/out/bottle_holder_gate.3mf / bottle_holder_mesh.3mf
"""
import os
import sys

import numpy as np
import trimesh
from shapely.geometry import Polygon, box

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ittetsu"))
from make_bailey import extrude  # noqa: E402
from make_pencase import write_3mf  # noqa: E402

OUT = os.path.join(HERE, "out")
WHITE_FIL = 1

# ---- カップ（y=0 がフェンスの面、+y が手前、z が上、x がフェンスに沿った向き）
CUP_IN_R = 35.0       # 内径 70mm（直径 68mm までの 500ml 丸ボトル）
CUP_WALL = 2.4
CUP_H = 70.0
FLOOR = 2.4
DRAIN_R = 4.0         # 水抜き穴の半径
LEAD = 1.2            # カップの入口の面取り
NEAR_T = 6.0          # 手前の脚（背板）の厚み
LEG_T = 5.0           # 奥の脚・天井の厚み

# ---- 門扉のパイプ用
PIPE_D = 40.0         # 実測のパイプの直径
G_HALF = 21.7         # 脚の内側の面（y = ±G_HALF）。φ43mm まで入り、φ40mm なら左右 1.7mm の余裕
APEX = 95.0           # 山形の天井のてっぺん（内側）の高さ
GATE_W = 40.0
BUMP_H = 12.0         # つっかえ（腕）の高さ
BUMP_GAP = 1.0        # つっかえの先と金網（パイプの中心の面）のすき間
PAD_W, PAD_H, PAD_T = 74.0, 24.0, 4.0   # つっかえの先の当て板。ひし形の金網の目（約5cm）にはまり込まない大きさ

# ---- 金網用（2部品: ハンガーは寝かせて、カップは立てて印刷）
MESH_GAP = 12.0       # 手前の脚と奥のつめのすき間（針金の重なりまで入る）
WIRE_R = 2.5          # 横の針金の半径（被覆込みの目安）
PITCH = 170.0         # 金網の出っ張りから次の出っ張りまで（実測 17cm）
REACH_GAP = 5.0       # 手前の脚の下の端を、次の出っ張りの針金より少し上で止める
TOP_Z = PITCH - REACH_GAP                 # いちばん上の針金の中心の高さ（脚の下の端が 0）
CEIL = TOP_Z + WIRE_R + 0.5               # 天井（内側）= 針金がのる高さ
LIP = 8.0             # 奥のつめが針金の中心より下に出る長さ（すぐ下の引っ込みに当たらない短さ）
MESH_W = 40.0
MESH_NEAR_T = 7.0     # 手前の脚（長い）の厚み
FOOT_T = 5.0          # カップをのせる台の厚み
FOOT_L = 65.0         # 台の長さ（脚の前の面から）
KEY_W, KEY_H = 7.0, 3.0   # 台の上の出っ張り（カップの底の溝にはまる）
CUP_FLOOR_M = 3.0     # 金網用カップの底の厚み（出っ張りと同じ高さ）
FIT = 0.4             # はめ合いのすき間（片側）


def extrude_yz(poly, w):
    """(y, z) 平面の形を x 方向に幅 w で押し出す（x は -w/2〜w/2）。"""
    m = extrude(poly, w, -w / 2)
    v = m.vertices
    m.vertices = np.column_stack([v[:, 2], v[:, 0], v[:, 1]])   # (u, v, w) → (x=w, y=u, z=v) は向きを保つ
    return m


def cylinder(r, z0, z1, cx=0.0, cy=0.0, sections=128):
    c = trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=sections)
    c.apply_translation([cx, cy, (z0 + z1) / 2])
    return c


def cup(y_front, leg_w):
    """手前の脚の前の面 y_front にくっつけたカップ。底に水抜き穴。"""
    r_out = CUP_IN_R + CUP_WALL
    cy = y_front + r_out
    solid = trimesh.boolean.union([
        cylinder(r_out, 0, CUP_H, 0, cy),
        trimesh.creation.box(extents=[leg_w, r_out + 0.5, CUP_H],
                             transform=trimesh.transformations.translation_matrix(
                                 [0, y_front - 0.5 + (r_out + 0.5) / 2, CUP_H / 2])),
    ])
    lead = trimesh.creation.cone(radius=CUP_IN_R + LEAD * 2, height=(CUP_IN_R + LEAD * 2), sections=128)
    lead.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
    lead.apply_translation([0, cy, CUP_H + LEAD])                       # 入口を 45° に少し広げる
    holes = [cylinder(DRAIN_R, -1, FLOOR + 1, 0, cy, 32)]
    holes += [cylinder(DRAIN_R, -1, FLOOR + 1, 20 * np.cos(a), cy + 20 * np.sin(a), 32)
              for a in np.radians(np.arange(0, 360, 60) + 30)]
    hollow = trimesh.boolean.union([cylinder(CUP_IN_R, FLOOR, CUP_H + 1, 0, cy), lead] + holes)
    return solid, hollow, cy


def gate_holder():
    g = G_HALF
    inner = Polygon([(-g, -1), (g, -1), (g, APEX - g), (0, APEX), (-g, APEX - g)])
    outer = inner.buffer(LEG_T, join_style="round", quad_segs=12)
    frame = outer.difference(inner).intersection(box(-200, 0, 200, 300))
    frame = frame.union(box(g, 0, g + NEAR_T, APEX - g))                     # 手前の脚は少し厚く
    frame = frame.union(box(BUMP_GAP, 0, g, BUMP_H))                         # つっかえ（金網に当たる）
    saddle = extrude_yz(frame, GATE_W)
    pad = trimesh.creation.box(extents=[PAD_W, PAD_T, PAD_H], transform=trimesh.transformations.translation_matrix(
        [0, BUMP_GAP + PAD_T / 2, PAD_H / 2]))
    solid, hollow, cy = cup(g + NEAR_T, GATE_W)
    m = trimesh.boolean.difference([trimesh.boolean.union([saddle, pad, solid]), hollow])
    return m, cy


def mesh_hanger():
    """金網用ハンガー（使うときの向き。脚の下の端が z=0、y=0 が針金の中心）。
    天井をいちばん上の針金にのせ、奥の短いつめで針金の後ろを押さえる。
    手前の長い脚は次の出っ張り（17cm 下）まで届くので、上の針金と下の出っ張りの2か所に当たってまっすぐ立つ。
    脚の下の台にカップをのせる。"""
    g = MESH_GAP / 2
    y_front = g + MESH_NEAR_T
    roof = box(-g - LEG_T, CEIL, y_front, CEIL + LEG_T)
    lip = box(-g - LEG_T, TOP_Z - LIP, -g, CEIL + LEG_T)
    leg = box(g, 0, y_front, CEIL + LEG_T)
    top = roof.union(lip).union(leg)
    top = top.buffer(-1.5, join_style="round").buffer(1.5, join_style="round")     # 外の角を丸く
    cy = y_front + CUP_IN_R + CUP_WALL
    foot = box(g, 0, y_front + FOOT_L, FOOT_T)
    key = box(cy - KEY_W / 2, FOOT_T - 0.01, cy + KEY_W / 2, FOOT_T + KEY_H)
    prof = top.union(foot).union(key).buffer(0)
    return extrude_yz(prof, MESH_W), cy


def mesh_cup():
    """金網用カップ（立てて印刷。中心が原点）。底の溝にハンガーの台の出っ張りがはまる。水抜き穴は台の外側。"""
    r_out = CUP_IN_R + CUP_WALL
    solid = cylinder(r_out, 0, CUP_H)
    lead = trimesh.creation.cone(radius=CUP_IN_R + LEAD * 2, height=(CUP_IN_R + LEAD * 2), sections=128)
    lead.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
    lead.apply_translation([0, 0, CUP_H + LEAD])
    slot = trimesh.creation.box(extents=[MESH_W + 2 * FIT, KEY_W + 2 * FIT, CUP_FLOOR_M + 2],
                                transform=trimesh.transformations.translation_matrix([0, 0, CUP_FLOOR_M / 2]))
    hx = MESH_W / 2 + DRAIN_R + 3
    holes = [cylinder(DRAIN_R, -1, CUP_FLOOR_M + 1, sx * hx, dy, 32) for sx in (-1, 1) for dy in (-15, 0, 15)]
    hollow = trimesh.boolean.union([cylinder(CUP_IN_R, CUP_FLOOR_M, CUP_H + 1), lead, slot] + holes)
    return trimesh.boolean.difference([solid, hollow])


def mesh_holder():
    """組み立てた姿（プレビュー用）。"""
    hanger, cy = mesh_hanger()
    c = mesh_cup()
    c.apply_translation([0, cy, FOOT_T])
    return hanger, c, cy


def lay_flat(m):
    """ハンガーを横に寝かせる: 使うときの (y, z) の形をベッドの面に、x を高さに。"""
    v = m.vertices
    m = m.copy()
    m.vertices = np.column_stack([v[:, 1], v[:, 2], v[:, 0]])    # (x, y, z) → (y, z, x) は向きを保つ
    return m


def pipe_center_z(d):
    """直径 d のパイプが山形の天井にのったときの中心の高さ。"""
    return APEX - d / 2 * np.sqrt(2)


def main():
    os.makedirs(OUT, exist_ok=True)
    gate, _ = gate_holder()
    hanger, _ = mesh_hanger()
    mcup = mesh_cup()
    flat = lay_flat(hanger)
    write_3mf(os.path.join(OUT, "bottle_holder_gate.3mf"), [("bottle_holder_gate", (90, 90), [("holder", gate, WHITE_FIL)])])
    hw = flat.extents[0]
    cw = mcup.extents[0]
    gap = (180 - hw - cw) / 3
    write_3mf(os.path.join(OUT, "bottle_holder_mesh.3mf"),
              [("mesh_hanger", (gap + hw / 2, 90), [("hanger", flat, WHITE_FIL)]),
               ("mesh_cup", (2 * gap + hw + cw / 2, 90), [("cup", mcup, WHITE_FIL)])])
    for name, m in (("gate", gate), ("mesh hanger (flat)", flat), ("mesh cup", mcup)):
        print(f"{name}: {m.extents.round(1)} mm watertight={m.is_watertight} vol={m.volume / 1000:.1f}cm3")
    print(f"mesh plate: hanger {hw:.1f} + cup {cw:.1f}, gaps {gap:.1f} mm")
    for d in (PIPE_D, 42.7):
        zc = pipe_center_z(d)
        print(f"pipe {d}: center z={zc:.1f}, bottom z={zc - d / 2:.1f} (bump top {BUMP_H}), lever {zc - BUMP_H / 2:.1f}mm")
    return gate, hanger, mcup


if __name__ == "__main__":
    main()
