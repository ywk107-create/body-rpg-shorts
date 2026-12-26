"""MD81 군견 후각(원리 과학, 픽셀 v3, 36초, 맑은 낮 톤). 3D = mil/assets_px_k9.py → out/MD81/px3. 코 안은 개략 그림. 사용법은 mil/V3_GUIDE.md
색 약속: 냄새 노랑 / 숨 하늘색 / 냄새 세포 보라
흐름: 킁킁 큰 코 + '40배면 끝?' → 구슬 1개 대 60개 → 머리가 갈라져 코 안 두 길 → 냄새 세포 숲 + '내쉬면 냄새도 나갈까?' → 숨만 나가고 냄새는 쌓임(답) 직후 프로필 칩 → 3~7번 킁킁 → 어느 콧구멍부터? → 뇌 5칸 대 33칸 → 냄새를 따라가 찾고 다시 코로"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()                          # 밝은 톤. 노을·밤·그날의 기록이면 이 줄을 지운다
from px_kit3 import *
import px_ppl as PP, px_k9_mat as K9; K9.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 36.0; BGM = "lab"
ep = Ep(ID, T, D, colors=56); A = ep.anc
@lru_cache(None)
def have(n, i):
    """--look에서만: 아직 안 뽑은 장이면 가장 가까운 장으로 대신한다(본 렌더에서는 빠진 장이 있으면 그대로 멈춘다)"""
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))   # 처음 빠르고 끝까지 조금씩 움직이는 줌
fr = lambda t, t0, n, fps=12: max(0, min(n - 1, int((t - t0) * fps)))                                   # 한 번만 재생하는 장 번호(되풀이는 int(t*12) % n)
T2, T3, T4, T5, T6, T7, T8, T9 = 3.5, 7.5, 12.0, 16.0, 20.5, 24.0, 27.6, 31.6; TW = T3 + .95                # TW = 머리가 갈라지는 순간
@lru_cache(None)
def backdrop(hz, seed=5): im = L.sky(hz, seed).copy(); return L.ridge(im, hz, 40, 15, (K[1], K[2], K[3]))
FL = {n: K9.KM[n][1] for n in ("flesh", "fleshd")}; FL5 = {"flesh": ((150, 60, 74), (190, 84, 92), (222, 118, 118), (246, 158, 148), (255, 196, 182)), "fleshd": ((64, 22, 44), (98, 36, 58), (138, 54, 72), (178, 78, 90), (214, 112, 114))}
def marble(a, t, k=1.0):
    """코 안 살결: 납작한 면에 은은한 결을 얹는다"""
    a = a.copy()
    for nm, r in FL.items():
        m = np.zeros(a.shape[:2], bool); lv = np.zeros(a.shape[:2], np.float32)
        for q, c in enumerate(r): w = (a[..., :3] == c).all(-1) & (a[..., 3] > 0); m |= w; lv[w] = (.18, .52, .84)[q]
        if m.sum() > 60: v = 1 - np.abs(2 * L.fbm(XS / (26 * k), YS / (15 * k) + .15 * math.sin(t * 1.4), 17, 3) - 1); a[m, :3] = L.steps(np.clip(lv * .80 + .06 + (v - .74) * .75, 0, 1), FL5[nm], .4)[m]
    return a
def lay(n, i, t=0., wall=False):
    q = K0(n, i); hz = None if wall else max(60, min(560, int(A(q)["hz"][1]))); im = Image.new("RGB", (W, H), FL["fleshd"][0]) if wall else backdrop(hz).copy(); s = PP.seq(D, q, None, hz); s = Image.fromarray(marble(np.array(s), t, 1.8 if wall else 1.0)) if n in "cde" else s; im.paste(s, (0, 0), s); return im
def air(im, t, n=22): return L.dust(im, t, n, 5, 230, 600, -20, (K[5], CREAM[1], WHT[2]))
WHT = ((168, 200, 222), (214, 230, 236), (250, 250, 242))
def suck(im, x, y, t, n=16, r=150, a0=-90, sp=330, seed=3):
    """콧구멍으로 빨려 드는 바람 줄기(바깥 → 안)"""
    d = ImageDraw.Draw(im); rn = random.Random(seed)
    for k in range(n):
        a = math.radians(a0 + sp * (k + rn.random()) / n); u = (rn.random() + t * 2.6) % 1; q = r * (1 - u) + 20; l = 9 + 20 * (1 - u); p0, p1 = (x + q * math.cos(a), y + q * math.sin(a) * .8), (x + (q + l) * math.cos(a + .06), y + (q + l) * math.sin(a + .06) * .8); d.line([p0, p1], fill=WHT[2 if u > .4 else 1], width=2 if u > .55 else 1)
    return im
# ---------------- 장면 그림 ----------------
sn = lambda t, f: max(0, math.sin(2 * math.pi * f * t))
def s1(t):
    i = fr(t, 0, 44); a = A(K0("a", i)); im = air(lay("a", i), t); return suck(im, *a["nr"], t, 13, 120, 90, 190, 4) if sn(t, 3.4) > .15 or t < .3 else im
def s2(t): return air(lay("b", fr(t, T2, 48)), t)
def s3(t):
    u = t - T3; i = fr(t, T3, 56); im = lay("c", i, t)
    if t < TW + .02:
        e = 380 * (1 - ease_(seg(u, .30, .95))) - 10; f = lay("cf", fr(t, T3, 14), t); m = (XS + .35 * (YS - 320) + (BT - .5) * 5) < e; im = Image.fromarray(np.where(m[..., None], np.asarray(f), np.asarray(im)).astype(np.uint8))
        if .30 < u < .95: q = np.abs(XS + .35 * (YS - 320) - e); im = L.put(im, (255, 246, 196), q < 2.2); im = L.put(im, (250, 206, 96), (q >= 2.2) & (q < 6) & (BT > .45))
    return air(im, t, 14)
def s4(t): return L.dust(lay("d", fr(t, T4, 48), t, True), t, 30, 5, 60, 620, -30, ((178, 78, 90), (246, 158, 148), (255, 224, 206)))
def s5(t): return air(lay("e", fr(t, T5, 54), t), t, 14)
def s6(t):
    i = fr(t, T6, 44); a = A(K0("f", i)); im = air(lay("f", i), t); return suck(im, *a["nose"], t, 8, 62, -70, 140, 8) if sn(t - T6, 2) > .1 else im
def s7(t):
    i = fr(t, T7, 44); a = A(K0("g", i)); im = air(lay("g", i), t); u = t - T7
    if sn(u, 2.4) > .1: im = suck(im, *a["r"], t, 7, 58, 95, 120, 8); im = suck(im, *a["l"], t, 7, 58, -30, 120, 9) if u > 2.45 else im
    return im
def s8(t): return air(lay("h", fr(t, T8, 48)), t)
def s9(t): return air(lay("i", fr(t, T9, 54)), t)
ease_ = lambda q: q * q * (3 - 2 * q)

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); px.text(d, (180, 150 + k), large, c, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k])
def chip(h, t, t0, s, x=22, y=462): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def o1(h, t):
    card(h, t, 1, -1, "군견의 냄새 세포", "사람의 40배?", L.RED)
    if t > 1.9: chip(h, t, 1.9, "40배면 끝일까?")
def o2(h, t):
    i = fr(t, T2, 48); u = t - T2
    if u < 2.0: card(h, t, 2, T2 + .1, "구슬 하나에 세포", "500만 개", GOLD[0])
    else: card(h, t, 2, T2 + 2.0, "개는 많으면", "거의 3억 개", L.RED)
    if .5 < u: tag(h, at("b", i, t, "one"), (24, 440), "사람: 구슬 1개")
    if 1.55 < u: tag(h, at("b", i, t, "heap"), (150, 462), "개: 25개부터" if u < 2.3 else "품종에 따라 60개쯤")
def o3(h, t):
    i = fr(t, T3, 56); u = t - T3; card(h, t, 3, T3 + .1, "코 안을 열어 보면", "길이 두 갈래", GOLD[0])
    if u > 1.9: tag(h, at("c", i, t, "cell"), (150, 208), "위: 냄새 세포 쪽")
    if u > 2.7: tag(h, at("c", i, t, "lo"), (150, 440), "아래: 폐로 가는 길")
def o4(h, t):
    i = fr(t, T4, 48); u = t - T4; card(h, t, 4, T4 + .1, "숨을 내쉬면", "냄새도 나갈까?", L.RED)
    if u > .7: tag(h, at("d", i, t, "cell"), (24, 330), "냄새 세포(개략)")
def o5(h, t):
    i = fr(t, T5, 54); u = t - T5; card(h, t, 5, T5 + .1, "숨만 나가고", "냄새는 쌓인다", GOLD[0])
    if .5 < u < 2.6: tag(h, at("e", i, t, "lo"), (110, 440), "숨은 아래 길로")
    if .95 < u < 2.6: tag(h, at("e", i, t, "cell"), (196, 210), "냄새는 위에")
    if u > 2.7: chip(h, t, T5 + 2.7, "더 신기한 원리는 프로필에")
def o6(h, t):
    u = t - T6; card(h, t, 6, T6 + .1, "킁킁, 한 번에", "3~7번 연달아", GOLD[0]); k = min(7, 1 + int(u * 2)); v = u * 2 - int(u * 2) if u < 3.5 else 1
    L.title(h, 292, 204 - int(5 * max(0, 1 - v * 4)), str(k), GOLD[1] if k >= 3 else CREAM[2], 3)
def o7(h, t):
    i = fr(t, T7, 44); u = t - T7
    if u < 1.15: card(h, t, 7, T7 + .1, "처음 맡는 냄새는", "어느 콧구멍부터?", L.RED)
    else: card(h, t, 7, T7 + 1.15, "처음 맡는 냄새는", "오른쪽 먼저", GOLD[0]); tag(h, at("g", i, t, "r"), (24, 330), "오른쪽")
    if u > 2.6: tag(h, at("g", i, t, "l"), (196, 446), "괜찮으면 왼쪽")
def o8(h, t):
    i = fr(t, T8, 48); u = t - T8; card(h, t, 8, T8 + .1, "뇌에서 냄새의 몫", "5% 대 33%" if u > 2.75 else "얼마나 클까?", L.RED if u <= 2.75 else GOLD[0]); a, b = int(5 * seg(u, .75, 1.3)), int(33 * seg(u, 1.45, 2.8))
    x, y = at("h", i, t, "hb"); L.title(h, 88, 194, f"{a}%", CREAM[2], 2) if a else None; L.title(h, 262, 194, f"{b}%", GOLD[1], 2) if b else None
    if u > .5: px.tag(h, (24, 462), "뇌를 100칸으로 나누면")
def o9(h, t):
    u = t - T9; card(h, t, 9, T9 + .1, "냄새 맡는 힘은", "사람의 1만 배 이상", L.RED)
    if .5 < u < 3.0: tag(h, at("i", fr(t, T9, 54), t, "nose"), (150, 458), "땅에 남은 냄새")
ep.scenes = [(0, s1, lambda t: (188, 380, 1.26 - .22 * out_cubic(seg(t, 0, .7)) + .05 * seg(t, .7, T2)), o1), (T2, s2, lambda t: (180, 380, z(t, T2, T3, 1.0, 1.05)), o2), (T3, s3, lambda t: (180, 330, z(t, T3 + 1, T4, 1.0, 1.05)), o3), (T4, s4, lambda t: (180, 400, z(t, T4, T5, 1.12, 1.0)), o4),
             (T5, s5, lambda t: (180, 330, z(t, T5, T6, 1.0, 1.05)), o5), (T6, s6, lambda t: (190, 350, z(t, T6, T7, 1.0, 1.06)), o6), (T7, s7, lambda t: (180, 340, z(t, T7, T8, 1.0, 1.05)), o7), (T8, s8, lambda t: (180, 340, z(t, T8, T9, 1.05, 1.0)), o8), (T9, s9, lambda t: (180, 340, 1.0), o9)]
SHK = [(.05, 2), (T2 + 1.55, 2), (T2 + 3.4, 3), (TW, 2), (T8 + 2.8, 2)]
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
SFX = [(0, "whoosh_rise"), (.05, "pop_low"), (.32, "whoosh_soft"), (.9, "whoosh_soft"), (1.5, "whoosh_soft"), (1.95, "blip_soft"), (2.7, "whoosh_soft"), (T2, "whoosh_soft"), (T2 + .5, "blip"), *[(T2 + .85 + .16 * k, "tick") for k in range(5)], (T2 + 2.05, "pop_low"), *[(T2 + 2.5 + .16 * k, "tick") for k in range(6)], (T2 + 3.4, "hit_crunch"),
       (T3, "whoosh_soft"), (T3 + .3, "whoosh_rise"), (TW, "clank"), (T3 + 1.9, "blip"), (T3 + 2.7, "blip"), (T3 + 3.6, "tick"), (T4, "whoosh_soft"), (T4 + .15, "pop_low"), (T4 + .7, "blip"), (T4 + 1.4, "blip_soft"), (T4 + 2.1, "blip_soft"), (T4 + 2.8, "blip_soft"), (T4 + 3.4, "tick"),
       (T5, "whoosh_rise"), (T5 + .5, "blip"), (T5 + .95, "pop_low"), (T5 + 1.75, "whoosh_rise"), (T5 + 2.75, "coin_get"), (T5 + 3.5, "whoosh_rise"), (T6, "whoosh_soft"), *[(T6 + .12 + .5 * k, ("whoosh_soft", "tick")[k % 2]) for k in range(7)], (T6 + 1.0, "blip"), (T7, "whoosh_soft"), (T7 + .5, "whoosh_soft"), (T7 + 1.15, "pop_low"), (T7 + 1.9, "whoosh_soft"), (T7 + 2.6, "blip"), (T7 + 3.1, "whoosh_soft"),
       (T8, "whoosh_soft"), (T8 + .75, "blip"), *[(T8 + 1.5 + .2 * k, "tick") for k in range(6)], (T8 + 2.8, "jingle_up"), (T9, "whoosh_soft"), (T9 + .5, "blip"), (T9 + 1.1, "tick"), (T9 + 1.8, "tick"), (T9 + 2.9, "pop_low"), (T9 + 3.5, "whoosh_rise"), (T9 + 4.1, "whoosh_soft")]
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
