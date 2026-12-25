"""MD145 잠수함 안의 공기(원리 과학, 픽셀 v3, 36초, 맑은 낮 톤의 배 안 + 깊은 바다). 3D = mil/assets_px_subair.py → out/MD145/px3. 미국 공개 자료의 원리만 그린 개략 그림(국기·함명 없음). 사용법은 mil/V3_GUIDE.md
색 약속: 산소 파랑 / 수소 노랑 / 이산화탄소 회색 / 붙잡는 액체 초록
흐름: 바닷물+전기 → 파란 알갱이 → 깊은 바다의 단면 → 물 쪼개기 → 산소는 안·수소는 바다 + '산소만 채우면 끝일까?' → 회색이 쌓임 → 액체로 붙잡고 데워 내보냄 + '비상일 땐?' → 어둠 속 원통 → 산소 양초 직후 팔로우 칩 → 맑은 방 → 첫 단면"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_sci_mat as SMT; SMT.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 36.0; BGM = "ocean"
ep = Ep(ID, T, D, colors=56); A = ep.anc
T1B, T1C, T2, T3, T4, T5, T6, T7, T8, T9, T9B = 1.5, 2.8, 4.0, 8.5, 12.5, 16.5, 21.0, 25.0, 28.5, 32.5, 34.1
DEEP = ((10, 30, 66), (16, 52, 100), (24, 84, 142), (46, 128, 182), (112, 190, 214), (196, 236, 236)); DARK = ((9, 13, 34), (15, 23, 52), (24, 38, 76), (38, 58, 104), (62, 88, 138), (98, 130, 176)); BOLT = ((52, 96, 214), (126, 214, 250), (255, 255, 246)); px_tone.KEEP.update(DEEP + DARK + BOLT)
@lru_cache(None)
def have(n, i):
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
fr = lambda t, t0, n, fps=12: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
TEX = {"water": ((20, 62, 108), (32, 96, 146), (52, 134, 180), (104, 184, 208), (190, 234, 238)), "ice": ((70, 142, 190), (110, 180, 216), (156, 212, 234), (206, 238, 244), (250, 254, 250)), "amine": ((20, 84, 74), (34, 120, 98), (60, 160, 126), (116, 202, 158), (196, 244, 206))}
def level(a, name):
    m = np.zeros(a.shape[:2], bool); lv = np.zeros(a.shape[:2], np.float32)
    for k, c in enumerate(L.RAMP[name]): q = (a[..., :3] == c).all(-1) & (a[..., 3] > 0); m |= q; lv[q] = (.16, .52, .90)[k]
    return m, lv
def texture(a, t):
    """액체 면에 흘러가는 물결 빛을 얹는다(바닷물 · 맑은 물 · 붙잡는 액체)"""
    a = a.copy()
    for nm in TEX:
        m, lv = level(a, nm)
        if m.sum() > 60: k = 1.0 if nm != "ice" else .6; w = 1 - np.abs(2 * L.fbm((XS + 9 * math.sin(t * 1.7)) / (30 * k), (YS + t * 18) / (13 * k), 21, 3) - 1); a[m, :3] = L.steps(np.clip(lv * .78 + .10 + (w - .78) * .95, 0, 1), TEX[nm], .4)[m]
    return a
@lru_cache(1)
def hallbg(): return Image.fromarray(L.steps(np.clip(.20 + .5 * L.fbm(XS / 40, YS / 60, 3), 0, 1), L.RAMP["hall"], .5))
def sea(t, dx=0.0, floor=None, nb=26):
    """깊은 바다: 위는 밝고 아래는 어두운 물 + 비스듬한 빛줄기 + 물속 능선 + 솟는 거품"""
    d = np.clip((YS + 60) / 700, 0, 1); q = XS + dx * .3 + YS * .62; ray = np.clip((L.fbm(q / 30 + t * .10, q * 0 + 3 + t * .22, 85, 3) - .50) * 5, 0, 1) * (1 - d) ** 1.1; n = L.fbm((XS + dx + t * 7) / 60, YS / 26, 80, 4)
    a = L.steps(np.clip(.86 * (1 - d) ** 1.25 + ray * .36 + (n - .5) * .24, 0, 1), DEEP, .5)
    if floor:
        for k, (sp, y, c) in enumerate(((.5, floor, (DEEP[1], DEEP[2])), (1.0, floor + 58, (DEEP[0], DEEP[1])))):
            h = L.fbm((XS[0] + dx * sp + 300 * k) / 58, XS[0] * 0 + 4 + k, 31, 4) * 84 + y - 42; m = YS > h[None]; r = L.fbm((XS + dx * sp) / 13, YS / 7, 12 + k, 3); a[m] = np.array(c[0]); a[m & ((r > .56) | (YS < h[None] + 3))] = np.array(c[1])
    im = Image.fromarray(a.astype(np.uint8)); P = []
    for j in range(nb): u = (j * .381 + t * (.10 + .05 * (j % 4))) % 1; P.append(((j * 97 + 40 - dx) % 380 - 10 + 6 * math.sin(t * 2.2 + j), 650 - 680 * u, 1 + j % 4))
    return L.airbub(im, P, t, (DEEP[4], DEEP[5], BOLT[2]))
def lay(n, i, t, bg):
    q = K0(n, i); hz = int(A(q)["hz"][1]) if "hz" in A(q) else None; im = bg.copy(); s = PP.seq(D, q, None, None if hz is None else max(-600, min(560, hz))); s = Image.fromarray(texture(np.array(s), t)); im.paste(s, (0, 0), s); return im, A(q), np.asarray(s)
def air(im, t, n=20): return L.dust(im, t, n, 5, 200, 600, -14, (CREAM[1], CREAM[2], WHT[2]))
WHT = ((168, 200, 222), (214, 230, 236), (250, 250, 242))
def bolt(im, p, q, t, seed=0, amp=17, w=2, fork=3):
    """전기 불꽃: 두 점을 잇는 꺾은선이 1초에 15번 모양을 바꾼다"""
    rn = random.Random(int(t * 15) * 31 + seed); n = 9; dx, dy = q[0] - p[0], q[1] - p[1]; l = math.hypot(dx, dy) or 1; nx, ny = -dy / l, dx / l
    P = [(p[0] + dx * k / n + nx * (o := rn.uniform(-amp, amp) * (0 if k in (0, n) else 1)), p[1] + dy * k / n + ny * o) for k in range(n + 1)]; S_ = [(P, w)]
    for _ in range(fork): k = rn.randrange(2, n - 1); a = rn.uniform(-2.6, -.5); r = rn.uniform(16, 38); S_.append(([P[k], (P[k][0] + r * .5 * math.cos(a) + rn.uniform(-6, 6), P[k][1] + r * .5 * math.sin(a)), (P[k][0] + r * math.cos(a), P[k][1] + r * math.sin(a))], max(1, w - 1)))
    d = ImageDraw.Draw(im)
    for c, e in ((BOLT[0], 5), (BOLT[1], 2), (BOLT[2], 0)): [d.line([(int(x), int(y)) for x, y in Q], fill=c, width=ww + e) for Q, ww in S_]
    for x, y in (p, q): r = rn.randint(5, 8); [d.polygon([(x - rr, y), (x, y - rr // 3), (x + rr, y), (x, y + rr // 3)], fill=c) or d.polygon([(x, y - rr), (x + rr // 3, y), (x, y + rr), (x - rr // 3, y)], fill=c) for rr, c in ((r + 5, BOLT[1]), (r, BOLT[2]))]
    return im
def puffs(im, P, t, dens=1.0, cols=WHT, seed=2): return L.smoke(im, P, seed, cols, dens, 15, t)
def gloom(im, k, lit=None, warm=.0):
    """불 꺼진 방: 밝기만 남겨 남색 여섯 단계로. k=어두운 정도(0~1), lit=빛이 닿는 정도(0~1 그림). 경계는 디더 점으로만"""
    a = np.asarray(im.convert("RGB")).copy(); g = a.astype(np.float32) @ np.array([.30, .56, .14], np.float32) / 255; n = L.steps(np.clip(g * .92 - .06, 0, 1), DARK, .5); kq = 1.0 if k > .95 else round(k * 4) / 4; n = n if kq == 1 else (a * (1 - kq) + n * kq).astype(np.uint8); f = np.full(g.shape, float(kq > 0), np.float32)       # 전체가 어두워질 때는 그물무늬가 안 생기게 색을 네 단계로 통째로 낮춘다
    if lit is not None: f = f * (1 - np.clip(lit, 0, 1)); w = lit * warm > BT + .25; a[w & (g > .62)] = (255, 244, 196)
    m = f > BT * .98 + .01; a[m] = n[m]; return Image.fromarray(a)

# ---------------- 장면 그림 ----------------
def sub_(i, t, dx): return lay("b", i, t, sea(t, dx, 470))[0]
def s1(t):
    if t < T1B:
        im, a, s = lay("a", fr(t, 0, 20), t, hallbg()); p, q = a["e1"], a["e2"]; m = s[..., 3] > 0; on = 1 if t < .75 else (int(t * 15) % 5 != 4)
        if on: x, y = a["mid"]; im = L.light_splash(im, m, x, y, 92 + 10 * math.sin(t * 31), BOLT[1], BOLT[2], .26); im = bolt(im, p, q, t, 1, 20, 3, 5); im = bolt(im, p, q, t + .5, 7, 26, 1, 2)
        if t < .45 or .85 < t < 1.2: v = t if t < .45 else t - .85; im = L.streaks(im, *a["mid"], -90, 330, 26, 26 + 190 * v, 74 + 320 * v, 6 + int(t > .8), (BOLT[2], BOLT[1]))
        return im
    if t < T1C: return sub_(fr(t, T1B, 28), t, 30 * (t - T1B))
    return air(lay("c", fr(t, T1C, 16), t, hallbg())[0], t)
def s2(t):
    u = t - T2; im, a, s = lay("d", fr(t, T2, 54), t, hallbg()); p, q, c = a["e1"], a["e2"], a["drop"]; m = s[..., 3] > 0
    if 2.12 < u < 3.55 and (u < 2.6 or int(t * 15) % 5 != 4): im = L.light_splash(im, m, *c, 84 + 8 * math.sin(t * 29), BOLT[1], BOLT[2], .24); im = bolt(im, p, c, t, 3, 11, 2, 2); im = bolt(im, c, q, t, 5, 11, 2, 2)
    if 2.12 < u < 2.55: v = u - 2.12; im = L.streaks(im, *c, -90, 350, 24, 30 + 170 * v, 80 + 330 * v, 5, (BOLT[2], BOLT[1]))
    return air(im, t)
def s3(t): return air(lay("e", fr(t, T3, 48), t, sea(t, 9 * (t - T3), None, 34))[0], t, 12)
CO2 = L.RAMP["co2"]
def s4(t):
    u = t - T4; im, a, s = lay("f", fr(t, T4, 48), t, hallbg()); k = seg(u, .5, 3.8)
    P = [((j * 83 + (14 + 5 * (j % 3)) * t) % 460 - 50, (212 + 24 * (j % 3) + 8 * math.sin(j + t)) if j % 2 else (438 + 30 * (j % 4) + 8 * math.sin(j * 2 + t)), (20 + 9 * (j % 4)) * (.4 + .8 * k)) for j in range(22)]
    return puffs(im, P, t * .8, .62 * k, (CO2[1], (150, 146, 152), CO2[2])) if k > .02 else im
def s5(t):
    u = t - T5; im, a, s = lay("g", fr(t, T5, 54), t, hallbg()); x, y = a["inn"]; P = [(x - 76 + 13 * j + 5 * math.sin(t * 3 + j), y - 78 + 17 * j + 6 * math.sin(j * 2 + t * 2), 11 + 3 * (j % 3)) for j in range(7)]
    return air(puffs(im, P, t, .42, (CO2[1], (150, 146, 152), CO2[2])), t)
def s6(t):
    u = t - T6; im, a, s = lay("h", fr(t, T6, 48), t, sea(t, 9 * u, None, 34)); k = seg(u, .55, 1.3); m, _ = level(s, "amine")
    if k > 0: x, y = a["coil"]; im = L.light_splash(im, m, x + 36, y + 6, 128 + 6 * math.sin(t * 9), (240, 170, 70), (255, 214, 120), .50 * k)
    if u > .9: x, y = a["wl"]; im = puffs(im, [(x - 56 + 16 * j + 5 * math.sin(t * 2 + j), y - 8 - 34 * ((t * .8 + j * .37) % 1), 7 + 9 * ((t * .8 + j * .37) % 1)) for j in range(8)], t, .5 * seg(u, .9, 1.6))
    return air(im, t, 12)
def cone(a, t):
    """손전등 빛 부채꼴이 닿는 정도"""
    (x, y), (u, v) = a["lamp"], a["aim"]; an = math.atan2(v - y, u - x); r = np.hypot(XS - x, YS - y); d = np.abs((np.arctan2(YS - y, XS - x) - an + math.pi) % (2 * math.pi) - math.pi); return np.clip((.42 - d) * 9, 0, 1) * np.clip(1.5 - r / 330, 0, 1) * (r > 3), r
def s7(t):
    u = t - T7; im, a, s = lay("i", fr(t, T7, 42), t, hallbg()); k = max(.55 * (seg(u, .18, .26) - seg(u, .34, .44)), seg(u, .52, 1.0)); on = seg(u, .80, .92); c, r = cone(a, t); lit = np.maximum(c * on, .55 * np.clip(1 - r / 46, 0, 1) * on)
    im = gloom(im, k, lit, .9); return L.dust(im, t, 26, 5, 210, 480, -14, (DARK[4], DARK[5], DARK[5]) if k > .6 else (CREAM[1], CREAM[2], WHT[2]))
def s8(t):
    u = t - T8; im, a, s = lay("j", fr(t, T8, 48), t, hallbg()); x, y = a["fire"]; on = seg(u, .22, .5)
    if on > 0:
        w = abs(a["cr"][0] - a["can"][0]) * .80; o = L.fire(im, [(x - w * .72 + w * 1.44 * j / 6, y - 5 - 3 * math.sin(t * 9 + j * 2), w * .24, (11 + 5 * math.sin(t * 7 + j * 1.7)) * on, 0) for j in range(7)], 4, 8, t=-t * 3); q = np.array(o); kp = (np.abs(XS - x) > w * .98) | (YS > y + 4); q[kp] = np.asarray(im)[kp]; im = Image.fromarray(q)
    R_ = 34 + 40 * on + 620 * ease_(seg(u, .5, 2.6)) + 5 * math.sin(t * 13); r = np.hypot(XS - x, (YS - y) * .9); lit = np.clip((R_ - r) / 70, 0, 1) * max(on, .35 * seg(u, 0, .2)); im = gloom(im, 1.0, lit, .22 * (1 - seg(u, 1.4, 2.8)))
    if .24 < u < .75: im = L.streaks(im, x, y, -90, 200, 20, 20 + 160 * (u - .24), 50 + 250 * (u - .24), 6, (K[5], CREAM[2]))
    return air(im, t)
def s9(t):
    if t < T9B: return air(lay("k", fr(t, T9, 22), t, hallbg())[0], t)
    return sub_(3 + fr(t, T9B, 25), t, 30 * (t - T9B))
ease_ = lambda q: q * q * (3 - 2 * q)

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); px.text(d, (180, 150 + k), large, c, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k])
def chip(h, t, t0, s, x=22, y=460): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def o1(h, t):
    card(h, t, 1, -1, "잠수함이 숨 쉬는 법", "바닷물 → 산소?", L.RED)
    if .35 < t < T1B: tag(h, at("a", fr(t, 0, 20), t, "o"), (212, 262), "산소")
    if T1B + .55 < t < T1C: tag(h, at("b", fr(t, T1B, 28), t, "mid"), (24, 420), "미 원자력 잠수함(개략)")
def o2(h, t):
    i = fr(t, T2, 54); u = t - T2; card(h, t, 2, T2 + .1, "바닷물로 만든", "맑은 물 + 전기", GOLD[0])
    if .25 < u < 2.0: tag(h, at("d", i, t, "sea"), (24, 292), "바닷물")
    if .85 < u < 2.0: tag(h, at("d", i, t, "pure"), (232, 292), "맑은 물")
    if u > 3.15: tag(h, at("d", i, t, "o"), (24, 440), "산소"); tag(h, at("d", i, t, "h"), (240, 440), "수소")
def o3(h, t):
    i = fr(t, T3, 48); u = t - T3; card(h, t, 3, T3 + .1, "쪼개서 나온 둘", "산소 · 수소", GOLD[0])
    if .45 < u < 2.4: tag(h, at("e", i, t, "o"), (24, 440), "배 안으로")
    if 1.45 < u < 2.4: tag(h, at("e", i, t, "h"), (196, 330), "배 밖 바다로")
    if u > 2.4: chip(h, t, T3 + 2.4, "산소만 채우면 끝일까?")
def o4(h, t):
    i = fr(t, T4, 48); u = t - T4; card(h, t, 4, T4 + .1, "산소만 채우면", "끝?", L.RED)
    if u > .9: tag(h, at("f", i, t, "g"), (188, 446), "내쉰 이산화탄소")
def o5(h, t):
    i = fr(t, T5, 54); u = t - T5; card(h, t, 5, T5 + .1, "액체가 붙잡는다", "이산화탄소", GOLD[0])
    if u > 1.2: tag(h, at("g", i, t, "stick"), (24, 462), "회색만 붙잡힘")
    if u > 2.4: tag(h, at("g", i, t, "out"), (226, 296), "맑은 공기")
def o6(h, t):
    i = fr(t, T6, 48); u = t - T6; card(h, t, 6, T6 + .1, "붙잡은 다음에는", "데우기 → 배출", GOLD[0])
    if .35 < u < 2.2: tag(h, at("h", i, t, "coil"), (24, 462), "뜨거운 관")
    if u > 2.2: chip(h, t, T6 + 2.2, "비상일 땐 어떻게 할까?")
def o7(h, t):
    i = fr(t, T7, 42); u = t - T7; card(h, t, 7, T7 + .1, "산소가 줄어든다면", "비상?", L.RED)
    if u > 1.9: tag(h, at("i", i, t, "can"), (212, 446), "이 원통은?")
def o8(h, t):
    i = fr(t, T8, 48); u = t - T8; card(h, t, 8, T8 + .1, "불붙이면 산소가", "산소 양초", GOLD[0])
    if .7 < u < 2.2: tag(h, at("j", i, t, "fire"), (24, 440), "타 내려가는 덩어리")
    if u > 2.25: chip(h, t, T8 + 2.25, "더 신기한 원리는 프로필에")
def o9(h, t):
    card(h, t, 9, T9 + .1, "숨 쉬는 공기의 비밀", "만들기 → 빼기", GOLD[0])
ep.scenes = [(0, s1, lambda t: (180, 340, 1.20 - .18 * out_cubic(seg(t, 0, .9)) - .02 * seg(t, .9, T1B)) if t < T1B else (180, 330, 1.0) if t < T1C else (180, 280, 1.0 + .10 * out_cubic(seg(t, T1C, T2))), o1),
             (T2, s2, lambda t: (180, 296, z(t, T2, T3, 1.08, 1.12)), o2), (T3, s3, lambda t: (180, 330, z(t, T3, T4, 1.0, 1.05)), o3), (T4, s4, lambda t: (180, 300, z(t, T4, T5, 1.0, 1.08)), o4), (T5, s5, lambda t: (180, 340, z(t, T5, T6, 1.0, 1.05)), o5),
             (T6, s6, lambda t: (180, 340, z(t, T6, T7, 1.0, 1.05)), o6), (T7, s7, lambda t: (230, 330, z(t, T7, T8, 1.0, 1.08)), o7), (T8, s8, lambda t: (190, 320, z(t, T8, T9, 1.06, 1.0)), o8), (T9, s9, lambda t: (180, 300, z(t, T9, T9B, 1.0, 1.05)) if t < T9B else (180, 330, 1.0), o9)]
ep.shakes = [(.03, 3), (.86, 2), (T2 + 2.12, 3), (T3 + 2.1, 2), (T6 + 2.2, 2), (T7 + .52, 2), (T8 + .24, 3)]
SFX = [(0, "boom"), (.02, "hit_crunch"), (.1, "whoosh_rise"), (.4, "blip"), (.86, "pop_low"), (T1B, "whoosh_soft"), (T1B + .6, "blip"), (T1C, "whoosh_soft"), (T1C + .3, "whoosh_rise"), (T2, "whoosh_soft"), (T2 + .25, "blip"), (T2 + .85, "blip"), (T2 + 1.5, "tick"), (T2 + 2.12, "hit_crunch"), (T2 + 2.5, "pop_low"), (T2 + 3.15, "blip"), (T2 + 3.7, "tick"),
       (T3, "whoosh_soft"), (T3 + .45, "blip"), (T3 + 1.45, "blip"), (T3 + 2.1, "pop_low"), (T3 + 2.45, "blip_soft"), (T3 + 3.2, "tick"), (T4, "whoosh_soft"), (T4 + .5, "pop_low"), (T4 + .9, "blip"), (T4 + 1.8, "pop_low"), (T4 + 2.6, "tick"), (T4 + 3.2, "pop_low"), (T5, "whoosh_soft"), (T5 + .75, "pop_low"), (T5 + 1.2, "blip"), (T5 + 1.8, "tick"), (T5 + 2.4, "blip"), (T5 + 3.2, "tick"), (T5 + 3.9, "blip_soft"),
       (T6, "whoosh_soft"), (T6 + .4, "blip"), (T6 + .9, "whoosh_rise"), (T6 + 1.6, "pop_low"), (T6 + 2.25, "blip_soft"), (T6 + 3.1, "tick"), (T7, "whoosh_soft"), (T7 + .2, "tick"), (T7 + .5, "buzz_down"), (T7 + .82, "clank"), (T7 + 1.9, "blip"), (T7 + 2.7, "tick"), (T8, "whoosh_soft"), (T8 + .24, "boom"), (T8 + .7, "blip"), (T8 + 1.4, "whoosh_rise"), (T8 + 2.3, "coin_get"), (T8 + 3.2, "tick"), (T9, "whoosh_soft"), (T9 + .4, "whoosh_rise"), (T9 + 1.6, "whoosh_soft"), (T9 + 2.4, "blip_soft"), (T9 + 3.1, "whoosh_rise")]
def frame(t):
    out = ep.frame(t); return px.dissolve(out, ep.frame(0), seg(t, T - .3, T)) if t > T - .3 else out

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
