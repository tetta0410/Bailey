"""ベイリーの横顔シルエットを写真から切り抜く（Monster 看板用）。GrabCut で犬だけを切り抜き、輪郭をなめらかにする。

dandelion … photos/bailey_dandelion.jpg（左向き・口を開けて舌ぺろ）
  芝（緑）・右上の岩・左下の影の芝は背景、黒い毛と白い毛は犬として指定。
  頭にのっているタンポポは犬ではないので、はみ出した花びらは背景にし、花の下は頭と耳として扱う。
highfive  … photos/bailey_highfive.jpg（右向き・両耳が立って、前足を上げてハイタッチ）
  床（木）・ティールのクッション・黒いドア・敷物・人の手・テニスボールは背景。
  黒い毛・白い毛・紺のパーカーは犬として指定（影にするとパーカーも体の形になる）。

出力: photos/bailey_<名前>_mask.png（切り抜いたまま）/ photos/bailey_<名前>_silhouette.png（なめらかにしたもの）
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


def cut_out_highfive():
    """photos/bailey_highfive.jpg（写真の左上が原点、座標は 1500×2000 に縮めた見た目の座標で指定）。"""
    im = np.array(ImageOps.exif_transpose(Image.open(os.path.join(HERE, "photos", "bailey_highfive.jpg"))).convert("RGB"))
    h0, w0 = im.shape[:2]
    sm = cv2.resize(im, (int(w0 * S), int(h0 * S)), interpolation=cv2.INTER_AREA)
    bgr = cv2.cvtColor(sm, cv2.COLOR_RGB2BGR)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, sat, val = [hsv[..., i].astype(int) for i in range(3)]
    k = S * w0 / 1500.0
    ys, xs = np.mgrid[0:sm.shape[0], 0:sm.shape[1]]
    dx, dy = xs / k, ys / k

    def polymask(pts, erode=0):
        m = np.zeros(sm.shape[:2], np.uint8)
        cv2.fillPoly(m, [(np.array(pts, float) * k).astype(np.int32)], 1)
        if erode:
            m = cv2.erode(m, np.ones((erode, erode), np.uint8))
        return m.astype(bool)
    # 犬のだいたいの範囲（耳・鼻先・上げた前足・パーカー）
    dog = [(150, 420), (250, 470), (330, 515), (400, 450), (425, 345), (480, 345), (560, 470), (640, 525), (800, 545),
           (880, 555), (950, 565), (975, 600), (968, 680), (900, 745), (840, 800), (860, 1000), (905, 1040),
           (1100, 760), (1200, 520), (1255, 440), (1265, 520), (1255, 800), (1200, 900), (1240, 1100), (1230, 1450),
           (1050, 1400), (960, 1500), (940, 1700), (800, 1800), (700, 1900), (760, 2000), (400, 2000), (150, 1900),
           (30, 1850), (100, 1750), (260, 1700), (285, 1500), (290, 1050), (275, 900), (190, 700), (140, 560)]
    inpoly, core = polymask(dog), polymask(dog, erode=22)
    mask = np.full(sm.shape[:2], cv2.GC_BGD, np.uint8)
    mask[inpoly] = cv2.GC_PR_FGD
    grow = cv2.dilate(inpoly.astype(np.uint8), np.ones((41, 41), np.uint8)).astype(bool)
    mask[grow & ~inpoly] = cv2.GC_PR_BGD
    floor = (h >= 8) & (h <= 28) & (sat > 70) & (val > 110)
    teal = (h >= 85) & (h <= 108) & (sat > 60)
    mask[(floor | teal) & ~core] = cv2.GC_BGD
    mask[(dx > 300) & (dx < 820) & (dy < 335)] = cv2.GC_BGD           # 黒いドア
    mask[(dx > 560) & (dx < 870) & (dy > 370) & (dy < 505)] = cv2.GC_BGD   # 敷物
    mask[(dx > 1268) & (dy < 1000)] = cv2.GC_BGD                      # 手
    ball = (dx - 262) ** 2 + (dy - 1860) ** 2 < 80 ** 2
    mask[ball] = cv2.GC_BGD                                           # テニスボール
    dark, white = val < 60, (val > 200) & (sat < 40)
    navy = (h >= 108) & (h <= 135) & (sat > 50) & (val < 120)         # パーカー
    mask[core & (dark | white | navy) & ~ball] = cv2.GC_FGD
    bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
    cv2.grabCut(bgr, mask, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
    m = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
    ff = m.copy()
    cv2.floodFill(ff, None, (0, 0), 128)
    m[ff == 0] = 255
    return m


def smooth(m, sigma=5):
    b = (cv2.GaussianBlur(m.astype(float) / 255, (0, 0), sigma) > 0.5).astype(np.uint8) * 255
    b = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(b)
    return np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)


def main():
    m = cut_out()
    cv2.imwrite(MASK, m)
    cv2.imwrite(SIL, smooth(m))
    m = cut_out_highfive()
    hf_mask = os.path.join(HERE, "photos", "bailey_highfive_mask.png")
    hf_sil = os.path.join(HERE, "photos", "bailey_highfive_silhouette.png")
    cv2.imwrite(hf_mask, m)
    cv2.imwrite(hf_sil, smooth(m, sigma=4))
    print("wrote", MASK, SIL, hf_mask, hf_sil)


if __name__ == "__main__":
    main()
