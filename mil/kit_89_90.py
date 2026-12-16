"""89편 점착유탄(heshhit·heshcut·cradle), 90편 전차포탄 3종 비교(tri3).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
원리 설명용 개략 그림(실제 탄 치수·설계·성능 아님, 특정 전차 아님). 글자는 270x480 프레임에 F11/FB11로 직접 찍음."""
import math, random
from PIL import ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, F11, FB11
from kit import clamp, ease, eout, col
from kit_43_44 import frame, arrow, rot, dart, ARM, ARM_D, HOT, HOT2, STEEL, STEEL_D, STEEL_L
from kit_73_74 import label

FILL, FILL_D = (230, 196, 112), (196, 158, 80)     # 플라스틱 폭약(개략 색)
FUZE = (200, 70, 56)
BAND = (186, 116, 70)
INSIDE0, INSIDE1 = (40, 42, 48), (26, 28, 32)
TENS = (240, 90, 70)

def _bg_split(px1):
    im = ui.grad((52, 62, 78), (92, 86, 86)); d = ImageDraw.Draw(im)
    for y in range(104, 346):                           # 오른쪽 = 장갑 안쪽(어두운 실내)
        k = (y - 104) / 242
        c = tuple(int(INSIDE0[i] * (1 - k) + INSIDE1[i] * k) for i in range(3))
        d.line([px1, y, W, y], fill=c)
    return im, d

def hesh_shell(d, nx, cy, L=74, r=13, sq=0.0, wall=STEEL, hl=None):
    """점착유탄(개략), 오른쪽이 앞. nx=코끝 x. sq 0→1: 코가 찌그러지며 폭약이 넓적한 덩어리로 퍼짐"""
    if sq <= 0:
        x0 = nx - L
        d.rectangle([x0 - 1, cy - r - 1, nx - r, cy + r + 1], fill=INK)
        d.pieslice([nx - 2 * r - 1, cy - r - 1, nx + 1, cy + r + 1], -90, 90, fill=INK)
        d.rectangle([x0, cy - r, nx - r, cy + r], fill=wall)
        d.pieslice([nx - 2 * r, cy - r, nx, cy + r], -90, 90, fill=wall)
        d.rectangle([x0 + 2, cy - r + 2, nx - r, cy + r - 2], fill=FILL)       # 얇은 벽 안 폭약
        d.pieslice([nx - 2 * r + 2, cy - r + 2, nx - 2, cy + r - 2], -90, 90, fill=FILL)
        for i in range(6): d.line([x0 + 8 + i * 9, cy - r + 4, x0 + 12 + i * 9, cy + r - 4], fill=FILL_D)
        d.rectangle([x0 + 10, cy - r - 2, x0 + 16, cy + r + 2], fill=BAND, outline=INK)  # 띠
        d.rectangle([x0 + 1, cy - 6, x0 + 8, cy + 6], fill=FUZE, outline=INK)          # 뒤쪽 신관
        if hl: d.rectangle([x0 - 4, cy - 10, x0 + 12, cy + 10], outline=GOLD, width=2)
        return
    s = ease(clamp(sq))
    w = L * (1 - 0.78 * s); h = r * (1 + 2.1 * s)
    x1 = nx; x0 = nx - w
    pts = [(x1, cy - h)]
    for i in range(-8, 9):
        an = i / 8 * math.pi / 2; k = math.cos(an) ** (1 - 0.6 * s)
        pts.append((x1 - w * k, cy + h * math.sin(an) * (0.5 + 0.5 * s + (1 - s) * 0.5 * abs(math.sin(an)))))
    pts.append((x1, cy + h))
    d.polygon(pts, fill=FILL, outline=INK)
    for i in range(4):
        yy = cy - h + 6 + i * (2 * h - 12) / 3
        d.line([x1 - 3, yy, x0 + 4, cy + (yy - cy) * 0.4], fill=FILL_D)
    if s < 0.9: d.line([x1 - 2, cy - h + 2, x1 - 2, cy + h - 2], fill=wall, width=2)   # 찢어진 얇은 벽
    d.rectangle([x0 - 6, cy - 6, x0 + 1, cy + 6], fill=FUZE, outline=INK)
    if hl: d.rectangle([x0 - 10, cy - 10, x0 + 5, cy + 10], outline=GOLD, width=2)

def plate(d, px0, px1, y0, y1):
    d.rectangle([px0 - 1, y0 - 1, px1 + 1, y1 + 1], fill=INK); d.rectangle([px0, y0, px1, y1], fill=ARM)
    for y in range(y0 + 10, y1 - 6, 18): d.line([px0 + 2, y, px1 - 2, y + 8], fill=ARM_D, width=2)

def heshhit(t, a):
    """장갑판 옆 단면(왼=바깥, 오른=전차 안쪽). 시각: hit_t(코가 장갑에 닿음, 음수=이미 붙음) → det_t(뒤 신관이 터뜨림)
    → 충격파가 안쪽 면까지(wdur) → 되튐(rdur, 빨강) → 안쪽 면 조각이 떨어져 튐(scab). args: shell, wave, scab, fuze_t(신관 깜빡), out_text, in_text"""
    PX0, PX1, Y0, Y1, cy = 132, 176, 128, 318, 222
    im, d = _bg_split(PX1)
    hit_t = a.get("hit_t", 0.8); det_t = a.get("det_t", hit_t + 1.0)
    wdur = a.get("wdur", 1.2); rdur = a.get("rdur", 0.8)
    ref_t = det_t + wdur; scab_t = a.get("scab_t", ref_t + rdur * 0.7)
    do_wave = a.get("wave", True); do_scab = a.get("scab", True)
    plate(d, PX0, PX1, Y0, Y1)
    # 충격파(압축: 금색 → 안쪽 면에서 되튀어 당김: 빨강)
    if do_wave and det_t <= t < ref_t + rdur + 0.3:
        u = t - det_t
        if u < wdur:
            R = (PX1 - PX0) * u / wdur; c = GOLD
            for k in range(3):
                rr = R - k * 5
                if rr <= 1: continue
                pts = []
                for i in range(-14, 15):
                    an = i / 14 * 1.35; x = PX0 + rr * math.cos(an); y = cy + rr * 2.2 * math.sin(an)
                    if Y0 <= y <= Y1: pts.append((x, y))
                if len(pts) > 1: d.line(pts, fill=c if k == 0 else (200, 170, 80), width=2)
        else:
            v = clamp((u - wdur) / rdur); xr = PX1 - (PX1 - PX0) * 0.6 * v
            for k in range(2):
                x = xr + k * 5
                pts = [(x - 10 * (1 - abs(i / 10)) * 0.6, cy + i * 9) for i in range(-10, 11)]
                d.line(pts, fill=TENS if k == 0 else (180, 70, 60), width=2)
            if u - wdur < rdur * 0.5:
                d.ellipse([PX1 - 5, cy - 5, PX1 + 5, cy + 5], outline=CREAM, width=2)
    # 금(안쪽 면 근처)
    crack_t = ref_t + rdur * 0.4
    if a.get("crack", do_scab) and do_wave and t >= crack_t:
        r = random.Random(4); x = PX1 - 12; pts = []
        for i in range(-6, 7):
            pts.append((x + r.uniform(-2, 2) + abs(i) * 1.2, cy + i * 7))
        d.line(pts, fill=INK, width=2)
    # 떨어져 나간 조각과 파편
    if do_scab and t >= scab_t:
        u = t - scab_t
        d.polygon([(PX1 - 12, cy - 44), (PX1 + 1, cy - 48), (PX1 + 1, cy + 48), (PX1 - 12, cy + 44), (PX1 - 16, cy)], fill=(30, 24, 22), outline=HOT2)
        sx = PX1 + 4 + 72 * u; sy = cy + 12 * u * u; an = 0.9 * u
        poly = [(-6, -40), (6, -44), (6, 44), (-6, 40), (-10, 0)]
        d.polygon(rot(poly, sx, sy, an), fill=ARM, outline=INK)
        r = random.Random(11)
        for i in range(70):
            ang = r.uniform(-1.1, 1.1); v = r.uniform(60, 220)
            if u > r.uniform(0.8, 3.0): continue
            x = PX1 + 4 + math.cos(ang) * v * u; y = cy + r.uniform(-40, 40) + math.sin(ang) * v * u + 40 * u * u
            if x > W or y > 344: continue
            c = r.choice([HOT, HOT2, (210, 210, 200), ARM])
            d.rectangle([x, y, x + 2, y + 2], fill=c)
    # 탄(바깥)
    if a.get("shell", True) and t < det_t:
        if hit_t < 0 or t >= hit_t:
            sq = 1.0 if hit_t < 0 else clamp((t - hit_t) / 0.45)
            hesh_shell(d, PX0 - 1, cy, sq=sq, hl=_blink(t, a.get("fuze_t")))
        else:
            fly = 0.9; nx = PX0 - 1 - 240 * clamp((hit_t - t) / fly)
            for i in range(8):
                yy = cy - 18 + i * 5; d.line([nx - 160 - i * 7, yy, nx - 90 - i * 3, yy], fill=(150, 160, 170))
            hesh_shell(d, nx, cy, hl=_blink(t, a.get("fuze_t")))
    # 폭발 섬광·연기·그을음
    if t >= det_t:
        u = t - det_t
        d.rectangle([PX0 - 3, cy - 40, PX0, cy + 40], fill=(40, 32, 28))
        if u < 0.35:
            rr = 10 + 70 * eout(u / 0.35)
            d.ellipse([PX0 - rr, cy - rr * 1.2, PX0 + 2, cy + rr * 1.2], fill=(255, 236, 190) if u < 0.12 else HOT, outline=HOT2)
        r = random.Random(7)
        for i in range(14):
            k = min(1.0, u / 2.5); x = PX0 - 10 - r.uniform(0, 70) * eout(k + 0.1); y = cy + r.uniform(-70, 70) * eout(k + 0.1) - 20 * u
            rr = 6 + r.uniform(0, 9) * (0.5 + k)
            g = int(80 + 40 * k)
            if u > 0.15: d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(g, g - 4, g - 6))
    if a.get("out_text"): label(d, 64, 116, a["out_text"], CREAM)
    if a.get("in_text"): label(d, 222, 116, a["in_text"], GOLD)
    frame(d, a)
    return im

def _blink(t, t0):
    return t0 is not None and t >= t0 and (int((t - t0) * 4) % 2 == 0 or t >= t0 + 1.2)

def heshcut(t, a):
    """점착유탄 한 발 옆 단면(개략, 오른쪽=앞). args: hl=wall|fill|fuze|none, hl_t, top, foot"""
    im = ui.grad((40, 48, 44), (28, 32, 30)); d = ImageDraw.Draw(im)
    cy = 220; x0, nx, r = 34, 240, 40
    hl = a.get("hl", "none"); on = _blink(t, a.get("hl_t", 0.4))
    # 탄피
    d.rectangle([x0 - 10, cy - 44, x0 + 50, cy + 44], fill=(196, 160, 70), outline=INK)
    d.rectangle([x0 - 14, cy - 48, x0 - 6, cy + 48], fill=(176, 140, 60), outline=INK)
    # 탄체: 얇은 벽
    bx = x0 + 44
    d.rectangle([bx - 1, cy - r - 1, nx - r, cy + r + 1], fill=INK)
    d.pieslice([nx - 2 * r - 1, cy - r - 1, nx + 1, cy + r + 1], -90, 90, fill=INK)
    d.rectangle([bx, cy - r, nx - r, cy + r], fill=STEEL)
    d.pieslice([nx - 2 * r, cy - r, nx, cy + r], -90, 90, fill=STEEL)
    d.line([bx + 2, cy - r + 2, nx - r, cy - r + 2], fill=STEEL_L)
    # 폭약(안쪽 거의 전부)
    d.rectangle([bx + 14, cy - r + 4, nx - r, cy + r - 4], fill=FILL)
    d.pieslice([nx - 2 * r + 4, cy - r + 4, nx - 4, cy + r - 4], -90, 90, fill=FILL)
    rr = random.Random(2)
    for i in range(90):
        x = rr.uniform(bx + 16, nx - 12); y = rr.uniform(cy - r + 7, cy + r - 7)
        if x > nx - r and (x - (nx - r)) ** 2 + (y - cy) ** 2 > (r - 7) ** 2: continue
        d.point((x, y), fill=FILL_D)
    d.rectangle([bx + 24, cy - r - 3, bx + 32, cy + r + 3], fill=BAND, outline=INK)
    # 뒤쪽 신관
    d.rectangle([bx + 2, cy - 12, bx + 14, cy + 12], fill=FUZE, outline=INK)
    if on:
        box = {"wall": [nx - 2 * r - 6, cy - r - 6, nx + 4, cy + r + 6],
               "fill": [bx + 12, cy - r + 2, nx - 2, cy + r - 2],
               "fuze": [bx - 2, cy - 16, bx + 18, cy + 16]}.get(hl)
        if box: d.rectangle(box, outline=GOLD, width=2)
    frame(d, a)
    return im

def cradle(t, a):
    """구슬 진자(뉴턴의 요람) 비유: 왼쪽 구슬이 부딪히면 가운데는 그대로, 오른쪽 끝 구슬만 튀어나감.
    args: t0(놓는 시각), q(4분의1 주기), left_text, right_text, mid_text, top, foot"""
    im = ui.grad((40, 46, 60), (66, 62, 70)); d = ImageDraw.Draw(im)
    top_y, Lr, rb, n, gap = 140, 120, 13, 5, 26
    cx0 = W / 2 - gap * (n - 1) / 2; A = 0.62
    t0 = a.get("t0", 0.6); q = a.get("q", 0.45)
    d.rectangle([28, top_y - 6, W - 28, top_y], fill=(150, 150, 156), outline=INK)
    for x in (32, W - 36): d.rectangle([x, top_y, x + 4, top_y + Lr + 40], fill=(120, 120, 126), outline=INK)
    d.rectangle([20, top_y + Lr + 40, W - 20, top_y + Lr + 48], fill=(110, 104, 98), outline=INK)
    thL = thR = 0.0; hitflash = None
    if t < t0: thL = -A
    else:
        k = ((t - t0) / q) % 4
        if k < 1: thL = -A * math.cos(math.pi / 2 * k)
        elif k < 2: thR = A * math.sin(math.pi / 2 * (k - 1))
        elif k < 3: thR = A * math.cos(math.pi / 2 * (k - 2))
        else: thL = -A * math.sin(math.pi / 2 * (k - 3))
        if 1 <= k < 1.35: hitflash = k - 1
    for i in range(n):
        th = thL if i == 0 else thR if i == n - 1 else 0.0
        px = cx0 + i * gap; bx = px + Lr * math.sin(th); by = top_y + Lr * math.cos(th)
        d.line([px, top_y, bx, by], fill=(190, 190, 196))
        c = GOLD if (i == 0 or i == n - 1) else STEEL
        d.ellipse([bx - rb, by - rb, bx + rb, by + rb], fill=c, outline=INK)
        d.ellipse([bx - rb + 4, by - rb + 3, bx - rb + 9, by - rb + 7], fill=(255, 250, 230))
    if hitflash is not None:                         # 가운데 구슬을 지나가는 힘(화살표)
        yb = top_y + Lr; x = cx0 + gap * (0.5 + 3 * hitflash / 0.35)
        arrow(d, x - 18, yb - 24, x + 6, yb - 24, HOT, 3)
    if a.get("left_text"): label(d, cx0 - 20, top_y + Lr + 56, a["left_text"], GOLD)
    if a.get("right_text"): label(d, cx0 + gap * 4 + 20, top_y + Lr + 56, a["right_text"], GOLD)
    if a.get("mid_text"): label(d, W / 2, top_y + Lr - 34, a["mid_text"], CREAM)
    frame(d, a)
    return im

# ── 90편: 3종 비교 ──
KINDS = ["ke", "heat", "hesh"]
NAMES = {"ke": "날개안정분리철갑탄", "heat": "성형작약탄", "hesh": "점착유탄"}

def heat_shell(d, nx, cy, L=150, r=11):
    """성형작약탄(개략): 앞 긴 막대(거리 확보) + 고깔 몸통 + 꼬리 날개"""
    x0 = nx - L; pr, cn = L * 0.3, L * 0.55
    d.rectangle([nx - pr, cy - 2, nx, cy + 2], fill=STEEL_D, outline=INK)
    d.polygon([(nx - pr, cy - 4), (nx - cn, cy - r), (nx - cn, cy + r), (nx - pr, cy + 4)], fill=STEEL, outline=INK)
    d.rectangle([x0 + L * 0.15, cy - r, nx - cn, cy + r], fill=STEEL, outline=INK)
    d.rectangle([x0 + 6, cy - 4, x0 + L * 0.15, cy + 4], fill=STEEL_D, outline=INK)
    for s in (-1, 1):
        d.polygon([(x0, cy + s * 4), (x0 + 3, cy + s * (r + 4)), (x0 + 12, cy + s * (r + 4)), (x0 + L * 0.15, cy + s * 4)], fill=STEEL_D, outline=INK)

def _shell(d, kind, nx, cy, L=150):
    if kind == "ke": dart(d, nx - L / 2, cy, L, 6)
    elif kind == "heat": heat_shell(d, nx, cy, L)
    else: hesh_shell(d, nx, cy, L=min(L, 100), r=14)

def _mini(d, kind, t, y, t0, period=2.6):
    """한 줄짜리 작은 원리 애니: 오른쪽 장갑판(x 196~214)에 각 방식으로"""
    PX0, PX1 = 196, 214
    plate(d, PX0, PX1, y - 26, y + 26)
    if t < t0: _shell(d, kind, 120, y, 90 if kind != "hesh" else 60); return
    u = (t - t0) % period
    if kind == "ke":
        hit = 0.5
        if u < hit: dart(d, 30 + (PX0 - 30) * u / hit - 45, y, 90, 5)
        else:
            dep = (PX1 - PX0 + 6) * eout(clamp((u - hit) / 0.5)); L = 90 * (1 - 0.6 * eout(clamp((u - hit) / 0.6)))
            d.polygon([(PX0, y - 5), (PX0 + dep, y - 2), (PX0 + dep, y + 2), (PX0, y + 5)], fill=(30, 24, 22), outline=HOT2)
            dart(d, PX0 + dep - L / 2, y, L, 5, fins=False, nose=6)
            for i in range(8):
                an = math.pi + (i - 3.5) * 0.3; rr = 6 + 30 * (u - hit)
                d.rectangle([PX0 + math.cos(an) * rr, y + math.sin(an) * rr, PX0 + math.cos(an) * rr + 2, y + math.sin(an) * rr + 2], fill=HOT)
    elif kind == "heat":
        hit = 0.5; nx = PX0 - 20
        if u < hit: heat_shell(d, 40 + (nx - 40) * u / hit, y, 90, 8)
        else:
            v = clamp((u - hit) / 0.35)
            if u - hit < 0.2: d.ellipse([nx - 46, y - 16, nx - 14, y + 16], fill=HOT)
            jx = nx - 30 + (PX1 + 26 - (nx - 30)) * eout(v)
            d.line([nx - 30, y, jx, y], fill=(255, 240, 200), width=3); d.line([nx - 30, y, jx, y], fill=HOT, width=1)
            if jx > PX0: d.rectangle([PX0, y - 3, min(jx, PX1), y + 3], fill=(30, 24, 22))
    else:
        hit = 0.5; det = 0.95
        if u < hit: hesh_shell(d, 40 + (PX0 - 1 - 40) * u / hit, y, L=50, r=9)
        elif u < det: hesh_shell(d, PX0 - 1, y, L=50, r=9, sq=clamp((u - hit) / 0.3))
        else:
            v = u - det
            if v < 0.2: d.ellipse([PX0 - 24, y - 22, PX0 + 2, y + 22], fill=HOT)
            if v < 0.35:
                x = PX0 + (PX1 - PX0) * v / 0.35; d.line([x, y - 22, x, y + 22], fill=GOLD, width=2)
            else:
                w = v - 0.35
                d.rectangle([PX1 - 5, y - 16, PX1, y + 16], fill=(30, 24, 22))
                d.polygon(rot([(-3, -16), (3, -16), (3, 16), (-3, 16)], PX1 + 4 + 40 * w, y + 6 * w * w, 0.8 * w), fill=ARM, outline=INK)
                r = random.Random(3)
                for i in range(14):
                    an = r.uniform(-1, 1); sp = r.uniform(30, 90)
                    d.rectangle([PX1 + 3 + math.cos(an) * sp * w, y + math.sin(an) * sp * w, PX1 + 5 + math.cos(an) * sp * w, y + 2 + math.sin(an) * sp * w], fill=HOT)

def tri3(t, a):
    """전차포탄 3종(철갑탄·성형작약탄·점착유탄) 비교. mode=lineup(세 탄 차례로: items[{name,sub,t}], hl+hl_t 나머지 흐리게)
    | table(rows[{k,v:[3칸],t,hi}], heads[3], gap) | play(세 줄 작은 원리 애니 반복: t0, gap, words[3] 오른쪽 한 단어, words_t). top, foot"""
    mode = a.get("mode", "lineup")
    im = ui.grad((40, 48, 56), (30, 32, 36)); d = ImageDraw.Draw(im)
    items = a.get("items") or [{"name": NAMES[k]} for k in KINDS]
    if mode == "table":
        heads = a.get("heads", ["철갑탄", "성형작약", "점착유탄"])
        kx, cw, y0 = 6, 66, 122
        for j, h in enumerate(heads):
            x = 70 + j * cw
            d.rectangle([x, y0, x + cw - 4, y0 + 18], fill=(70, 80, 96), outline=INK)
            ui.ktext(d, (x + (cw - 4 - FB11.getlength(h)) / 2, y0 + 3), h, GOLD, FB11)
        y = y0 + 26
        for i, row in enumerate(a.get("rows", [])):
            if t < row.get("t", 0.4 + i * a.get("gap", 0.8)): break
            lines = max(len(str(v).split("\n")) for v in row["v"]); hgt = 8 + 14 * lines
            bg = (64, 58, 40) if row.get("hi") else (48, 54, 62)
            d.rectangle([kx, y, W - 6, y + hgt], fill=bg, outline=INK)
            ui.ktext(d, (kx + 4, y + 4), row["k"], CREAM, FB11)
            for j, v in enumerate(row["v"]):
                for li, s in enumerate(str(v).split("\n")):
                    x = 70 + j * cw + (cw - 4 - F11.getlength(s)) / 2
                    ui.ktext(d, (x, y + 4 + li * 14), s, GOLD if row.get("hi") else CREAM, F11)
            y += hgt + 4
    elif mode == "play":
        t0 = a.get("t0", 0.3); gap = a.get("gap", 0.25); words = a.get("words")
        for i, k in enumerate(KINDS):
            y = 150 + i * 72
            ui.ktext(d, (8, y - 44), items[i]["name"], GOLD if a.get("hl", i) == i else CREAM, FB11)
            _mini(d, k, t, y, t0 + i * gap)
            if words and t >= a.get("words_t", 1.4) + i * 0.3:
                label(d, 244, y - 6, words[i], GOLD)
    else:
        hl = a.get("hl"); hl_t = a.get("hl_t", 0)
        for i, k in enumerate(KINDS):
            it = items[i]; ti = it.get("t", 0.3 + i * 0.6)
            if t < ti: continue
            y = 156 + i * 70; p = eout(clamp((t - ti) / 0.4))
            dim = hl is not None and t >= hl_t and hl != i
            nx = 250 - 60 * (1 - p)
            _shell(d, k, nx, y)
            ui.ktext(d, (10, y - 36), it["name"], (130, 130, 124) if dim else GOLD, FB11)
            if it.get("sub"): ui.ktext(d, (10 + FB11.getlength(it["name"]) + 6, y - 36), it["sub"], (130, 130, 124) if dim else CREAM, F11)
            if dim:
                ov = ImageDraw.Draw(im, "RGBA"); ov.rectangle([0, y - 40, W, y + 26], fill=(20, 22, 26, 150))
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "heshhit": _k(heshhit, "점착유탄 장갑판 옆 단면(왼=바깥, 오른=안쪽). hit_t(닿음, 음수=이미 붙음)→찌그러져 폭약이 퍼짐→det_t(뒤 신관 폭발)→충격파 wdur 안쪽 면까지(금색)→되튐 rdur(빨강)→scab_t 안쪽 조각·파편. args: shell, wave, scab, crack, fuze_t, out_text, in_text, top, foot"),
    "heshcut": _k(heshcut, "점착유탄 한 발 옆 단면(개략): 얇은 벽·폭약·뒤쪽 신관. args: hl=wall|fill|fuze|none, hl_t, top, foot"),
    "cradle":  _k(cradle, "구슬 진자 비유: 왼쪽 구슬이 치면 오른쪽 끝 구슬만 튀어나감. args: t0, q(4분의1 주기), left_text, right_text, mid_text, top, foot"),
    "tri3":    _k(tri3, "전차포탄 3종 비교. mode=lineup(세 탄 차례로: items[{name,sub,t}], hl+hl_t)|table(heads[3], rows[{k,v:[3칸, \\n 줄바꿈],t,hi}], gap)|play(세 줄 작은 원리 애니: t0, gap, hl, words[3], words_t). top, foot"),
}
