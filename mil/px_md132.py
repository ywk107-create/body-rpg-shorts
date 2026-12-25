"""MD132 국지방공레이더 (병기 해부, 픽셀 v3, 33.6초) → out/MD132/MD132.mp4 + contact.png
사용: python mil/px_md132.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_lrad.py → out/MD132/px3)
흐름: 노을 진지의 레이더 차량 + 낮게 오는 작은 드론 → 안테나 확대 → 산 옆모습(곧게 가는 전파와 그늘) → 차에 실려 온 레이더가 비춤
→ 안테나 확대 → 내려다본 판(거리·방향·높이, 작은 무인기, 방공 지휘망 전달) → 2011년 → 첫 장면. 산·전파·판은 원리 설명용 개략 그림."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
px.SAFE = True
D = "out/MD132/px3"; T = 33.6; ep = Ep("MD132", T, D); A = ep.anc
z = lambda t, a, b, z0, z1, d=.8: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))

@lru_cache(None)
def backdrop(hz, seed=5, r=(48, 22)):
    im = L.sky(hz, seed).copy(); im = L.ridge(im, hz, r[0], 15, (K[1], K[2], K[3])); return L.ridge(im, hz, r[1], 21, (K[0], K[1], K[2]), 40, 40)

def drone(im, x, y, k=1.0, flip=True):
    q = ep.crop("drone", grime=0)
    if flip: q = q.transpose(Image.FLIP_LEFT_RIGHT)
    if k != 1: q = q.resize((max(1, int(q.width * k)), max(1, int(q.height * k))), Image.NEAREST)
    im.paste(q, (int(x - q.width / 2), int(y - q.height / 2)), q); d = ImageDraw.Draw(im); return im

def mark(im, x, y, t, r=17, c=None):
    """표적 괄호 + 퍼지는 고리"""
    d = ImageDraw.Draw(im); px.brackets(d, [int(x) - r, int(y) - r * 3 // 4, int(x) + r, int(y) + r * 3 // 4], c or L.RED, 6, 0); q = (t * 40) % 26; d.ellipse([x - r - q, y - (r + q) * .7, x + r + q, y + (r + q) * .7], outline=(c or L.RED)) if q < 18 else None

def arcs(im, x, y, tx, ty, t, k=1.0, w=30, col=(CREAM[2], Q[3], Q[2])):
    """(x,y)에서 (tx,ty)로 퍼져 가는 전파 파면"""
    d = ImageDraw.Draw(im); an = math.degrees(math.atan2(ty - y, tx - x)); dist = math.hypot(tx - x, ty - y)
    for i in range(7):
        r = (t * 95 + i * dist / 6) % (dist + 1)
        if r > 8: d.arc([x - r, y - r, x + r, y + r], an - w, an + w, fill=col[min(2, int(r / max(1, dist) * 3))], width=2 if r < dist * .6 else 1)

# ---------------- A) 노을 진지 (0~3초, 끝 장면) ----------------
HH = A("body")["hz"][1] + 1; AH = A("body")["ant"]
def antspin(t): return f"ant{int(t * 9) % 16:02d}"
def hero(t, loop=False):
    tt = t if not loop else t - T
    im = backdrop(HH).copy(); u = tt + 2.6; dx, dy = 318 - u * 14, 236 + 7 * math.sin(tt * 2.4)
    im = drone(im, dx, dy, 1.0)
    im = ep.over(im, "body", hz=HH); im = ep.over(im, antspin(t if not loop else t - T), grime=.05)
    x, y = AH
    if 1.0 < tt < 3.0 or loop: arcs(im, x + 12, y - 4, dx, dy, t, w=16)
    d = ImageDraw.Draw(im)
    if int(t * 3) % 2: a = A("body")["shel"]; d.rectangle([a[0] - 2, a[1] - 10, a[0], a[1] - 8], fill=L.RED)
    if 1.6 < tt: mark(im, dx, dy, t)
    return L.meadow(L.dust(im, t, 26, 5, 380, 600), t, 590, 3, t * 5)

# ---------------- B) 안테나 가까이 (3~5.8초 / 15~17.8초) ----------------
HC = A("bodyc")["hz"][1] + 1; AC = A("bodyc")["ant"]
def close(t):
    im = backdrop(HC, 9, (60, 30)).copy(); im = L.dust(im, t * 2, 22, 8, 120, 480, -30, (K[3], K[4], K[5])); im = ep.over(im, "bodyc", hz=HC); im = ep.over(im, f"antc{int(t * 6) % 16:02d}", grime=.05)
    x, y = AC
    for k in range(3):
        r = (t * 80 + k * 46) % 140 + 40; d = ImageDraw.Draw(im); d.arc([x - r, y - r, x + r, y + r], -42, 14, fill=(CREAM[2], Q[3], Q[2])[min(2, int((r - 40) // 47))], width=2)
    return L.meadow(im, t, 604, 9, t * 6)

# ---------------- C) 산 옆모습 (5.8~15초) ----------------
VA, VB = A("valley"), A("valleyt"); BIG, PK, DR = VA["big"], VA["peak"], VA["drone"]; SM = VB["small"]; HV = 352
@lru_cache(None)
def vmask():
    """큰 레이더에서 산꼭대기를 스친 선 위=전파가 닿는 곳, 아래(산 너머)=그늘"""
    m = (PK[1] - 6 - BIG[1]) / (PK[0] - BIG[0]); line = BIG[1] + (XS - BIG[0]) * m
    return (YS < line) & (XS > BIG[0] + 16) & (YS > 150), (XS > PK[0] + 6) & (YS >= line) & (YS < DR[1] + 72), m
def vbase(n):
    im = backdrop(HV, 7, (40, 18)).copy(); return ep.over(im, n)
def valley(t):
    im = vbase("valley"); lit, sh, m = vmask(); lit_m = lit & ~ep.mask("valley"); u = in_out(seg(t, 6.0, 7.4)); r = np.hypot(XS - BIG[0], YS - BIG[1]); f = lit_m & (r < 20 + u * 360)
    im = put(im, Q[2], f & (BT < .13)); ph = (r - t * 90) % 30; im = put(im, Q[3], f & (ph < 3) & (BT < .75)); im = put(im, CREAM[2], f & (ph < 1.2) & (BT < .5))
    d = ImageDraw.Draw(im); e = in_out(seg(t, 6.6, 7.8)); x1 = BIG[0] + (340 - BIG[0]) * e; px.dotted(d, [(BIG[0] + (x1 - BIG[0]) * q / 40, BIG[1] + (x1 - BIG[0]) * q / 40 * m) for q in range(41)], 1, GOLD[1], 5, 3, t * 20)
    k = seg(t, 8.8, 9.9); dx = DR[0] + 40 - 52 * seg(t, 8.8, 11.8); dy = DR[1] + 4 * math.sin(t * 3)
    if k > 0: s = sh & (XS < PK[0] + 6 + k * 230); im = put(im, INK, s & (BT < .46)); im = put(im, K[1], s & ((XS + YS - t * 22).astype(int) % 12 < 2) & (BT < .7))
    im = drone(im, dx, dy, .62)
    d = ImageDraw.Draw(im)
    if t > 10.0: px.brackets(d, [int(dx) - 24, int(dy) - 14, int(dx) + 24, int(dy) + 14], CREAM[1], 5, int(2 * abs(math.sin(t * 5))))
    return L.meadow(L.dust(im, t, 24, 5, 260, 600, -12), t, 604, 7, t * 5)
def valleyt(t):
    im = vbase("valleyt"); d = ImageDraw.Draw(im); dx = DR[0] + 4 - 20 * seg(t, 11.8, 15); dy = DR[1] + 4 * math.sin(t * 3); u = out_cubic(seg(t, 12.2, 13.0))
    if u > 0: arcs(im, SM[0], SM[1], SM[0] + (dx - SM[0]) * u, SM[1] + (dy - SM[1]) * u, t, w=15)
    im = drone(im, dx, dy, .62)
    if t > 13.0: mark(im, dx, dy, t, 20)
    r = (t * 46) % 34; d.ellipse([SM[0] - r, SM[1] - r * .7, SM[0] + r, SM[1] + r * .7], outline=Q[3]) if r < 24 else None
    return L.meadow(L.dust(im, t, 24, 5, 260, 600, -12), t, 604, 7, t * 5)

# ---------------- D) 내려다본 판 (17.8~28.6초) ----------------
MP = A("map"); CT, BS, TG, FT, NO, CM = (MP[k] for k in ("c", "base", "tgt", "foot", "north", "cmd"))
def ringpts(r): return [tuple(MP[f"r{r}_{j}"]) for j in range(36)]
def thick(d, p, q, c, w=2): d.line([*p, *q], fill=INK, width=w + 4); d.line([*p, *q], fill=c, width=w)
def lerp(p, q, u): return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)
def mapv(t):
    im = backdrop(max(40, MP["hz"][1]), 9).copy(); im = ep.over(im, "map"); d = ImageDraw.Draw(im)
    for r, c in ((10, S[1]), (18, CREAM[1])):
        P = ringpts(r); px.dotted(d, P + P[:1], 1, c, 5, 4, t * 14)
    j = int(t * 16) % 36; P = ringpts(18); M_ = Image.new("L", (W, H)); ImageDraw.Draw(M_).polygon([tuple(BS)] + [P[(j - k) % 36] for k in range(5)], fill=255); w = np.asarray(M_) > 0; im = put(im, Q[3], w & (BT < .16)); d = ImageDraw.Draw(im); thick(d, BS, P[j], Q[3], 1)
    hov = (TG[0], TG[1] + 3 * math.sin(t * 2.6))
    if t >= 18.2: u = out_cubic(seg(t, 18.2, 19.0)); thick(d, BS, lerp(BS, FT, u), GOLD[1])                                  # 거리
    if t >= 19.2:                                                                                                          # 방향
        u = seg(t, 19.2, 20.0); thick(d, BS, lerp(BS, NO, min(1, u * 2)), CREAM[1], 1); B = [tuple(MP[f"b{i}"]) for i in range(13)]; n = max(2, int(13 * u)); d.line(B[:n], fill=INK, width=6); d.line(B[:n], fill=CREAM[2], width=2)
    if t >= 20.6: u = out_cubic(seg(t, 20.6, 21.6)); thick(d, FT, lerp(FT, hov, u), L.RED); d.ellipse([FT[0] - 8, FT[1] - 4, FT[0] + 8, FT[1] + 4], outline=CREAM[2])
    k = .85 if t < 23.0 or t > 25.8 else .85 - .35 * out_cubic(seg(t, 23.0, 23.6))
    im = drone(im, hov[0], hov[1], k)
    if t >= 23.0 and t < 25.8:                                                                                              # 작은 무인기: 되돌아오는 메아리
        for i in range(3): u = (t * 1.3 + i / 3) % 1; p = lerp(hov, CT, u); r = 4 + 9 * u; ImageDraw.Draw(im).arc([p[0] - r, p[1] - r, p[0] + r, p[1] + r], -5, 100, fill=CREAM[2], width=2)
    mark(im, hov[0], hov[1], t, 22) if t >= 18.0 else None
    if t >= 25.8:
        u = out_cubic(seg(t, 25.8, 26.8)); d = ImageDraw.Draw(im); p = lerp(CT, CM, u); px.dotted(d, [lerp(CT, p, q / 40) for q in range(41)], 1, GOLD[1], 6, 4, -t * 40); arcs(im, CT[0], CT[1], p[0], p[1], t, w=20, col=(CREAM[2], GOLD[1], GOLD[0]))
        d = ImageDraw.Draw(im)
        if u >= 1:
            x, y = CM; [d.rectangle(b, fill=c, outline=INK) for b, c in (([x - 17, y - 6, x + 17, y + 12], O[1]), ([x - 11, y - 16, x + 7, y - 6], O[2]), ([x - 7, y - 13, x + 2, y - 9], Q[3]))]; d.line([x + 9, y - 6, x + 13, y - 30], fill=INK, width=3); d.line([x + 9, y - 6, x + 13, y - 30], fill=CREAM[1], width=1)
            for s in (-10, 9): d.ellipse([x + s - 6, y + 7, x + s + 6, y + 19], fill=K[0], outline=INK)
            r = (t * 44) % 30; d.ellipse([x + 13 - r, y - 30 - r * .6, x + 13 + r, y - 30 + r * .6], outline=GOLD[1]) if r < 20 else None
    return L.dust(im, t, 20, 6, 120, 600, -10, (K[4], K[5], O[2]))

ep.scenes = [(0, hero, lambda t: (194 - 24 * in_out(seg(t, 1.8, 3.0)), 330 - 20 * in_out(seg(t, 1.8, 3.0)), z(t, 0, 2.0, 1.08, 1.04) + .28 * in_out(seg(t, 2.0, 3.0)))),
    (3.0, close, lambda t: (180, 326, z(t, 3.0, 5.8, 1.22, 1.07))), (5.8, valley, lambda t: (180, 322, z(t, 5.8, 11.8, 1.14, 1.04))),
    (11.8, valleyt, lambda t: (188, 328, z(t, 11.8, 15.0, 1.02, 1.09))), (15.0, close, lambda t: (168, 340, z(t, 15.0, 17.8, 1.02, 1.12))),
    (17.8, mapv, lambda t: (180, 318, z(t, 17.8, 23.0, 1.16, 1.03) + .08 * in_out(seg(t, 25.8, 28.6)))),
    (28.6, lambda t: hero(t, True), lambda t: (192, 330, 1.14 - .06 * seg(t, 28.6, T)))]

# ---------------- 글자(고정층) ----------------
def intro(h, t, k=0):
    d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), "낮은 드론, 누가 볼까?", INK, FB22, "mt"); px.text(d, (180, 150 + k), "답은 3차원 레이더", GOLD[0], FB22, "mt")
def o1(h, t): intro(h, t)
def o2(h, t):
    lines(h, t, 3.1, "국지방공레이더", "TPS-880K", GOLD[1])
def o3(h, t):
    lines(h, t, 6.0, "레이더 전파는", "곧게", GOLD[1]) if t < 8.8 else lines(h, t, 8.9, "산 너머에는", "그늘", CREAM[2])
    if t > 6.4: tag(h, ep.at(t, BIG[0], BIG[1] - 12), (26, 232), "큰 레이더")
    if t > 9.6: tag(h, ep.at(t, DR[0] + 16, DR[1] + 34), (188, 456), "전파의 그늘")
def o4(h, t):
    lines(h, t, 12.0, "차에 실려", "자리 이동", GOLD[1])
    if t > 12.8: tag(h, ep.at(t, SM[0], SM[1] - 4), (196, 456), "국지방공레이더")
def o5(h, t):
    lines(h, t, 15.1, "높은 기둥 끝", "평판 안테나", CREAM[2])
    if t > 15.8: tag(h, ep.at(t, AC[0] - 8, AC[1] + 70), (30, 440), "받침 기둥")
def o6(h, t):
    if t < 20.6: lines(h, t, 18.0, "찾아낸 표적의", "거리·방향", GOLD[1])
    elif t < 23.0: lines(h, t, 20.6, "높이까지 재서", "3차원", GOLD[1])
    elif t < 25.8: lines(h, t, 23.1, "작고 작은", "무인기도", CREAM[2])
    else: lines(h, t, 25.9, "찾은 위치는", "바로 전달", GOLD[1])
    if 18.6 <= t < 23.0: tag(h, ep.at(t, *lerp(BS, FT, .55)), (222, 410), "거리")
    if 19.8 <= t < 23.0: tag(h, ep.at(t, *MP["b6"]), (44, 318), "방향")
    if 21.2 <= t < 23.0: tag(h, ep.at(t, *lerp(FT, TG, .55)), (270, 262), "높이")
    if t >= 27.0: tag(h, ep.at(t, CM[0] - 4, CM[1] - 24), (30, 250), "방공 지휘망")
def o7(h, t):
    if t < 31.0:
        k = pop(t, 28.7); title(h, 180, 108 + k, "개발 시작", CREAM[1], 1); title(h, 180, 136 + k, "2011", GOLD[1], 3, w=3)
        if t > 29.4: title(h, 180, 210 + k, "국산 레이더", CREAM[2], 1)
    else: intro(h, t, pop(t, 31.0))
ep.scenes = [(*q, o) for q, o in zip(ep.scenes, (o1, o2, o3, o4, o5, o6, o7))]
SFX = [(0, "whoosh_rise"), (.1, "radar_ping"), (1.2, "blip"), (1.6, "lock_beep"), (2.6, "radar_ping"), (3.0, "whoosh_soft"), (3.1, "pop_low"), (4.0, "tick"), (4.6, "radar_ping"), (5.8, "whoosh_soft"), (6.0, "pop_low"), (6.8, "radar_ping"), (7.8, "blip_soft"), (8.8, "buzz_down"), (8.9, "pop_low"), (10.0, "blip"), (10.9, "radar_ping"),
       (11.8, "whoosh_rise"), (12.0, "clank"), (12.2, "radar_ping"), (13.0, "lock_beep"), (14.0, "radar_ping"), (15.0, "whoosh_soft"), (15.1, "pop_low"), (15.8, "clank"), (16.8, "radar_ping"), (17.8, "whoosh_soft"), (18.2, "tick"), (18.6, "blip"), (19.2, "tick"), (19.8, "blip"), (20.6, "whoosh_rise"), (21.2, "blip"), (21.6, "coin_get"), (23.0, "pop_low"), (23.6, "radar_ping"), (24.5, "radar_ping"), (25.8, "whoosh_soft"), (26.0, "zap"), (26.8, "clank"), (27.0, "lock_beep"), (28.6, "whoosh_rise"), (28.7, "pop_low"), (29.4, "blip"), (30.2, "radar_ping"), (31.0, "pop_low"), (32.2, "blip"), (32.9, "lock_beep")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "recon")
