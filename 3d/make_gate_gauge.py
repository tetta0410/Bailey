"""ゲートの横木の幅を測るゲージ板（溝の幅 16〜25mm を 1mm ずつ）。黒1色、平置き、10分ほど。

上の辺に 16〜20mm、下の辺に 21〜25mm の溝。それぞれの溝の横に幅の数字を浮き文字で入れる。
横木の上に順に当てて「すっと入るいちばん狭い溝」の数字を教えてもらう。
出力: 3d/out/gate_gauge.3mf
"""
import os
import sys

import shapely
from shapely import affinity
from shapely.geometry import box

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ittetsu"))
from make_bailey import extrude, text_poly  # noqa: E402
from make_pencase import write_3mf  # noqa: E402

OUT = os.path.join(HERE, "out")
W, H, T = 160.0, 56.0, 3.0
DEPTH = 14.0          # 溝の深さ
TOOTH = 6.0           # 溝と溝のあいだ


def row(widths, y_edge, sign):
    """y_edge の辺から内側（sign の向き）へ溝を彫る。溝の中心 x の一覧も返す。"""
    total = sum(widths) + TOOTH * (len(widths) - 1)
    x = (W - total) / 2
    slots, centers = [], []
    for w in widths:
        y0, y1 = sorted((y_edge - sign, y_edge + sign * DEPTH))
        slots.append(box(x, y0, x + w, y1))
        centers.append((x + w / 2, w))
        x += w + TOOTH
    return slots, centers


def main():
    top, ct = row(list(range(16, 21)), H, -1)
    bot, cb = row(list(range(21, 26)), 0, 1)
    plate = box(0, 0, W, H).difference(shapely.union_all(top + bot))
    m = extrude(plate, T, 0)
    labels = []
    for (cx, w), y in [(c, H - DEPTH - 6) for c in ct] + [(c, DEPTH + 6) for c in cb]:
        t = text_poly(str(w), 6.0)
        labels.append(affinity.translate(t, cx, y))
    m = m.union(extrude(shapely.union_all(labels), 0.8, T))
    os.makedirs(OUT, exist_ok=True)
    write_3mf(os.path.join(OUT, "gate_gauge.3mf"), [("gate_gauge", (90, 90), [("gauge", m, 2)])])
    print(f"gauge {m.extents.round(1)} watertight={m.is_watertight}")
    return m


if __name__ == "__main__":
    main()
