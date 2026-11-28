"""추가 요소: 비교 분할 / 아이템 카드(근거 등급) / P1 캐릭터 시트 / 2부작 엔딩 / 엔딩 루프"""
import math, random
from PIL import Image, ImageDraw
import lib
from lib import text, tw, box, W, H
from anim import ease, eout, clamp, tiles, dither, INK, CREAM, GOLD, WARN

GRADE_COL = {"S": (120, 210, 120), "A": (150, 200, 90), "B": (240, 196, 64), "C": (230, 130, 60)}
STATS = ["STR", "END", "VIT", "IMM", "FOC", "REC"]

def split(img_a, img_b, label_a, label_b, t):
    """두 장면을 좌우 분할. 같은 시각의 두 프레임을 넣으면 됨"""
    out = Image.new("RGB", (W, H), INK)
    out.paste(img_a.crop((46, 0, 134, H)), (0, 0))
    out.paste(img_b.crop((46, 0, 134, H)), (92, 0))
    d = ImageDraw.Draw(out)
    d.rectangle([88, 0, 91, H], fill=CREAM)
    for lab, x, c in ((label_a, 4, (120, 210, 120)), (label_b, 96, WARN)):
        box(d, x, 270, 80, 14, INK, c); text(d, x + 4, 274, lab[:12], c)
    r = 11 + int(math.sin(t * 8) * 1)
    d.ellipse([90 - r, 150 - r, 90 + r, 150 + r], fill=WARN); d.ellipse([90 - r + 2, 150 - r + 2, 90 + r - 2, 150 + r - 2], fill=INK)
    text(d, 84, 147, "VS", CREAM)
    return out

def item_card(img, t, name, effects, duration, grade, icon_col=(250, 200, 80)):
    """effects: [(text, +1/-1)]  grade: S/A/B/C — 화면 중앙으로 슬라이드 인"""
    im = img.copy(); d = ImageDraw.Draw(im)
    x = int(-170 + 182 * eout(clamp(t / 0.35))); y = 96
    h = 64 + 10 * len(effects)
    box(d, x, y, 148, h, (34, 38, 26), GOLD)
    d.rectangle([x + 6, y + 6, x + 26, y + 26], fill=(64, 68, 50))
    d.rounded_rectangle([x + 9, y + 12, x + 23, y + 20], radius=4, fill=icon_col); d.rectangle([x + 16, y + 12, x + 23, y + 20], fill=CREAM)
    text(d, x + 32, y + 7, "ITEM GET", GOLD); text(d, x + 32, y + 17, name[:18], CREAM)
    yy = y + 32
    for s, sign in effects:
        text(d, x + 8, yy, ("+ " if sign > 0 else "- ") + s[:21], (120, 210, 120) if sign > 0 else WARN); yy += 10
    text(d, x + 8, yy + 2, "TIME " + duration, CREAM)
    gc = GRADE_COL[grade]
    flash = t > 0.6 and int(t * 6) % 2 == 0 and t < 1.4
    box(d, x + 96, yy - 2, 46, 26, gc if flash else INK, gc)
    text(d, x + 100, yy + 1, "PROOF", INK if flash else gc); text(d, x + 112, yy + 11, grade, INK if flash else gc, 1)
    return im

def stat_sheet(t, before, after, ep_title="EPISODE CLEAR"):
    """P1 캐릭터 시트 카드 (엔딩). before/after: {STAT: int}"""
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); tiles(d)
    box(d, 8, 66, 150, 170, (34, 38, 26), CREAM)
    text(d, 16, 72, "P1 CHARACTER", GOLD); text(d, 16, 82, ep_title[:22], CREAM)
    d.line([14, 93, 150, 93], fill=(90, 96, 70))
    for i, s in enumerate(STATS):
        y = 100 + i * 21; b, a = before.get(s, 10), after.get(s, 10)
        q = eout(clamp((t - 0.3 - i * 0.12) / 0.4))
        v = b + (a - b) * q
        text(d, 16, y, s, CREAM)
        for k in range(15):
            fill = (64, 68, 50)
            if k < int(round(v)) * 15 // 20: fill = (120, 200, 90) if a >= b else lib.HPY
            d.rectangle([40 + k * 6, y, 44 + k * 6, y + 6], fill=fill)
        if a != b and q > 0.9:
            col = (120, 210, 120) if a > b else WARN
            text(d, 134, y, ("+" if a > b else "") + str(a - b), col)
    return im

def continued(t, part, of, next_name):
    """2~3부작 엔딩 스팅어"""
    im = Image.new("RGB", (W, H), INK); d = ImageDraw.Draw(im)
    for y in range(0, H, 4): d.line([0, y, W, y], fill=(30, 28, 44))
    r = int(30 + 4 * math.sin(t * 4))  # 보스 실루엣
    d.ellipse([90 - r, 150 - r, 90 + r, 150 + r], fill=(60, 20, 30))
    for k in range(10):
        a = k * math.pi / 5 + t; d.rectangle([90 + int(math.cos(a) * (r + 6)) - 2, 150 + int(math.sin(a) * (r + 6)) - 2, 90 + int(math.cos(a) * (r + 6)) + 2, 150 + int(math.sin(a) * (r + 6)) + 2], fill=(90, 30, 40))
    if int(t * 4) % 2 == 0:
        d.rectangle([78, 142, 84, 146], fill=WARN); d.rectangle([96, 142, 102, 146], fill=WARN)
    s = "TO BE CONTINUED"
    if t > 0.3: text(d, 90 - tw(s) // 2, 210, s[:int((t - 0.3) * 30)], CREAM)
    box(d, 50, 80, 80, 16, WARN, CREAM); text(d, 90 - tw("PART %d/%d" % (part, of)) // 2, 85, "PART %d/%d" % (part, of), CREAM)
    if t > 1.0: text(d, 90 - tw("NEXT: " + next_name) // 2, 226, "NEXT: " + next_name, GOLD)
    return im

def loop_tail(last, first, p):
    """엔딩 마지막 0.5초: 마지막 프레임 → 첫 프레임 디더 연결 (반복재생 유도)"""
    return dither(last, first, ease(p))
