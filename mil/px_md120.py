"""MD120 한국형 3축 체계 (방어망 시뮬레이션, 픽셀 v3 재제작, 34초) → out/MD120/MD120.mp4 + contact.png
사용: python mil/px_md120.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_shield.py → out/px3_md120)
흐름: 밤 도시 앞 돌 단에서 기둥 셋이 솟음(찾는 접시·막는 방패·되갚는 화살) → 1축: 밤 언덕의 발사 차량이 미사일을 세우는 징후(10단계) → 발사 전에 타격
→ 2축: 도시 위로 떨어지는 미사일을 공중에서 요격 → 3축: 하나를 쏘면 여럿이 돌아간다 → 기둥 셋으로 시간 순서 → 지붕 '억제'가 얹힘 → 질문.
사실: 한국민족문화대백과·정책브리핑·YTN·서울신문·아주경제·CFR 중 2곳 이상. 장비 모양·지형은 개략 그림, 타격 대상·보유 무기·반응 시간·도입 연도는 넣지 않는다."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
px.SAFE = True
D = "out/px3_md120"; ep = Ep("MD120", 34.0, D); A = ep.anc
def nite(im, n, dx=0, dy=0, **k): s = ep.spr(n, night=True, **k)[0]; im.paste(s, (int(round(dx)), int(round(dy))), s); return im
def windows(im, n, t, cls=None):
    """불 켜진 창·가로등: 크림+금색, 몇 개는 깜박"""
    m = ep.spr(n)[2] == "lamp"; c = ((XS // 3) * 7 + (YS // 4) * 13) % 97; im = put(im, K[5], m); im = put(im, CREAM[2], m & (c % 3 == 0)); return put(im, K[2], m & (c == int(t * 1.7) * 11 % 97))
# ---------------- 기둥 셋 ----------------
@lru_cache(None)
def pbg(): im = L.night_sky(470, 3, moon=(318, 214, 13), stars=80); return nite(im, "plinth")
GZ = A("pil1")["foot"][1]; PX3 = [A(f"pil{q}")["foot"][0] for q in range(3)]
def pillars(t, up=(1, 1, 1), hot=None, roof=None, shakeq=None):
    """up=기둥마다 솟은 정도, hot=비출 기둥(None=모두), roof=지붕이 내려온 정도"""
    im = windows(pbg().copy(), "plinth", t)
    for q in range(3):
        if up[q] <= 0: continue
        n = f"pil{q}"; dy = 330 * (1 - up[q]); on = hot is None or q in hot; s, m, cls, _ = ep.spr(n, night=not on); mm = shifted(m, 0, dy) & (YS < GZ + 14); im = put(im, shifted(np.asarray(s)[..., :3], 0, dy), mm)
        if on and hot is not None: im = L.light_splash(im, mm, *A(n)["top"], 60, K[5], CREAM[2], .30 + .15 * math.sin(t * 6))
        if 0 < up[q] < 1: im = L.smoke(im, [(PX3[q] - 40 + 16 * k, GZ + 8 - 3 * (k % 3), 9 + 3 * (k % 2)) for k in range(6)], 3 + q, (K[1], K[2], S[1], S[2]), .9, 11, t=t * 3); im = L.debris(im, t % .5, 12, PX3[q], GZ + 6, q, (30, 110), (-160, -20), 220, .5, (S[1], S[2], K[2]))
    if roof is not None: im = ep.over(im, "lintel", 0, -230 * (1 - roof))
    q = np.array(im); q[16:] = q[:-16].copy(); im = Image.fromarray(q)                          # 큰 제목 자리만큼 아래로
    return L.dust(im, t, 34, 5, 140, 580, -10, (K[4], S[2], CREAM[1]))
def rise(t, t0): return .80 + .20 * out_back(clamp(seg(t, t0, t0 + .6))) if t > t0 else .80 + .02 * math.sin(t * 9 + t0)   # 첫 화면부터 기둥 머리가 보이게
def hook(t): return pillars(t, [min(1.03, rise(t, .1 + q * .45)) for q in range(3)])
def three(t): return pillars(t, hot=(min(2, int((t - 2.6) / .75)),) if t < 4.85 else None)
# ---------------- 1축 ----------------
HH_ = A("hill")["hz"][1] + 1
@lru_cache(None)
def hbg(): im = L.night_sky(HH_, 7, moon=(300, 226, 14), stars=100); im = L.ridge(im, HH_, 60, 5, (K[0], K[1], K[2])); im = L.ridge(im, HH_, 28, 11, (INK, K[0], K[1]), 40, 40); return nite(im, "hill", hz=HH_)
SCAN = (Q[2], Q[3], CREAM[2])
def hill(t, i, eye=True):
    im = hbg().copy(); n = f"tel{i}"; a = A(n); im = put(im, INK, (((XS - 182) / 130) ** 2 + ((YS - a["base"][1] - 4) / 13) ** 2 < 1) & (BT < .75)); im = nite(im, n); m = ep.mask(n)
    if eye:                                                                                   # 하늘에서 훑는 빛
        x0, y0 = 60 + 20 * math.sin(t * .8), 214; tx = 180 + 110 * math.sin(t * 1.5); an = np.degrees(np.arctan2(YS - y0, XS - x0)) - math.degrees(math.atan2(a["base"][1] - y0, tx - x0)); f = (np.abs(an) < 13) & (YS > y0) & (YS < a["base"][1] + 26); e = 1 - np.abs(an) / 13; im = put(im, Q[2], f & (e * .30 > BT)); im = put(im, Q[3], f & m & (e * .75 > BT)); r = np.hypot(XS - x0, YS - y0); im = put(im, CREAM[2], f & ((r - t * 120) % 46 < 2) & (e > BT)); d = ImageDraw.Draw(im); d.rectangle([x0 - 5, y0 - 4, x0 + 5, y0 + 4], fill=S[2], outline=INK); [d.rectangle([x0 + s * 14 - 7, y0 - 3, x0 + s * 14 + 7, y0 + 3], fill=Q[2], outline=INK) for s in (-1, 1)]; d.line([x0, y0 + 4, x0, y0 + 9], fill=CREAM[2])
    return L.meadow(L.dust(im, t, 26, 5, 300, 600, -14, (K[2], S[1], S[2])), t, 574, 5, t * 5, 170)
def axis1(t):
    i = int(round(9 * in_out(seg(t, 5.4, 8.6)))); im = hill(t, i); a = A(f"tel{i}")
    if t > 6.2: d = ImageDraw.Draw(im); w = 118 + 4 * math.sin(t * 7); h = 78; cy = a["base"][1] - 50; px.brackets(d, [182 - w, cy - h, 182 + w, cy + h + 12], L.RED, 12, 0)
    return im
HIT = 9.7
def strike(t):
    """쏘기 전에 발사 원점을 먼저(개념): 오른쪽 위에서 날아온 화살"""
    f = t - 8.2; im = hill(t, 9 - int(6.99 * in_cubic(clamp((t - HIT - .1) / .8))), eye=t < HIT); bx, by = 112, A("tel9")["base"][1] - 30
    if t < HIT:
        u = in_cubic(clamp(f / (HIT - 8.2))) * .85 + .15 * clamp(f / (HIT - 8.2)); x, y = 400 + (bx - 400) * u, 150 + (by - 150) * u; im = L.contrail(im, (x + 8, y - 6), (430, 128), 3, 10, t, 300, .9, 0, 1, 7, (K[2], S[1], CREAM[1], CREAM[2]), .8); im = fire(im, [(x + 14 + 5 * q, y - 10 - 4 * q, 6 - q) for q in range(5)], 3, 6, t=t * 4); s = ep.crop("rnds"); im.paste(s, (int(x - s.width / 2), int(y - s.height / 2)), s)
    else:
        a = t - HIT; g = out_cubic(min(1, a / .9)); im = L.light_splash(im, YS > by - 60, bx, by, int(110 * (1 - .5 * min(1, a / 1.7))), K[3], K[4], .6 * (1 - a / 2)); im = L.smoke(im, [(bx + (k - 4) * 17 * g, by - 26 * g - 18 * a - (k * 7 % 4) * 11, 15 + 15 * g + (k % 3) * 4) for k in range(9)], 5, (INK, K[0], K[1], E[1]), .95, 15, t=t * 1.5); im = fire(im, [(bx + (k - 3.5) * 15 * g, by - 12 - (k * 5 % 4) * 12 * g, max(0, (26 - (k % 3) * 5) * (1 - a / 2.1))) for k in range(8)], 4, 13, t=t * 2.4); im = L.debris(im, a, 46, bx, by, 6, (70, 260), (-175, -5), 220, 1.6, (K[5], K[4], S[1], INK))
    return im
# ---------------- 2축 ----------------
HC = A("city")["hz"][1] + 1
@lru_cache(None)
def cbg():
    im = L.night_sky(HC + 40, 5, moon=(306, 220, 14), stars=110); im = L.ridge(im, HC + 34, 40, 5, (K[0], K[1], K[2])); return nite(im, "city", hz=HC)
def city(t):
    im = windows(cbg().copy(), "city", t); m = ep.spr("city", hz=HC)[2] == "teal"; ref = (((YS * 1.0 + 3 * np.sin(XS / 7 + t * 3)).astype(int) % 5) < 2) & ((XS // 4 * 7) % 11 < 4); im = put(im, Q[0], m); im = put(im, Q[1], m & (((YS + t * 5) % 4) < 1)); return put(im, K[4], m & ref & (BT < .75))
KX, KY = 178, 262
def inter(t):
    f = t - 11.4; im = city(t); u = clamp(f / 3.4); X = lambda v: (372 + (KX - 372) * v, 150 + (KY - 150) * v); T0 = 13.1; c = A("rndm")["c"]
    if t < 14.8:
        x, y = X(min(1, u)); im = fire(im, [(x + 9 + 6 * q, y - 5 - 4 * q, 7 - q) for q in range(6)], 3, 7, t=t * 4); im = L.contrail(im, (x + 14, y - 8), (400, 134), 4, 12, t, 300, .8, 0, 1, 7, (K[2], K[3], S[1], CREAM[1]), .9); im = ep.over(im, "rndm", x - c[0], y - c[1])
        if t > 12: px.brackets(ImageDraw.Draw(im), [int(x) - 24, int(y) - 22, int(x) + 24, int(y) + 22], L.RED, 8, 0)
        if t > T0:
            v = in_out(clamp((t - T0) / (14.8 - T0))) ; g = A("city")["roof"]; q = lambda w: (g[0] + 10 + (KX - g[0] - 10) * w ** 1.25, g[1] + (KY - g[1]) * w); ix, iy = q(v); c2 = A("dartu")["c"]; P = [q(max(0, v - .06 * k)) for k in range(14)]; im = L.smoke(im, [(p[0], p[1], 4 + .8 * k) for k, p in enumerate(P)], 4, (K[1], S[1], CREAM[1], CREAM[2]), .9, 9, t=t * 3); im = fire(im, [(ix - 4 - 2 * k, iy + 12 + 5 * k, 5 - k) for k in range(4)], 3, 6, t=t * 4); im = ep.over(im, "dartu", ix - c2[0], iy - c2[1])
    else: im = burst(im, t - 14.8, KX, KY, t)
    return L.dust(im, t, 20, 5, 140, 420, -14, (K[2], S[1], S[2]))
def burst(im, a, x, y, t, k=1.0):
    g = out_cubic(min(1, a / .8)); im = L.light_splash(im, YS > y + 40, x, 400, 170, K[2], K[3], .32 * max(0, 1 - a / 1.8)); im = L.smoke(im, [(x + 44 * k * g * math.cos(q * .9), y + 32 * k * g * math.sin(q * .9) + 6 * a, (12 + 16 * g) * k) for q in range(7)], 5, (K[0], K[1], K[2], K[3]), max(0, 1 - a / 3.2), 14, t=t * 1.4); im = fire(im, [(x + 24 * k * g * math.cos(q * 1.26), y + 20 * k * g * math.sin(q * 1.26), max(0, (24 - (q % 2) * 6) * k * (1 - a / 1.9))) for q in range(5)], 4, 12, t=t * 2.4); im = L.debris(im, a, 60, x, y, 6, (40, 230), (0, 360), 90, 2.8, (CREAM[2], K[5], K[4], L.RED)); a < .12 and px.star(ImageDraw.Draw(im), x, y, 46); return im
def safe(t): im = city(t); im = burst(im, (t - 14.8) * .8, KX, KY, t); return L.dust(im, t, 20, 5, 140, 420, -14, (K[2], S[1], S[2]))
# ---------------- 3축 ----------------
def salvo(t):
    """작은 화살 하나가 들어오면 큰 화살 여럿이 나간다(개념)"""
    f = t - 17.6; im = city(t); c = A("dartu")["c"]
    if f < 1.1:
        u = f / 1.1; x, y = 350 - 170 * u, 200 + 120 * u ** 1.3; s = ep.crop("rnds"); im = fire(im, [(x + 6 + 5 * q, y - 4 - 3 * q, 4 - .8 * q) for q in range(4)], 3, 5, t=t * 4); im.paste(s, (int(x - s.width / 2), int(y - s.height / 2)), s)
    elif f < 2.2: im = L.smoke(im, [(180 + (k - 3) * 9, 330 - 9 * (f - 1.1) * k, 8 + k) for k in range(6)], 5, (K[0], K[1], K[2], S[1]), 1 - (f - 1.1) / 1.2, 11, t=t); f < 1.25 and px.star(ImageDraw.Draw(im), 180, 326, 24)
    for k in range(9):
        t0 = 1.5 + k * .24 + (2.4 if k > 5 else 0) * 0; v = (f - t0) / 2.2
        if v <= 0: continue
        v %= 1.25
        if v > 1.15: continue
        x0 = 34 + (k * 83) % 270; e = in_cubic(v) * .5 + v * .5; x = x0 + 70 * e * e; y = 440 - 40 * (k % 3) - 330 * e; P = [(x0 + 70 * w * w, 440 - 40 * (k % 3) - 330 * w) for w in [max(0, e - .05 * q) for q in range(16)]]; im = L.smoke(im, [(p[0], p[1] + 14, 3.5 + .75 * q) for q, p in enumerate(P)], 4 + k, (K[1], S[1], CREAM[1], CREAM[2]), .85, 9, t=t * 3); im = fire(im, [(x - 3 - 2 * q, y + 15 + 6 * q, 6.5 - 1.2 * q) for q in range(5)], 3, 7, t=t * 4); im = ep.over(im, "dartu", x - c[0], y - c[1]); im = L.light_splash(im, YS > 330, x0, 440, 44, K[3], K[4], .4 * max(0, 1 - v * 2.5))
    return L.dust(im, t, 20, 5, 140, 420, -14, (K[3], K[4], S[2]))
# ---------------- 시간 순서·억제 ----------------
def when(t): return pillars(t, hot=(min(2, int((t - 24.4) / 1.05)),))
def roof(t): u = in_cubic(seg(t, 27.7, 28.5)); b = -.02 * math.sin((t - 28.5) * 30) * math.exp(-(t - 28.5) * 6) if t > 28.5 else 0; im = pillars(t, roof=u + b); return L.smoke(im, [(24 + 44 * k, 262 - 4 * (k % 2) - 20 * (t - 28.5), 8 + 9 * (t - 28.5)) for k in range(8)], 5, (K[1], K[2], S[1], S[2]), .9 * (1 - (t - 28.5) / .9), 11, t=t * 2) if 28.5 < t < 29.4 else im
def ask(t): return pillars(t, hot=(int((t - 30.6) / .85) % 3,), roof=1)

z = lambda t, a, b, z0, z1, d=.8: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))
ep.scenes = [(0, hook, lambda t: (180, 205, z(t, 0, 2.6, 1.08, 1.04))), (2.6, three, lambda t: (180, 205, z(t, 2.6, 5.2, 1.04, 1.12))), (5.2, axis1, lambda t: (182, 345, z(t, 5.2, 8.2, 1.3, 1.08))), (8.2, strike, lambda t: (182, 345, z(t, 8.2, 11.4, 1.08, 1.20))), (11.4, inter, lambda t: (180, 335, z(t, 11.4, 14.6, 1.25, 1.10))), (14.6, safe, lambda t: (180, 335, z(t, 14.6, 17.6, 1.10, 1.02, .3))),
    (17.6, salvo, lambda t: (180, 335, z(t, 17.6, 24.4, 1.25, 1.06))), (24.4, when, lambda t: (180, 205, z(t, 24.4, 27.6, 1.2, 1.06))), (27.6, roof, lambda t: (180, 205, z(t, 27.6, 30.6, 1.08, 1.02))), (30.6, ask, lambda t: (180, 205, z(t, 30.6, 34, 1.02, 1.12)))]
# ---------------- 글자(고정층) ----------------
def foot(h, t, S_, on=None):
    for q, s in enumerate(S_):
        if on is None or t > on[q]: x, y = ep.at(t, *A(f"pil{q}")["mid"]); w = 11 * len(s) + 8; px.tag(h, (int(clamp(x - w / 2, 18, 294 - w)), 452 - (q % 2) * 0), s)
def o1(h, t): d = px.sign(h, [34, 104, 326, 190], None); px.text(d, (190, 115), "미사일 위협에 대비하는", INK, FB22, "mt"); px.text(d, (180, 152), "세 개의 축?", GOLD[0], FB22, "mt")
def o2(h, t): lines(h, t, 2.8, "한국형", "3축 체계", GOLD[1]); foot(h, t, ("킬체인", "KAMD", "KMPR"), (2.8, 3.4, 4.1))
def o3(h, t):
    lines(h, t, 5.4, "1축 킬체인", "쏘기 전에", GOLD[1])
    if t > 6.3: tag(h, ep.at(t, *A("tel5")["base"]), (40, 452), "발사 징후")
def o4(h, t): lines(h, t, 8.4, "발사 원점을", "먼저 타격", L.RED); px.tag(h, (40, 452), "개념 그림")
def o5(h, t):
    lines(h, t, 11.6, "2축 KAMD", "공중에서", GOLD[1])
    if 12 < t < 14.6: u = clamp((t - 11.4) / 3.4); tag(h, ep.at(t, 372 + (KX - 372) * u, 150 + (KY - 150) * u + 20), (30, 330), "날아오는 미사일")
def o6(h, t): lines(h, t, 14.8, "땅에", "떨어지기 전에", GOLD[1], sc=1)
def o7(h, t):
    if t < 21: lines(h, t, 17.8, "3축 KMPR", "대량 응징·보복", L.RED, sc=1)
    else: lines(h, t, 21.0, "공격하면", "더 크게", L.RED)
def o8(h, t): q = min(2, int((t - 24.4) / 1.05)); lines(h, t, 24.4 + q * 1.05, "언제 움직이나", ("발사 전", "날아오는 중", "공격받은 뒤")[q], GOLD[1], sc=2 if q == 0 else 1); foot(h, t, ("킬체인", "KAMD", "KMPR"))
def o9(h, t): lines(h, t, 28.5 if t > 28.5 else 27.8, "처음부터 못 쏘게", "억제", GOLD[1])
def o10(h, t):
    if t > 30.8: k = pop(t, 30.8); d = px.sign(h, [34, 104 + k, 326, 172 + k], None); px.text(d, (185, 127 + k), "가장 어려운 건?", INK, FB22, "mt")
    foot(h, t, ("킬체인", "KAMD", "KMPR"))
ep.scenes = [(*q, o) for q, o in zip(ep.scenes, (o1, o2, o3, o4, o5, o6, o7, o8, o9, o10))]; ep.shakes = [(.6, 2), (1.05, 2), (1.5, 2), (HIT, 3), (14.8, 3), (28.5, 3)]
SFX = [(0, "whoosh_rise"), (.55, "boom"), (1.0, "boom"), (1.45, "boom"), (2.1, "clank"), (2.6, "whoosh_soft"), (2.8, "pop_low"), (3.35, "blip"), (4.1, "blip"), (4.85, "coin_get"), (5.2, "whoosh_soft"), (5.4, "pop_low"), (6.2, "lock_beep"), (6.9, "radar_ping"), (7.6, "alarm_2tone"), (8.2, "whoosh_rise"), (8.4, "pop_low"), (9.0, "launch_roar"), (HIT, "boom"), (HIT + .02, "hit_crunch"), (10.7, "clank"), (11.4, "whoosh_soft"), (11.6, "pop_low"), (12, "lock_beep"), (13.1, "launch_roar"), (14.0, "whoosh_rise"), (14.8, "boom"), (14.82, "hit_crunch"), (15.8, "clank"), (16.7, "blip_soft"), (17.6, "whoosh_soft"), (17.8, "pop_low"), (18.7, "hit_crunch"), (19.1, "launch_roar"), (20, "launch_roar"), (21, "pop_low"), (21.4, "launch_roar"), (22.6, "whoosh_rise"), (23.6, "launch_roar"), (24.4, "pop_low"), (25.45, "pop_low"), (26.5, "pop_low"), (27.6, "whoosh_rise"), (28.5, "boom"), (28.52, "clank"), (29.6, "coin_get"), (30.6, "whoosh_soft"), (30.8, "pop_low"), (31.45, "tick"), (32.3, "tick"), (33.15, "tick"), (33.6, "blip_soft")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "briefing")
