"""43편 날개안정분리철갑탄(apfly·apcut·apbore·apspin·appen)·44편 연평도 포격전(ypisle·ypk9·ypfall·ypdock).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
43편: 원리 설명용 개략 그림(실제 탄 치수·설계 아님).
44편: 추모 톤. 개략 그림(실제 지형·탄착 위치 아님), 쓰러지는 사람·게임 연출 없음"""
import math, random
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, F11, FB11
from kit import clamp, ease, eout, col
from kit_23_24 import note

STEEL, STEEL_D, STEEL_L = (178, 186, 196), (104, 112, 124), (226, 232, 238)
ALU, ALU_D = (150, 140, 112), (104, 96, 76)
ARM, ARM_D = (92, 104, 96), (62, 72, 68)
HOT, HOT2 = (255, 214, 120), (232, 128, 56)
OLIVE, OLIVE_D = (96, 108, 66), (62, 72, 44)

def chip_c(d, y, s, c=CYAN):
    w = FB11.getlength(s) + 12; ui.chip(d, ((W - w) / 2, y), s, c)

def frame(d, a):
    if a.get("top"): chip_c(d, 98, a["top"], col(a.get("top_color"), CYAN))
    if a.get("foot"): note(d, 6, 330, a["foot"], (196, 196, 184))

def arrow(d, x0, y0, x1, y1, c, w=2, h=5):
    d.line([x0, y0, x1, y1], fill=c, width=w)
    an = math.atan2(y1 - y0, x1 - x0)
    for s in (2.5, -2.5):
        d.line([x1, y1, x1 + h * math.cos(an + s), y1 + h * math.sin(an + s)], fill=c, width=w)

def rot(pts, cx, cy, an):
    c, s = math.cos(an), math.sin(an)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]

# ---------------- 43편: 날개안정분리철갑탄 ----------------
def dart(d, cx, cy, L=150, th=6, an=0.0, fins=True, nose=14):
    """중심 (cx,cy), 오른쪽이 앞인 가는 관통자"""
    h = th / 2; x0, x1 = -L / 2, L / 2
    if fins:
        for s in (-1, 1):
            d.polygon(rot([(x0, s * h), (x0 - 2, s * (h + 11)), (x0 + 10, s * (h + 11)), (x0 + 26, s * h)], cx, cy, an), fill=STEEL_D, outline=INK)
    d.polygon(rot([(x0, -h - 1), (x1 - nose, -h - 1), (x1, 0), (x1 - nose, h + 1), (x0, h + 1)], cx, cy, an), fill=STEEL, outline=INK)
    d.line(rot([(x0 + 3, -h + 1), (x1 - nose, -h + 1)], cx, cy, an), fill=STEEL_L, width=1)
    if fins: d.line(rot([(x0 - 1, 0), (x0 + 22, 0)], cx, cy, an), fill=STEEL_D, width=2)

def petal(d, cx, cy, side, an=0.0, s=1.0):
    """이탈피 한 조각. side=-1 위 / 1 아래. (cx,cy)는 막대 중심선 위 조각 가운데"""
    pts = [(-24, side * 4), (24, side * 4), (30, side * 22), (18, side * 24), (10, side * 13), (-14, side * 13), (-18, side * 24), (-28, side * 22)]
    d.polygon(rot([(x * s, y * s) for x, y in pts], cx, cy, an), fill=ALU, outline=INK)
    d.line(rot([(-20 * s, side * 7 * s), (20 * s, side * 7 * s)], cx, cy, an), fill=ALU_D, width=2)

def streaks(d, t, speed=520, n=26, c=(170, 180, 190), y0=110, y1=330):
    r = random.Random(5)
    for i in range(n):
        y = r.uniform(y0, y1); ln = r.uniform(10, 34); x = (r.uniform(0, 340) - t * speed * r.uniform(0.7, 1.2)) % 340 - 40
        d.line([x, y, x + ln, y], fill=c, width=1)

def apfly(t, a):
    """mode=fly(비행) | hit(오른쪽 장갑판에 도달해 파고듦, t_hit) | sep(포구를 나와 이탈피 분리, t0)"""
    mode = a.get("mode", "fly")
    im = ui.grad((44, 56, 74), (104, 96, 96)); d = ImageDraw.Draw(im)
    cy = a.get("cy", 220)
    if mode == "hit":
        th = a.get("t_hit", 1.1); p = clamp(t / th)
        wx = 196
        streaks(d, min(t, th), 560)
        d.rectangle([wx - 1, 118, W, 322], fill=INK); d.rectangle([wx + 1, 120, W, 320], fill=ARM)
        for y in range(132, 316, 22): d.line([wx + 1, y, W, y + 10], fill=ARM_D, width=2)
        L = 138
        tip = -20 + (wx + 20) * p
        if t >= th:
            q = eout((t - th) / 1.1); depth = int(52 * q); tip = wx + depth
            d.polygon([(wx - 3, cy - 14), (wx + depth, cy - 6), (wx + depth + 5, cy), (wx + depth, cy + 6), (wx - 3, cy + 14)], fill=HOT2, outline=INK)
        vis = Image.new("RGBA", (W, H), (0, 0, 0, 0)); vd = ImageDraw.Draw(vis)
        dart(vd, tip - L / 2, cy, L, 7)
        if t >= th: vd.rectangle([wx + 1, cy - 30, W, cy + 30], fill=(0, 0, 0, 0))
        im.paste(vis, (0, 0), vis); d = ImageDraw.Draw(im)
        if t >= th:
            r = random.Random(9); u = t - th
            for i in range(60):
                an = math.pi + r.uniform(-1.25, 1.25); v = r.uniform(40, 190) * max(0.25, 1 - u * 0.35)
                x = wx + math.cos(an) * v * u; y = cy + math.sin(an) * v * u + 60 * u * u
                if u > r.uniform(0.5, 2.4): continue
                d.line([x, y, x - math.cos(an) * 5, y - math.sin(an) * 5], fill=r.choice([HOT, HOT2, (255, 240, 200)]), width=2)
    elif mode == "sep":
        streaks(d, t, 300, 16)
        t0 = a.get("t0", 0.8); u = max(0.0, t - t0)
        mx = 62 - 90 * ease(u / 1.4)  # 카메라가 막대를 따라감 → 포구가 뒤로
        if mx > -6:
            d.rectangle([-10, cy - 28, mx, cy + 28], fill=INK); d.rectangle([-10, cy - 26, mx - 2, cy + 26], fill=OLIVE)
            d.rectangle([mx - 12, cy - 32, mx, cy + 32], fill=OLIVE_D, outline=INK)
        cx = 34 + 120 * eout(t / (t0 + 0.9))
        if u < 0.5 and t >= t0 - 0.15:
            for i in range(10):
                an = -1.2 + i * 0.27; rr = 10 + u * 70
                d.ellipse([mx + math.cos(an) * rr - 6, cy + math.sin(an) * rr - 6, mx + math.cos(an) * rr + 6, cy + math.sin(an) * rr + 6],
                          fill=(188, 180, 168) if i % 2 else HOT)
        dart(d, cx, cy, 140, 6)
        o = eout(u / 1.6)
        for s in (-1, 1):
            petal(d, cx + 6 - 92 * o, cy + s * 62 * o, s, an=-s * 0.9 * o)
        if u > 0.15:  # 세 번째 조각(뒤쪽)
            petal(d, cx - 10 - 120 * o, cy + 26 * o, 1, an=1.9 * o, s=0.7)
    else:
        streaks(d, t, 620)
        dart(d, 138 + 3 * math.sin(t * 2.4), cy + 1.5 * math.sin(t * 7), a.get("L", 176), 7)
    frame(d, a)
    return im

def apcut(t, a):
    """전차포용 날개안정분리철갑탄 한 발을 옆에서 자른 개략도. args: hl=none|rod|sabot|charge, hl_t, top, foot"""
    im = ui.grad((40, 48, 44), (28, 32, 30)); d = ImageDraw.Draw(im)
    cy = 218; hl = a.get("hl", "none"); on = t >= a.get("hl_t", 0.4) and int(t * 3) % 2 == 0 or t >= a.get("hl_t", 0.4) + 1.2
    # 탄피(밑동+몸통)와 추진제
    d.rectangle([20, cy - 42, 38, cy + 42], fill=(196, 160, 70), outline=INK)
    d.polygon([(38, cy - 38), (150, cy - 38), (172, cy - 26), (172, cy + 26), (150, cy + 38), (38, cy + 38)], fill=(122, 98, 66), outline=INK)
    r = random.Random(3)
    for i in range(240):
        x = r.uniform(41, 150); y = r.uniform(cy - 35, cy + 33)
        d.line([x, y, x + 3, y + 1], fill=r.choice([(76, 70, 52), (150, 128, 84), (96, 86, 62)]), width=2)
    # 이탈피
    for s in (-1, 1):
        d.polygon([(140, cy + s * 5), (196, cy + s * 5), (206, cy + s * 27), (192, cy + s * 29), (184, cy + s * 15), (160, cy + s * 15), (150, cy + s * 29), (136, cy + s * 26)],
                  fill=ALU, outline=GOLD if hl == "sabot" and on else INK)
    # 관통자
    dart(d, 146, cy, 192, 7, nose=22)
    if hl == "rod" and on:
        d.rectangle([34, cy - 19, 246, cy + 19], outline=GOLD, width=2)
    if hl == "charge" and on:
        d.rectangle([40, cy - 40, 134, cy + 40], outline=GOLD, width=2)
    frame(d, a)
    return im

def apbore(t, a):
    """포신 속 단면. mode=gap(가는 막대만: 빈틈으로 가스가 샘) | fill(이탈피가 빈틈을 채워 가스가 넓게 밂), go[t0,t1]"""
    mode = a.get("mode", "gap")
    im = ui.grad((40, 48, 44), (26, 30, 28)); d = ImageDraw.Draw(im)
    cy = 220; h = 44
    for s in (-1, 1):
        y0, y1 = sorted([cy + s * h, cy + s * (h + 26)])
        d.rectangle([-4, y0, W + 4, y1], fill=OLIVE, outline=INK)
        for x in range(0, W, 20): d.line([x, y0 + 3, x + 12, y1 - 3], fill=OLIVE_D, width=2)
    d.rectangle([0, cy - h + 1, W, cy + h - 1], fill=(20, 20, 20))
    g0, g1 = a.get("go", [0.8, 3.6]); p = ease((t - g0) / max(0.1, g1 - g0))
    cx = 128 + (46 * p if mode == "fill" else 0)
    # 추진가스(왼쪽)
    edge = cx - 24 if mode == "fill" else 60
    for i in range(70):
        r = random.Random(i); x = (r.uniform(0, 300) + t * 90 * r.uniform(0.6, 1.4)); y = cy + r.uniform(-h + 8, h - 8)
        x = x % max(30, edge)
        if mode == "gap": x = (r.uniform(0, 300) + t * 150 * r.uniform(0.6, 1.4)) % 280
        if mode == "gap" and 44 < x < 224 and abs(y - cy) < 12: continue
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=r.choice([HOT2, HOT, (180, 100, 60)]))
    if mode == "fill":
        for s in (-1, 1):
            d.polygon([(cx - 24, cy + s * 4), (cx + 28, cy + s * 4), (cx + 36, cy + s * (h - 1)), (cx + 20, cy + s * (h - 1)), (cx + 12, cy + s * 18), (cx - 8, cy + s * 18), (cx - 16, cy + s * (h - 1)), (cx - 24, cy + s * (h - 1))],
                      fill=ALU, outline=INK)
    dart(d, cx, cy, 164, 7)
    if mode == "fill":
        for dy in (-30, -16, 16, 30):
            arrow(d, cx - 70, cy + dy, cx - 30, cy + dy, CREAM, 3, 6)
        if a.get("fill_text"): note(d, cx - 14, cy - h - 44, a["fill_text"], GOLD); arrow(d, cx + 24, cy - h - 30, cx + 26, cy - h + 8, GOLD)
        if a.get("push_text"): note(d, 8, cy + h + 34, a["push_text"], CREAM)
    else:
        al = t >= a.get("gap_t", 0.5)
        if al:
            for x in (110, 170):
                for s in (-1, 1):
                    arrow(d, x, cy + s * 15, x, cy + s * (h - 3), RED); arrow(d, x, cy + s * (h - 3), x, cy + s * 15, RED)
            note(d, 112, cy - h - 44, a.get("gap_text", "빈틈"), RED)
    frame(d, a)
    return im

def bullet_side(d, cx, cy, an, ph):
    body = [(-22, -11), (4, -11), (16, -7), (24, 0), (16, 7), (4, 11), (-22, 11)]
    d.polygon(rot(body, cx, cy, an), fill=(206, 148, 82), outline=INK)
    for k in range(3):
        u = ((ph + k / 3) % 1) * 2 - 1
        d.line(rot([(-18 + 6, u * 10), (-18 + 20, u * 10 - 3 if abs(u) < 0.7 else u * 10)], cx, cy, an), fill=(120, 80, 44), width=1)

def apspin(t, a):
    """mode=spin(위: 짧은 총알 회전 안정 / 아래: 긴 막대는 회전해도 흔들리다 뒤뚱) | fins(위: 날개 없는 막대 / 아래: 날개 단 막대 곧게)
    args: up_text, down_text, ratio_text, ratio_t, top, foot"""
    mode = a.get("mode", "spin")
    im = ui.grad((44, 56, 74), (80, 78, 84)); d = ImageDraw.Draw(im)
    d.line([0, 226, W, 226], fill=(30, 36, 46), width=2)
    streaks(d, t, 240, 18)
    d.line([0, 226, W, 226], fill=(30, 36, 46), width=2)
    tumble = max(0.0, t - 0.8)
    if mode == "spin":
        bullet_side(d, 140, 172, 0.03 * math.sin(t * 9), t * 3.2)
        an = 0.12 * math.sin(t * 5) + min(1.5, tumble * 0.55) * (1 + 0.25 * math.sin(t * 6))
        dart(d, 192, 280, 112, 6, an=an, fins=False)
    else:
        an = 0.1 * math.sin(t * 5) + tumble * 1.6
        dart(d, 138, 168, 120, 6, an=an, fins=False)
        wob = 0.42 * math.exp(-t * 1.5) * math.cos(t * 9)
        dart(d, 138, 280, 128, 6, an=wob)
    if a.get("up_text"): note(d, 8, 124, a["up_text"], CREAM)
    if a.get("down_text"): note(d, 8, 234, a["down_text"], GOLD)
    if a.get("ratio_text") and t >= a.get("ratio_t", 1.0): ui.chip(d, (8, 308), a["ratio_text"], GOLD)
    frame(d, a)
    return im

def pen_block(d, x, y0, y1, w):
    d.rectangle([x - 1, y0 - 1, x + w, y1 + 1], fill=INK); d.rectangle([x, y0, x + w - 1, y1], fill=ARM)
    for y in range(y0 + 8, y1 - 4, 16): d.line([x + 1, y, x + w - 2, y + 8], fill=ARM_D, width=2)

def pen_one(d, t, cy, x, L, t0, dur, half=62, depth_k=0.9, text=None):
    """막대(길이 L)가 x 위치 장갑에 파고들며 길이가 닳고 구멍이 깊어짐"""
    pen_block(d, x, cy - half, cy + half, W - x - 6)
    p = clamp((t - t0) / dur)
    if t < t0:
        tip = x - 70 * (1 - t / max(0.01, t0)); ln = L; depth = 0
    else:
        depth = L * depth_k * eout(p); tip = x + depth; ln = L * (1 - 0.82 * eout(p))
    if depth > 1:
        d.polygon([(x - 1, cy - 13), (tip - 4, cy - 9), (tip + 6, cy - 6), (tip + 8, cy), (tip + 6, cy + 6), (tip - 4, cy + 9), (x - 1, cy + 13)], fill=(34, 26, 22), outline=HOT2)
    dart(d, tip - ln / 2, cy, ln, 7, fins=t < t0 or p < 0.75, nose=min(12, ln / 2))
    if t >= t0 and p < 1:
        for s in (-1, 1):  # 끝이 퍼지며 뒤로 흘러나감
            d.line([tip + 4, cy + s * 2, tip - 6, cy + s * 9, tip - 20, cy + s * 11], fill=HOT, width=3)
        r = random.Random(int(t * 24))
        for i in range(26):
            u = r.random(); vx = x - u * 52; vy = cy + r.choice([-1, 1]) * (12 + u * 40 * r.random())
            d.rectangle([vx, vy, vx + 2, vy + 2], fill=r.choice([HOT, HOT2, ARM]))
    if text and t >= t0 + dur * 0.8:
        d.line([x, cy + half + 6, x + depth, cy + half + 6], fill=GOLD, width=2)
        for xx in (x, x + depth): d.line([xx, cy + half + 2, xx, cy + half + 10], fill=GOLD, width=2)
        note(d, x + depth / 2 - ui.F11.getlength(text) / 2, cy + half + 11, text, GOLD)

def appen(t, a):
    """mode=erode(막대와 장갑이 함께 깎이며 파고듦) | compare(짧은 막대 vs 긴 막대 깊이). args: t0, dur, short_text, long_text, top, foot"""
    im = ui.grad((44, 52, 62), (70, 66, 68)); d = ImageDraw.Draw(im)
    t0 = a.get("t0", 0.6); dur = a.get("dur", 2.4)
    if a.get("mode") == "compare":
        pen_one(d, t, 156, 126, 62, t0, dur, half=36, text=a.get("short_text", "얕게"))
        pen_one(d, t, 266, 126, 118, t0, dur, half=36, text=a.get("long_text", "더 깊게"))
        note(d, 8, 118, "짧은 막대", CREAM); note(d, 8, 228, "긴 막대", GOLD)
    else:
        pen_one(d, t, 218, 112, 132, t0, dur, half=80)
    frame(d, a)
    return im

# ---------------- 44편: 연평도 포격전 (추모 톤) ----------------
def sky_sea(t, hz, time="day"):
    top, bot = {"day": ((112, 128, 142), (170, 176, 176)), "dusk": ((60, 58, 84), (168, 112, 96)), "gray": ((78, 86, 96), (132, 136, 138))}[time]
    im = ui.grad(top, bot, h=H); d = ImageDraw.Draw(im)
    sea = tuple(int(v * 0.52) for v in bot)
    d.rectangle([0, hz, W, H], fill=(sea[0] - 6, sea[1] + 4, sea[2] + 16))
    r = random.Random(2)
    for i in range(70):
        y = r.uniform(hz + 3, 346); x = (r.uniform(0, W) + math.sin(t * 1.2 + i) * 3) % W
        d.line([x, y, x + 3 + (y - hz) / 14, y], fill=(sea[0] + 30, sea[1] + 38, sea[2] + 46))
    return im

def smoke(d, x, y, t, t0, scale=1.0, c=(70, 66, 66)):
    if t < t0: return
    u = t - t0; grow = eout(u / 1.6)
    for i in range(9):
        ph = (u * 0.28 + i / 9) % 1
        if u * 0.28 + i / 9 < 1 and ph > grow: continue
        r = (4 + ph * 15) * scale * (0.5 + 0.5 * grow)
        px = x + ph * 26 * scale + math.sin(ph * 7 + i) * 4; py = y - ph * 76 * scale * (0.4 + 0.6 * grow)
        k = int(ph * 62)
        d.ellipse([px - r, py - r * 0.85, px + r, py + r * 0.85], fill=(c[0] + k, c[1] + k, c[2] + k))

def column(d, x, y, t, t0):
    """바다에 떨어진 포탄의 물기둥"""
    u = t - t0
    if u < 0 or u > 1.3: return
    h = 34 * math.sin(clamp(u / 1.3) * math.pi)
    d.polygon([(x - 6, y), (x - 2, y - h), (x + 2, y - h * 0.8), (x + 6, y)], fill=(206, 214, 218))
    d.ellipse([x - 9 - u * 8, y - 2, x + 9 + u * 8, y + 3], outline=(206, 214, 218))

def island(d, hz):
    pts = [(14, hz + 52), (30, hz + 28), (58, hz + 6), (86, hz - 14), (112, hz - 4), (140, hz - 30), (172, hz - 12), (198, hz - 20), (228, hz + 8), (252, hz + 30), (262, hz + 52)]
    d.polygon(pts, fill=(62, 78, 58), outline=INK)
    r = random.Random(4)
    for i in range(130):
        x = r.uniform(36, 240); y = r.uniform(hz - 2, hz + 46)
        d.rectangle([x, y, x + 2, y + 1], fill=r.choice([(50, 66, 48), (80, 96, 70), (94, 90, 68)]))
    d.rectangle([14, hz + 50, 262, hz + 56], fill=(128, 116, 94))

def houses(d, hz, glow=0.0, t=0):
    for i, (x, y, c) in enumerate([(56, 38, (170, 100, 84)), (78, 42, (112, 130, 156)), (100, 36, (186, 176, 150)), (126, 43, (170, 100, 84)),
                                   (158, 39, (112, 130, 156)), (182, 43, (186, 176, 150)), (206, 40, (150, 108, 90))]):
        y += hz
        d.rectangle([x, y, x + 14, y + 9], fill=(206, 200, 184), outline=INK)
        d.polygon([(x - 2, y), (x + 7, y - 7), (x + 16, y)], fill=c, outline=INK)
        lit = glow > 0 and i in (1, 3, 5)
        d.rectangle([x + 5, y + 3, x + 8, y + 8], fill=(HOT2 if int(t * 5 + i) % 2 else HOT) if lit else (70, 70, 74))

def ypisle(t, a):
    """바다 위 섬(개략). mode=calm | shell(바다 물기둥·섬 연기) | burn(마을 연기), time=day|gray|dusk, t0, top, foot"""
    mode = a.get("mode", "calm"); hz = a.get("hz", 218)
    im = sky_sea(t, hz, a.get("time", "gray")); d = ImageDraw.Draw(im)
    d.polygon([(0, hz), (0, hz - 12), (46, hz - 20), (96, hz - 8), (150, hz - 16), (210, hz - 6), (W, hz - 14), (W, hz)], fill=(104, 112, 118))  # 먼 해안
    island(d, hz)
    t0 = a.get("t0", 0.1)
    if mode == "shell":
        for x, y, s, k in [(86, hz - 6, 0.9, 0.0), (172, hz + 4, 1.0, 0.45), (128, hz + 24, 0.8, 0.9), (212, hz + 20, 0.7, 1.5), (52, hz + 22, 0.7, 2.1)]:
            smoke(d, x, y, t, t0 + k, s)
            u = t - t0 - k
            if 0 <= u < 0.14: d.ellipse([x - 7, y - 6, x + 7, y + 4], fill=HOT)
    houses(d, hz, 1.0 if mode == "burn" else 0, t)
    if mode == "shell":
        for x, y, k in [(30, 296, 0.2), (232, 308, 0.7), (150, 322, 1.2), (80, 312, 1.8), (248, 282, 2.4), (40, 330, 3.0), (190, 290, 3.4)]:
            column(d, x, y, t, t0 + k)
    if mode == "burn":
        for x, y, s, k in [(84, hz + 40, 0.9, -2), (132, hz + 44, 1.1, -1.4), (188, hz + 42, 0.8, -1), (150, hz - 20, 1.2, -2.5), (66, hz + 4, 0.9, -1.8)]:
            smoke(d, x, y, t, k, s)
    frame(d, a)
    return im

def k9(d, x, y, fire_a=0.0, recoil=0.0, hatch=False, s=1.0):
    """K9 옆모습 실루엣(개략). (x,y)=궤도 바닥 왼쪽, 포는 왼쪽을 향함"""
    k = lambda px, py: (x + px * s, y - py * s)
    d.polygon([k(10, 0), k(150, 0), k(166, 18), k(154, 30), k(6, 30), k(-4, 18)], fill=(44, 46, 38), outline=INK)
    for i in range(6):
        cx, cy = k(20 + i * 24, 14); r = 11 * s
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(78, 84, 62), outline=INK); d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(40, 42, 34))
    d.polygon([k(-6, 28), k(168, 28), k(168, 50), k(18, 50)], fill=OLIVE, outline=INK)
    d.polygon([k(52, 50), k(60, 84), k(156, 84), k(166, 76), k(166, 50)], fill=OLIVE, outline=INK)
    d.line([k(60, 66), k(166, 66)], fill=OLIVE_D, width=1)
    rx = recoil * 10
    d.polygon([k(56 + rx, 68), k(-62 + rx, 90), k(-62 + rx, 96), k(56 + rx, 78)], fill=(104, 116, 72), outline=INK)
    d.polygon([k(-62 + rx, 88), k(-74 + rx, 91), k(-74 + rx, 99), k(-62 + rx, 98)], fill=OLIVE_D, outline=INK)
    if hatch:
        for px in (84, 128):
            d.rectangle([*k(px, 84 + 3), *k(px + 18, 84)], fill=INK)
            d.polygon([k(px + 18, 86), k(px + 24, 102), k(px + 29, 100), k(px + 23, 86)], fill=OLIVE_D, outline=INK)
    if fire_a > 0:
        fx, fy = k(-76, 95); r = 8 + 10 * fire_a
        d.polygon([(fx, fy - r * 0.5), (fx - r * 2, fy - r * 0.7), (fx - r * 1.3, fy), (fx - r * 2, fy + r * 0.5), (fx, fy + r * 0.5)], fill=HOT)

def ypk9(t, a):
    """흙 방벽 앞 K9(개략). mode=ready(해치 열림) | damaged(연기·구덩이, 3+3 칸) | manual(포탑 단면: 손으로) | fire(fire[초] 발사)
    args: slots[ok 수] 아래 6칸(damaged), slot_t, top, foot"""
    mode = a.get("mode", "ready")
    im = ui.grad((104, 116, 128), (164, 164, 156)); d = ImageDraw.Draw(im)
    d.polygon([(0, 236), (24, 196), (70, 184), (150, 192), (220, 180), (250, 196), (W, 210), (W, 276), (0, 276)], fill=(118, 98, 72), outline=INK)
    d.rectangle([0, 268, W, 346], fill=(98, 84, 64)); d.rectangle([0, 346, W, H], fill=(60, 52, 42))
    r = random.Random(8)
    for i in range(120):
        x = r.uniform(0, W); y = r.uniform(194, 342)
        d.rectangle([x, y, x + 2, y + 1], fill=r.choice([(88, 74, 54), (128, 110, 84), (80, 90, 58)]))
    if mode == "manual":
        d.polygon([(30, 292), (30, 170), (52, 128), (232, 128), (246, 150), (246, 292)], fill=OLIVE, outline=INK)
        d.polygon([(40, 282), (40, 174), (58, 138), (226, 138), (236, 154), (236, 282)], fill=(46, 50, 40))
        d.polygon([(40, 190), (4, 184), (4, 196), (40, 206)], fill=(104, 116, 72), outline=INK)
        d.rectangle([40, 184, 118, 212], fill=(92, 98, 104), outline=INK); d.rectangle([108, 180, 124, 216], fill=(120, 126, 132), outline=INK)  # 포미
        push = ease((math.sin(t * 2.4) + 1) / 2)
        sx = 134 - push * 8
        d.polygon([(sx - 14, 193), (sx - 6, 190), (sx + 20, 190), (sx + 20, 204), (sx - 6, 204), (sx - 14, 201)], fill=(150, 132, 70), outline=INK)  # 포탄
        mx = 182 - push * 8; c = (112, 118, 90)
        d.ellipse([mx - 10, 168, mx + 8, 186], fill=c, outline=INK)
        d.polygon([(mx - 8, 186), (mx + 12, 186), (mx + 20, 236), (mx + 2, 240)], fill=c, outline=INK)
        d.line([mx - 2, 194, sx + 20, 198], fill=c, width=6)
        d.line([mx + 8, 236, mx - 8, 278], fill=c, width=8); d.line([mx + 16, 236, mx + 26, 278], fill=c, width=8)
        for x in range(52, 108, 14): d.rectangle([x, 240, x + 9, 274], fill=(130, 116, 66), outline=INK)
        note(d, 52, 146, a.get("inner", "포탑 안 (개략)"), CREAM)
    else:
        fa = 0.0; rec = 0.0
        for ft in a.get("fire", []):
            u = t - ft
            if 0 <= u < 0.18: fa = 1 - u / 0.18
            if 0 <= u < 0.5: rec = max(rec, 1 - u / 0.5)
        k9(d, 82, 290, fa, rec, hatch=mode == "ready")
        for ft in a.get("fire", []):
            smoke(d, 4, 200, t, ft + 0.08, 0.55, (150, 146, 138))
        if mode == "damaged":
            smoke(d, 176, 214, t, -1.5, 0.95); smoke(d, 40, 306, t, -2, 0.7)
            d.ellipse([14, 282, 62, 298], fill=(52, 44, 34), outline=INK)
            if a.get("slots") is not None:
                ok = a["slots"]; st = a.get("slot_t", 0.8)
                for i in range(6):
                    x = 35 + i * 34
                    good = i < ok
                    lit = t >= st + i * 0.12
                    d.rectangle([x, 308, x + 28, 326], fill=INK)
                    d.rectangle([x + 2, 310, x + 26, 324], fill=((160, 182, 104) if good else (96, 62, 56)) if lit else (60, 60, 56))
                    if lit and not good: d.line([x + 8, 313, x + 20, 321], fill=CREAM); d.line([x + 20, 313, x + 8, 321], fill=CREAM)
    frame(d, a)
    return im

ISLE = [(70, 196), (92, 168), (126, 178), (150, 158), (180, 170), (206, 196), (196, 226), (212, 248), (180, 262), (152, 250), (128, 268), (96, 258), (88, 232), (62, 222)]

def inside(x, y, poly):
    c = False; n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c

def _dots(n_in, n_out):
    r = random.Random(1123); a, b = [], []
    def far(p, ls): return all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 >= 30 for q in ls)
    while len(a) < n_in:
        p = (r.uniform(64, 210), r.uniform(160, 266))
        if inside(*p, ISLE) and far(p, a): a.append(p)
    while len(b) < n_out:
        p = (r.uniform(14, 256), r.uniform(126, 296))
        if not any(inside(p[0] + dx, p[1] + dy, ISLE) for dx in (-9, 0, 9) for dy in (-9, 0, 9)) and far(p, b): b.append(p)
    return a, b

DOTS = _dots(80, 90)

def ypfall(t, a):
    """위에서 본 섬과 떨어진 포탄 점 80(섬)+90(바다). 위치는 개략. args: t0, t1, in_t(섬 합계 표시), out_t, top, foot"""
    im = ui.grad((30, 52, 70), (24, 42, 58)); d = ImageDraw.Draw(im)
    for y in range(122, 300, 14):
        for x in range((y // 14) % 2 * 12, W, 28): d.line([x, y, x + 6, y], fill=(46, 72, 92))
    d.polygon(ISLE, fill=(80, 96, 68), outline=(180, 168, 132))
    t0, t1 = a.get("t0", 0.2), a.get("t1", 2.8); p = clamp((t - t0) / (t1 - t0))
    ins, outs = DOTS
    for i, (x, y) in enumerate(ins[:int(p * 80)]):
        d.rectangle([x - 1, y - 1, x + 2, y + 2], fill=(238, 150, 84))
    for x, y in outs[:int(p * 90)]:
        d.rectangle([x - 1, y - 1, x + 2, y + 2], fill=(178, 208, 222))
    if t >= a.get("in_t", t1): ui.chip(d, (20, 308), "섬 80여 발", (238, 150, 84))
    if t >= a.get("out_t", t1 + 0.3): ui.chip(d, (150, 308), "바다 90여 발", (178, 208, 222))
    frame(d, a)
    return im

def person(d, x, y, c=(66, 78, 54), s=1.0, step=0.0, face=-1):
    k = lambda v: v * s
    d.ellipse([x - k(4), y - k(34), x + k(4), y - k(26)], fill=(196, 158, 128), outline=INK)
    d.pieslice([x - k(5), y - k(36), x + k(5), y - k(26)], 180, 360, fill=c, outline=INK)
    lean = face * k(5) * (1 if step else 0)
    d.line([x + lean, y - k(25), x, y - k(12)], fill=c, width=int(k(7)))
    sw = math.sin(step) * k(7)
    d.line([x, y - k(12), x - k(3) - sw, y], fill=c, width=int(k(4))); d.line([x, y - k(12), x + k(3) + sw, y], fill=c, width=int(k(4)))

def ypdock(t, a):
    """선착장: 배를 기다리는 해병 → run[t0,t1]에 연기 나는 섬 쪽(왼쪽)으로 돌아감. args: run, smoke_t, top, foot"""
    hz = 206
    im = sky_sea(t, hz, "gray"); d = ImageDraw.Draw(im)
    d.polygon([(0, 300), (0, 150), (26, 142), (60, 168), (96, 200), (120, 300)], fill=(62, 78, 58), outline=INK)
    st = a.get("smoke_t", 1.0)
    smoke(d, 28, 156, t, st, 0.9); smoke(d, 70, 190, t, st + 0.5, 0.65)
    # 여객선
    d.polygon([(150, 244), (270, 244), (270, 274), (166, 274)], fill=(214, 214, 208), outline=INK)
    d.rectangle([166, 264, 270, 274], fill=(72, 96, 130))
    d.rectangle([186, 222, 270, 244], fill=(232, 230, 220), outline=INK)
    for x in range(192, 268, 14): d.rectangle([x, 228, x + 8, 236], fill=(70, 90, 112))
    d.rectangle([232, 206, 246, 222], fill=(180, 92, 76), outline=INK)
    # 선착장
    d.polygon([(0, 288), (196, 288), (196, 306), (0, 322)], fill=(130, 126, 116), outline=INK)
    for x in range(20, 190, 34): d.rectangle([x, 306 + max(0, 12 - x // 14), x + 6, 330], fill=(76, 72, 66))
    run = a.get("run")
    x = 142
    step = 0.0
    if run and t >= run[0]:
        p = clamp((t - run[0]) / (run[1] - run[0])); x = 142 - 96 * p; step = t * 11 if p < 1 else 0
    for ox, oy in ((-2, 0), (2, 0), (0, -2)): person(d, x + ox, 290 + oy, (22, 20, 16), 1.6, step)
    person(d, x, 290, (218, 214, 180), 1.6, step)
    if not run or t < run[0]:
        d.rectangle([x + 9, 280, x + 19, 290], fill=(86, 70, 52), outline=INK)  # 휴가 가방
    else:
        d.rectangle([151, 280, 161, 290], fill=(86, 70, 52), outline=INK)
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "apfly":  _k(apfly, "철갑탄 관통자 비행. args: mode=fly|hit(t_hit 장갑 도달)|sep(t0 이탈피 분리), cy, top, foot"),
    "apcut":  _k(apcut, "전차용 철갑탄 한 발 옆 단면(개략). args: hl=none|rod|sabot|charge, hl_t, top, foot"),
    "apbore": _k(apbore, "포신 속 단면. args: mode=gap(gap_t,gap_text)|fill(go[t0,t1],fill_text,push_text), top, foot"),
    "apspin": _k(apspin, "회전 안정 vs 긴 막대. args: mode=spin|fins, up_text, down_text, ratio_text, ratio_t, top, foot"),
    "appen":  _k(appen, "장갑을 파고드는 막대 단면. args: mode=erode|compare(short_text,long_text), t0, dur, top, foot"),
    "ypisle": _k(ypisle, "서해 섬 풍경(추모). args: mode=calm|shell|burn, time=day|gray|dusk, hz, t0, top, foot"),
    "ypk9":   _k(ypk9, "흙 방벽 앞 K9(추모). args: mode=ready|damaged(slots,slot_t)|manual|fire(fire[초]), top, foot"),
    "ypfall": _k(ypfall, "섬 80여·바다 90여 발 점 지도(개략). args: t0, t1, in_t, out_t, top, foot"),
    "ypdock": _k(ypdock, "선착장 해병이 섬으로 돌아감(추모). args: run[t0,t1], smoke_t, top, foot"),
}
