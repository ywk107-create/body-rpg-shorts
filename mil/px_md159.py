"""MD159 인공위성은 지금도 떨어지는 중(원리 과학, 픽셀 v3, 36초, 우주). 3D = mil/assets_px_orb.py → px3/MD159. 특정 위성의 궤도·성능 없음, 속도·바퀴 수·중력 90%는 모두 우주정거장 기준.
흐름: 위성이 지구로 떨어지다 빗나간다 → 선실에 둥둥, 중력이 0? → 저울로 재니 약 90% → 중력이 당기는데 왜 안 떨어지나 → 사실은 계속 떨어진다 → 공을 점점 세게 던진다 → 한 바퀴 돌아온다 → 우주정거장 속도 → 하루 16바퀴, 다시 첫 장면
사용은 mil/px_template.py와 같다"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
from px_kit3 import *
import px_orb_mat as CM; CM.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"px3/{ID}"; T = 36.0; BGM = "lab"
ep = Ep(ID, T, D, colors=60); A = ep.anc
T2, T3, T4, T5, T6, T7, T8, T9 = 3.5, 8.0, 12.0, 16.5, 21.0, 25.5, 29.5, 33.0; F = 15
K0 = lambda n, i: f"{n}{i:03d}"
fr = lambda t, t0, n, fps=F: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
ease_ = lambda q: q * q * (3 - 2 * q)
# ---------------- 우주 배경 ----------------
SP = ((8, 10, 30), (14, 19, 50), (24, 32, 78), (42, 44, 104), (74, 62, 132)); ST = ((112, 128, 176), (206, 218, 240), (255, 248, 220)); AIR = ((214, 246, 252), (124, 204, 240), (62, 132, 206), (30, 70, 142)); SKY = ((14, 19, 50), (24, 48, 108), (44, 98, 172), (92, 160, 216), (170, 214, 236), (224, 240, 242)); WH = ((120, 156, 200), (176, 204, 228), (222, 234, 242), (252, 252, 248))
@lru_cache(None)
def neb():
    """은하수 띠가 비스듬히 지나는 밤하늘(가로 720 반복)"""
    x, y = np.meshgrid(np.arange(720), np.arange(H)); u = x / 720 * 2 * np.pi; cx, cy = np.cos(u) * 1.6 + 9, np.sin(u) * 1.6 + 9; n = L.fbm(cx + y / 170, cy + y / 210, 5); m = L.fbm(cx * 3 + y / 60, cy * 3 - y / 90, 8); c = 250 + 120 * np.sin(u); b = np.exp(-((y - c) / 120.) ** 2); v = np.clip(.04 + .52 * b * (.35 + n) * (.55 + .9 * m) + .16 * (n - .5), 0, .99); bt = np.tile(BT, (1, 2))[:, :720] if BT.ndim == 2 and BT.shape[1] == W else .5; k = v * 4; return np.array(SP, np.uint8)[np.clip((k + bt * .9 - .45).round().astype(int), 0, 4)]
@lru_cache(None)
def stars(): rn = random.Random(12); return [(rn.uniform(0, 420), rn.uniform(0, H), rn.random(), rn.random()) for _ in range(230)]
def space(t, vx=8.0, vy=0.0):
    """별은 가까운 것일수록 빨리 흐르고 큰 별은 깜빡인다"""
    g = np.roll(neb(), -int(t * vx * .35), 1)[:, :W].copy()
    for x, y, z, p in stars():
        k = .25 + z; X = int((x - t * vx * k) % 420) - 30; Y = int((y + t * vy * k) % H)
        if not (1 <= X < W - 1 and 1 <= Y < H - 1): continue
        c = ST[0] if z < .55 else ST[1] if z < .86 else ST[2]; g[Y, X] = c
        if z > .90 and math.sin(t * (2 + 3 * p) + p * 40) > -.3: g[Y, X - 1:X + 2] = c; g[Y - 1:Y + 2, X] = c
    return g
def lerp(a, b, u): return a + (b - a) * u
def look(cx, cy, d, lens=64): f = lens / 36 * 640; dx, dz = (180 - cx) / f * d, (cy - 320) / f * d; return ((dx, -d, dz), (dx, 0, dz), lens)
RE, RG = 10.0, 5.5; CA = ((0, -17.6, 1.0), (0, 0, 13.0), 46); CDD = ((0, -16.8, 6.0), (0, 0, 12.7), 50); CH = ((0, -16.6, 7.2), (0, 0, 13.0), 46); CE, CF, CF2, CI = look(92, 548, 25.5), look(112, 494, 38.0), look(160, 346, 76.0), look(180, 392, 45.0)
@lru_cache(40)
def impact(cam):
    """화면 칸마다 지구 중심에서 시선까지의 거리"""
    c, tt = np.array(cam[0], float), np.array(cam[1], float); f = cam[2] / 36 * 640; w = tt - c; w /= np.linalg.norm(w); r = np.cross(w, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, w); d = w + r * ((XS - 180) / f)[..., None] + u * ((320 - YS) / f)[..., None]; d /= np.linalg.norm(d, axis=-1, keepdims=True); return np.linalg.norm(np.cross(np.broadcast_to(c, d.shape), d), axis=-1)
def halo(g, cam, R, w, t):
    """대기 빛: 지구 테두리에서 바깥으로 옅어지는 푸른 단계"""
    q = (impact(cam) / R - 1) / w + .05 * math.sin(t * 2.2); k = q * 4 + (BT - .5) * .9; m = (q < 1.05) & (k < 4); i = np.clip(np.floor(k), 0, 3).astype(int); g[m] = np.array(AIR, np.uint8)[i][m]; return g
@lru_cache(24)
def cut(n):
    """3D → 도트. 화면 끝에 닿은 외곽선은 지운다. 디스크에 저장해 두고 3D가 새로 나오면 다시 만든다"""
    f, src = f"{D}/{n}_or.png", f"{D}/{n}_oid.png"
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(src): return Image.open(f).convert("RGBA")
    a = np.array(L.toon3(D, n, bands=(.34, .74), grime=.05)[0]); a[:, 0, 3] = np.where((a[:, 0, :3] == INK).all(-1), 0, a[:, 0, 3]); a[0, :, 3] = np.where((a[0, :, :3] == INK).all(-1), 0, a[0, :, 3]); im = Image.fromarray(a); q = f"{f}.{os.getpid()}.png"; im.save(q)
    try: os.replace(q, f)
    except OSError: os.path.exists(q) and os.remove(q)
    return im
def lay(n, i, g): q = K0(n, i); im = Image.fromarray(g); s = cut(q); im.paste(s, (0, 0), s); return im, A(q)
def dots(im, P, c, ph=0, gap=9, r=2, clip=None):
    """점선 길: 점마다 외곽선. ph=흐르는 자리"""
    d = ImageDraw.Draw(im); P = [p[:2] for p in P]; s = -(ph % gap)
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        l = math.hypot(x1 - x0, y1 - y0)
        while s <= l and l > 0:
            if s >= 0: x, y = x0 + (x1 - x0) * s / l, y0 + (y1 - y0) * s / l; (clip is None or clip(x, y)) and (d.rectangle([x - r, y - r, x + r, y + r], fill=INK), d.rectangle([x - r + 1, y - r + 1, x + r - 1, y + r - 1], fill=c))
            s += gap
        s -= l
    return im
def arrow(im, x0, y0, x1, y1, c=(226, 44, 48), c2=(255, 138, 110), w=5):
    l = math.hypot(x1 - x0, y1 - y0)
    if l < 8: return im
    d = ImageDraw.Draw(im); ux, uy = (x1 - x0) / l, (y1 - y0) / l; h = min(12, l * .6); bx, by = x1 - ux * h, y1 - uy * h
    for e, col in ((2, INK), (0, c)): d.line([x0, y0, bx, by], fill=col, width=w + e * 2); d.polygon([(x1 + ux * e * 1.6, y1 + uy * e * 1.6), (bx - uy * (h * .62 + e) - ux * e, by + ux * (h * .62 + e) - uy * e), (bx + uy * (h * .62 + e) - ux * e, by - ux * (h * .62 + e) - uy * e)], fill=col)
    d.line([x0 + uy * 1.2, y0 - ux * 1.2, bx + uy * 1.2, by - ux * 1.2], fill=c2, width=1); return im
# ---------------- 1 떨어지다 빗나간다 ----------------
def s1(t):
    i = fr(t, 0, 53); g = halo(space(t, 16, -10), CA, RE, .075, t); im, a = Image.fromarray(g), A(K0("a", i)); x, y = a["s"][:2]
    P = [A(K0("a", k))["s"][:2] for k in range(max(0, i - 16), i + 1)]; s = cut(K0("a", i)); im.paste(s, (0, 0), s)
    if t < 1.1: vx, vy = (np.array(A(K0("a", i + 1))["s"][:2]) - np.array(a["s"][:2])); an = math.degrees(math.atan2(-vy, -vx)); im = L.streaks(im, x, y, an, 46, 9, 74, 140 + 40 * math.sin(t * 30), int(t * 15), (CREAM[2], AIR[1]))
    elif len(P) > 2: im = dots(im, P[:-2], GOLD[1], 0, 10); im.paste(s, (0, 0), satm("a", i))
    if t > 3.0 and i > 44: im = L.streaks(im, min(330, x), y, 0, 360, 8, 6, 22, int(t * 15), (CREAM[2], GOLD[1]))
    return im
@lru_cache(8)
def satm(n, i):
    """위성만 가리는 마스크(지구 재질이 아닌 칸)"""
    _, cls, _ = L.toon3(D, K0(n, i), bands=(.34, .74), grime=.05); m = ~np.isin(cls, EAR) & (np.asarray(cut(K0(n, i)))[..., 3] > 0); return Image.fromarray((m * 255).astype(np.uint8))
EAR = ("oc1", "oc2", "oc3", "ld1", "ld2", "clo", "cl2", "cl3", "", None)
# ---------------- 2 선실 ----------------
def s2(t): u = t - T2; return L.dust(lay("b", fr(t, T2, 68), space(t, 20))[0], t, 16, 7, 190, 600, -10, (CREAM[2], AIR[1], CREAM[1]))
# ---------------- 3 저울 ----------------
@lru_cache(None)
def upsky():
    """땅은 파란 하늘, 위로 갈수록 우주"""
    return L.steps(np.clip((YS - 40) / 330, 0, 1) ** 1.25, SKY, .8)
def s3(t):
    u = t - T3; g = upsky().copy(); s = space(t, 5); m = (YS < 210) & (s.astype(int).sum(-1) > 300); g[m] = s[m]; a = A(K0("c", fr(t, T3, 60))); im = Image.fromarray(g)
    for j, (y, sp, r) in enumerate(((300, 5, 9), (332, 9, 14))): im = L.cloud_row(im, y, t * sp + j * 170 + 40, 41 + j, 18, r * .6, r * 1.5, WH, 20, 720, 60, .05)
    s = cut(K0("c", fr(t, T3, 60))); im.paste(s, (0, 0), s)
    for x, w, k in ((150 + 9 * u, 1.0, 3), (300 - 7 * u, .8, 5), (-20 + 14 * u, .9, 8)): im = L.smoke(im, [(x + q * 17 * w, 436 - (6 if q == 1 else 0), (15 if q == 1 else 11) * w) for q in range(4)], k, WH, 1.2, 12, t=t * .4)
    for b, k in ((.35, "w0"), (1.05, "w1")):
        if b <= u < b + .3: x, y = a[k][:2]; im = L.streaks(im, x, y + 30, 0, 360, 14, 34 + 90 * (u - b), 54 + 160 * (u - b), int(t * 15), (CREAM[2], GOLD[1]))
    return im
# ---------------- 4 화살표 ----------------
def s4(t):
    u = t - T4; im, a = lay("d", fr(t, T4, 68), halo(space(t, 10), CDD, RE, .075, t)); x, y = a["s"][:2]; ax, ay = a["ar"][:2]
    if .75 <= u < 1.05: im = L.streaks(im, ax, ay, 0, 360, 18, 40 + 150 * (u - .75), 66 + 240 * (u - .75), int(t * 15), (CREAM[2], (255, 138, 110)))
    if u > 1.2:
        d = ImageDraw.Draw(im)
        for q in range(3): v = (u * 1.3 + q / 3) % 1; yy = ay + 34 + 34 * v; w = 13 * (1 - v * .4); [d.line([ax + e * w, yy - 7, ax, yy, ax - e * w, yy - 7], fill=c, width=l) for e, c, l in ((1, INK, 6), (1, (255, 138, 110), 3))]
    return im
# ---------------- 5 계속 떨어진다 ----------------
def geo5(t):
    a = A(K0("e", fr(t, T5, 68))); cx = a["c"][0]; x, y = a["s"][:2]; q = a["q3"][:2]; r = a["q3"][1]; cy = a["q3"][1] + math.hypot(a["q3"][0] - a["q23"][0], a["q3"][1] - a["q23"][1]) / (2 * math.sin(math.radians(20))); R = cy - r; cx = q[0]; th = math.atan2(x - cx, cy - y); return a, cx, cy, R, th, x, y
def s5(t):
    u = t - T5; im, a = lay("e", fr(t, T5, 68), halo(space(t, 14), CE, RG, .11, t)); _, cx, cy, R, th, x, y = geo5(t); n = max(1, min(33, int((math.degrees(th) + 6) / 2)))
    if u > .5: im = dots(im, [a[f"q{k}"] for k in range(0, n)] + [(x, y)], GOLD[1], 0, 10)
    if u > 1.0:
        im = dots(im, [(cx, cy - R), (cx + (356 - cx) * out_cubic(seg(u, 1.0, 1.6)), cy - R)], CREAM[2], -t * 30, 12, 2)
        if th > .12: tx = min(346, cx + R * math.tan(th)); f = (u * 1.2) % 1; im = arrow(im, tx, cy - R + 3, x + (tx - x) * .28, y - (y - cy + R) * .28, w=5)
    im.paste(cut(K0("e", fr(t, T5, 68))), (0, 0), satm("e", fr(t, T5, 68))); return im
# ---------------- 6 점점 세게 ----------------
TH, DUR = (.50, 1.55, 2.75), (.62, .85, 1.25); PC = (CREAM[2], AIR[1], GOLD[1]); FULL = 48
def s6(t):
    u = t - T6; i = fr(t, T6, 68); im, a = lay("f", i, halo(space(t, 8), CF, RG, .12, t))
    for j in range(3):
        v = (i / F - TH[j]) / DUR[j]
        if v > 0: n = min(24, int(v * 24)); im = dots(im, [a[f"p{j}_{k}"] for k in range(n + 1)], PC[j], 0, 9, 2)
        w = u - TH[j] - DUR[j]; x, y = a[f"p{j}_24"][:2]
        if 0 < w < .8: im = L.smoke(im, [(x + 16 * w * (k - 2), y - 6 - 12 * w, 6 + 10 * w) for k in range(5)], 4 + j, WH, 1.2 * (1 - w / .8), 10, t=t); im = L.streaks(im, x, y, -60, 150, 8, 12 + 40 * w, 20 + 60 * w, 4, (CREAM[2], PC[j])) if w < .3 else im
        if w > .1: d = ImageDraw.Draw(im); d.line([x, y, x, y - 13], fill=INK, width=4); d.polygon([(x - 1, y - 20), (x + 13, y - 15), (x - 1, y - 9)], fill=INK); d.polygon([(x + 1, y - 18), (x + 10, y - 15), (x + 1, y - 11)], fill=PC[j])
    im.paste(cut(K0("f", i)), (0, 0), ballm("f", i)); return im
@lru_cache(8)
def ballm(n, i): _, cls, _ = L.toon3(D, K0(n, i), bands=(.34, .74), grime=.05); return Image.fromarray(((cls == "bal") * 255).astype(np.uint8))
# ---------------- 7 한 바퀴 ----------------
OB, OD = .55, 2.05
def ez(x): x = clamp(x, 0, 1); return x * x * (3 - 2 * x)
def camg(i): u = ez((i / F - .25) / .7); return tuple(tuple(float(lerp(p, q, u)) for p, q in zip(x, y)) if not np.isscalar(x) else x for x, y in zip(CF, CF2))
def s7(t):
    u = t - T7; i = fr(t, T7, 60); im, a = lay("g", i, halo(space(t, 8), camg(i), RG, .13, t)); v = (i / F - OB) / OD; n = int(clamp(v, 0, 1) * 60)
    if v > 0: im = dots(im, [a[f"o{k}"] for k in range(n + 1)], GOLD[1], 0 if v < 1 else -t * 26, 9, 2)
    if .15 < v < .9:                                                                                        # 떨어지는 방향 화살표가 늘 지구 가운데를 향한다
        x, y = a["b"][:2]; cx, cy = a["c"][:2]; l = math.hypot(cx - x, cy - y); im = arrow(im, x + (cx - x) / l * 8, y + (cy - y) / l * 8, x + (cx - x) / l * 32, y + (cy - y) / l * 32, w=3)
    if 1 <= v < 1.2: im = L.streaks(im, *a["mn"][:2], 0, 360, 14, 16 + 90 * (v - 1), 28 + 190 * (v - 1), int(t * 15), (CREAM[2], GOLD[1]))
    im.paste(cut(K0("g", i)), (0, 0), ballm("g", i)); return im
# ---------------- 8 우주정거장 ----------------
def s8(t):
    u = t - T8; im = Image.fromarray(halo(space(t, 70), CH, RE, .075, t)); im = L.streaks(im, 180, 300, 180, 30, 9, 60, 300, int(t * 15), (AIR[1], AIR[2])) if u < 2.9 else im; i = fr(t, T8, 53); s = cut(K0("h", i)); im.paste(s, (0, 0), s); return im
# ---------------- 9 하루 16바퀴 ----------------
LP, LD_ = .15, 2.0; TJ = .62
def laps(u): return int(clamp((u - LP) / LD_ * 16 + 1, 0, 16))
def s9(t):
    u = t - T9; im, a = lay("i", fr(t, T9, 45), halo(space(t, 12), CI, RG, .12, t)); w = seg(t, T - TJ, T)
    if w > 0:                                                                                               # 아래로 훑어 첫 장면(떨어지는 위성)으로 이어진다
        k = int(round(H * ease_(w))); n = Image.new("RGB", (W, H)); n.paste(im, (0, -k)); n.paste(s1(0), (0, H - k)); im = n
    return im

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK, t1=None, hold="?"):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); on = t1 is None or t >= t1; k2 = pop(t, t1) if t1 is not None and on else 0; px.text(d, (180, 150 + k + k2), large if on else hold, c if on else INK, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k][:2])
def chip(h, t, t0, s, x=22, y=462): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def big(h, x, y, s, c, sc=2):
    """큰 외곽선 글자. 앱 안전 영역 안으로 자동으로 밀고, 넓으면 한 단계 줄인다"""
    l, tp, r, b = FB22.getbbox(s); R = 292 if y + (b - tp) * sc > 284 else 340
    while sc > 1 and (r - l) * sc > R - 20 - 6: sc -= 1
    w = (r - l) * sc / 2 + 4; y = min(y, 476 - (b - tp) * sc) if y > 300 else y; L.title(h, int(clamp(x, 20 + w, R - w)), int(y), s, c, sc)
CR = (255, 96, 76)
def o1(h, t):
    card(h, t, 1, -1, "인공위성은 지금도", "떨어지는 중?", L.RED)
    if .25 < t < 1.15: big(h, 270, 204, "어어?", GOLD[1], 3)
    if 1.3 < t < 2.2: big(h, 90, 420, "휙!", CREAM[2], 3 if t > 1.4 else 4)
    if t > 2.0: chip(h, t, 2.0, "위성은 왜 땅에 안 닿을까?")
def o2(h, t):
    u = t - T2; i = fr(t, T2, 68); card(h, t, 2, T2 + .1, "우주에는", "중력이 있다!", L.RED, T2 + 2.7, "중력이 0일까?")
    if .3 < u < 1.5: big(h, 70, 420, "둥둥", CREAM[2], 2)
    if 1.2 < u < 2.7: tag(h, at("b", i, t, "wat"), (22, 290), "물방울도 둥둥")
    if u > 2.7: big(h, 160, 380, "아니다!", CR, 4 if u < 2.82 else 3)
    if u > 3.2: chip(h, t, T2 + 3.2, "저울로 직접 재 보자")
def o3(h, t):
    u = t - T3; i = fr(t, T3, 60); card(h, t, 3, T3 + .1, "우주정거장 높이 중력", "땅의 약 90%!", L.RED, T3 + 1.75, "얼마나 될까?"); x, y = at("c", i, t, "d1"); u > .15 and tag(h, (x - 44, y + 52), (22, 206), "상상의 탑")
    if u > .75: x, y = at("c", i, t, "d0"); big(h, x, 438, "100", CREAM[2], 2)
    if u > 1.75: x, y = at("c", i, t, "d1"); big(h, x - 6, 438, "약 90", GOLD[1], 2)
def o4(h, t):
    u = t - T4; i = fr(t, T4, 68); card(h, t, 4, T4 + .1, "이렇게 당기는데", "왜 안 떨어질까?", L.RED)
    if .75 < u < 1.6: big(h, 80, 400, "쿵!", CR, 4 if u < .87 else 3)
    if u > 1.6: tag(h, at("d", i, t, "ar"), (180, 420), "지구가 당기는 힘")
    if u > 2.6: chip(h, t, T4 + 2.6, "얼마나 빨라야 안 떨어질까?")
def o5(h, t):
    u = t - T5; i = fr(t, T5, 68); card(h, t, 5, T5 + .1, "사실 위성은", "계속 떨어지는 중!", L.RED, T5 + 1.7, "떠 있는 게 아니다")
    if u > 1.5: _, cx, cy, R, th, x, y = geo5(t); tag(h, ep.at(t, cx + 34, cy - R), (22, 200), "중력이 없으면 가는 길")
    if u > 2.5: a = A(K0("e", i)); tag(h, ep.at(t, *a["q8"][:2]), (40, 300), "실제로 가는 길")
    if u > 3.1: chip(h, t, T5 + 3.1, "곧은 길에서 자꾸 아래로 떨어진다")
def o6(h, t):
    u = t - T6; i = fr(t, T6, 68); card(h, t, 6, T6 + .1, "옆으로 세게 던질수록", "더 멀리 떨어진다", L.RED)
    for k, (s, c) in enumerate((("살살", CREAM[2]), ("세게", AIR[1]), ("더 세게!", GOLD[1]))):
        if TH[k] <= u < TH[k] + .9: big(h, 250, 204, s, c, 2)
    if u > 4.0: chip(h, t, T6 + 4.0, "더, 더 세게 던지면?")
def o7(h, t):
    u = t - T7; i = fr(t, T7, 60); card(h, t, 7, T7 + .1, "충분히 빠르면", "떨어져도 빗나간다", L.RED, T7 + 2.1, "어디로 떨어질까?")
    if .55 < u < 1.2: big(h, 270, 204, "슝!", GOLD[1], 2)
    if 1.25 < u < 2.35: chip(h, t, T7 + 1.25, "떨어지는 만큼 땅도 휘어 있다", 22, 198)
    if 2.6 < u: big(h, 160, 326, "한 바퀴!", GOLD[1], 2)
    if u > 2.4: chip(h, t, T7 + 2.4, "하늘과 우주 원리는 프로필에 더 있다")
def o8(h, t):
    u = t - T8; i = fr(t, T8, 53); card(h, t, 8, T8 + .1, "우주정거장의 속도", "시속 약 2만 8천 km", L.RED, T8 + 1.35, "얼마나 빠를까?")
    if .3 < u: n = int(280 * out_cubic(seg(u, .3, 1.35))) * 100; big(h, 160, 408, f"{n:,}km" if n < 28000 else "28,000km", GOLD[1], 2)
    if .7 < u < 2.3: tag(h, at("h", i, t, "s"), (190, 206), "우주정거장")
def o9(h, t):
    u = t - T9; card(h, t, 9, T9 + .1, "그래서 우주정거장은", "하루 약 16바퀴", L.RED)
    if u > LP and t < T - TJ + .1: n = laps(u); big(h, 160, 416, f"{n}바퀴", GOLD[1], 3 if n == 16 and u < 2.2 else 2)
P1 = lambda t, ts, k=.05: sum(k * math.exp(-(t - a) * 9) for a in ts if t >= a)
ep.scenes = [(0, s1, lambda t: (180, 340, 1.0 + .05 * seg(t, 1.2, T2) * (1 - seg(t, 3.0, T2) * 0)), o1), (T2, s2, lambda t: (180, 330, 1.0 + P1(t, (T2 + 2.7,), .05) + .05 * seg(t, T2, T3)), o2), (T3, s3, lambda t: (180, 360, 1.0 + P1(t, (T3 + 1.75,), .05) + .06 * seg(t, T3, T4)), o3),
             (T4, s4, lambda t: (180, 330, 1.0 + P1(t, (T4 + .75,), .07) + .05 * seg(t, T4, T5)), o4), (T5, s5, lambda t: (180, 340, 1.0), o5), (T6, s6, lambda t: (180, 340, 1.0 + P1(t, [T6 + a + b for a, b in zip(TH, DUR)], .03)), o6),
             (T7, s7, lambda t: (180, 330, 1.0 + P1(t, (T7 + OB + OD,), .05)), o7), (T8, s8, lambda t: (180, 320, 1.0 + .04 * seg(t, T8, T9)), o8), (T9, s9, lambda t: (180, 340, 1.0 + P1(t, (T9 + LP + LD_,), .05)), o9)]
ep.shakes = [(1.15, 2), (T2 + 2.7, 2), (T3 + .35, 2), (T3 + 1.05, 2), (T4 + .75, 3)] + [(T6 + a + b, 2) for a, b in zip(TH, DUR)] + [(T9 + LP + LD_, 2)]
SFX = [(0, "whoosh_rise"), (.25, "pop_8bit"), (.6, "whoosh_soft"), (1.15, "whoosh_rise"), (1.3, "pop_low"), (2.0, "blip"), (2.7, "blip_soft"), (3.1, "coin_get")]
SFX += [(T2, "whoosh_soft"), (T2 + .3, "pop_low"), (T2 + .8, "blip_soft"), (T2 + 1.2, "blip"), (T2 + 2.0, "blip_soft"), (T2 + 2.7, "buzz_down"), (T2 + 3.2, "pop_low"), (T2 + 3.9, "blip_soft"), (T3, "whoosh_soft"), (T3 + .35, "clank"), (T3 + .75, "blip"), (T3 + 1.05, "clank"), (T3 + 1.75, "jingle_up"), (T3 + 2.4, "pop_low"), (T3 + 3.2, "blip_soft")] + [(T3 + 1.15 + .12 * k, "tick") for k in range(4)]
SFX += [(T4, "whoosh_soft"), (T4 + .55, "whoosh_rise"), (T4 + .75, "hit_crunch"), (T4 + .77, "pop_low"), (T4 + 1.6, "blip"), (T4 + 2.6, "pop_low"), (T4 + 3.3, "blip_soft"), (T4 + 3.9, "tick"), (T5, "whoosh_soft"), (T5 + .5, "tick"), (T5 + 1.0, "whoosh_soft"), (T5 + 1.7, "jingle_up"), (T5 + 2.5, "blip"), (T5 + 3.1, "pop_low"), (T5 + 3.8, "blip_soft")]
SFX += [(T6, "whoosh_soft")] + [(T6 + a, "whoosh_rise") for a in TH] + [(T6 + a + b, "hit_crunch") for a, b in zip(TH, DUR)] + [(T6 + a + b + .1, "pop_8bit") for a, b in zip(TH, DUR)] + [(T7, "whoosh_soft"), (T7 + OB, "launch_roar"), (T7 + 1.25, "blip"), (T7 + 1.7, "whoosh_soft"), (T7 + 2.1, "blip_soft"), (T7 + 2.6, "jingle_up"), (T7 + 3.3, "coin_get")]
SFX += [(T8, "launch_roar"), (T8 + .1, "whoosh_rise")] + [(T8 + .3 + .13 * k, "tick") for k in range(8)] + [(T8 + 1.35, "jingle_up"), (T8 + 2.1, "blip_soft"), (T8 + 2.6, "whoosh_rise"), (T9, "whoosh_soft")] + [(T9 + LP + LD_ / 16 * k, "tick") for k in range(16)] + [(T9 + LP + LD_, "coin_get"), (T - TJ, "whoosh_rise")]
SFX.sort()
def frame(t):
    out = ep.frame(t); return px.dissolve(out, ep.frame(0), seg(t, T - .10, T)) if t > T - .10 else out

# ---------------- 점검 도구(그대로 둔다) ----------------
def _look(t):
    try: return px.safe_view(frame(t)).resize((W, H), 0)
    except Exception as e: return f"{t}초: {type(e).__name__} {str(e)[:160]}"
def _lab(k):
    r = []; bl = Image.new("RGB", (W, H), (90, 90, 90))
    for i in range(k, int(T * 30), 4):
        try: px.overlay(bl.copy(), i / 30, ep.sc(i / 30)[3])
        except Exception as e: r.append(f"{i / 30:.2f}초 {str(e)[:120]}")
    return r
def _sheet(R, f, c=6):
    [print(r) for r in R if isinstance(r, str)]; R = [r for r in R if not isinstance(r, str)]; os.makedirs(f"out/{ID}", exist_ok=True)
    if R: s = Image.new("RGB", (366 * min(c, len(R)), 646 * -(-len(R) // c))); [s.paste(r, (i % c * 366, i // c * 646)) for i, r in enumerate(R)]; s.save(f"out/{ID}/{f}"); print(f"out/{ID}/{f}")
def _video(ts):
    import subprocess as sp
    v = f"out/{ID}/{ID}.mp4"; go = lambda *a: ["ffmpeg", "-loglevel", "error", *a, "-vf", "scale=360:640:flags=neighbor", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]; n = W * H * 3
    _sheet([Image.frombytes("RGB", (W, H), sp.run(go("-ss", str(t), "-i", v, "-frames:v", "1"), capture_output=True).stdout) for t in ts], "video.png"); p = sp.Popen(go("-i", v), stdout=sp.PIPE); B, F, k = [], [], 0
    while len(b := p.stdout.read(n)) == n:
        B = (B + [np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.int16)])[-3:]; k += 1
        if len(B) == 3: F.append((float(((np.abs(B[1] - B[0]).max(-1) > 40) & (np.abs(B[2] - B[0]).max(-1) < 12)).mean() * 100), round((k - 2) / 30, 2)))
        if min(B[-1][:, 0].max(), B[-1][:, -1].max(), B[-1][0].max(), B[-1][-1].max()) < 14: print("화면 끝이 검다:", round((k - 1) / 30, 2), "초")
    print("깜빡임 % 큰 순서(4 넘으면 그 순간을 연속 프레임으로 볼 것):", [(round(a, 1), t) for a, t in sorted(F, reverse=True)[:6]])
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor as Pool
    a = sys.argv; ts = [float(x) for x in a[2:]]
    if "--look" in a:
        with Pool(3) as p: _sheet(list(p.map(_look, ts)), "look.png")
    elif "--labels" in a:
        with Pool(4) as p: R = sum(p.map(_lab, range(4)), [])
        print(f"글자 문제 {len(R)}곳", *R[:12], sep="\n")
    elif "--video" in a: _video(ts)
    else: px.render_video(frame, T, f"out/{ID}", ID, SFX, (), bgm=BGM, only=ts if "--preview" in a else None); print("done", ID)
