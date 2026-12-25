"""MD98 소닉붐 (원리 과학, 픽셀 v3 재제작, 36초) → out/MD98/MD98.mp4 + contact.png
사용: python mil/px_md98.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_boom.py → out/MD98/px3)
흐름: 노을 구름 위 초음속기 '쾅 딱 한 번?' → 1947년 X-1 → 원뿔 충격파 → 마을 위 원뿔이 땅에 닿는 선 → 내내 깔리는 띠 → 마당의 사람이 움찔(압력)
→ N자 곡선, 쾅쾅 두 번 → 높아지면 약해짐 → X-59 → 16.8km·마하 1.4 → 6m 밖 차 문 → 질문(첫 장면으로).
땅에 닿는 선은 원뿔과 평면의 교선(쌍곡선)을 3D 카메라에 맞춰 계산. 원리 설명용 개략 그림, 사실은 대본 verified 그대로."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
import px_tank_mat as TK
px.SAFE = True; TK.setup()
D = "out/MD98/px3"; ep = Ep("MD98", 36.0, D, colors=30); A = ep.anc
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * in_out(seg(t, a, b))
@lru_cache(200)
def lay(n):
    f = f"{D}/{n}_ly.png"; src = f"{D}/{n}_oid.png"
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(src): return Image.open(f).convert("RGBA")
    im = L.toon3(D, n, bands=(.42, .80), hz=None, grime=.06)[0]; q = f"{f}.{os.getpid()}.png"; im.save(q); os.replace(q, f); return im
# ---------------- 하늘 장면 ----------------
def sky(t, hz=430, v=60, seed=20): return L.cloudsea(L.sky(hz, 3, drift=int(t * 16)).copy(), hz, t * v, seed, True, 2 * math.sin(t))
def craft(t, n, hz=430, v=70, dy=0, sh=(), flames=(), fr=5, ftr=0.0):
    """구름바다 위 기체. sh=[(앵커, 각, 길이, 굵기, 세기)] 충격파는 기체 뒤에"""
    m = f"{n}{int(t * 12) % 12:03d}"; a = A(m); im = sky(t, hz, v); dx = 0; ax = math.degrees(math.atan2(a["nose"][1] - a["tail"][1], a["nose"][0] - a["tail"][0])); s = lay(m); keep = shifted(np.asarray(s)[..., 3] > 0, dx, dy)
    for q, ang, ln, w, k in sh: im = L.shock(im, a[q][0] + dx, a[q][1] + dy, ang, ax, t, ln, w, k)
    for q in flames:
        x, y = a[q]; im = fire(im, [(x - 3 - i * 6 * ftr, y + dy + i * .6, fr * (1 - i * .09)) for i in range(int(8))], int(t * 15) % 97)
    im.paste(s, (dx, dy), s); return L.streaks(im, 200, 330 + dy, 180, 60, 9, 120, 300, int(t * 12), (K[3], K[4]))
def jet(t): k = .8 + .2 * math.sin(t * 7); return craft(t, "jet", sh=(("nose", 38, 420, 9, k), ("tail", 38, 330, 7, k * .8)), flames=("e0", "e1"), ftr=1.0)
def x1(t): return craft(t, "x1", 450, 50, sh=(("nose", 62, 300, 6, .7), ("tail", 60, 260, 5, .5)), flames=("tail",), fr=6, ftr=1.1)
def x59(t): return craft(t, "x59", 420, 60, sh=(("nose", 44, 190, 3, .42), ("tail", 44, 170, 3, .36)), flames=())
def x59n(t): return craft(t, "x59n", 440, 64, sh=(("nose", 44, 170, 3, .40),))
# ---------------- 마을 위 원뿔 ----------------
@lru_cache(1)
def H3():
    """땅 좌표 → 화면 좌표(3D 앵커 16개로 맞춘 투시 행렬)"""
    a = A("land"); R = []
    for i in range(4):
        for j in range(4): X, Y = -60 + 40 * i, -60 + 50 * j; u, v = a[f"g{i}_{j}"]; R += [[X, Y, 1, 0, 0, 0, -u * X, -u * Y, -u], [0, 0, 0, X, Y, 1, -v * X, -v * Y, -v]]
    return np.linalg.svd(np.array(R, float))[2][-1].reshape(3, 3)
def g2p(X, Y): q = H3() @ np.array([X, Y, np.ones_like(X)]) if not np.isscalar(X) else H3() @ np.array([X, Y, 1.0]); return q[0] / q[2], q[1] / q[2]
@lru_cache(1)
def grid(): q = np.linalg.inv(H3()) @ np.array([XS.ravel(), YS.ravel(), np.ones(XS.size)]); return (q[0] / q[2]).reshape(XS.shape), (q[1] / q[2]).reshape(XS.shape)
@lru_cache(1)
def town():
    s = lay("land"); im = L.sky(110, 3).copy(); im.paste(s, (0, 0), s); g = L.toon3(D, "land", bands=(.42, .80), hz=None, grime=.06)[0]; return im, (np.asarray(s)[..., 3] > 0) & (YS > 205)
@lru_cache(1)
def craftlet(): s = lay("mini"); return s.crop(s.getbbox())
Y0, CT = 6.0, .80; HOUSE = [(-38, 13), (-10, 14), (18, 11), (48, 4), (-44, -9), (8, -8), (40, -15), (-6, -28), (-36, 64), (6, 70), (56, 76), (-60, -8)]
def boom(t, xs, h, k=1.0, carpet=False, cone=True):
    """기체 땅그림자 x=xs, 고도 h. k=세기. 앞·뒤 충격파 두 줄이 땅을 쓸고 지나감"""
    im, gm = town(); im = im.copy(); GX, GY = grid(); r = np.hypot(h, GY - Y0); u = xs - CT * r - GX; u = np.where(gm, u, -99); lim = np.abs(GY - Y0) < 62; n = (L.flow(t * 30, 20, 8, 5, 2) - .5) * 1.6
    if carpet: q = np.clip(.34 - u / 900, .12, .4) * np.clip((44 - np.abs(GY - Y0)) / 12, 0, 1); im = put(im, K[4], (u > 9) & (q * k > BT))
    e = np.clip(1 - np.abs(GY - Y0) / 66, 0, 1) ** .6
    for off, w in ((0, 2.6), (11, 2.2)): v = np.abs(u - off + n) / w; im = put(im, K[4], lim & (v < 1.9) & ((1.35 - v * .55) * k * e > BT)); im = put(im, K[5], lim & (v < 1.0) & (1.5 * k * e > BT)); im = put(im, CREAM[2], lim & (v < .45) & (1.25 * k * e > BT))
    gx, gy = g2p(xs, Y0); s = 3.05 * .82; jx, jy = gx, gy - h * s; ang = np.linspace(-62, 62, 41); ex = xs - CT * np.hypot(h, ang); px_, py_ = g2p(ex, Y0 + ang)
    if cone:
        m = Image.new("1", (W, H)); ImageDraw.Draw(m).polygon([(jx, jy)] + list(zip(px_.tolist(), py_.tolist())), fill=1); m = np.asarray(m); dd = np.hypot(XS - jx, YS - jy); w = .5 + .5 * np.sin(dd * .16 - t * 9); im = put(im, K[5], m & ((.10 + .16 * w) * k > BT)); d = ImageDraw.Draw(im)
        for f in (.25, .5, .75): p = [(jx + (a - jx) * f, jy + (b - jy) * f) for a, b in zip(px_, py_)]; d.line(p, fill=K[5] if k > .5 else K[3])
        [d.line([jx, jy, a, b], fill=CREAM[1] if k > .5 else K[4]) for a, b in ((px_[0], py_[0]), (px_[-1], py_[-1]))]
    d = ImageDraw.Draw(im)
    for X, Y in HOUSE:
        q = xs - CT * math.hypot(h, Y - Y0) - X
        if 0 < q < 22: a, b = g2p(X, Y); rr = 5 + q * .9; d.arc([a - rr, b - 6 - rr * .6, a + rr, b - 6 + rr * .6], 180, 360, fill=CREAM[2] if k > .5 else K[4], width=2 if q < 10 and k > .5 else 1)
    sh = px.brackets; c = craftlet(); q = clamp(1.05 - h / 260, .6, 1); c = c.resize((int(c.width * q), int(c.height * q)), 0); b = int(1.5 * math.sin(t * 6)); im.paste(c, (int(jx - c.width * .62), int(jy - c.height * .5) + b), c); return L.dust(im, t, 16, 4, 220, 560, -50, (K[4], CREAM[1], E[2])), (jx, jy)
XL1 = lambda t: -34 + 27 * (t - 9.2)
XL2 = lambda t: -2 + 17 * (t - 12.0)
HI = lambda t: 26 + 46 * in_out(seg(t, 21.9, 23.9))
XH = lambda t: 6 + 3 * (t - 21.2) + CT * (HI(t) - 26)
KH = lambda t: 1.05 - .70 * in_out(seg(t, 21.9, 23.9))
def land1(t): return boom(t, XL1(t), 44)[0]
def land2(t): return boom(t, XL2(t), 44, 1.0, True)[0]
def high(t): return boom(t, XH(t), HI(t), KH(t))[0]
# ---------------- 마당 ----------------
T1, T2 = 16.4, (19.1, 20.1)
def wave(im, x, t, k=1.0):
    """마당을 쓸고 지나가는 비스듬한 압력 벽"""
    q = XS - x + (YS - 330) * .42 + (L.flow(t * 160, 24, 9, 8, 2) - .5) * 9
    for w, c, p in ((15, K[4], .5), (7, K[5], .9), (2.5, CREAM[2], 1.3)): im = put(im, c, (np.abs(q) < w) & ((1 - np.abs(q) / w * .7) * p * k > BT))
    return put(im, K[3], (q < 0) & (q > -90) & ((.34 + q / 260) * k > BT))
@lru_cache(40)
def ybg(hz, d): h = clamp(hz, 60, 560); return L.ridge(L.sky(h, 3, drift=d), h, 60, 5, (K[1], K[2], K[3]))
def yimg(m, t): im = ybg(int(A("land").get("hz", [0, 330])[1]) if 0 else 330, int(t * 14)).copy(); s = lay(m); im.paste(s, (0, 0), s); return im
def yard(t):
    i = int(clamp((t - T1) * 12, 0, 12)) + (3 if t >= T1 else 0) if t < 18 else 12 + int(t * 10) % 4; im = yimg(f"yard{min(15, i):03d}", t); H_ = (T1, T1 + .30) if t < 18 else T2; v = 900 if t < 18 else 420
    for h0 in H_:
        x = 190 + (t - h0) * v
        if -160 < x < 620: im = wave(im, x, t)
        if 0 < t - h0 < .8: u = t - h0; im = L.smoke(im, [(60 + j * 38 + u * 60, 548 - u * 22 - 5 * math.sin(j * 2.1), 5 + 8 * u) for j in range(8)], 9, (E[1], E[2], K[3], K[4]), .5 * (1 - u), 8, t=t * 3)
    return L.dust(im, t * 1.5, 26, 5, 300, 600, 50, (E[2], K[4], CREAM[1]))
TD = 31.2
def door(t):
    i = int(clamp((t - TD) * 12 + 8, 0, 15)); m = f"door{i:03d}"; im = yimg(m, t); u = t - TD
    if 0 <= u < 1.6:
        x, y = A(m)["door"]; d = ImageDraw.Draw(im)
        for q in range(3):
            r = 10 + (u - q * .16) * 150
            if 10 < r < 210: d.arc([x - r, y - r * .8, x + r, y + r * .8], -48, 28, fill=(CREAM[2], K[5], K[4])[q], width=2)
    return L.dust(im, t * 1.5, 24, 5, 300, 600, 40, (E[2], K[4], CREAM[1]))
# ---------------- 글자층 ----------------
def o1(h, t): d = px.sign(h, [34, 104, 326, 188], None); px.text(d, (190, 115), "초음속 '쾅' 소리", INK, FB22, "mt"); px.text(d, (180, 151), "딱 한 번?", GOLD[0], FB22, "mt")
def o2(h, t):
    k = pop(t, 3.3); r = title(h, 160, 106 + k, "1947", GOLD[1], 3, w=3); title(h, r[2] + 22, 126 + k, "년", CREAM[2], 2); a = A(f"x1{int(t * 12) % 12:03d}")
    if t > 4.0: tag(h, ep.at(t, *a["c"]), (28, 452), "로켓기 벨 X-1")
    if t > 4.8: px.tag(h, (222, 196), "마하 1.06")
def o3(h, t):
    lines(h, t, 6.3, "기체 뒤로 따라오는", "원뿔 충격파", GOLD[1], 104); a = A(f"jet{int(t * 12) % 12:03d}"); x, y = ep.at(t, *a["nose"])
    if t > 7.2: tag(h, (x - 70, y + 62), (190, 456), "공기 압력의 벽")
def o4(h, t):
    lines(h, t, 9.3, "원뿔이 땅에 닿는 곳", "여기서 '쾅'", GOLD[1], 104)
    if t > 9.9: x, y = g2p(XL1(t) - CT * math.hypot(44, 34) - 0, Y0 - 34); x, y = ep.at(t, x, y); tag(h, (x, y), (28, 444), "땅에 닿은 선")
def o5(h, t):
    lines(h, t, 12.1, "날아가는 내내", "'쾅'의 띠", GOLD[1], 104)
    if t > 13.0: tag(h, ep.at(t, *g2p(-40.0, -8.0)), (28, 444), "이미 지나간 자리")
def o6(h, t):
    lines(h, t, 15.3, "'쾅'의 정체", "압력 변화", GOLD[1], 104)
    if t > T1 + .05: k = pop(t, T1 + .05, .3, 40); title(h, 84, 228 + k, "쾅!", L.RED, 2)
N0, N1 = 18.5, 20.7
def o7(h, t):
    """N자 압력 곡선: 앞 충격파에서 확 오르고, 천천히 내려갔다가, 뒤 충격파에서 확 돌아옴"""
    d = px.sign(h, [30, 104, 330, 218], None); px.text(d, (60, 112), "공기 압력", INK, FB11); x0, x1, y = 46, 314, 168; [d.line([x, y, x + 3, y], fill=CREAM[0]) for x in range(x0, x1, 7)]; f = lambda s: 0 if s < T2[0] or s > T2[1] else 30 - 60 * (s - T2[0]) / (T2[1] - T2[0]); X = lambda s: x0 + (s - N0) / (N1 - N0) * (x1 - x0); P = []; s = N0
    while s <= min(t, N1): P.append((X(s), y - f(s))); s += .02
    if len(P) > 1: d.line(P, fill=L.RED, width=3); a, b = P[-1]; d.ellipse([a - 4, b - 4, a + 4, b + 4], fill=GOLD[1], outline=INK)
    for i, q in enumerate(T2):
        if t > q: k = pop(t, q, .3, 40); title(h, 84 if i == 0 else 246, 236 + k, "쾅!", L.RED, 2)
    if t > T2[0] + .2: px.text(d, (X(T2[0]) - 6, 138), "앞", INK, FB11, "rt")
    if t > T2[1] + .2: px.text(d, (X(T2[1]) + 8, 188), "뒤", INK, FB11)
def o8(h, t):
    lines(h, t, 21.3, "높이 날수록", "약해진다", GOLD[1], 104); d = ImageDraw.Draw(h); k = KH(t) / 1.05; px.tag(h, (28, 440), "땅에 닿는 압력"); d.rectangle([28, 460, 152, 472], fill=INK, outline=CREAM[1]); d.rectangle([30, 462, 30 + int(120 * k), 470], fill=L.RED if k > .6 else GOLD[1])
def o9(h, t):
    lines(h, t, 24.5, "NASA 조용한 실험기", "X-59", GOLD[1], 104, 3); a = A(f"x59{int(t * 12) % 12:03d}")
    if t > 25.4: tag(h, ep.at(t, *a["nm"]), (176, 440), "길고 뾰족한 코")
    if t > 26.1: tag(h, ep.at(t, *a["eng"]), (28, 240), "등 위 엔진")
def o10(h, t):
    k = pop(t, 27.5); d = px.sign(h, [30, 104 + k, 330, 186 + k], None); d.line([190, 114 + k, 190, 176 + k], fill=CREAM[0])
    px.text(d, (118, 112 + k), "목표 높이", INK, FB11, "mt"); px.text(d, (110, 130 + k), f"{16.8 * out_cubic(seg(t, 27.5, 28.4)):.1f}", GOLD[0], FB22, "mt"); px.text(d, (110, 160 + k), "약 km", INK, FB11, "mt"); px.text(d, (260, 112 + k), "목표 속도", INK, FB11, "mt"); px.text(d, (260, 130 + k), f"{1.4 * out_cubic(seg(t, 27.8, 28.7)):.1f}", GOLD[0], FB22, "mt"); px.text(d, (260, 160 + k), "마하", INK, FB11, "mt")
def o11(h, t):
    lines(h, t, 30.1, "땅에서는", "차 문 닫는 정도", GOLD[1], 104); a = A(f"door{int(clamp((t - TD) * 12 + 8, 0, 15)):03d}")
    if t > 30.7:
        x0, y0 = ep.at(t, *a["door"]); x1, y1 = ep.at(t, *a["m0"]); d = ImageDraw.Draw(h); y = int(clamp(y1 + 16, 300, 480)); x0, x1 = clamp(x0, 22, 280), clamp(x1, 40, 290); d.line([x0, y, x1, y], fill=GOLD[1], width=2); [d.line([q, y - 5, q, y + 5], fill=GOLD[1], width=2) for q in (x0, x1)]; px.tag(h, (int((x0 + x1) / 2) - 24, y + 8), "약 6 m")
    if t > TD: k = pop(t, TD, .3, 40); x, y = ep.at(t, *a["door"]); title(h, int(clamp(x + 40, 60, 260)), int(y) - 74 + k, "쿵", CREAM[2], 2)
def o12(h, t): k = pop(t, 33.3); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 115 + k), "'쾅' 소리", INK, FB22, "mt"); px.text(d, (180, 151 + k), "들어 봤나요?", GOLD[0], FB22, "mt")
C = lambda a, b, z0, z1, x=180, y=335: lambda t: (x, y, z(t, a, b, z0, z1))
ep.scenes = [(0, jet, C(0, 3.2, 1.06, 1.0), o1), (3.2, x1, C(3.2, 6.2, 1.02, 1.12), o2), (6.2, jet, C(6.2, 9.2, 1.0, 1.10), o3), (9.2, land1, C(9.2, 12, 1.0, 1.0, 180, 320), o4), (12.0, land2, C(12, 15.2, 1.0, 1.0, 180, 320), o5), (15.2, yard, C(15.2, 18, 1.0, 1.10, 190, 360), o6), (18.0, yard, C(18, 21.2, 1.10, 1.18, 190, 360), o7),
             (21.2, high, C(21.2, 24.4, 1.0, 1.0, 180, 320), o8), (24.4, x59, C(24.4, 27.4, 1.0, 1.10), o9), (27.4, x59n, C(27.4, 30, 1.12, 1.02), o10), (30.0, door, C(30, 33.2, 1.0, 1.08, 180, 370), o11), (33.2, jet, C(33.2, 36, 1.0, 1.06), o12)]
ep.shakes = [(.25, 3), (T1, 3), (T1 + .3, 3), (T2[0], 3), (T2[1], 3), (TD, 2)]
SFX = [(0, "boom"), (.3, "launch_roar"), (1.6, "coin_get"), (3.2, "whoosh_soft"), (3.3, "pop_low"), (3.6, "launch_roar"), (4.8, "blip"), (6.2, "whoosh_rise"), (6.4, "pop_low"), (7.2, "blip"), (8.0, "launch_roar"), (9.2, "whoosh_soft"), (9.6, "boom"), (9.9, "blip"), (10.8, "pop_low"), (12.0, "whoosh_soft"), (12.2, "pop_low"), (13.0, "boom"), (14.2, "blip"), (15.2, "whoosh_soft"), (15.4, "pop_low"), (T1, "boom"), (T1 + .3, "boom"), (17.3, "tick"), (18.0, "whoosh_rise"), (18.5, "tick"), (18.8, "tick"), (T2[0], "boom"), (19.6, "tick"), (T2[1], "boom"), (20.7, "coin_get"),
       (21.2, "whoosh_soft"), (21.4, "boom"), (21.9, "whoosh_rise"), (23.0, "buzz_down"), (24.4, "whoosh_soft"), (24.5, "pop_low"), (25.4, "blip"), (26.1, "blip"), (27.4, "whoosh_rise"), (27.6, "tick"), (27.9, "tick"), (28.2, "tick"), (28.6, "coin_get"), (30.0, "whoosh_soft"), (30.7, "blip"), (TD, "clank"), (TD + .05, "pop_low"), (32.3, "tick"), (33.2, "boom"), (33.4, "pop_low"), (34.4, "launch_roar"), (35.4, "tick")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "horizon")
