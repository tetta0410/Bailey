"""ベイリーの横顔シルエットを写真 photos/bailey_dandelion.jpg から切り抜く（Monster 看板用）。

GrabCut で犬だけを切り抜く。芝（緑）・右上の岩・左下の影の芝は背景、黒い毛と白い毛は犬として指定。
頭にのっているタンポポは犬ではないので、はみ出した花びらは背景にし、花の下は頭と耳として扱う。
最後に輪郭をなめらかにして、ひげなどの細い所を消す。

出力: photos/bailey_dandelion_mask.png（切り抜いたまま）/ photos/bailey_dandelion_silhouette.png（なめらかにしたもの）
どちらも写真の半分の大きさ。
"""
import os

import cv2
import numpy as np
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
PHOTO = os.path.join(HERE, "photos", "bailey_dandelion.jpg")
MASK = os.path.join(HERE, "photos", "bailey_dandelion_mask.png")
SIL = os.path.join(HERE, "photos", "bailey_dandelion_silhouette.png")
S = 0.5


def cut_out():
    im = np.array(ImageOps.exif_transpose(Image.open(PHOTO)).convert("RGB"))
    h0, w0 = im.shape[:2]
    sm = cv2.resize(im, (int(w0 * S), int(h0 * S)), interpolation=cv2.INTER_AREA)
    bgr = cv2.cvtColor(sm, cv2.COLOR_RGB2BGR)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, sat, val = [hsv[..., i].astype(int) for i in range(3)]
    ys, xs = np.mgrid[0:sm.shape[0], 0:sm.shape[1]]
    px, py = xs / S, ys / S                                    # 写真の画素の座標
    mask = np.full(sm.shape[:2], cv2.GC_PR_BGD, np.uint8)
    inside = (px > 235) & (px < 1300) & (py > 60)
    mask[inside] = cv2.GC_PR_FGD
    mask[(h >= 36) & (h <= 95) & (sat > 60)] = cv2.GC_BGD      # 芝
    mask[(py < 720) & (px > 1290)] = cv2.GC_BGD                # 右上の岩
    mask[(px < 640) & (py > 1450)] = cv2.GC_BGD                # 左下の影の芝（舌の先より下）
    dark, white = val < 50, (val > 200) & (sat < 40)
    fg = (white & inside) | (dark & inside & (py < 1450))
    mask[fg & (mask != cv2.GC_BGD)] = cv2.GC_FGD
    yellow = (h >= 15) & (h <= 35) & (sat > 90) & (val > 140) & (px > 620) & (px < 860) & (py > 370) & (py < 540)
    mask[yellow & ~((px >= 785) & (py < 450))] = cv2.GC_FGD    # タンポポの下は頭と耳
    mask[yellow & (px >= 785) & (py < 450)] = cv2.GC_BGD       # はみ出した花びらは背景
    mask[(px > 645) & (px < 830) & (py > 195) & (py < 470) & (val < 110)] = cv2.GC_FGD   # 左の耳
    bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
    cv2.grabCut(bgr, mask, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
    m = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
    ff = m.copy()
    cv2.floodFill(ff, None, (0, 0), 128)
    m[ff == 0] = 255                                           # 中の穴を埋める
    return m


def smooth(m):
    b = (cv2.GaussianBlur(m.astype(float) / 255, (0, 0), 5) > 0.5).astype(np.uint8) * 255
    b = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(b)
    return np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)


def main():
    m = cut_out()
    cv2.imwrite(MASK, m)
    cv2.imwrite(SIL, smooth(m))
    print("wrote", MASK, SIL)


if __name__ == "__main__":
    main()
