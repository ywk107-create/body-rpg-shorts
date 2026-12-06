"""37편 화생방 대피(updown·sealroom·windway·cover)·38편 대피소 찾기(sheltersign·places·mapsearch·walkway). f(t, a) → 270x480 RGB
화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막). 차분한 안내 톤: 폭발·피해 묘사 없음"""
import math
import numpy as np
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD, F11, FB11, FB22
from kit import clamp, ease, eout, col, center_text
from kit_23_24 import big, note

GAS = np.array((186, 196, 96), np.float32)
SKIN, SKIN_D = (214, 168, 128), (176, 128, 96)
GREEN, ORANGE, BLUE, SRED = (22, 120, 88), (240, 134, 32), (28, 146, 200), (190, 36, 34)

def chip_c(d, y, s, c=CYAN):
    w = FB11.getlength(s) + 12; ui.chip(d, ((W - w) / 2, y), s, c)

def arrow(d, x0, y0, x1, y1, c, w=5, head=10):
    ang = math.atan2(y1 - y0, x1 - x0)
    tip = (x1, y1)
    l = (x1 - head * math.cos(ang - 0.6), y1 - head * math.sin(ang - 0.6))
    r = (x1 - head * math.cos(ang + 0.6), y1 - head * math.sin(ang + 0.6))
    bx, by = x1 - head * 0.7 * math.cos(ang), y1 - head * 0.7 * math.sin(ang)
    d.line([x0, y0, bx, by], fill=INK, width=w + 2); d.polygon([tip, l, r], fill=c, outline=INK)
    d.line([x0, y0, bx, by], fill=c, width=w)

def man(d, x, y, c=CREAM, s=1.0):
    """발 위치 (x,y) 작은 사람"""
    k = lambda v: int(round(v * s))
    d.ellipse([x - k(4), y - k(20), x + k(4), y - k(12)], fill=c, outline=INK)
    d.rectangle([x - k(3), y - k(12), x + k(3), y - k(5)], fill=c)
    d.line([x - k(2), y - k(5), x - k(4), y], fill=c, width=2); d.line([x + k(2), y - k(5), x + k(4), y], fill=c, width=2)

def gas_layer(im, t, y_top, dens):
    """y_top 아래로 깔리는 옅은 가스(픽셀 계단)"""
    if dens <= 0: return im
    arr = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    edge = y_top + 6 * np.sin(xx / 19.0 + t * 1.3) + 4 * np.sin(xx / 7.0 - t * 2.1)
    a = np.clip((yy - edge) / 26.0, 0, 1) * (0.55 + 0.12 * np.sin(xx / 11.0 + yy / 9.0 + t))
    a[yy > 287] = 0
    a = np.round(a * dens * 6) / 6
    arr = arr * (1 - a[..., None]) + GAS * a[..., None]
    return Image.fromarray(arr.astype(np.uint8))

# ---------------- 37편 ----------------
def updown(t, a):
    """건물 단면(5층+지하). args: mode=ask|gas(무거운 가스가 깔림)|up(위층으로)|down(지하로), top, foot"""
    mode = a.get("mode", "ask")
    im = ui.grad((78, 112, 150), (150, 174, 190)); d = ImageDraw.Draw(im)
    d.polygon([(0, 288), (0, 250), (30, 232), (66, 252), (90, 288)], fill=(86, 110, 72))  # 언덕
    d.rectangle([0, 288, W, 345], fill=(108, 84, 62)); d.rectangle([0, 288, W, 291], fill=(72, 108, 62))
    bx0, bx1, fh = 92, 200, 30
    d.rectangle([bx0 - 3, 135, bx1 + 3, 288], fill=INK); d.rectangle([bx0, 138, bx1, 288], fill=(190, 182, 164))
    for i in range(5):
        y = 138 + i * fh
        d.line([bx0, y + fh, bx1, y + fh], fill=INK, width=2)
        for x in (100, 126, 152, 178):
            d.rectangle([x, y + 7, x + 14, y + 20], fill=(70, 96, 122), outline=INK)
        ui.ktext(d, (bx1 + 7, y + 9), f"{5 - i}층", CREAM, F11)
    d.rectangle([bx0 - 3, 288, bx1 + 3, 338], fill=INK); d.rectangle([bx0, 291, bx1, 335], fill=(92, 90, 86))
    ui.ktext(d, (bx1 + 7, 306), "지하", CREAM, F11)
    if mode == "gas":
        p = eout(t / 2.2)
        im = gas_layer(im, t, 290 - 66 * p, 1.0); d = ImageDraw.Draw(im)
        for i in range(5):
            y = 150 + ((t * 38 + i * 31) % 110)
            x = 18 + i * 54 + (i % 2) * 8
            if x < 86 or x > 232: arrow(d, x, y, x, y + 18, (222, 228, 130), 3, 7)
    elif mode == "up":
        im = gas_layer(im, t, 232, 1.0); d = ImageDraw.Draw(im)
        p = ease((t - 0.3) / 2.2)
        man(d, 146, int(286 - p * 118), GOLD, 1.15)
        arrow(d, 62, 224, 62, 224 - 90 * eout((t - 0.2) / 0.8) - 1, GOLD, 8, 14)
    elif mode == "down":
        p = ease((t - 0.3) / 2.2)
        man(d, 146, int(228 + p * 104), GOLD, 1.15)
        arrow(d, 62, 190, 62, 190 + 130 * eout((t - 0.2) / 0.8) + 1, CYAN, 8, 14)
    else:
        im = gas_layer(im, t, 262, 0.7); d = ImageDraw.Draw(im)
        b = 3 * math.sin(t * 4)
        arrow(d, 60, 215, 60, 150 + b, GOLD, 8, 14); arrow(d, 60, 270, 60, 330 - b, CYAN, 8, 14)
        man(d, 232, 286, CREAM, 1.3)
        if int(t * 2.5) % 2 == 0 or t < 0.8: big(im, 250, 218, "?", GOLD, 2)
    if a.get("top") and t > 0.2: chip_c(d, 103, a["top"], col(a.get("top_color", "gold")))
    if a.get("foot") and t > a.get("foot_t", 1.0): note(d, 8, 326, a["foot"], CREAM)
    return im

def sealroom(t, a):
    """실내 밀폐. args: win_t(창문 닫힘), door_t, fan_t(환풍기·공조 정지), tape[t0,t1], radio_t(TV 안내), done(처음부터 닫힌 상태), top"""
    done = a.get("done", [])
    def prog(key, name, d_=0.7):
        if name in done: return 1.0
        v = a.get(key)
        return 0.0 if v is None else ease((t - v) / d_)
    pw, pd, pf = prog("win_t", "win"), prog("door_t", "door"), prog("fan_t", "fan", 0.2)
    im = ui.grad((96, 86, 72), (74, 66, 56)); d = ImageDraw.Draw(im)
    d.rectangle([0, 292, W, 345], fill=(118, 90, 62)); d.line([0, 292, W, 292], fill=INK, width=2)
    for x in range(0, W, 34): d.line([x, 294, x - 20, 345], fill=(96, 72, 50))
    # 창문
    d.rectangle([16, 140, 128, 236], fill=INK); d.rectangle([19, 143, 125, 233], fill=(130, 160, 180))
    for i in range(14):
        x = 19 + (i * 23 + t * 16) % 100; y = 150 + (i * 29) % 76
        d.rectangle([x, y, x + 5, y + 2], fill=(188, 196, 110))
    gap = 50 * (1 - pw)  # 오른쪽 창짝이 닫힘
    for x0 in (19, 72 - gap):
        d.rectangle([x0, 143, x0 + 53, 233], outline=(226, 222, 208), width=3)
        d.line([x0 + 8, 156, x0 + 22, 148], fill=(214, 236, 244), width=2)
    # 문
    d.rectangle([180, 150, 250, 292], fill=INK); d.rectangle([183, 153, 247, 292], fill=(130, 160, 180) if pd < 1 else (60, 50, 40))
    w = 24 + 40 * pd
    d.rectangle([183, 153, 183 + w, 292], fill=(150, 104, 66), outline=INK)
    d.ellipse([183 + w - 10, 222, 183 + w - 4, 228], fill=GOLD)
    # 환풍기
    cx, cy = 154, 140
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=(196, 196, 186), outline=INK, width=2)
    ang = (t if pf < 1 else a.get("fan_t", 0) if "fan" not in done else 0) * 11
    for k in range(3):
        g = ang + k * 2.094
        d.line([cx, cy, cx + 13 * math.cos(g), cy + 13 * math.sin(g)], fill=(80, 84, 80), width=5)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=INK)
    if pf >= 1: ui.chip(d, (cx - 14, cy + 22), "OFF", RED)
    # 에어컨
    d.rectangle([34, 102 + 12, 118, 132], fill=(226, 224, 214), outline=INK)
    d.line([40, 126, 112, 126], fill=(120, 120, 114), width=2)
    if pf < 1:
        for k in range(3):
            y = 135 + ((t * 14 + k * 4) % 10)
            d.line([46 + k * 24, y, 58 + k * 24, y + 1], fill=(200, 230, 240))
    d.ellipse([108, 117, 112, 121], fill=HUD if pf < 1 else RED)
    # 테이프
    tp = a.get("tape")
    p = 1.0 if "tape" in done else (0.0 if not tp else clamp((t - tp[0]) / max(0.1, tp[1] - tp[0])))
    if p > 0:
        segs = [((16, 140), (128, 140)), ((128, 140), (128, 236)), ((128, 236), (16, 236)), ((16, 236), (16, 140)),
                ((72, 140), (72, 236)), ((180, 150), (250, 150)), ((250, 150), (250, 292)), ((180, 292), (180, 150))]
        n = p * len(segs)
        for i, (s, e) in enumerate(segs):
            q = clamp(n - i)
            if q > 0: d.line([s[0], s[1], s[0] + (e[0] - s[0]) * q, s[1] + (e[1] - s[1]) * q], fill=(214, 186, 112), width=7)
    man(d, 148, 316, CREAM, 1.7)
    # TV
    rt = a.get("radio_t")
    d.rectangle([30, 262, 100, 308], fill=INK); on = rt is not None and t > rt
    d.rectangle([34, 266, 96, 304], fill=(34, 70, 96) if on else (30, 32, 30))
    if on:
        center = 65 - F11.getlength("안내방송") / 2
        ui.ktext(d, (center, 270), "안내방송", CREAM, F11, None)
        for k in range(7):
            h = 3 + 7 * abs(math.sin(t * 6 + k))
            d.rectangle([43 + k * 7, 294 - h / 2, 46 + k * 7, 294 + h / 2], fill=HUD)
    for key, name, xy, s in (("win_t", "win", (36, 242), "창문 닫기"), ("door_t", "door", (186, 300), "문 닫기"), ("tape", "tape", (92, 322), "틈 밀폐")):
        v = a.get(key)
        if v is not None and t > (v[1] if key == "tape" else v + 0.7): ui.chip(d, xy, s, GOLD)
    if a.get("top") and t > 0.2: chip_c(d, 96, a["top"], col(a.get("top_color", "cyan")))
    return im

def windway(t, a):
    """위에서 본 야외 대피: 바람 → 옆(측방)의 높은 곳. args: move[t0,t1], wind_text, high_text, warn_text, top"""
    im = ui.grad((70, 96, 62), (58, 82, 52)); d = ImageDraw.Draw(im)
    for i in range(40):
        x, y = (i * 67) % W, 96 + (i * 43) % 246
        d.rectangle([x, y, x + 2, y + 1], fill=(88, 116, 74))
    for r, c in ((60, (110, 130, 78)), (44, (134, 148, 90)), (28, (160, 166, 106))):  # 높은 곳(등고선)
        d.ellipse([172 - r, 150 - r * 0.66, 172 + r, 150 + r * 0.66], fill=c, outline=(80, 96, 56))
    for i in range(34):  # 오염 구름: 왼→오른쪽으로 퍼짐
        u = (i * 0.137 + t * 0.09) % 1.0
        x = 20 + u * 270; y = 268 + math.sin(i * 2.3) * (8 + 40 * u)
        r = 5 + 11 * u
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(176, 182, 96) if i % 2 else (196, 202, 116))
    d.ellipse([8, 254, 36, 282], fill=(150, 150, 70), outline=INK, width=2)
    for k in range(3):
        x = 14 + ((t * 40 + k * 70) % 190)
        arrow(d, x, 322, x + 34, 322, CREAM, 4, 9)
    ui.ktext(d, (214, 316), a.get("wind_text", "바람"), CREAM, FB11)
    t0, t1 = a.get("move", [0.6, 2.8]); p = ease((t - t0) / max(0.1, t1 - t0))
    x, y = 152 + 18 * p, 270 - 112 * p
    for k in range(10):
        q = k / 10
        if q < p: d.rectangle([152 + 18 * q - 1, 262 - 112 * q, 152 + 18 * q + 1, 265 - 112 * q], fill=GOLD)
    man(d, int(x), int(y), GOLD, 1.4)
    if a.get("warn_text") and t > 0.4:
        gx = 218
        d.line([gx - 6, 262, gx + 6, 274], fill=RED, width=4); d.line([gx + 6, 262, gx - 6, 274], fill=RED, width=4)
        note(d, 150, 286, a["warn_text"], RED)
    if t > t1 - 0.4: ui.callout(d, (190, 142), (180, 100), a.get("high_text", "옆쪽 높은 곳"), GOLD)
    if a.get("top") and t > 0.2: ui.chip(d, (8, 100), a["top"], CYAN)
    return im

def cover(t, a):
    """호흡기·피부 보호와 씻기. args: mode=cover|wash|bag, items[{text,t,at}], timer_text, top"""
    mode = a.get("mode", "cover")
    im = ui.grad((64, 84, 100), (40, 52, 64)); d = ImageDraw.Draw(im)
    cx = 135
    if mode == "cover":
        d.polygon([(cx - 100, 345), (cx - 82, 280), (cx - 38, 264), (cx + 38, 264), (cx + 82, 280), (cx + 100, 345)], fill=(96, 108, 128), outline=INK)
        d.ellipse([cx - 56, 128, cx + 56, 268], fill=(80, 92, 112), outline=INK, width=2)  # 후드
        d.ellipse([cx - 40, 150, cx + 40, 256], fill=SKIN, outline=INK, width=2)
        d.chord([cx - 40, 148, cx + 40, 208], 180, 360, fill=(60, 44, 34))
        for ex in (-15, 15):
            d.rectangle([cx + ex - 4, 192, cx + ex + 3, 196], fill=INK)
            d.line([cx + ex - 7, 186, cx + ex + 6, 185], fill=(60, 44, 34), width=2)
        p = eout((t - 0.5) / 0.6); y = 345 - (345 - 205) * p  # 물수건이 코·입으로
        d.polygon([(cx - 36, y), (cx + 36, y), (cx + 30, y + 40), (cx, y + 48), (cx - 30, y + 40)], fill=(220, 232, 236), outline=INK)
        for k in (12, 22, 32): d.line([cx - 26, y + k, cx + 26, y + k], fill=(160, 196, 210))
        d.ellipse([cx - 44, y + 22, cx - 22, y + 48], fill=SKIN_D, outline=INK)
        d.polygon([(cx - 44, y + 36), (cx - 26, y + 46), (cx - 56, 345), (cx - 86, 345)], fill=(96, 108, 128), outline=INK)
    elif mode == "wash":
        d.rectangle([58, 108, 92, 132], fill=(180, 186, 190), outline=INK); d.rectangle([84, 116, 142, 130], fill=(180, 186, 190), outline=INK)
        d.rectangle([128, 128, 142, 142], fill=(150, 156, 160), outline=INK)
        for k in range(22):
            y = 144 + (k * 11 + t * 130) % 112; x = 129 + (k % 4) * 3
            d.line([x, y, x, y + 7], fill=(140, 206, 240), width=2)
        d.polygon([(0, 262), (96, 246), (152, 246), (176, 258), (164, 272), (96, 276), (0, 300)], fill=SKIN, outline=INK)
        for k in range(5): d.line([140, 249 + k * 5, 172, 252 + k * 4], fill=SKIN_D)
        for i in range(16):
            r = 3 + (i % 3) * 2; x = 96 + (i * 23) % 76 + 2 * math.sin(t * 3 + i); y = 244 + (i * 13) % 34
            if t > 0.2 + i * 0.07: d.ellipse([x - r, y - r, x + r, y + r], outline=(236, 246, 250), width=1)
        d.rectangle([28, 300, 242, 340], fill=(206, 212, 214), outline=INK, width=2)
        if t > 0.8:
            big(im, 206, 150, a.get("timer_text", "15분+"), GOLD, 2); d = ImageDraw.Draw(im)
            d.rectangle([166, 214, 246, 222], fill=INK)
            d.rectangle([168, 216, 168 + 76 * clamp((t - 0.8) / 2.4), 220], fill=GOLD)
    else:  # bag
        p = ease((t - 0.4) / 1.4)
        d.polygon([(78, 190), (192, 190), (220, 322), (50, 322)], fill=(150, 178, 190), outline=INK)
        sy = 120 + p * 140
        d.polygon([(104, sy), (122, sy - 10), (148, sy - 10), (166, sy), (186, sy + 18), (172, sy + 30), (160, sy + 20),
                   (160, sy + 50), (110, sy + 50), (110, sy + 20), (98, sy + 30), (84, sy + 18)], fill=(110, 122, 84), outline=INK)
        for x in range(66, 214, 26): d.line([x + 12, 198, x, 316], fill=(206, 228, 236))
        if p >= 1:
            q = eout((t - 1.9) / 0.5)
            d.polygon([(78, 190), (192, 190), (135 + 14 * (1 - q), 190 + 26 * q)], fill=(176, 204, 214), outline=INK)
            if q >= 1:
                d.polygon([(135, 214), (112, 178), (124, 172)], fill=(176, 204, 214), outline=INK)
                d.polygon([(135, 214), (158, 178), (146, 172)], fill=(176, 204, 214), outline=INK)
                d.rectangle([126, 208, 144, 218], fill=GOLD, outline=INK)
                ui.chip(d, (168, 160), "밀봉", GOLD)
    for it in a.get("items", []):
        if t > it.get("t", 0.8): ui.chip(d, tuple(it["at"]), it["text"], col(it.get("color", "cyan")))
    if a.get("top") and t > 0.2: chip_c(d, 96, a["top"], GOLD)
    return im

# ---------------- 38편 ----------------
def emblem(d, cx, cy, r):
    """대피소 표지의 표장: 흰 원 테두리 안 녹색 고리 + 주황 원 + 파란 삼각형 (민방위기본법 시행령 별표1 색 구성)"""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CREAM)
    r1 = r * 0.9; d.ellipse([cx - r1, cy - r1, cx + r1, cy + r1], fill=GREEN)
    r2 = r * 0.72; d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=CREAM)
    d.rectangle([cx - r * 0.07, cy - r1 - 1, cx + r * 0.07, cy - r2 + 1], fill=CREAM)
    d.rectangle([cx - r * 0.07, cy + r2 - 1, cx + r * 0.07, cy + r1 + 1], fill=CREAM)
    r3 = r * 0.62; d.ellipse([cx - r3, cy - r3, cx + r3, cy + r3], fill=ORANGE)
    q = r * 0.5; d.polygon([(cx, cy - q), (cx + q * 0.87, cy + q * 0.5), (cx - q * 0.87, cy + q * 0.5)], fill=BLUE)

def plate(im, x, y, w, h, foreign=True):
    """안내표지판(빨간 바탕). 좌상단 x,y"""
    d = ImageDraw.Draw(im)
    d.rectangle([x - 3, y - 3, x + w + 3, y + h + 3], fill=INK); d.rectangle([x, y, x + w, y + h], fill=SRED)
    cx = x + w / 2
    emblem(d, cx, y + h * 0.31, min(w * 0.36, h * 0.26))
    k = 2 if w >= 120 else 1
    if w >= 60:
        big(im, cx, y + h * 0.58, "대피소", (255, 255, 255), k); d = ImageDraw.Draw(im)
    if w >= 110:
        center_s = lambda yy, s, f: ui.ktext(d, (cx - f.getlength(s) / 2, yy), s, (255, 255, 255), f, None)
        center_s(y + h * 0.775, "SHELTER", FB11)
        if foreign:
            d.line([x + 8, y + h * 0.87, x + w - 8, y + h * 0.87], fill=CREAM)
            center_s(y + h * 0.9, "영·중·일 병기", F11)
    return d

def runner(d, x, y, c):
    """왼쪽으로 달리는 사람 모양(유도표지)"""
    d.ellipse([x - 4, y - 34, x + 10, y - 20], fill=c)
    d.line([x + 6, y - 18, x + 16, y + 6], fill=c, width=10)
    d.line([x + 6, y - 14, x - 14, y - 6], fill=c, width=6); d.line([x + 10, y - 12, x + 28, y - 2], fill=c, width=6)
    d.line([x + 16, y + 6, x - 2, y + 18, x - 4, y + 36], fill=c, width=8)
    d.line([x + 16, y + 6, x + 26, y + 20, x + 44, y + 26], fill=c, width=8)

def sheltersign(t, a):
    """대피소 표지. args: mode=wall(건물 지하 입구의 표지, zoom)|parts(callouts[{text,t,part:bg|circle|tri|text}])|guide(유도표지판: 흰 바탕+파란 사람+10m), top, foot, q"""
    mode = a.get("mode", "wall")
    im = ui.grad((112, 112, 108), (76, 76, 74)); d = ImageDraw.Draw(im)
    for y in range(96, 346, 18):
        d.line([0, y, W, y], fill=(96, 96, 92))
        for x in range((y // 18 % 2) * 22, W, 44): d.line([x, y, x, y + 18], fill=(96, 96, 92))
    if mode == "wall":
        d.rectangle([128, 152, 258, 345], fill=INK); d.rectangle([132, 156, 254, 345], fill=(30, 32, 34))
        for i in range(9):  # 내려가는 계단
            y = 232 + i * 13; ins = 4 + (8 - i) * 4
            d.rectangle([132 + ins, y, 254 - ins, y + 6], fill=(70 + i * 10, 70 + i * 10, 68 + i * 10))
        big(im, 193, 166, "지하", CREAM, 1)
        z = 1.0 + 0.06 * eout(t / 2.5)
        w, h = int(106 * z), int(140 * z)
        d = plate(im, 14, 128, w, h, False)
        if a.get("q") and t > 0.5 and int(t * 2.5) % 3: big(im, 193, 196, "?", GOLD, 2)
        d = ImageDraw.Draw(im)
    elif mode == "parts":
        d = plate(im, 24, 108, 150, 222)
        anchors = {"bg": (166, 206), "circle": (126, 176), "tri": (99, 172), "text": (150, 244), "foreign": (134, 314)}
        ys = {"bg": 268, "circle": 142, "tri": 112, "text": 224, "foreign": 286}
        for c in a.get("callouts", []):
            if t > c.get("t", 0.5): ui.callout(d, anchors[c["part"]], (184, ys[c["part"]]), c["text"], GOLD)
    else:  # guide
        x, y, w, h = 10, 150, 250, 130
        d.rectangle([x - 3, y - 3, x + w + 3, y + h + 3], fill=INK); d.rectangle([x, y, x + w, y + h], fill=(244, 244, 238))
        d = plate(im, 18, 158, 88, 114, False)
        ui.ktext(d, (62 - FB11.getlength("SHELTER") / 2, 256), "SHELTER", (255, 255, 255), FB11, None)
        blue = (46, 74, 148)
        sh = -4 * abs(math.sin(t * 3))
        runner(d, 196 + sh, 208, blue)
        d.polygon([(114 + sh, 218), (132 + sh, 204), (132 + sh, 212), (156 + sh, 212), (156 + sh, 224), (132 + sh, 224), (132 + sh, 232)], fill=blue)
        big(im, 148, 238, "10m", blue, 1); d = ImageDraw.Draw(im)
        if t > 0.8: ui.callout(d, (206, 200), (150, 128), "파란 사람 모양", GOLD)
        if t > 1.5: ui.callout(d, (150, 252), (150, 304), "방향과 거리", CYAN)
    if a.get("top") and t > 0.2: chip_c(d, 96 if mode != "parts" else 334, a["top"], GOLD)
    if a.get("foot") and t > a.get("foot_t", 0.8): note(d, 8, 328, a["foot"], CREAM)
    return im

def places(t, a):
    """대피소로 지정되는 지하시설 카드 3장. args: items[{name,icon:subway|parking|building}], t0, gap, top, foot"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im)
    items = a.get("items", [{"name": "지하철역", "icon": "subway"}, {"name": "지하주차장", "icon": "parking"}, {"name": "대형건물 지하", "icon": "building"}])
    for i, it in enumerate(items):
        t0 = a.get("t0", 0.25) + i * a.get("gap", 0.7)
        if t < t0: continue
        x = int((1 - eout((t - t0) / 0.35)) * 270) + 14; y = 120 + i * 70
        d = ImageDraw.Draw(im)
        d.rectangle([x - 2, y - 2, x + 242, y + 60], fill=INK); d.rectangle([x, y, x + 240, y + 58], fill=(52, 62, 46))
        ix, iy = x + 34, y + 29
        k = it.get("icon")
        if k == "subway":
            d.rectangle([ix - 18, iy - 20, ix + 18, iy + 14], fill=(110, 190, 200), outline=INK)
            d.rectangle([ix - 13, iy - 15, ix + 13, iy - 2], fill=(36, 60, 74))
            for s in (-10, 10): d.ellipse([ix + s - 3, iy + 4, ix + s + 3, iy + 10], fill=GOLD)
            d.line([ix - 10, iy + 15, ix - 18, iy + 24], fill=CREAM, width=2); d.line([ix + 10, iy + 15, ix + 18, iy + 24], fill=CREAM, width=2)
        elif k == "parking":
            d.rectangle([ix - 20, iy - 20, ix + 20, iy + 20], fill=(46, 110, 180), outline=INK)
            big(im, ix, iy - 20, "P", (255, 255, 255), 1); d = ImageDraw.Draw(im)
            d.rectangle([ix - 13, iy + 6, ix + 13, iy + 13], fill=CREAM)
        else:
            d.rectangle([ix - 16, iy - 22, ix + 16, iy + 4], fill=(180, 174, 160), outline=INK)
            for gx in (-10, 0, 10):
                for gy in (-17, -7): d.rectangle([ix + gx - 3, iy + gy, ix + gx + 3, iy + gy + 5], fill=(70, 96, 122))
            d.rectangle([ix - 24, iy + 4, ix + 24, iy + 7], fill=(150, 112, 78))
            d.rectangle([ix - 16, iy + 8, ix + 16, iy + 23], fill=(90, 90, 86), outline=GOLD)
        ui.ktext(d, (x + 68, y + 22), it["name"], CREAM, FB11)
        d = plate(im, x + 196, y + 9, 30, 40, False)
    d = ImageDraw.Draw(im)
    if a.get("top") and t > 0.2: chip_c(d, 98, a["top"], CYAN)
    if a.get("foot") and t > 1.8: center_text(d, 330, a["foot"], GOLD, FB11)
    return im

def mapsearch(t, a):
    """가상의 지도 화면(실제 지역·시설 아님). args: mode=search(query 타이핑→핀)|menu(path[3] 차례로 누름→핀), query, type[t0,t1], pins_t, path, title, foot"""
    mode = a.get("mode", "search")
    im = ui.bg_grid(); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 34, 98, 236, 342
    d.rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], fill=INK); d.rectangle([x0, y0, x1, y1], fill=(222, 218, 200))
    for yy in (178, 232, 296): d.line([x0, yy, x1, yy - 14], fill=(250, 248, 238), width=9)
    for xx in (76, 148, 206): d.line([xx, y0, xx + 14, y1], fill=(250, 248, 238), width=7)
    for bx, by in ((44, 192), (100, 184), (172, 242), (96, 254), (176, 180), (46, 306), (108, 306)):
        d.rectangle([bx, by, bx + 24, by + 22], fill=(196, 190, 170))
    d.ellipse([164, 296, 224, 334], fill=(168, 196, 138))
    d.rectangle([x0, y0, x1, y0 + 38], fill=(52, 62, 46))
    if mode == "search":
        q = a.get("query", "민방위대피소"); t0, t1 = a.get("type", [0.3, 1.6])
        n = int(clamp((t - t0) / (t1 - t0)) * len(q))
        d.rectangle([x0 + 8, y0 + 8, x1 - 8, y0 + 30], fill=(250, 250, 244), outline=INK)
        ui.ktext(d, (x0 + 15, y0 + 13), q[:n] + ("|" if int(t * 3) % 2 and n < len(q) else ""), INK, FB11, None)
        d.ellipse([x1 - 28, y0 + 13, x1 - 19, y0 + 22], outline=INK, width=2); d.line([x1 - 20, y0 + 21, x1 - 15, y0 + 26], fill=INK, width=2)
        pt = a.get("pins_t", t1 + 0.4)
    else:
        title = a.get("title", "국민안전24")
        ui.ktext(d, (135 - FB11.getlength(title) / 2, y0 + 13), title, CREAM, FB11, None)
        path = a.get("path", ["안전지도", "대피시설", "민방위 대피소"])
        for i, s in enumerate(path):
            st = 0.3 + i * 0.8
            if t < st: continue
            y = y0 + 48 + i * 34
            d.rectangle([x0 + 22, y, x1 - 22, y + 24], fill=GOLD if t < st + 0.8 or i == len(path) - 1 else (250, 250, 244), outline=INK, width=2)
            ui.ktext(d, (135 - FB11.getlength(s) / 2, y + 6), s, INK, FB11, None)
            if i: arrow(d, 135, y - 10, 135, y - 1, CYAN, 3, 6)
        pt = a.get("pins_t", 0.3 + len(path) * 0.8)
    cx, cy = 126, 262 if mode == "search" else 300
    if t > pt - 0.3:
        r = 8 + 4 * abs(math.sin(t * 3))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(40, 110, 200)); d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(40, 110, 200), outline=INK)
    pins = [(72, 214), (176, 276), (192, 212), (66, 292)] if mode == "search" else [(66, 294), (190, 306), (200, 258)]
    for i, (px, py) in enumerate(pins):
        s = pt + i * 0.22
        if t < s: continue
        py2 = py - (1 - eout((t - s) / 0.25)) * 18
        d.polygon([(px, py2 + 10), (px - 7, py2 - 3), (px + 7, py2 - 3)], fill=SRED, outline=INK)
        d.ellipse([px - 8, py2 - 14, px + 8, py2 + 2], fill=SRED, outline=INK); d.ellipse([px - 3, py2 - 9, px + 3, py2 - 3], fill=CREAM)
    if a.get("foot") and t > 0.6: note(d, x0 + 6, y1 - 16, a["foot"], CREAM)
    return im

def walkway(t, a):
    """위에서 본 동네(가상): 집 → 대피소 걷기. args: mode=route|hazard(유리창·간판 표시), walk[t0,t1], timer_text, top"""
    mode = a.get("mode", "route")
    im = ui.grad((96, 112, 84), (80, 96, 72)); d = ImageDraw.Draw(im)
    pts = [(46, 306), (46, 232), (156, 232), (156, 150), (214, 150)]
    d.line(pts, fill=(150, 148, 138), width=26, joint="curve")
    for bx, by, bw, bh in ((72, 254, 70, 62), (176, 178, 76, 78), (66, 122, 70, 88), (178, 276, 66, 52), (8, 116, 40, 90)):
        d.rectangle([bx, by, bx + bw, by + bh], fill=(176, 164, 144), outline=INK, width=2)
        for wx in range(bx + 8, bx + bw - 8, 16): d.rectangle([wx, by + 8, wx + 7, by + 15], fill=(110, 138, 158))
    # 집
    d.polygon([(28, 312), (46, 296), (64, 312)], fill=RED, outline=INK); d.rectangle([32, 312, 60, 334], fill=CREAM, outline=INK)
    d.rectangle([42, 320, 50, 334], fill=(120, 84, 56))
    d = plate(im, 214, 118, 34, 46, False)
    t0, t1 = a.get("walk", [0.4, 3.4]); p = clamp((t - t0) / max(0.1, t1 - t0))
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    L = sum(segs) * p; x, y = pts[0]; acc = L
    for i, s in enumerate(segs):
        q = clamp(acc / s)
        x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * q; y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * q
        if acc <= s: break
        acc -= s
    for k in range(0, int(L), 9):
        r = k
        for i, s in enumerate(segs):
            if r <= s:
                qx = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * r / s; qy = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * r / s
                d.rectangle([qx - 1, qy - 1, qx + 1, qy + 1], fill=GOLD); break
            r -= s
    man(d, int(x), int(y) + 6, GOLD, 1.3)
    if mode == "hazard":
        for (hx, hy, s, st, lx, ly) in ((101, 212, "큰 유리창", 0.5, 8, 100), (174, 190, "간판", 1.4, 188, 266)):
            if t > st and (int(t * 3) % 3 or t > st + 1):
                d.polygon([(hx, hy - 12), (hx + 12, hy + 9), (hx - 12, hy + 9)], fill=GOLD, outline=INK)
                d.rectangle([hx - 1, hy - 5, hx + 1, hy + 2], fill=INK); d.rectangle([hx - 1, hy + 4, hx + 1, hy + 6], fill=INK)
            if t > st + 0.2: ui.callout(d, (hx, hy), (lx, ly), s, RED)
    if a.get("timer_text") and t > t1 - 0.2: ui.chip(d, (96, 318), a["timer_text"], CYAN)
    if a.get("top") and t > 0.2: ui.chip(d, (96, 98), a["top"], CYAN)
    return im

KIT = {
    "updown":   (updown, [], set(), "건물 단면(5층+지하)과 대피 방향. args: mode=ask|gas|up|down, top, foot"),
    "sealroom": (sealroom, [], set(), "실내 밀폐: 창문·문·환풍기·테이프·TV. args: win_t, door_t, fan_t, tape[t0,t1], radio_t, done[], top"),
    "windway":  (windway, [], set(), "위에서 본 야외 대피(바람 옆 높은 곳). args: move[t0,t1], wind_text, high_text, warn_text, top"),
    "cover":    (cover, [], set(), "호흡기 보호/씻기/옷 밀봉. args: mode=cover|wash|bag, items[{text,t,at}], timer_text, top"),
    "sheltersign": (sheltersign, [], set(), "대피소 표지. args: mode=wall|parts(callouts[{part:bg|circle|tri|text|foreign,text,t}])|guide, q, top, foot"),
    "places":   (places, [], set(), "대피소 지하시설 카드. args: items[{name,icon:subway|parking|building}], t0, gap, top, foot"),
    "mapsearch": (mapsearch, [], set(), "가상 지도: mode=search(query,type,pins_t)|menu(title,path[]), foot"),
    "walkway":  (walkway, [], set(), "위에서 본 가상 동네 걷기. args: mode=route|hazard, walk[t0,t1], timer_text, top"),
}
