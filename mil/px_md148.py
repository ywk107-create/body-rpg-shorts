"""MD148 후퇴익(원리 과학, 픽셀 v3, 36초, 맑은 낮 톤). 3D = mil/assets_px_sweep.py → out/MD148/px3. 시험기는 특정 기종이 아니고 F-86·F-14는 공개 사진 기준 개략, 국기·글자 없음.
흐름: 바다 위 곧은 날개에 공기가 쌓이다 날개가 착 젖혀짐 → 날개 앞에서 눌리는 공기 → 바람 화살표가 둘로 → 젖히면 직각 화살표가 줄어듦 → 설계도를 지우고 다시 그림 → 첫 비행 → 착륙하다 가라앉음 → 느릴 때 견주기 → 날개를 움직이는 F-14가 다시 활짝 펴며 첫 장면으로"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_gen_mat as GMT; GMT.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 36.0; BGM = "recon"
ep = Ep(ID, T, D, colors=56); A = ep.anc
T2, T3, T4, T5, T6, T7, T8, T9 = 4.0, 8.0, 12.5, 16.5, 20.5, 24.5, 27.5, 31.5; F = 15
@lru_cache(None)
def have(n, i):
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
fr = lambda t, t0, n, fps=F: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
ease_ = lambda q: q * q * (3 - 2 * q)
SEAC = ((24, 84, 138), (40, 118, 172), (72, 156, 200), (150, 210, 226), (240, 248, 240)); px_tone.KEEP.update(SEAC)
@lru_cache(80)
def isl(i):
    """섬과 바다(위에서 본): 물 자리에 물결 무늬를 얹는다"""
    q = np.array(PP.seq(D, K0("o", i), None, None).convert("RGBA")); w = np.zeros(q.shape[:2], bool)
    for c in L.RAMP["water"]: w |= (q[..., :3] == c).all(-1)
    dy = i * 1.55 * .68 * 13.2; v = L.fbm(XS / 30, (YS - dy) / 13, 11, 4); g = L.fbm(XS / 9 + 40, (YS - dy) / 4, 12, 3); q[w, :3] = L.steps(np.clip((v - .30) * 1.7, 0, 1), SEAC[:3], .5)[w]; m = w & (g > .68) & (v > .5); q[m, :3] = SEAC[3]; return Image.fromarray(q[..., :3])
def puffs(im, t, seed=3, n=5, v=330, y0=-90):
    """빠르게 스쳐 가는 낮은 구름 조각(빠르기를 느끼게)"""
    for k in range(n):
        rn = random.Random(seed * 100 + k); x = rn.choice((rn.uniform(-10, 40), rn.uniform(320, 370))); y = (rn.uniform(0, 860) + v * t) % 860 - 110; im = L.smoke(im, [(x + 13 * j - 20, y + 5 * math.sin(j * 2 + k), 13 - 2.4 * abs(j - 1.6)) for j in range(4)], 5 + k, px_tone.CLOUD, .8, 11, 0)
    return im
def layer(im, n, i): s = PP.seq(D, K0(n, i), None, None); im.paste(s, (0, 0), s); return A(K0(n, i))
@lru_cache(8)
def base(hz, dr): im = L.sky(max(60, hz + 4), 5, drift=dr).copy(); return im
def ground(n, i, t, wind=5):
    q = K0(n, i); hz = int(max(20, min(600, A(q)["hz"][1]))); im = base(hz, int(t * wind)).copy(); s = PP.seq(D, q, None, hz); im.paste(s, (0, 0), s); return im, A(q)
def air(im, t, n=20, wind=-16): return L.dust(im, t, n, 5, 200, 600, wind, (CREAM[1], CREAM[2], K[5]))
PUFF = ((150, 160, 168), (204, 210, 208), (244, 242, 230)); DUST = ((168, 132, 92), (214, 180, 132), (248, 226, 180)); px_tone.KEEP.update(PUFF + DUST)
def burn(im, e, d, r, t, k=8): return fire(im, [(e[0] + d[0] * r * j * .62, e[1] + d[1] * r * j * .62, r * (1 - .10 * j)) for j in range(k)], int(t * 15) % 97)

# ---------------- 장면 그림 ----------------
SN = 1.35
def s1(t):
    im = isl(fr(t, 0, 128) + 64).copy(); im = puffs(im, t + 4.5, v=420 if t < SN else 640); i = fr(t, 0, 60); a = A(K0("a", i)); im = burn(im, a["e"], (0, 1), 8 + 5 * seg(t, SN + .1, SN + .5), t, 7); layer(im, "a", i)
    if SN + .1 < t < SN + .5: u = t - SN - .1; im = L.streaks(im, *a["c"], -90, 340, 30, 60 + 330 * u, 110 + 560 * u, 5, (CREAM[2], K[5]))
    if t > SN + .3: im = L.streaks(im, 180, -120, 90, 60, 12, 200, 640, int(t * 14), (CREAM[2], px_tone.CLOUD[1]))
    return im
def s2(t):
    u = t - T2; im = base(700, int(t * (60 + 150 * ease_(seg(u, .4, 2.2))))).copy(); im = low_clouds(im, t, 560, 240); layer(im, "b", fr(t, T2, 60)); return L.streaks(im, 420, 330, 180, 50, int(3 + 12 * seg(u, .8, 2.2)), 60, 420, int(t * 14), (CREAM[2], px_tone.CLOUD[1]))
def low_clouds(im, t, y, v):
    for k in range(9):
        rn = random.Random(k + 40); x = (rn.uniform(0, 560) - v * t) % 560 - 100; yy = y + rn.uniform(-30, 60); im = L.smoke(im, [(x + 20 * j - 40, yy + 7 * math.sin(j * 1.7 + k), 30 - 5 * abs(j - 2)) for j in range(5)], 9 + k, px_tone.CLOUD, 1.0, 15, 0)
    return im
def s3(t): im = base(330, 0).copy(); layer(im, "c", fr(t, T3, 68)); return air(im, t, 26, -30)
def s4(t): im = base(330, 0).copy(); layer(im, "d", fr(t, T4, 62)); return air(im, t, 20, -20)
def s5(t):
    u = t - T5; i = fr(t, T5, 62); im = base(330, 0).copy(); a = layer(im, "e", i)
    if .2 < u < 1.25 and u % .1 < .07: im = L.debris(im, (u * 3) % .5, 7, *a["h"], int(u * 9), (20, 70), (-170, -10), 120, .5, ((232, 148, 142), (255, 208, 192), CREAM[2]))
    if 2.72 < u < 3.2: v = u - 2.72; im = L.streaks(im, *a["jet"], -90, 340, 26, 50 + 190 * v, 84 + 360 * v, 5, (CREAM[2], K[5]))
    return air(im, t, 18)
def s6(t):
    u = t - T6; i = fr(t, T6, 60); im, a = ground("f", i, t); g, tl = a["gr"], a["tail"]; h = a["wh"]; k = max(.25, min(1.6, abs(a["nose"][0] - tl[0]) / 90 + abs(a["wl"][0] - a["c"][0]) / 120)); s = PP.seq(D, K0("f", i), None, int(a["hz"][1])); n = 13
    if u < 3.0: P_ = [(tl[0] - 5 * j * k + 26 * k * math.sin(j * 2.3 + t * 3), g[1] - 5 * k - 2.0 * j * k * (.6 + .4 * math.sin(j + t * 5)), (7 + 2.3 * j) * k * (1 - .8 * seg(u, 2.0, 3.0))) for j in range(n)]; im2 = L.smoke(im, P_, 4, DUST, .95, 12, t); m = np.asarray(ImageDraw_mask(a, k)); im = Image.composite(im, im2, Image.fromarray(m)) if m.any() else im2
    if 1.70 < u < 2.1: v = u - 1.7; im = L.streaks(im, h[0], g[1], -90, 200, 16, 30 + 190 * v, 56 + 330 * v, 5, (CREAM[2], K[5]))
    return air(im, t, 26, -60)
def ImageDraw_mask(a, k):
    """먼지가 기체를 덮지 않게: 기체 앞쪽 타원 자리"""
    c, w = a["c"], abs(a["wl"][0] - a["c"][0]); m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); d.ellipse([c[0] - w * .62, c[1] - w * .75, c[0] + w * .62, c[1] + w * .55], fill=255); return m
def s7(t):
    u = t - T7; im, a = ground("g", fr(t, T7, 46), t, 20); c = a["un"]
    if .35 < u < 1.0 or u > 1.45: v = (u * 1.6) % 1; im = L.streaks(im, a["c"][0], a["c"][1] - 70, -90, 50, 7, 10 + 40 * v, 40 + 60 * v, int(u * 8), (CREAM[2], px_tone.CLOUD[1]))
    return air(im, t, 24, -120)
DY8 = 14                                                                                            # 위쪽 비행기 코가 간판에 걸리지 않게 내린다
def s8(t):
    u = t - T8; im = base(700, int(t * 10)).copy(); im = low_clouds(im, t, 545, 26); s = PP.seq(D, K0("k", fr(t, T8, 62)), None, None); im.paste(s, (0, DY8), s); return air(im, t, 22, -10)
def s9(t):
    u = t - T9; im = isl(fr(t, T9, 128)).copy(); fast = ease_(seg(u, .95, 1.8)) - ease_(seg(u, 2.75, 3.6)); im = puffs(im, t - T9 + (fast and 0), 3, v=420); i = fr(t, T9, 68); a = A(K0("h", i))
    for q in ("n1", "n2"): im = burn(im, a[q], (0, 1), 6 + 8 * fast, t, 9)
    layer(im, "h", i); return L.streaks(im, 180, -120, 90, 60, int(3 + 13 * fast), 200, 640, int(t * 14), (CREAM[2], px_tone.CLOUD[1]))

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); px.text(d, (180, 150 + k), large, c, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k])
def chip(h, t, t0, s, x=22, y=462): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def o1(h, t):
    i = fr(t, 0, 60); card(h, t, 1, -1, "곧게 그린 날개를", "왜 젖혔을까?", L.RED)
    if .45 < t < SN: tag(h, at("a", i, t, "pile"), (206, 206), "공기가 몰린다")
    if t > SN + .55: tag(h, at("a", i, t, "pile"), (196, 206), "술술 빠져나간다")
def o2(h, t):
    u = t - T2; i = fr(t, T2, 60); card(h, t, 2, T2 + .1, "빠르게 날면", "공기가 눌린다", L.RED)
    if .4 < u < 1.7: tag(h, at("b", i, t, "wing"), (24, 444), "날개를 자른 모습")
    if u > 1.9: tag(h, at("b", i, t, "pile"), (190, 440), "꽉 눌린 공기")
def o3(h, t):
    u = t - T3; i = fr(t, T3, 68); a = K0("c", i); card(h, t, 3, T3 + .1, "바람을 둘로 나누면", "직각 바람", L.RED)
    if .7 < u < 1.7: tag(h, ep.at(t, *A(a)["mV"]), (206, 456), "마주 오는 바람")
    if u > 1.9: tag(h, ep.at(t, *A(a)["mN"]), (196, 206), "직각: 힘을 정한다")
    if u > 2.9: tag(h, ep.at(t, *A(a)["mT"]), (22, 456), "날개 따라 흘러감")
def o4(h, t):
    u = t - T4; i = fr(t, T4, 62); g = 45 * ease_(seg(u, .45, 2.45)); card(h, t, 4, T4 + .1, f"젖힌 각도 {int(round(g))}도", "직각 바람 ↓" if u < 2.5 else "계산값 약 70%", L.RED)
    if u > .5: tag(h, ep.at(t, *A(K0("d", i))["mN"]), (190, 206), "직각 바람")
    if u > 2.35: chip(h, t, T4 + 2.35, "대신 생기는 약점이 있다")
def o5(h, t):
    u = t - T5; i = fr(t, T5, 62); card(h, t, 5, T5 + .1, "F-86 설계도", "곧은 날개" if u < 1.35 else "35도로!", INK if u < 1.35 else L.RED)
    if u > 2.9: tag(h, at("e", i, t, "jet"), (24, 452), "F-86 세이버")
def o6(h, t):
    u = t - T6; i = fr(t, T6, 60); card(h, t, 6, T6 + .1, "F-86 첫 비행", "1947년", GOLD[0])
    if u > 2.35: chip(h, t, T6 + 2.35, "그런데 착륙할 때는?")
def o7(h, t):
    u = t - T7; i = fr(t, T7, 46); card(h, t, 7, T7 + .1, "젖힌 날개의", "약점?", L.RED)
    if u > .5: x, y = at("g", i, t, "un"); L.title(h, int(clamp(x, 60, 270)), int(clamp(y + 14, 214, 430)), "?", L.RED, 2)
def o8(h, t):
    u = t - T8; i = fr(t, T8, 62); a = K0("k", i); card(h, t, 8, T8 + .1, "느릴 때는", "뜨는 힘 ↓", L.RED)
    if u > .35: tag(h, ep.at(t, A(a)["t1"][0], A(a)["t1"][1] + DY8), (24, 206), "곧은 날개")
    if .35 < u < 2.25: tag(h, ep.at(t, A(a)["c2"][0], A(a)["c2"][1] + DY8), (24, 456), "젖힌 날개" if u < 1.3 else "젖힌 날개: 가라앉는다")
    if u > 2.3: chip(h, t, T8 + 2.3, "더 신기한 원리는 프로필에")
def o9(h, t):
    u = t - T9; i = fr(t, T9, 68); g = 20 + 48 * ease_(seg(u, .95, 1.8)) - 48 * ease_(seg(u, 2.75, 3.6)); card(h, t, 9, T9 + .1, "F-14의 답은", "움직이는 날개", GOLD[0]); L.title(h, 74, 206, f"{int(round(g))}도", L.RED if g > 44 else CREAM[2], 2)
    if .3 < u < .95: tag(h, at("h", i, t, "tr"), (212, 226), "느릴 때: 활짝")
    if 1.75 < u < 2.75: tag(h, at("h", i, t, "tr"), (206, 226), "빠를 때: 접기")
ep.scenes = [(0, s1, lambda t: (180, 345, z(t, 0, SN, 1.12, 1.0) + .05 * out_cubic(seg(t, SN, SN + .25)) - .05 * seg(t, SN + .3, T2)), o1), (T2, s2, lambda t: (200, 335, z(t, T2, T3, 1.0, 1.12)), o2), (T3, s3, lambda t: (190, 330, z(t, T3, T4, 1.06, 1.0)), o3), (T4, s4, lambda t: (190, 330, z(t, T4, T5, 1.0, 1.05)), o4), (T5, s5, lambda t: (180, 360, z(t, T5, T6, 1.0, 1.06)), o5),
             (T6, s6, lambda t: (180, 330, z(t, T6, T7, 1.05, 1.0)), o6), (T7, s7, lambda t: (190, 320, z(t, T7, T8, 1.0, 1.05)), o7), (T8, s8, lambda t: (180, 330, z(t, T8, T9, 1.0, 1.04)), o8), (T9, s9, lambda t: (180, 345, 1.0 + .06 * ease_(seg(t, T9 + .9, T9 + 1.8)) - .06 * ease_(seg(t, T9 + 2.7, T9 + 3.6)) + .12 * in_cubic(seg(t, T - .5, T))), o9)]
ep.shakes = [(.30, 2), (SN + .22, 3), (T5 + 2.8, 2), (T6 + 1.72, 2), (T7 + .6, 2), (T7 + 1.7, 2), (T9 + 1.8, 2)]
SFX = [(0, "whoosh_rise"), (.34, "pop_low"), (.75, "tick"), (1.05, "tick"), (SN, "whoosh_soft"), (SN + .22, "clank"), (2.4, "blip"), (3.2, "whoosh_soft"), (T2, "whoosh_soft"), (T2 + .4, "blip_soft"), (T2 + 1.2, "whoosh_rise"), (T2 + 1.95, "hit_crunch"), (T2 + 2.9, "tick"), (T3, "whoosh_soft"), (T3 + .6, "pop_low"), (T3 + 1.4, "whoosh_rise"), (T3 + 2.05, "clank"), (T3 + 2.85, "blip"), (T3 + 3.7, "tick"),
       (T4, "whoosh_soft"), (T4 + .5, "tick"), (T4 + .9, "tick"), (T4 + 1.3, "tick"), (T4 + 1.7, "tick"), (T4 + 2.1, "tick"), (T4 + 2.5, "coin_get"), (T4 + 3.3, "blip_soft"), (T5, "whoosh_soft"), (T5 + .3, "blip_soft"), (T5 + .8, "blip_soft"), (T5 + 1.35, "blip"), (T5 + 2.0, "blip"), (T5 + 2.75, "pop_8bit"), (T5 + 3.1, "jingle_up"), (T6, "launch_roar"), (T6 + .9, "whoosh_rise"), (T6 + 1.75, "boom"), (T6 + 2.4, "blip_soft"), (T6 + 3.1, "whoosh_soft"),
       (T7, "whoosh_soft"), (T7 + .5, "buzz_down"), (T7 + 1.5, "alarm_2tone"), (T7 + 2.3, "tick"), (T8, "whoosh_soft"), (T8 + .4, "blip"), (T8 + 1.1, "buzz_down"), (T8 + 2.3, "blip_soft"), (T8 + 3.2, "tick"), (T9, "whoosh_rise"), (T9 + .45, "blip"), (T9 + .95, "clank"), (T9 + 1.3, "launch_roar"), (T9 + 1.85, "coin_get"), (T9 + 2.75, "clank"), (T9 + 3.6, "pop_low"), (T9 + 4.0, "whoosh_rise")]
def frame(t):
    out = ep.frame(t); return px.dissolve(out, ep.frame(0), seg(t, T - .15, T)) if t > T - .15 else out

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
