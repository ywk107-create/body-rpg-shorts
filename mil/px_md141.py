"""MD141 행군 배낭은 왜 허리로 메라고 할까(군대 공감 원리, 픽셀 v3, 36.5초, 맑은 낮). 3D = mil/assets_px_ruck.py → out/MD141/px3. 사용법은 mil/V3_GUIDE.md
흐름: 배낭이 떨어져 203 대 15 → 틀 없는 배낭 → 틀+허리벨트 → 행군하며 무게는 어디로?(벨트 자리 궁금증을 함께 연다) → 약 30%가 골반으로 → 골반이 잘 견딤 → 벨트가 미끄러지면 다시 어깨 → 답: 골반뼈 위 → 끈을 당겼다 벨트를 풀면 다시 어깨로(첫 장면)"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_tank_mat as TK; TK.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 34.3; BGM = "march"
ep = Ep(ID, T, D, colors=56); A = ep.anc
T2, T3, T4, T5, T6, T7, T7B, T8 = 3.6, 7.4, 11.3, 14.9, 19.3, 23.0, 26.3, 28.8
@lru_cache(None)
def have(n, i):
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
fr = lambda t, t0, n, fps=12: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
@lru_cache(8)
def backdrop(hz): im = L.sky(hz, 5).copy(); return L.ridge(im, hz, 40, 15, (K[1], K[2], K[3]))
def lay(n, i, t): q = K0(n, i); hz = max(60, min(560, int(A(q)["hz"][1]))); im = backdrop(hz).copy(); s = PP.seq(D, q, None, hz); im.paste(s, (0, 0), s); return im, A(q)
def air(im, t, dx=0.0, front=True): im = L.dust(im, t, 26, 5, 230, 600, -20, (K[5], CREAM[1], E[2])); return L.meadow(im, t, 596, 3, dx, 110) if front else im
RED = (L.RED, (236, 120, 70), CREAM[2])
def throb(im, p, t, r=26, k=1.0, c=RED):
    """눌린 자리에서 퍼지는 물결(점무늬)"""
    if k <= .02: return im
    r = r * .8; d = np.hypot(XS - p[0], (YS - p[1] - 12) * 1.25)
    for j in range(2): u = (t * 1.5 + j / 2) % 1; q = r * (.35 + u); im = L.put(im, c[1], (np.abs(d - q) < 1.6) & (YS > p[1] - 6) & (BT < .9 * (1 - u) * k))
    return im
@lru_cache(64)
def bone_layer(q):
    s = np.array(PP.seq(D, q)); al = s[..., 3] > 0; b = np.zeros_like(al)
    for c in L.RAMP["bone"]: b |= (np.abs(s[..., :3].astype(int) - np.array(c)).sum(-1) < 8) & al
    g = al.copy()
    for k in range(1, 9): g |= np.roll(b, k, 0) | np.roll(b, -k, 0) | np.roll(b, k, 1) | np.roll(b, -k, 1)
    return s, al, b, g
def xray(im, q, wipe, belt=False, t=0.0):
    """몸 위에 뼈를 비춰 보인다: 뼈 둘레만 푸른 어둠으로 가라앉히고 그 위에 뼈. belt=True면 허리벨트는 뼈보다 앞"""
    s, al, b, g = bone_layer(q); a = np.array(im); lum = a.astype(np.float32).mean(-1) / 255; w = wipe(XS, YS); dark = L.steps(np.clip(lum * .8 + .05 + .05 * np.sin(YS * .35 - t * 7), 0, 1), ((10, 26, 40), (18, 48, 66), (34, 82, 98)), .5); keep = np.zeros(al.shape, bool)
    if belt:
        for nm in ("mustard", "rust", "gun"):
            for c in L.RAMP[nm][1 if nm == "gun" else 0:]: keep |= (np.abs(a.astype(int) - np.array(c)).sum(-1) < 6)
        band = np.abs(YS - belt[1]) < 46; keep &= band
    m = g & w & ~keep; a[m] = dark[m]; m = al & w & ~keep; a[m] = s[..., :3][m]; return Image.fromarray(a)

# ---------------- 장면 그림 ----------------
def s1(t):
    i = fr(t, 0, 48); im, a = lay("a", i, t); im = throb(im, a["s0"], t, 38, seg(t, .3, .7))
    if t >= .25: im = L.debris(im, t - .25, 22, a["s0"][0] - 26, a["s0"][1] + 60, 4, (40, 150), (-175, -5), 200, .7, (E[1], E[2], CREAM[1])); im = L.debris(im, t - .25, 8, a["s1"][0] + 26, a["s1"][1] + 70, 9, (30, 80), (-175, -5), 200, .5, (E[1], E[2], CREAM[1]))
    return air(im, t)
def s2(t): i = fr(t, T2, 48); im, a = lay("b", i, t); im = throb(im, a["shR"], t, 40, seg(t, T2 + .8, T2 + 1.6)); return L.debris(air(im, t), t - T2 - 1.2, 14, a["pk"][0], a["pk"][1] + 60, 7, (20, 80), (-170, -10), 180, .7, (E[1], E[2], CREAM[1]))
def s3(t):
    i = fr(t, T3, 48); im, a = lay("c", i, t)
    for t0, k in ((T3 + 1.4, "fr"), (T3 + 2.2, "bs")): im = L.debris(im, t - t0, 12, *a[k], 5, (40, 110), (-170, -10), 160, .5, (K[4], K[5], CREAM[2]))
    return air(im, t)
def s4(t):
    i = fr(t, T4, 44); im, a = lay("d", i, t)
    if i > 12: im = L.debris(im, (t * 1.3) % .5, 6, *a["ar"], int(t * 2.6) % 9, (14, 50), (-180, 180), 30, .5, (K[4], K[5], CREAM[2]))
    return air(im, t, 70 * (t - T4))
def s5(t):
    i = fr(t, T5, 54); im, a = lay("e", i, t); u = in_out(seg(t, T5 + .15, T5 + 1.0)); y0 = a["hipc"][1]; im = xray(im, K0("x", i), lambda X, Y: (np.abs(Y - y0) < 10 + 270 * u + BT * 22), None, t)
    g = seg(t, T5 + 2.6, T5 + 3.2); p = a["ft"]
    if g > 0:
        for j in range(2): w = ((t * .9 + j / 2) % 1); d = np.hypot(XS - p[0], (YS - p[1]) * 3.2); im = L.put(im, K[5], (np.abs(d - 30 - 120 * w) < 2.4) & (BT < .85 * (1 - w) * g) & (YS > p[1] - 4))
    return air(im, t)
def s6(t):
    i = fr(t, T6, 48); im, a = lay("f", i, t); k = seg(t, T6 + 1.0, T6 + 1.8); im = throb(im, a["p1"], t, 42, k); im = throb(im, a["p2"], t, 20, k * .55, (K[4], K[4], K[5]))
    if t > T6 + 1.05: im = L.debris(im, t - T6 - 1.05, 10, *a["p1"], 3, (30, 90), (-170, -10), 160, .5, (CREAM[1], E[2], K[5]))
    return air(im, t)
def s7(t):
    i = fr(t, T7, 70); im, a = lay("g", i, t); u = in_out(seg(t, T7 + .1, T7 + .8)); y0 = a["pl"][1]; im = xray(im, K0("y", i), lambda X, Y: (np.abs(Y - y0) < 8 + 118 * u + BT * 14) & (Y < y0 + 98) & (Y > y0 - 26 + BT * 8), (0, a["bl"][1]), t); im = throb(im, a["shR"], t, 40, seg(t, T7 + 1.2, T7 + 1.8) * (1 - seg(t, T7B + .5, T7B + 1.0)))
    if t > T7B + .5:
        for e in ("hpL", "hpR"): im = L.debris(im, t - T7B - .5, 14, *a[e], 8, (40, 110), (-170, -10), 160, .5, (K[4], K[5], CREAM[2]))
    return air(im, t)
def s8(t): i = fr(t, T8, 66); im, a = lay("i", i, t); im = throb(im, a["shR"], t, 40, max(.6 * (1 - seg(t, T8 + .6, T8 + 1.1)), seg(t, T8 + 3.3, T8 + 3.9))); return air(L.debris(im, t - T8 - 2.8, 12, *a["bl"], 4, (40, 110), (-170, -10), 180, .5, (K[4], K[5], CREAM[2])), t)

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); px.text(d, (180, 150 + k), large, c, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k])
def o1(h, t):
    i = fr(t, 0, 48); card(h, t, 1, -1, "똑같은 10kg인데", "203 : 15?", L.RED); u = seg(t, .2, .75); L.title(h, 146, 206, str(int(203 * u)), L.RED, 1); L.title(h, 214, 206, str(int(15 * u)), K[4], 1); px.tag(h, (134, 236), "어깨 압력(mmHg)")
    if t > .9: tag(h, at("a", i, t, "st"), (30, 448), "파고드는 어깨끈")
    if t > 1.7: tag(h, at("a", i, t, "bl"), (208, 448), "허리벨트")
def o2(h, t):
    i = fr(t, T2, 48); card(h, t, 2, T2 + .1, "틀 없는 배낭", "약 200mmHg", L.RED)
    if t > T2 + .9: tag(h, at("b", i, t, "pk"), (24, 210), "축 처진 배낭")
    if t > T2 + 1.8: tag(h, at("b", i, t, "stR"), (182, 456), "파고드는 어깨끈")
def o3(h, t):
    i = fr(t, T3, 48); card(h, t, 3, T3 + .1, "틀 + 넓은 허리벨트", "15mmHg", GOLD[0])
    if t > T3 + 1.3: tag(h, at("c", i, t, "fr"), (24, 214), "틀")
    if t > T3 + 2.2: tag(h, at("c", i, t, "bs"), (180, 460), "넓은 허리벨트")
def o4(h, t):
    i = fr(t, T4, 44); card(h, t, 4, T4 + .1, "어깨를 누르던 무게", "어디로?", L.RED)
    if t > T4 + 1.1: p = at("d", i, t, "ar"); L.title(h, int(clamp(p[0] - 44 + 48 * in_out(seg(i, 25, 32)), 24, 270)), int(clamp(p[1] - 62, 200, 430)), "?", K[5], 1)
    if t > T4 + 2.0: tag(h, at("d", i, t, "bs"), (170, 460), "열쇠는 벨트 자리")
def o5(h, t):
    i = fr(t, T5, 54); card(h, t, 5, T5 + .1, "허리와 골반이", "약 30%", GOLD[0])
    if t > T5 + 1.5: tag(h, at("e", i, t, "pl"), (30, 400), "골반")
    if T5 + 2.0 < t < T5 + 2.95: tag(h, at("e", i, t, "kn"), (30, 452), "다리 → 땅")
    if t > T5 + 3.0: px.tag(h, (30, 462), "벨트는 어디에 얹어야 할까?")
def o6(h, t):
    i = fr(t, T6, 48); card(h, t, 6, T6 + .1, "눌림을 잘 견디는 곳", "골반", GOLD[0])
    if t > T6 + 1.2: tag(h, at("f", i, t, "p1"), (24, 440), "어깨: 빨갛게")
    if t > T6 + 2.0: tag(h, at("f", i, t, "p2"), (188, 456), "골반: 덜 붉게")
def o7(h, t):
    i = fr(t, T7, 70); A_ = t < T7B; card(h, t, 7 if A_ else 8, (T7 if A_ else T7B) + .1, "벨트가 미끄러지면" if A_ else "벨트가 걸리는 자리", "다시 어깨?" if A_ else "골반뼈 위", L.RED if A_ else GOLD[0])
    if T7 + .9 < t < T7B: tag(h, at("g", i, t, "bl"), (190, 460), "흘러내린 벨트")
    if T7 + 1.7 < t < T7B: tag(h, at("g", i, t, "stR"), (22, 214), "다시 눌리는 어깨")
    if T7B + .55 < t: tag(h, at("g", i, t, "hpL"), (228, 440), "딱 걸렸다")
    if T7B + .95 < t < T8 - .05: follow(h, t, T7B + .95)
def o8(h, t):
    i = fr(t, T8, 66); P_ = t < T8 + 2.7; card(h, t, 9, T8 + (.1 if P_ else 2.7), "끈을 당기면" if P_ else "벨트를 풀면", "골반으로" if P_ else "다시 어깨로", GOLD[0] if P_ else L.RED)
    if .4 < t - T8 < 2.2: tag(h, at("i", i, t, "mid"), (96, 464), "끈을 당긴다")
    if 3.0 < t - T8 < 5.1: tag(h, at("i", i, t, "bl"), (150, 460), "풀린 벨트")
def follow(h, t, t0): px.tag(h, (22, 460 + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), "이런 군대 원리가 궁금하면 팔로우")      # 가장 큰 궁금증이 풀린 직후 1.5초
cam = lambda a, b, z0, z1, x=180, y=330: (lambda t: (x, y, z(t, a, b, z0, z1)))
ep.scenes = [(0, s1, lambda t: (180, 330, 1.0 + .08 * in_out(seg(t, .2, .5)) - .05 * seg(t, .5, T2)), o1), (T2, s2, cam(T2, T3, 1.0, 1.09, 170, 320), o2), (T3, s3, cam(T3, T4, 1.07, 1.0), o3), (T4, s4, cam(T4, T5, 1.0, 1.05), o4), (T5, s5, cam(T5, T6, 1.0, 1.12, 180, 370), o5),
             (T6, s6, cam(T6, T7, 1.05, 1.0), o6), (T7, s7, lambda t: (180, 370, z(t, T7, T7B, 1.0, 1.04) + .06 * out_cubic(seg(t, T7B + .4, T7B + .8))), o7), (T8, s8, lambda t: (180, 330, 1.0 + .06 * in_out(seg(t, T8 + 2.7, T))), o8)]
ep.shakes = [(.25, 3), (T2 + 1.2, 2), (T6 + 1.05, 2), (T7B + .5, 3), (T8 + 3.3, 2)]            # 뒤 숫자 = 흔들리는 프레임 수(최대 3)
SFX = [(0, "whoosh_rise"), (.25, "hit_crunch"), (.7, "zap"), (1.7, "pop_low"), (2.6, "tick"), (T2, "whoosh_soft"), (T2 + 1.2, "hit_crunch"), (T2 + 1.9, "buzz_down"), (T2 + 2.9, "blip"), (T3, "whoosh_soft"), (T3 + .6, "whoosh_rise"), (T3 + 1.4, "clank"), (T3 + 2.2, "clank"), (T3 + 2.8, "coin_get"), (T4, "whoosh_soft"), (T4 + .5, "tick"), (T4 + 1.0, "tick"), (T4 + 1.5, "tick"), (T4 + 2.0, "blip"), (T4 + 2.5, "tick"), (T4 + 3.0, "tick"),
       (T5, "whoosh_soft"), (T5 + .5, "radar_ping"), (T5 + 1.5, "clank"), (T5 + 2.4, "pop_low"), (T5 + 3.0, "blip"), (T5 + 3.8, "blip_soft"), (T6, "whoosh_soft"), (T6 + 1.05, "hit_crunch"), (T6 + 2.1, "blip"), (T6 + 3.0, "tick"), (T7, "whoosh_soft"), (T7 + .8, "buzz_down"), (T7 + 1.7, "zap"), (T7 + 2.6, "blip_soft"), (T7B, "whoosh_rise"), (T7B + .5, "clank"), (T7B + .95, "coin_get"), (T7B + 1.7, "blip_soft"),
       (T8, "whoosh_soft"), (T8 + .6, "tick"), (T8 + 1.0, "pop_low"), (T8 + 1.9, "coin_get"), (T8 + 2.75, "clank"), (T8 + 3.3, "hit_crunch"), (T8 + 4.0, "zap"), (T8 + 4.9, "whoosh_rise")]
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
