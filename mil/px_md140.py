"""MD140 항공모함 캐터펄트와 착함 갈고리(원리 과학, 픽셀 v3, 37초, 노을). 3D = mil/assets_px_carrier.py → out/MD140/px3. 사용법은 mil/V3_GUIDE.md
흐름: 갑판 끝 발진 → 갑판 아래 증기 단면 → 활주 → 바퀴가 닿음·조종석 → 갈고리 → 줄 4개 → V자로 멈춤 → 줄을 놓치면 다시 이륙 → 캐터펄트로 돌아와 첫 장면"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
from px_kit3 import *
import px_ppl as PP, px_tank_mat as TK; TK.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 37.0; BGM = "recon"
ep = Ep(ID, T, D, colors=56); A = ep.anc
T2, T3, T4, T4B, T5, T6, T7, T8, T9 = 4.0, 8.5, 12.5, 14.2, 16.5, 21.0, 25.0, 29.0, 33.5
@lru_cache(None)
def have(n, i):
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
fr = lambda t, t0, n, fps=12: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
sky = lru_cache(24)(lambda hz: L.sky(hz, 5))
STM = ((70, 82, 98), (128, 138, 146), (196, 200, 194), CREAM[2])                                         # 김: 그늘 → 해 받은 쪽
def lay(n, i, t, dx=0.0):
    q = K0(n, i); hz = max(20, min(600, int(A(q)["hz"][1]))); im = L.ocean(sky(hz).copy(), hz, t, dx); s = PP.seq(D, q); im.paste(s, (0, 0), s); return im, A(q)
def air(im, t, n=22): return L.dust(im, t, n, 5, 230, 600, -34, (K[5], CREAM[1], S[1]))
def hot(im, a, t, k=1.0, line=True):
    """엔진 뒤 공기 물결: 배기구 뒤 그림을 일렁이게 밀고 옅은 결을 얹는다(불꽃 없음)"""
    if k <= .02: return im
    src = np.asarray(im); out = src.copy(); m0 = np.zeros((H, W), bool); d = np.array(a["e0"]) - np.array(a["nose"]); d = d / max(1e-6, np.hypot(*d)); r0 = max(5, math.dist(a["e0"], a["e1"]) * .30); ln = 40 + 130 * k
    for e in ("e0", "e1"):
        X, Y = XS - a[e][0], YS - a[e][1]; u = X * d[0] + Y * d[1]; v = -X * d[1] + Y * d[0]; f = np.clip(1 - u / ln, 0, 1); wd = r0 * (1 + u / ln * 1.5); m = (u > 2) & (u < ln) & (np.abs(v) < wd * (.8 + .25 * np.sin(u / 7 - t * 16)))
        s = np.round(4.0 * k * f * np.sin(u / 5.2 - t * 23 + v / 6)).astype(int); yy, xx = np.nonzero(m); out[yy, xx] = src[np.clip(yy + s[yy, xx], 0, H - 1), np.clip(xx + s[yy, xx] // 2, 0, W - 1)]
        ph = (u - t * 170 + 5 * np.cos(v / np.maximum(wd, 1) * 1.5)) % 23; m0 |= m & (ph < 2.4) & (BT < .62 * f * k)
    return L.put(Image.fromarray(out), CREAM[1], m0) if line else Image.fromarray(out)
def mist(im, p0, p1, h0, h1, t, k=1.0, wind=46, seed=6):
    """p0→p1 선(바닥)에서 피어 바닥을 스치는 옅은 김. h0·h1=양 끝 높이(그림 칸), k=짙기(수 또는 x에 따른 배열)"""
    if p0[0] > p1[0]: p0, p1, h0, h1 = p1, p0, h1, h0
    u = (XS - p0[0]) / max(1, p1[0] - p0[0]); q = np.clip(u, 0, 1); base = p0[1] + (p1[1] - p0[1]) * u; hh = np.maximum(3, h0 + (h1 - h0) * q); dy = (base + hh * .22 - YS) / hh
    n = L.fbm((XS - t * wind) / (hh * .75 + 7), (YS + t * 15) / (hh * .40 + 5), seed) * .72 + L.fbm((XS - t * wind * 1.6) / (hh * .28 + 4), (YS + t * 22) / (hh * .18 + 3), seed + 5) * .42
    env = np.clip(dy * 5, 0, 1) * np.clip(1.05 - dy, 0, 1) ** .8 * np.clip(u * 9 + .6, 0, 1) * np.clip((1 - u) * 9 + .6, 0, 1); v = n * 1.05 + env * .62 - .80 + (np.asarray(k) - 1) * .30
    m = (env > 0) & (v > .10 + BT * .16); return L.put(im, L.steps(np.clip((n - .56) * 2.6 + .34 + dy * .30, 0, 1), STM, .55), m)
def steam(im, a, t, k=1.0, x=0.0):
    """캐터펄트 홈의 김. x=기체가 달려간 거리(m): 지나간 자리는 더 짙다"""
    q0, q1 = a["s0"], a["s11"]
    if q1[1] > 700 or q1[0] < -300: q1 = a["s8"]
    front = a["ng"][0]; kk = k + (.9 * np.clip((XS - front) / 60, 0, 1) if x > .5 else 0); return mist(im, q1, q0, 58 + 26 * min(1, x / 6), 12 + 7 * min(1, x / 6), t, kk)
def sparks(im, p, t, t0, n=16, seed=5, k=1.0): return L.debris(im, t - t0, n, p[0], p[1], seed, spd=(40 * k, 130 * k), ang=(-70, -5), g=190, life=.55, cols=(K[4], K[5], CREAM[2]))

# ---------------- 장면 그림 ----------------
A0 = .45                                                                                                 # 첫 장면은 발진 .15초 전에서 시작
def s1(t):
    t += A0; i = fr(t, 0, 54); im, a = lay("a", i, t); u = i / 12; im = hot(im, a, t, .55 if u < 1.2 else .9, u < 1.5)
    if u < 1.05: im = steam(im, a, t, .75 - 1.3 * seg(u, .7, 1.05))
    if u > .58: h0, h1 = abs(a["t0"][1] - a["t0h"][1]), abs(a["t1"][1] - a["t1h"][1]); im = mist(im, a["t0"], a["t1"], min(70, h0), min(95, h1), t, .9 + .4 * seg(u, .58, .9) - 2.4 * seg(u, 2.3, 2.9), 90) if u < 2.9 else im
    if .6 < t < 2.1: im = L.streaks(im, 180, 330, 0 if t < 1.7 else 20, 30, 12, 70, 230, int(t * 12), (CREAM[2], STM[2], K[4]))
    return air(im, t)
def tube(im, a, t, u):
    """잘린 관 속: 뒤쪽에서 밀려드는 증기가 피스톤을 민다"""
    x0 = a["pis"][0]; y0, y1 = a["pt"][1] + 2, a["pb"][1] - 2; m = (XS > x0) & (YS > y0) & (YS < y1); fl = t * 120 + 60 * u
    v = L.fbm((XS + fl) / 26, YS / 11, 7) * .75 + L.fbm((XS + fl * 1.5) / 9, YS / 5, 3) * .35 + .20 * np.exp(-((XS - x0) / 34) ** 2) - .16 * np.abs((YS - (y0 + y1) / 2) / (y1 - y0) * 2) ** 2 - .04
    im = Image.fromarray(np.where(m[..., None], L.steps(np.clip(v, 0, 1), (STM[0], STM[1], STM[2], CREAM[2]), .5), np.asarray(im)).astype(np.uint8)); d = ImageDraw.Draw(im)
    for k in range(5):                                                                                # 밀어내는 방향 화살표
        x = x0 + 26 + (k * 46 - t * 70) % 230; y = (y0 + y1) / 2 + (-9, 9, 0)[k % 3]
        if x < 350: d.line([x, y, x + 15, y], fill=INK, width=5); d.polygon([(x - 8, y), (x + 3, y - 7), (x + 3, y + 7)], fill=INK); d.line([x, y, x + 14, y], fill=L.RED, width=3); d.polygon([(x - 5, y), (x + 2, y - 4), (x + 2, y + 4)], fill=L.RED)
    return im
def s2(t):
    i = fr(t, T2, 54); u = i / 53; im, a = lay("b", i, t, -60 * u); im = tube(im, a, t, u); p = a["ring"]
    im = mist(im, (p[0] + 12, p[1] + 12), (400, p[1] + 14), 34, 26, t, 1.0); return air(im, t)
def s3(t):
    i = fr(t, T3, 48); u = i / 12; im, a = lay("c", i, t, -34 * u ** 1.75); im = hot(im, a, t, .8); g = 1 - seg(t, T3 + 2.0, T3 + 2.75)
    if g > 0: im = mist(im, (a["ng"][0] + 8, a["ng"][1] + 5), (a["ng"][0] + 40 + 250 * min(1, u * .9), a["ng"][1] + 5), 14, 44, t, 1.3 - 2.6 * (1 - g), 90 + 60 * u)
    if u > .6: im = L.streaks(im, 200, 420, 0, 60, int(3 + 4 * u), 40, 190, int(t * 12), (STM[2], STM[1]))
    return air(im, t)
def s4(t):
    if t < T4B:
        i = fr(t, T4, 22); im, a = lay("d", i, t, 60 * (t - T4)); w = t - T4 - .62; im = hot(im, a, t, .35 + .65 * seg(t, T4 + .8, T4 + 1.5))
        for e, s_ in (("ml", 1), ("mr", .8)):
            if w > 0: im = L.smoke(im, [(a[e][0] + (20 + 74 * w) * (k * .24) + 6, a[e][1] - 5 - 20 * w * (k % 3) * .5, (9 + 26 * min(1, w * 2.2)) * s_ * (.7 + .3 * ((k * 5) % 3) / 2)) for k in range(6)], 5, STM, .62, 20, t)
        if 0 < w < .5: im = sparks(im, a["hook"], t, T4 + .62)
        return air(im, t)
    i = fr(t, T4B, 30); im, a = lay("p", i, t, 34 * (t - T4B)); u = seg(t, T4B + .5, T4B + 1.2); return L.streaks(air(im, t), 60, 250, 180, 40, int(2 + 7 * u), 10, 170, int(t * 12), (CREAM[1], K[4]))
def s5(t):
    i = fr(t, T5, 54); im, a = lay("e", i, t, 14 * (t - T5)); p = a["hook"]; im = hot(im, a, t, .9, False)
    if t > T5 + 1.4: im = sparks(im, p, (t - T5) % .4, 0, 9, int((t - T5) / .4) + 3, .8)
    if t > T5 + 2.1: im = sparks(im, p, t, T5 + 2.1, 26, 40, 1.3)
    return air(im, t)
def s6(t):
    i = fr(t, T6, 48); im, a = lay("f", i, t); p = a["hook"]; im = sparks(im, p, (t - T6) % .4, 0, 7, int((t - T6) / .4) + 3, .6); return air(hot(im, a, t, .8, False), t)
def s7(t):
    i = fr(t, T7, 48); im, a = lay("g", i, t); w = 1 - seg(t, T7, T7 + 3.4); im = L.smoke(im, [(a[e][0] + 10 + 26 * u, a[e][1] - 8 * u, 7 * math.sin(math.pi * u) * w) for e in ("ml", "mr") for j in range(4) for u in ((t * 1.4 + j / 4) % 1,)], 5, STM, .7, 8, t); return air(hot(im, a, t, .5, False), t)
def s8(t):
    i = fr(t, T8, 54); im, a = lay("h", i, t, 20 * (t - T8)); im = hot(im, a, t, 1.0)
    if t < T8 + 2.3: im = sparks(im, a["hook"], (t - T8) % .36, 0, 12, int((t - T8) / .36) + 3, .9)
    return air(im, t)
def s9(t): i = fr(t, T9, 42); im, a = lay("z", i, t); return air(steam(hot(im, a, t, .5), a, t - T, .4 + .35 * seg(t, T9 + 1, T - .3)), t)

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); px.text(d, (180, 150 + k), large, c, FB22, "mt")
def follow(h, t, t0): px.tag(h, (22, 460 + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), "이런 군사 원리가 궁금하면 팔로우")        # 가장 큰 궁금증이 풀린 직후 1.5초
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k])
def o1(h, t):
    card(h, t, 1, -1, "시속 260km까지", "약 90m?", L.RED)
    if 2.55 < t < T2 - .05: px.tag(h, (60, 446 + int(8 * (1 - out_cubic(seg(t, 2.55, 2.75))))), "내릴 때도 엔진은 최대? 이유는 끝에")
def o2(h, t):
    i = fr(t, T2, 54); card(h, t, 2, T2 + .1, "밀어 주는 힘", "증기", GOLD[0]); p = at("b", i, t, "pis")
    if t > T2 + .7: tag(h, (p[0] + 62, p[1]), (206, 462), "증기")
    if t > T2 + 1.3: tag(h, (p[0] - 22, p[1]), (60, 462), "피스톤")
    if t > T2 + 2.1: tag(h, at("b", i, t, "ring"), (36, 214), "앞바퀴를 끄는 고리")
def o3(h, t):
    card(h, t, 3, T3 + .1, "밀어내는 시간", "3초 안", GOLD[0]); v = int(260 * clamp((t - T3) / 2.8, 0, 1) / 4 + .5) * 4; L.title(h, 180, 204, f"시속 {v}km" + ("+" if v >= 260 else ""), K[4] if v >= 260 else CREAM[2], 1)
    if t > T3 + 2.95: tag(h, at("c", fr(t, T3, 48), t, "ng"), (170, 420), "바퀴가 뜬다")
def o4(h, t):
    card(h, t, 4, T4 + .1, "닿는 순간 엔진은", "최대 출력?", L.RED)
    if t > T4B + .35: tag(h, at("p", fr(t, T4B, 30), t, "hand"), (44, 452), "출력 손잡이")
def o5(h, t):
    i = fr(t, T5, 54); card(h, t, 5, T5 + .1, "꼬리 밑 갈고리", "막대 약 2.4m", GOLD[0])
    if t > T5 + .8: tag(h, at("e", i, t, "hook"), (212, 456), "갈고리")
    if t > T5 + 2.2: tag(h, at("e", i, t, "w1"), (34, 456), "강철 줄")
def o6(h, t):
    i = fr(t, T6, 48); card(h, t, 6, T6 + .1, "하나만 걸리면 된다", "줄 4개", GOLD[0])
    for k in range(4):
        if t > T6 + .3 + .18 * k: p = at("f", i, t, f"m{k}"); px.tag(h, (26, int(p[1]) - 7), f"{k + 1}번")
    if t > T6 + 1.75: tag(h, at("f", i, t, "hook"), (196, 440), "2번 줄에 탁!")
    if t > T6 + 2.7: px.tag(h, (22, 462), "네 줄을 모두 놓치면?")
def o7(h, t):
    i = fr(t, T7, 48); card(h, t, 7, T7 + .1, "멈추는 거리", "100m 안팎", GOLD[0])
    if t > T7 + .8: tag(h, at("g", i, t, "wl"), (206, 208), "늘어나는 줄")
def o8(h, t):
    i = fr(t, T8, 54); card(h, t, 8, T8 + .1, "줄을 놓치면", "다시 이륙", L.RED)
    if .5 < t - T8 < 2.4: tag(h, at("h", i, t, "hook"), (190, 440), "줄을 놓침")
    if t > T8 + 3.1: tag(h, at("h", i, t, "ml"), (36, 414), "그대로 떠오른다")
    if T8 + 2.95 < t < T9 - .05: follow(h, t, T8 + 2.95)
def o9(h, t): card(h, t, 9, T9 + .1, "다시 갑판 끝", "약 90m", GOLD[0])
cam = lambda a, b, z0, z1, x=180, y=330: (lambda t: (x, y, z(t, a, b, z0, z1)))
ep.scenes = [(0, s1, lambda t: (180, 330, 1.10 - .10 * in_out(seg(t, .05, .85))), o1), (T2, s2, cam(T2, T3, 1.0, 1.06, 180, 350), o2), (T3, s3, cam(T3, T4, 1.06, 1.0), o3), (T4, s4, lambda t: (180, 330, z(t, T4, T4B, 1.0, 1.05) if t < T4B else z(t, T4B, T5, 1.0, 1.07)), o4), (T5, s5, cam(T5, T6, 1.05, 1.0), o5),
             (T6, s6, cam(T6, T7, 1.0, 1.07), o6), (T7, s7, cam(T7, T8, 1.06, 1.0), o7), (T8, s8, cam(T8, T9, 1.0, 1.05), o8), (T9, s9, lambda t: (180, 330, 1.0 + .10 * in_out(seg(t, T9, T))), o9)]
ep.shakes = [(.15, 3), (T4 + .62, 3), (T5 + 2.1, 3), (T6 + 1.7, 2)]
SFX = [(0, "hit_crunch"), (.12, "launch_roar"), (1.2, "whoosh_soft"), (2.0, "whoosh_rise"), (2.75, "blip"), (3.4, "tick"), (T2, "whoosh_soft"), (4.7, "clank"), (5.3, "blip"), (6.1, "blip_soft"), (7.3, "whoosh_rise"), (T3, "whoosh_soft"), (8.9, "launch_roar"), (10.2, "tick"), (11.3, "coin_get"), (T4, "whoosh_soft"), (T4 + .62, "hit_crunch"), (T4B, "whoosh_soft"), (14.9, "clank"), (15.4, "whoosh_rise"),
       (T5, "whoosh_soft"), (17.4, "clank"), (T5 + 2.1, "hit_crunch"), (19.6, "zap"), (T6, "whoosh_soft"), (21.4, "blip_soft"), (21.8, "blip"), (T6 + 1.7, "clank"), (T6 + 2.7, "blip"), (24.4, "tick"), (T7, "whoosh_soft"), (25.8, "buzz_down"), (27.2, "tick"), (28.2, "pop_low"), (T8, "whoosh_soft"), (29.7, "clank"), (30.5, "clank"), (31.4, "launch_roar"), (31.95, "pop_8bit"), (32.6, "whoosh_rise"), (T9, "whoosh_soft"), (34.4, "blip"), (35.4, "clank"), (36.3, "whoosh_rise")]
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
