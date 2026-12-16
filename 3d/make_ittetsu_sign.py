"""一鉄の看板「Welcome to Ittetsu's House」— ベイリーの看板（make_bailey_sign.py の A）と同じ作り。

179×179mm（A1 mini のプレートいっぱい）、厚さ 4mm、黒い縁、四隅にワイヤー穴（φ3mm）。
左に一鉄の写真（頭にボール）を切り抜いた白黒の絵、右に WELCOME / to / Ittetsu's / HOUSE。
濃淡はベイリーの看板と同じく、黒の上に重ねる白の厚みで出す（色替え1回）。
一鉄の絵はほぼ正方形なので、ベイリーの縦長の絵よりも左の場所を広くとって大きく置く。

色: sign_white=1(白), sign_black=2(黒)。0.08mm Extra Fine、絵の面を上、サポートなし、プライムタワーはオフ。
出力: 3d/out/ittetsu_welcome_sign.3mf（用意してもらった線画の絵・文字入り。採用）/ ittetsu_sign.3mf（写真から切り抜いた版）
      と preview_*.png
切り抜きの作り直し: python3 3d/ittetsu/ittetsu_cutout.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_bailey_sign as bs  # noqa: E402
from make_pencase import write_3mf  # noqa: E402

NAME = "Ittetsu’s"
ART_BOX = (9.0, 9.0, 105.0, 170.0)      # 絵を置く範囲 (左, 上, 右, 下) mm。縦横比を保ってまん中に
TEXT_CX, TEXT_W = 139.5, 62.0           # 文字のまん中の x と幅


def text_block(c, cx, cy, width, name):
    """ベイリーの看板と同じ並び・書体: WELCOME / to / 名前’s / HOUSE。"""
    s = width / 72.0
    top = cy - 40 * s
    c.text("WELCOME", bs.SANS, 9 * s, cx, top + 6 * s, width)
    c.text("to", bs.SERIF, 10 * s, cx, top + 21 * s, width)
    c.text(name, bs.SERIF, 22 * s, cx, top + 45 * s, width)
    c.text("HOUSE", bs.SANS, 12 * s, cx, top + 72 * s, width)


def layout(px):
    W = H = bs.SIGN
    c = bs.Canvas(W, H, px)
    c.illust("ittetsu", ART_BOX)
    text_block(c, TEXT_CX, H / 2, TEXT_W, NAME)
    holes = bs.corner_holes(W, H)
    c.finish(holes)
    return c, holes


def layout_welcome(px):
    """用意してもらった絵（黒地に白の線画、文字も入った正方形）を、黒い縁の内側いっぱいに置く。"""
    W = H = bs.SIGN
    c = bs.Canvas(W, H, px)
    c.illust("ittetsu_welcome", (bs.FRAME, bs.FRAME, W - bs.FRAME, H - bs.FRAME))
    holes = bs.corner_holes(W, H)
    c.finish(holes)
    return c, holes


def main(build_meshes=True):
    os.makedirs(bs.OUT, exist_ok=True)
    for name, lay in (("ittetsu_welcome_sign", layout_welcome), ("ittetsu_sign", layout)):
        bs.appearance(lay).save(os.path.join(bs.OUT, f"preview_{name}.png"))
        if not build_meshes:
            continue
        parts = bs.build(lay)
        write_3mf(os.path.join(bs.OUT, f"{name}.3mf"), [(name, (90, 90), parts)])
        for n, m, _ in parts:
            print(f"{name} {n:11s} {m.extents.round(1)} faces={len(m.faces)} watertight={m.is_watertight}")


if __name__ == "__main__":
    main(build_meshes="--preview" not in sys.argv)
