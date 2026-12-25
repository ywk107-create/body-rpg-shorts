"""MD141 행군 배낭은 왜 허리로 메라고 할까(군대 공감 원리, 픽셀 v3, 36.5초, 맑은 낮). 3D = mil/assets_px_ruck.py → out/MD141/px3. 사용법은 mil/V3_GUIDE.md
흐름: 203 대 15 → 틀 없는 배낭 → 틀+허리벨트 → 무게는 어디로? → 뼈가 비쳐 보이며 약 30%가 골반으로 → 골반이 잘 견딤 → 골반뼈 위에 → 끈 조절 → 벨트를 풀면 다시 어깨로(첫 장면)"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_tank_mat as TK; TK.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 36.5; BGM = "march"
ep = Ep(ID, T, D, colors=56); A = ep.anc
T2, T3, T4, T5, T6, T7, T8, T9 = 4.0, 8.0, 12.0, 16.0, 20.5, 24.5, 28.5, 32.5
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
        band = np.abs(YS - belt[1]) < 34; keep &= band
    m = g & w & ~keep; a[m] = dark[m]; m = al & w & ~keep; a[m] = s[..., :3][m]; return Image.fromarray(a)

# ---------------- 장면 그림 ----------------
def s1(t):
    i = fr(t, 0, 48); im, a = lay("a", i, t); im = throb(im, a["s0"], t, 34, seg(t, .1, .5))
    if t < .5: im = L.debris(im, t, 16, a["s0"][0] - 30, a["s0"][1] + 90, 4, (30, 110), (-160, -20), 200, .5, (E[1], E[2], CREAM[1]))
    return air(im, t)
def s2(t): i = fr(t, T2, 48); im, a = lay("b", i, t); im = throb(im, a["shR"], t, 40, seg(t, T2 + .8, T2 + 1.6)); return L.debris(air(im, t), t - T2 - 1.2, 14, a["pk"][0], a["pk"][1] + 60, 7, (20, 80), (-170, -10), 180, .7, (E[1], E[2], CREAM[1]))
def s3(t):
    i = fr(t, T3, 48); im, a = lay("c", i, t)
    for t0, k in ((T3 + 1.4, "fr"), (T3 + 2.2, "bs")): im = L.debris(im, t - t0, 12, *a[k], 5, (40, 110), (-170, -10), 160, .5, (K[4], K[5], CREAM[2]))
    return air(im, t)
def s4(t):
    i = fr(t, T4, 48); im, a = lay("d", i, t)
    if i > 15: im = L.debris(im, (t * 1.3) % .5, 6, *a["ar"], int(t * 2.6) % 9, (14, 50), (-180, 180), 30, .5, (K[4], K[5], CREAM[2]))
    return air(im, t)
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
    i = fr(t, T7, 48); im, a = lay("g", i, t); u = in_out(seg(t, T7 + .1, T7 + .8)); y0 = a["pl"][1]; im = xray(im, K0("y", i), lambda X, Y: (np.abs(Y - y0) < 8 + 90 * u + BT * 14) & (Y < y0 + 74), (0, a["bl"][1]), t); im = throb(im, a["shR"], t, 30, seg(t, T7 + 1.0, T7 + 1.5) * (1 - seg(t, T7 + 2.4, T7 + 2.9)))
    if t > T7 + 2.65:
        for e in ("hpL", "hpR"): im = L.debris(im, t - T7 - 2.65, 10, *a[e], 8, (40, 110), (-170, -10), 160, .5, (K[4], K[5], CREAM[2]))
    return air(im, t)
def s8(t): i = fr(t, T8, 48); im, a = lay("h", i, t); q = .5 - .5 * math.cos(6.2832 * clamp((i - 2) / 42, 0, 1)); return air(throb(im, a["shR"], t, 30, .9 * (1 - q)), t)
def s9(t): i = fr(t, T9, 48); im, a = lay("i", i, t); im = throb(im, a["shR"], t, 40, seg(t, T9 + 1.3, T9 + 2.0)); return air(L.debris(im, t - T9 - .7, 12, *a["bl"], 4, (40, 110), (-170, -10), 180, .5, (K[4], K[5], CREAM[2])), t)

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); px.text(d, (180, 150 + k), large, c, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k])
def o1(h, t):
    i = fr(t, 0, 48); card(h, t, 1, -1, "똑같은 10kg인데", "203 : 15?", L.RED); u = min(1, .25 + t / .6); L.title(h, 146, 206, str(int(203 * u)), L.RED, 1); L.title(h, 214, 206, "15", K[4], 1)
    if t > .9: tag(h, at("a", i, t, "s0"), (36, 448), "어깨 압력(mmHg)")
    if t > 1.9: tag(h, at("a", i, t, "bl"), (208, 448), "허리벨트")
def o2(h, t):
    i = fr(t, T2, 48); card(h, t, 2, T2 + .1, "틀 없는 배낭", "약 200mmHg", L.RED)
    if t > T2 + .9: tag(h, at("b", i, t, "pk"), (24, 210), "축 처진 배낭")
    if t > T2 + 1.8: tag(h, at("b", i, t, "shR"), (182, 456), "파고드는 어깨끈")
def o3(h, t):
    i = fr(t, T3, 48); card(h, t, 3, T3 + .1, "틀 + 넓은 허리벨트", "15mmHg", GOLD[0])
    if t > T3 + 1.3: tag(h, at("c", i, t, "fr"), (24, 214), "틀")
    if t > T3 + 2.2: tag(h, at("c", i, t, "bs"), (180, 460), "넓은 허리벨트")
def o4(h, t):
    i = fr(t, T4, 48); card(h, t, 4, T4 + .1, "어깨를 누르던 무게", "어디로?", L.RED)
    if t > T4 + 1.5: p = at("d", i, t, "ar"); L.title(h, int(clamp(p[0] - 44 + 48 * in_out(seg(i, 28, 36)), 24, 270)), int(clamp(p[1] - 62, 200, 430)), "?", K[5], 1)
def o5(h, t):
    i = fr(t, T5, 54); card(h, t, 5, T5 + .1, "허리와 골반이", "약 30%", GOLD[0])
    if t > T5 + 1.5: tag(h, at("e", i, t, "pl"), (30, 400), "골반")
    if T5 + 2.05 < t < T5 + 2.9: tag(h, at("e", i, t, "kn"), (30, 452), "다리 → 땅")
    if t > T5 + 2.95: follow(h, t, T5 + 2.95)
def o6(h, t):
    i = fr(t, T6, 48); card(h, t, 6, T6 + .1, "눌림을 잘 견디는 곳", "골반", GOLD[0])
    if t > T6 + 1.2: tag(h, at("f", i, t, "p1"), (24, 440), "어깨: 빨갛게")
    if t > T6 + 2.0: tag(h, at("f", i, t, "p2"), (188, 456), "골반: 덜 붉게")
def o7(h, t):
    i = fr(t, T7, 48); card(h, t, 7, T7 + .1, "벨트를 얹는 자리", "골반뼈 위", GOLD[0])
    if T7 + .7 < t < T7 + 2.3: tag(h, at("g", i, t, "bl"), (190, 460), "흘러내린 벨트")
    if t > T7 + 2.7: tag(h, at("g", i, t, "hpL"), (204, 460), "딱 걸렸다")
def o8(h, t):
    i = fr(t, T8, 48); card(h, t, 8, T8 + .1, "끈으로 옮기는 무게", "어깨 → 골반", GOLD[0]); q = .5 - .5 * math.cos(6.2832 * clamp((i - 2) / 42, 0, 1))
    if .5 < t - T8: tag(h, at("h", i, t, "hand"), (176, 456), "끈을 당기면 골반" if q > .5 else "끈을 풀면 어깨")
def o9(h, t):
    i = fr(t, T9, 48); card(h, t, 9, T9 + .1, "벨트를 풀면", "다시 어깨로", L.RED)
    if .7 < t - T9 < 2.4: tag(h, at("i", i, t, "bl"), (150, 460), "풀린 벨트")
def follow(h, t, t0): px.tag(h, (22, 460 + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), "이런 군대 원리가 궁금하면 팔로우")      # 가장 큰 궁금증이 풀린 직후 1.5초
cam = lambda a, b, z0, z1, x=180, y=330: (lambda t: (x, y, z(t, a, b, z0, z1)))
ep.scenes = [(0, s1, cam(0, T2, 1.06, 1.0), o1), (T2, s2, cam(T2, T3, 1.0, 1.09, 170, 320), o2), (T3, s3, cam(T3, T4, 1.07, 1.0), o3), (T4, s4, cam(T4, T5, 1.0, 1.06), o4), (T5, s5, cam(T5, T6, 1.0, 1.12, 180, 370), o5),
             (T6, s6, cam(T6, T7, 1.05, 1.0), o6), (T7, s7, cam(T7, T8, 1.0, 1.10, 180, 360), o7), (T8, s8, cam(T8, T9, 1.07, 1.0), o8), (T9, s9, lambda t: (180, 330, 1.0 + .12 * in_out(seg(t, T9 + .6, T))), o9)]
ep.shakes = [(.15, 3), (T2 + 1.2, 2), (T6 + 1.05, 2), (T7 + 2.65, 3), (T9 + .7, 2)]
SFX = [(0, "whoosh_rise"), (.15, "hit_crunch"), (.5, "zap"), (1.2, "pop_low"), (2.0, "blip"), (3.0, "tick"), (T2, "whoosh_soft"), (5.2, "hit_crunch"), (5.9, "buzz_down"), (6.9, "blip"), (T3, "whoosh_soft"), (8.6, "whoosh_rise"), (9.4, "clank"), (10.2, "clank"), (10.8, "coin_get"), (T4, "whoosh_soft"), (12.8, "buzz_down"), (13.6, "blip_soft"), (14.4, "blip_soft"), (15.2, "blip"),
       (T5, "whoosh_soft"), (16.5, "radar_ping"), (17.5, "clank"), (18.4, "pop_low"), (18.95, "coin_get"), (19.7, "blip_soft"), (T6, "whoosh_soft"), (T6 + 1.05, "hit_crunch"), (22.6, "blip"), (23.6, "tick"), (T7, "whoosh_soft"), (25.3, "buzz_down"), (26.2, "blip_soft"), (T7 + 2.65, "clank"), (27.6, "coin_get"),
       (T8, "whoosh_soft"), (29.3, "tick"), (30.2, "pop_low"), (31.0, "tick"), (31.8, "pop_low"), (T9, "whoosh_soft"), (T9 + .7, "clank"), (34.0, "buzz_down"), (34.9, "zap"), (35.8, "whoosh_rise")]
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
