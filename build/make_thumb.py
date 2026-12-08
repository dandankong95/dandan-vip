# -*- coding: utf-8 -*-
"""단단콩 머니 클럽 패스 썸네일 (크림·샴페인 골드)"""
from PIL import Image, ImageDraw, ImageFont

FD = "/workspace/work/digital_products/fonts/"
MY_B = FD + "NanumMyeongjo-Bold.ttf"
MY_R = FD + "NanumMyeongjo-Regular.ttf"
PX_B = FD + "IBMPlexSansKR-Bold.ttf"
PX_M = FD + "IBMPlexSansKR-Medium.ttf"
PX_R = FD + "IBMPlexSansKR-Regular.ttf"

CREAM = (251, 247, 240)
CREAM2 = (245, 237, 225)
INK = (43, 38, 34)
SUB = (122, 110, 98)
GOLD = (169, 134, 80)
GOLD_L = (201, 169, 97)


def centered(d, xy, text, font, fill):
    x, y = xy
    b = d.textbbox((0, 0), text, font=font)
    d.text((x - (b[2] - b[0]) / 2, y), text, font=font, fill=fill)


def build(w, h, path, square=True):
    im = Image.new("RGB", (w, h), CREAM)
    d = ImageDraw.Draw(im)
    m = int(w * 0.045)
    d.rectangle([m, m, w - m, h - m], outline=GOLD_L, width=max(2, w // 400))
    m2 = m + int(w * 0.012)
    d.rectangle([m2, m2, w - m2, h - m2], outline=GOLD_L, width=max(1, w // 900))

    # top label
    f_lab = ImageFont.truetype(PX_M, int(w * 0.030))
    centered(d, (w / 2, h * 0.115), "DANDAN MONEY CLUB", f_lab, GOLD)

    f_orn = ImageFont.truetype(MY_R, int(w * 0.036))
    centered(d, (w / 2, h * 0.165), "2026 WINTER  ·  VOL. 01", f_orn, GOLD)

    f_t = ImageFont.truetype(MY_B, int(w * (0.105 if square else 0.088)))
    centered(d, (w / 2, h * 0.245), "단단콩 머니 클럽", f_t, INK)

    f_p = ImageFont.truetype(MY_R, int(w * (0.075 if square else 0.062)))
    centered(d, (w / 2, h * (0.375 if square else 0.40)), "12월 패스", f_p, GOLD)

    # divider
    y = h * (0.505 if square else 0.545)
    d.line([w * 0.30, y, w * 0.70, y], fill=GOLD_L, width=max(1, w // 900))

    f_s = ImageFont.truetype(PX_R, int(w * (0.036 if square else 0.030)))
    centered(d, (w / 2, y + h * 0.035), "지원금 · 공모전 · 부업 · 체험단", f_s, SUB)
    centered(d, (w / 2, y + h * 0.035 + int(w * 0.052)), "한 달 알짜만 골라 담은 실전 리포트", f_s, SUB)

    # bottom badge
    by = h * (0.80 if square else 0.83)
    bw, bh = w * 0.46, h * (0.085 if square else 0.11)
    d.rounded_rectangle([w / 2 - bw / 2, by, w / 2 + bw / 2, by + bh],
                        radius=bh / 2, fill=INK)
    f_b = ImageFont.truetype(PX_B, int(bh * 0.40))
    centered(d, (w / 2, by + bh * 0.27), "12월호 · 9,900원", f_b, CREAM)

    im.save(path, quality=95)
    print("saved", path, im.size)


build(1080, 1080, "/workspace/work/dandan-vip/단단콩_머니클럽_패스_썸네일_1080.png", True)
build(1280, 720, "/workspace/work/dandan-vip/단단콩_머니클럽_패스_썸네일_16x9.png", False)
