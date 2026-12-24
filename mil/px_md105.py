"""MD105 대잠어뢰 홍상어 (병기 해부, 픽셀 v3 재제작, 35초) → out/MD105/MD105.mp4 + contact.png
사용: python mil/px_md105.py [--preview 초 …]   (3D 층은 mil/assets_px_sea.py → out/px3_md105)
흐름: 노을 바다의 구축함에서 수직 발사(사거리 약 20km) → 갑판 가까이, 발사관에서 솟는 슬로 모션 → 물 위·물속을 함께 보는 그림(잠수함이 숨은 바다)
→ 비행 → 몸통으로 줌인, 껍질이 차례로 떨어지며 어뢰·낙하산·로켓 → 목표 바다 위에서 분리 → 낙하산 → 입수 물기둥 → 낙하산을 떼고 물속으로
→ 잠수함 추적 → 하늘 한 번, 바다 한 번 → 처음 구축함(9년) + 질문, 다시 발사로 이어짐. 글자는 모두 px.overlay 고정층.
사실은 대본 sources의 원문 2곳 이상 확인된 것만. 내부 배치·궤적·물속 장면은 개념 그림."""
import json, math, os, random, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px, px_look as L
from px import W, H, INK, CREAM, GOLD, FB11, FB22, text, big, sign, tag, leader, brackets, seg, in_out, out_cubic, in_cubic, out_back, step, clamp, overlay
from px_look import K, E, S, Q, XS, YS, BT, put, title
px.SAFE = True
FPS, T, OUT, D = 30, 35.0, "out/MD105", "out/px3_md105"
DK, SP, FL, CU, SE, UW, CH, ZZ, EN = 2.6, 5.0, 8.0, 11.0, 17.0, 23.0, 25.6, 28.4, 30.0      # 갑판 / 물 위아래 / 비행 / 단면 / 분리 / 물속 / 추적 / 정리 / 끝
SEP, OPEN, SPL = 18.0, 19.1, 21.6
anc = lru_cache(None)(lambda n: json.load(open(f"{D}/{n}_anchors.json")))
@lru_cache(None)
def spr(n, wet=0.0, bands=(.47, .80)):
    """(RGBA, 마스크, 물 그림자 마스크)"""
    t, cls, _ = L.toon3(D, n, bands); a = np.array(t); so = cls == "soil"; sh = so & (a[..., 3] > 0) & (np.asarray(Image.open(f"{D}/{n}_lit.png").convert("RGB")).mean(-1) < 90); a[so, 3] = 0; b = Image.fromarray(a); b = L.wet(b, wet) if wet else b
    return b, a[..., 3] > 0, sh
def over(im, n, dx=0, dy=0, wet=0.0, clip=None):
    """clip=(y0, y1): 화면 이 높이 사이만 보이게"""
    s = spr(n, wet)[0]; dx, dy = int(round(dx)), int(round(dy))
    if clip: a = np.array(s); a[:max(0, int(clip[0]) - dy), :, 3] = 0; a[max(0, int(clip[1]) - dy):, :, 3] = 0; s = Image.fromarray(a)
    im.paste(s, (dx, dy), s); return im
def shifted(m, dx, dy):
    o = np.zeros_like(m); dx, dy = int(round(dx)), int(round(dy))
    if abs(dx) < W and abs(dy) < H: o[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = m[max(0, -dy):H + min(0, -dy), max(0, -dx):W + min(0, -dx)]
    return o
@lru_cache(None)
def skyb(hz): return L.sky(hz, 3)
def sea(hz, t, dx=0.0, shade=None, clouds=True):
    im = skyb(hz).copy(); im = L.cloud_row(im, hz - 26, dx * .10 + t * 3, 91, 26, 5, 13, (K[1], K[2], K[3], K[4]), 22, 720, 4, -.05) if clouds else im; return L.ocean(im, hz, t, dx, shade=shade)
def jet(im, x, y, ang, s, t, n=5):
    """로켓 불꽃: (x, y)=노즐, ang=뿜는 방향(도)"""
    a = math.radians(ang); return L.fire(im, [(x + math.cos(a) * s * (.7 + i * .95), y + math.sin(a) * s * (.7 + i * .95), s * (1.15 - i * .12), s * (.42 - i * .045), ang) for i in range(n)], 3, max(6, s * .6), t=t * 3)
WARM = (K[1], K[2], S[1], CREAM[1], CREAM[2])

# ---------------- A) 구축함 전경 (0~2.6초, 끝 30~35초) ----------------
HS = anc("ship")["hz"][1]; VS = anc("ship")["vls"]; US = anc("ups"); LAUNCH = -.12
@lru_cache(None)
def waterline():
    m = spr("ship")[1]; return [(x, H - 1 - int(np.argmax(m[::-1, x]))) for x in range(16, 330, 9)]
def ship(t, a=None):
    """a=발사 뒤 흐른 초(None이면 발사 전)"""
    ts = step(t, 15); dy = 2.2 * math.sin(t * 1.5); im = sea(HS, t, 40 + t * 26, shifted(spr("ship")[2], 0, dy)); x, y = VS[0], VS[1] + dy
    if a is not None and a > 0:
        h = 12 + 24 * a + 34 * a * a; ty = y - h; g = min(1, a / .5); n = int(min(22, 3 + h / 11))
        im = L.smoke(im, [(x - 3 * math.sin(i * 1.7 + ts) - i * i * .06, y - 4 - (h - 6) * i / n, 7 + (n - i) * .75 * g + 2.0 * math.sin(i * 2.3)) for i in range(n)], 6, WARM, 1, 10, t=ts * 3)
        im = jet(im, x, ty + 2, 90, 13, ts); s = US["tail"]; im = over(im, "ups", x - s[0], ty - s[1])
    im = over(im, "ship", 0, dy); wl = waterline(); im = L.foam(im, [(q, r + dy + 1, 5 + 2.2 * math.sin(q * .09 - t * 3) + (3 if q > 300 else 0)) for q, r in wl], t); im = L.spray(im, wl[-1][0] + 6, wl[-1][1] + dy + 3, 15, 24, .55 + .4 * math.sin(t * 2.3), t, lean=-.5)
    if a is not None and a > 0:
        m = shifted(spr("ship")[1], 0, dy); g = min(1, a / .25); im = L.light_splash(im, m, x, y - 10, 90, K[4], K[5], .75 * g * (1 - .6 * seg(a, .8, 2.4)))
        im = L.smoke(im, [(x + (i - 4) * 13 * min(1, a * 1.3) - 8 * a, y - 3 - 5 * math.sin(i * 1.9) - a * 3, (9 + 5 * math.sin(i * 2.1)) * min(1, a * 3)) for i in range(9)], 9, WARM, 1 - .3 * seg(a, 1.5, 2.8), 11, t=ts * 2)
        if a < .24: px.star(ImageDraw.Draw(im), x, y - 6, 26)
    return im
def scene_a(t): return ship(t, t - LAUNCH)
def scene_e(t): return ship(t, t - (T + LAUNCH) if t > T + LAUNCH - .3 else None)

# ---------------- B) 발사관 가까이: 솟는 슬로 모션 (2.6~5초) ----------------
HD = anc("deck")["hz"][1]; VD = anc("deck")["vls"]; UP = anc("up")
def scene_b(t):
    ts = step(t, 15); a = t - DK; dy = 1.8 * math.sin(t * 1.6); x, y = VD[0], VD[1] + dy; h = 96 + 74 * a + 30 * a * a; ny = y - h; ty = ny + (UP["tail"][1] - UP["nose"][1]); im = sea(HD, t, t * 20, shifted(spr("deck")[2], 0, dy)); out = ty < y; m = shifted(spr("deck")[1], 0, dy)
    im = over(im, "deck", 0, dy); g = 1 if out else .55; im = L.light_splash(im, m, x, y, 130 if out else 80, K[4], K[5], .8 * g + .08 * math.sin(ts * 27))
    for e in (-1, 1): im = L.smoke(im, [(x + e * (8 + i * 15 * min(1, .4 + a * .5)), y + 2 - (i * 7 + i * i * 1.4) * min(1, .3 + a * .5), 11 + i * 3.2 + 2 * math.sin(i * 2 + ts * 2)) for i in range(7)], 9 + e, WARM, 1, 13, t=ts * 2.4)
    if out: im = L.smoke(im, [(x + 5 * math.sin(i * 1.9 + ts), y - (y - ty) * i / 7, 24 - i * 1.4) for i in range(7)], 14, WARM, 1, 13, t=ts * 3); below = np.asarray(im); im = jet(im, x, ty + 4, 90, 26, ts, 3); im = put(im, below, YS > y + 6)                  # 불꽃은 갑판 아래로 새지 않게
    im = over(im, "up", x - UP["nose"][0], ny - UP["nose"][1], clip=(0, y + 1)); mm = shifted(spr("up")[1], x - UP["nose"][0], ny - UP["nose"][1]) & (YS < y); im = L.light_splash(im, mm, x + 14, y + 6, 120, K[4], K[5], .7)
    im = L.fire(im, [(x, y + 2, 25, 8, 0), (x - 13, y - 1, 13, 9, 0), (x + 13, y - 1, 13, 9, 0)], 5, 7, t=ts * 3); im = L.smoke(im, [(x + (i - 3) * 15, y + 14 + 4 * math.sin(i * 2.6), 12 + 3 * math.sin(i + ts)) for i in range(7)], 19, WARM, 1, 11, t=ts * 2)
    im = L.streaks(im, x, y - 6, -90, 58, 22, 24, 170, int(ts * 15), (K[4], K[5])); return L.debris(im, (a * .9) % 1.2, 16, x, y - 4, 3 + int(a * .9 / 1.2), (50, 150), (-150, -30), 90, 1.2, (CREAM[1], S[1], K[5]))

# ---------------- C) 물 위와 물속을 함께 (5~8초, 28.4~30초) ----------------
WS, HC = 392, 372; FY = anc("fly"); SB = anc("subs"); TS = anc("torps")
def half(t, sub=(0, 128), dx=0.0):
    """수면 WS에서 자른 그림: 위=노을 바다, 아래=물속"""
    im = sea(HC, t, dx); w = WS + (4 * np.sin(XS[0] / 23 + t * 2.1) + 2.2 * np.sin(XS[0] / 9 - t * 3.2)); u = L.deep(t, WS - 10, 80, dx); u = over(u, "subs", *sub, wet=.62)
    x, y = SB["prop"][0] + sub[0], SB["prop"][1] + sub[1]; u = L.airbub(u, [(x - 6 - ((i * 23 + t * 30) % 90), y - 3 + 7 * math.sin(i * 2.4) - ((i * 23 + t * 30) % 90) * .12, 1 + i % 3) for i in range(14)], t); im = put(im, np.asarray(u), YS >= w[None])
    im = put(im, CREAM[2], np.abs(YS - w[None]) < 1.2); return put(im, Q[3], (YS > w[None] + 1) & (YS < w[None] + 5) & (BT < .55))
def fly_layer(im, t, x, y, s=20):
    """비행하는 홍상어: (x, y)=코 자리"""
    ts = step(t, 15); dx, dy = x - FY["nose"][0], y - FY["nose"][1]; tx, ty = FY["tail"][0] + dx, FY["tail"][1] + dy; an = math.degrees(math.atan2(FY["tail"][1] - FY["nose"][1], FY["tail"][0] - FY["nose"][0]))
    im = L.smoke(im, [(tx - 30 - i * 21, ty + 9 + i * 6.2, 9 + i * 3.4) for i in range(9)], 6, WARM, .95, 12, t=ts * 4); im = jet(im, tx - 2, ty, an, s, ts); im = over(im, "fly", dx, dy); return L.light_splash(im, shifted(spr("fly")[1], dx, dy), tx, ty, 60, K[4], K[5], .6)
def scene_c(t):
    u = seg(t, SP, FL); im = half(t, (-6 + 14 * u, 128 + 2 * math.sin(t * 1.3)), t * 60); return fly_layer(im, t, 120 + 176 * out_cubic(seg(t, SP - .4, SP + 1.1)) + 5 * math.sin(t * 1.2), 268 + 5 * math.sin(t * 1.9))
ARC = [(18 + 262 * i / 40, 366 - 118 * math.sin(math.pi * min(1, i / 40 * 1.0)) ** .85 if i < 40 else 366) for i in range(41)]
def scene_z(t):
    f = t - ZZ; im = half(t, (2, 128 + 2 * math.sin(t * 1.3)), 480 + f * 14); d = ImageDraw.Draw(im); k = in_out(seg(f, 0, .8)); n = int(k * 40)
    for i in range(0, n):
        if (i + int(t * 10)) % 4 < 3: x, y = ARC[i]; x2, y2 = ARC[i + 1]; d.line([x, y, x2, y2], fill=INK, width=5); d.line([x, y, x2, y2], fill=GOLD[1], width=3)
    if k < 1: x, y = ARC[n]; im = L.streaks(im, x, y, 200, 30, 6, 4, 14, int(t * 15)); d = ImageDraw.Draw(im); d.rectangle([x - 3, y - 3, x + 3, y + 3], fill=CREAM[2], outline=INK)
    j = in_out(seg(f, .8, 1.55)); P = [(280, 392), (276, 424), (262, 444), (244, 449)]
    if f > .75: im = L.spray(im, 280, WS, 9, 44, clamp((f - .75) / .4, 0, 1.95), t)
    d = ImageDraw.Draw(im)
    for i in range(int(j * 24)):
        q = i / 24 * 3; a = int(q); w = q - a; x, y = [P[a][c] + (P[min(3, a + 1)][c] - P[a][c]) * w for c in (0, 1)]
        if i % 2 == 0: d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=INK); d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=L.RED)
    return im

# ---------------- D) 비행 → 몸통으로 줌인 (8~11초) ----------------
HF = 420
def scene_d(t):
    im = sea(HF, t, t * 150); im = L.streaks(im, 380, 300, 180, 26, 10, 30, 380, int(step(t, 15) * 15), (K[4], K[5])) ; return fly_layer(im, t, 292 + 4 * math.sin(t * 1.2), 286 + 6 * math.sin(t * 1.7), 24)

# ---------------- E) 단면: 껍질이 차례로 떨어짐 (11~17초) ----------------
PU, BC = 183.0, (.15, .40); REL = (11.5, 13.3, 15.1); CX = (.86, -.12, -1.10)
@lru_cache(None)
def strip(names):
    o = Image.new("RGBA", (1080, H))
    for x, n in names: s = spr(n, 0.0, BC if n.startswith("in") else (.47, .80))[0]; o.paste(s, (x, 0), s)
    return o
def camx(t): u = in_out(seg(t, 12.75, 13.3)); v = in_out(seg(t, 14.55, 15.1)); return CX[0] + (CX[1] - CX[0]) * u + (CX[2] - CX[1]) * v - .05 * math.sin((t - 11) * .9)
def left(t): return int(round(clamp(900 + (camx(t) - 1.28) * PU - 180, 0, 720)))
def cutp(t, wx): return 900 + (wx - 1.28) * PU - left(t)
def scene_f(t):
    ts = step(t, 15); im = sea(HF + 10, t, t * 90); im = L.streaks(im, 380, 320, 180, 30, 8, 20, 380, int(ts * 15), (K[3], K[4])); x0 = left(t); dy = 12 + 3 * math.sin(t * 1.8)
    s = strip(((0, "in2"), (360, "in1"), (720, "in0"))).crop((x0, 0, x0 + W, H)); im.paste(s, (0, int(dy)), s); m = shifted(np.asarray(s)[..., 3] > 0, 0, dy)
    im = L.light_splash(im, m, 330, 300, 90, K[5], CREAM[2], .28)
    if t > REL[2] + .3: gx = cutp(t, -1.10); im = L.light_splash(im, m & (np.abs(YS - 332) < 34), gx, 332, 105, K[4], K[5], .42 + .12 * math.sin(ts * 9)); im = jet(im, cutp(t, -2.02), 320 + dy, 180, 40, ts)
    for i, ns in enumerate((((720, "sh0"),), ((360, "sh1"),), ((0, "sh2b"), (360, "sh2a")))):
        a = t - REL[i]; q = strip(ns)
        if a < .9:
            a = max(0, a); X, Y = -40 * a * a - 14 * a, 26 * a + 420 * a * a; c = q.crop((x0, 0, x0 + W, H)); im.paste(c, (int(X), int(dy + Y)), c)
        if 0 <= t - REL[i] < .55: b = t - REL[i]; im = L.debris(im, b, 18, cutp(t, (.98, -.07, -1.2)[i]), 335, 5 + i, (40, 150), (20, 160), 150, .6, (CREAM[1], S[1], K[5]))
    return im

# ---------------- F) 분리 → 낙하산 → 입수 (17~23초) ----------------
SD = anc("side"); PA = anc("para4"); HG, WY = 408, 452
def scene_g(t):
    ts = step(t, 15); im = sea(HG, t, t * 70 if t < OPEN else OPEN * 70 + (t - OPEN) * 12); s = max(0, t - SEP); bob = 4 * math.sin(t * 1.9)
    if t < OPEN + .25:                                                                                   # 옆모습: 뒤쪽 로켓이 떨어져 나감
        dx, dy = -14 - 70 * (1 - out_cubic(seg(t, SE, SE + .6))), -8 + bob; tx, ty = SD["tail"][0] + dx, SD["tail"][1] + dy
        if s == 0: im = L.smoke(im, [(tx - 22 - i * 24, ty + i * 3, 8 + i * 3) for i in range(5)], 6, WARM, .9, 11, t=ts * 4); im = jet(im, tx, ty, 180, 16 * (1 - seg(t, 17.5, SEP) * .6), ts); im = over(im, "side", dx, dy)
        else:
            im = over(im, "mot", dx - 90 * s * s - 20 * s, dy + 150 * s * s + 10 * s); im = over(im, "frt", dx + 10 * s, dy + 26 * s * s); jx, jy = SD["sep"][0] + dx - 60, SD["motor"][1] + dy + 18; im = L.smoke(im, [(jx - 6 - 40 * s + i * 9, jy + (i % 3) * 7 - 8, (13 - i) * min(1, s * 6)) for i in range(6)], 8, WARM, 1 - seg(s, .25, .9), 9, t=ts * 3); im = L.debris(im, s, 22, jx, jy, 5, (40, 170), (100, 260), 120, .9)
            if s < .1: px.star(ImageDraw.Draw(im), jx, jy, 30)
        return im
    a = t - OPEN; n = int(clamp((ts - 19.35) / .13, 0, 4)); sw = 9 * math.sin(t * 1.7) * (1 - seg(t, 21, SPL)); d0 = -140 + 34 * a; w = max(0, t - SPL); Y = d0 + (150 * w * .8 if w else 0); dy = min(Y, 200); y1 = WY + 2 * math.sin(t * 2)
    if w: n = max(1, 4 - int(w / .28))
    if w < 1.1: dd = dy + (WY - PA["nose"][1] - (-140 + 34 * (SPL - OPEN))) * seg(t, OPEN, SPL); im = over(im, f"para{n}", sw, dd, clip=(0, y1))
    if w < .02: im = L.foam(im, [(180 + sw + i * 7, y1 + 6, 3) for i in range(-3, 4)], t, dens=.4 * seg(t, 21, SPL)) if t > 21 else im
    if w:
        for k, (o, wd, hh, dl) in enumerate(((0, 30, 176, 0), (-26, 15, 92, .06), (28, 16, 104, .1))): im = L.spray(im, 180 + o, y1 + 4, wd, hh, clamp((w - dl) / .55, 0, 1.98), t, 6 + k, o * .004)
        r = 26 + 120 * out_cubic(seg(w, 0, 1.3)); im = L.foam(im, [(180 + r * math.cos(i * .2618), y1 + 7 + r * .20 * math.sin(i * .2618), 7 * (1 - .5 * seg(w, .5, 1.4))) for i in range(24)], t); im = L.foam(im, [(180 + i * 9, y1 + 6, 9) for i in range(-3, 4)], t, 8)
        if w < .1: px.star(ImageDraw.Draw(im), 180, WY, 38)
    return im

# ---------------- G) 물속: 낙하산을 떼고 → 추적 (23~28.4초) ----------------
TP = anc("torp"); CN = anc("can"); SU = anc("sub")
def trail(im, x, y, t, n=26, L_=170, dy=-.30, seed=3, r=4):
    rn = random.Random(seed); P = []
    for i in range(n): q = (rn.random() + t * rn.uniform(.5, .9)) % 1; P.append((x - q * L_, y + dy * q * L_ + rn.uniform(-1, 1) * (3 + 13 * q), rn.uniform(.6, r) * (1 - .4 * q)))
    return L.airbub(im, P, t)
def motes(im, t, dx, seed=5):
    """앞쪽을 빠르게 스치는 부유물(깊이감)"""
    d = ImageDraw.Draw(im); rn = random.Random(seed)
    for i in range(20):
        x, y, v, r = rn.uniform(0, W + 60), rn.uniform(200, 640), rn.uniform(.7, 1.6), rn.choice((1, 1, 2)); X = int((x - dx * v) % (W + 60) - 30); Y = int(y + 6 * math.sin(t + i)); d.rectangle([X, Y, X + r * 2, Y + r - 1], fill=(Q[2], Q[3])[i % 2])
    return im
def scene_u(t):
    f = t - UW; dx = f * 46 + 60 * f * f * .5; im = L.deep(t, 70 - 60 * out_cubic(seg(f, 0, 2.6)), 80, dx); u = out_cubic(seg(f, 0, .9)); x, y = -62 + 44 * u, -46 + 46 * u + 4 * math.sin(t * 1.8); c = max(0, f - .55)
    cx, cy = x - 176 + TP["ttail"][0] - 176 + 172 - 58 * c - 34 * c * c, y - 196 - 26 * c - 14 * c * c; im = over(im, "can", cx + 176, cy + 22, wet=.5) if c < 2.4 else im
    if c < .12: d = ImageDraw.Draw(im); d.line([TP["ttail"][0] + x, TP["ttail"][1] + y, CN["knot"][0] + cx + 176, CN["knot"][1] + cy + 22], fill=INK, width=2)
    im = trail(im, TP["ttail"][0] + x, TP["ttail"][1] + y, t, 34, 190, -.45); im = over(im, "torp", x, y, wet=.38); im = L.light_splash(im, shifted(spr("torp")[1], x, y), 300 + x, 270 + y, 90, Q[3], CREAM[1], .35)
    if .55 < f < .9: im = L.airbub(im, [(TP["ttail"][0] + x + (f - .5) * 90 * math.cos(i), TP["ttail"][1] + y + (f - .5) * 90 * math.sin(i * 1.7), 1 + i % 4) for i in range(16)], t)
    return motes(im, t, dx * 2.2)
LOCK = 27.4
def spos(t): u = seg(t, CH, ZZ); return 46 - 26 * u + 3 * math.sin(t * .9), -66 + 3 * math.sin(t * 1.4)
def tpos(t): u = in_out(seg(t, CH, ZZ)); return -112 + 96 * u, 118 - 26 * u + 3 * math.sin(t * 2.3)
def scene_h(t):
    f = t - CH; im = L.deep(t, -10, 80, 160 + f * 95); sx, sy = spos(t); tx, ty = tpos(t); im = trail(im, SU["prop"][0] + sx - 4, SU["prop"][1] + sy, t, 24, 120, -.05, 8, 3); im = over(im, "sub", sx, sy, wet=.62)
    nx, ny = TS["nose"][0] + tx, TS["nose"][1] + ty; d = ImageDraw.Draw(im); tgx, tgy = SU["mid"][0] + sx, SU["mid"][1] + sy; b = math.degrees(math.atan2(tgy - ny, tgx - nx))
    for k in range(3):                                                                                   # 음파: 나가서 잠수함에 닿으면 밝은 고리로 돌아온다
        r = ((f * 95 + k * 56) % 168); R_ = math.hypot(tgx - nx, tgy - ny)
        for j in range(-30, 31):
            if j % 3 == 2: continue
            a = math.radians(b + j)
            if r + 8 < R_ - 14: d.point((nx + math.cos(a) * (r + 8), ny + math.sin(a) * (r + 8)), fill=CREAM[2]); d.point((nx + math.cos(a) * (r + 9), ny + math.sin(a) * (r + 9)), fill=Q[3])
    im = trail(im, TS["ttail"][0] + tx, TS["ttail"][1] + ty, t, 26, 130, -.35, 4, 3); im = over(im, "torps", tx, ty, wet=.30)
    if t > LOCK: m = shifted(spr("sub")[1], sx, sy); im = L.light_splash(im, m, SU["prop"][0] + sx, SU["prop"][1] + sy, 60, L.RED, K[4], .30 + .15 * math.sin(t * 12))
    return motes(im, t, 200 + f * 230)

# ---------------- 카메라 ----------------
def scene_at(t):
    if t < DK: return scene_a, 200, 330, 1.12 - .12 * out_cubic(seg(t, 0, 1.3)) + .03 * seg(t, 1.3, DK), ov_a
    if t < SP: return scene_b, 200, 330, 1.16 - .16 * out_cubic(seg(t, DK, DK + 1.6)), ov_b
    if t < FL: return scene_c, 180, 360, 1.10 - .10 * out_cubic(seg(t, SP, SP + .9)) + .04 * seg(t, 6, FL), ov_c
    if t < CU: u = in_cubic(seg(t, 10.0, CU)); return scene_d, 180 + 30 * u, 320 - 16 * u, 1.10 - .10 * out_cubic(seg(t, FL, FL + .8)) + .05 * seg(t, 8.8, 10) + 2.3 * u, ov_d
    if t < SE: return scene_f, 180, 332, 1.5 - .5 * out_cubic(seg(t, CU, CU + .7)) + .05 * seg(t, 12, SE), ov_f
    if t < UW: u = in_cubic(seg(t, 22.3, UW)); return scene_g, 180, 330 + 100 * u, 1.08 - .08 * out_cubic(seg(t, SE, SE + .8)) + .05 * seg(t, OPEN, SPL) + 1.0 * u, ov_g
    if t < CH: return scene_u, 180, 330, 1.35 - .35 * out_cubic(seg(t, UW, UW + 1.0)) + .05 * seg(t, 24, CH), ov_u
    if t < ZZ: return scene_h, 200, 340, 1.12 - .12 * out_cubic(seg(t, CH, CH + .8)) + .10 * in_out(seg(t, LOCK - .3, ZZ)), ov_h
    if t < EN: return scene_z, 180, 360, 1.10 - .10 * out_cubic(seg(t, ZZ, ZZ + .7)) + .03 * seg(t, 29, EN), ov_z
    return scene_e, 200, 330, 1.12 - .12 * out_cubic(seg(t, EN, EN + 1.2)) + .12 * in_out(seg(t, 32.6, T)), ov_e
def at(t, x, y):
    _, cx, cy, z, _ = scene_at(t); z = max(1, z); x0, y0 = clamp(cx - W / z / 2, 0, W - W / z), clamp(cy - H / z / 2, 0, H - H / z); return (x - x0) * z, (y - y0) * z

# ---------------- 글자(고정층) ----------------
def pop(t, t0, d=.35, h=26): return max(0, int(round(h * .25 * (out_back(seg(t, t0, t0 + d)) - 1)))) if t < t0 + d else 0
def ov_a(h, t):
    d = sign(h, [34, 104, 326, 202], None); text(d, (190, 114), "어뢰를 하늘로 쏜다?", INK, FB22, "mt"); text(d, (62, 164), "사거리 약", INK, FB11); b = big(h, (172, 170), "20", GOLD[1], scale=2); text(ImageDraw.Draw(h), (b[2] + 8, 160), "km", INK, FB22)
def ov_b(h, t):
    if t < 4.3: title(h, 180, 116, "갑판에서 위로", CREAM[1], 1); title(h, 180, 146, "수직 발사", GOLD[1], 2)
def ov_c(h, t):
    y = pop(t, 5.05); d = sign(h, [40, 104 + y, 320, 192 + y], None); text(d, (180, 112 + y), "하늘길 약 20km", INK, FB11, "mt"); u = in_out(seg(t, 5.3, 7.4)); P = [(76 + 200 * i / 30, 174 + y - 34 * math.sin(math.pi * i / 30)) for i in range(31)]
    d.line([56, 177 + y, 304, 177 + y], fill=INK, width=1); d.polygon([(58, 170 + y), (90, 170 + y), (84, 176 + y), (62, 176 + y)], fill=INK); d.rectangle([68, 164 + y, 78, 170 + y], fill=INK); d.ellipse([262, 180 + y, 292, 187 + y], fill=L.RED); d.rectangle([274, 177 + y, 280, 181 + y], fill=L.RED)
    for i in range(30):
        if i % 2 == 0: d.line([*P[i], *P[i + 1]], fill=E[2] if i / 30 > u else GOLD[0], width=2)
    x, q = P[int(u * 30)]; d.rectangle([x - 3, q - 3, x + 3, q + 3], fill=GOLD[1], outline=INK)
    if t > 6.0: x, q = at(t, SB["sail"][0] + 4, SB["sail"][1] + 128); leader(ImageDraw.Draw(h), [x, q, x + 24, 402], GOLD[1]); tag(h, (int(x) + 6, 396), "잠수함")
def ov_d(h, t):
    if 8.2 <= t < 10.2: title(h, 180, 116, "어뢰를 싣고", CREAM[1], 1); title(h, 180, 146, "하늘로", GOLD[1], 2)
NAMES = ("어뢰", "낙하산", "로켓")
def ov_f(h, t):
    k = sum(t >= q for q in REL); d = sign(h, [34, 104, 326, 200], None); text(d, (180, 111), "속을 열면", INK, FB11, "mt")
    for i, s in enumerate(NAMES):
        x = 84 + i * 96; on = i < k; d.rectangle([x - 42, 130, x + 42, 190], fill=INK if on and i == k - 1 else CREAM[0], outline=INK); text(d, (x, 137), f"{i + 1}", GOLD[1] if on and i == k - 1 else E[1], FB11, "mt"); text(d, (x, 158), s if on else "?", GOLD[1] if on and i == k - 1 else INK, FB22, "mt")
    for i, (wx, s) in enumerate(((.98, "경어뢰"), (-.10, "접힌 낙하산"), (-1.12, "추진 로켓"))):
        if k == i + 1 and REL[i] + .4 < t < (12.8, 14.6, 16.8)[i]: x, y = at(t, cutp(t, wx), 338); leader(ImageDraw.Draw(h), [x, y, x + 20, 408], GOLD[1]); tag(h, (int(x) - 16, 402), s)
def ov_g(h, t):
    if SEP <= t < OPEN: title(h, 180, 118, "분리", GOLD[1], 3)
    if 19.7 <= t < 21.4: tag(h, (34, 262), "낙하산")
    if SPL + .55 <= t < 22.85: title(h, 180, 112, "입수", CREAM[2], 3)
def ov_u(h, t):
    if t >= 23.9: tag(h, (24, 214), "떼어 낸 낙하산")
    if t >= 24.3: title(h, 180, 118, "물속으로", CREAM[2], 2)
def ov_h(h, t):
    sx, sy = spos(t); a, b = at(t, SU["prop"][0] + sx - 4, SU["sail"][1] + sy - 12); c, e = at(t, SU["bow"][0] + sx + 6, SU["prop"][1] + sy + 26); lk = t > LOCK; m = 10 if not lk else 0; bx = [max(20, a - m), b - m, min(290, c + m), e + m]
    if t > CH + .5: brackets(ImageDraw.Draw(h), bx, L.RED if lk else GOLD[1], 12, 2); tag(h, (int(bx[0]) + 14, int(bx[3]) + 6), "잠수함")
    title(h, 180, 112, "추적", GOLD[1] if not lk else L.RED, 3) if t > CH + .3 else None
def ov_z(h, t):
    title(h, 180, 116, "하늘 한 번", GOLD[1], 2)
    if t > 29.2: title(h, 180, 172, "바다 한 번", Q[3], 2)
def ov_e(h, t):
    if t < 32.6:
        y = pop(t, 30.1); d = sign(h, [34, 104 + y, 326, 202 + y], None); text(d, (180, 111 + y), "개발에 걸린 시간", INK, FB11, "mt"); u = out_cubic(seg(t, 30.3, 31.4)); n = int(round(9 * u)); b = big(h, (236, 164 + y), str(n), GOLD[1], scale=3); d = ImageDraw.Draw(h); text(d, (b[2] + 6, 164 + y), "년", INK, FB22); text(d, (62, 140 + y), "2000 착수", INK, FB11)
        d.rectangle([62, 160 + y, 190, 168 + y], fill=CREAM[0], outline=INK); d.rectangle([64, 162 + y, 64 + int(124 * u), 166 + y], fill=GOLD[1]); u >= 1 and text(d, (190, 176 + y), "2009 완료", INK, FB11, "rt")
    else:
        y = pop(t, 32.6); d = sign(h, [34, 104 + y, 326, 202 + y], None); text(d, (180, 111 + y), "다음에 열어 볼 무기", INK, FB11, "mt"); text(d, (66, 156 + y), "홍상어", INK, FB22); k = int(24 * out_cubic(seg(t, 33.0, 33.3))); d.rectangle([158, 164 + y, 158 + k, 168 + y], fill=INK); d.polygon([(158 + k, 158 + y), (170 + k, 166 + y), (158 + k, 174 + y)], fill=INK)
        if t > 33.3: big(h, (252, 164 + y + (2 if int(t * 5) % 2 else 0)), "?", L.RED, scale=3)
# ---------------- 타임라인 ----------------
CAPS = [(b["t"][0], b["t"][1], b["caption"], b["hl"]) for b in json.load(open(f"{px.ROOT}/mil/specs/MD105.json", encoding="utf-8"))["beats"]]
SHAKES = [(.03, 3), (DK, 2), (SEP, 3), (SPL, 3)]
SFX = [(0.0, "launch_roar"), (.02, "boom"), (1.2, "clank"), (DK, "whoosh_rise"), (2.7, "clank"), (4.2, "launch_roar"), (SP, "whoosh_soft"), (5.3, "blip")] + [(5.4 + i * .2, "tick") for i in range(10)] + [(6.0, "radar_ping"), (7.4, "lock_beep"), (FL, "whoosh_rise"), (8.3, "blip_soft"), (10.0, "whoosh_rise"), (CU, "pop_low")] + \
      [(q, "clank") for q in REL] + [(q + .05, "whoosh_soft") for q in REL] + [(q + .4, "blip") for q in REL] + [(16.2, "zap"), (SE, "whoosh_soft"), (SEP, "hit_crunch"), (SEP + .04, "boom"), (OPEN + .1, "whoosh_rise"), (19.4, "pop_8bit"), (20.4, "whoosh_soft"), (SPL, "boom"), (SPL + .05, "whoosh_soft"),
       (UW, "pop_low"), (23.55, "clank"), (24.3, "whoosh_soft"), (25.0, "blip_soft"), (CH, "radar_ping"), (26.5, "radar_ping"), (LOCK, "lock_beep"), (27.8, "lock_beep"), (ZZ, "whoosh_rise"), (29.15, "whoosh_soft"), (29.5, "radar_ping"), (EN, "pop_low")] + \
      [(30.3 + i * .11, "tick") for i in range(9)] + [(31.4, "coin_get"), (32.6, "clank"), (33.3, "blip"), (34.2, "alarm_2tone"), (34.85, "whoosh_rise")]
BOUNDS = [(2.45, DK), (4.85, SP), (7.8, FL), (10.85, CU), (16.75, SE), (22.85, UW), (25.4, CH), (28.2, ZZ), (29.8, EN)]
def frame(t):
    fn, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(fn(t), 22), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: g, ncx, ncy, nz, _ = scene_at(b + .001); out = px.dissolve(out, px.cam(px.limit(g(b + .001), 22), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD105", SFX, (), only=[float(x) for x in sys.argv[sys.argv.index("--preview") + 1:]])
    else: px.render_video(frame, T, OUT, "MD105", SFX, (), bgm="ocean"); print("done")
