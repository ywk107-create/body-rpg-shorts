"""MD83 사격장 귀마개(군대 공감 원리, 픽셀 v3, 36초, 맑은 낮 톤). 3D = mil/assets_px_ear.py → out/MD83/px3. 귀 안은 개략 그림. 사용법은 mil/V3_GUIDE.md
색 약속: 소리 주황 / 귀마개 연두 / 다친 곳 회보라
흐름: 총성이 귓속으로 → 소리 탑이 140 선을 넘음 → 달팽이관 속이 쓰러짐 → '두 귀 중 어느 쪽?' → 왼쪽 귀 + 66% 직후 프로필 칩 → 3dB마다 절반 시계 → '그냥 밀면 될까?' 말기 → 당기기·부풀기 → 손 덮어 확인 → 막힌 귀에서 다시 첫 장면"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()                          # 밝은 톤. 노을·밤·그날의 기록이면 이 줄을 지운다
from px_kit3 import *
import px_ppl as PP, px_k9_mat as K9; K9.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 36.0; BGM = "march"
ep = Ep(ID, T, D, colors=56); A = ep.anc
@lru_cache(None)
def have(n, i):
    """--look에서만: 아직 안 뽑은 장이면 가장 가까운 장으로 대신한다(본 렌더에서는 빠진 장이 있으면 그대로 멈춘다)"""
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))   # 처음 빠르고 끝까지 조금씩 움직이는 줌
fr = lambda t, t0, n, fps=12: max(0, min(n - 1, int((t - t0) * fps)))                                   # 한 번만 재생하는 장 번호(되풀이는 int(t*12) % n)
T2, T3, T4, T5, T6, T7, T8, T9, TJ = 3.5, 7.5, 11.5, 14.8, 19.2, 23.0, 26.3, 30.4, 34.2
@lru_cache(None)
def backdrop(hz, seed=5): im = L.sky(hz, seed).copy(); return L.ridge(im, hz, 40, 15, (K[1], K[2], K[3]))
TEX5 = {"flesh": ((150, 60, 74), (190, 84, 92), (222, 118, 118), (246, 158, 148), (255, 196, 182)), "fleshd": ((64, 22, 44), (98, 36, 58), (138, 54, 72), (178, 78, 90), (214, 112, 114)), "bone": ((150, 126, 98), (188, 164, 126), (216, 196, 154), (238, 222, 184), (252, 244, 214)),
        "airb": ((58, 118, 170), (88, 158, 206), (128, 196, 226), (176, 226, 242), (236, 252, 252)), "olf": ((60, 34, 108), (84, 50, 146), (118, 72, 184), (152, 104, 212), (192, 150, 240)), "olfl": ((104, 70, 164), (134, 98, 194), (170, 130, 224), (204, 170, 244), (238, 218, 255))}
def marble(a, t, names, k=1.0):
    """납작한 면(살·뼈·달팽이관 벽)에 은은한 결을 얹는다"""
    a = a.copy()
    for nm in names:
        m = np.zeros(a.shape[:2], bool); lv = np.zeros(a.shape[:2], np.float32)
        for q, c in enumerate(L.RAMP[nm]): w = (a[..., :3] == c).all(-1) & (a[..., 3] > 0); m |= w; lv[w] = (.18, .52, .84)[q]
        if m.sum() > 60: v = 1 - np.abs(2 * L.fbm(XS / (26 * k), YS / (15 * k) + .15 * math.sin(t * 1.4), 17, 3) - 1); a[m, :3] = L.steps(np.clip(lv * .80 + .06 + (v - .74) * .75, 0, 1), TEX5[nm], .4)[m]
    return a
WHT = ((168, 200, 222), (214, 230, 236), (250, 250, 242))
def lay(n, i, t=0.):
    q = K0(n, i); wall = n == "c"; hz = None if wall else max(60, min(560, int(A(q)["hz"][1]))) if "hz" in A(q) else 60; im = Image.new("RGB", (W, H), TEX5["olf"][0]) if wall else backdrop(hz).copy(); s = PP.seq(D, q, None, hz)
    if n in "achj": s = Image.fromarray(marble(np.array(s), t, ("airb", "olf", "olfl") if wall else ("flesh", "fleshd", "bone"), 1.6 if wall else 1.0))
    im.paste(s, (0, 0), s); return im
def air(im, t, n=22): return L.dust(im, t, n, 5, 230, 600, -20, (K[5], CREAM[1], WHT[2]))
def flash(im, x, y, v, r=26):
    """총구 불꽃: 0.12초쯤 번쩍"""
    if not 0 <= v < .14: return im
    k = 1 - v / .14; im = L.fire(im, [(x + 10, y, r * k + 4, r * .5 * k + 3, 0)], t=v * 20); return L.streaks(im, x, y, 0, 70, 10, 10 + 120 * v, 34 + 260 * v, 5, (K[5], CREAM[2]))
# ---------------- 장면 그림 ----------------
def s1(t):
    i = fr(t, 0, 42); a = A(K0("a", i)); im = lay("a", i, t)
    if .35 < t: v = (t * 4.2) % 1; im = L.streaks(im, *a["dr"], -90, 340, 9, 10 + 14 * v, 18 + 26 * v, 6 + int(t * 4.2), (CREAM[2], K[5]))
    return air(im, t, 16)
SH = (.28, 1.53, 2.78); SE = (.25, 1.60, 2.95)
def s2(t):
    i = fr(t, T2, 48); a = A(K0("b", i)); im = air(lay("b", i), t); u = t - T2
    for q in SH: im = flash(im, *a["mz"], u - q)
    return im
def s3(t): return L.dust(lay("c", fr(t, T3, 48), t), t, 26, 5, 60, 620, -30, (TEX5["airb"][2], TEX5["airb"][4], WHT[2]))
def s4(t): return air(lay("d", fr(t, T4, 40)), t)
def s5(t):
    i = fr(t, T5, 54); a = A(K0("e", i)); im = air(lay("e", i), t); u = t - T5
    for q in SE:
        im = flash(im, *a["mz"], u - q, 20); v = u - q - .40
        if 0 < v < .45: im = L.streaks(im, *a["l"], -90, 350, 16, 12 + 60 * v, 26 + 130 * v, 7, (L.RED, (255, 200, 120)))
    return im
def s6(t): return air(lay("f", fr(t, T6, 48)), t)
def s7(t): return air(lay("g", fr(t, T7, 40)), t)
def s8(t): return air(lay("h", fr(t, T8, 50), t), t, 14)
def s9(t): return air(lay("i", fr(t, T9, 44)), t) if t < TJ else air(lay("j", fr(t, TJ, 22), t), t, 14)
ease_ = lambda q: q * q * (3 - 2 * q)

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); px.text(d, (180, 150 + k), large, c, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k])
def chip(h, t, t0, s, x=22, y=462): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def o1(h, t):
    i = fr(t, 0, 42); card(h, t, 1, -1, "사격장 총소리 한 발", "귀가 영영?", L.RED)
    if t > 1.35: tag(h, at("a", i, t, "dr"), (120, 440), "고막")
    if t > 1.75: tag(h, at("a", i, t, "co"), (208, 226), "달팽이관")
def o2(h, t):
    i = fr(t, T2, 48); u = t - T2
    if u < 1.5: card(h, t, 2, T2 + .1, "어른이 넘지 말 선", "최고 140dB", GOLD[0])
    else: card(h, t, 2, T2 + 1.5, "총소리 최고치는", "약 140~175dB", L.RED)
    if u > .4: tag(h, at("b", i, t, "l140"), (24, 440), "빨간 선 = 140dB")
def o3(h, t):
    i = fr(t, T3, 48); u = t - T3; card(h, t, 3, T3 + .1, "단 한 발로도", "영구 손상 가능", L.RED)
    if u > .6: tag(h, at("c", i, t, "hair"), (24, 214), "달팽이관 속(개략)")
    if u > 2.3: chip(h, t, T3 + 2.3, "쓰러진 채 못 일어난다")
def o4(h, t):
    i = fr(t, T4, 40); u = t - T4; card(h, t, 4, T4 + .1, "두 귀 중 더 다치는 쪽", "어느 쪽?", L.RED); on = int(u / .6) % 2 == 0
    if u > .3: k = "l" if on else "r"; x, y = at("d", i, t, k); L.title(h, int(min(276, max(44, x))), 214, "?", GOLD[1], 3)
def o5(h, t):
    i = fr(t, T5, 54); u = t - T5
    if u < 2.1: card(h, t, 5, T5 + .1, "긴 총 든 오른손잡이", "왼쪽 귀!", GOLD[0])
    else: card(h, t, 5, T5 + 2.1, "왼쪽 귀가 더 나빴다", "한 연구 66%", GOLD[0])
    if .5 < u < 2.6: tag(h, at("e", i, t, "l"), (196, 214), "왼쪽 귀: 총구 쪽")
    if .9 < u < 2.6: tag(h, at("e", i, t, "r"), (24, 214), "오른쪽: 머리 뒤")
    if u > 2.6: chip(h, t, T5 + 2.6, "더 신기한 원리는 프로필에")
def o6(h, t):
    u = t - T6; k = sum(u > q for q in (1.15, 2.0, 2.85)); s = (("85dB라면", "하루 8시간"), ("3dB 커지면", "4시간"), ("3dB 더 커지면", "2시간"), ("또 3dB 커지면", "1시간"))[k]; card(h, t, 6, T6 + ((.1, 1.15, 2.0, 2.85)[k]), *s, GOLD[0] if k == 0 else L.RED)
    if .4 < u < 1.5: px.tag(h, (24, 462), "시계 = 듣고 있어도 되는 시간")
def o7(h, t):
    u = t - T7
    if u < 1.2: card(h, t, 7, T7 + .1, "귀마개, 그냥", "밀어 넣으면 끝?", L.RED)
    else: card(h, t, 7, T7 + 1.2, "첫째, 손가락으로", "가늘게 말기", GOLD[0])
def o8(h, t):
    i = fr(t, T8, 50); u = t - T8
    if u < 2.0: card(h, t, 8, T8 + .1, "둘째, 귀 윗부분을", "위·뒤로 당기기", GOLD[0])
    else: card(h, t, 8, T8 + 2.0, "셋째, 부풀 때까지", "누르고 있기", GOLD[0])
    if .9 < u < 2.0: tag(h, at("h", i, t, "can"), (150, 440), "귓길이 펴진다")
    if u > 2.6: tag(h, at("h", i, t, "pl"), (150, 440), "귓길을 꽉 채운다")
def o9(h, t):
    u = t - T9
    if t >= TJ: card(h, t, 9, TJ, "제대로 끼웠다면", "총소리 한 발은?", L.RED); return
    card(h, t, 9, T9 + .1, "손으로 덮어 보니", "훨씬 조용하다?" if u < 1.75 else "다시 끼기!", L.RED if u < 1.75 else GOLD[0])
    if u > .9: tag(h, at("i", fr(t, T9, 44), t, "r"), (24, 440), "덜 막혔다는 신호")
ep.scenes = [(0, s1, lambda t: (180, 330, 1.10 - .10 * out_cubic(seg(t, 0, .6)) + .03 * seg(t, .6, T2)), o1), (T2, s2, lambda t: (180, 380, z(t, T2, T3, 1.0, 1.06)), o2), (T3, s3, lambda t: (180, 360, z(t, T3, T4, 1.08, 1.0)), o3), (T4, s4, lambda t: (180, 340, z(t, T4, T5, 1.0, 1.06)), o4), (T5, s5, lambda t: (180, 340, z(t, T5, T6, 1.0, 1.05)), o5),
             (T6, s6, lambda t: (180, 340, z(t, T6, T7, 1.0, 1.05)), o6), (T7, s7, lambda t: (180, 330, z(t, T7, T8, 1.0, 1.06)), o7), (T8, s8, lambda t: (180, 340, z(t, T8, T9, 1.0, 1.04)), o8), (T9, s9, lambda t: (180, 330, z(t, T9, TJ, 1.0, 1.05)) if t < TJ else (180, 330, 1.0 + .10 * ease_(seg(t, TJ, T))), o9)]
SHK = [(.05, 3), (.40, 2), *[(T2 + q, 3) for q in SH], (T3 + .6, 2), *[(T5 + q, 2) for q in SE], *[(T6 + q, 2) for q in (1.15, 2.0, 2.85)], (TJ + .1, 2)]
def camj(f):
    """흔들림을 카메라 이동으로: px.shake는 화면을 말아 돌려 맨 아래에 하늘 줄이 비친다. 배율 1.025로 흔들릴 여백을 둔다"""
    def g(t):
        x, y, q = f(t); q *= 1.025; hx, hy = W / q / 2, H / q / 2; dx = dy = 0
        for st, n in SHK:
            k = int((t - st) * 30 + 1e-6)
            if 0 <= k < n: dx, dy = ((3, -2), (-2, 2), (1, -1))[k]
        return max(hx + 4, min(W - hx - 4, x)) + dx, max(hy + 3, min(H - hy - 3, y)) + dy, q
    return g
ep.scenes = [(a, b, camj(c), o) for a, b, c, o in ep.scenes]
SFX = [(0, "boom"), (.04, "whoosh_rise"), (.42, "hit_crunch"), (1.1, "whoosh_soft"), (1.4, "blip"), (1.8, "blip"), (2.5, "pop_low"), (3.0, "tick"), (T2, "whoosh_soft"), (T2 + .28, "boom"), (T2 + .42, "blip"), (T2 + 1.0, "tick"), (T2 + 1.53, "boom"), (T2 + 1.7, "alarm_2tone"), (T2 + 2.78, "boom"), (T2 + 3.4, "tick"),
       (T3, "whoosh_rise"), (T3 + .55, "hit_crunch"), (T3 + 1.2, "zap"), (T3 + 1.8, "buzz_down"), (T3 + 2.35, "blip"), (T3 + 3.1, "tick"), (T4, "whoosh_soft"), (T4 + .3, "blip"), *[(T4 + .6 * k, "blip_soft") for k in range(1, 6)], (T5, "whoosh_soft"), *[(T5 + q, "boom") for q in SE], (T5 + .67, "hit_crunch"), (T5 + 1.0, "blip"), (T5 + 2.1, "pop_low"), (T5 + 2.65, "coin_get"), (T5 + 3.8, "tick"),
       (T6, "whoosh_soft"), (T6 + .4, "blip"), (T6 + .8, "tick"), (T6 + 1.15, "clank"), (T6 + 1.6, "tick"), (T6 + 2.0, "clank"), (T6 + 2.45, "tick"), (T6 + 2.85, "clank"), (T6 + 3.3, "tick"), (T7, "whoosh_soft"), (T7 + .3, "pop_low"), (T7 + .8, "blip_soft"), (T7 + 1.2, "pop_8bit"), (T7 + 1.7, "tick"), (T7 + 2.2, "tick"), (T7 + 2.7, "blip"),
       (T8, "whoosh_soft"), (T8 + .4, "whoosh_rise"), (T8 + 1.0, "blip"), (T8 + 1.75, "pop_low"), (T8 + 2.1, "pop_8bit"), (T8 + 2.7, "blip"), (T8 + 3.5, "tick"), (T9, "whoosh_soft"), (T9 + .85, "pop_low"), (T9 + 1.3, "blip"), (T9 + 1.8, "pop_8bit"), (T9 + 2.8, "pop_low"), (T9 + 3.3, "tick"), (TJ, "whoosh_rise"), (TJ + .15, "clank"), (TJ + .9, "clank"), (TJ + 1.4, "whoosh_soft")]
def frame(t):
    out = ep.frame(t); return px.dissolve(out, ep.frame(0), seg(t, T - .3, T)) if t > T - .3 else out     # 끝 → 첫 화면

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
