"""MD135 레이저 유도폭탄의 원리 (원리 과학, 픽셀 v3, 31.4초) → out/MD135/MD135.mp4 + contact.png
사용: python mil/px_md135.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_lgb.py → out/px3_md135)
흐름: 노을 훈련장에 폭탄이 내려와 표적판 명중 → 레이저 지시기와 점 → 폭탄 부품 → 반사광 → 4칸 감지기 → 날개 조종 → 계속 비춤 → 연기에 가림 → 다시 첫 장면.
특정 무기 아닌 개략 그림, 표적은 훈련장 표적판. 사람은 그리지 않는다."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
px.SAFE = True
D = "out/px3_md135"; ep = Ep("MD135", 31.4, D, colors=40); A = ep.anc
T1, T2, T3_, T4, T5, T6, T7, T8, T9, T10, END = 2.9, 5.6, 8.4, 11.2, 13.8, 16.6, 19.6, 22.4, 25.0, 28.4, 31.4
HIT = 1.6
@lru_cache(None)
def lay(n, hz=False):
    return L.toon3(D, n, hz=(int(A(n)["hz"][1]) if hz else None))[0]
@lru_cache(None)
def bg(hz=330, dr=0): return L.ridge(L.ridge(L.sky(hz, 3, drift=dr), hz, 66, 5, (K[1], K[2], K[3])), hz, 32, 11, (K[0], K[1], K[2]), 40, 0)
@lru_cache(None)
def sky_only(dr=0): return L.sky(700, 3, drift=dr, sun=(330, 520))
def view(n, t, dx=0): hz = int(A(n)["hz"][1]) + 4; im = bg(hz, int(t * 5)).copy(); s = lay(n, True); im.paste(s, (0, 0), s); return L.dust(im, t, 22, 5, 380, 600, -14, (E[2], K[4], CREAM[1]))
@lru_cache(None)
def crop(n):
    q = lay(n); bb = q.getbbox(); a = A(n); return q.crop(bb), {k: (v[0] - bb[0], v[1] - bb[1]) for k, v in a.items()}
def bomb(im, n, x, y, ang=None, s=1.0, at="c"):
    """폭탄 그림의 at 자리를 (x, y)에 놓음. ang=화면에서 코끝이 향할 각(도, 0=오른쪽, +=아래). 반환: 화면 앵커"""
    q, a = crop(n); own = math.degrees(math.atan2(a["nose"][1] - a["tail"][1], a["nose"][0] - a["tail"][0])); rot = 0 if ang is None else ang - own
    if s != 1.0: q = q.resize((max(1, int(q.width * s)), max(1, int(q.height * s))), Image.NEAREST)
    cx, cy = q.width / 2, q.height / 2; P = {k: (v[0] * s - cx, v[1] * s - cy) for k, v in a.items()}; c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    P = {k: (px_ * c - py * sn, px_ * sn + py * c) for k, (px_, py) in P.items()}
    if rot: q = q.rotate(-rot, Image.NEAREST, expand=True)
    ox, oy = x - P[at][0], y - P[at][1]; im.paste(q, (int(round(ox - q.width / 2)), int(round(oy - q.height / 2))), q); return {k: (px_ + ox, py + oy) for k, (px_, py) in P.items()}
def beam(im, p, q, t, k=1.0, wid=3):
    if math.hypot(q[0] - p[0], q[1] - p[1]) < 2: return im
    d = ImageDraw.Draw(im); d.line([p, q], fill=INK, width=wid + 2); d.line([p, q], fill=L.RED, width=wid); L_ = math.hypot(q[0] - p[0], q[1] - p[1])
    ux, uy = (q[0] - p[0]) / L_, (q[1] - p[1]) / L_
    for i in range(int(L_ / 22) + 1):
        u = (i * 22 + t * 90) % max(1, L_); d.line([p[0] + ux * u, p[1] + uy * u, p[0] + ux * min(L_, u + 7), p[1] + uy * min(L_, u + 7)], fill=K[5], width=wid - 1)
    return im
def dot(im, x, y, t, r=6):
    r = r + 1.5 * math.sin(t * 9); d = ImageDraw.Draw(im); d.ellipse([x - r - 2, y - r - 2, x + r + 2, y + r + 2], outline=INK, width=2); d.ellipse([x - r, y - r, x + r, y + r], fill=L.RED); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=CREAM[2])
    for q in range(4): a = q * 1.5708 + t * 1.5; d.line([x + math.cos(a) * (r + 3), y + math.sin(a) * (r + 3), x + math.cos(a) * (r + 9), y + math.sin(a) * (r + 9)], fill=GOLD[1], width=2)
    return im
def impact(im, x, y, a, t):
    if a < 0: return im
    g = out_cubic(min(1, a / .4)); im = L.smoke(im, [(x - 6 * q * g + 8 * math.sin(q), y - 16 * q * min(1, a) - a * 6, (12 + 4 * q) * g) for q in range(8)], 8, (K[1], K[2], K[3], K[4]), max(0, 1 - a / 4), 13, t=t)
    if a < .6: im = L.fire(im, [(x, y, 46 * g, 34 * g, 0), (x + 26 * g, y - 18 * g, 28 * g, 20 * g, -30), (x - 24 * g, y - 8, 26 * g, 18 * g, 20)], 3, 14, t=a * 9, heat=1 - a / .7)
    if a < .08: px.star(ImageDraw.Draw(im), x, y, 60)
    return L.debris(im, a, 30, x, y, 4, (40, 190), (-175, -5), 220, 1.4, (E[2], E[1], K[4]))
P0, P1 = (14.0, 214.0), None
def path(u):
    tg = A("tgt")["tgt"]; x = P0[0] + (tg[0] - P0[0]) * u; y = P0[1] + (tg[1] - P0[1]) * u ** 1.6; u2 = u + .02; x2 = P0[0] + (tg[0] - P0[0]) * u2; y2 = P0[1] + (tg[1] - P0[1]) * max(0, u2) ** 1.6
    return x, y, math.degrees(math.atan2(y2 - y, x2 - x))
def fall(im, u, t, s=.62):
    x, y, an = path(max(0.0, u)); y -= max(0, -u) * 60; x += min(0, u) * 160
    im = L.smoke(im, [(x - math.cos(math.radians(an)) * (52 + i * 14), y - math.sin(math.radians(an)) * (52 + i * 14), 3 + i * .8) for i in range(9)], 6, (K[2], K[3], CREAM[1], CREAM[2]), .5, 9, t=t * 2)
    bomb(im, f"air{2 + int(round(1.0 * math.sin(t * 7)))}", x, y, an, s); return im
def hook(t):
    im = view("tgt", t); tg = A("tgt")["tgt"]
    if t < HIT:
        u = .36 + .64 * (t / HIT) ** 1.3; dot(im, tg[0], tg[1], t); im = fall(im, u, t)
    else: im = impact(im, tg[0], tg[1], t - HIT, t)
    return im
def find(t):
    im = view("rng", t); a = A("rng"); u = out_cubic(seg(t, T1 + .2, T1 + 1.0)); l, tg = a["lens"], a["tgt"]; e = (l[0] + (tg[0] - l[0]) * u, l[1] + (tg[1] - l[1]) * u)
    beam(im, tuple(l), e, t)
    if u >= 1: dot(im, tg[0], tg[1], t)
    return im
def parts(t):
    im = sky_only(int(t * 40) % 1000).copy(); im = L.dust(im, t * 4, 30, 9, 150, 500, -140, (K[3], K[4], CREAM[1])); y = 320 + 5 * math.sin(t * 2.2)
    bomb(im, f"air{2 + int(round(2 * math.sin(t * 3)))}", 180, y, 24, 1.12); return im
def parts_an(t):
    y = 320 + 5 * math.sin(t * 2.2); im = Image.new("RGB", (W, H)); return bomb(im, f"air{2 + int(round(2 * math.sin(t * 3)))}", 180, y, 24, 1.12)
def aim(t):
    im = view("rng", t); a = A("rng"); l, tg = a["lens"], a["tgt"]
    if t < T4: beam(im, tuple(l), tuple(tg), t); dot(im, tg[0], tg[1], t)
    else:                                                                                      # 적외선: 눈에는 안 보임 → 점선만 흐리게
        d = ImageDraw.Draw(im); n = 26
        for i in range(n):
            u = (i + (t * 2) % 1) / n; x, y = l[0] + (tg[0] - l[0]) * u, l[1] + (tg[1] - l[1]) * u
            if i % 2 == 0: d.line([x, y, x + (tg[0] - l[0]) / n * .45, y + (tg[1] - l[1]) / n * .45], fill=K[4], width=1)
        r = 7 + 2 * math.sin(t * 8); d.ellipse([tg[0] - r, tg[1] - r, tg[0] + r, tg[1] + r], outline=GOLD[1], width=1)
    return im
NOSE = (122, 262)
def bounce(t):
    im = view("tgt", t); tg = A("tgt")["tgt"]; d = ImageDraw.Draw(im); x = NOSE[0] + 4 * math.sin(t * 2); y = NOSE[1] + 4 * math.sin(t * 3)
    for j, ang in enumerate((-160, -125, -90, -55, -20, 15)):                                     # 사방으로 튕기는 빛
        r = 26 + ((t * 70 + j * 13) % 46); d.line([tg[0] + math.cos(math.radians(ang)) * r, tg[1] + math.sin(math.radians(ang)) * r, tg[0] + math.cos(math.radians(ang)) * (r + 14), tg[1] + math.sin(math.radians(ang)) * (r + 14)], fill=K[4], width=2)
    u = seg(t, T5 + .25, T5 + 1.1); beam(im, tuple(tg), (tg[0] + (x - tg[0]) * u, tg[1] + (y - tg[1]) * u), t, wid=3); dot(im, tg[0], tg[1], t)
    an = math.degrees(math.atan2(tg[1] - y, tg[0] - x)); bomb(im, "air2", x, y, an, .52, "nose"); return im
def face_spot(im, ox, oy, t, dy=0):
    """감지기 그림 + 빛점(치우침 ox, oy, -1~1). 칸마다 겹친 면적 → 밝기"""
    a = A("face"); c = (a["c"][0], a["c"][1] + dy); R_ = (a["c"][1] - a["top"][1]); sx, sy = c[0] + ox * R_ * .55, c[1] + oy * R_ * .55; q = lay("face"); im.paste(q, (0, dy), q)
    r = R_ * .42; spot = np.hypot(XS - sx, YS - sy) < r; disc = np.hypot(XS - c[0], YS - c[1]) < R_ * .93
    gap = (np.abs(XS - c[0]) < 5) | (np.abs(YS - c[1]) < 5); frac = []
    for qx, qy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        quad = disc & ((XS - c[0]) * qx > 0) & ((YS - c[1]) * qy > 0) & ~gap; f = (spot & quad).sum() / max(1, spot.sum()); frac.append(f)
        im = put(im, L.RED, quad & (BT < f * 1.3)); im = put(im, K[5], quad & spot & (BT < .75))
    d = ImageDraw.Draw(im); d.ellipse([sx - r, sy - r, sx + r, sy + r], outline=K[5], width=2); d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=CREAM[2]); return im, frac
OFF = lambda t: (.62 + .10 * math.sin(t * 5), -.55 + .08 * math.cos(t * 4.3))
def eye(t):
    im = sky_only(int(t * 10)).copy(); o = OFF(t); g = out_cubic(seg(t, T6, T6 + .6)); return face_spot(im, o[0] * g, o[1] * g, t, 40)[0]
def steer_u(t): return in_out(seg(t, T7 + .35, T8 - .35))
def steer(t):
    u = steer_u(t); o = OFF(t); im = sky_only(int(t * 30) % 1000).copy(); im = L.dust(im, t * 4, 26, 9, 150, 500, -150, (K[3], K[4], CREAM[1]))
    f, _ = face_spot(sky_only(int(t * 30) % 1000).copy(), o[0] * (1 - u), o[1] * (1 - u), t); c = A("face")["c"]; R_ = int((c[1] - A("face")["top"][1]) * 1.4); cr = f.crop((int(c[0]) - R_, int(c[1]) - R_, int(c[0]) + R_, int(c[1]) + R_)).resize((124, 124), Image.NEAREST)
    d = ImageDraw.Draw(im); d.rectangle([154, 196, 282, 324], fill=INK, outline=GOLD[1], width=2); im.paste(cr, (156, 198))
    k = int(round(4 - 2 * u)) if t < T8 - .35 else 2; bomb(im, f"head{max(0, min(4, k))}", 164 + 14 * u, 410 - 10 * u, None, .9); return im
def keep(t):
    im = view("rng", t); a = A("rng"); l, tg = a["lens"], a["tgt"]; beam(im, tuple(l), tuple(tg), t); dot(im, tg[0], tg[1], t); u = seg(t, T8, T9)
    x = -30 + (tg[0] - 20 + 30) * u * .82; y = 208 + (tg[1] - 208) * (u * .82) ** 1.5; bomb(im, f"air{2 + int(round(1.5 * math.sin(t * 6)))}", x, y, 20 + 24 * u, .52 - .12 * u); return im
def cloud(t):
    im = view("rng", t); a = A("rng"); l, tg = a["lens"], a["tgt"]; g = out_cubic(seg(t, T9 + .2, T9 + 1.4)); mid = (l[0] + (tg[0] - l[0]) * .55, l[1] + (tg[1] - l[1]) * .55)
    end = mid if g > .55 else tuple(tg); beam(im, tuple(l), end, t)
    if g <= .55: dot(im, tg[0], tg[1], t)
    drift = -150 * (1 - g) + 10 * (t - T9)
    im = L.smoke(im, [(mid[0] + drift + 30 * math.cos(q * 2.4), mid[1] - 20 + 22 * math.sin(q * 1.9) - 3 * q, 24 + 6 * (q % 3)) for q in range(9)], 4, (K[1], K[2], K[3], K[4]), .98, 14, t=t * .6)
    x, y = 70 + 16 * (t - T9), 214 + 22 * (t - T9) + 8 * math.sin(t * 2); bomb(im, "air2", x, y, 34 + 3 * math.sin(t * 3), .46); return im
def again(t):
    im = view("tgt", t); tg = A("tgt")["tgt"]; dot(im, tg[0], tg[1], t); return fall(im, .18 + .18 * seg(t, T10, END), t)
z = lambda t, a, b, z0, z1, d=.7: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))
# ---------------- 글자(고정층) ----------------
def o1(h, t): d = px.sign(h, [40, 104, 320, 190], None); px.text(d, (186, 115), "엔진이 없는데 명중?", INK, FB22, "mt"); px.text(d, (128, 154), "엔진", INK, FB22, "mt"); b = px.big(h, (192, 165), "0", GOLD[1], scale=2); px.text(ImageDraw.Draw(h), (b[2] + 8, 154), "개", INK, FB22)
def o2(h, t):
    lines(h, t, T1 + .1, "길잡이는", "레이저 점", GOLD[1])
    if t > T1 + 1.3: tag(h, ep.at(t, *A("rng")["lens"]), (52, 214), "레이저 지시기")
def o3(h, t):
    lines(h, t, T2 + .1, "폭탄에 붙인 것", "눈과 날개", GOLD[1]); a = parts_an(t)
    for t0, k, q, s in ((6.0, "nose", (196, 436), "빛 감지기"), (6.6, "canard", (214, 208), "조종 날개"), (7.2, "wing", (36, 212), "뒷날개"), (7.6, "body", (44, 428), "폭탄 몸통")):
        if t > t0: tag(h, ep.at(t, *a[k]), q, s)
def o4(h, t):
    if t < T4: lines(h, t, T3_ + .1, "땅이나 항공기에서", "표적을 비춘다", GOLD[1])
    else:
        lines(h, t, T4 + .1, "눈에는 안 보이는", "적외선 레이저", GOLD[1])
        if t > T4 + .8: tag(h, ep.at(t, *A("rng")["tgt"]), (206, 214), "표적판")
def o5(h, t):
    lines(h, t, T5 + .1, "표적에서 튕긴 빛", "눈이 본다", GOLD[1])
    if t > T5 + 1.2: tag(h, ep.at(t, *A("tgt")["tgt"]), (40, 438), "반사된 빛")
def o6(h, t):
    lines(h, t, T6 + .1, "감지기 앞모습", "4칸", GOLD[1])
    if t > T6 + 1.0: tag(h, ep.at(t, 232, 315), (222, 448), "빛이 센 칸")
def o7(h, t):
    u = steer_u(t); lines(h, t, T7 + .1, "치우친 쪽으로", "날개를 꺾는다" if t < T8 - .5 else "가운데로", GOLD[1])
    if t > T7 + .5: tag(h, ep.at(t, 219, 262), (40, 232), "빛점" if u < .9 else "정중앙")
def o8(h, t): lines(h, t, T8 + .1, "맞을 때까지", "계속 비춤", GOLD[1])
def o9(h, t):
    lines(h, t, T9 + .1, "구름·연기가 가리면", "점을 놓친다", L.RED)
def o10(h, t): d = px.sign(h, [34, 104, 326, 172], None); px.text(d, (188, 127), "빛 점 하나를 따라", INK, FB22, "mt")
ep.scenes = [(0, hook, lambda t: (190, 320, z(t, 0, T1, 1.18, 1.04)), o1), (T1, find, lambda t: (180, 320, z(t, T1, T2, 1.2, 1.04)), o2), (T2, parts, lambda t: (180, 320, z(t, T2, T3_, 1.22, 1.04)), o3),
    (T3_, aim, lambda t: (150, 360, z(t, T3_, T4, 1.22, 1.08)), o4), (T4, aim, lambda t: (200, 320, z(t, T4, T5, 1.18, 1.04)), o4), (T5, bounce, lambda t: (180, 320, z(t, T5, T6, 1.2, 1.04)), o5),
    (T6, eye, lambda t: (180, 320, z(t, T6, T7, 1.3, 1.06)), o6), (T7, steer, lambda t: (180, 320, 1.0 + .06 * in_out(seg(t, T7, T8))), o7), (T8, keep, lambda t: (180, 320, z(t, T8, T9, 1.14, 1.03)), o8),
    (T9, cloud, lambda t: (180, 320, z(t, T9, T10, 1.16, 1.04)), o9), (T10, again, lambda t: (190, 320, 1.04 + .14 * in_out(seg(t, T10, END))), o10)]
ep.shakes = [(HIT, 3)]
SFX = [(0, "whoosh_rise"), (.9, "whoosh_soft"), (HIT, "boom"), (HIT + .02, "hit_crunch"), (2.4, "clank"), (T1, "lock_beep"), (3.6, "zap"), (4.3, "radar_ping"), (5.0, "blip"), (T2, "whoosh_soft"), (6.0, "pop_low"), (6.6, "pop_low"), (7.2, "pop_low"), (7.6, "pop_low"), (T3_, "whoosh_rise"), (9.2, "zap"), (10.0, "blip"), (10.7, "radar_ping"), (T4, "whoosh_soft"), (12.0, "blip_soft"), (12.9, "blip_soft"), (T5, "zap"), (14.9, "radar_ping"), (15.8, "coin_get"), (T6, "whoosh_rise"), (17.2, "lock_beep"), (18.0, "tick"), (18.5, "tick"), (19.0, "tick"), (T7, "clank"), (20.3, "clank"), (21.0, "tick"), (21.7, "coin_get"), (T8, "whoosh_soft"), (23.2, "zap"), (24.0, "radar_ping"), (T9, "whoosh_soft"), (26.0, "buzz_down"), (27.0, "blip"), (27.8, "buzz_down"), (T10, "whoosh_rise"), (29.4, "radar_ping"), (30.2, "lock_beep"), (30.9, "blip_soft")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "horizon")
