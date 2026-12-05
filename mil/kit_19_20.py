"""19편(성형작약탄)·20편(탄도 vs 순항) 원리 그림. 교과서 수준 개념도(실제 비율·수치 아님).
라벨·문구는 모두 args로 받음 → 다른 편에서도 재사용. f(t, a) → 270x480 RGB"""
import math, random
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD, F11, FB11
from kit import clamp, ease, eout, col

STEEL = ((58, 62, 68), (92, 98, 106), (132, 138, 146), (176, 182, 188))
COPPER, COPPER_L = (214, 124, 64), (246, 176, 110)
HE = (150, 160, 92); HOLLOW = (28, 30, 36); HOT = (255, 236, 150); FIRE = (255, 150, 60)
ARMOR = (96, 104, 88); ARMOR_L = (128, 136, 116); GRAY = (110, 116, 120)

def chip_c(d, xy, s, c):
    w = FB11.getlength(s) + 12; ui.chip(d, (min(xy[0], W - w - 4), xy[1]), s, c); return w

def steps_row(d, names, lit, y=104):
    """단계 칩 한 줄(lit 이하 밝게)"""
    ws = [FB11.getlength(s) + 12 for s in names]; gap = 6; x = (W - sum(ws) - gap * (len(ws) - 1)) / 2
    for i, s in enumerate(names):
        ui.chip(d, (x, y), s, GOLD if i == lit else (HUD if i < lit else GRAY)); x += ws[i] + gap

def foot(d, s):
    if s: ui.ktext(d, (W - 8 - F11.getlength(s), 336), s, GRAY, F11)

# ---------------- 성형작약탄 단면 ----------------
CY, R = 228, 26
PARTS = {"fuze": (58, CY), "fill": (84, CY - 12), "liner": (140, CY - 13), "hollow": (154, CY + 4),
         "nose": (190, CY - 12), "probe": (224, CY), "body": (100, CY + R), "fin": (36, CY + 22)}
PART_AT = {"fuze": (12, CY + 50), "fill": (14, CY - 84), "liner": (128, CY - 92), "hollow": (150, CY + 52),
           "nose": (262, CY - 60), "probe": (262, CY + 36), "body": (60, CY + 74), "fin": (10, CY + 74)}

def liner_pts(c=0.0, n=14):
    """라이너(원뿔) 윗선·아랫선 점들. c=붕괴 정도 0~1 → 축으로 모이며 앞으로 밀림"""
    top, bot = [], []
    for i in range(n + 1):
        s = i / n; x = 112 + 56 * s; yb = (R - 3) * s
        k = clamp(c * 1.7 - s * 0.7); x += 10 * k; y = yb * (1 - k)
        top.append((x, CY - y)); bot.append((x, CY + y))
    return top, bot

def shell(im, alpha=255, c=0.0, glow=None, t=0.0, wave=None, nose=True):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for s in (-1, 1):  # 꼬리 날개
        d.polygon([(24, CY + s * 4), (52, CY + s * 4), (52, CY + s * (R - 4)), (30, CY + s * (R + 12)), (22, CY + s * (R + 12))], fill=STEEL[1], outline=STEEL[2])
    d.rectangle([44, CY - 9, 54, CY + 9], fill=STEEL[1])
    d.rectangle([52, CY - R, 170, CY + R], fill=STEEL[1]); d.line([52, CY - R, 170, CY - R], fill=STEEL[3], width=2)
    d.line([52, CY + R, 170, CY + R], fill=STEEL[0], width=2)
    top, bot = liner_pts(c)
    fill = [(60, CY - R + 3), (168, CY - R + 3)] + top[::-1] + bot + [(168, CY + R - 3), (60, CY + R - 3)]
    d.polygon(fill, fill=HE)
    for k in range(10):  # 폭약 결
        r = random.Random(k); x = r.uniform(64, 104); y = r.uniform(CY - 20, CY + 20); d.point((x, y), fill=(122, 132, 72))
    d.polygon(top + bot[::-1], fill=HOLLOW)
    lc = HOT if glow == "liner" and int(t * 4) % 2 else COPPER
    d.line(top, fill=lc, width=3); d.line(bot, fill=lc, width=3)
    d.rectangle([54, CY - 6, 62, CY + 6], fill=RED if not (glow == "fuze" and int(t * 4) % 2) else HOT)
    if wave is not None:  # 폭굉파: 기폭관에서 퍼지는 원(폭약 안쪽만)
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(fill, fill=255)
        wl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); wd = ImageDraw.Draw(wl); r = wave
        wd.ellipse([58 - r, CY - r, 58 + r, CY + r], fill=FIRE + (255,)); wd.ellipse([58 - r, CY - r, 58 + r, CY + r], outline=HOT + (255,), width=3)
        lay.paste(wl, (0, 0), Image.composite(wl, Image.new("RGBA", (W, H)), m).split()[3])
    if nose:
        d.polygon([(170, CY - R), (206, CY - 7), (206, CY + 7), (170, CY + R)], fill=HOLLOW, outline=STEEL[2])
        d.line([(170, CY - R), (206, CY - 7)], fill=STEEL[3] if glow != "nose" or int(t * 4) % 2 == 0 else HOT, width=2)
        d.line([(170, CY + R), (206, CY + 7)], fill=STEEL[2], width=2)
        pc = HOT if glow == "probe" and int(t * 4) % 2 else STEEL[2]
        d.rectangle([206, CY - 3, 230, CY + 3], fill=pc); d.polygon([(230, CY - 3), (235, CY), (230, CY + 3)], fill=STEEL[3])
    if alpha < 255: lay.putalpha(lay.split()[3].point(lambda v: v * alpha // 255))
    im.paste(lay, (0, 0), lay)

def plate(d, x0=236, w=24, h=70, txt=None):
    d.rectangle([x0, CY - h, x0 + w, CY + h], fill=ARMOR); d.line([x0, CY - h, x0, CY + h], fill=ARMOR_L, width=2)
    for y in range(CY - h + 6, CY + h, 12): d.line([x0 + 4, y, x0 + w - 4, y + 6], fill=(84, 92, 76))
    if txt: ui.ktext(d, (x0 + w / 2 - F11.getlength(txt) / 2, CY + h + 4), txt, CREAM, F11)

def shaped(t, a):
    """args: mode=cut(단면+콜아웃)|fire(기폭→라이너 붕괴→금속 분류→관통), parts[{part,text,t,at,num,color}](part: fuze|fill|liner|hollow|nose|probe|body|fin),
       glow(깜빡일 부품), t0·t1(fire 진행), steps[3](단계 칩), plate(판 표시), plate_text, through(관통 여부, 기본 true), foot"""
    im = ui.grad((22, 24, 30), (44, 46, 54)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "cut"); show_plate = a.get("plate", mode == "fire")
    if mode == "cut":
        if show_plate: plate(d, txt=a.get("plate_text"))
        shell(im, glow=a.get("glow"), t=t); d = ImageDraw.Draw(im)
        for i, p in enumerate(a.get("parts", [])):
            if t < p.get("t", 0.4 + 0.6 * i): continue
            k = p.get("part", "liner"); anc = PARTS.get(k, (135, CY)); at = p.get("at", PART_AT.get(k, (20, CY - 90)))
            ui.callout(d, anc, at, p["text"], col(p.get("color", "gold")), p.get("num"))
        foot(d, a.get("foot")); return im
    t0, t1 = a.get("t0", 0.4), a.get("t1", 3.4); u = clamp((t - t0) / max(0.1, t1 - t0))
    if show_plate: plate(d, txt=a.get("plate_text"))
    steps = a.get("steps")
    if u < 0.22:
        shell(im, wave=(u / 0.22) * 120 if t >= t0 else None)
        lit = 0
    elif u < 0.42:
        c = (u - 0.22) / 0.2; shell(im, c=c, wave=200, nose=True); d = ImageDraw.Draw(im)
        d.line([(112 + 10 * c, CY), (112 + 66 * c, CY)], fill=HOT, width=2); lit = 1
    else:
        v = (u - 0.42) / 0.58; lit = 2
        shell(im, c=1.0, wave=200, alpha=int(255 * clamp(1 - v * 3)), nose=v < 0.1); d = ImageDraw.Draw(im)
        fb = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fb); rr = 30 + 70 * eout(v)
        for i, cc in enumerate(((150, 120, 100), (230, 140, 60), (255, 220, 140))):
            r2 = rr * (1 - i * 0.28); fd.ellipse([100 - r2, CY - r2 * 0.8, 100 + r2, CY + r2 * 0.8], fill=cc + (int(200 * (1 - v * 0.7)),))
        im.paste(fb, (0, 0), fb); d = ImageDraw.Draw(im)
        through = a.get("through", True); pend = 236 + 24
        tip = 178 + 140 * eout(v * 1.3); tip = min(tip, pend + 26) if through else min(tip, 248)
        slug = 128 + 50 * v
        if show_plate and tip > 236:  # 판에 뚫린 구멍(빛나는 가장자리)
            hx = min(tip, pend); d.rectangle([236, CY - 4, hx, CY + 4], fill=(30, 24, 20)); d.line([236, CY - 5, hx, CY - 5], fill=FIRE); d.line([236, CY + 5, hx, CY + 5], fill=FIRE)
            d.ellipse([230, CY - 9, 242, CY + 9], outline=HOT)
        n = 14
        for i in range(n):  # 금속 분류: 뒤쪽 굵고 느림, 앞쪽 가늘고 빠름
            s0, s1 = i / n, (i + 1) / n
            d.line([(slug + (tip - slug) * s0, CY), (slug + (tip - slug) * s1, CY)], fill=COPPER if s0 < 0.3 else (COPPER_L if s0 < 0.7 else HOT), width=max(1, int(5 - 4 * s0)))
        if through and show_plate and tip > pend:  # 뒷면 불꽃
            for k in range(24):
                r = random.Random(k); ang = r.uniform(-0.9, 0.9); sp = r.uniform(10, 40) * clamp((tip - pend) / 26)
                x = pend + 2 + math.cos(ang) * sp; y = CY + math.sin(ang) * sp
                if x < W: d.rectangle([x, y, x + 1, y + 1], fill=HOT if k % 2 else FIRE)
    d = ImageDraw.Draw(im)
    if steps: steps_row(d, steps, lit if t >= t0 else -1)
    foot(d, a.get("foot")); return im

# ---------------- 폭약 모양 비교(먼로 효과·이격 거리) ----------------
def charges(t, a):
    """args: rows[{shape: flat|cone, gap(px, 기본 26), depth(0~1, 1이상=관통), width(구덩이 폭px), label, color, result, result_color}],
       fire[t0,t1], top(위쪽 설명 칩), foot"""
    im = ui.grad((24, 26, 30), (46, 48, 44)); d = ImageDraw.Draw(im)
    rows = a.get("rows", []); n = max(1, len(rows)); y0, y1 = 112, (324 if a.get("foot") else 340); hh = (y1 - y0) / n
    f0, f1 = a.get("fire", [0.6, 2.4]); p = clamp((t - f0) / max(0.1, f1 - f0))
    if a.get("top"): chip_c(d, ((W - FB11.getlength(a["top"]) - 12) / 2, 102 if n > 1 else 120), a["top"], GOLD); y0 += 10
    for i, r in enumerate(rows):
        yc = int(y0 + hh * (i + 0.5)) + 6; c = col(r.get("color", "cyan"))
        if r.get("label"): ui.chip(d, (10, yc - hh / 2 + 6), r["label"], c)
        cx0, cx1 = 24, 84; px = cx1 + r.get("gap", 26); pw = 40; ph = min(34, hh / 2 - 14)
        d.rectangle([px, yc - ph, px + pw, yc + ph], fill=ARMOR); d.line([px, yc - ph, px, yc + ph], fill=ARMOR_L, width=2)
        cone = r.get("shape", "cone") == "cone"
        if p < 0.12 or t < f0:
            d.rectangle([cx0, yc - 18, cx1, yc + 18], fill=HE, outline=(122, 132, 72))
            if cone:
                d.polygon([(cx1, yc - 14), (cx1 - 22, yc), (cx1, yc + 14)], fill=HOLLOW)
                d.line([(cx1, yc - 14), (cx1 - 22, yc), (cx1, yc + 14)], fill=COPPER, width=2)
            d.rectangle([cx0 - 4, yc - 3, cx0, yc + 3], fill=RED)
        if t >= f0:
            q = clamp(p / 0.4); rr = 8 + 40 * eout(q)
            fl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fl)
            fd.ellipse([54 - rr, yc - rr * 0.7, 54 + rr, yc + rr * 0.7], fill=(255, 200, 110, int(220 * (1 - p))))
            im.paste(fl, (0, 0), fl); d = ImageDraw.Draw(im)
            dep = r.get("depth", 0.5) * pw * clamp((p - 0.15) / 0.45)
            if cone:
                jt = clamp((p - 0.1) / 0.3)
                if jt < 1 or dep < pw: d.line([(cx1 - 10, yc), (cx1 - 10 + (px - cx1 + 10) * jt, yc)], fill=HOT, width=2)
                if dep > 0:
                    d.rectangle([px, yc - 3, px + min(dep, pw), yc + 3], fill=(26, 22, 20)); d.line([px + 1, yc - 4, px + min(dep, pw), yc - 4], fill=FIRE)
                if r.get("depth", 0.5) >= 1 and p > 0.6:
                    for k in range(12):
                        rk = random.Random(k + i * 31); ang = rk.uniform(-0.8, 0.8); sp = rk.uniform(6, 26) * clamp((p - 0.6) / 0.3)
                        d.rectangle([px + pw + 2 + math.cos(ang) * sp, yc + math.sin(ang) * sp, px + pw + 3 + math.cos(ang) * sp, yc + 1 + math.sin(ang) * sp], fill=HOT)
            elif dep > 0:
                wd = r.get("width", 2 * ph - 8) / 2
                d.chord([px - dep, yc - wd, px + dep, yc + wd], 270, 90, fill=(40, 36, 32)); d.arc([px - dep, yc - wd, px + dep, yc + wd], 270, 90, fill=FIRE)
            if p > 0.8 and r.get("result"):
                s = r["result"]; rc = col(r.get("result_color", "gold"))
                ui.chip(d, (min(px + pw + 6, W - FB11.getlength(s) - 16), yc + ph - 10), s, rc)
    foot(d, a.get("foot")); return im

# ---------------- 미사일 궤적 측면도 ----------------
G = 318
def ground_y(x): return G - (6 + 5 * math.sin(x / 23 + 1) + 4 * math.sin(x / 9.5)) * (0.4 + 0.6 * clamp((x - 40) / 60))

def msl_icon(d, x, y, ang, c, flame=0.0, fcol=FIRE, size=7):
    dx, dy = math.cos(ang), math.sin(ang)
    d.line([(x - dx * size, y - dy * size), (x + dx * 2, y + dy * 2)], fill=INK, width=4)
    d.line([(x - dx * size, y - dy * size), (x + dx * 2, y + dy * 2)], fill=c, width=2)
    d.point((x + dx * 3, y + dy * 3), fill=CREAM)
    if flame > 0:
        L = (4 + 4 * flame) * (0.8 + 0.2 * math.sin(x * 7))
        d.line([(x - dx * size, y - dy * size), (x - dx * (size + L), y - dy * (size + L))], fill=fcol, width=2)

def path_xy(p, s):
    x0, x1 = p.get("x0", 24), p.get("x1", 246); x = x0 + (x1 - x0) * s
    if p.get("kind", "arc") == "arc":
        yb = G - 6; pk = p.get("peak", 128); return x, yb - (yb - pk) * 4 * s * (1 - s)
    h = p.get("alt", 9); rise = clamp(s / 0.06)
    return x, ground_y(x) - h * rise - 2

def trajs(t, a):
    """args: paths[{kind: arc(탄도)|low(지형 따라 낮게), t0, t1, peak(arc 꼭짓점 y), alt(low 높이px), color, burn(arc 엔진 켜진 구간 0~1), label, label_at[x,y],
       phases[{at(0~1), text, dy}]}], space(대기권 경계 문구), target(표적 표시), foot"""
    im = ui.grad((14, 18, 40), (150, 176, 196)); d = ImageDraw.Draw(im)
    if a.get("space"):
        for x in range(0, W, 6): d.line([x, 120, x + 2, 120], fill=(120, 140, 180))
        for k in range(30):
            r = random.Random(k); d.point((r.uniform(0, W), r.uniform(104, 118)), fill=CREAM)
        ui.ktext(d, (8, 123), a["space"], (170, 190, 220), F11)
    d.polygon([(0, H)] + [(x, ground_y(x)) for x in range(0, W + 4, 4)] + [(W, H)], fill=(70, 84, 52))
    d.line([(x, ground_y(x)) for x in range(0, W + 4, 4)], fill=(110, 124, 70), width=2)
    for x in range(10, W, 26):  # 나무
        gy = ground_y(x); d.polygon([(x, gy - 7), (x - 3, gy), (x + 3, gy)], fill=(48, 62, 38))
    if a.get("target", True):
        x1 = 246; gy = ground_y(x1); d.rectangle([x1 - 5, gy - 9, x1 + 5, gy], fill=(150, 140, 120)); d.rectangle([x1 - 3, gy - 6, x1 - 1, gy - 4], fill=INK)
    for p in a.get("paths", []):
        c = col(p.get("color", "red")); t0, t1 = p.get("t0", 0.4), p.get("t1", 3.4)
        if t < t0: continue
        s = clamp((t - t0) / max(0.1, t1 - t0)); x0 = p.get("x0", 24)
        gy0 = ground_y(x0); d.rectangle([x0 - 4, gy0 - 4, x0 + 4, gy0], fill=(60, 66, 50))
        k = 0.0
        while k < s:
            x, y = path_xy(p, k); d.rectangle([x, y, x + 1, y + 1], fill=c); k += 0.012
        x, y = path_xy(p, s); xb, yb = path_xy(p, max(0, s - 0.01)); ang = math.atan2(y - yb, x - xb) if s > 0.005 else -math.pi / 2
        if s < 1:
            arc = p.get("kind", "arc") == "arc"
            fl = (1.0 if s < p.get("burn", 0.18) else 0.0) if arc else 0.5
            msl_icon(d, x, y, ang, c, fl, FIRE if arc else (255, 210, 150))
        else:
            d.ellipse([x - 6, y - 6, x + 6, y + 4], fill=(255, 200, 110))
        for ph in p.get("phases", []):
            if s >= ph.get("at", 0.5):
                px, py = path_xy(p, ph["at"]); s2 = ph["text"]; w = FB11.getlength(s2) + 12
                ui.chip(d, (clamp(px - w / 2, 4, W - w - 4), py - 22 + ph.get("dy", 0)), s2, c)
        if p.get("label"):
            lx, ly = p.get("label_at", [10, 140]); ui.chip(d, (lx, ly), p["label"], c)
    foot(d, a.get("foot")); return im

# ---------------- 로켓 vs 제트 엔진 ----------------
def _tag(d, anc, s, up, c):
    x, y = anc; w = FB11.getlength(s) + 12; bx = clamp(x - w / 2, 4, W - w - 4); by = y - 34 if up else y + 18
    d.line([x, y, x, by + (16 if up else 0)], fill=c); ui.chip(d, (bx, by), s, c)

def engine_panel(im, d, y0, y1, p, t):
    kind = p.get("kind", "rocket"); yc = (y0 + y1) // 2 + 4; space = p.get("bg", "sky" if kind == "jet" else "space") == "space"
    bg = ui.grad((8, 10, 24), (26, 30, 56), w=W, h=y1 - y0) if space else ui.grad((70, 104, 150), (164, 190, 206), w=W, h=y1 - y0)
    im.paste(bg, (0, y0)); d = ImageDraw.Draw(im)
    if space:
        for k in range(26):
            r = random.Random(k); d.point((r.uniform(0, W), r.uniform(y0 + 2, y1 - 2)), fill=CREAM)
    d.rectangle([0, y0, W - 1, y1], outline=INK, width=2)
    secs = {}
    if kind == "rocket":
        rr = 14
        d.rectangle([40, yc - rr, 200, yc + rr], fill=STEEL[1]); d.line([40, yc - rr, 200, yc - rr], fill=STEEL[3])
        d.polygon([(200, yc - rr), (228, yc), (200, yc + rr)], fill=STEEL[2])
        d.rectangle([66, yc - rr + 3, 118, yc + rr - 3], fill=(226, 140, 92)); d.rectangle([122, yc - rr + 3, 174, yc + rr - 3], fill=(110, 170, 210))
        d.rectangle([178, yc - rr + 3, 198, yc + rr - 3], fill=(120, 130, 90))
        d.polygon([(40, yc - 8), (26, yc - 13), (26, yc + 13), (40, yc + 8)], fill=STEEL[0])
        for s in (-1, 1): d.polygon([(40, yc + s * rr), (56, yc + s * rr), (40, yc + s * (rr + 10))], fill=STEEL[2])
        L = 20 + 4 * math.sin(t * 30)
        d.polygon([(26, yc - 11), (26 - L, yc), (26, yc + 11)], fill=FIRE); d.polygon([(26, yc - 6), (26 - L * 0.6, yc), (26, yc + 6)], fill=HOT)
        secs = {"engine": (40, yc), "ox": (92, yc), "fuel": (148, yc), "head": (210, yc), "nozzle": (24, yc)}
    else:
        rr = 10
        d.polygon([(122, yc + 2), (154, yc + 2), (138, yc + 22), (112, yc + 22)], fill=STEEL[2])  # 날개
        d.rectangle([38, yc - rr, 206, yc + rr], fill=STEEL[1]); d.line([38, yc - rr, 206, yc - rr], fill=STEEL[3])
        d.polygon([(206, yc - rr), (230, yc), (206, yc + rr)], fill=STEEL[2])
        d.polygon([(38, yc - rr), (52, yc - rr), (38, yc - rr - 12)], fill=STEEL[2])
        d.rectangle([150, yc + rr, 172, yc + rr + 6], fill=STEEL[0])  # 흡입구
        d.rectangle([48, yc - rr + 3, 112, yc + rr - 3], fill=HOLLOW)
        for i in range(7):  # 압축기 날개가 돎
            x = 52 + i * 5 + (t * 20) % 5; d.line([x, yc - rr + 4, x, yc + rr - 4], fill=STEEL[3])
        d.rectangle([88, yc - rr + 4, 108, yc + rr - 4], fill=FIRE if int(t * 8) % 2 else (255, 190, 90))
        d.rectangle([116, yc - rr + 3, 186, yc + rr - 3], fill=(110, 170, 210)); d.rectangle([188, yc - rr + 3, 204, yc + rr - 3], fill=(120, 130, 90))
        d.polygon([(38, yc - 6), (30, yc - 7), (30, yc + 7), (38, yc + 6)], fill=STEEL[0])
        L = 8 + 2 * math.sin(t * 25); d.polygon([(30, yc - 5), (30 - L, yc), (30, yc + 5)], fill=(255, 210, 150))
        for k in range(8):  # 공기 흐름
            x = W - ((t * 70 + k * 34) % 110); y = yc + rr + 3 + (k % 3) * 2
            if x > 170: d.line([x, y, x + 6, y], fill=CREAM)
        secs = {"engine": (80, yc), "intake": (161, yc + rr + 6), "fuel": (150, yc), "head": (214, yc), "wing": (134, yc + 18), "nozzle": (30, yc), "air": (230, yc + rr + 4)}
    if p.get("title"): ui.chip(d, (8, y0 + 6), p["title"], col(p.get("color", "gold")))
    for i, tg in enumerate(p.get("parts", [])):
        if t < tg.get("t", 0.6 + 0.5 * i): continue
        _tag(d, secs.get(tg.get("at", "engine"), (135, yc)), tg["text"], tg.get("up", i % 2 == 0), col(tg.get("color", "cream")))
    if p.get("note") and t >= p.get("note_t", 2.0):
        s = p["note"]; w = FB11.getlength(s) + 12; ui.chip(d, (W - w - 8, y1 - 22), s, col(p.get("note_color", "gold")))
    return d

def engines(t, a):
    """args: top{kind: rocket|jet, title, color, bg: space|sky, parts[{at, text, t, up, color}], note, note_t, note_color}, bottom{...}
       at — rocket: engine|ox|fuel|head|nozzle / jet: engine|intake|air|fuel|head|wing|nozzle"""
    im = ui.grad((22, 24, 30), (40, 42, 48)); d = ImageDraw.Draw(im)
    if a.get("top"): d = engine_panel(im, d, 100, 220, a["top"], t)
    if a.get("bottom"): d = engine_panel(im, d, 226, 346, a["bottom"], t)
    return im

# ---------------- 지구 곡률과 레이더 수평선 ----------------
EC, ER = (135, 580), 280
def surf(x): return EC[1] - math.sqrt(max(0, ER * ER - (x - EC[0]) ** 2))

def horizon(t, a):
    """args: radar_text, hidden_text, detect_text, low_text, t0, t1(낮은 미사일 이동), high(높은 미사일도 표시), high_text, foot"""
    im = ui.grad((60, 96, 150), (176, 198, 210)); d = ImageDraw.Draw(im)
    d.ellipse([EC[0] - ER, EC[1] - ER, EC[0] + ER, EC[1] + ER], fill=(70, 84, 52)); d.arc([EC[0] - ER, EC[1] - ER, EC[0] + ER, EC[1] + ER], 180, 360, fill=(110, 124, 70), width=2)
    rx = 34; ry = surf(rx) - 22
    d.line([rx, surf(rx), rx, ry], fill=STEEL[0], width=3); d.chord([rx - 9, ry - 9, rx + 9, ry + 3], 180, 360, fill=STEEL[3])
    px, py = rx - EC[0], ry - EC[1]; dd = math.hypot(px, py); phi = math.atan2(py, px); al = math.acos(ER / dd)
    tx, ty = EC[0] + ER * math.cos(phi + al), EC[1] + ER * math.sin(phi + al)
    if tx < rx: tx, ty = EC[0] + ER * math.cos(phi - al), EC[1] + ER * math.sin(phi - al)
    m = (ty - ry) / (tx - rx); line_y = lambda x: ry + m * (x - rx)
    hid = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(hid)
    hd.polygon([(tx, ty)] + [(x, line_y(x)) for x in (W,)] + [(W, surf(W))] + [(x, surf(x)) for x in range(W, int(tx), -4)], fill=(226, 64, 48, 90))
    im.paste(hid, (0, 0), hid); d = ImageDraw.Draw(im)
    for x in range(int(rx), W, 6): d.line([x, line_y(x), x + 3, line_y(x + 3)], fill=HUD)
    ph = (t * 1.2) % 1
    for k in range(3):  # 레이더 전파 고리
        r = 10 + 40 * ((ph + k / 3) % 1); d.arc([rx - r, ry - r, rx + r, ry + r], -50, 10, fill=HUD)
    if a.get("radar_text"): ui.chip(d, (8, ry - 40), a["radar_text"], HUD)
    if a.get("hidden_text"): s = a["hidden_text"]; ui.chip(d, (W - FB11.getlength(s) - 18, surf(W) - 44), s, RED)
    t0, t1 = a.get("t0", 0.5), a.get("t1", 4.0); s = clamp((t - t0) / max(0.1, t1 - t0))
    if t >= t0:
        x = W + 6 - (W - rx - 30) * s; y = surf(x) - 7; seen = y < line_y(x)
        msl_icon(d, x, y, math.pi + 0.05, RED if seen and int(t * 6) % 2 else CREAM, 0.5, (255, 210, 150))
        if a.get("low_text") and not seen: ui.ktext(d, (x - 10, y + 6), a["low_text"], CREAM, F11)
        if seen:
            d.rectangle([x - 8, y - 6, x + 8, y + 6], outline=RED)
            if a.get("detect_text"): ui.chip(d, (clamp(x - 20, 4, W - 80), y - 26), a["detect_text"], RED)
        if a.get("high"):
            hx = W + 6 - (W - rx - 30) * s; hy = 130
            d.rectangle([hx - 8, hy - 6, hx + 8, hy + 6], outline=HUD); msl_icon(d, hx, hy, math.pi, HUD, 0.5)
            if a.get("high_text"): ui.chip(d, (clamp(hx - 20, 4, W - 90), hy - 26), a["high_text"], HUD)
    foot(d, a.get("foot")); return im

KIT = {
    "shaped":  (shaped, [], set(), "성형작약탄 단면. args: mode=cut(parts[{part:fuze|fill|liner|hollow|nose|probe|body|fin,text,t,at,num,color}], glow)|fire(t0,t1, steps[3], plate, plate_text, through), foot"),
    "charges": (charges, [], set(), "폭약 모양·거리 비교 줄(먼로 효과). args: rows[{shape:flat|cone, gap, depth(1=관통), width, label, color, result, result_color}], fire[t0,t1], top, foot"),
    "trajs":   (trajs, [], set(), "미사일 궤적 측면도. args: paths[{kind:arc|low, t0,t1, peak, alt, color, burn, label, label_at, phases[{at,text,dy}]}], space(경계 문구), target, foot"),
    "engines": (engines, [], set(), "로켓 vs 제트 엔진 단면 위·아래. args: top/bottom{kind:rocket|jet, title, color, bg:space|sky, parts[{at,text,t,up,color}], note, note_t}"),
    "horizon": (horizon, [], set(), "지구 곡률·레이더 수평선 아래 숨는 저고도 비행. args: radar_text, hidden_text, detect_text, low_text, t0, t1, high, high_text, foot"),
}
