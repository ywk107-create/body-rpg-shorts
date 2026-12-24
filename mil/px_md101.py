"""MD101 극초음속이란 (원리 과학, 픽셀 v3 재제작, 35초) → out/MD101/MD101.mp4 + contact.png
사용: python mil/px_md101.py [--preview 초 …]   (3D 층은 mil/assets_px_sky.py → out/px3_md101)
흐름: 노을 구름바다 위를 나는 시험기와 충격파(마하 5) → 옆모습에서 마하 1→5, 충격파가 뒤로 눕는다 → 코끝으로 줌인 = 단면:
슬로 모션으로 공기 분자가 눌려 달아오르고 쪼개져 플라스마 → 물러나며 기체를 감싼 막 → 접시 안테나의 전파가 막에 막힘
→ X-43A(B-52에서 떨어져 로켓 가속, 분리, 마하 9.6) → 5 → 9.6 → ? 첫 장면으로 이어짐. 글자는 모두 px.overlay 고정층.
사실은 대본 sources의 원문 2곳 이상 확인된 것만. 충격파·분자·플라스마는 개념 그림."""
import json, math, os, random, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px, px_look as L
from px import W, H, INK, CREAM, GOLD, FB11, FB22, text, big, sign, tag, leader, seg, in_out, out_cubic, in_cubic, out_back, step, clamp, overlay
from px_look import K, E, S, V, XS, YS, BT, put, title
px.SAFE = True
FPS, T, OUT, D = 30, 35.0, "out/MD101", "out/px3_md101"
A1, C0, W0, R0, X0 = 5.0, 12.0, 17.4, 20.0, 25.4                                  # 옆모습 / 단면 / 감싼 막 / 전파 / X-43A
REL, IGN, CL, SEP, FN = 27.8, 28.6, 29.0, 30.4, 30.8                              # 투하 / 점화 / 가까이 / 분리 / 스크램제트
anc = lru_cache(None)(lambda n: json.load(open(f"{D}/{n}_anchors.json")))
@lru_cache(None)
def spr(n):
    t, cls, _ = L.toon3(D, n); return t, np.asarray(t)[..., 3] > 0
def shifted(m, dx, dy):
    o = np.zeros_like(m); dx, dy = int(round(dx)), int(round(dy)); h, w = m.shape
    if abs(dx) < w and abs(dy) < h: o[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = m[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return o
def over(im, n, dx=0, dy=0): s = spr(n)[0]; im.paste(s, (int(round(dx)), int(round(dy))), s); return im
@lru_cache(None)
def skyb(hz): return L.sky(hz, 3)
def world(hz, dx, bob=0.0, near=True): return L.cloudsea(skyb(hz).copy(), hz, dx, near=near, bob=bob)
def front(im, dx, y=566): return L.cloud_row(im, y, dx, 77, 60, 18, 44, (INK, K[0], K[1], K[2], K[3]), 30, 720, 200)    # 맨 앞 어두운 구름(빠르게)
def wind(im, t, n=16, y0=210, y1=470, sp=900, seed=4, ln=(30, 90)):
    """속도선: 오른쪽에서 왼쪽으로 스쳐 가는 공기"""
    d = ImageDraw.Draw(im); rn = random.Random(seed)
    for i in range(n): x, y, v, l = rn.uniform(0, 520), rn.uniform(y0, y1), rn.uniform(.6, 1.3), rn.uniform(*ln); X = (x - t * sp * v) % 520 - 100; d.line([X, y, X + l, y], fill=(K[3], K[4], K[5])[i % 3]); d.point((X, y), fill=CREAM[2])
    return im

# ---------------- A) 구름바다 위 비행 (0~5초, 끝 32.6~35초) ----------------
def fly(t, k_plasma=.35, burn=True, x0=-24, dy0=6):
    ts = step(t, 15); roll = 2 + 1.7 * math.sin(t * 1.5); n = f"open{int(round(clamp(roll, 0, 4)))}"; A = anc(n); dx, dy = x0 + 5 * math.sin(t * 1.1), dy0 + 5 * math.sin(t * 1.9); im = world(398, 300 + t * 210, 5 * math.sin(t * 1.9)); im = wind(im, t)
    m = shifted(spr(n)[1], dx, dy); im = L.sheath(im, m, t, k_plasma, 10, 70, (E[1], L.RED, K[4], K[5], CREAM[2])); nx, ny = A["nose"][0] + dx, A["nose"][1] + dy; tx, ty = A["noz"][0] + dx, A["noz"][1] + dy; ax = math.degrees(math.atan2(A["nose"][1] - A["tail"][1], A["nose"][0] - A["tail"][0]))
    im = L.shock(im, nx + 5, ny, 24, ax, t, 420, 8)
    if burn: im = L.fire(im, [(tx - 26 - i * 24, ty - 1 - i * 3, 24 - i * 2, 7 - i, ax) for i in range(5)], 4, 8, t=ts * 3)
    im = over(im, n, dx, dy); im = L.light_splash(im, m, nx - 4, ny, 46, K[4], K[5], .62 + .12 * math.sin(ts * 31)); im = L.streaks(im, nx + 4, ny, 180, 34, 9, 14, 60, int(ts * 15) + 1)
    return front(im, 200 + t * 640)
# ---------------- B) 옆모습: 마하 1 → 5 (5~12초), 감싼 막 (17.4~20초) ----------------
SD = anc("side"); SX, SY = -44, 18; NSX, NSY = SD["nose"][0] + SX, SD["nose"][1] + SY
def mach(t): return 1 + 4 * in_out(seg(t, 7.4, 9.6))
def travel(t): u = clamp(t - 7.4, 0, 2.2); return t * 90 + (u * u * 60 + max(0, t - 9.6) * 264)
def side(t, plasma=0.0):
    ts = step(t, 15); M = mach(t); dy = SY + 3 * math.sin(t * 2.1); q = (M - 1) / 4; im = world(420, travel(t), 3 * math.sin(t * 2.1)); im = wind(im, t * 1.0, int(4 + 16 * q), 220, 480, 500 + 0 * q, 9, (14, 60)); m = shifted(spr("side")[1], SX, dy)
    im = L.sheath(im, m, t, plasma if plasma else .30 * q * q, 34 if plasma else 13, 170 if plasma else 80, (V[0], V[1], K[4], K[5], CREAM[2]) if plasma else (E[1], L.RED, K[4], K[5], CREAM[2]))
    a = math.degrees(math.asin(min(1, 1 / M))); im = L.shock(im, NSX + 6, NSY + dy - SY, a, 0, t, 400, 8)
    if q > .1 or plasma: im = L.fire(im, [(SD["noz"][0] + SX - 24 - i * 22, SD["noz"][1] + dy + 1, 22 * max(.3, q) - i, 7 - i, 0) for i in range(4)], 4, 8, t=ts * 3)
    im = over(im, "side", SX, dy); im = L.light_splash(im, m, NSX, NSY, 30 + 60 * q, K[4], K[5], .3 + .45 * q + .06 * math.sin(ts * 29))
    if plasma:
        im = L.light_splash(im, m, NSX - 20, NSY + 14, 150, V[1], V[2], .5); d = ImageDraw.Draw(im); rn = random.Random(int(ts * 12))
        for _ in range(5):                                                                        # 막 위를 튀는 작은 방전
            i = rn.randrange(300); x = NSX - i; y = NSY + rn.choice((-1, 1)) * (12 + i * .16) + rn.uniform(-6, 6); p = [(x, y)]
            for _ in range(4): x -= rn.uniform(4, 9); y += rn.uniform(-7, 7); p.append((x, y))
            d.line(p, fill=V[2]); d.point(p[2], fill=CREAM[2])
    return front(im, travel(t) * 2.6)
# ---------------- C) 코끝 단면: 공기 분자 슬로 모션 (12~17.4초) ----------------
CX, CY = -22, 46; TIP = (anc("nose")["tip"][0] + CX, anc("nose")["tip"][1] + CY); PXU = 191.0
@lru_cache(None)
def field():
    """단면 바깥 거리·방향·충격파까지 폭"""
    from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
    a = math.radians(73); P = [(-2.6, -.34 / math.cos(math.radians(17)) - 2.26 * math.tan(math.radians(17)))] + [(-.34 + .34 * math.cos(-a + 2 * a * i / 20), .34 * math.sin(-a + 2 * a * i / 20)) for i in range(21)]; P.append((P[0][0], -P[0][1]))
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon([(TIP[0] + x * PXU, TIP[1] - z * PXU * .975) for x, z in P], fill=255); b = np.asarray(m) > 0; d = edt(~b); g = gf(d, 3); gy, gx = np.gradient(g); off = 40 + .34 * np.maximum(0, TIP[0] - 50 - XS); return b, d.astype(np.float32), gx, gy, off
@lru_cache(None)
def lane(y0):
    """분자 한 줄의 길 [(x, y, 충격파 지난 뒤 초)] 30fps"""
    b, d, gx, gy, off = field(); x, y, a, P = W + 30.0, float(y0), 0.0, []
    while x > -20 and len(P) < 900:
        i, j = int(clamp(y, 0, H - 1)), int(clamp(x, 0, W - 1)); u = d[i, j] / off[i, j]
        if u > 1 and a == 0: vx, vy = -105.0, 0.0
        else:
            a += 1 / 30; tx, ty = gy[i, j], -gx[i, j]
            if tx > 0: tx, ty = -tx, -ty
            if abs(tx) < .15: ty = (1 if y > TIP[1] else -1) * max(.6, abs(ty)); tx = -.25
            w = clamp(1.15 - u, 0, 1) ** .5; vx, vy = -(1 - w) + tx * w, ty * w; n = math.hypot(vx, vy) or 1; s = 34 + 26 * clamp((TIP[0] - x) / 120); vx, vy = vx / n * s, vy / n * s
            if d[i, j] < 9: vx += gx[i, j] * 30; vy += gy[i, j] * 30
        x += vx / 30; y += vy / 30; P.append((x, y, a))
    return P
def ball(d, x, y, r, c):
    x, y = int(round(x)), int(round(y)); d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=INK); d.ellipse([x - r, y - r, x + r, y + r], fill=c[0]); d.ellipse([x - r + 1, y - r, x + r, y + r - 2], fill=c[1]); d.rectangle([x + r // 2 - 1, y - r // 2 - 1, x + r // 2, y - r // 2], fill=c[2])
SPLIT = 14.7
@lru_cache(None)
def cut_bg():
    im = skyb(430).copy(); return put(im, K[1], (YS % 40 < 1) & (XS % 6 < 2)) if False else im
def cut(t):
    f = t - C0; b, d_, gx, gy, off = field(); hot = .35 + .65 * in_out(seg(t, C0 + .2, 14.4)); pl = in_out(seg(t, SPLIT - .2, SPLIT + 1.6)); im = L.cloudsea(cut_bg().copy(), 470, f * 60 + 400)
    n = L.flow(f * 46, 30, 9, 61, 4); u = d_ / off + (n - .5) * .10; inside = (u < 1) & ~b
    v = (.98 - u * .55 - np.maximum(0, TIP[0] - 30 - XS) * .0021 + (n - .5) * .5) * hot; col = L.steps(np.clip(v, 0, 1), (E[1], L.RED, K[4], GOLD[1], K[5], CREAM[2]), .5); pc = L.steps(np.clip(v + .06, 0, 1), (V[0], V[0], V[1], K[4], K[5], CREAM[2]), .5); pm = (pl * 1.1 - .2 * (n - .5)) > BT + .06
    col = np.where(pm[..., None], pc, col); im = put(im, col, inside & (v > BT * .5 * (1 - hot * .6))); rim = (np.abs(u - 1) < .045 + .02 * np.sin(f * 9)) & ~b & (BT < .9); im = put(im, CREAM[2], rim); im = put(im, K[5], (u > 1) & (u < 1.13) & (BT < .35))
    s, m = spr("nose"); im.paste(s, (CX, CY), s); mm = shifted(m, CX, CY)
    im = put(im, col, inside & mm & (v * .95 > BT * .9 + .08)); im = L.light_splash(im, b & mm, TIP[0] + 8, TIP[1], 46 + 40 * hot, K[4], K[5], .75 * hot)
    d = ImageDraw.Draw(im); rn = random.Random(7); C_ = (S[1], CREAM[1], CREAM[2]); H_ = (L.RED, K[4], CREAM[2]); P_ = (V[0], V[1], V[2]); ys = [TIP[1] + (i - 14.5) * 12.5 for i in range(30)]
    for i, y0 in enumerate(ys):
        P = lane(round(y0 + rn.uniform(-4, 4), 1)); gap = 58; ph = rn.randrange(gap)
        for k in range(ph + int(f * 30) % gap, len(P), gap):
            x, y, a = P[min(k, len(P) - 1)]; x += math.sin(f * 7 + i + k) * (0 if a == 0 else 1.2); born = t - a; an = i * 1.3 + k + f * (1.2 if a == 0 else 4.5); sp = 0 if a == 0 else clamp((a - .55) / .5) * clamp((t - SPLIT) / .5); c = C_ if a == 0 else H_ if sp < .5 else P_; q = 3.6 + 7 * sp; r = 4 if sp < .6 else 3
            for e in (-1, 1): ball(d, x + e * math.cos(an) * q, y + e * math.sin(an) * q, r, c)
            if sp > .3:                                                                                  # 떨어져 나온 전자
                for e in range(2): w = f * 9 + i * 2 + e * 3.1; X, Y = x + math.cos(w) * 14, y + math.sin(w * 1.2) * 11; d.rectangle([X - 1, Y - 1, X, Y], fill=CREAM[2]); d.point((X - 3 * math.sin(w), Y), fill=GOLD[1])
    return L.streaks(im, TIP[0] + 22, TIP[1], 180, 75, 7, 10, 50, int(step(f, 12) * 12) + 5, (K[5], CREAM[2]))
# ---------------- D) 전파가 막힌다 (20~25.4초) ----------------
HD = anc("dish")["hz"][1]; FEED = anc("dish")["feed"]; HC = anc("hxd")["hc"]
@lru_cache(None)
def dish():
    im = L.sky(HD + 1, 3, drift=40); im = L.ridge(im, HD, 44, 5, (K[1], K[2], K[3])); im = L.ridge(im, HD, 20, 11, (K[0], K[1], K[2]), 40, 40); t, cls, _ = L.toon3(D, "dish", hz=HD + 1); im.paste(t, (0, 0), t); return im
def vpos(t): return 196 + 26 * seg(t, R0, X0), 236 - 8 * seg(t, R0, X0) + 2 * math.sin(t * 2.3)
CUTOFF = 22.5
def radio(t):
    ts = step(t, 15); im = dish().copy(); x, y = vpos(t); dx, dy = x - HC[0], y - HC[1]; m = shifted(spr("hxd")[1], dx, dy); im = L.cloud_row(im, HD - 60, t * 16, 31, 34, 8, 20, (K[1], K[2], K[3], K[4]), 14, 720, 6, -.1) if False else im
    im = L.sheath(im, m, t, 1, 17, 130); im = over(im, "hxd", dx, dy); im = L.light_splash(im, m, x + 40, y - 4, 60, V[1], V[2], .6); im = L.streaks(im, x + 54, y - 12, 172, 26, 8, 6, 70, int(ts * 15), (V[2], K[5])); d = ImageDraw.Draw(im)
    vx, vy = x - 6 - FEED[0], y + 14 - FEED[1]; Dm = math.hypot(vx, vy); base = math.degrees(math.atan2(vy, vx)); lim = Dm - 12
    for k in range(7):                                                                                   # 접시에서 나간 전파: 막에 닿으면 튕겨 흩어진다
        r = (t * 70 + k * 44) % 308
        for j in range(-26, 27):
            if j % 4 == 3: continue
            a = math.radians(base + j)
            if r < lim: X, Y = FEED[0] + math.cos(a) * (r + 10), FEED[1] + math.sin(a) * (r + 10); c = CREAM[2] if abs(j) < 10 else K[5]
            else:
                q = r - lim
                if q > 90 or (j + int(q)) % 3 == 0: continue
                a2 = math.radians(base + 180 + j * 2.6); X, Y = x - 6 + math.cos(a2) * (12 + q), y + 14 + math.sin(a2) * (12 + q); c = L.RED if q < 60 else E[1]
            d.rectangle([X - 1, Y - 1, X, Y], fill=c)
    if int(ts * 15) % 6 < 3: px.star(d, x - 6, y + 16, 7)
    if int(ts * 3) % 2: d.rectangle([FEED[0] - 1, FEED[1] - 4, FEED[0] + 1, FEED[1] - 2], fill=L.RED)
    return L.meadow(L.dust(im, t, 22, 5, 300, 560), t, 566, 3, t * 5)
# ---------------- E) X-43A (25.4~32.6초) ----------------
KB = anc("stk")
def carry(t):
    ts = step(t, 15); f = t - X0; a = max(0, t - REL); g = max(0, t - IGN); im = world(446, 900 + t * 120, 4 * math.sin(t * 1.4)); im = wind(im, t, 7, 220, 440, 420, 6, (10, 34)); by = 4 * math.sin(t * 1.4) - 34 * a * a; bx = -10 + 5 * math.sin(t * .9) + 26 * a * a
    sx, sy = -10 - 16 * a + 60 * g * g * 3, 4 * math.sin(min(t, REL) * 1.4) + 92 * a - 30 * g * g; nz = (KB["noz"][0] + sx, KB["noz"][1] + sy)
    for e in range(2): im = wind(im, t + e, 2, 300 + by + e * 20, 312 + by + e * 20, 700, 30 + e, (40, 80))
    if a > 0:
        im = over(im, "b52", bx, by)
        if g > 0: im = L.smoke(im, [(nz[0] - 14 - i * 15 * min(1, g * 4), nz[1] + 4 + i * 3.2, 6 + i * 2.2) for i in range(12)], 6, (K[1], K[2], K[3], K[5]), .95, 9, t=ts); im = L.fire(im, [(nz[0] - 16, nz[1] + 4, 20, 7, -14), (nz[0] - 34, nz[1] + 8, 14, 5, -14)], 3, 7, t=ts * 3)
        im = over(im, "stk", sx, sy)
        if 0 < g < .1: px.star(ImageDraw.Draw(im), nz[0], nz[1], 26)
    else: im = over(im, "stk", bx, by); im = over(im, "b52", bx, by)
    return front(im, t * 330)
KC = anc("stkc")
def boost(t):
    ts = step(t, 15); f = t - CL; s = max(0, t - SEP); shx, shy = (0, 0) if s else (random.Random(int(ts * 15)).uniform(-1.6, 1.6), random.Random(int(ts * 15) + 9).uniform(-1.6, 1.6)); im = world(452, 2000 + t * 420, 6); im = wind(im, t, 22, 200, 470, 1100, 8, (40, 110))
    dx, dy = -20 + shx, 6 + shy; bx, by = dx - 230 * s * s * 2, dy + 120 * s * s * 2 + 8 * s; nz = (KC["noz"][0] + bx, KC["noz"][1] + by); hot = 1 - seg(t, SEP - .1, SEP + .25)
    im = L.smoke(im, [(nz[0] - 40 - i * 22, nz[1] + 12 + i * 6, 16 + i * 5) for i in range(8)], 6, (K[1], K[2], K[3], K[5]), .95 * max(.3, hot), 14, t=ts * 4); im = L.fire(im, [(nz[0] - 20, nz[1] + 5, 36, 15, -14), (nz[0] - 52, nz[1] + 13, 40, 13, -14), (nz[0] - 84, nz[1] + 21, 34, 10, -14)], 3, 11, t=ts * 3, heat=hot)
    hx, hy = dx + 60 * s * s, dy - 30 * s * s; nx, ny = KC["nose"][0] + hx, KC["nose"][1] + hy; im = L.shock(im, nx + 4, ny, 20, -13, t, 300, 6)
    if s: im = over(im, "bstc", bx, by); im = over(im, "hxc", hx, hy); im = L.debris(im, s, 14, KC["join"][0] + dx, KC["join"][1] + dy, 5, (30, 130), (110, 250), 60, .6)
    else: im = over(im, "stkc", dx, dy)
    if 0 < s < .09: px.star(ImageDraw.Draw(im), KC["join"][0] + dx, KC["join"][1] + dy, 24)
    return front(im, t * 900)
# ---------------- 카메라 ----------------
def scene_at(t):
    if t < A1: return fly, 180, 320, 1.10 - .10 * out_cubic(seg(t, 0, 1.2)) + .05 * in_out(seg(t, 1.6, A1)), ov_a
    if t < C0: u = in_cubic(seg(t, 10.9, C0)); return side, 180 + (NSX - 180) * u, 320 + (NSY - 320) * u, 1.06 - .06 * out_cubic(seg(t, A1, 6)) + .05 * seg(t, 6, 10.9) + 3.6 * u, ov_b
    if t < W0: return cut, 190, TIP[1], 1.7 - .7 * out_cubic(seg(t, C0, C0 + .9)) + .10 * seg(t, C0 + .9, W0), ov_c
    if t < R0: u = 1 - out_cubic(seg(t, W0, W0 + 1.3)); return (lambda q: side(q, 1.0)), 180 + (NSX - 180) * u, 320 + (NSY - 320) * u, 1.0 + 2.4 * u + .05 * seg(t, W0 + 1.3, R0), ov_w
    if t < X0: return radio, 180, 300, 1.12 - .12 * out_cubic(seg(t, R0, R0 + 1)) + .05 * seg(t, 22, X0), ov_r
    if t < CL: u = in_cubic(seg(t, IGN - .1, CL)); return carry, 180 - 40 * u, 320 + 40 * u, 1.10 - .10 * out_cubic(seg(t, X0, X0 + 1)) + .04 * seg(t, X0 + 1, REL) + 1.5 * u, ov_x
    if t < FN: u = in_cubic(seg(t, SEP + .05, FN)); return boost, 180 + 110 * u, 320 - 30 * u, 1.25 - .25 * out_cubic(seg(t, CL, CL + .5)) + 1.4 * u, ov_x
    return (lambda q: fly(q, .55, True)), 180, 320, 1.22 - .22 * out_cubic(seg(t, FN, FN + .8)) + .10 * in_out(seg(t, 32.8, T)), ov_e
def at(t, x, y):
    _, cx, cy, z, _ = scene_at(t); z = max(1, z); x0, y0 = clamp(cx - W / z / 2, 0, W - W / z), clamp(cy - H / z / 2, 0, H - H / z); return (x - x0) * z, (y - y0) * z
# ---------------- 글자(고정층) ----------------
def pop(t, t0, d=.35, h=26): return max(0, int(round(h * .25 * (out_back(seg(t, t0, t0 + d)) - 1)))) if t < t0 + d else 0
def ov_a(h, t):
    if t < 2.6: d = sign(h, [34, 104, 326, 202], None); text(d, (190, 116), "공기가 변하는 속도?", INK, FB22, "mt"); text(d, (112, 160), "마하", INK, FB22); big(h, (194, 170), "5", GOLD[1], scale=2); text(ImageDraw.Draw(h), (216, 160), "부터", INK, FB22)
    elif t < 4.8: y = pop(t, 2.6); d = sign(h, [34, 104 + y, 326, 202 + y], None); text(d, (190, 116 + y), "음속의 5배부터", INK, FB22, "mt"); r = title(h, 184, 152 + y, "극초음속", GOLD[1], 2 if t > 2.9 else 1)
def ov_b(h, t):
    if not 5.1 <= t < 11.2: return
    M = mach(t); title(h, 92, 142, "마하", CREAM[2], 2); title(h, 170, 112, str(int(M + .02)), GOLD[1], 4, w=3); kmh = int(round(1220 * M / 10)) * 10; title(h, 180, 204, f"시속 약 {kmh:,}km", CREAM[1], 1)
    if 9.9 <= t < 10.9: x, y = at(t, NSX - 70, NSY - 26); leader(ImageDraw.Draw(h), [x, y, x - 20, 262], GOLD[1]); tag(h, (int(x) - 58, 252), "충격파")
def ov_c(h, t):
    if 12.5 <= t < SPLIT: title(h, 180, 112, "눌린 공기", CREAM[1], 1); title(h, 180, 142, "달아오른다", GOLD[1], 2)
    if t >= SPLIT and t < W0 - .1: title(h, 180, 112, "쪼개진 분자", CREAM[1], 1); title(h, 180, 142, "플라스마", V[2], 2)
    if 12.9 <= t < SPLIT: x, y = at(t, 296, TIP[1] - 104); leader(ImageDraw.Draw(h), [x, y, 268, 246], GOLD[1]); tag(h, (222, 236), "공기 분자")
    if 15.2 <= t < W0 - .1: x, y = at(t, TIP[0] - 40, TIP[1] + 84); leader(ImageDraw.Draw(h), [x, y, 196, 462], GOLD[1]); tag(h, (186, 454), "떨어져 나온 전자")
def ov_w(h, t):
    if t >= 17.9: title(h, 180, 118, "기체를 감싼 막", CREAM[1], 1); title(h, 180, 146, "플라스마", V[2], 2)
def ov_r(h, t):
    if t < 20.3: return
    d = sign(h, [44, 104, 316, 184], None); text(d, (76, 114), "수신 신호", INK, FB11); cut_ = seg(t, CUTOFF - .7, CUTOFF); d.rectangle([58, 130, 226, 172], fill=K[0], outline=INK)
    for x in range(66, 226, 16): d.line([x, 131, x, 171], fill=K[1])
    pts = [(x, 151 + ((1 - cut_) * (13 * math.sin(x * .21 - t * 11) * (.6 + .4 * math.sin(x * .06 - t * 3))) + cut_ * 2.2 * math.sin(x * 2.3 + int(t * 15) * 1.7))) for x in range(60, 225)]; d.line(pts, fill=GOLD[1] if cut_ < 1 else L.RED, width=2)
    if t >= CUTOFF: text(d, (270, 140), "끊김", L.RED, FB22, "mt")
    else: [d.rectangle([242 + i * 13, 168 - 8 * (i + 1), 250 + i * 13, 168], fill=INK if cut_ * 4 < 4 - i else CREAM[0]) for i in range(4)]
    if 20.7 <= t < 22.5: x, y = vpos(t); x, y = at(t, x - 46, y - 2); leader(ImageDraw.Draw(h), [x, y, 92, 232], V[2]); tag(h, (38, 224), "플라스마 막")
def ov_x(h, t):
    if 25.6 <= t < 28.4: y = pop(t, 25.6); d = sign(h, [40, 104 + y, 320, 196 + y], None); text(d, (180, 114 + y), "2004년 무인 시험기", INK, FB11, "mt"); big(h, (182, 162 + y), "X-43A", GOLD[1], scale=2)
    if 26.3 <= t < REL - .1: x, y = at(t, KB["c"][0] - 4, KB["c"][1] + 6); leader(ImageDraw.Draw(h), [x, y, x - 34, 420], GOLD[1]); tag(h, (int(x) - 100, 414), "부스터+시험기")
    if 26.0 <= t < REL - .1: tag(h, (258, 252), "B-52")
    if 29.1 <= t < SEP: title(h, 180, 128, "로켓 가속", CREAM[2], 2)
def ov_e(h, t):
    if t < 32.6: v = 5 + 4.6 * out_cubic(seg(t, FN + .1, 31.9)); title(h, 180, 104, "스크램제트", CREAM[1], 1); r = title(h, 206, 134, f"{v:.1f}", GOLD[1], 4, w=3); title(h, 70, 164, "마하", CREAM[2], 2)
    else:
        y = pop(t, 32.6); d = sign(h, [30, 104 + y, 330, 202 + y], None); text(d, (186, 112 + y), "마하", INK, FB11, "mt"); big(h, (72, 162 + y), "5", E[2], scale=2)
        for i, (x, q) in enumerate(((102, 32.9), (232, 33.7))):
            if t >= q: k = int(18 * out_cubic(seg(t, q, q + .2))); d.rectangle([x, 160 + y, x + k, 164 + y], fill=INK); d.polygon([(x + k, 155 + y), (x + k + 9, 162 + y), (x + k, 169 + y)], fill=INK)
        if t >= 33.1: big(h, (182, 162 + y), "9.6", GOLD[1], scale=2)
        if t >= 33.9: big(h, (290, 162 + y + (2 if int(t * 5) % 2 else 0)), "?", L.RED, scale=2)
# ---------------- 타임라인 ----------------
CAPS = [(b["t"][0], b["t"][1], b["caption"], b["hl"]) for b in json.load(open(f"{px.ROOT}/mil/specs/MD101.json", encoding="utf-8"))["beats"]]
SHAKES = [(IGN, 3), (SEP, 3), (C0, 2)]
SFX = [(0.0, "whoosh_rise"), (.05, "pop_low")] + [(.7, "clank"), (2.6, "clank"), (2.9, "blip"), (4.7, "whoosh_soft"), (5.1, "pop_low")] + [(7.5 + i * .2, "tick") for i in range(10)] + \
      [(9.6, "lock_beep"), (9.9, "blip"), (10.9, "whoosh_rise"), (C0, "pop_low"), (12.5, "zap"), (12.9, "blip"), (13.8, "whoosh_soft"), (SPLIT, "zap"), (15.2, "blip"), (16.1, "zap"), (W0, "whoosh_soft"), (17.9, "clank"), (18.8, "zap"),
       (R0, "pop_low"), (20.3, "radar_ping"), (21.2, "radar_ping"), (CUTOFF, "buzz_down"), (23.7, "blip_soft"), (24.6, "blip_soft"), (X0, "whoosh_soft"), (25.6, "clank"), (26.3, "blip"), (REL, "clank"), (IGN, "launch_roar"), (IGN + .02, "boom"),
       (SEP, "clank"), (SEP + .05, "whoosh_rise")] + [(FN + .15 + i * .1, "tick") for i in range(9)] + [(31.9, "coin_get"), (32.6, "clank"), (32.9, "tick"), (33.1, "pop_low"), (33.9, "blip"), (34.3, "whoosh_rise")]
BOUNDS = [(4.8, A1), (11.8, C0), (17.2, W0), (19.75, R0), (25.15, X0), (28.88, CL), (30.68, FN)]
def frame(t):
    fn, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(fn(t), 20), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: g, ncx, ncy, nz, _ = scene_at(b + .001); out = px.dissolve(out, px.cam(px.limit(g(b + .001), 20), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD101", SFX, (), only=[float(x) for x in sys.argv[sys.argv.index("--preview") + 1:]])
    else: px.render_video(frame, T, OUT, "MD101", SFX, (), bgm="horizon"); print("done")
