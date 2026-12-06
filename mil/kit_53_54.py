"""53편 예광탄(tracer·tcut·chem·belt), 54편 임진각 자유의 다리(bridge·loco·altar).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
53편: 원리 설명용 개략 그림(실제 탄 치수·설계·발사 간격 아님).
54편: 차분한 톤의 개략 그림(실제 다리·기관차·망배단의 모양·비율과 다름)."""
import math, random
from PIL import ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, FB11
from kit import clamp, ease, eout, col
from kit_43_44 import chip_c, frame, arrow
from kit_23_24 import note

TR_RED, TR_GRN = (255, 96, 70), (120, 255, 120)
COPPER, COPPER_D = (196, 120, 70), (130, 72, 40)
LEAD, LEAD_D = (120, 124, 132), (80, 84, 92)
BRASS, BRASS_D = (214, 170, 80), (150, 112, 44)
COMP = (232, 110, 60)

def mix(c1, c2, p):
    p = clamp(p); return tuple(int(c1[i] + (c2[i] - c1[i]) * p) for i in range(3))

def tcol(name):
    return TR_GRN if name == "green" else TR_RED

def glow(d, x, y, c, r=6, k=1.0, bg=(10, 12, 24)):
    for rr, f in ((r * 2.2, 0.25), (r * 1.4, 0.5), (r * 0.8, 0.85)):
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=mix(bg, c, f * k))
    d.ellipse([x - r * 0.4, y - r * 0.4, x + r * 0.4, y + r * 0.4], fill=mix(c, (255, 255, 240), 0.6 * k))

# ---------------- 53편: 예광탄 ----------------
GROUND = 300

def range_bg(t, nv=0.0):
    im = ui.grad((8, 10, 26), (28, 30, 52)); d = ImageDraw.Draw(im)
    r = random.Random(3)
    for i in range(26):
        d.point((r.uniform(0, W), r.uniform(96, 230)), fill=(120, 124, 150))
    d.polygon([(0, GROUND), (60, 292), (140, 296), (200, 288), (270, 292), (270, 346), (0, 346)], fill=(22, 26, 22))
    d.rectangle([224, 250, 250, 292], fill=(70, 62, 48), outline=INK)   # 멀리 표적판(개략)
    d.ellipse([229, 260, 245, 276], outline=(150, 130, 100))
    d.polygon([(214, 292), (262, 292), (270, 300), (206, 300)], fill=(50, 44, 34))   # 흙둑
    return im, d

def shooter(d, x=24, y=GROUND - 6):
    """엎드린 사수 + 총(개략 실루엣)"""
    c = (40, 46, 40); g = (70, 72, 66)
    d.ellipse([x - 20, y - 12, x + 22, y + 6], fill=c, outline=INK)
    d.ellipse([x + 14, y - 22, x + 32, y - 6], fill=c, outline=INK)
    d.rectangle([x + 18, y - 14, x + 66, y - 9], fill=g, outline=INK)
    d.rectangle([x + 22, y - 9, x + 30, y + 2], fill=g)
    d.line([x + 52, y - 9, x + 48, y + 4], fill=g, width=2); d.line([x + 52, y - 9, x + 58, y + 4], fill=g, width=2)
    return (x + 67, y - 12)

def shot_pos(u, x0, y0, x1, y1, drop=14):
    x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u + drop * u * u
    return x, y

def tracer(t, a):
    """밤 사격장 옆모습: 총구에서 탄이 날아가는데 every발마다 한 발만 빛남.
    args: t0, rate(초당 발), every, color=red|green, lanes[{y,color,text}](2줄 비교), delay(빛나기 시작하는 진행률 0~1)+delay_text,
    back_t+back_text(빛줄기를 거꾸로 따라 사수 위치 표시), nv_t(초록 야간투시 화면, dim=True면 맨눈엔 안 보임), dim, count(쏜 발수 칩), top, foot"""
    nv = a.get("nv_t") is not None and t >= a.get("nv_t", 0)
    im, d = range_bg(t)
    muzzle = shooter(d)
    lanes = a.get("lanes") or [{"y": 0, "color": a.get("color", "red")}]
    t0, rate, every = a.get("t0", 0.4), a.get("rate", 6.0), a.get("every", 5)
    fly = a.get("fly", 0.9); delay = a.get("delay", 0.0)
    dim = a.get("dim", False)
    n_fired = 0
    for li, ln in enumerate(lanes):
        dy = ln.get("y", 0); c = tcol(ln.get("color", "red"))
        x0, y0 = muzzle[0], muzzle[1] + dy
        if dy: d.rectangle([x0 - 30, y0 - 2, x0, y0 + 1], fill=(54, 56, 52))
        k = 0
        while True:
            ts = t0 + k / rate
            if ts > t: break
            u = (t - ts) / fly
            tracer_shot = (k % every) == every - 1
            if u <= 1.0:
                if tracer_shot and u >= delay and (not dim or nv):
                    for j in range(7):
                        uu = u - j * 0.03
                        if uu < delay: break
                        px, py = shot_pos(uu, x0, y0, 236, 276 + dy * 0.3)
                        rr = 3.2 - j * 0.35
                        d.ellipse([px - rr, py - rr * 0.6, px + rr, py + rr * 0.6], fill=mix((10, 12, 24), c, 1 - j * 0.12))
                    px, py = shot_pos(u, x0, y0, 236, 276 + dy * 0.3)
                    glow(d, px, py, c, 4)
                elif a.get("show_ball"):
                    px, py = shot_pos(u, x0, y0, 236, 276 + dy * 0.3)
                    d.rectangle([px - 1, py, px + 1, py + 1], fill=(90, 90, 100))
            if li == 0: n_fired += 1
            k += 1
        if ln.get("text"):
            note(d, 8, y0 - 22 if dy <= 0 else y0 + 10, ln["text"], c)
        if t > t0 and (t - t0) * rate % 1 < 0.35:
            glow(d, x0 + 2, y0, (255, 200, 120), 3, 0.6)
    if delay and a.get("delay_text") and t > t0:
        xd = muzzle[0] + (236 - muzzle[0]) * delay
        d.line([muzzle[0] + 2, 250, xd, 250], fill=GOLD); d.line([muzzle[0] + 2, 246, muzzle[0] + 2, 254], fill=GOLD); d.line([xd, 246, xd, 254], fill=GOLD)
        note(d, muzzle[0] + 4, 232, a["delay_text"], GOLD)
    bt = a.get("back_t")
    if bt is not None and t >= bt:
        p = eout((t - bt) / 1.0)
        bx = 236 + (muzzle[0] - 236) * p
        for x in range(int(bx), 236, 6):
            d.rectangle([x, 268 + (x - 236) * 0.07 - 1, x + 3, 268 + (x - 236) * 0.07 + 1], fill=GOLD)
        if p >= 1:
            r = 22 + 3 * math.sin(t * 8)
            d.ellipse([muzzle[0] - 30 - r, muzzle[1] - r * 0.7, muzzle[0] - 30 + r, muzzle[1] + r * 0.7], outline=RED, width=2)
            if a.get("back_text"): note(d, 8, 248, a["back_text"], RED)
    if nv:
        px = im.load()
        for y in range(95, 346):
            for x in range(W):
                r_, g_, b_ = px[x, y]; v = (r_ * 0.3 + g_ * 0.59 + b_ * 0.11)
                v = min(255, v * 1.6 + 26)
                px[x, y] = (int(v * 0.35), int(v), int(v * 0.35))
        d = ImageDraw.Draw(im)
        if a.get("nv_text"): note(d, 8, 112 if not a.get("top") else 120, a["nv_text"], (190, 255, 190))
    if a.get("count") and t > t0:
        shots = n_fired; lit = shots // every
        chip_c(d, 314, f"{shots}발 쏨 · 빛난 탄 {lit}발", GOLD)
    frame(d, a)
    return im

def bullet_body(d, cx, cy, s=1.0, fill_p=1.0, glow_k=0.0, hl=None, t=0, cut=True):
    """오른쪽이 앞인 소총 탄두 옆 단면(개략). 꽁무니에 빈 공간 + 예광제"""
    L = 170 * s; R = 22 * s
    x0, x1 = cx - L / 2, cx + L / 2
    nose = 60 * s
    out = [(x0, cy - R), (x1 - nose, cy - R), (x1 - nose * 0.35, cy - R * 0.55), (x1, cy), (x1 - nose * 0.35, cy + R * 0.55), (x1 - nose, cy + R), (x0, cy + R)]
    d.polygon(out, fill=COPPER, outline=INK)
    if not cut: return x0, x1
    th = 4 * s
    inner = [(x0 + 54 * s, cy - R + th), (x1 - nose, cy - R + th), (x1 - nose * 0.4, cy - R * 0.45), (x1 - 10 * s, cy), (x1 - nose * 0.4, cy + R * 0.45), (x1 - nose, cy + R - th), (x0 + 54 * s, cy + R - th)]
    d.polygon(inner, fill=LEAD, outline=LEAD_D)                        # 앞쪽 심(개략)
    cav = [x0, cy - R + th, x0 + 52 * s, cy + R - th]
    d.rectangle(cav, fill=(30, 26, 24))
    d.rectangle([x0 + 52 * s, cy - R + th, x0 + 54 * s, cy + R - th], fill=COPPER_D)
    fill_x = x0 + 52 * s * (1 - clamp(fill_p))
    if fill_p > 0:
        cc = mix(COMP, (255, 236, 170), glow_k)
        d.rectangle([fill_x, cy - R + th, x0 + 52 * s, cy + R - th], fill=cc)
        r = random.Random(8)
        for i in range(int(40 * s * fill_p)):
            px = r.uniform(fill_x + 1, x0 + 52 * s - 1); py = r.uniform(cy - R + th + 1, cy + R - th - 1)
            d.point((px, py), fill=mix(cc, (120, 50, 30), 0.4))
    if hl == "cavity" and math.sin(t * 7) > -0.2:
        d.rectangle([x0 - 3, cy - R - 3, x0 + 55 * s, cy + R + 3], outline=GOLD, width=2)
    return x0, x1

def tcut(t, a):
    """탄두 옆 단면(개략, 오른쪽이 앞). mode=cut(꽁무니 예광제, hl=cavity 깜빡)|ignite(ign_t에 뒤에서 불꽃 옮겨붙음→빛)|burn(burn[t0,t1] 예광제 줄며 탐, mass_text)|whole(겉모습만, tip 색칠).
    args: tip(끝 색: orange|red|none), fire_text, top, foot"""
    mode = a.get("mode", "cut")
    im = ui.grad((20, 24, 36), (40, 44, 58)); d = ImageDraw.Draw(im)
    cx, cy = 140, 214
    fill_p, gk = 1.0, 0.0
    if mode == "ignite":
        it = a.get("ign_t", 1.0)
        if t >= it: gk = clamp((t - it) / 0.5)
    if mode == "burn":
        b0, b1 = a.get("burn", [0.6, 3.6])
        p = clamp((t - b0) / (b1 - b0)); fill_p = 1 - p * 0.85; gk = 1.0 if t >= b0 else 0
    if gk > 0:
        x0 = cx - 85
        r = random.Random(int(t * 12))
        for i in range(int(18 * gk)):
            ln = r.uniform(10, 60) * gk; yy = cy + r.uniform(-14, 14)
            d.line([x0 - ln, yy, x0, yy + r.uniform(-3, 3)], fill=mix((60, 40, 40), (255, 170, 90), r.uniform(0.5, 1)), width=2)
        glow(d, x0 - 4, cy, (255, 190, 110), 12, gk, bg=(30, 32, 46))
    x0, x1 = bullet_body(d, cx, cy, 1.0, fill_p, gk, a.get("hl"), t, cut=(mode != "whole"))
    tip = a.get("tip")
    if tip and tip != "none":
        tc = (240, 130, 40) if tip == "orange" else RED
        d.polygon([(x1 - 22, cy - 9), (x1, cy), (x1 - 22, cy + 9)], fill=tc, outline=INK)
    if mode == "ignite" and a.get("fire_text") and t >= a.get("ign_t", 1.0):
        note(d, 10, cy + 40, a["fire_text"], GOLD)
    if mode == "burn" and a.get("mass_text") and t >= a.get("burn", [0.6, 3.6])[0] + 0.8:
        note(d, 10, cy + 40, a["mass_text"], GOLD)
    frame(d, a)
    return im

def chem(t, a):
    """재료 블록 둘이 만나 불꽃 색이 남. args: items[{sym,name,color,t}], mix_t, flame(red|green|white), flame_text, top, foot"""
    im = ui.grad((22, 22, 34), (38, 36, 52)); d = ImageDraw.Draw(im)
    items = a.get("items", [])
    mt = a.get("mix_t", 2.0)
    n = max(1, len(items))
    for i, it in enumerate(items):
        if t < it.get("t", 0.3 + i * 0.6): continue
        p = eout((t - it.get("t", 0.3 + i * 0.6)) / 0.4)
        bx = 40 + i * (190 / max(1, n - 1)) if n > 1 else 135
        if t >= mt: bx = bx + (135 - bx) * eout((t - mt) / 0.6)
        by = 150 - (1 - p) * 16
        c = col(it.get("color", "cream"))
        if t < mt + 0.5:
            d.rectangle([bx - 30, by, bx + 30, by + 44], fill=(30, 30, 40), outline=c, width=2)
            ui.ktext(d, (bx - FB11.getlength(it.get("sym", "")) / 2, by + 8), it.get("sym", ""), c, FB11)
            nm = it.get("name", ""); ui.ktext(d, (bx - ui.F11.getlength(nm) / 2, by + 50), nm, CREAM, ui.F11)
        if i < n - 1 and t < mt and n > 1:
            px = 40 + (i + 0.5) * (190 / (n - 1))
            ui.ktext(d, (px - 4, by + 14), "+", GOLD, FB11)
    if t >= mt + 0.4:
        k = clamp((t - mt - 0.4) / 0.5)
        fc = {"green": TR_GRN, "white": (255, 250, 230)}.get(a.get("flame"), TR_RED)
        r = random.Random(int(t * 10))
        for i in range(int(30 * k)):
            h = r.uniform(20, 90) * k; x = 135 + r.uniform(-24, 24)
            d.line([x, 250, x + r.uniform(-6, 6), 250 - h], fill=mix((40, 36, 52), fc, r.uniform(0.5, 1)), width=3)
        glow(d, 135, 236, fc, 16, k, bg=(34, 32, 48))
        d.rectangle([110, 250, 160, 262], fill=(70, 60, 50), outline=INK)
        if a.get("flame_text"): chip_c(d, 276, a["flame_text"], fc)
    frame(d, a)
    return im

def cartridge(d, x, y, tip=None, hl=False):
    """세운 탄 하나(탄피+탄두), (x,y)=바닥 가운데"""
    return cartridge2(d, x, y, tip, hl)

def cartridge2(d, x, y, tip=None, hl=False, k=1.5):
    S = lambda pts: [(x + px * k, y + py * k) for px, py in pts]
    d.polygon(S([(-6, -40), (6, -40), (6, 0), (-6, 0)]), fill=BRASS, outline=INK)
    d.polygon(S([(-6, -4), (6, -4), (6, 0), (-6, 0)]), fill=BRASS_D)
    d.polygon(S([(-6, -40), (-4, -46), (4, -46), (6, -40)]), fill=BRASS, outline=INK)
    d.polygon(S([(-4, -46), (-4, -58), (0, -70), (4, -58), (4, -46)]), fill=COPPER, outline=INK)
    if tip: d.polygon(S([(-3, -62), (0, -70), (3, -62)]), fill=tip, outline=INK)
    if hl: d.rectangle([x - 10 * k, y - 74 * k, x + 10 * k, y + 3 * k], outline=GOLD, width=2)

def _unused(d, x, y, tip=None, hl=False):
    d.rectangle([x - 6, y - 40, x + 6, y], fill=BRASS, outline=INK)
    d.rectangle([x - 6, y - 4, x + 6, y], fill=BRASS_D)
    d.polygon([(x - 6, y - 40), (x - 4, y - 46), (x + 4, y - 46), (x + 6, y - 40)], fill=BRASS, outline=INK)
    d.polygon([(x - 4, y - 46), (x - 4, y - 58), (x, y - 70), (x + 4, y - 58), (x + 4, y - 46)], fill=COPPER, outline=INK)
    if tip:
        d.polygon([(x - 3, y - 62), (x, y - 70), (x + 3, y - 62)], fill=tip, outline=INK)
    if hl:
        d.rectangle([x - 9, y - 74, x + 9, y + 3], outline=GOLD, width=2)

def belt(t, a):
    """탄띠(개략): 탄 n발이 링크로 이어짐, every발마다 끝 색칠된 예광탄. args: n, every, tip=orange|red, hl_t(예광탄 테두리), ratio_text, ratio_t, roll(탄띠가 왼쪽으로 흐름), top, foot"""
    im = ui.grad((40, 42, 36), (24, 26, 22)); d = ImageDraw.Draw(im)
    n, every = a.get("n", 10), a.get("every", 5)
    tipc = (240, 130, 40) if a.get("tip", "orange") == "orange" else RED
    off = (t * 20) % (every * 26) if a.get("roll") else 0
    hl = a.get("hl_t") is not None and t >= a.get("hl_t")
    for i in range(-every, n + every):
        x = 22 + i * 26 - off
        if x < -10 or x > W + 10: continue
        d.rectangle([x - 12, 262, x + 12, 272], fill=(70, 72, 70), outline=INK)   # 링크
        tr = (i % every) == every - 1
        cartridge(d, x, 262, tipc if tr else None, hl and tr and math.sin(t * 7) > -0.3)
    if a.get("ratio_text") and t >= a.get("ratio_t", 1.0):
        chip_c(d, 292, a["ratio_text"], GOLD)
    frame(d, a)
    return im

# ---------------- 54편: 임진각 자유의 다리 ----------------
RIVER_Y = 262
SKY54 = ((150, 180, 206), (214, 220, 214))

def calm_bg(time="day"):
    top, bot = SKY54 if time == "day" else ((70, 80, 110), (200, 160, 140))
    im = ui.grad(top, bot); d = ImageDraw.Draw(im)
    for x0, c in ((0, (110, 128, 120)), (120, (98, 116, 110))):
        d.polygon([(x0 - 20, 214), (x0 + 50, 190), (x0 + 120, 206), (x0 + 170, 196), (x0 + 220, 214)], fill=c)
    d.rectangle([0, 214, W, RIVER_Y], fill=(120, 130, 100))
    return im, d

def river(d, t):
    d.rectangle([0, RIVER_Y, W, 346], fill=(70, 110, 130))
    for x in range(0, W, 10):
        y = RIVER_Y + 12 + ((x * 7) % 50) + math.sin(t * 1.5 + x) * 1.5
        d.line([x, y, x + 5, y], fill=(120, 160, 176))

PIERS = [20, 66, 112, 158, 204, 250]

def piers(d, y_top, c=(150, 146, 136)):
    for x in PIERS:
        d.rectangle([x - 6, y_top, x + 6, 330], fill=c, outline=INK)
        d.rectangle([x - 8, y_top - 3, x + 8, y_top], fill=mix(c, CREAM, 0.2), outline=INK)

def truss(d, y, c, x0=0, x1=W, h=26):
    d.rectangle([x0, y, x1, y + 5], fill=c, outline=INK)
    d.line([x0, y - h, x1, y - h], fill=c, width=3)
    step = 23
    x = x0
    while x < x1:
        d.line([x, y, x + step, y - h], fill=c, width=2)
        d.line([x + step, y - h, x + step * 2, y], fill=c, width=2)
        x += step * 2

def person(d, x, y, c=(54, 58, 64)):
    d.ellipse([x - 3, y - 18, x + 3, y - 12], fill=c)
    d.rectangle([x - 3, y - 12, x + 3, y - 3], fill=c)
    d.line([x - 2, y - 3, x - 2, y], fill=c); d.line([x + 2, y - 3, x + 2, y], fill=c)

def bridge(t, a):
    """임진강 옆모습(개략, 왼쪽=북 오른쪽=남). mode=two(철교 둘 나란히)|ruin(ruin_t에 앞 철교가 흐려지며 교각만)|piers(교각만 남은 모습)|wood(교각 위 낮은 다리 + 남쪽 끝 임시 다리, build[t0,t1]에 놓임)|walk(사람들이 북→남으로 건넘, walk[t0,t1], count{to,t0,t1,text}).
    args: ns(북·남 표시), top, foot"""
    mode = a.get("mode", "two")
    im, d = calm_bg(a.get("time", "day")); river(d, t)
    yt = 236
    if mode in ("two", "ruin"):
        truss(d, yt - 10, (90, 94, 100))
        piers(d, yt - 5, (130, 126, 118))
        k = 1.0
        if mode == "ruin":
            k = 1 - clamp((t - a.get("ruin_t", 1.0)) / 1.2)
        piers(d, yt)
        if k > 0: truss(d, yt, mix((150, 146, 136), (60, 66, 74), k))
    elif mode == "piers":
        piers(d, yt - 5, (130, 126, 118)); piers(d, yt)
    else:
        piers(d, yt - 5, (130, 126, 118)); piers(d, yt)
        b0, b1 = a.get("build", [0, 0.01])
        p = clamp((t - b0) / max(0.01, b1 - b0))
        xe = W * p
        if xe > 0:
            d.rectangle([0, yt - 6, xe, yt], fill=(150, 112, 70), outline=INK)
            for x in range(0, int(xe), 8): d.line([x, yt - 6, x, yt], fill=(110, 80, 50))
            for x in range(0, int(xe), 23): d.line([x, yt - 18, x, yt - 6], fill=(120, 90, 60))
            d.line([0, yt - 16, xe, yt - 16], fill=(120, 90, 60), width=2)
        if mode == "walk":
            w0, w1 = a.get("walk", [0.3, 4.0])
            r = random.Random(11)
            for i in range(26):
                st = w0 + i * 0.22
                if t < st: continue
                x = (t - st) * 42 - 10
                if x > W + 10: continue
                person(d, x, yt - 6, (54, 58, 64) if i % 3 else (70, 76, 60))
            cnt = a.get("count")
            if cnt:
                c0, c1 = cnt.get("t0", w0), cnt.get("t1", w1)
                v = int(cnt.get("to", 0) * ease((t - c0) / max(0.01, c1 - c0)))
                chip_c(d, 128 if a.get("top") else 110, f"{cnt.get('text', '')}{v:,}명", GOLD)
    if a.get("ns", True):
        note(d, 6, 318, "◀ 북", CREAM); note(d, 226, 318, "남 ▶", CREAM)
    frame(d, a)
    return im

def loco_draw(d, x, y, holes_p=0.0, n_holes=60, bent=False, rust=(120, 70, 46)):
    """녹슨 증기기관차 옆모습(개략), (x,y)=레일 높이 왼쪽 끝. 오른쪽이 앞"""
    dk = mix(rust, INK, 0.4)
    d.rectangle([x, y - 2, x + 230, y + 2], fill=(90, 86, 80))
    d.rectangle([x + 4, y - 22, x + 216, y - 12], fill=dk, outline=INK)          # 차대
    d.rectangle([x + 84, y - 64, x + 206, y - 22], fill=rust, outline=INK)        # 보일러
    d.rectangle([x + 196, y - 80, x + 210, y - 64], fill=dk, outline=INK)         # 굴뚝
    d.ellipse([x + 150, y - 76, x + 170, y - 62], fill=dk, outline=INK)          # 증기돔
    d.rectangle([x + 30, y - 92, x + 88, y - 22], fill=rust, outline=INK)         # 운전실
    d.rectangle([x + 26, y - 96, x + 92, y - 90], fill=dk, outline=INK)
    d.rectangle([x + 42, y - 82, x + 62, y - 62], fill=(30, 30, 30), outline=INK)
    d.polygon([(x + 206, y - 22), (x + 226, y - 10), (x + 206, y - 10)], fill=dk, outline=INK)
    for i, wx in enumerate((x + 70, x + 110, x + 150, x + 190)):
        r = 14 if i < 3 else 10
        if bent and i == 1:
            d.ellipse([wx - r + 2, y - 12 - r * 2 + 4, wx + r - 2, y - 12 + 2], fill=dk, outline=INK)
        else:
            d.ellipse([wx - r, y - 12 - r * 2 + 2, wx + r, y - 10], fill=dk, outline=INK)
    rr = random.Random(21)
    for i in range(int(n_holes * clamp(holes_p))):
        hx = rr.uniform(x + 32, x + 204); hy = rr.uniform(y - 88, y - 24)
        if x + 88 < hx < x + 84 or (hx < x + 84 and hy < y - 92): continue
        if hx > x + 88 and hy < y - 64: hy = rr.uniform(y - 62, y - 24)
        d.point((hx, hy), fill=INK); d.point((hx + 1, hy), fill=(60, 40, 30))
    return (x + 110, y - 12)

def loco(t, a):
    """녹슨 증기기관차(개략). args: holes[t0,t1](총탄 자국 점이 늘어남)+holes_text, wheel_t(휜 바퀴 강조)+wheel_text, roof(지붕 그늘막), time, top, foot"""
    im = ui.grad((170, 186, 200), (214, 214, 204)); d = ImageDraw.Draw(im)
    d.rectangle([0, 300, W, 346], fill=(120, 120, 110))
    for x in range(0, W, 14): d.rectangle([x, 300, x + 8, 304], fill=(90, 76, 60))
    if a.get("roof"):
        d.rectangle([4, 150, 266, 156], fill=(150, 156, 160), outline=INK)
        for x in (10, 258): d.rectangle([x, 156, x + 4, 300], fill=(150, 156, 160), outline=INK)
    hp = 1.0
    if a.get("holes"):
        h0, h1 = a["holes"]; hp = clamp((t - h0) / (h1 - h0))
    elif a.get("no_holes"):
        hp = 0
    bent = a.get("wheel_t") is not None and t >= a.get("wheel_t")
    wpos = loco_draw(d, 20, 300, hp, 70, bent=a.get("bent", True))
    if a.get("holes") and a.get("holes_text") and hp > 0:
        chip_c(d, 116 if not a.get("top") else 124, a["holes_text"], GOLD)
    if bent:
        r = 24 + 2 * math.sin(t * 6)
        d.ellipse([wpos[0] - r, 274 - r * 0.8, wpos[0] + r, 274 + r * 0.8], outline=GOLD, width=2)
        if a.get("wheel_text"): note(d, 140, 316, a["wheel_text"], GOLD)
    frame(d, a)
    return im

def altar(t, a):
    """망배단(개략): 북쪽(화면 안쪽)을 향한 돌 제단 + 절하는 사람 실루엣. args: bow_t, people, chips[{text,t}], top, foot"""
    im = ui.grad((196, 170, 150), (226, 214, 196)); d = ImageDraw.Draw(im)
    d.polygon([(0, 210), (60, 196), (130, 204), (200, 192), (270, 206), (270, 230), (0, 230)], fill=(140, 140, 130))
    d.rectangle([0, 230, W, 346], fill=(176, 170, 156))
    d.rectangle([70, 150, 200, 236], fill=(150, 150, 146), outline=INK)       # 뒤 돌벽(개략)
    for i in range(5): d.rectangle([80 + i * 24, 160, 96 + i * 24, 226], fill=(136, 136, 132))
    d.rectangle([96, 236, 174, 252], fill=(160, 158, 150), outline=INK)       # 제단
    d.rectangle([110, 230, 122, 236], fill=(230, 220, 190)); d.rectangle([148, 230, 160, 236], fill=(230, 220, 190))
    n = a.get("people", 5); bt = a.get("bow_t", 1.0)
    bow = clamp((t - bt) / 0.8) if t >= bt else 0
    if t > bt + 2.4: bow = max(0, 1 - (t - bt - 2.4) / 0.8)
    for i in range(n):
        x = 50 + i * (170 / max(1, n - 1)); y = 306
        c = (60, 58, 62)
        hy = y - 26 + bow * 14
        d.rectangle([x - 5, y - 14, x + 5, y], fill=c)
        d.polygon([(x - 5, y - 14), (x + 5, y - 14), (x + 4, hy + 6), (x - 4, hy + 6)], fill=c)
        d.ellipse([x - 4, hy - 2, x + 4, hy + 6], fill=c)
    for ch in a.get("chips", []):
        if t >= ch.get("t", 0): chip_c(d, ch.get("y", 120), ch["text"], col(ch.get("color", "gold")))
    note(d, 206, 156, "▲ 북쪽", CREAM)
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "tracer": _k(tracer, "밤 사격장 옆모습: every발마다 한 발만 빛나는 탄. args: t0, rate, every, color=red|green, lanes[{y,color,text}], delay+delay_text, back_t+back_text(사수 위치 드러남), nv_t+nv_text, dim(맨눈엔 안 보임), show_ball, count, top, foot"),
    "tcut":   _k(tcut, "탄두 옆 단면(개략): mode=cut(hl=cavity)|ignite(ign_t, fire_text)|burn(burn[t0,t1], mass_text)|whole, tip=orange|red, top, foot"),
    "chem":   _k(chem, "재료 블록이 합쳐져 불꽃 색: items[{sym,name,color,t}], mix_t, flame=red|green|white, flame_text, top, foot"),
    "belt":   _k(belt, "탄띠(개략): n, every, tip=orange|red, hl_t, ratio_text, ratio_t, roll, top, foot"),
    "bridge": _k(bridge, "임진강 다리 옆모습(개략, 왼=북): mode=two|ruin(ruin_t)|piers|wood(build[t0,t1])|walk(walk[t0,t1], count{to,t0,t1,text}), ns, top, foot"),
    "loco":   _k(loco, "녹슨 증기기관차(개략): holes[t0,t1]+holes_text, no_holes, wheel_t+wheel_text, bent, roof, top, foot"),
    "altar":  _k(altar, "망배단(개략): 북쪽 향한 돌 제단 + 절하는 사람들. args: bow_t, people, chips[{text,t,y,color}], top, foot"),
}
