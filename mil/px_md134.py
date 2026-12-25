"""MD134 K2 자동장전장치 (병기 해부, 픽셀 v3, 31.2초) → out/MD134/MD134.mp4 + contact.png
사용: python mil/px_md134.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_loader.py → out/px3_md134)
흐름: 노을 사격장에서 발사 → 포탑 지붕이 들리며 속이 보임 → 뒤쪽 포탄 칸으로 줌인 → ① 바코드 판독 → ② 2단 벨트가 돌아 가운데로 → ③ 밀대가 약실로 밀어 넣음 → 닫힘
→ 달리면서 장전 → 3명 → 전체 과정 한 번에 → 다시 발사(첫 장면으로 이어짐). 포탑 내부는 단순화한 그림, 발수·시간은 넣지 않는다."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
import px_tank_mat as TK
px.SAFE = True; TK.setup()
D = "out/px3_md134"; ep = Ep("MD134", 31.2, D, colors=40); A = ep.anc
T1, T2, T3_, T4, T5, T6, T7, T8, END = 2.9, 7.8, 14.1, 19.1, 22.1, 24.7, 28.2, 28.2, 31.2
F1, F2 = 1.0, 29.0
@lru_cache(320)
def lay(n):
    """3D 한 장 → RGBA(파일로 저장해 두고 다시 씀)"""
    f = f"{D}/{n}_ly.png"; src = f"{D}/{n}_oid.png"
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(src): return Image.open(f).convert("RGBA")
    im = L.toon3(D, n, bands=(.42, .80), hz=None, grime=.06)[0]; q = f"{f}.{os.getpid()}.png"; im.save(q); os.replace(q, f); return im
@lru_cache(40)
def bg(hz, dr=0): h = max(60, min(560, hz)); return L.ridge(L.ridge(L.sky(h, 3, drift=dr), h, 62, 5, (K[1], K[2], K[3])), h, 30, 11, (K[0], K[1], K[2]), 40, 0)
@lru_cache(320)
def edge(n):
    """땅의 먼 끝 줄: 능선을 여기에 붙인다(사이에 단색 띠가 안 남게)"""
    q = np.asarray(lay(n))[..., 3] > 0; y = np.where(q[40:, 4:-4].mean(1) > .97)[0]; return int(y[0]) + 46 if len(y) else int(A(n)["hz"][1])
def view(n, t, hz=None, dust=26, y0=330, y1=600, wind=-16): im = bg(int(hz or edge(n)), int(t * 5)).copy(); s = lay(n); im.paste(s, (0, 0), s); return L.dust(im, t, dust, 5, y0, y1, wind, (E[2], K[4], CREAM[1]))
fr = lambda n, i, m: f"{n}{int(clamp(i, 0, m)):03d}"
def flash(im, x, y, a):
    """포구 화염·연기"""
    if a < 0 or a > 2.6: return im
    g = out_cubic(min(1, a / .35)); im = L.smoke(im, [(x + 6 + 13 * q * g + 5 * a * q * .4, y - 5 * q * a - 2 * math.sin(q), (9 + 4 * q) * g) for q in range(7)], 5, (K[1], K[2], K[3], K[4]), max(0, .95 - a / 2.5), 11, t=a * 3)
    if a < .45: im = L.light_splash(im, YS > y - 30, x - 40, y + 50, 150, K[4], K[5], .6 * (1 - a / .45)); im = L.fire(im, [(x + 18, y, 38 * g, 17, 8), (x + 44 * g, y + 3, 30 * g, 13, 8), (x + 2, y - 14 * g, 14, 16 * g, 0)], 3, 9, t=a * 9, heat=1 - a / .5)
    if a < .07: px.star(ImageDraw.Draw(im), x + 12, y, 46)
    return L.debris(im, a, 22, x - 20, y + 66, 6, (30, 130), (-165, -15), 220, 1.1, (E[2], E[1], K[4]))
def shoot(t, F):
    a = t - F; i = 0 if a < 0 else int(1 + a * 12); n = fr("fire", i if i <= 11 else 0, 11); im = view(n, t); x, y = A(n)["muz"]; im = flash(im, x + 3, y, a)
    if 0 <= a < 1.6:                                                                                    # 반동에 차체 밑에서 솟는 흙먼지
        g = out_cubic(min(1, a / .5)); im = L.smoke(im, [(60 + q * 34, 404 - 7 * g * (1 + q % 3), (7 + 3 * (q % 3)) * g) for q in range(7)], 8, (E[1], E[2], K[3], K[4]), .75 * (1 - a / 1.6), 9, t=a * 3)
    return im
def hook(t): return shoot(t, F1)
def last(t): return shoot(t, F2)
def lift(t): return view(fr("lift", (t - T1 - .25) * 10, 15), t)
def beam(im, n, t):
    """바코드 판독 빛: 상자 → 라벨, 좌우로 훑는다"""
    a = A(n); x, y = a["scan"]; (x0, y0), (x1, y1) = a["sa"], a["sb"]; u = .5 + .5 * math.sin(t * 17); lx, ly = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; q = np.zeros((H, W), bool); m = Image.new("1", (W, H)); ImageDraw.Draw(m).polygon([(x - 3, y), (x + 3, y), (x1 + 3, y1), (x0 - 3, y0)], fill=1); q = np.asarray(m); im = put(im, L.RED, q & (BT < .34)); d = ImageDraw.Draw(im)
    d.line([x, y, lx, ly], fill=L.RED, width=2); d.line([x0 - 4, y0, x1 + 4, y1], fill=L.RED, width=3); d.line([x0, y0, x1, y1], fill=K[5]); d.ellipse([lx - 3, ly - 3, lx + 3, ly + 3], fill=CREAM[2]); return im
bi = lambda t: fr("belt", (t - T2) * 12, 75)
def belt(t):
    n = bi(t); im = view(n, t, None, 18, 380, 600)
    if t < T2 + 2.95: im = beam(im, n, t)
    else: x, y = A(n)["sel"]; r = 3 * (1 - out_back(seg(t, T2 + 2.95, T2 + 3.4))); px.brackets(ImageDraw.Draw(im), [x - 38 - r * 8, y - 26 - r * 8, x + 40 + r * 8, y + 26 + r * 8], GOLD[1], 9, 0)
    return im
ri = lambda t: fr("ram", (t - T3_) * 12, 59)
def ram(t):
    n = ri(t); im = view(n, t, None, 18, 400, 600); a = t - T3_ - 3.85; x, y = A(n)["wd"]
    if 0 <= a < .5: im = L.sparks(im, x, y, a) if hasattr(L, "sparks") and L.sparks.__code__.co_argcount == 4 else L.debris(im, a, 10, x, y, 4, (30, 90), (-170, -10), 160, .5, (K[4], K[5], CREAM[2]))
    return im
def move(t):
    n = fr("mov", (t - T4) * 12, 35); im = view(n, t * 2, None, 34, 330, 600, -60); x, y = A(n)["back"]
    return L.smoke(im, [(x + 14 - (q * 13 + (t * 60) % 13), y + 40 - q * 3 - 3 * math.sin(t * 5 + q * 1.7), 6 + q * 2.6) for q in range(9)], 7, (E[1], E[2], K[3], K[4]), .8, 10, t=t * 3)
def trio(t): return view(f"trio{int((t - T5) * 12) % 24:03d}", t)
def whole(t): return view(fr("cyc", (t - T6) * 12, 39), t)
z = lambda t, a, b, z0, z1, d=.7: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))
def dive(a, b, cx, cy, z0, z1, d=.6): return lambda t: (180 + (cx - 180) * in_cubic(seg(t, b - d, b)), 320 + (cy - 320) * in_cubic(seg(t, b - d, b)), z0 + .06 * seg(t, a, b - d) + (z1 - z0) * in_cubic(seg(t, b - d, b)))
# ---------------- 글자(고정층) ----------------
def num(h, x, y, s, t, t0):
    k = pop(t, t0, .3, 14); d = ImageDraw.Draw(h); d.ellipse([x - 9, y - 9 - k, x + 9, y + 9 - k], fill=GOLD[1], outline=INK); px.text(d, (x + 1, y - 6 - k), s, INK, FB11, "mt")
def o1(h, t): d = px.sign(h, [40, 104, 320, 190], None); px.text(d, (186, 115), "포탄 넣는 사람이", INK, FB22, "mt"); b = px.big(h, (146, 165), "0", GOLD[1], scale=2); px.text(ImageDraw.Draw(h), (b[2] + 10, 154), "명이라고?", INK, FB22)
def o2(h, t):
    if t < 5.4: lines(h, t, T1 + .1, "포탑 지붕을 열면", "속은 기계", GOLD[1])
    else: lines(h, t, 5.5, "포탄이 있는 곳", "맨 뒤 칸", GOLD[1])
    if t > 5.8 and t < T2 - .5: x, y = ep.at(t, *A("lift015")["mg"]); tag(h, (x, y), (30, 214), "포탄 칸")
def steps(h, t, i, t0, large):
    k = pop(t, t0); r = title(h, 180, 104 + k, f"{i} / 3", CREAM[1], 1); return title(h, 180, 132 + k, large, GOLD[1], 2)
def o3(h, t):
    n = bi(t)
    if t < 10.8: steps(h, t, 1, T2 + .1, "바코드 읽기"); t > 8.4 and tag(h, ep.at(t, *A(n)["scan"]), (214, 204), "바코드 판독기")
    else:
        steps(h, t, 2, 10.9, "벨트로 옮기기")
        if t > 11.3: x, y = ep.at(t, *A(n)["sel"]); tag(h, (x, y - 22), (214, 204), "고른 포탄")
def o4(h, t):
    n = ri(t); a = A(n)
    if t < 16.9: steps(h, t, 3, T3_ + .1, "밀어 넣기"); t > 14.5 and tag(h, ep.at(t, *a["rm"]), (40, 204), "밀대"); t > 15.2 and tag(h, ep.at(t, *a["br"]), (214, 204), "포 뒤쪽 속")
    else: lines(h, t, 17.0, "포 뒤가 닫히면", "장전 끝", GOLD[1])
def o5(h, t): lines(h, t, T4 + .1, "덜컹대며 달려도", "장전 계속", GOLD[1])
def o6(h, t):
    k = min(3, max(1, 1 + int((t - T5 - .3) / .35))); title(h, 160, 104, "K2 승무원 자리", CREAM[1], 1); r = title(h, 164, 130, str(k), GOLD[1], 3, w=3); title(h, r[2] + 20, 152, "명", CREAM[2], 2); a = A(f"trio{int((t - T5) * 12) % 24:03d}")
    for i in range(3):
        if t > T5 + .3 + .35 * i: x, y = ep.at(t, *a[f"p{i}"]); num(h, x, y - 8, str(i + 1), t, T5 + .3 + .35 * i)
CY = ((T6 + .1, "찾기"), (T6 + 1.2, "옮기기"), (T6 + 2.1, "넣기"))
def o7(h, t):
    title(h, 180, 106, "모두 기계가", CREAM[1], 1); k = sum(t > q for q, _ in CY)
    for j, (a, w) in enumerate(CY):
        if t > a: title(h, (80, 180, 280)[j], 144 + pop(t, a), w, GOLD[1] if j == k - 1 else CREAM[1], 1)
    for j in range(1, k): title(h, (130, 230)[j - 1], 144, "→", CREAM[1], 1)
def o8(h, t): d = px.sign(h, [40, 104, 320, 172], None); px.text(d, (186, 127), "다음 포탄은?", INK, FB22, "mt")
ep.scenes = [(0, hook, lambda t: (190, 340, z(t, 0, T1, 1.14, 1.06)), o1), (T1, lift, dive(T1, T2, 105, 330, 1.02, 2.3), o2), (T2, belt, lambda t: (165, 330, z(t, T2, T3_, 1.4, 1.10)), o3), (T3_, ram, lambda t: (180, 300, z(t, T3_, T4, 1.3, 1.10)), o4),
    (T4, move, lambda t: (180, 340, z(t, T4, T5, 1.25, 1.06)), o5), (T5, trio, lambda t: (180, 340, z(t, T5, T6, 1.25, 1.06)), o6), (T6, whole, lambda t: (180, 330, z(t, T6, T7, 1.25, 1.10)), o7), (T7, last, lambda t: (190, 340, 1.0 + .14 * in_out(seg(t, T7, END))), o8)]
CL = T3_ + 3.85; ep.shakes = [(F1, 3), (CL, 2), (F2, 3)]
SFX = [(0, "launch_roar"), (.25, "clank"), (.6, "lock_beep"), (F1, "boom"), (F1 + .02, "hit_crunch"), (1.7, "clank"), (2.3, "whoosh_soft"), (T1, "whoosh_rise"), (3.2, "clank"), (4.0, "whoosh_soft"), (4.7, "clank"), (5.5, "pop_low"), (5.9, "blip"), (6.6, "clank"), (7.2, "whoosh_rise")] \
    + [(T2 + .75 * i + d, s) for i in range(4) for d, s in ((0.08, "zap"), (.42, "clank"))] + [(10.85, "coin_get"), (11.3, "clank"), (11.8, "tick"), (12.1, "clank"), (12.5, "tick"), (12.9, "clank"), (13.4, "pop_low"), (13.8, "whoosh_rise"), (14.2, "pop_low"), (14.6, "whoosh_soft"), (15.2, "blip"), (15.7, "clank"), (16.3, "clank"), (16.75, "hit_crunch"), (17.2, "whoosh_soft"), (CL, "hit_crunch"), (CL + .03, "clank"), (18.5, "lock_beep"),
       (T4, "launch_roar"), (19.4, "clank"), (20.2, "clank"), (20.9, "hit_crunch"), (21.5, "clank"), (T5, "whoosh_soft"), (22.4, "blip"), (22.75, "blip"), (23.1, "coin_get"), (24.0, "clank"), (T6 + .1, "zap"), (25.3, "clank"), (T6 + 1.2, "clank"), (26.4, "whoosh_soft"), (T6 + 2.1, "hit_crunch"), (27.4, "clank"), (28.2, "whoosh_soft"), (28.5, "lock_beep"), (F2, "boom"), (F2 + .02, "hit_crunch"), (29.8, "clank"), (30.3, "tick"), (30.6, "tick"), (30.9, "blip_soft")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "march")
