"""一鉄の写真（ittetsu_ball.jpg: 頭にボールをのせて、あごをクッションにのせている）から、
一鉄の頭（両耳・顔）と頭の上のボールだけを切り抜き、白黒の濃淡の絵にする（Welcome 看板用）。

GrabCut で切り抜く。部屋の背景・人の上着（紺とティール）・赤いクッション・一鉄の着ている灰色の服は背景。
右の耳の先は写真の右の端で切れているので、そこはまっすぐになる。
濃淡は写真のまま（明るさを少し広げてメリハリをつけるだけ）。背景は透明。

出力: 3d/illust/ittetsu_ball_cutout.png（透明背景の白黒の絵）
"""
import os

import cv2
import numpy as np
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
PHOTO = os.path.join(HERE, "ittetsu_ball.jpg")
OUT = os.path.join(os.path.dirname(HERE), "illust", "ittetsu_ball_cutout.png")


def cut_out(im):
    bgr = cv2.cvtColor(im, cv2.COLOR_RGB2BGR)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, sat, val = [hsv[..., i].astype(int) for i in range(3)]
    H, W = im.shape[:2]
    ys, xs = np.mgrid[0:H, 0:W]

    def poly(pts):
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.array(pts, np.int32)], 1)
        return m.astype(bool)
    mask = np.full((H, W), cv2.GC_PR_BGD, np.uint8)
    rough = poly([(280, 470), (545, 470), (560, 720), (640, 750), (760, 700), (930, 630), (976, 630), (976, 940),
                  (900, 1000), (760, 1030), (700, 1080), (680, 1300), (650, 1460), (400, 1470), (150, 1420),
                  (70, 1330), (60, 1100), (80, 900), (95, 700), (110, 600), (150, 560), (210, 580), (250, 700),
                  (280, 700)])
    mask[rough] = cv2.GC_PR_FGD
    ball = (h >= 95) & (h <= 115) & (sat > 80) & (xs > 280) & (xs < 545) & (ys > 470) & (ys < 725)
    face = poly([(160, 760), (640, 770), (670, 1000), (600, 1290), (420, 1390), (170, 1300), (110, 1000), (130, 820)])
    lear = poly([(140, 610), (175, 590), (210, 660), (225, 800), (200, 930), (135, 930), (120, 780)])
    rear = poly([(730, 760), (880, 680), (945, 670), (950, 760), (900, 880), (790, 960), (710, 900)])
    mask[ball | face | lear | rear] = cv2.GC_FGD
    mask[((h <= 8) | (h >= 170)) & (sat > 90)] = cv2.GC_BGD                 # 赤いクッション
    mask[ys < 465] = cv2.GC_BGD                                              # 部屋
    mask[(xs < 70) & (ys < 1150)] = cv2.GC_BGD                               # 人の腕
    mask[ys > 1480] = cv2.GC_BGD                                             # クッション
    mask[(xs > 730) & (ys > 1010)] = cv2.GC_BGD                              # 灰色の服
    mask[poly([(700, 1030), (976, 960), (976, 1676), (600, 1676), (640, 1450), (668, 1250), (672, 1100)])] = cv2.GC_BGD
    teal = (h >= 88) & (h <= 120) & (sat > 55) & (xs < 280) & (ys < 1150)
    mask[teal] = cv2.GC_BGD                                                  # 人の上着
    mask[poly([(95, 745), (90, 850), (75, 950), (70, 1050), (78, 1140), (140, 1140), (140, 760)]) & ~teal] = cv2.GC_FGD
    mask[(xs > 560) & (ys < 630) & ~ball] = cv2.GC_BGD                       # 右の耳の上
    mask[(xs > 955) & (ys > 930) & (ys < 1060)] = cv2.GC_BGD
    mask[(xs < 60) & (ys > 1100)] = cv2.GC_BGD                               # 左下（敷物）
    bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
    cv2.grabCut(bgr, mask, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
    m = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
    # 輪郭をなめらかに（ひげ・毛先の細いとげを消す）、中の穴を埋める
    m = (cv2.GaussianBlur(m.astype(float) / 255, (0, 0), 2.5) > 0.5).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
    ff = m.copy()
    cv2.floodFill(ff, None, (0, 0), 128)
    m[ff == 0] = 255
    return m


def tone(im, m):
    """写真の明るさ（0..1）。CLAHE で毛並みのメリハリを出し、一鉄の中で暗い所〜明るい所を 0.03〜0.97 に広げる。"""
    lab = cv2.cvtColor(im, cv2.COLOR_RGB2LAB)
    L = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(lab[..., 0]).astype(float) / 255
    inside = m > 0
    lo, hi = np.percentile(L[inside], [2, 98])
    return np.clip((L - lo) / (hi - lo) * 0.94 + 0.03, 0, 1)


def main():
    im = np.array(ImageOps.exif_transpose(Image.open(PHOTO)).convert("RGB"))
    m = cut_out(im)
    g = (tone(im, m) * 255).astype(np.uint8)
    alpha = cv2.GaussianBlur(m, (0, 0), 0.8)
    ys, xs = np.nonzero(m)
    sl = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
    rgba = np.dstack([g, g, g, alpha])[sl]
    Image.fromarray(rgba, "RGBA").save(OUT)
    print("wrote", OUT, rgba.shape)


if __name__ == "__main__":
    main()
