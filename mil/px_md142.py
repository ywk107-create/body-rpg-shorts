"""MD142 군용 라면 뽀글이의 과학(군대 공감 원리, 픽셀 v3, 37초, 맑은 낮). 3D = mil/assets_px_ramen.py → out/MD142/px3. 사용법은 mil/V3_GUIDE.md
흐름: 딱딱한 면이 물에 풍덩(왜 익지?) → 뽀글이 + '봉지에 바로 부어도 될까?'를 먼저 연다 → 이미 익은 면 + '왜 딱딱할까?' → 기름에서 물이 빠져 구멍 → 구멍으로 물이 스며 통통 → 봉지에 주전자가 다가오다 멈춤 → 봉지가 휘고 쏟아짐 → 답: 끓이는 그릇(팔로우 칩) → 한 젓가락, 냄비 속으로(첫 장면)"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_tank_mat as TK; TK.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 37.0; BGM = "lab"
ep = Ep(ID, T, D, colors=56); A = ep.anc
T2, T3, T4, T4B, T5, T6, T7, T8, T9 = 3.8, 7.6, 11.5, 13.4, 16.1, 20.5, 23.6, 28.0, 32.2
@lru_cache(None)
def have(n, i):
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
fr = lambda t, t0, n, fps=12: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
@lru_cache(8)
def backdrop(hz): im = L.sky(hz, 5).copy(); return L.ridge(im, hz, 40, 15, (K[1], K[2], K[3]))
def lay(n, i, t): q = K0(n, i); hz = max(60, min(560, int(A(q)["hz"][1]))) if "hz" in A(q) else 330; im = backdrop(hz).copy(); s = PP.t3(D, q, hz, bands=(.40, .90), grime=.03)[0] if n in "cd" else PP.seq(D, q, None, hz); im.paste(s, (0, 0), s); return im, A(q)
air = lambda im, t: L.dust(im, t, 24, 5, 230, 600, -14, (K[5], CREAM[1], E[2]))
WARM = ((178, 198, 210), (216, 228, 230), (240, 242, 234), (252, 252, 246))
def steam(im, t, x, y, w=60, h=170, n=7, r=26, dens=.5, k=1.0):
    """모락모락 김: 실타래처럼 휘며 올라가다 흩어지는 가닥들(점무늬라 뒤가 비친다)"""
    if k <= .02: return im
    u = np.clip((y - YS) / h, 0, 1); on = (YS <= y) & (YS > y - h); m = np.zeros(on.shape, np.float32); q = max(3, n // 2 + 1); nz = L.fbm(XS / 13, (YS + t * 70) / 26, 9, 3)
    for j in range(q):
        ph = j * 2.1; cx = x + w * (j / (q - 1) * 2 - 1) * (.72 + .30 * u) + (4 + 13 * u) * np.sin((y - YS) / 21 - t * 2.6 + ph); wd = r * (.16 + .42 * u); m = np.maximum(m, (1 - np.abs(XS - cx) / wd) * (.75 + .25 * math.sin(t * 1.7 + ph)))
    v = np.where(on, np.clip(m, 0, 1) ** .7 * (1 - u) ** .8 * np.minimum(1, u * 9 + .25) * (.35 + 1.3 * nz), 0) * dens * 1.5 * k; im = L.put(im, WARM[2], v > BT * .95 + .04); return L.put(im, WARM[3], v > BT * .9 + .34)
def liquid(t, cols, dx, dy, seed):
    """단면 장면의 배경: 흐르는 기름·물(결이 있는 4단)"""
    v = L.fbm((XS + t * dx) / 58, (YS + t * dy) / 22, seed, 4) * .85 + .22 * np.sin((XS * .5 + YS) / 46 + t * 1.3) * .5 + .16 * (1 - YS / H); return Image.fromarray(L.steps(np.clip(v, 0, 1), cols, .45))
OIL = ((92, 58, 26), (138, 88, 32), (184, 124, 44), (226, 170, 72)); WAT = ((20, 52, 82), (32, 82, 118), (56, 122, 156), (112, 176, 196))
def sepia(im, t):
    """옛 사진 빛깔 → 지금 색으로(점무늬로 걷힌다)"""
    u = seg(t, T2 + .55, T2 + 1.35)
    if u >= 1: return im
    a = np.asarray(im).astype(np.float32); g = a @ np.array((.3, .59, .11), np.float32) / 255; s = L.steps(np.clip(g * 1.05, 0, 1), ((44, 30, 24), (92, 64, 44), (146, 108, 72), (196, 158, 108), (232, 204, 156)), .5); return L.put(im, s, (XS + YS * .35) > -30 + 660 * in_out(u) + BT * 40)

# ---------------- 장면 그림 ----------------
def s1(t):
    i = fr(t, 0, 46); im, a = lay("a", i, t); w = a["wl"]
    if t >= .25: im = L.streaks(im, w[0], w[1] - 30, -90, 150, 20, 60 + 260 * (t - .25), 100 + 300 * (t - .25), 4, (CREAM[2], (150, 206, 214))) if t < .42 else im; im = L.debris(im, t - .25, 26, w[0], w[1] - 20, 4, (70, 210), (-170, -10), 230, 1.1, ((50, 104, 134), (150, 206, 214), (226, 242, 244)))
    return air(steam(im, t, w[0], w[1] - 10, 110, 190, 8, 30, .55, .25 + .75 * seg(t, 1.2, 2.2)), t)
def s2(t):
    i = fr(t, T2, 46); im, a = lay("b", i, t); m_ = a["mouth"]
    if t > T2 + .25: im = L.debris(im, t - T2 - .25, 12, a["bag"][0] + 10, a["bag"][1] + 72, 7, (30, 100), (-175, -5), 190, .6, (E[2], CREAM[1], K[5]))
    return air(sepia(steam(im, t, m_[0], m_[1] + 4, 40, 70, 4, 16, .55, seg(t, T2 + .3, T2 + .9)), t), t)
def s3(t):
    i = fr(t, T3, 48); im, a = lay("c", i, t); im = steam(im, t, a["st"][0], a["st"][1] + 26, 62, 70, 8, 20, .75); im = steam(im, t, a["ex"][0], a["ex"][1] + 40, 26, 120, 6, 18, .6); return air(steam(im, t + .4, a["ch"][0], a["ch"][1], 22, 120, 6, 22, .6), t)
def s4(t):
    if t < T4B: i = fr(t, T4, 24); im, a = lay("d", i, t); return air(steam(im, t, a["top"][0], a["top"][1] - 20, 110, 160, 7, 24, .45, seg(t, T4 + .4, T4 + .8)), t)
    i = fr(t, T4B, 30, 11.4); im = liquid(t, OIL, 10, 46, 21); s = PP.seq(D, K0("e", i)); im.paste(s, (0, 0), s); return L.bubbles(im, t, 60, 200, 620, 22, 70, 4, 90, (K[5], CREAM[2], K[4]))
def s5(t):
    i = fr(t, T5, 54); im = liquid(t, WAT, -16, 20, 33); s = PP.seq(D, K0("f", i)); im.paste(s, (0, 0), s); return L.bubbles(im, t, 300, 180, 620, 20, 60, 6, 50)
def s6(t): i = fr(t, T6, 38); im, a = lay("g", i, t); return air(steam(im, t, a["sp"][0] + 6, a["sp"][1] - 4, 12, 60, 4, 14, .6), t)
def s7(t):
    i = fr(t, T7, 54); im, a = lay("h", i, t); m_ = a["mouth"]; im = steam(im, t, m_[0], m_[1], 44, 70, 6, 18, .6, 1 - seg(t, T7 + 1.7, T7 + 2.0)); im = steam(im, t, a["pd"][0], a["pd"][1] - 10, 120, 150, 8, 26, .5, seg(t, T7 + 2.1, T7 + 2.6))
    if t > T7 + 2.05: im = L.debris(im, t - T7 - 2.05, 22, m_[0], m_[1], 5, (60, 190), (-170, -10), 240, .9, ((50, 104, 134), (150, 206, 214), (226, 242, 244)))
    return air(im, t)
def s8(t):
    i = fr(t, T8, 50); im, a = lay("i", i, t); w = a["wl"]
    if t > T8 + .25: im = L.debris(im, t - T8 - .25, 14, a["pot"][0] - 60, a["pot"][1] + 40, 7, (40, 120), (-175, -5), 190, .6, (E[2], CREAM[1], K[5]))
    if t > T8 + 1.1: im = L.debris(im, t - T8 - 1.1, 20, w[0], w[1] - 20, 9, (60, 180), (-165, -15), 230, .9, ((222, 112, 36), (255, 190, 98), K[5]))
    return air(steam(im, t, w[0], w[1] - 6, 104, 130, 6, 24, .5, seg(t, T8 + .3, T8 + .8)), t)
def s9(t): i = fr(t, T9, 58); im, a = lay("j", i, t); w = a["wl"]; return air(steam(im, t, w[0], w[1] - 6, 108, 130, 6, 24, .5), t)

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); px.text(d, (180, 150 + k), large, c, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k])
def chip(h, t, t0, s, x=22, y=460): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def o1(h, t):
    i = fr(t, 0, 46); card(h, t, 1, -1, "안 끓였는데", "면이 왜 익지?", L.RED)
    if .75 < t < 2.0: tag(h, at("a", i, t, "wl"), (190, 456), "뜨거운 물")
    if t > 2.5: tag(h, at("a", i, t, "n"), (34, 456), "스르르 풀린 면")
def o2(h, t):
    i = fr(t, T2, 46); card(h, t, 2, T2 + .1, "추억의 군대 간식", "뽀글이", GOLD[0])
    if t > T2 + 1.9: chip(h, t, T2 + 1.9, "그럼 봉지에 바로 부어도 될까?")
def o3(h, t):
    i = fr(t, T3, 48); card(h, t, 3, T3 + .1, "공장에서 나올 때", "이미 익은 면", GOLD[0])
    if T3 + .7 < t < T3 + 2.4: tag(h, at("c", i, t, "st"), (34, 206), "뜨거운 김")
    if t > T3 + 1.3 and t < T3 + 2.5: tag(h, at("c", i, t, "out"), (196, 456), "익은 면")
    if t > T3 + 2.5: chip(h, t, T3 + 2.5, "그런데 왜 이렇게 딱딱할까?")
def o4(h, t):
    card(h, t, 4, T4 + .1, "물이 빠진 자리마다", "작은 구멍", GOLD[0])
    if T4 + .7 < t < T4B - .4: tag(h, at("d", fr(t, T4, 24), t, "oil"), (30, 456), "뜨거운 기름")
    if t > T4B + .35: i = fr(t, T4B, 30, 11.4); t < T4B + 1.35 and tag(h, at("e", i, t, "top"), (28, 206), "빠져나가는 물"); t > T4B + 1.35 and tag(h, at("e", i, t, "hole"), (150, 456), "남은 구멍")
def o5(h, t):
    i = fr(t, T5, 54); card(h, t, 5, T5 + .1, "뜨거운 물이 스며들면", "다시 부드럽게", GOLD[0])
    if T5 + .6 < t < T5 + 2.3: tag(h, at("f", i, t, "hole"), (150, 456), "구멍으로 스며드는 물")
    if t > T5 + 2.8: tag(h, at("f", i, t, "bot"), (30, 456), "통통해진 면")
def o6(h, t):
    i = fr(t, T6, 38); card(h, t, 6, T6 + .1, "그럼 봉지에", "바로 부어도?", L.RED)
    if t > T6 + 1.3: p = at("g", i, t, "head"); L.title(h, 292, 216 - int(6 * abs(math.sin((t - T6) * 5))), "?", K[5], 2)
def o7(h, t):
    i = fr(t, T7, 54); card(h, t, 7, T7 + .1, "뜨거운 물을 부으면", "변형 + 화상", L.RED)
    if T7 + .7 < t < T7 + 1.75: tag(h, at("h", i, t, "side"), (206, 300), "휘는 봉지")
    if t > T7 + 2.5: tag(h, at("h", i, t, "pd"), (150, 340), "쏟아진 뜨거운 물")
def o8(h, t):
    i = fr(t, T8, 50); card(h, t, 8, T8 + .1, "식약처 안내는", "끓이는 그릇에", GOLD[0])
    if T8 + .5 < t < T8 + 2.2: tag(h, at("i", i, t, "pot"), (170, 456), "끓이는 용도의 그릇")
    if T8 + 2.35 < t < T9 - .05: chip(h, t, T8 + 2.35, "이런 군대 원리가 궁금하면 팔로우")
def o9(h, t):
    i = fr(t, T9, 58); card(h, t, 9, T9 + .1, "봉지는 추억으로", "라면은 그릇에", GOLD[0])
    if T9 + 1.0 < t < T9 + 2.9: tag(h, at("j", i, t, "nd"), (176, 456), "잘 익은 한 젓가락")
cam = lambda a, b, z0, z1, x=180, y=340: (lambda t: (x, y, z(t, a, b, z0, z1)))
ep.scenes = [(0, s1, lambda t: (176, 360, 1.0 + .10 * out_cubic(seg(t, .22, .42)) - .07 * seg(t, .6, 1.6) + .07 * seg(t, 1.8, T2)), o1), (T2, s2, lambda t: (172, 330, 1.0 + .03 * seg(t, T2, T2 + 1.5) + .07 * in_out(seg(t, T2 + 1.7, T2 + 2.5))), o2), (T3, s3, lambda t: (150 + 60 * in_out(seg(t, T3 + .9, T3 + 2.4)), 350, 1.06 + .06 * seg(t, T3, T4)), o3),
             (T4, s4, lambda t: (190, 350, 1.0 + 1.1 * in_cubic(seg(t, T4 + 1.2, T4B)) + .05 * seg(t, T4, T4 + 1.2)) if t < T4B else (180, 340, 1.18 - .16 * out_cubic(seg(t, T4B, T4B + .6)) + .05 * seg(t, T4B + .6, T5)), o4), (T5, s5, lambda t: (180, 340, 1.10 - .10 * in_out(seg(t, T5 + 1.8, T5 + 3.0)) + .03 * seg(t, T5 + 3.0, T6)), o5),
             (T6, s6, cam(T6, T7, 1.0, 1.07, 190, 320), o6), (T7, s7, lambda t: (180, 340, 1.05 - .05 * in_out(seg(t, T7 + 1.4, T7 + 2.1)) + .06 * seg(t, T7 + 2.2, T8)), o7), (T8, s8, cam(T8, T9, 1.0, 1.04, 186, 320), o8), (T9, s9, lambda t: (182, 390, 1.0 + .05 * seg(t, T9, T9 + 3) + .05 * in_out(seg(t, T9 + 3.2, T))), o9)]
ep.shakes = [(.25, 3), (T2 + .25, 2), (T4 + .45, 2), (T7 + 2.1, 3), (T8 + .25, 3), (T8 + 1.1, 2)]
SFX = [(0, "whoosh_rise"), (.25, "hit_crunch"), (.6, "pop_low"), (1.3, "pop_8bit"), (2.0, "blip_soft"), (2.6, "pop_low"), (3.2, "blip_soft"), (T2, "whoosh_soft"), (T2 + .25, "pop_low"), (T2 + 1.0, "whoosh_rise"), (T2 + 1.9, "blip"), (T2 + 2.8, "blip_soft"), (T3, "whoosh_soft"), (T3 + .7, "clank"), (T3 + 1.3, "coin_get"), (T3 + 1.9, "clank"), (T3 + 2.5, "blip"), (T3 + 3.2, "clank"),
       (T4, "whoosh_soft"), (T4 + .45, "hit_crunch"), (T4 + 1.2, "whoosh_rise"), (T4B + .1, "pop_low"), (T4B + .5, "pop_8bit"), (T4B + .9, "pop_8bit"), (T4B + 1.35, "blip"), (T4B + 2.0, "pop_8bit"), (T5, "whoosh_soft"), (T5 + .6, "pop_low"), (T5 + 1.2, "pop_8bit"), (T5 + 1.8, "pop_low"), (T5 + 2.4, "whoosh_rise"), (T5 + 2.9, "coin_get"), (T5 + 3.7, "blip_soft"),
       (T6, "whoosh_soft"), (T6 + .6, "whoosh_rise"), (T6 + 1.1, "clank"), (T6 + 1.5, "blip"), (T6 + 2.3, "tick"), (T7, "whoosh_soft"), (T7 + .4, "buzz_down"), (T7 + 1.2, "zap"), (T7 + 2.05, "hit_crunch"), (T7 + 2.6, "alarm_2tone"), (T7 + 3.5, "pop_low"), (T8, "whoosh_soft"), (T8 + .25, "clank"), (T8 + 1.1, "hit_crunch"), (T8 + 1.7, "pop_8bit"), (T8 + 2.35, "coin_get"), (T8 + 3.2, "pop_8bit"),
       (T9, "whoosh_soft"), (T9 + .6, "whoosh_rise"), (T9 + 1.0, "coin_get"), (T9 + 2.0, "blip_soft"), (T9 + 3.05, "whoosh_soft"), (T9 + 4.0, "whoosh_rise")]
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
