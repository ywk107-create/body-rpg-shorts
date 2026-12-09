"""83편 사격장 귀마개(shooter·cochlea·headtop·plugroll·earcut·cupcheck), 84편 오두산 통일전망대(oduview·oduhill).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
모두 이해를 돕는 개략 그림(실제 귀 구조·건물·풍경과 다름, 군 상징 없음). 글자는 270x480 프레임에 F11/FB11/FB22로 직접 찍음."""
import math, random
from PIL import ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, F11, FB11, FB22
from kit import clamp, ease, eout, col
from kit_43_44 import frame, arrow
from kit_73_74 import label
from kit_77_78 import keyval, dashed

GREEN = (120, 220, 130)
ORANGE = (236, 140, 60)
SKIN, SKIN_D, SKIN_L = (222, 178, 146), (186, 140, 112), (238, 200, 172)
GUN, GUN_D = (58, 62, 60), (36, 38, 36)
STOCK = (96, 72, 52)
PLUG, PLUG_D = (240, 150, 70), (200, 110, 40)
UNIF, UNIF_D = (92, 104, 72), (64, 74, 50)

def ctext(d, y, s, c=CREAM, font=FB11):
    ui.ktext(d, ((W - font.getlength(s)) / 2, y), s, c, font)

def on(t, k): return k is not None and t >= k

def rings(d, x, y, t, t0, c=(250, 230, 160), n=3, sp=90, life=1.2, arc=None):
    """소리 고리(t0부터 퍼짐)"""
    if t0 is None or t < t0: return
    for i in range(n):
        dt = t - t0 - i * 0.12
        if 0 <= dt < life:
            r = 6 + dt * sp; cc = tuple(int(v * (1 - dt / life) + 30 * dt / life) for v in c)
            if arc: d.arc([x - r, y - r, x + r, y + r], arc[0], arc[1], fill=cc, width=2)
            else: d.ellipse([x - r, y - r, x + r, y + r], outline=cc, width=2)

# ── 83편 사격장 귀마개 ──
def range_bg(t):
    im = ui.grad((150, 170, 186), (196, 204, 206)); d = ImageDraw.Draw(im)
    ui.mountains(d, 230, (128, 146, 132), 3, 20)
    d.rectangle([0, 262, W, 345], fill=(150, 140, 112)); d.line([0, 262, W, 262], fill=(118, 108, 84), width=2)
    for x in (226, 252):  # 먼 표적
        d.rectangle([x, 226, x + 14, 246], fill=(236, 232, 220), outline=INK); d.ellipse([x + 4, 232, x + 10, 240], outline=RED)
        d.line([x + 7, 246, x + 7, 262], fill=INK)
    return im, d

def shooter(d, x, y, plug=False, flash=0.0, ear=None):
    """선 자세 사수 옆모습(오른쪽을 봄, 상징 없음). (x,y)=발. ear: 귀 강조 색"""
    d.rectangle([x - 14, y - 56, x - 4, y], fill=UNIF_D); d.rectangle([x + 2, y - 56, x + 12, y], fill=UNIF_D)
    d.rounded_rectangle([x - 18, y - 116, x + 14, y - 52], radius=6, fill=UNIF, outline=INK)
    hx, hy = x + 2, y - 136
    d.ellipse([hx - 14, hy - 16, hx + 14, hy + 16], fill=SKIN, outline=INK)
    d.chord([hx - 16, hy - 20, hx + 16, hy + 8], 180, 360, fill=UNIF_D, outline=INK)  # 모자
    d.rectangle([hx + 7, hy - 2, hx + 9, hy + 1], fill=INK)  # 눈
    # 소총(오른쪽으로)
    d.polygon([(x - 6, y - 106), (x + 22, y - 112), (x + 22, y - 100), (x - 2, y - 94)], fill=STOCK, outline=INK)
    d.rectangle([x + 22, y - 114, x + 78, y - 106], fill=GUN, outline=INK)
    d.rectangle([x + 78, y - 112, x + 106, y - 109], fill=GUN_D)
    d.rectangle([x + 40, y - 106, x + 46, y - 94], fill=GUN_D)
    d.rounded_rectangle([x + 6, y - 112, x + 30, y - 100], radius=4, fill=UNIF, outline=INK)  # 팔
    ex, ey = hx - 4, hy + 2
    d.ellipse([ex - 4, ey - 6, ex + 4, ey + 6], fill=SKIN_D, outline=INK)
    if plug: d.ellipse([ex - 3, ey - 3, ex + 3, ey + 3], fill=PLUG, outline=INK)
    if ear: d.ellipse([ex - 9, ey - 11, ex + 9, ey + 11], outline=ear, width=2)
    if flash > 0:
        mx, my = x + 108, y - 110; r = 4 + 10 * flash
        d.polygon([(mx, my - r * 0.6), (mx + r * 1.6, my), (mx, my + r * 0.6)], fill=(255, 230, 140))
        d.ellipse([mx - r * 0.5, my - r * 0.5, mx + r * 0.5, my + r * 0.5], fill=(255, 250, 220))
    return (ex, ey), (x + 108, y - 110)

def shooter_scene(t, a):
    im, d = range_bg(t)
    fires = a.get("fire", [])
    last = max([f for f in fires if f <= t], default=None)
    fl = clamp(1 - (t - last) / 0.12) if last is not None else 0
    (ex, ey), (mx, my) = shooter(d, 70, 300, plug=a.get("plug", False), flash=fl,
                                 ear=RED if on(t, a.get("ear_t")) and int((t - a["ear_t"]) * 3) % 2 == 0 else None)
    for f in fires: rings(d, mx, my, t, f, n=a.get("ring", 3))
    if on(t, a.get("ear_t")) and a.get("ear_text"): label(d, ex, ey - 40, a["ear_text"], RED)
    if on(t, a.get("db_t")):
        k = eout((t - a["db_t"]) / 0.3)
        s = a.get("db_text", "")
        ui.ktext(d, (W - 12 - FB22.getlength(s) * k, 120), s, GOLD, FB22)
        if a.get("db_sub"): ui.ktext(d, (W - 12 - F11.getlength(a["db_sub"]), 150), a["db_sub"], CREAM, F11)
    frame(d, a)
    return im

def cochlea(t, a):
    """달팽이관 개략: 왼쪽 나선 + 오른쪽 확대창(작은 털 줄). hit_t에 큰 소리 → 털 꺾임(일부 그대로 남음)"""
    im = ui.grad((44, 36, 48), (22, 18, 26)); d = ImageDraw.Draw(im)
    cx, cy = 78, 210
    pts = []
    for i in range(160):
        an = i / 160 * math.pi * 5.2; r = 58 - i * 0.33
        pts.append((cx + r * math.cos(an), cy + r * math.sin(an)))
    d.line(pts, fill=(236, 170, 170), width=9); d.line(pts, fill=(196, 110, 120), width=3)
    if a.get("snail_text"): label(d, cx, 284, a["snail_text"], CREAM)
    # 확대창
    bx0, by0, bx1, by1 = 142, 140, 262, 292
    d.rectangle([bx0, by0, bx1, by1], fill=(30, 26, 36), outline=CREAM)
    d.line([cx + 40, cy - 20, bx0, by0], fill=(120, 110, 130)); d.line([cx + 40, cy - 10, bx0, by1], fill=(120, 110, 130))
    d.rectangle([bx0 + 4, 250, bx1 - 4, 262], fill=(180, 100, 110))
    hit = a.get("hit_t"); rnd = random.Random(2)
    bent = [rnd.random() < a.get("broken", 0.5) for _ in range(12)]
    for i in range(12):
        x = bx0 + 10 + i * 9.5
        k = 0.0
        if on(t, hit):
            dt = t - hit
            k = clamp(dt / 0.15) if dt < 0.6 or bent[i] else clamp(1 - (dt - 0.6) / 0.4)
        lean = k * 10; c = RED if (bent[i] and on(t, hit) and t - hit > 0.6) else (240, 220, 160)
        d.line([x, 250, x + lean, 214 + k * 10], fill=c, width=2)
        d.ellipse([x + lean - 2, 211 + k * 10, x + lean + 2, 215 + k * 10], fill=c)
    if a.get("box_text"): label(d, (bx0 + bx1) / 2, by0 + 6, a["box_text"], CYAN)
    if on(t, hit):
        rings(d, bx0 - 10, 230, t, hit, c=(250, 230, 160), n=3, sp=70, life=0.8, arc=(-60, 60))
        if a.get("hit_text") and t >= hit + 0.8: label(d, (bx0 + bx1) / 2, 272, a["hit_text"], RED)
    frame(d, a)
    return im

def headtop(t, a):
    """위에서 본 사수 머리+소총(개략, 위=앞). 오른쪽 어깨에 개머리판, 총구 앞. 소리 고리가 퍼지고 왼쪽 귀 강조"""
    im = ui.grad((60, 70, 64), (40, 46, 42)); d = ImageDraw.Draw(im)
    hx, hy = 135, 262
    d.ellipse([hx - 70, hy + 8, hx + 70, hy + 58], fill=UNIF, outline=INK)  # 어깨
    d.ellipse([hx - 26, hy - 30, hx + 26, hy + 30], fill=(70, 56, 44), outline=INK)  # 머리(위에서)
    d.polygon([(hx - 8, hy - 30), (hx + 8, hy - 30), (hx, hy - 40)], fill=SKIN, outline=INK)  # 코
    # 소총: 오른쪽 어깨 → 앞
    gx = hx + 22
    d.rectangle([gx - 5, hy - 10, gx + 5, hy + 30], fill=STOCK, outline=INK)
    d.rectangle([gx - 4, 130, gx + 4, hy - 10], fill=GUN, outline=INK)
    mx, my = gx, 128
    L, R = (hx - 28, hy), (hx + 28, hy)
    for (ex, ey) in (L, R): d.ellipse([ex - 5, ey - 9, ex + 5, ey + 9], fill=SKIN_D, outline=INK)
    fires = a.get("fire", [])
    for f in fires: rings(d, mx, my, t, f, n=3, sp=110, life=1.4)
    last = max([f for f in fires if f <= t], default=None)
    if last is not None and t - last < 0.12: d.ellipse([mx - 8, my - 12, mx + 8, my + 4], fill=(255, 240, 180))
    ht = a.get("hl_t")
    if on(t, ht):
        if int((t - ht) * 3) % 2 == 0: d.ellipse([L[0] - 12, L[1] - 15, L[0] + 12, L[1] + 15], outline=RED, width=2)
        label(d, L[0] - 6, L[1] + 22, a.get("left_text", "왼쪽 귀"), RED)
        if a.get("right_text"): label(d, R[0] + 26, R[1] + 22, a["right_text"], (170, 176, 186))
    if a.get("muzzle_text"): label(d, mx + 30, my + 2, a["muzzle_text"], GOLD)
    frame(d, a)
    return im

def plugroll(t, a):
    """폼 귀마개 굴리기(개략): 두 손가락 사이에서 굵은 원통 → 가는 '뱀' 모양. roll[t0,t1]"""
    im = ui.grad((60, 66, 80), (34, 38, 48)); d = ImageDraw.Draw(im)
    r0, r1 = a.get("roll", [0.5, 2.5]); k = ease(clamp((t - r0) / max(0.01, r1 - r0)))
    cx, cy = 135, 214
    w = 30 - 18 * k; h = 40 + 14 * k
    wob = math.sin(t * 14) * 3 * (1 if r0 <= t <= r1 else 0)
    d.rounded_rectangle([cx - w / 2 + wob, cy - h / 2, cx + w / 2 + wob, cy + h / 2], radius=int(w / 2), fill=PLUG, outline=INK)
    for i in range(3): d.line([cx - w / 2 + 3 + wob, cy - h / 2 + 10 + i * 12, cx + w / 2 - 3 + wob, cy - h / 2 + 12 + i * 12], fill=PLUG_D)
    # 손가락(엄지·검지)
    for s in (-1, 1):
        fx = cx + s * (w / 2 + 16) + wob * s
        d.rounded_rectangle([fx - 14, cy - 26, fx + 14, cy + 40], radius=12, fill=SKIN, outline=INK)
        d.rounded_rectangle([fx - 9, cy - 22, fx + 9, cy - 4], radius=6, fill=SKIN_L)
    if r0 <= t <= r1:
        arrow(d, cx - 40, 280, cx + 40, 280, CREAM); arrow(d, cx + 40, 290, cx - 40, 290, CREAM)
    if t >= r1 and a.get("done_text"): label(d, cx, 150, a["done_text"], GOLD)
    if a.get("step"): ui.chip(d, (10, 126), a["step"], GOLD)
    frame(d, a)
    return im

def earcut(t, a):
    """귀 옆 단면(개략, 왼쪽=바깥). 귓바퀴·꺾인 귓길·고막. mode=pull(pull[t0,t1] 귓바퀴 위·뒤로 → 귓길 곧게)|insert(go[t0,t1] 귀마개 들어감, grow[t0,t1] 부풀어 막음, finger)|sound(소리 고리가 고막에: plug 여부)
    args: step(왼쪽 위 칩), chip+chip_t, voice_t+voice_text(내 목소리 먹먹), top, foot"""
    im = ui.grad((74, 60, 58), (46, 36, 36)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "pull")
    d.rectangle([96, 110, W, 345], fill=SKIN_D)  # 머리 속(단면)
    d.rectangle([96, 110, 100, 345], fill=SKIN)
    p = 0.0
    if mode == "pull": p = ease(clamp((t - a.get("pull", [0.4, 1.6])[0]) / max(0.01, a.get("pull", [0.4, 1.6])[1] - a.get("pull", [0.4, 1.6])[0])))
    else: p = 1.0 if a.get("straight", True) else 0.0
    # 귓바퀴(바깥, 왼쪽)
    up = p * 14
    d.polygon([(98, 160 - up), (62, 150 - up), (50, 190 - up * 0.6), (60, 250), (84, 288), (98, 280)], fill=SKIN, outline=INK)
    # 귓길: 입구(100,226) → 꺾임 → 고막(220)
    bend = (1 - p) * 22
    y0 = 226
    pts_top = [(100, y0 - 12), (150, y0 - 12 - bend), (220, y0 - 12)]
    pts_bot = [(100, y0 + 12), (150, y0 + 12 - bend), (220, y0 + 12)]
    poly = []
    for i in range(21):
        s = i / 20; x = 100 + 120 * s; yy = y0 - bend * math.sin(math.pi * clamp(s * 1.1))
        poly.append((x, yy))
    top = [(x, y - 13) for x, y in poly]; bot = [(x, y + 13) for x, y in poly]
    d.polygon(top + bot[::-1], fill=(40, 22, 24), outline=INK)
    d.line([222, y0 - 18, 222, y0 + 18], fill=(240, 220, 200), width=3)  # 고막
    if a.get("drum_text"): label(d, 238, y0 + 26, a["drum_text"], CREAM)
    if mode == "pull":
        if a.get("pull", [0, 0])[0] <= t: arrow(d, 64, 140, 88, 112, GOLD, w=3)
        d.rounded_rectangle([40, 118 - up, 74, 140 - up], radius=8, fill=SKIN_L, outline=INK)  # 당기는 손가락
        if t >= a.get("pull", [0.4, 1.6])[1] and a.get("straight_text"): label(d, 160, y0 + 30, a["straight_text"], GOLD)
    plug_x = None; ph = 0
    if mode in ("insert", "sound") and a.get("plug", True):
        g0, g1 = a.get("go", [0.3, 1.2]); k = ease(clamp((t - g0) / max(0.01, g1 - g0)))
        r0, r1 = a.get("grow", [g1 + 0.2, g1 + 2.0]); gk = ease(clamp((t - r0) / max(0.01, r1 - r0)))
        if mode == "sound": k, gk = 1.0, 1.0
        plug_x = 30 + k * 82; ph = 7 + gk * 6
        d.rounded_rectangle([plug_x, y0 - ph, plug_x + 46, y0 + ph], radius=int(ph), fill=PLUG, outline=INK)
        if mode == "insert" and a.get("finger", True) and t >= g0:
            fx = plug_x - 26
            d.rounded_rectangle([fx, y0 - 14, fx + 30, y0 + 14], radius=12, fill=SKIN_L, outline=INK)
        if mode == "insert" and r0 <= t:
            if a.get("count_text"):
                n = min(int((t - r0) / max(0.01, r1 - r0) * a.get("count", 20)), a.get("count", 20))
                label(d, 160, 140, a["count_text"].format(n=n), GOLD)
    if mode == "sound":
        blocked = a.get("plug", True)
        for i in range(3):
            dt = (t * 0.9 + i / 3) % 1.0; x = 10 + dt * (120 if blocked else 210)
            c = (250, 230, 160) if not blocked or x < 100 else (140, 130, 110)
            d.arc([x - 20, y0 - 30, x + 10, y0 + 30], -60, 60, fill=c, width=2)
        if blocked: d.line([plug_x + 50, y0 - 8, plug_x + 64, y0 + 8], fill=GREEN, width=2)
    if on(t, a.get("voice_t")):
        bx, by = 70, 302
        d.rounded_rectangle([bx - 54, by - 12, bx + 54, by + 12], radius=8, fill=(240, 236, 220), outline=INK)
        s = a.get("voice_text", "웅웅…")
        ui.ktext(d, (bx - F11.getlength(s) / 2, by - 6), s, INK, F11, None)
    if a.get("step"): ui.chip(d, (10, 126), a["step"], GOLD)
    if on(t, a.get("chip_t")) and a.get("chip"): label(d, 170, 300, a["chip"], a.get("chip_color") and col(a["chip_color"]) or GREEN)
    frame(d, a)
    return im

def cupcheck(t, a):
    """앞에서 본 얼굴(개략)이 두 손으로 귀를 감쌈(cup_t). 소리 막대 두 개: 손 떼면/감싸면. args: louder(true=감싸면 훨씬 조용 → 다시 끼기), left_text, right_text, verdict+verdict_t"""
    im = ui.grad((60, 66, 80), (34, 38, 48)); d = ImageDraw.Draw(im)
    cx, cy = 135, 200
    d.rounded_rectangle([cx - 46, cy + 40, cx + 46, cy + 120], radius=16, fill=UNIF, outline=INK)
    d.ellipse([cx - 34, cy - 44, cx + 34, cy + 40], fill=SKIN, outline=INK)
    d.rectangle([cx - 14, cy - 6, cx - 9, cy - 2], fill=INK); d.rectangle([cx + 9, cy - 6, cx + 14, cy - 2], fill=INK)
    d.line([cx - 8, cy + 18, cx + 8, cy + 18], fill=INK)
    for s in (-1, 1): d.ellipse([cx + s * 34 - 6, cy - 10, cx + s * 34 + 6, cy + 10], fill=SKIN_D, outline=INK)
    k = ease(clamp((t - a.get("cup_t", 0.6)) / 0.5))
    for s in (-1, 1):
        hx = cx + s * (80 - 38 * k); hy = cy + 60 - 60 * k
        d.rounded_rectangle([hx - 14, hy - 22, hx + 14, hy + 22], radius=10, fill=SKIN_L, outline=INK)
    # 소리 막대
    y = 300; full = a.get("louder", True)
    lv = 1.0 - k * (0.55 if full else 0.08)
    d.rectangle([84, y, 234, y + 10], outline=CREAM)
    d.rectangle([85, y + 1, 85 + 148 * lv, y + 9], fill=GOLD if lv > 0.6 else GREEN)
    ui.ktext(d, (10, y - 1), "들리는 소리", CREAM, F11)
    if on(t, a.get("verdict_t")) and a.get("verdict"): label(d, cx, 140, a["verdict"], col(a.get("verdict_color"), RED))
    frame(d, a)
    return im

# ── 84편 오두산 통일전망대 ──
def far_shore(d, y, t, village=True, seed=3, s=1.0):
    ui.mountains(d, y - 26, (120, 134, 128), seed, 16)
    d.rectangle([0, y - 8, W, y + 4], fill=(132, 150, 110))
    rnd = random.Random(seed)
    for i in range(14):  # 들판 줄
        x = rnd.uniform(0, W); d.line([x, y - 4, x + rnd.uniform(14, 40), y - 4], fill=(150, 166, 120))
    if village:
        for i in range(7):
            x = 40 + i * 30 + rnd.uniform(-6, 6); w = 8 * s
            d.rectangle([x, y - 14 * s, x + w, y - 8], fill=(214, 210, 196), outline=(90, 90, 84))
            d.polygon([(x - 1, y - 14 * s), (x + w / 2, y - 18 * s), (x + w + 1, y - 14 * s)], fill=(140, 92, 80))

def oduview(t, a):
    """전망대에서 본 풍경(개략, 낮). mode=north(강 건너 북쪽: 들판·마을·먼 산)|scope(망원경 원 시야 확대)|south(남쪽 먼 도시·높은 건물)
    args: dist_t+dist_text(강 폭 괄호), far_t+far_text(먼 산 화살표), shore_t+shore_text, people(관람객 수), city_t+city_text, top, foot"""
    im = ui.grad((150, 186, 214), (214, 226, 232)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "north")
    if mode == "scope":
        im2 = ui.grad((150, 186, 214), (214, 226, 232)); d2 = ImageDraw.Draw(im2)
        d2.rectangle([0, 250, W, 345], fill=(110, 140, 150))
        ui.mountains(d2, 170, (110, 124, 120), 9, 26)
        d2.rectangle([0, 200, W, 250], fill=(132, 150, 110))
        rnd = random.Random(5)
        for i in range(6):
            x = 30 + i * 38; d2.rectangle([x, 212, x + 22, 232], fill=(214, 210, 196), outline=(80, 80, 76))
            d2.polygon([(x - 3, 212), (x + 11, 202), (x + 25, 212)], fill=(140, 92, 80)); d2.rectangle([x + 8, 222, x + 14, 232], fill=(70, 60, 50))
        for i in range(8): d2.line([0, 238 + i * 1.5, W, 238 + i * 1.5], fill=(150, 166, 120))
        for i in range(4): d2.rectangle([20 + i * 64, 186, 24 + i * 64, 200], fill=(70, 96, 70)); d2.ellipse([14 + i * 64, 174, 30 + i * 64, 190], fill=(80, 112, 76))
        # 원 시야 마스크
        sway = math.sin(t * 0.9) * 4
        cx, cy, r = 135 + sway, 214, 104
        d.rectangle([0, 95, W, 345], fill=(14, 16, 20))
        from PIL import Image
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        im.paste(im2, (0, 0), m); d = ImageDraw.Draw(im)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(60, 64, 70), width=4)
    elif mode == "south":
        d.rectangle([0, 230, W, 345], fill=(118, 146, 158))
        rnd = random.Random(8)
        for i in range(30):
            x = i * 9; h = rnd.randint(6, 22)
            d.rectangle([x, 222 - h, x + 7, 224], fill=(168, 176, 186))
        if on(t, a.get("city_t")):
            gx = 160; k = eout((t - a["city_t"]) / 0.5)
            d.polygon([(gx, 224), (gx + 4, 224 - 40 * k), (gx + 10, 224 - 40 * k), (gx + 14, 224)], fill=GOLD)
            if a.get("city_text"): label(d, gx + 7, 160, a["city_text"], GOLD)
        for i in range(6): d.line([20 + i * 44, 260 + i % 2 * 20, 50 + i * 44, 260 + i % 2 * 20], fill=(160, 188, 200))
    else:
        far_shore(d, 196, t)
        if on(t, a.get("far_t")):
            d.polygon([(30, 166), (60, 146), (82, 156), (100, 140), (130, 166)], fill=(150, 162, 170))
            if a.get("far_text"): label(d, 80, 128, a["far_text"], GOLD)
        d.rectangle([0, 200, W, 345], fill=(118, 146, 158))  # 강
        d.rectangle([0, 200, W, 206], fill=(150, 150, 120))  # 건너편 갯벌
        for i in range(8):
            x = (i * 37 + t * 6) % W; d.line([x, 226 + i * 9, x + 18, 226 + i * 9], fill=(160, 188, 200))
        if on(t, a.get("shore_t")) and a.get("shore_text"): label(d, 190, 168, a["shore_text"], RED if a.get("shore_red", True) else CREAM)
    if mode != "scope":
        # 전망대 난간·창틀
        d.rectangle([0, 300, W, 345], fill=(70, 76, 84))
        d.rectangle([0, 296, W, 300], fill=(150, 156, 164))
        for x in range(0, W, 30): d.rectangle([x, 300, x + 3, 345], fill=(110, 116, 124))
        rnd = random.Random(11)
        for i in range(a.get("people", 0)):  # 관람객 뒷모습
            x = 40 + i * 60 + rnd.uniform(-8, 8)
            d.ellipse([x - 9, 262, x + 9, 280], fill=(54, 50, 50)); d.rounded_rectangle([x - 15, 278, x + 15, 312], radius=8, fill=rnd.choice([(80, 100, 140), (150, 80, 70), (90, 110, 90)]))
        # 쌍안 망원경(오른쪽)
        if a.get("scope_prop", True):
            d.rectangle([224, 264, 232, 300], fill=(90, 96, 104)); d.rounded_rectangle([210, 248, 248, 268], radius=6, fill=(60, 120, 160), outline=INK)
    if on(t, a.get("dist_t")) and mode == "north":
        k = eout((t - a["dist_t"]) / 0.6); y1 = 292; y0 = 206 + (1 - k) * 80
        x = 118
        d.line([x, y0, x, y1], fill=GOLD, width=2); d.line([x - 6, y0, x + 6, y0], fill=GOLD, width=2); d.line([x - 6, y1, x + 6, y1], fill=GOLD, width=2)
        if a.get("dist_text") and k > 0.9: label(d, x + 46, 246, a["dist_text"], GOLD)
    frame(d, a)
    return im

def oduhill(t, a):
    """오두산 옆모습(개략, 왼쪽=강 합류부). 언덕 위 전망대 건물. args: rise_t(건물 솟음), h_t+h_text(높이 괄호), floors_t+floors_text, castle_t+castle_text(옛 산성 돌담), river_text, date_t+date_text, top, foot"""
    im = ui.grad((150, 186, 214), (214, 226, 232)); d = ImageDraw.Draw(im)
    base = 300
    d.rectangle([0, base, W, 345], fill=(118, 146, 158))
    for i in range(6):
        x = (i * 47 + t * 5) % W; d.line([x, base + 10 + i * 5, x + 16, base + 10 + i * 5], fill=(160, 188, 200))
    if a.get("river_text"): label(d, 60, base + 18, a["river_text"], CYAN)
    hill = [(40, base), (90, 236), (130, 206), (180, 206), (220, 240), (270, 270), (270, base)]
    d.polygon(hill, fill=(96, 126, 84)); d.line(hill[:-1], fill=(70, 96, 62), width=2)
    rnd = random.Random(4)
    for i in range(20):
        x = rnd.uniform(70, 260); y = rnd.uniform(240, 296)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(80, 110, 70))
    if on(t, a.get("castle_t")):
        k = clamp((t - a["castle_t"]) / 0.8)
        n = int(16 * k)
        for i in range(n):
            s = i / 15; x = 80 + 150 * s; y = 246 - 30 * math.sin(math.pi * s) + 8
            d.rectangle([x - 5, y - 3, x + 5, y + 3], fill=(176, 170, 156), outline=(110, 104, 94))
        if a.get("castle_text") and k >= 1: label(d, 160, 274, a["castle_text"], GOLD)
    rk = eout(clamp((t - a.get("rise_t", 0)) / 0.6)) if "rise_t" in a else 1.0
    bx = 155; top = 206 - 86 * max(rk, 0.3)
    d.rectangle([bx - 22, top + 18, bx + 22, 206], fill=(220, 214, 200), outline=INK)
    d.rounded_rectangle([bx - 30, top, bx + 30, top + 20], radius=8, fill=(236, 230, 216), outline=INK)
    d.rectangle([bx - 26, top + 6, bx + 26, top + 13], fill=(90, 130, 160))
    if rk >= 1:
        for i in range(4): d.line([bx - 22, top + 34 + i * 14, bx + 22, top + 34 + i * 14], fill=(170, 164, 150))
    if on(t, a.get("floors_t")) and a.get("floors_text"): label(d, 58, 184, a["floors_text"], CREAM)
    if on(t, a.get("h_t")):
        k = eout((t - a["h_t"]) / 0.6); x = 30; yt = base - (base - 206) * k
        d.line([x, base, x, yt], fill=GOLD, width=2); d.line([x - 5, yt, x + 5, yt], fill=GOLD, width=2)
        dashed(d, x, 206, 130, 206, GOLD)
        if a.get("h_text") and k > 0.9: label(d, x + 24, 186, a["h_text"], GOLD)
    if on(t, a.get("date_t")) and a.get("date_text"):
        ui.ktext(d, (10, 140), a["date_text"], GOLD, FB22)
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "shooter":  _k(shooter_scene, "사격장 옆모습(개략, 상징 없음): 선 자세 사수, fire[초]에 총구 섬광+소리 고리. args: plug(주황 귀마개), ear_t+ear_text(귀 깜빡 강조), db_t+db_text+db_sub(오른쪽 위 큰 글), ring, top, foot"),
    "cochlea":  _k(cochlea, "달팽이관 개략(왼쪽 나선+오른쪽 확대창 작은 털 줄). hit_t에 큰 소리 → 털 꺾임, broken(안 돌아오는 비율). args: snail_text, box_text, hit_text, top, foot"),
    "headtop":  _k(headtop, "위에서 본 사수 머리+소총(개략, 위=앞, 오른쪽 어깨 개머리판). fire[초] 소리 고리, hl_t에 왼쪽 귀 강조. args: left_text, right_text, muzzle_text, top, foot"),
    "plugroll": _k(plugroll, "폼 귀마개를 두 손가락으로 가늘게 굴림(개략). args: roll[t0,t1], done_text, step(왼쪽 위 칩), top, foot"),
    "earcut":   _k(earcut, "귀 옆 단면(개략, 왼=바깥). mode=pull(pull[t0,t1] 귓바퀴 위·뒤로 → 꺾인 귓길 곧게, straight_text)|insert(go[t0,t1] 귀마개 들어감, grow[t0,t1] 부풂, finger, count_text '{n}'+count)|sound(소리가 고막까지 or 귀마개에서 막힘: plug). args: drum_text, voice_t+voice_text(먹먹), chip+chip_t+chip_color, step, top, foot"),
    "cupcheck": _k(cupcheck, "얼굴 정면(개략)이 두 손으로 귀를 감쌈(cup_t) + 들리는 소리 막대. louder(true=감싸면 훨씬 줄어듦), verdict+verdict_t+verdict_color, top, foot"),
    "oduview":  _k(oduview, "전망대에서 본 풍경(개략, 낮). mode=north(강 건너 들판·마을, far_t+far_text 먼 산, shore_t+shore_text, dist_t+dist_text 강 폭 괄호)|scope(망원경 원 시야: 마을·들판)|south(먼 도시, city_t+city_text 높은 건물). args: people(관람객 뒷모습 수), scope_prop, top, foot"),
    "oduhill":  _k(oduhill, "오두산 옆모습(개략): 강가 언덕 위 전망대 건물. args: rise_t(건물 솟음), h_t+h_text(높이 괄호), floors_t+floors_text, castle_t+castle_text(옛 산성 돌담), river_text, date_t+date_text(가운데 큰 글), top, foot"),
}
