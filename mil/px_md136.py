"""MD136 풍선 전차 (원리 과학, 픽셀 v3, 36초) → out/MD136/MD136.mp4 + contact.png
사용: python mil/px_md136.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_balloon.py → out/MD136/px3)
흐름: 새벽 들판의 전차를 병사들이 번쩍 듦 → 저울(쇠 전차 쿵, 풍선 휙) → 천에 바람이 들어가 전차가 됨 → 하늘에서 찍은 사진, 뒤가 깨끗해서 들킴
→ 불도저로 가짜 궤도 자국 → 사진의 빨간 동그라미가 사라짐 → 스피커 소리 → 먼 보초가 돌아봄 → 강가 가짜 행렬 → 요즘 풍선은 열·레이더까지 → 첫 들판(반복)
사실은 대본 verified 그대로. 그림은 모두 개략, 부대 표시·속인 병력 수·탐지 거리 없음."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
import px_bal_mat as BM
px.SAFE = True; BM.setup()
D = "out/MD136/px3"; ep = Ep("MD136", 36.0, D, colors=40); A = ep.anc
T5B, T6B = 18.6, 22.6
FAR_ = ("mead", "mead2", "dirt", "dirt2", "grass", "hay", "rock")                                           # 투명도 254 = 땅·나무(안개가 덮는 곳), 255 = 가까운 물체
@lru_cache(300)
def lay(n):
    f = f"{D}/{n}_ly.png"; src = f"{D}/{n}_oid.png"
    if os.path.exists(f) and os.path.getmtime(f) > max(os.path.getmtime(src), os.path.getmtime(BM.__file__)): return Image.open(f).convert("RGBA")
    im, cls, _ = L.toon3(D, n, bands=(.42, .80), hz=None, grime=.05); a = np.array(im); a[..., 3] = np.where((a[..., 3] > 0) & np.isin(cls, FAR_), 254, a[..., 3]); im = Image.fromarray(a); q = f"{f}.{os.getpid()}.png"; im.save(q)
    try: os.replace(q, f)
    except PermissionError: os.remove(q)
    return im
@lru_cache(8)
def back(hz): h = max(20, min(600, hz)); return L.ridge(L.ridge(L.sky(h, 3), h, 62, 5, (K[1], K[2], K[3])), h, 26, 11, (K[1], K[1], K[2]), 40, 0)
@lru_cache(90)
def bg(hz, dr): h = max(20, min(600, hz)); return L.ridge(L.ridge(L.sky(h, 3, drift=dr), h, 62, 5, (K[1], K[2], K[3])), h, 26, 11, (K[1], K[1], K[2]), 40, 0)
def mist(im, hz, t, k=1.0, s_=None, h=46, cols=(K[2], K[3], (176, 136, 108))):
    """새벽 안개: 지평선에 낮게 깔린 띠. 결이 옆으로 천천히 흐른다(번짐 없이 디더)"""
    y0, y1 = int(max(0, hz - h * .7)), int(min(H, hz + h)); s = slice(y0, y1); X, Y = XS[s], YS[s]; v = L.fbm((X + t * 9) / 70, Y / 9, 41, 3) * .75 + L.fbm((X - t * 5) / 32, Y / 6, 47, 2) * .35
    e = np.clip(1 - np.abs((Y - hz - h * .12) / (h * .78)), 0, 1); d = np.clip((v - .30) * 1.7, 0, 1) * e * k; m = d > BT[s] * .85 + .12; m = m & (np.asarray(s_)[s][..., 3] < 255) if s_ is not None else m; a = np.array(im); a[s][m] = L.steps(np.clip(v * 1.15 - .12, 0, 1), cols, .5, BT[s])[m]; return Image.fromarray(a)
def view(n, t, fog=.0, dust=26):
    hz = int(A(n)["hz"][1]); im = bg(hz, int(t * 10)).copy(); s = lay(n); im.paste(s, (0, 0), s); im = mist(im, hz, t, fog, s) if fog else im; return L.dust(im, t * 1.4, dust, 5, 250, 600, -26, (E[2], K[4], CREAM[1]))
F = lambda n, t, t0, m, loop=False, f=12: f"{n}{(int((t - t0) * f + 1e-6) % m if loop else min(m - 1, int((t - t0) * f + 1e-6))):03d}"
def lift(t):
    im = view(F("lift", t, 0, 48), t, .8); u = t - 1.3
    if 0 < u < 1.2: x, y = A("lift015")["bot"]; im = L.debris(im, u, 14, x - 30, y + 10, 4, (18, 60), (-170, -10), 120, 1.0, (O[1], O[2], E[2]))
    return im
def scl(t):
    im = view(F("scl", t, 4.0, 48), t, .7); u = t - 4.74
    if 0 < u < 1.3: x, y = A("scl012")["pl"]; g = out_cubic(min(1, u / .6)); im = L.smoke(im, [(x + s * (18 + 42 * g + q * 9), y + 6 - q * 3 * g, (9 - q * 1.2) * (.5 + .5 * g)) for s in (-1, 1) for q in range(5)], 7, (E[1], E[2], K[3], K[4]), max(0, .95 - u / 1.35), 10, t=t * 3); im = L.debris(im, u, 22, x, y, 6, (40, 130), (-165, -15), 210, 1.1, (E[2], E[1], O[1]))
    return im
def puff(im, x, y, t, n=7, k=1.0): return L.smoke(im, [(x + 5 * math.sin(q * 2.1 + t * 5) + q * 3, y - ((t * 34 + q * 9) % 54) * k, 3 + ((t * 34 + q * 9) % 54) * .10) for q in range(n)], 5, (K[1], K[2], S[1], CREAM[1]), .55, 9, t=t * 3)
def inf(t): n = F("inf", t, 8.0, 48); x, y = A(n)["gg"]; return puff(view(n, t, .6), x + 6, y - 12, t)
PH = ((22, 24, 26), (52, 52, 48), (88, 84, 74), (128, 120, 102), (170, 158, 132), (212, 198, 166), (242, 232, 204))
@lru_cache(4)
def photo(n):
    """항공 사진: 흑갈색 7단계 인화지"""
    im = Image.new("RGB", (W, H), O[1]); s = lay(n); im.paste(s, (0, 0), s); a = np.asarray(im).astype(np.float32) @ np.array([.30, .59, .11], np.float32) / 255; return Image.fromarray(L.steps(np.clip((a - .10) * 1.55 + (L.fbm(XS / 2.2, YS / 2.2, 77, 2) - .5) * .10, 0, 1), PH, .45))
def plane(im, t, t0):
    """정찰기 그림자가 들판을 가로지른다"""
    u = t - t0; x, y = -70 + 128 * u, 566 - 100 * u; an = math.radians(-38); c, s = math.cos(an), math.sin(an); m = Image.new("1", (W, H)); d = ImageDraw.Draw(m); R2 = lambda P: [(x + (a * c - b * s) * 1.25, y + (a * s + b * c) * 1.25) for a, b in P]
    d.polygon(R2([(38, 0), (33, -5), (-30, -4), (-36, 0), (-30, 4), (33, 5)]), fill=1); d.polygon(R2([(16, -4), (7, -50), (-2, -50), (-3, 0), (-2, 50), (7, 50), (16, 4)]), fill=1); d.polygon(R2([(-26, 0), (-31, -17), (-37, -17), (-37, 17), (-31, 17)]), fill=1); [d.polygon(R2([(26, q - 3), (26, q + 3), (4, q + 4), (4, q - 4)]), fill=1) for q in (-19, 19)]; k = np.asarray(m) & (BT < .72); return put(im, PH[0], k)
def ring(im, x, y, r, t, c=L.RED, w=3):
    d = ImageDraw.Draw(im); n = 48
    for i in range(n):
        a = 2 * math.pi * i / n + t * .9
        if i % 6 < 5: b = a + 2 * math.pi / n; d.line([x + r * math.cos(a), y + r * math.sin(a), x + r * math.cos(b), y + r * math.sin(b)], fill=INK, width=w + 2)
    for i in range(n):
        a = 2 * math.pi * i / n + t * .9
        if i % 6 < 5: b = a + 2 * math.pi / n; d.line([x + r * math.cos(a), y + r * math.sin(a), x + r * math.cos(b), y + r * math.sin(b)], fill=c, width=w)
def air(n, t, t0, seen):
    im = photo(n).copy(); u = t - t0; im = plane(im, t, t0 - .2) if seen else plane(im, t + .6, t0)
    for j, k in enumerate(("b0", "b1")):
        (x, y), c = A("airA")[k], A("airA")["t" + k[1]]; x, y = c[0] + (x - c[0]) * .66, c[1] + (y - c[1]) * .66; q = seg(u, .7 + j * .3, 1.1 + j * .3) if seen else 1 - seg(u, .75 + j * .28, 1.05 + j * .28)
        if q > .02: r = (28 + 40 * (1 - out_cubic(q)) + 1.5 * math.sin(t * 6)) if seen else 28 * q; ring(im, x, y, r, t)
    if u < .14: im = put(im, CREAM[2], BT > u / .14)                                                 # 찰칵
    return im
def airA(t): return air("airA", t, 12.0, True)
def airB(t): return air("airB", t, T5B, False)
def doz(t):
    n = F("doz", t, 16.0, 36); a = A(n); im = view(n, t, .5, 18); im = puff(im, *a["ex"], t, 7); x, y = a["bk"]; return L.dust(im, t * 2.2, 30, 9, int(y) - 40, int(y) + 40, 40, (E[2], K[3], K[4]))
def waves(im, x, y, t, a0, a1, r0=16, gap=26, n=6, sp=70, rmax=170, k=1.0):
    """퍼지는 소리 고리: 가까울수록 굵고 밝다(3톤)"""
    d = ImageDraw.Draw(im)
    for i in range(n):
        r = r0 + (t * sp + i * gap) % (gap * n); q = 1 - (r - r0) / rmax
        if q <= .06: continue
        c = CREAM[2] if q > .62 else K[5] if q > .34 else K[4]; w = 4 if q > .62 else 3 if q > .34 else 2; b = [x - r, y - r * k, x + r, y + r * k]; d.arc([b[0] - 1, b[1] + 1, b[2] + 1, b[3] + 1], a0, a1, fill=INK, width=w + 2); d.arc(b, a0, a1, fill=c, width=w)
    return im
def spk(t): n = F("spk", t, 20.5, 12, True); im = view(n, t, .7); x, y = A(n)["h"]; return waves(im, x + 14, y, t, 128, 232)
def ear(t):
    n = F("ear", t, T6B, 24); hz = int(A(n)["hz"][1]); im = bg(hz, int(t * 10)).copy(); im = waves(im, 372, hz + 8, t, 150, 246, 10, 30, 7, 80, 150); s = lay(n); im.paste(s, (0, 0), s); im = mist(im, hz + 4, t, .55, s); return L.dust(im, t * 1.4, 26, 5, 250, 600, -26, (E[2], K[4], CREAM[1]))
WT = ((26, 50, 72), (40, 76, 100), (64, 110, 130), (112, 154, 158), (232, 204, 156))
def riv(t):
    n = F("riv", t, 24.5, 48); hz = int(A(n)["hz"][1]); im = bg(hz, int(t * 10)).copy(); q = lay(n); im.paste(q, (0, 0), q); a = np.array(im); r = np.array(L.RAMP["wat"], np.uint8); m = np.zeros((H, W), bool)
    for c in r: m |= (a == c).all(-1)
    m[:200] = False; z = np.clip(YS - 40, 30, None) / 260; X, Y = (XS - 180) / z, YS / z; v = L.fbm((X + t * 10) / 26, (Y + t * 3) / 5.5, 61, 3) * .7 + L.fbm((X - t * 14) / 11, Y / 3, 67, 2) * .45; dk = (a == r[0]).all(-1) & m; v = np.where(dk, v - .22, v); a[m] = L.steps(np.clip((v - .33) * 1.45, 0, 1) ** 1.25, WT, .35)[m]; im = Image.fromarray(a)
    for j in range(3): x, y = A(n)[f"bo{j}"]; im = L.foam(im, [(x + s * (4 + q * 5), y + 4 + q * 5, 3.6 - q * .5) for s in (-1, 1) for q in range(4)], t, 5, dens=.8, cols=(WT[2], WT[3], CREAM[1], CREAM[2])) if m[int(clamp(y + 6, 0, H - 1)), int(clamp(x, 0, W - 1))] else im
    if t > 25.5:                                                                                    # 망원경이 보는 방향: 가짜 행렬
        p, e = A(n)["ob"], A(n)["dm"]; u = out_cubic(seg(t, 25.5, 26.1)); [px.dotted(ImageDraw.Draw(im), [(q + p[0] + (e[0] - p[0]) * i / 40, p[1] + 6 + (e[1] - p[1] - 6) * i / 40) for i in range(41)], u, c, 6, 4, -t * 22) for q, c in ((2, INK), (0, L.RED), (1, (240, 96, 60)))]
    return L.dust(im, t * 1.2, 20, 5, 330, 620, -26, (E[2], K[4], CREAM[1]))
HOT = ((16, 14, 34), (38, 26, 72), (92, 32, 98), (168, 46, 78), (228, 104, 44), (250, 184, 72), (255, 244, 200))
@lru_cache(30)
def tpack(n):
    t, cls, s = L.toon3(D, n, bands=(.42, .80), grime=0); al = np.asarray(t)[..., 3] > 0; return al, np.isin(cls, ("bal", "bald", "tape")) & al, np.clip(s, 0, 1.2), (np.asarray(t)[..., :3] == INK).all(-1) | (np.asarray(t)[..., :3].sum(-1) < 130)
def thermal(n, t):
    al, bal, s, ink = tpack(n); a = A(n); v = np.where(al, .10 + .10 * s, .02 + .05 * L.fbm((XS + t * 8) / 60, YS / 16, 3)); v = np.where(bal, .30 + .13 * s, v); k = out_cubic(seg(t, 29.7, 30.7)) * (.94 + .06 * math.sin(t * 7)); g = 0
    for key, rx, ry, w in (("eng", 46, 32, .66), ("eng2", 44, 22, .50), ("whl", 120, 22, .24)): x, y = a[key]; g = np.maximum(g, w * np.exp(-((XS - x) / rx) ** 2 - ((YS - y) / ry) ** 2))
    v = np.where(bal, v + g * k, v); v = np.where(ink & al, v * .55, v); x, y = a["eng2"]
    for q in range(6): f = (t * .55 + q / 6) % 1; v = np.where(~bal, np.maximum(v, k * (.46 * (1 - f)) * (np.hypot((XS - x + 10 + 14 * f + 5 * np.sin(t * 3 + q)) / (8 + 20 * f), (YS - y + 8 + 62 * f) / (7 + 15 * f)) < .8 + .25 * (L.fbm(XS / 9, (YS + t * 40) / 9, 9, 2) - .5))), v)      # 데워진 공기
    return Image.fromarray(L.steps(np.clip(v, 0, 1), HOT, .5))
def mod(t):
    n = F("mod", t, 28.5, 24, True); im = view(n, t, .5); u = seg(t, 28.95, 29.55)
    if u > 0: x = int(-6 + (W + 12) * in_out(u)); th = np.asarray(thermal(n, t)); a = np.array(im); a[:, :max(0, x)] = th[:, :max(0, x)]; im = Image.fromarray(a); u < 1 and ImageDraw.Draw(im).rectangle([x - 1, 0, x + 1, H], fill=CREAM[2])
    return im
def alone(t): return view(F("alone", t, 32.5, 24, True), t, .8)
z = lambda t, a, b, z0, z1, d=.7: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))
# ---------------- 글자(고정층) ----------------
def card(h, t, t0, a, b, w=292): k = pop(t, t0); d = px.sign(h, [180 - w // 2, 104 + k, 180 + w // 2, 188 + k], None); px.text(d, (188, 115 + k), a, INK, FB22, "mt"); px.text(d, (180, 151 + k), b, GOLD[0], FB22, "mt")
def o1(h, t): card(h, t, .05, "이 전차, 번쩍 든다?", "약 42kg")
def o2(h, t):
    k = pop(t, 4.1); title(h, 92, 106 + k, "진짜 전차", CREAM[1], 1); title(h, 92, 136 + k, "30톤↑", L.RED, 2); k = pop(t, 5.0)
    if t > 5.0: title(h, 262, 106 + k, "풍선 전차", CREAM[1], 1); title(h, 186, 150 + k, "약", GOLD[1], 1); title(h, 270, 136 + k, "42kg", GOLD[1], 2)
    a = A(F("scl", t, 4.0, 48))
    if t > 6.0: tag(h, ep.at(t, *a["trk"]), (28, 446), "쇠 궤도")
    if t > 6.7: tag(h, ep.at(t, *a["bal"]), (206, 398), "이음선·주름")
def o3(h, t): lines(h, t, 8.1, "미 육군의 속이는 부대", "1944년 창설", GOLD[1], 104); t > 9.2 and tag(h, ep.at(t, *A(F("inf", t, 8.0, 48))["hose"]), (60, 450), "바람 넣는 관")
def corners(h): px.brackets(ImageDraw.Draw(h), [22, 196, 290, 500], CREAM[2], 14, 0)
def o4(h, t): lines(h, t, 12.1, "하늘에서 찍은 사진", "왜 들킬까?", L.RED, 104); corners(h)
def o5(h, t): lines(h, t, 16.1, "불도저로 만든", "가짜 궤도 자국", GOLD[1], 104)
def o5b(h, t):
    lines(h, t, T5B + .05, "다시 찍은 사진", "자국이 있다", GOLD[1], 104); corners(h)
def o6(h, t): lines(h, t, 20.6, "스피커 소리가 닿는 거리", "최대 약 24km", GOLD[1], 104)
def o7(h, t):
    lines(h, t, 24.6, "1945년 3월, 가짜 규모", "2개 사단", GOLD[1], 104); a = A(F("riv", t, 24.5, 48))
    if t > 25.2: tag(h, ep.at(t, *a["dm"]), (36, 446), "가짜 행렬")
    if t > 26.7: tag(h, ep.at(t, *a["bo1"]), (196, 438), "진짜 도하")
def o8(h, t):
    k = pop(t, 28.6); title(h, 180, 106 + k, "요즘 풍선 전차가 흉내 내는 것", CREAM[1], 1); on = (t > 28.8, t > 29.8, t > 30.9)
    for x, s, q, t0 in ((72, "모양", on[0], 28.8), (164, "+ 열", on[1], 29.8), (274, "+ 레이더", on[2], 30.9)): title(h, x, 136 + (pop(t, t0) if q else 0), s, GOLD[1] if q else S[1], 1, w=2)
    if t > 30.0: tag(h, ep.at(t, *A(F("mod", t, 28.5, 24, True))["eng"]), (28, 222), "엔진 자리")
    if t > 30.9:                                                                                    # 레이더 화면
        d = ImageDraw.Draw(h); k = pop(t, 30.9, h=60); cx, cy, r = 232, 418 + k, 48; px.panel(d, [cx - 58, cy - 56, cx + 58, cy + 56], (K[0], (30, 40, 48), S[1]), bevel=2); G_ = ((12, 34, 30), (34, 92, 70), (108, 208, 140)); d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=G_[0], outline=G_[1], width=2); [d.ellipse([cx - q, cy - q, cx + q, cy + q], outline=G_[1]) for q in (16, 32)]; d.line([cx - r, cy, cx + r, cy], fill=G_[1]); d.line([cx, cy - r, cx, cy + r], fill=G_[1]); an = t * 4.2
        for j in range(10): b = an - j * .055; d.line([cx, cy, cx + (r - 3) * math.cos(b), cy + (r - 3) * math.sin(b)], fill=G_[2] if j < 2 else G_[1], width=2 if j < 2 else 1)
        if t > 31.3: bx, by = cx + 20, cy - 19; e = 1 - ((an - math.atan2(-19, 20)) % 6.283) / 6.283; q = 3 + int(3 * e); d.ellipse([bx - q, by - q, bx + q, by + q], fill=L.RED, outline=CREAM[2])
def o9(h, t): card(h, t, 32.6, "저 들판의 전차", "진짜일까?")
SC = lambda a, b, z0, z1, x=180, y=345: lambda t: (x, y, z(t, a, b, z0, z1))
ep.scenes = [(0, lift, SC(0, 4.0, 1.12, 1.05), o1), (4.0, scl, SC(4.0, 8.0, 1.0, 1.06, 180, 330), o2), (8.0, inf, SC(8.0, 12.0, 1.18, 1.05), o3), (12.0, airA, lambda t: (166 + 5 * math.sin((t - 12) * .7), 352 - 1.5 * (t - 12), 1.12 + .05 * in_out(seg(t, 12, 16))), o4),
             (16.0, doz, SC(16.0, T5B, 1.10, 1.04, 170, 330), o5), (T5B, airB, lambda t: (166 + 5 * math.sin((t - T5B) * .8 + 1), 346, 1.17 - .05 * seg(t, T5B, 20.5)), o5b), (20.5, spk, SC(20.5, T6B, 1.15, 1.04, 170, 340), o6), (T6B, ear, SC(T6B, 24.5, 1.0, 1.08, 190, 330), o6),
             (24.5, riv, SC(24.5, 28.5, 1.06, 1.05, 180, 360), o7), (28.5, mod, SC(28.5, 32.5, 1.0, 1.05, 175, 350), o8), (32.5, alone, SC(32.5, 36.0, 1.0, 1.05), o9)]
ep.shakes = [(4.74, 3)]
SFX = [(0, "whoosh_soft"), (.3, "clank"), (.75, "blip_soft"), (1.3, "whoosh_rise"), (1.6, "pop_low"), (2.4, "blip_soft"), (3.0, "tick"), (3.4, "blip_soft"), (4.0, "whoosh_soft"), (4.1, "pop_low"), (4.74, "boom"), (4.76, "hit_crunch"), (5.0, "coin_get"), (5.6, "clank"), (6.0, "blip"), (6.7, "blip"), (7.4, "blip_soft"), (8.0, "whoosh_soft"), (8.1, "pop_low"), (8.4, "launch_roar"), (9.2, "blip"), (10.0, "whoosh_rise"), (11.3, "pop_low"), (12.0, "zap"), (12.1, "buzz_down"), (12.7, "blip"), (13.0, "blip"), (13.8, "launch_roar"), (15.0, "tick"), (15.4, "tick"), (16.0, "whoosh_soft"), (16.1, "pop_low"), (16.2, "launch_roar"), (16.8, "clank"), (17.4, "clank"), (18.0, "hit_crunch"), (T5B, "zap"), (T5B + .8, "coin_get"), (T5B + 1.1, "coin_get"), (20.5, "whoosh_soft"), (20.6, "pop_low"), (20.8, "launch_roar"), (21.4, "clank"), (22.0, "clank"), (T6B, "whoosh_soft"), (23.2, "buzz_down"), (23.8, "blip"), (24.5, "whoosh_soft"), (24.6, "pop_low"), (25.2, "blip"), (25.6, "radar_ping"), (26.7, "blip"), (27.4, "whoosh_soft"), (28.1, "tick"), (28.5, "pop_low"), (28.9, "whoosh_rise"), (29.8, "coin_get"), (30.9, "clank"), (31.3, "radar_ping"), (32.0, "radar_ping"), (32.5, "whoosh_soft"), (32.6, "pop_low"), (33.6, "blip_soft"), (34.4, "tick"), (35.2, "whoosh_rise")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "recon")
