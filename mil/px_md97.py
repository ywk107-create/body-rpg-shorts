"""MD97 K2·에이브럼스·레오파르트2 비교 (비교·랭킹, 픽셀 v3 재제작, 36초) → out/MD97/MD97.mp4 + contact.png
사용: python mil/px_md97.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_tank3.py → out/px3_md97)
흐름: 노을 격납고 앞에 3대가 굴러와 섬 → 한 대씩 소개 → 정면 3대가 포를 올림(같은 점) → 에이브럼스 옆을 잘라 4명 세기 → 장전수가 손으로 장전
→ K2 단면 3명 → 자동장전 → 작업장에서 포신 나란히(구경 구슬 55개·44개) → 에이브럼스 뒤쪽 열기 → 디젤·가스터빈 엔진 → 무게 → 질문(첫 장면으로).
사실·숫자는 대본 verified 그대로. 차내·엔진은 개략 그림, 성능 순위·방호·적재 발수는 넣지 않는다."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
import px_tank_mat as TK, px_ppl as PP
import px_tone; px_tone.day()                                                   # 밝은 톤(사용자 확정 2026-12-25)
px.SAFE = True; TK.setup()
D = "out/px3_md97"; ep = Ep("MD97", 36.0, D, colors=56); A = ep.anc
AP = TK.TM["apron"][1]
def apron(a, cls, s, hz, seed=9):
    """콘크리트 바닥 결: 원근에 맞춘 얼룩·기름때·물 고인 자리(하늘빛)"""
    z = np.clip(YS - hz, 3, None); X, Wd = (XS - 180) / z * 9, 900 / z; v = L.fbm(X + 40, Wd, seed, 4); m = (cls == "apron") & (a[..., 3] > 0) & ~(a[..., :3] == INK).all(-1); q = np.clip(s + (v - .5) * .62 - .03, 0, 1); a[m, :3] = L.steps(q, AP, .45)[m]
    fine = L.fbm(X * 7, Wd * 7, 3, 3); a[m & (fine > .74), :3] = AP[0]; w = L.fbm(X * .8 + 11, Wd * 1.6 + 4, 21, 3); p = m & (w + (BT - .5) * .06 > .68) & (YS > hz + 50); a[p, :3] = np.where((q > .62)[..., None], AP[1], AP[0])[p]; return a      # 기름때
@lru_cache(300)
def lay(n):
    """3D 한 장 + 바닥 결 → RGBA(파일로 저장해 두고 다시 씀)"""
    f = f"{D}/{n}_ly.png"; src = f"{D}/{n}_oid.png"
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(src): return Image.open(f).convert("RGBA")
    t, cls, s = L.toon3(D, n, bands=(.42, .80), hz=None, grime=.06); im = Image.fromarray(apron(np.array(t), cls, s, max(60, min(560, A(n)["hz"][1])))); q = f"{f}.{os.getpid()}.png"; im.save(q); os.replace(q, f); return im
@lru_cache(40)
def bg(hz, dr=0): h = max(60, min(560, hz)); return L.ridge(L.ridge(L.sky(h, 3, drift=dr), h, 58, 5, (K[1], K[2], K[3])), h, 26, 11, (K[0], K[1], K[2]), 40, 46)
def view(n, t, dust=26, y0=330, y1=600):
    im = bg(A(n)["hz"][1], int(t * 5)).copy(); s = lay(n); im.paste(s, (0, 0), s); return L.dust(im, t, dust, 5, y0, y1, -14, (K[3], K[4], S[2]))
def glow(im, pts, r, t, k=.4):
    """등불 빛무리(디더)"""
    for i, (x, y) in enumerate(pts): im = L.light_splash(im, np.ones_like(XS, bool), x, y, int(r * (1 + .06 * math.sin(t * 7 + i))), K[4], K[5], k)
    return im
fr = lambda n, i: f"{n}{int(clamp(i, 0, 23 if n in ('line', 'eng') else 25 if n in ('load', 'auto') else 15)):03d}"
def exhaust(im, pts, t, k=1.0): return L.smoke(im, [(x - 5 * q - 3 * math.sin(t * 2 + q), y - 7 * q, 4 + 2.2 * q) for x, y in pts for q in range(6)], 6, (K[1], K[2], K[3], K[4]), .55 * k, 9, t=t * 2)
def line(t, i): return view(fr("line", i), t)
def hook(t): return line(t, t * 12)
def heroes(t): j = min(2, int((t - 2.8) / 1.1)); return view(fr(("hk", "ha", "hl")[j], (t - 2.8 - 1.1 * j) * 12 + 2), t, 30)
def same(t): return view(fr("front", (t - 6.1) * 9), t)
def crew4(t): return view("cuta", t, 18, 420, 600)
def load(t): return view(fr("load", (t - 11.8) * 8.4), t, 22, 280, 600)
def crew3(t): return view("cutk", t, 18, 420, 600)
def auto(t): return view(fr("auto", (t - 16.4) * 9.6), t, 22, 280, 600)
# ---------------- 포신: 구경(120mm) 구슬을 줄 세워 길이 재기 ----------------
def beads(im, n, k, dy, c):
    a = A("guns"); (x0, y0), (x1, y1) = a[n + "0"], a[n + "1"]; tot = 55 if n == "k" else 44
    for i in range(int(min(k, tot))): u = (i + .5) / tot; x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + dy; PP.ball(im, x, y, 2.4, c if i % 10 != 9 else ((120, 40, 30), L.RED, K[4]))
    return im
def guns(t):
    im = view("guns", t, 24, 300, 600); c = ((150, 100, 40), GOLD[1], CREAM[2]); im = beads(im, "k", (t - 19.6) * 30, -24, c)
    if t > 22.4: im = beads(im, "a", (t - 22.6) * 32, -20, c)
    return glow(im, [(65, 218), (155, 218), (245, 218)], 34, t, .22)
def heat(im, x, y, w, h, t, amp=3.0):
    """뜨거운 배기에 어른거리는 공기: 가로줄마다 좌우로 흔들림(위로 갈수록 약해짐)"""
    q = np.array(im); X, Y = XS.astype(int), YS.astype(int); f = np.clip(1 - np.abs(XS - x) / w, 0, 1) * ((YS < y + 14) & (YS > y - h)) * np.clip((YS - (y - h)) / h, 0, 1); d = (amp * f * np.sin(YS * .42 + t * 13 + np.sin(XS * .12 + t * 4))).round().astype(int); return Image.fromarray(q[Y, np.clip(X + d, 0, W - 1)])
def rear(t):
    n = fr("rear", (t - 25.0) * 9); im = view(n, t); x, y = A(n)["ex"]; x -= 6; im = L.light_splash(im, YS > y + 40, x - 14, y + 82, 70, K[3], K[4], .20 + .05 * math.sin(t * 9)); im = heat(im, x - 22, y, 74, 120, t); return L.dust(im, t * 3, 26, 8, int(y) - 70, int(y) + 90, -60, (K[4], K[5], CREAM[1]))
def engines(t): im = view(f"eng{int(t * 12) % 24:03d}", t, 24, 300, 600); return heat(im, 235, 260, 40, 60, t, 1.6)
def weight(t): return view(fr("front", 15 - abs(15 - (t - 30.4) * 9)), t)
def ask(t): return line(t, 23 - (t - 33.2) * 7)                                                   # 뒤로 물러나 첫 장면 자리로(반복 재생)
z = lambda t, a, b, z0, z1, d=.7: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))
def dive(a, b, cx, cy, z1): return lambda t: (180 + (cx - 180) * in_cubic(seg(t, b - .7, b)), 320 + (cy - 320) * in_cubic(seg(t, b - .7, b)), 1 + .05 * seg(t, a, b) + (z1 - 1.05) * in_cubic(seg(t, b - .7, b)))
# ---------------- 글자(고정층) ----------------
NM = ("K2", "에이브럼스", "레오파르트2")
def num(h, x, y, s, t, t0):
    if not (28 < x < 284 and 100 < y < 495): return
    k = pop(t, t0, .3, 14); d = ImageDraw.Draw(h); d.ellipse([x - 9, y - 9 - k, x + 9, y + 9 - k], fill=GOLD[1], outline=INK); px.text(d, (x + 1, y - 6 - k), s, INK, FB11, "mt")
def under(h, t, n, S_, y=None, t0=0):
    for j, s in enumerate(S_):
        if t > t0 + .35 * j: gx, gy = ep.at(t, *A(n)[f"g{j}"]); w = FB11.getlength(s) + 14; px.tag(h, (int(clamp(gx - w / 2, 18, 290 - w)), int(gy + 14 if y is None else y)), s)
def o1(h, t): d = px.sign(h, [34, 104, 326, 188], None); px.text(d, (190, 115), "셋 중 하나만", INK, FB22, "mt"); b = px.big(h, (150, 164), "3", GOLD[1], scale=2); px.text(ImageDraw.Draw(h), (b[2] + 8, 153), "명이 탄다?", INK, FB22)
def o2(h, t): j = min(2, int((t - 2.8) / 1.1)); lines(h, t, 2.8 + 1.1 * j, ("한국", "미국", "독일")[j], NM[j], GOLD[1])
def o3(h, t):
    k = pop(t, 6.2); title(h, 108, 116 + k, "주포", CREAM[1], 1); r = title(h, 94, 146 + k, "120", GOLD[1], 2); title(h, 122, 180 + k, "mm", CREAM[2], 1)
    if t > 7.2: k = pop(t, 7.2); title(h, 252, 116 + k, "엔진", CREAM[1], 1); r = title(h, 246, 146 + k, "1,500", GOLD[1], 2); title(h, 316, 180 + k, "마력", CREAM[2], 1)
    under(h, t, "front000", NM, None, 6.1)
def cnt(h, t, a, n, name, T0, step_=.42):
    k = min(n, max(0, 1 + int((t - T0) / step_))) if t > T0 else 0; r = title(h, 160, 112, name, CREAM[1], 1); r = title(h, 160, 140, str(k), GOLD[1], 3, w=3); title(h, r[2] + 20, 162, "명", CREAM[2], 2)
    for i in range(n if a == "cuta" else 3):
        if t > T0 + step_ * i: x, y = ep.at(t, *A(a)[f"p{i}"]); num(h, x, y - 12, str(i + 1), t, T0 + step_ * i)
def o4(h, t): cnt(h, t, "cuta", 4, "에이브럼스·레오파르트2", 9.4)
def o5(h, t):
    lines(h, t, 11.9, "넷째 자리", "장전수", GOLD[1])
    if t > 12.4: x, y = ep.at(t, *A(fr("load", (t - 11.8) * 8.4))["rd"]); tag(h, (x, y + 4), (214, 226), "손으로 넣는 포탄")
def o6(h, t): cnt(h, t, "cutk", 3, "K2", 15.0, .36)
def o7(h, t):
    lines(h, t, 16.5, "K2는", "자동장전", GOLD[1]); tag(h, ep.at(t, *A(fr("auto", (t - 16.4) * 9.6))["rm"]), (214, 226), "밀대가 밀어 넣음")
def o8(h, t):
    k = int(clamp((t - 19.6) * 30, 1, 55)); title(h, 180, 104, "K2·레오파르트2 포신", CREAM[1], 1); r = title(h, 150, 128, str(k), GOLD[1], 3, w=3); title(h, r[2] + 22, 150, "배", CREAM[2], 2); d = ImageDraw.Draw(h); px.tag(h, (30, 428), "구슬 하나 = 구경 120mm")
    if t > 21.5: x, y = ep.at(t, *A("guns")["k1"]); px.tag(h, (222, int(y) + 34), "약 6.6m")
def o9(h, t):
    k = int(clamp((t - 22.6) * 32, 1, 44)); title(h, 180, 104, "에이브럼스 포신", CREAM[1], 1); r = title(h, 150, 128, str(k), GOLD[1], 3, w=3); title(h, r[2] + 22, 150, "배", CREAM[2], 2); x, y = ep.at(t, *A("guns")["k1"]); px.tag(h, (222, int(y) + 34), "약 6.6m")
    if t > 24.0: x, y = ep.at(t, *A("guns")["a1"]); px.tag(h, (214, int(y) - 46), "약 5.3m")
def o10(h, t):
    lines(h, t, 25.1, "에이브럼스만", "가스터빈", L.RED)
    if t > 25.8: x, y = ep.at(t, *A(fr("rear", (t - 25.0) * 9))["ex"]); tag(h, (x - 14, y), (30, 440), "뒤쪽 배기구")
def o11(h, t):
    k = pop(t, 27.8); title(h, 180, 104 + k, "힘은 똑같이", CREAM[1], 1); r = title(h, 160, 130 + k, "1,500", GOLD[1], 2); title(h, r[2] + 26, 150 + k, "마력", CREAM[2], 1); a = A("eng000")
    if t > 28.2: tag(h, ep.at(t, *a["gt"]), (208, 196), "가스터빈")
    if t > 28.7: tag(h, ep.at(t, *a["dzb"]), (36, 440), "디젤: K2·레오파르트2")
def o12(h, t):
    d = px.sign(h, [24, 104, 336, 196], None); V_ = (("56", "t"), ("66.8", "t"), ("69", "t 미만"))
    for j, (v, u) in enumerate(V_):
        x = 76 + 104 * j; px.text(d, (x, 122), NM[j], INK, FB11, "mt")
        if t > 30.6 + .5 * j: f = seg(t, 30.6 + .5 * j, 31.0 + .5 * j); s = (f"{float(v) * f:.1f}" if "." in v else str(int(int(v) * f))) if f < 1 else v; px.text(d, (x, 143), s, GOLD[0] if j == 0 else E[1], FB22, "mt"); px.text(d, (x, 173), ("약 " if j == 1 else "") + u, INK, FB11, "mt")
    d.line([128, 122, 128, 186], fill=E[2]); d.line([232, 122, 232, 186], fill=E[2])
    if t > 32.0: x, y = ep.at(t, *A("front000")["g0"]); px.tag(h, (int(clamp(x - 30, 18, 200)), int(y) + 14), "가장 가벼움")
def o13(h, t):
    k = pop(t, 33.3); d = px.sign(h, [34, 104 + k, 326, 172 + k], None); px.text(d, (188, 127 + k), "어떤 전차에 탈까?", INK, FB22, "mt")
G0 = lambda t: (180, 372, z(t, 0, 2.8, 1.18, 1.05))
ep.scenes = [(0, hook, lambda t: (180, 372, z(t, 0, 2.8, 1.18, 1.05)), o1), (2.8, heroes, lambda t: (185, 385, 1.0 + .10 * (((t - 2.8) / 1.1) % 1 if t < 5 else min(1, (t - 5) / 1.1))), o2), (6.1, same, lambda t: (180, 365, z(t, 6.1, 9.0, 1.4, 1.10)), o3),
    (9.0, crew4, dive(9.0, 11.8, 215, 340, 2.0), o4), (11.8, load, lambda t: (185, 350, z(t, 11.8, 14.9, 1.35, 1.08)), o5), (14.9, crew3, dive(14.9, 16.4, 235, 330, 2.0), o6), (16.4, auto, lambda t: (190, 340, z(t, 16.4, 19.4, 1.35, 1.08)), o7),
    (19.4, guns, lambda t: (180, 345, z(t, 19.4, 22.4, 1.25, 1.03)), o8), (22.4, guns, lambda t: (180, 345, 1.03 + .03 * in_out(seg(t, 22.4, 25.0))), o9), (25.0, rear, lambda t: (170, 380, z(t, 25.0, 27.7, 1.3, 1.10)), o10),
    (27.7, engines, lambda t: (185, 350, z(t, 27.7, 30.4, 1.25, 1.06)), o11), (30.4, weight, lambda t: (180, 365, z(t, 30.4, 33.2, 1.2, 1.08)), o12), (33.2, ask, lambda t: (180, 372, 1.05 + .13 * in_out(seg(t, 33.2, 36.0))), o13)]
LD = 11.8 + 25 * .72 / 8.4; AU = 16.4 + 25 * .72 / 9.6; ep.shakes = [(1.2, 1), (LD, 2), (AU, 2)]
SFX = [(0, "launch_roar"), (.15, "whoosh_rise"), (1.1, "clank"), (1.6, "pop_low"), (2.3, "clank"), (2.8, "whoosh_soft"), (3.0, "launch_roar"), (3.9, "whoosh_soft"), (4.1, "clank"), (5.0, "whoosh_soft"), (5.2, "launch_roar"), (6.1, "whoosh_soft"), (6.25, "pop_low"), (7.2, "pop_low"), (7.9, "clank"), (8.4, "blip"), (9.0, "whoosh_soft")] + [(9.4 + .42 * i, "blip") for i in range(4)] + [(11.1, "whoosh_rise"), (11.9, "pop_low"), (12.6, "clank"), (13.2, "whoosh_soft"), (LD, "hit_crunch"), (LD + .05, "clank"), (14.9, "whoosh_soft"), (15.0, "blip"), (15.36, "blip"), (15.72, "blip"), (15.8, "whoosh_rise"), (16.5, "pop_low"), (16.9, "zap"), (17.4, "whoosh_soft"), (AU, "hit_crunch"), (AU + .05, "clank"), (18.9, "blip_soft"), (19.4, "whoosh_soft")] + [(19.6 + .18 * i, "tick") for i in range(11)] + [(21.5, "coin_get"), (22.4, "whoosh_soft")] + [(22.6 + .17 * i, "tick") for i in range(8)] + [(24.0, "coin_get"), (25.0, "whoosh_soft"), (25.05, "launch_roar"), (25.8, "blip"), (26.6, "launch_roar"), (27.7, "whoosh_soft"), (27.8, "pop_low"), (28.2, "blip"), (28.7, "blip"), (29.3, "clank"), (29.9, "clank"), (30.4, "whoosh_soft"), (30.6, "tick"), (31.1, "tick"), (31.6, "tick"), (32.0, "coin_get"), (32.7, "clank"), (33.2, "whoosh_soft"), (33.3, "pop_low"), (34.2, "launch_roar"), (35.2, "clank"), (35.6, "blip_soft")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "hangar")
