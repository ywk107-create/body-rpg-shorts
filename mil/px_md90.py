"""MD90 전차포탄 3종 (비교·랭킹, 픽셀 v3 재제작, 36초) → out/MD90/MD90.mp4 + contact.png
사용: python mil/px_md90.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_rounds.py → out/MD90/px3)
흐름: 노을 사격장의 K2 발사 → 창고 선반의 포탄 3발 → ① 받침이 벗겨지고 막대만 날아가 명중 → ② 폭약이 고깔을 눌러 금속 줄기 → ③ 납작하게 붙어 터져 안쪽 조각이 떨어짐
→ 철판 3장 비교 → 무엇을 쏘느냐(장갑·여러 표적·벙커) → 다시 K2(반복).
사실은 대본 verified 그대로. 모두 개략 그림, 관통력 수치·순위·대응 장갑 없음."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
import px_rnd_mat as RM
px.SAFE = True; RM.setup()
D = "out/MD90/px3"; ep = Ep("MD90", 36.0, D, colors=40); A = ep.anc
TR, TS, TA, TH_, TQ, TT, TU, TK_ = 3.0, 6.2, 8.9, 12.2, 16.4, 20.6, 24.0, 30.2
@lru_cache(300)
def lay(n):
    f = f"{D}/{n}_ly.png"; src = f"{D}/{n}_oid.png"
    if os.path.exists(f) and os.path.getmtime(f) > max(os.path.getmtime(src), os.path.getmtime(RM.__file__)): return Image.open(f).convert("RGBA")
    im, cls, _ = L.toon3(D, n, bands=(.42, .80), hz=None, grime=.05); a = np.array(im); m = (cls == "acut") & (a[..., 3] > 0) & ~(a[..., :3] == INK).all(-1); rgb = Image.fromarray(a[..., :3]); rgb = L.hatch(rgb, m, RM.RM["acut"][1][0], 1, 7); a[..., :3] = np.asarray(rgb); im = Image.fromarray(a); q = f"{f}.{os.getpid()}.png"; im.save(q)
    try: os.replace(q, f)
    except PermissionError: os.remove(q)
    return im
@lru_cache(90)
def bg(hz, dr): h = max(20, min(600, hz)); return L.ridge(L.ridge(L.sky(h, 3, drift=dr), h, 62, 5, (K[1], K[2], K[3])), h, 26, 11, (K[1], K[1], K[2]), 40, 0)
def view(n, t, dust=26):
    im = bg(int(A(n)["hz"][1]), int(t * 10)).copy(); s = lay(n); im.paste(s, (0, 0), s); return L.dust(im, t * 1.4, dust, 5, 250, 600, -26, (E[2], K[4], CREAM[1]))
F = lambda n, t, t0, m, f=12: f"{n}{min(m - 1, max(0, int((t - t0) * f + 1e-6))):03d}"
def blast(im, x, y, a, r=60, life=1.5, n=20, k=1.0):
    """터지는 순간: 섬광 별 → 불덩이 → 연기·파편"""
    if a < 0 or a > life: return im
    g = out_cubic(min(1, a / .28)); im = L.smoke(im, [(x + math.cos(q * 1.3) * r * .62 * g, y + math.sin(q * 1.3) * r * .50 * g - 16 * a * (1 + q % 3 * .4), r * (.30 + .22 * g) * k) for q in range(8)], 5, (K[1], K[2], K[3], CREAM[1]), max(0, .92 - a / life), 11, t=a * 4)
    if a < .55: im = L.light_splash(im, YS > 0, x, y, int(r * 1.9), K[4], K[5], .7 * (1 - a / .55)); im = L.fire(im, [(x, y, r * (.35 + .65 * g) * k, r * (.32 + .55 * g) * k, 0)], 3, 10, t=a * 6, heat=1 - a / .55)
    if a < .09: px.star(ImageDraw.Draw(im), x, y, int(r * .9))
    return L.debris(im, a, n, x, y, 6, (50, 190), (-180, 0), 210, 1.1, (INK, K[4], S[1], E[2]))
# ---------------- 장면 ----------------
FO = .25
def gunfire(im, x, y, a):
    if a < 0 or a > 2.6: return im
    g = out_cubic(min(1, a / .35)); im = L.smoke(im, [(x + 6 + 11 * q * g + 5 * a * q * .4, y + 2 - 3 * q * a + 2 * math.sin(q), (8 + 3.6 * q) * g) for q in range(8)], 5, (K[1], K[2], K[3], CREAM[1]), max(0, .95 - a / 2.4), 11, t=a * 4)
    if a < .45: im = L.light_splash(im, YS > 0, x, y + 20, 120, K[4], K[5], .6 * (1 - a / .45)); im = L.fire(im, [(x + 18, y + 2, 34 * g, 15, 6), (x + 44 * g, y + 5, 26 * g, 11, 6)], 3, 9, t=a * 9, heat=1 - a / .5); a < .07 and px.star(ImageDraw.Draw(im), x + 10, y, 40)
    return im
def k2(t, t0, fire=True):
    u = t - t0; n = F("k2f", t, t0, 24) if fire else "k2f023"; im = view(n, t); x, y = A(n)["muz"]
    if fire:
        im = gunfire(im, x, y, u - FO); a = u - FO
        if 0 < a < 1.3: g = out_cubic(min(1, a / .5)); gx, gy = A(n)["gun"]; im = L.smoke(im, [(x - 60 + q * 22 + 8 * g, 392 - 5 * math.sin(q * 2) - 8 * a, (5 + q % 3 * 3) * g) for q in range(7)], 9, (E[1], E[2], K[3], K[4]), max(0, .85 - a / 1.4), 11, t=a * 3)
    return im
def k2a(t): return k2(t, 0)
def k2b(t): return k2(t, TK_ + .35) if t >= TK_ + .35 else k2(t, TK_, False)
@lru_cache(1)
def shed():
    s = lay("rack"); im = Image.new("RGB", (W, H), INK); im.paste(s, (0, 0), s); a = np.array(im); m = (a.sum(-1) > 430) & (YS > 100) & (YS < 222); a[m] = L.steps(np.clip((YS - 120) / 100 + (XS - 180) / 900, 0, 1), (K[2], K[3], K[4]), .6)[m]; return Image.fromarray(a)      # 창밖 노을(제목이 묻히지 않게 어둡게)
def rack(t):
    im = shed().copy(); u = t - TR                                       # 창고
    im = L.dust(im, t, 34, 9, 130, 560, -12, (K[4], K[5], CREAM[2])); x = -80 + 520 * ((u / 3.2) % 1); return put(im, CREAM[2], (np.abs(XS - x + (YS - 320) * .35) < 7) & (YS > 225) & (YS < 412) & (BT > .72))
def sab(t):
    n = F("sab", t, TS, 36); u = t - TS; hz = 318; im = bg(hz, int(t * 10)).copy(); a = np.array(im); sh = (XS + t * 620) ; q = L.fbm(sh / 90, YS / 5, 21, 3); g = YS > hz; a[g] = L.steps(np.clip((q - .32) * 1.6, 0, 1), (E[0], O[0], O[1], O[2]), .5)[g]; im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for i in range(26): y = 96 + (i * 53) % 440; x = (i * 97 - t * (900 + i % 5 * 160)) % 520 - 80; l = 26 + i % 4 * 16; d.line([x, y, x + l, y], fill=(K[3], K[4], CREAM[1])[i % 3], width=1 + (i % 6 == 0))
    s = lay(n); im.paste(s, (0, int(2 * math.sin(t * 9))), s); return im
def ap(t):
    n = F("ap", t, TA, 40); im = view(n, t); x, y = A(n)["hit"]; k = next(i for i in range(40) if A(f"ap{i:03d}")["tip"][0] >= x - 2); a = t - TA - k / 12
    if 0 <= a < .9: im = L.light_splash(im, YS > 0, x, y, 120, K[4], K[5], .7 * max(0, 1 - a / .6)); im = L.streaks(im, x - 4, y, 180, 62, 26, 4 + 60 * a, 16 + 110 * a, 3 + int(a * 12)) if a < .7 else im; a < .08 and px.star(ImageDraw.Draw(im), x, y, 34)
    return im
def heat(t):
    n = F("heat", t, TH_, 48); im = view(n, t); u = t - TH_; c = A(n)["c"]; x, y = c; b = u - .62
    if 0 <= b < .95: bx = max(A(n)["bk"][0], x - 34); q = out_cubic(min(1, b / .3)); im = L.fire(im, [(bx - 6, y, (14 + 16 * q), 20 + 20 * q, 0), (bx + 8, y, 20 * q, 26 * q, 0)], 3, 9, t=b * 8, heat=1 - .35 * b) if b < .8 else im
    im = blast(im, x - 6, y, u - 1.38, 74, 1.7, 26); hx, hy = A(n)["hit"]; jx = A(n)["tip"][0]; j = u - 1.18
    if u > 1.18 and u < 3.2 and jx > hx - 4: im = L.streaks(im, hx - 2, hy, 180, 55, 9, 3, 26, int(t * 12)); im = L.light_splash(im, YS > 0, jx, hy, 46, K[4], K[5], .55)
    return im
def hesh(t):
    n = F("hesh", t, TQ, 48); im = view(n, t); u = t - TQ; x, y = A(n)["hit"]; im = blast(im, x - 24, y, u - 1.5, 88, 1.6, 26); w = u - 1.62
    if 0 < w < .5:                                                                                 # 철판 속을 지나는 충격파
        d = ImageDraw.Draw(im); x1 = A(n)["inn"][0]
        for q in range(3): f = w / .4 - q * .16; X = x + 4 + (x1 - x - 6) * f; 0 < f < 1 and [d.arc([X - 40 + o, y - 70, X + o, y + 70], -62, 62, fill=c, width=2) for o, c in ((-3, INK), (3, INK), (0, CREAM[2]))]
    return im
def trio(t): return view("trio", t)
def use(t): return view("use", t)
# ---------------- 글자(고정층) ----------------
def card(h, t, t0, a, b, w=292): k = pop(t, t0); d = px.sign(h, [180 - w // 2, 104 + k, 180 + w // 2, 188 + k], None); px.text(d, (188, 115 + k), a, INK, FB22, "mt"); px.text(d, (180, 151 + k), b, GOLD[0], FB22, "mt")
def o1(h, t): card(h, t, .05, "전차포탄, 왜 여러 가지?", "대표 3종")
def o2(h, t):
    lines(h, t, TR + .1, "장갑을 다루는 방식이", "셋 다 다르다", GOLD[1], 104); a = A("rack")
    for i, s in enumerate(("1. 철갑탄", "2. 성형작약탄", "3. 점착유탄")):
        t0 = TR + .7 + i * .55
        if t > t0: x, y = ep.at(t, *a["abc"[i] + "l"]); px.tag(h, (int(x) - 38, int(y) - 9 + pop(t, t0)), s)
def o3(h, t):
    lines(h, t, TS + .1, "1. 철갑탄", "폭약 없음", GOLD[1], 104); a = A(F("sab", t, TS, 36))
    if t > TS + .6: tag(h, ep.at(t, *a["rod"]), (30, 446), "가는 금속 막대")
    if TS + .8 < t < TS + 1.65: tag(h, ep.at(t, *a["sb"]), (206, 216), "떨어지는 받침")
def o4(h, t): lines(h, t, TA + .1, "힘의 원천은", "빠르기", GOLD[1], 104)
def o5(h, t):
    late = t > TH_ + 2.1; lines(h, t, TH_ + (2.1 if late else .1), "포탄 속도와 상관없이" if late else "2. 성형작약탄", "폭약의 힘" if late else "금속 줄기", GOLD[1], 104); a = A(F("heat", t, TH_, 48)); u = t - TH_
    if .15 < u < 1.2: tag(h, ep.at(t, *a["cone"]), (30, 426), "금속 고깔")
    if 1.9 < u: tag(h, ep.at(t, a["hit"][0] - 56, a["hit"][1] + 4), (30, 426), "금속 줄기")
def o6(h, t):
    lines(h, t, TQ + .1, "3. 점착유탄", "붙어서 터진다", GOLD[1], 104); a = A(F("hesh", t, TQ, 48)); u = t - TQ
    if .5 < u < 1.5: tag(h, ep.at(t, *a["hit"]), (30, 426), "납작하게 퍼진 폭약")
    if u > 2.5: tag(h, ep.at(t, a["sc"][0] + 8, a["sc"][1] + 34), (196, 440), "떨어진 안쪽 조각")
def o7(h, t):
    a = A("trio"); k = pop(t, TT + .1); title(h, 180, 106 + k, "같은 철판, 다른 자국", CREAM[1], 1)
    for i, s in enumerate(("때린다", "밀고 든다", "떼어낸다")):
        t0 = TT + .35 + i * .6
        if t > t0: x, y = ep.at(t, *a["abc"[i] + "l"]); title(h, (70, 78, 70)[i], int(y) - 34 + pop(t, t0), s, (GOLD[1], K[4], CREAM[2])[i], 1, w=2)
def o8(h, t):
    lines(h, t, TU + .1, "진짜 차이는", "무엇을 쏘느냐", GOLD[1], 104); a = A("use")
    for i, (k, q, s) in enumerate((("a", (30, 198), "장갑 → 철갑탄"), ("b", (24, 364), "여러 표적 → 다목적탄"), ("c", (150, 444), "건물·벙커 → 점착유탄"))):
        if t > TU + 1.0 + i * 1.4: tag(h, ep.at(t, a[k][0] - (30 if k == "a" else 0), a[k][1]), (q[0], q[1] + pop(t, TU + 1.0 + i * 1.4)), s)
def o9(h, t):
    if t < 33.4:
        k = pop(t, TK_ + .1); title(h, 180, 104 + k, "우리 K2 전차 120mm 활강포", CREAM[1], 1); title(h, 180, 134 + k, "철갑탄·다목적탄", GOLD[1], 2, w=1)
        if t > TK_ + .9: px.tag(h, (28, 420 + pop(t, TK_ + .9)), "K279 날개안정분리철갑탄")
        if t > TK_ + 1.5: px.tag(h, (28, 444 + pop(t, TK_ + 1.5)), "다목적 성형작약탄")
    else: card(h, t, 33.4, "셋 중 가장", "의외였던 포탄은?")
z = lambda t, a, b, z0, z1, d=.7: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))
JT = (FO, TH_ + 1.38, TQ + 1.5, TK_ + .35 + FO)                                                          # 흔들림: 카메라를 밀어서(화면 끝에 반대쪽 색이 넘어오지 않게)
def jit(t):
    k = next((int((t - q) * 30 + 1e-6) for q in JT if 0 <= t - q < .12), 9); return ((4, -3), (-3, 3), (2, -2), (-1, 1), (0, 0))[min(k, 4)]
def SC(a, b, z0, z1, x=180, y=345):
    def cam(t): dx, dy = jit(t); q = max(1.045, z(t, a, b, z0, z1)); hx, hy = W / q / 2, H / q / 2; return clamp(x, hx + 4, W - hx - 4) + dx, clamp(y, hy + 3, H - hy - 3) + dy, q
    return cam
ep.scenes = [(0, k2a, SC(0, TR, 1.15, 1.12, 210), o1), (TR, rack, SC(TR, TS, 1.22, 1.06, 170, 330), o2), (TS, sab, SC(TS, TA, 1.0, 1.10, 180, 330), o3), (TA, ap, SC(TA, TH_, 1.0, 1.12, 200, 318), o4), (TH_, heat, SC(TH_, TQ, 1.12, 1.10, 170, 318), o5), (TQ, hesh, SC(TQ, TT, 1.0, 1.10, 190, 318), o6), (TT, trio, SC(TT, TU, 1.25, 1.10, 185, 330), o7), (TU, use, SC(TU, TK_, 1.12, 1.10, 175, 320), o8), (TK_, k2b, SC(TK_, 36.0, 1.12, 1.15, 210), o9)]
HA = TA + .5; ep.shakes = []
SFX = [(0, "launch_roar"), (.05, "pop_low"), (FO, "boom"), (FO + .02, "hit_crunch"), (1.2, "clank"), (2.0, "tick"), (TR, "whoosh_soft"), (TR + .1, "pop_low"), (TR + .7, "clank"), (TR + 1.25, "clank"), (TR + 1.8, "clank"), (TR + 2.6, "tick"), (TS, "whoosh_rise"), (TS + .1, "pop_low"), (TS + .35, "clank"), (TS + .8, "blip"), (TS + 1.9, "whoosh_soft"), (TA, "whoosh_rise"), (HA, "hit_crunch"), (HA + .05, "clank"), (TA + 1.4, "buzz_down"), (TA + 2.3, "clank"), (TA + 2.8, "tick"),
       (TH_, "whoosh_soft"), (TH_ + .1, "pop_low"), (TH_ + .6, "zap"), (TH_ + 1.0, "whoosh_rise"), (TH_ + 1.38, "boom"), (TH_ + 1.9, "blip"), (TH_ + 2.1, "coin_get"), (TH_ + 2.6, "buzz_down"), (TH_ + 3.4, "clank"), (TQ, "whoosh_soft"), (TQ + .1, "pop_low"), (TQ + .42, "pop_low"), (TQ + .9, "tick"), (TQ + 1.5, "boom"), (TQ + 1.55, "hit_crunch"), (TQ + 2.2, "clank"), (TQ + 2.5, "blip"), (TQ + 3.2, "clank"), (TT, "whoosh_soft"), (TT + .35, "hit_crunch"), (TT + .95, "zap"), (TT + 1.55, "clank"), (TT + 2.6, "tick"),
       (TU, "whoosh_soft"), (TU + .1, "pop_low"), (TU + 1.0, "blip"), (TU + 2.4, "blip"), (TU + 3.8, "blip"), (TU + 4.8, "tick"), (TU + 5.5, "tick"), (TK_, "whoosh_soft"), (TK_ + .1, "launch_roar"), (TK_ + .35 + FO, "boom"), (TK_ + .37 + FO, "hit_crunch"), (TK_ + 1.5, "blip"), (TK_ + 2.3, "clank"), (33.4, "coin_get"), (34.4, "tick"), (35.2, "whoosh_rise")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "hangar")
