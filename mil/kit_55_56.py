"""55편 채프(chaffsky·chaffscope·dipole·cart·window55), 56편 백마고지 전투(hill395).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
55편: 원리 설명용 개략 그림(실제 채프 치수·발사 장치·레이더 화면과 다름).
56편: 차분한 추모 톤 개략 그림(실제 고지 모양·위령비와 다름)."""
import math, random
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD, F11, FB11
from kit import clamp, ease, eout, col
from kit_43_44 import chip_c, frame, arrow
from kit_23_24 import note
from kit_3_4 import draw_jet
from kit_33_34 import radar_icon, wave_arc

SILVER = (206, 210, 218)
SCOPE_BG, SCOPE_LN, SCOPE_HI = (8, 22, 18), (30, 74, 56), (80, 190, 120)

def mix(c1, c2, p):
    p = clamp(p); return tuple(int(c1[i] + (c2[i] - c1[i]) * p) for i in range(3))

# ---------------- 55편: 채프 ----------------
def glitter(d, cx, cy, age, t, seed, n=80, R=44, fall=7.0):
    """은빛 조각 구름: age초 지나며 퍼지고 천천히 내려옴"""
    r = random.Random(seed); g = eout(age / 1.2); rr = 4 + R * g
    cy = cy + fall * age
    for i in range(n):
        an = r.uniform(0, 2 * math.pi); dist = rr * math.sqrt(r.random())
        x = cx + math.cos(an) * dist * 1.25; y = cy + math.sin(an) * dist * 0.75 + r.uniform(-2, 2) * age
        tw = (math.sin(t * 9 + i * 1.7) + 1) / 2
        c = mix((120, 126, 140), (255, 255, 250), tw)
        if i % 9 == 0 and tw > 0.8: c = (190, 236, 255)
        d.rectangle([x, y, x + (1 if i % 3 else 2), y], fill=c)
    return cx, cy

def chaffsky(t, a):
    """하늘 옆모습: 전투기가 꽁무니에서 은빛 채프 구름을 뿌림. cam=jet(전투기 따라감: 구름이 뒤로 빠르게 멀어짐)|fixed(전투기는 오른쪽으로 떠나고 구름은 남아 천천히 내려옴).
    args: rel[초...], radar(왼쪽 아래 레이더 + 구름에서 되돌아오는 전파), time=day|dusk, top, foot"""
    dusk = a.get("time") == "dusk"
    im = ui.grad((38, 46, 82) if dusk else (64, 110, 168), (196, 140, 120) if dusk else (170, 200, 222)); d = ImageDraw.Draw(im)
    cam = a.get("cam", "jet"); V = 150
    r = random.Random(5)
    for i in range(7):  # 구름(배경)
        x0 = r.uniform(0, W + 120); y0 = r.uniform(110, 300); s = r.uniform(0.6, 1.3)
        x = (x0 - (t * V * 0.5 if cam == "jet" else 0)) % (W + 120) - 60
        c = (210, 210, 220) if not dusk else (150, 120, 130)
        for k in range(3): d.ellipse([x + k * 14 * s, y0 - 6 * s, x + k * 14 * s + 26 * s, y0 + 8 * s], fill=c)
    if cam == "jet": jx, jy = 176, 170 + math.sin(t * 1.3) * 3
    else: jx, jy = 40 + t * V * 0.55, 170 - t * 4
    rels = a.get("rel", [0.6, 1.0, 1.4])
    clouds = []
    for k, tr in enumerate(rels):
        if t < tr: continue
        age = t - tr
        if cam == "jet": cx = jx - 44 - V * 0.9 * eout(age / 1.6) * 1.6; cy = jy + 6
        else: cx = 40 + tr * V * 0.55 - 44 + 26 * eout(age / 0.8); cy = 170 - tr * 4 + 6
        clouds.append(glitter(d, cx, cy, age, t, 30 + k, n=a.get("n", 80), R=a.get("R", 40)))
        if age < 0.25: d.ellipse([cx - 4, cy - 3, cx + 4, cy + 3], fill=(255, 250, 220))
    if jx < W + 60: draw_jet(d, jx, jy, 0, 1.6, burner=0.4, t=t)
    if a.get("radar"):
        rx, ry = radar_icon(d, 30, 334)
        for k, (cx, cy) in enumerate(clouds[:2]):
            an = math.atan2(cy - ry, cx - rx); L = math.hypot(cx - rx, cy - ry)
            ph = (t * 1.2 + k * 0.4) % 1.0
            wave_arc(d, rx, ry, 10 + L * ph, an, 9, CYAN, n=2)
            wave_arc(d, cx, cy, 10 + L * ph, an + math.pi, 14, GOLD, n=2)
    frame(d, a)
    return im

def chaffscope(t, a):
    """위에서 본 둥근 레이더 화면(개념도). 비행기 점 하나가 rel_t부터 점 구름 속에 묻힘.
    args: rel_t, n, spread, q_t+q_text(어느 게 진짜? 칩), move(비행기 점이 구름을 빠져나감, [t0,t1]), top, foot"""
    im = Image.new("RGB", (W, H), SCOPE_BG); d = ImageDraw.Draw(im); cx, cy, R = 135, 228, 100
    d.ellipse([cx - R - 4, cy - R - 4, cx + R + 4, cy + R + 4], fill=(4, 12, 10), outline=(60, 90, 70), width=2)
    for k in (1 / 3, 2 / 3, 1):
        rr = R * k; d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=SCOPE_LN)
    for g in range(0, 360, 30):
        rad = math.radians(g - 90); d.line([cx, cy, cx + R * math.cos(rad), cy + R * math.sin(rad)], fill=(18, 44, 34))
    sw = (t * 120) % 360
    for k in range(12):
        g = sw - k * 2.5; rad = math.radians(g - 90); c = tuple(int(v * (1 - k / 12)) for v in SCOPE_HI)
        d.line([cx, cy, cx + R * math.cos(rad), cy + R * math.sin(rad)], fill=c)
    # 비행기 점: 오른쪽 위에서 왼쪽 아래로 천천히
    px, py = cx + 46 - t * 4, cy - 40 + t * 2.5
    mv = a.get("move")
    if mv and t > mv[0]:
        p = ease((t - mv[0]) / (mv[1] - mv[0])); px -= 50 * p; py += 30 * p
    rt = a.get("rel_t", 1.0); rnd = random.Random(11)
    n = a.get("n", 46); sp = a.get("spread", 34)
    ox, oy = cx + 46 - rt * 4, cy - 40 + rt * 2.5
    for i in range(n):
        dt = rnd.uniform(0, 0.9)
        if t < rt + dt: continue
        an = rnd.uniform(0, 2 * math.pi); dist = sp * math.sqrt(rnd.random()) * eout((t - rt - dt) / 0.8)
        x, y = ox + math.cos(an) * dist * 1.2, oy + math.sin(an) * dist * 0.9 + (t - rt) * 1.5
        flick = 0.55 + 0.45 * math.sin(t * 7 + i)
        c = tuple(int(v * flick) for v in HUD)
        s = 2 if i % 4 else 3
        d.rectangle([x - s, y - s, x + s, y + s], fill=c)
    d.rectangle([px - 3, py - 3, px + 3, py + 3], fill=HUD)
    if mv and t > mv[0] + 0.3 and a.get("real_text"):
        d.rectangle([px - 6, py - 6, px + 6, py + 6], outline=GOLD); note(d, px + 8, py - 6, a["real_text"], GOLD)
    if a.get("q_t") is not None and t >= a["q_t"]:
        chip_c(d, 122, a.get("q_text", "어느 게 진짜?"), GOLD)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=CREAM)
    if not a.get("foot"): a = dict(a, foot="개념도 · 실제 화면 아님")
    frame(d, a)
    return im

def sine(d, x0, x1, y, lam, amp, ph, c, w=2):
    pts = [(x, y - amp * math.sin(2 * math.pi * (x - x0) / lam - ph)) for x in range(int(x0), int(x1) + 1, 2)]
    d.line(pts, fill=c, width=w)

def bracket(d, x0, x1, y, text, c):
    d.line([x0, y, x1, y], fill=c); d.line([x0, y - 4, x0, y + 4], fill=c); d.line([x1, y - 4, x1, y + 4], fill=c)
    if text: note(d, (x0 + x1) / 2 - ui.F11.getlength(text) / 2 - 3, y + 6, text, c)

def strip(d, x0, x1, y, glow=0.0, t=0.0):
    c = mix(SILVER, (255, 250, 200), glow)
    if glow > 0:
        for rr, f in ((7, 0.25), (4, 0.5)):
            d.rectangle([x0 - rr, y - rr, x1 + rr, y + 2 + rr], fill=mix((14, 18, 32), GOLD, f * glow))
    d.rectangle([x0, y, x1, y + 2], fill=c, outline=INK)

def dipole(t, a):
    """반파장 원리(개략): 위에 레이더 전파(사인파), 아래 은박 조각.
    mode=fit(fit_t에 파장·절반 괄호, 조각이 절반 길이와 맞춰짐)|ring(조각이 울리며 사방으로 전파를 되쏨, t0)|compare(짧은·절반·긴 조각 셋, 절반만 크게 빛남).
    args: lam(px), wave_text, half_text, strip_text, top, foot"""
    im = ui.grad((12, 16, 30), (28, 34, 58)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "fit"); lam = a.get("lam", 150); ph = t * 6
    x0 = 60
    if mode != "ring":
        sine(d, 0, W, 170, lam, 22, ph, CYAN)
        note(d, 6, 124, a.get("wave_text", "레이더 전파"), CYAN)
    if mode == "fit":
        ft = a.get("fit_t", 0.8)
        if t >= ft:
            k = ease((t - ft) / 0.6)
            bracket(d, x0, x0 + lam * k, 208, a.get("lam_text", "파장 1개") if k >= 1 else "", CREAM)
        if t >= ft + 1.0:
            k = ease((t - ft - 1.0) / 0.6)
            bracket(d, x0, x0 + lam / 2 * k, 246, a.get("half_text", "절반") if k >= 1 else "", GOLD)
        if t >= ft + 1.8:
            k = ease((t - ft - 1.8) / 0.7); y = 330 - (330 - 284) * k
            strip(d, x0, x0 + lam / 2, y, glow=0.0)
            if k >= 1 and a.get("strip_text"): note(d, x0 + lam / 2 + 10, 278, a["strip_text"], SILVER)
    elif mode == "ring":
        cx, cy = 135, 230; L = lam / 2; t0 = a.get("t0", 0.5)
        sine(d, 0, cx - 10, 230, lam * 0.5, 12, ph, CYAN)
        note(d, 6, 196, a.get("wave_text", "레이더 전파"), CYAN)
        on = t >= t0; g = 0.5 + 0.5 * math.sin(t * 14) if on else 0
        strip(d, cx - L / 2, cx + L / 2, cy - 1, glow=g)
        if on:
            for i in range(3):  # 조각 안 전자가 양끝으로 오감(개념)
                ex = cx + (L / 2 - 4) * math.sin(t * 14 + i * 2.1)
                d.rectangle([ex - 1, cy - 1, ex + 1, cy + 1], fill=RED)
            for k in range(4):
                rr = ((t - t0) * 50 + k * 26) % 104 + 8
                for side in (-1, 1):
                    d.arc([cx - rr, cy - rr * 0.8, cx + rr, cy + rr * 0.8], 90 * side - 50 + (0 if side > 0 else 180), 90 * side + 50 + (0 if side > 0 else 180), fill=mix(GOLD, (20, 24, 40), rr / 112), width=2)
            if t >= t0 + 0.8 and a.get("back_text"): chip_c(d, 128, a["back_text"], GOLD)
    elif mode == "compare":
        rows = [(0.22, a.get("short_text", "너무 짧음")), (0.5, a.get("half_text", "절반 길이")), (0.85, a.get("long_text", "너무 긺"))]
        for i, (f, txt) in enumerate(rows):
            y = 232 + i * 36; L = lam * f; hit = i == 1
            on = t >= 0.6 + i * 0.4
            g = (0.6 + 0.4 * math.sin(t * 12)) if (hit and on) else (0.12 if on else 0)
            strip(d, 40, 40 + L, y, glow=g)
            if on: note(d, 40 + L + 10, y - 6, txt, GOLD if hit else (150, 156, 166))
    frame(d, a)
    return im

def cart(t, a):
    """채프 카트리지 옆 단면(개략): 뒤에 작은 화약, 피스톤, 안에 꽉 찬 은빛 섬유. fire_t에 화약이 피스톤을 밀어 섬유가 쏟아져 나와 구름.
    args: fire_t, count_text(칩), charge_text, piston_text, fiber_text, top, foot"""
    im = ui.grad((18, 22, 36), (40, 46, 66)); d = ImageDraw.Draw(im)
    x0, x1, y0, y1 = 36, 166, 196, 250
    ft = a.get("fire_t", 2.0); p = ease((t - ft) / 0.5) if t >= ft else 0
    d.rectangle([x0 - 4, y0 - 4, x1, y1 + 4], fill=(70, 74, 82), outline=INK)
    d.rectangle([x0, y0, x1, y1], fill=(24, 26, 32))
    pxp = x0 + 14 + p * (x1 - x0 - 26)
    d.rectangle([x0, y0 + 4, x0 + 12, y1 - 4], fill=RED if t < ft else mix(RED, (255, 230, 150), 1 - clamp((t - ft) / 0.4)))
    if t >= ft and t < ft + 0.4:
        d.ellipse([x0 - 6, (y0 + y1) / 2 - 20, x0 + 30, (y0 + y1) / 2 + 20], fill=(255, 220, 140))
    d.rectangle([pxp, y0 + 2, pxp + 8, y1 - 2], fill=(150, 154, 160), outline=INK)
    r = random.Random(2)
    for i in range(90):
        fx = r.uniform(0, 1); fy = r.uniform(y0 + 4, y1 - 4)
        x = pxp + 10 + fx * (x1 - pxp - 12)
        if x > x1 - 2: continue
        tw = (math.sin(t * 6 + i) + 1) / 2
        d.line([x, fy, x + 6, fy], fill=mix((150, 156, 168), (240, 244, 250), tw))
    if t >= ft:  # 쏟아져 나와 퍼짐
        age = t - ft
        glitter(d, x1 + 50 + 20 * eout(age / 1.0), (y0 + y1) / 2, age, t, 8, n=120, R=60, fall=4.0)
    if a.get("charge_text"): note(d, x0 - 4, y1 + 12, a["charge_text"], RED)
    if a.get("piston_text") and t < ft + 0.6: note(d, x0 + 16, y0 - 22, a["piston_text"], (180, 184, 190))
    if a.get("fiber_text") and t < ft: note(d, x0 + 60, y1 + 12, a["fiber_text"], SILVER)
    if a.get("count_text") and t >= a.get("count_t", 0.6): chip_c(d, 128, a["count_text"], GOLD)
    frame(d, a)
    return im

def window55(t, a):
    """2차대전 '윈도우' 조각(개략): 검은 종이 + 알루미늄박 띠, 자로 크기 표시. mode=strip(flip_t에 뒤집어 은박 면)|bundle(묶음에서 조각이 흩어져 천천히 떨어짐).
    args: size_text, paper_text, foil_text, top, foot"""
    im = ui.grad((54, 48, 40), (34, 30, 26)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "strip")
    if mode == "strip":
        x0, x1, y = 28, 242, 206
        ft = a.get("flip_t", 1.6); fl = t >= ft
        k = abs(math.cos(clamp((t - ft) / 0.5) * math.pi)) if ft <= t < ft + 0.5 else 1
        h = 16 * k
        d.rectangle([x0, y - h / 2, x1, y + h / 2], fill=(230, 232, 236) if (fl and t >= ft + 0.25) else (20, 20, 24), outline=INK)
        if fl and t >= ft + 0.5:
            for x in range(x0 + 6, x1, 14): d.line([x, y - 6, x + 6, y - 6], fill=(255, 255, 255))
        for i in range(0, 28):  # 자(cm 눈금 개략)
            x = x0 + (x1 - x0) * i / 27
            d.line([x, 240, x, 246 if i % 5 else 252], fill=CREAM)
        d.line([x0, 240, x1, 240], fill=CREAM)
        if a.get("size_text"): note(d, (x0 + x1) / 2 - 40, 260, a["size_text"], GOLD)
        if not fl and a.get("paper_text"): note(d, x0, 172, a["paper_text"], CREAM)
        if fl and t >= ft + 0.5 and a.get("foil_text"): note(d, x0, 172, a["foil_text"], SILVER)
    else:
        r = random.Random(4)
        d.rectangle([110, 120, 160, 150], fill=(40, 36, 30), outline=INK)
        for i in range(60):
            st = r.uniform(0.2, 2.5)
            if t < st: continue
            age = t - st
            x = 135 + r.uniform(-1, 1) * 100 * eout(age / 1.5) + math.sin(t * 2 + i) * 6
            y = 150 + 26 * age + r.uniform(0, 30)
            if y > 340: continue
            ang = math.sin(t * 3 + i) * 0.8; L = 7
            c = (230, 232, 236) if math.sin(t * 5 + i) > 0 else (24, 24, 28)
            d.line([x - L * math.cos(ang), y - L * math.sin(ang), x + L * math.cos(ang), y + L * math.sin(ang)], fill=c, width=2)
    frame(d, a)
    return im

# ---------------- 56편: 백마고지(추모 톤) ----------------
def hill_shape(x):
    """가운데 볼록한 고지 능선 높이(y). 개략"""
    return 210 + 0.0042 * (x - 140) ** 2 + 6 * math.sin(x / 17) - 30 * math.exp(-((x - 140) / 40) ** 2)

def hill395(t, a):
    """철원 들판 위 고지 옆모습(개략, 추모 톤). mode=calm(가을 숲)|shell(먼 섬광·연기, 숲이 점점 사라짐 bare[t0,t1])|bare(하얗게 벗겨진 능선)|today(지금: 고요한 들판 + 앞쪽 위령비, bow_t).
    args: bare[t0,t1], height_t+height_text(점선 높이 자), plain(앞 들판), top, foot"""
    mode = a.get("mode", "calm")
    if mode == "shell": im = ui.grad((40, 40, 50), (110, 98, 92))
    elif mode == "today": im = ui.grad((120, 140, 170), (206, 206, 200))
    elif mode == "bare": im = ui.grad((70, 72, 84), (150, 144, 136))
    else: im = ui.grad((90, 110, 150), (210, 180, 150))
    d = ImageDraw.Draw(im)
    # 먼 능선
    d.polygon([(0, 214)] + [(x, 206 + 8 * math.sin(x / 31 + 1)) for x in range(0, W + 6, 6)] + [(W, 346), (0, 346)], fill=(96, 98, 108) if mode != "today" else (130, 140, 150))
    bp = 0.0
    if mode == "shell":
        b = a.get("bare", [0.5, 4.0]); bp = clamp((t - b[0]) / (b[1] - b[0]))
    if mode == "bare": bp = 1.0
    green = (92, 104, 60) if mode != "today" else (84, 110, 70)
    autumn = (150, 104, 56)
    base = mix(mix(green, autumn, 0.5), (214, 208, 194), bp)
    pts = [(0, 346)] + [(x, hill_shape(x)) for x in range(0, W + 4, 4)] + [(W, 346)]
    d.polygon(pts, fill=base)
    r = random.Random(17)
    for i in range(140):  # 나무 점: bp만큼 사라짐
        x = r.uniform(0, W); y0 = hill_shape(x); y = r.uniform(y0 + 2, 300)
        if r.random() < bp: continue
        c = mix((60, 74, 40), (120, 70, 36), r.random() * 0.6) if mode != "today" else (56, 84, 52)
        d.rectangle([x, y - 2, x + 2, y], fill=c)
    if bp > 0.5:  # 벗겨진 흙 줄무늬
        for i in range(30):
            x = r.uniform(40, 240); y = hill_shape(x) + r.uniform(4, 40)
            d.line([x, y, x + r.uniform(6, 16), y + r.uniform(-2, 2)], fill=mix(base, (240, 236, 224), (bp - 0.5) * 1.4))
    if mode == "shell":  # 먼 섬광·연기(흐릿하게)
        rnd = random.Random(9)
        for i in range(8):
            ft = rnd.uniform(0, 2.4); x = rnd.uniform(60, 220)
            q = (t - ft) % 2.4
            if 0 <= q < 1.6:
                y = hill_shape(x) - 4
                if q < 0.2:
                    k = 1 - q / 0.2
                    d.ellipse([x - 10, y - 8, x + 10, y + 4], fill=mix(base, (230, 190, 140), 0.7 * k))
                rr = 6 + q * 14
                d.ellipse([x - rr, y - rr * 1.4 - q * 10, x + rr, y - q * 10], fill=mix((110, 106, 104), (150, 146, 140), q / 1.6))
    # 앞 들판(철원평야)
    d.rectangle([0, 300, W, 346], fill=(124, 112, 70) if mode != "today" else (130, 140, 90))
    for y in range(306, 346, 8): d.line([0, y, W, y], fill=(110, 98, 60) if mode != "today" else (118, 128, 80))
    if mode == "today":
        mx = 206  # 위령비(개략)
        d.rectangle([mx - 22, 318, mx + 22, 330], fill=(150, 150, 146), outline=INK)
        d.polygon([(mx - 8, 318), (mx + 8, 318), (mx + 5, 236), (mx, 226), (mx - 5, 236)], fill=(196, 196, 190), outline=INK)
        for k, fx in enumerate((-16, -10, 10, 16)):
            d.ellipse([mx + fx - 3, 314, mx + fx + 3, 320], fill=(236, 232, 214))
        bt = a.get("bow_t")
        if bt is not None:
            bw = clamp((t - bt) / 0.8) if t >= bt else 0
            if t > bt + 2.4: bw = max(0, 1 - (t - bt - 2.4) / 0.8)
            for i, x in enumerate((90, 120, 150)):
                y = 334; c = (60, 58, 62); hy = y - 26 + bw * 12
                d.rectangle([x - 5, y - 14, x + 5, y], fill=c)
                d.polygon([(x - 5, y - 14), (x + 5, y - 14), (x + 4, hy + 6), (x - 4, hy + 6)], fill=c)
                d.ellipse([x - 4, hy - 2, x + 4, hy + 6], fill=c)
    ht = a.get("height_t")
    if ht is not None and t >= ht:
        k = ease((t - ht) / 0.8); top_y = hill_shape(140); yy = 300 - (300 - top_y) * k
        for y in range(int(yy), 300, 6): d.line([226, y, 226, y + 3], fill=GOLD)
        d.line([220, 300, 232, 300], fill=GOLD); d.line([220, yy, 232, yy], fill=GOLD)
        d.line([150, top_y, 220, top_y], fill=(200, 180, 120))
        if k >= 1 and a.get("height_text"): note(d, 178, top_y - 22, a["height_text"], GOLD)
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "chaffsky":   _k(chaffsky, "하늘 옆모습: 전투기가 은빛 채프 구름을 뿌림. args: cam=jet|fixed(구름은 남고 전투기는 떠남), rel[초], n, R, radar(레이더+되돌아오는 전파), time=day|dusk, top, foot"),
    "chaffscope": _k(chaffscope, "둥근 레이더 화면(개념도): 비행기 점이 rel_t부터 점 구름에 묻힘. args: rel_t, n, spread, q_t+q_text, move[t0,t1]+real_text(빠져나가는 진짜), top, foot"),
    "dipole":     _k(dipole, "반파장 원리(개략): mode=fit(fit_t, lam_text, half_text, strip_text)|ring(t0, back_text: 조각이 울리며 되쏨)|compare(short_text, half_text, long_text), lam, wave_text, top, foot"),
    "cart":       _k(cart, "채프 카트리지 단면(개략): 화약·피스톤·섬유, fire_t에 쏟아져 구름. args: count_text+count_t, charge_text, piston_text, fiber_text, top, foot"),
    "window55":   _k(window55, "2차대전 윈도우 조각(개략): mode=strip(flip_t, size_text, paper_text, foil_text)|bundle(흩어져 떨어짐), top, foot"),
    "hill395":    _k(hill395, "철원 들판 위 고지 옆모습(추모 톤): mode=calm|shell(bare[t0,t1] 숲이 사라짐, 먼 섬광·연기)|bare|today(위령비, bow_t), height_t+height_text, top, foot"),
}
