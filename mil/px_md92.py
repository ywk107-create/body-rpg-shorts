"""MD92 피스아이 (병기 해부, 픽셀 v3 재제작, 36초) → out/MD92/MD92.mp4 + contact.png
사용: python mil/px_md92.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_awacs.py → out/MD92/px3)
흐름: 노을 구름 위 '등에 판을 얹은 여객기?' → 737에 판이 내려앉음 → 둥근 땅: 지상 레이더는 지평선 아래를 못 봄 → 하늘에서 보면 드러남 → MESA 판 → 옛 접시(회전)
→ 옆면 두 판·탑햇 앞뒤 → 360도 → 2006 계약·2011 1호기 → 2012년 4대 → 이름 → 질문(첫 장면으로).
탐지 거리·초계 위치·가동 대수는 다루지 않음. 곡률·전파는 개략 그림, 사실은 대본 verified 그대로."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
import px_tank_mat as TK
px.SAFE = True; TK.setup()
D = "out/MD92/px3"; ep = Ep("MD92", 36.0, D, colors=30); A = ep.anc
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * in_out(seg(t, a, b)); GRN = (120, 206, 150)
@lru_cache(200)
def lay(n):
    f = f"{D}/{n}_ly.png"; src = f"{D}/{n}_oid.png"
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(src): return Image.open(f).convert("RGBA")
    im = L.toon3(D, n, bands=(.42, .80), hz=None, grime=.05)[0]; q = f"{f}.{os.getpid()}.png"; im.save(q); os.replace(q, f); return im
ix = lambda t, n=12: int(t * 12) % n
def air(t, m, hz=430, v=46, seed=20, back=None):
    im = L.cloudsea(L.sky(max(60, hz), 3, drift=int(t * 16)).copy(), hz, t * v, seed, True, 2 * math.sin(t))
    if hz < 60:                                                                              # 위에서 내려다본 구름: 같은 크기 뭉게구름 줄을 화면 끝까지
        for q in range(11): im = L.cloud_row(im, -30 + q * 62, t * v + q * 97, 40 + q, 52, 12, 30, tuple(K[1:6]) if q % 2 else (K[0], K[1], K[2], K[3], K[4]), 30, 720, 170, 0)
    im = back(im) if back else im; s = lay(m); im.paste(s, (0, 0), s); return L.streaks(im, 220, 330, 180, 60, 5, 130, 300, int(t * 12), (K[3], K[4]))
def e7(t): return air(t, f"e7{ix(t):03d}", 425)
def add(t): return air(t, f"add{int(clamp((t - 3.4) * 12, 0, 15)):03d}", 425, 46, 31)
def mesa(t): return air(t, f"mesa{ix(t):03d}", 470, 60, 12)
def dish(t): return air(t, f"dish{ix(t, 24):03d}", 425, 46, 44)
def front(t): return air(t, f"front{ix(t):03d}", 440, 30, 8)
# ---------------- 전파 부채(디더) ----------------
def fan(im, x, y, a0, a1, r1, t, c=GRN, k=1.0, sy=1.0, r0=10):
    """(x, y)에서 각 a0~a1(도, 화면 기준 시계 방향)으로 퍼지는 물결"""
    X, Y = XS - x, (YS - y) / sy; r = np.hypot(X, Y); a = (np.degrees(np.arctan2(Y, X)) - a0) % 360; m = (a < (a1 - a0)) & (r > r0) & (r < r1); w = (r - t * 90) % 30; f = np.clip(1.15 - r / r1, 0, 1) * k
    im = put(im, c, m & (.13 * f > BT)); im = put(im, c, m & (w < 6) & (.75 * f > BT)); return put(im, CREAM[2], m & (w < 2.2) & (f > BT))
def top(t):
    """위에서 본 기체: 옆면 두 판 → 앞뒤 탑햇 → 한 바퀴"""
    m = f"top{ix(t):03d}"; a = A(m); (hx, hy) = a["hat"]; ax_ = math.degrees(math.atan2(a["nose"][1] - a["tail"][1], a["nose"][0] - a["tail"][0]))
    def back(im):
        S1 = t > 19.3; S2 = t > 20.6; k = .8 + .2 * math.sin(t * 6)
        if S1:
            for s in (90, -90): im = fan(im, hx, hy, ax_ + s - 58, ax_ + s + 58, 40 + 190 * out_cubic(seg(t, 19.3, 20.0)), t, GRN, k)
        if S2:
            for s in (0, 180): im = fan(im, hx, hy, ax_ + s - 32, ax_ + s + 32, 40 + 190 * out_cubic(seg(t, 20.6, 21.3)), t, GOLD[1], k)
        if t > 22.2:
            q = ax_ + (t - 22.2) * 150; im = fan(im, hx, hy, q - 26, q, 236, t, CREAM[2], 1.0)
        return im
    return air(t, m, -30, 40, 20, back)
# ---------------- 둥근 땅 ----------------
@lru_cache(1)
def M():
    a = A("curv000"); (x0, y0), (x1, y1), (x2, y2) = a["p0"], a["p1"], a["p2"]; return x0, y0, (x1 - x0) / 26, (y2 - y0) / 10
def P(x, zz): x0, y0, sx, sz = M(); return x0 + (x + 13) * sx, y0 + zz * sz
gz = lambda x: -((x + 4) ** 2) / 56
@lru_cache(4)
def small(n): s = lay(n); return s.crop(s.getbbox())
RX, RZ = -12.6, float(gz(-13) + 3.2)
def shade():
    """레이더에서 땅에 닿는 접선: 이 선 아래·지평선 너머는 안 보임"""
    best = max((((gz(x) - RZ) / (x - RX)), x) for x in np.arange(-11, 22, .1)); return best
TX = lambda t: 17.0 - .8 * (t - 5.6) if t < 9.2 else 14.12 - 2.3 * (t - 9.2) + .8 * max(0, t - 10.9)
TA = 1.15
def curv(t):
    up = t >= 9.2; m = f"curv{ix(t * .7, 24):03d}"; im = L.sky(400, 3, drift=int(t * 12)).copy(); im = L.cloudsea(im, 330, t * 14, 9, False) if hasattr(L, "cloudsea") else im; s = lay(m); land = np.asarray(s)[..., 3] > 0; sl, hx = shade(); ax0, ay0 = P(RX, RZ); X = (XS - M()[0]) / M()[2] - 13; Z = (YS - M()[1]) / M()[3]; ln = RZ + sl * (X - RX); vis = (Z > ln) & (X > RX) & (Z < RZ + (.62 - .0 * sl) * (X - RX)) & ~land; r = np.hypot(XS - ax0, YS - ay0); w = (r - t * 80) % 34
    k = .55 if up else 1.0; im = put(im, GRN, vis & (.16 * k > BT)); im = put(im, GRN, vis & (w < 6) & (np.clip(1.1 - r / 380, 0, 1) * .8 * k > BT)); dark = (Z <= ln) & (X > hx) & (Z > -14) & ~land
    if not up: im = put(im, L.RED, dark & ((.30 + .10 * math.sin(t * 6)) > BT))
    tx = TX(t); ty = gz(tx) + TA; px_, py_ = P(tx, ty); c = small("tgt"); c = c.resize((c.width * 5 // 8, c.height * 5 // 8), 0)
    if up:
        ez = 9.2 - 5.0 * (1 - out_cubic(seg(t, 9.2, 10.2))); ex, ey = P(-5, ez); ey += 2 * math.sin(t * 3); X2, Y2 = XS - ex, YS - ey; r2 = np.hypot(X2, Y2); w2 = (r2 - t * 90) % 34; g = seg(t, 10.0, 10.8); kk = np.clip(1.15 - r2 / 330, 0, 1); cone = (Y2 > 12) & ~land & (r2 < 330 * g) & (np.abs(X2) < Y2 * 2.4 + 20); im = put(im, GOLD[1], cone & (.20 * kk > BT)); im = put(im, K[5], cone & (w2 < 6) & (.9 * kk > BT))
    im.paste(s, (0, 0), s)
    if up: b = small("e7s"); im.paste(b, (int(ex - b.width / 2), int(ey - b.height / 2)), b)
    im.paste(c, (int(px_ - c.width / 2), int(py_ - c.height / 2 + math.sin(t * 7))), c); return im
def ramp(t):
    im = L.ridge(L.sky(235, 3, drift=int(t * 16)), 235, 60, 5, (K[1], K[2], K[3])).copy(); s = lay("ramp"); im.paste(s, (0, 0), s); a = A("ramp"); n = cnt(t)
    for i in range(n): x, y = a[f"h{i}"]; q = seg(t, CT_[i], CT_[i] + .5); im = L.light_splash(im, (np.hypot(XS - x, (YS - y) * 1.6) < 60) & (YS > 225), x, y, 50, K[4], K[5], .55 * (1 - q)) if q < 1 else im
    return L.dust(im, t * 1.5, 34, 5, 260, 600, -50, (E[2], K[4], CREAM[1]))
CT_ = (26.6, 28.4, 28.8, 29.2)
cnt = lambda t: sum(t >= q for q in CT_)
# ---------------- 글자층 ----------------
def o1(h, t): d = px.sign(h, [34, 104, 326, 188], None); px.text(d, (190, 115), "등에 긴 판을 얹은", INK, FB22, "mt"); px.text(d, (180, 151), "여객기?", GOLD[0], FB22, "mt")
def o2(h, t):
    lines(h, t, 2.9, "바탕은", "보잉 737", GOLD[1], 104)
    if t > 4.6: a = A("add015"); tag(h, ep.at(t, *a["pan"]), (28, 214), "얹은 판")
def o3(h, t):
    lines(h, t, 5.7, "지구가 둥글어서", "못 보는 아래", L.RED, 104)
    if t > 6.3: tag(h, ep.at(t, *P(RX, RZ)), (28, 420), "땅 위 레이더")
    if t > 7.3: x, y = ep.at(t, *P(TX(t), gz(TX(t)) + TA)); tag(h, (x, y - 6), (188, 226), "낮게 나는 비행기")
def o4(h, t):
    lines(h, t, 9.3, "그래서 레이더를", "하늘로", GOLD[1], 104)
    if t > 10.9:
        x, y = ep.at(t, *P(TX(t), gz(TX(t)) + TA)); d = ImageDraw.Draw(h); px.brackets(d, [int(x) - 17, int(y) - 12, int(x) + 17, int(y) + 12], GOLD[1], 6, 0); tag(h, (x, y + 12), (196, 430), "보인다")
def o5(h, t):
    lines(h, t, 12.7, "등 위의 판이 레이더", "MESA", GOLD[1], 104, 3); a = A(f"mesa{ix(t):03d}")
    if t > 13.7: tag(h, ep.at(t, *a["pl"]), (28, 440), "전파를 내는 판")
def o6(h, t):
    lines(h, t, 15.5, "옛 조기경보기 접시와 달리", "돌지 않는다", GOLD[1], 104); a = A(f"dish{ix(t, 24):03d}"); x, y = ep.at(t, *a["dish"]); d = ImageDraw.Draw(h)
    if t > 16.3: tag(h, (x - 20, y), (28, 226), "옛 방식: 빙글빙글")
    if t > 17.2: px.tag(h, (28, 446), "MESA: 전파 방향만 전자식으로")
def o7(h, t):
    lines(h, t, 18.7, "옆면은 두 판", "앞뒤는 탑햇", GOLD[1], 104); a = A(f"top{ix(t):03d}")
    if t > 19.8: tag(h, ep.at(t, *a["pl"]), (28, 452), "옆면 판")
    if t > 21.0: tag(h, ep.at(t, *a["hatf"]), (222, 214), "위쪽 탑햇")
def o8(h, t): k = pop(t, 22.3); r = title(h, 168, 106 + k, str(int(360 * out_cubic(seg(t, 22.2, 23.2)))), GOLD[1], 3, w=3); title(h, r[2] + 22, 126 + k, "도", CREAM[2], 2)
def nums(h, t):
    a = A("ramp"); d = ImageDraw.Draw(h)
    for i in range(cnt(t)): x, y = ep.at(t, *a[f"h{i}"]); x, y = clamp(int(x), 28, 326), int(y) - 16 - pop(t, CT_[i]); d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=GOLD[1], outline=INK); px.text(d, (x + 1, y - 5), str(i + 1), INK, FB11, "mt")
def o9(h, t):
    k = pop(t, 24.9); d = px.sign(h, [30, 104 + k, 330, 176 + k], None); d.line([190, 114 + k, 190, 166 + k], fill=CREAM[0]); px.text(d, (118, 112 + k), "2006년", INK, FB11, "mt"); px.text(d, (114, 134 + k), "4대 계약", INK, FB22, "mt")
    if t > 26.3: px.text(d, (260, 112), "2011년 9월", INK, FB11, "mt"); px.text(d, (260, 134), "1호기", GOLD[0], FB22, "mt")
    nums(h, t)
def o10(h, t): lines(h, t, 28.3, "2012년까지", f"{max(1, cnt(t))}대 도착", GOLD[1], 104); nums(h, t)
def o11(h, t): lines(h, t, 30.7, "국민 공모로 정한 이름", "피스아이", GOLD[1], 104); t > 31.7 and px.tag(h, (28, 446), "한반도 평화를 지키는 감시자")
def o12(h, t): k = pop(t, 33.3); d = px.sign(h, [34, 104 + k, 326, 172 + k], None); px.text(d, (188, 127 + k), "어떤 이름 붙일까요?", INK, FB22, "mt")
C = lambda a, b, z0, z1, x=180, y=335: lambda t: (x, y, z(t, a, b, z0, z1))
ep.scenes = [(0, e7, C(0, 2.8, 1.20, 1.05), o1), (2.8, add, C(2.8, 5.6, 1.0, 1.08), o2), (5.6, curv, C(5.6, 9.2, 1.0, 1.0, 180, 320), o3), (9.2, curv, C(9.2, 12.6, 1.0, 1.0, 180, 320), o4), (12.6, mesa, C(12.6, 15.4, 1.0, 1.12, 170, 330), o5), (15.4, dish, C(15.4, 18.6, 1.08, 1.0), o6), (18.6, top, C(18.6, 22.2, 1.0, 1.0, 180, 320), o7), (22.2, top, C(22.2, 24.8, 1.0, 1.0, 180, 320), o8),
             (24.8, ramp, C(24.8, 28.2, 1.0, 1.10, 170, 350), o9), (28.2, ramp, C(28.2, 30.6, 1.10, 1.02, 170, 350), o10), (30.6, front, C(30.6, 33.2, 1.0, 1.14), o11), (33.2, e7, C(33.2, 36, 1.05, 1.20), o12)]
ep.shakes = [(4.23, 3)]
SFX = [(0, "whoosh_rise"), (.2, "launch_roar"), (1.5, "coin_get"), (2.8, "whoosh_soft"), (3.5, "whoosh_rise"), (4.23, "clank"), (4.6, "blip"), (5.6, "whoosh_soft"), (5.8, "zap"), (6.4, "tick"), (7.3, "buzz_down"), (8.3, "tick"), (9.2, "whoosh_rise"), (10.0, "zap"), (10.9, "coin_get"), (11.8, "blip"), (12.6, "whoosh_soft"), (12.8, "pop_low"), (13.7, "blip"), (14.6, "zap"), (15.4, "whoosh_soft"), (15.6, "pop_low"), (16.3, "tick"), (17.2, "coin_get"), (18.0, "tick"), (18.6, "whoosh_soft"), (19.3, "zap"), (19.8, "blip"), (20.6, "zap"), (21.0, "blip"),
       (22.2, "whoosh_rise"), (22.5, "tick"), (22.8, "tick"), (23.2, "coin_get"), (24.0, "blip"), (24.8, "whoosh_soft"), (25.0, "pop_low"), (25.8, "tick"), (26.6, "coin_get"), (27.4, "blip"), (28.2, "whoosh_soft"), (28.4, "tick"), (28.8, "tick"), (29.2, "coin_get"), (30.0, "blip"), (30.6, "whoosh_rise"), (30.8, "launch_roar"), (31.7, "blip"), (32.5, "tick"), (33.2, "whoosh_soft"), (33.4, "pop_low"), (34.4, "launch_roar"), (35.4, "tick")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "recon")
