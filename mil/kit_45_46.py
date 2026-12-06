"""45편 KF-21 개발 연표(milestones)·공중급유 시험(refuel), 46편 소음기 원리(gunshot·baffle·machcone).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
모두 원리 설명용 개략 그림(실제 기체·총기·소음기의 치수·구조와 다름)."""
import math, random
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, F11, FB11
from kit import clamp, ease, eout, col
from kit_43_44 import chip_c, frame, arrow

STEEL, STEEL_D, STEEL_L = (178, 186, 196), (104, 112, 124), (226, 232, 238)
GRAY_J, GRAY_JD = (150, 160, 170), (96, 106, 118)
HOT, HOT2, SMOKE = (255, 214, 120), (232, 128, 56), (170, 166, 158)
DIM = (120, 124, 130)

def mix(c1, c2, p):
    p = clamp(p); return tuple(int(c1[i] + (c2[i] - c1[i]) * p) for i in range(3))

# ---------------- 45편: KF-21 ----------------
def jet_icon(d, x, y, s=1.0, c=STEEL, face=1):
    """옆에서 본 단순 전투기 실루엣(오른쪽이 앞, face=-1이면 왼쪽). (x,y)=동체 중심"""
    def P(pts): return [(x + face * px * s, y + py * s) for px, py in pts]
    d.polygon(P([(-46, -3), (30, -4), (46, 0), (30, 4), (-46, 4)]), fill=c, outline=INK)          # 동체
    d.polygon(P([(14, -4), (24, -9), (34, -4)]), fill=(120, 170, 200), outline=INK)               # 조종석
    d.polygon(P([(-40, -3), (-48, -20), (-38, -20), (-26, -3)]), fill=mix(c, INK, 0.25), outline=INK)  # 수직꼬리
    d.polygon(P([(-14, 2), (-34, 10), (-22, 10), (6, 3)]), fill=mix(c, INK, 0.2), outline=INK)    # 날개
    d.rectangle([min(P([(-50, -2)])[0][0], P([(-46, -2)])[0][0]), y - 2 * s, max(P([(-50, -2)])[0][0], P([(-46, -2)])[0][0]), y + 3 * s], fill=(70, 70, 76))

def milestones(t, a):
    """연표: items[{year,text,t,hi}] 위→아래, 선이 차오르고 작은 전투기가 최신 항목으로. span{text,t}(오른쪽 괄호)"""
    im = ui.grad((22, 30, 48), (44, 52, 70)); d = ImageDraw.Draw(im)
    items = a.get("items", []); n = max(1, len(items))
    y0, y1 = a.get("y0", 128), a.get("y1", 318); lx = 46
    gap = (y1 - y0) / max(1, n - 1)
    ys = [y0 + i * gap for i in range(n)]
    shown = [i for i, it in enumerate(items) if t >= it.get("t", 0)]
    last = shown[-1] if shown else -1
    # 선(전체 흐리게 + 진행)
    d.line([lx, y0, lx, y1], fill=(64, 72, 90), width=3)
    if last >= 0:
        it = items[last]; p = eout((t - it.get("t", 0)) / 0.5)
        yp = ys[last - 1] + (ys[last] - ys[last - 1]) * p if last > 0 else ys[0]
        d.line([lx, y0, lx, yp], fill=GOLD, width=3)
    for i, it in enumerate(items):
        y = ys[i]; on = i in shown
        hi = it.get("hi") or (i == last and a.get("hl_last", True))
        r = 5 if hi else 4
        d.ellipse([lx - r, y - r, lx + r, y + r], fill=(GOLD if on else (64, 72, 90)), outline=INK)
        if hi and on and int(t * 3) % 2 == 0: d.ellipse([lx - r - 3, y - r - 3, lx + r + 3, y + r + 3], outline=GOLD)
        if not on: continue
        p = eout((t - it.get("t", 0)) / 0.35); dx = int(10 * (1 - p))
        yc = GOLD if hi else (210, 200, 150)
        tc = CREAM if hi else ((176, 176, 168) if a.get("dim_old", True) else CREAM)
        ui.ktext(d, (lx + 12 + dx, y - 12), str(it.get("year", "")), yc, FB11)
        ui.ktext(d, (lx + 12 + dx, y + 1), it.get("text", ""), tc, F11)
    if last >= 0:  # 작은 전투기 아이콘이 최신 항목 옆으로
        it = items[last]; p = eout((t - it.get("t", 0)) / 0.5)
        yp = ys[last - 1] + (ys[last] - ys[last - 1]) * p if last > 0 else ys[0]
        jet_icon(d, 24, yp - 1 + math.sin(t * 4) * 1.2, 0.4, STEEL)
    sp = a.get("span")
    if sp and t >= sp.get("t", 0):
        p = eout((t - sp["t"]) / 0.6); x = 238
        ya, yb = ys[0], ys[0] + (ys[-1] - ys[0]) * p
        d.line([x - 6, ya, x, ya, x, yb, x - 6, yb], fill=RED, width=2)
        if p > 0.9:
            s = sp.get("text", ""); w = FB11.getlength(s) + 12
            ui.chip(d, (x - w - 2, (ya + yb) / 2 - 8), s, RED)
    frame(d, a)
    return im

def cloud(d, x, y, s, c):
    for dx, dy, r in ((0, 0, 10), (12, -5, 12), (26, 0, 10), (13, 4, 11)):
        d.ellipse([x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s], fill=c)

def tanker(d, x, y):
    """큰 급유기(옆, 오른쪽이 앞). (x,y)=동체 꼬리 쪽 아래 기준"""
    body = (214, 218, 222); sh = (168, 174, 182)
    d.polygon([(x, y - 14), (x + 150, y - 18), (x + 176, y - 10), (x + 180, y - 2), (x + 170, y + 6), (x + 10, y + 6)], fill=body, outline=INK)
    d.line([x + 14, y + 2, x + 168, y + 2], fill=sh, width=2)
    d.polygon([(x + 8, y - 14), (x - 4, y - 46), (x + 14, y - 46), (x + 36, y - 15)], fill=sh, outline=INK)       # 꼬리
    d.polygon([(x + 70, y), (x + 40, y + 16), (x + 60, y + 16), (x + 104, y + 2)], fill=sh, outline=INK)          # 날개
    d.rectangle([x + 62, y + 10, x + 82, y + 18], fill=(130, 136, 146), outline=INK)                               # 엔진
    for i in range(9): d.rectangle([x + 50 + i * 12, y - 12, x + 53 + i * 12, y - 9], fill=(70, 90, 110))     # 창
    d.polygon([(x + 166, y - 13), (x + 174, y - 11), (x + 172, y - 7), (x + 164, y - 8)], fill=(70, 90, 110))

def refuel(t, a):
    """공중급유(개략): 위 급유기 + 아래 뒤쪽 전투기, link_t에 붐 연결 후 연료 점이 흐름. args: link_t, fuel_text, top, foot"""
    im = ui.grad((86, 140, 196), (176, 206, 226)); d = ImageDraw.Draw(im)
    r = random.Random(3)
    for i in range(7):
        x = (r.uniform(0, 330) - t * r.uniform(30, 55)) % 330 - 40; y = r.uniform(110, 330)
        cloud(d, x, y, r.uniform(0.6, 1.2), (236, 242, 246) if y > 200 else (214, 228, 240))
    bob = math.sin(t * 1.6) * 1.5
    tx, ty = 78, 168 + bob
    tanker(d, tx, ty)
    rx, ry = 72, 262 + math.sin(t * 1.6 + 0.4) * 1.5
    lt = a.get("link_t", 1.2)
    p = eout((t - (lt - 0.9)) / 0.9)
    bx0, by0 = tx + 22, ty + 6
    bx1, by1 = rx + 22 * 1.0, ry - 8
    ex, ey = bx0 + (bx1 - bx0) * p, by0 + (by1 - by0) * p
    d.line([bx0, by0, ex, ey], fill=INK, width=5); d.line([bx0, by0, ex, ey], fill=(196, 200, 206), width=3)
    if p > 0.2: d.polygon([(ex - 7, ey - 6), (ex + 7, ey - 6), (ex, ey - 1)], fill=(140, 146, 156), outline=INK)
    jet_icon(d, rx, ry, 1.05, GRAY_J)
    if t >= lt:
        for k in range(6):
            q = ((t - lt) * 1.4 + k / 6) % 1
            d.rectangle([bx0 + (bx1 - bx0) * q - 1, by0 + (by1 - by0) * q - 1, bx0 + (bx1 - bx0) * q + 1, by0 + (by1 - by0) * q + 1], fill=GOLD)
        if a.get("fuel_text") and int((t - lt) * 3) % 4 != 3:
            chip_c(d, 300, a["fuel_text"], GOLD)
    frame(d, a)
    return im

# ---------------- 46편: 소음기 ----------------
def rifle(d, x, y, sup=False, c=(58, 60, 58), bolt=0.0):
    """일반적인 소총 옆 실루엣(개략, 특정 총기 아님). (x,y)=총열 중심선 시작(기관부 앞). 반환: 총구 x"""
    d.polygon([(x - 120, y + 4), (x - 70, y - 4), (x - 70, y + 14), (x - 116, y + 26), (x - 124, y + 24)], fill=c, outline=INK)   # 개머리
    d.rectangle([x - 72, y - 8, x, y + 10], fill=c, outline=INK)                                                                 # 기관부
    d.rectangle([x - 52 - bolt * 10, y - 6, x - 30 - bolt * 10, y - 2], fill=(96, 98, 96))                                     # 노리쇠
    d.polygon([(x - 44, y + 10), (x - 32, y + 10), (x - 38, y + 32), (x - 48, y + 30)], fill=c, outline=INK)                    # 손잡이
    d.rectangle([x - 22, y + 10, x - 12, y + 30], fill=c, outline=INK)                                                         # 탄창
    d.rectangle([x, y - 5, x + 46, y + 7], fill=(80, 84, 80), outline=INK)                                                     # 총열 덮개
    d.rectangle([x + 46, y - 2, x + 76, y + 3], fill=(44, 46, 46), outline=INK)                                                # 총열
    mx = x + 76
    if sup:
        d.rectangle([mx, y - 7, mx + 40, y + 8], fill=(34, 36, 38), outline=INK)
        d.line([mx + 2, y - 5, mx + 38, y - 5], fill=(78, 80, 84), width=1)
        mx += 40
    return mx

def waves(d, x, y, t, c, n=3, speed=70, life=1.0, amp=1.0, start=0.0, arc=(-70, 70)):
    for k in range(n):
        u = t - start - k * 0.12
        if u <= 0 or u > life: continue
        r = (8 + u * speed) * amp
        cc = mix(c, (90, 96, 110), u / life)
        d.arc([x - r, y - r, x + r, y + r], arc[0], arc[1], fill=cc, width=2)

def gunshot(t, a):
    """총소리 세 근원. args: fire[초], show[blast,crack,mech], sup(소음기), dim(안 보이는 근원은 흐리게 표시 안 함), top, foot"""
    im = ui.grad((40, 46, 58), (92, 92, 86)); d = ImageDraw.Draw(im)
    d.rectangle([0, 300, W, 345], fill=(70, 74, 58)); d.line([0, 300, W, 300], fill=(96, 100, 78), width=2)
    show = a.get("show", ["blast", "crack", "mech"]); sup = a.get("sup", False)
    fires = a.get("fire", [0.6]); gx, gy = 138, 210
    last = max([f for f in fires if f <= t], default=None)
    u = None if last is None else t - last
    bolt = 0.0 if u is None or u > 0.25 else math.sin(u / 0.25 * math.pi)
    mx = rifle(d, gx, gy, sup, bolt=bolt)
    if u is not None:
        if "blast" in show:
            k = 0.35 if sup else 1.0
            if u < 0.12 and not sup:
                r = 6 + u * 120
                d.ellipse([mx - 2, gy - r * 0.6, mx + r * 1.4, gy + r * 0.6], fill=HOT2); d.ellipse([mx, gy - r * 0.35, mx + r, gy + r * 0.35], fill=HOT)
            for i in range(10 if not sup else 4):
                an = -0.9 + i * 0.2; rr = (6 + u * 90) * k
                if u > 1.2: break
                x = mx + math.cos(an) * rr; y = gy + math.sin(an) * rr - u * 10
                s = (5 + u * 10) * k
                d.ellipse([x - s, y - s, x + s, y + s], fill=mix(SMOKE, (92, 92, 86), u / 1.2))
            waves(d, mx, gy, t, RED, n=3, speed=120 * k, life=1.2, amp=1.0, start=last)
        if "crack" in show:
            bx = mx + u * 900
            if bx < W + 80:
                d.line([bx - 4, gy, bx + 2, gy], fill=GOLD, width=3)
                for s in (-1, 1): d.line([bx + 2, gy, bx - 40, gy + s * 26], fill=GOLD, width=1)
            if 0.05 < u < 0.9:
                for k2 in range(3):
                    x = 200 + k2 * 26
                    if x < bx: d.line([x - 8, gy - 30 - k2 * 6, x + 8, gy - 22 - k2 * 6], fill=(240, 220, 140), width=1)
        if "mech" in show and u < 0.6:
            waves(d, gx - 40, gy - 10, t, CYAN, n=2, speed=50, life=0.6, amp=0.8, start=last, arc=(200, 340))
    frame(d, a)
    return im

def baffle(t, a):
    """소음기 단면(개략) 속 가스 흐름. args: mode=open(소음기 없이 터짐)|can(칸막이 사이를 돌며 느려지고 식음), t0, loop, top, foot"""
    im = ui.grad((30, 34, 44), (58, 60, 70)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "can"); cy = 212; x0, x1 = 44, 236; R = 34
    loop = a.get("loop", 3.2); t0 = a.get("t0", 0.4)
    tt = t if t < t0 + loop else t0 + (t - t0) % loop
    d.rectangle([0, cy - 8, x0, cy + 8], fill=(44, 46, 46), outline=INK)                    # 총열
    d.rectangle([0, cy - 3, x0, cy + 3], fill=(18, 18, 20))
    if mode == "can":
        d.rectangle([x0, cy - R - 4, x1, cy + R + 4], fill=STEEL_D, outline=INK)
        d.rectangle([x0 + 3, cy - R, x1 - 3, cy + R], fill=(22, 24, 30))
        for k in range(1, 6):
            x = x0 + k * (x1 - x0) / 6
            for s in (-1, 1):
                d.polygon([(x + 4, cy + s * R), (x - 10, cy + s * 7), (x - 3, cy + s * 7), (x + 11, cy + s * R)], fill=STEEL, outline=INK)
        d.rectangle([x1 - 3, cy - 7, x1 + 1, cy + 7], fill=(22, 24, 30))
    r = random.Random(11); N = 70
    for i in range(N):
        birth = t0 + r.uniform(0, 0.25); age = tt - birth
        tau = r.uniform(0.5, 1.6); ph = r.uniform(0, 6.28); sp = r.uniform(-0.9, 0.9); v = r.uniform(160, 340)
        if age <= 0: continue
        if mode == "open":
            if age > loop - 0.05: continue
            dist = v * (1 - math.exp(-age * 3)) / 3 * 1.6
            x = x0 + math.cos(sp) * dist; y = cy + math.sin(sp) * dist
            c = mix(HOT, SMOKE, age / 0.8); s = 2 + age * 4
        else:
            s_ = (1 - math.exp(-age / tau)) * 1.15
            x = x0 + 4 + s_ * (x1 - x0 - 8)
            if x > x1 - 2:
                ex = (x - (x1 - 2)) * 0.5
                if ex > 26: continue
                x = x1 + ex; y = cy + math.sin(ph) * ex * 0.5; c = mix(SMOKE, (90, 92, 100), ex / 26); s = 1.5
            else:
                u = ((x - x0) % ((x1 - x0) / 6)) / ((x1 - x0) / 6)
                y = cy + math.sin(ph + age * 7) * (5 + (R - 8) * math.sin(math.pi * u))
                c = mix(HOT, (140, 160, 190), s_); s = 2
        d.rectangle([x - s, y - s, x + s, y + s], fill=c)
    if mode == "open" and tt - t0 < 0.15 and tt >= t0:
        rr = 8 + (tt - t0) * 200; d.ellipse([x0 - 4, cy - rr * 0.5, x0 + rr, cy + rr * 0.5], fill=HOT)
    frame(d, a)
    return im

def machcone(t, a):
    """음파 원과 총알. mode=super(음속보다 빠름: 원이 겹쳐 V자 충격파)|sub(느림: 원이 앞서 퍼짐)|both(위 super·아래 sub). args: up_text, down_text, top, foot"""
    im = ui.grad((26, 30, 40), (50, 54, 66)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "both")
    rows = [("super", 176, a.get("up_text")), ("sub", 280, a.get("down_text"))] if mode == "both" else [(mode, 220, a.get("up_text") or a.get("down_text"))]
    c_ = 46.0
    bands = {176: (100, 228), 280: (229, 346), 220: (100, 346)}
    for kind, cy, txt in rows:
        base = im.copy(); d = ImageDraw.Draw(im)
        v = 80.0 if kind == "super" else 28.0
        period = (W + 40) / v
        tt = (t + a.get("pre", 2.4 if kind == "super" else 3.5)) % period; bx = -10 + v * tt
        k = 0
        while True:
            te = k * 0.18
            if te > tt: break
            r = c_ * (tt - te); ex = -10 + v * te
            if r < 150:
                cc = mix((150, 190, 230), (60, 70, 90), r / 150)
                d.ellipse([ex - r, cy - r, ex + r, cy + r], outline=cc)
            k += 1
        if kind == "super" and bx > 20:
            L = min(bx + 10, 120); ang = math.asin(c_ / v)
            for s in (-1, 1):
                d.line([bx, cy, bx - L * math.cos(ang), cy + s * L * math.sin(ang)], fill=GOLD, width=2)
        d.rectangle([bx - 6, cy - 2, bx + 2, cy + 2], fill=GOLD if kind == "super" else CREAM, outline=INK)
        d.polygon([(bx + 2, cy - 2), (bx + 6, cy), (bx + 2, cy + 2)], fill=GOLD if kind == "super" else CREAM)
        b0, b1 = bands[cy]
        im.paste(base.crop((0, 0, W, b0)), (0, 0)); im.paste(base.crop((0, b1, W, H)), (0, b1)); d = ImageDraw.Draw(im)
        if txt: ui.chip(d, (6, cy - 46 if mode == "both" else 120), txt, GOLD if kind == "super" else CYAN)
    if mode == "both": d.line([0, 228, W, 228], fill=(80, 86, 100), width=1)
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "milestones": _k(milestones, "연표(위→아래): items[{year,text,t,hi}], 선이 차오르고 작은 전투기가 최신 항목으로. span{text,t}(오른쪽 괄호), dim_old, hl_last, y0, y1, top, foot"),
    "refuel":     _k(refuel, "공중급유(개략): 급유기+아래 전투기, link_t에 붐 연결·연료 흐름. args: link_t, fuel_text, top, foot"),
    "gunshot":    _k(gunshot, "총소리 세 근원(개략 소총): args: fire[초], show[blast(총구 가스),crack(총알 충격파),mech(작동음)], sup(소음기), top, foot"),
    "baffle":     _k(baffle, "소음기 단면 가스 흐름(개략): mode=open(그냥 터짐)|can(칸막이 사이 돌며 느려지고 식음), t0, loop, top, foot"),
    "machcone":   _k(machcone, "음파 원과 총알: mode=super(V자 충격파)|sub(원이 앞서 퍼짐)|both(위·아래), up_text, down_text, top, foot"),
}
