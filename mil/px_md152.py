"""MD152 세운 항공모함 vs N서울타워(비교·랭킹, 픽셀 v3, 36초, 맑은 낮 톤). 3D = mil/assets_px_stand.py → out/MD152/px3. 배·탑·산을 같은 눈금(1단위 10m)으로 만든 개략, 함명·번호·깃발 없음.
흐름: 배가 벌떡 일어섬 → 예인선이 줄자로 333m → 헬기가 줄자로 236.7m → 꼭대기가 구름에 가린 채 나란히 → 구름이 걷히며 +96m → 타워 발밑으로 내려가니 물속에 산 → 남산이 솟아 해발 479.7m → 갑판에 잔디·축구장 2.5개 → 배가 산 위로 펄쩍 → 바다로 철썩, 다시 첫 장면
사용은 mil/px_template.py와 같다"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_stand_mat as SMT; SMT.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 36.0; BGM = "ocean"
ep = Ep(ID, T, D, colors=56); A = ep.anc
T2, T3, T4, T5, T6, T7, T8, T9 = 3.5, 7.5, 11.5, 15.5, 19.5, 23.5, 28.0, 32.0; TJ = T9 + 2.2; F = 15
@lru_cache(None)
def have(n, i):
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
fr = lambda t, t0, n, fps=F: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
ease_ = lambda q: q * q * (3 - 2 * q)
# 맑은 낮 바다색(가장 어두운 물 → 물마루 → 흰 거품)
SE = ((22, 70, 118), (34, 104, 156), (62, 146, 186), (146, 206, 214)); FO = ((110, 184, 206), (190, 226, 230), (236, 246, 240), (255, 255, 250)); DEEP = ((14, 40, 78), (20, 58, 104), (30, 82, 132), (52, 118, 164))
px_tone.KEEP.update(SE + FO + DEEP); L.Q = SE
WR = L.RAMP["water"]; CL = px_tone.CLOUD; FOAM = (FO[0], FO[1], FO[2], FO[3])
def FM(im, pts, t, seed=5, dens=1.0, cols=FOAM): return L.foam(im, pts, t, seed, 7, dens, cols)
@lru_cache(16)
def base(hz, dr): im = px_tone.sky(max(60, hz + 4), 5, drift=dr); return L.ridge(im, hz, 26, 15, (K[1], K[2], K[3])).copy() if hz > 24 else im
def isw(a): return sum((a[..., :3] == c).all(-1).astype(np.uint8) * (k + 1) for k, c in enumerate(WR)) * (a[..., 3] > 0)
def topsea(t, sh):
    """위에서 내려다본 바다: 고른 잔물결 + 그림자 + 물비늘"""
    n = .5 * L._sea_at(XS * .55 + t * 5, YS * 1.0 + t * 3, 70) + .5 * L._sea_at(XS * .30 - t * 3 + 60, YS * .52 + t * 2, 79); e = L._sea_at(XS * 1.6 + t * 8, YS * 2.8 - t * 5, 75); v = (n - .5) * 1.5 + (e - .5) * .45 + .36 - .34 * sh
    a = L.steps(np.clip(v, 0, 1), (SE[0], SE[1], SE[1], SE[2]), .5); g = (n + .5 * e > .985) & (sh == 0); a[g] = SE[3]; return a
def ground(n, i, t, wind=6):
    """하늘·먼 산 + 살아 있는 바다(그림자 포함) + 3D 한 장"""
    q = K0(n, i); a = A(q); hz = int(a["hz"][1]) if "hz" in a else 330; h2 = max(-9, min(620, hz)); lay_ = PP.seq(D, q, None, max(h2, 0)); s = np.asarray(lay_); w = isw(s); sh = (w == 1).astype(np.float32)
    if h2 < 60: c = np.array(base(max(h2, 24), int(t * wind))); m = (YS > h2); c[m] = topsea(t, sh)[m]; im = Image.fromarray(c)
    else: im = L.ocean(base(h2, int(t * wind)).copy(), h2, t, 0, 70, -900, 1.0, w > 0, sh > 0)
    b = np.array(im); m = (s[..., 3] > 0) & (w == 0); b[m] = s[..., :3][m]; return Image.fromarray(b), a
def air(im, t, n=12, wind=-14): return L.dust(im, t, n, 5, 200, 600, wind, (CREAM[2], FO[2], FO[1]))
def gulls(im, t, P_):
    """갈매기: 날개 두 줄이 퍼덕인다. P_=[(x, y, 크기, 빠르기)]"""
    d = ImageDraw.Draw(im)
    for k, (x, y, r, v) in enumerate(P_):
        x = (x + v * t) % 420 - 30; y += 5 * math.sin(t * 1.7 + k); f = math.sin(t * 9 + k * 2) * r * .55
        for c, w in ((INK, 4), (FO[3], 2)): d.line([x - r, y - f, x - r * .35, y - r * .25 - f * .2, x, y, x + r * .35, y - r * .25 - f * .2, x + r, y - f], fill=c, width=w)
        d.point((x + 1, y + 1), fill=GOLD[1])
    return im
G1 = ((40, 236, 9, 16), (300, 268, 7, 13), (330, 226, 6, 15))
def drips(im, P_, t, k, seed=3, h=120):
    """배에서 쏟아지는 물: 점마다 물방울 줄기. k=0~1 세기"""
    if k <= .02: return im
    d = ImageDraw.Draw(im); rn = random.Random(seed)
    for x, y in P_:
        for _ in range(int(15 * k)):
            u = (rn.random() + t * rn.uniform(1.1, 1.7)) % 1; xx = x + rn.uniform(-9, 9) + rn.uniform(-5, 5) * u; yy = y + h * u * u + 8 * u; l = 3 + 11 * u; c = FO[rn.randrange(1, 4)]; d.line([xx, yy, xx, yy + l], fill=c, width=rn.choice((1, 2, 2)))
    return im
def ring(im, x, y, w, t, r=7, n=9, seed=5): return FM(im, [(x + w * math.cos(6.283 * k / n), y + w * .20 * math.sin(6.283 * k / n) + 2, r * (.8 + .35 * math.sin(k * 2 + t * 5))) for k in range(n)], t, seed, 1.0, FOAM)
def splash(im, x, y, u, t, k=1.0, w=60):
    for s_, q in ((-1, 1.0), (1, .85)): im = L.spray(im, x + s_ * w, y + 2, 22 * k, 118 * k * q, u * 1.55, t, 6 + s_, .20 * s_, (FO[0], FO[0], FO[1], FO[2], FO[3]))
    return im
@lru_cache(None)
def band(h, r0, r1, seed, k):
    """꼭대기를 가리는 구름 띠 RGBA(위아래 모두 뭉게뭉게), k배 확대"""
    a = L.cloud_strip(seed, h, r0, r1, (CL[0], CL[1], CL[2], CL[2]), 46, 720, 96, .10); b = L.cloud_strip(seed + 3, h, r0, r1, (CL[0], CL[0], CL[1], CL[2]), 46, 720, 30, -.12)[::-1]; o = np.concatenate([a, b], 0); return o.repeat(k, 0).repeat(k, 1)
def paste(im, s, x, y):
    x, y = int(x), int(y); q = Image.fromarray(s); im.paste(q, (x, y), q); return im

# ---------------- 장면 그림 ----------------
def rising(im, a, t, th_up, v):
    """배가 일어설 때 물: 쏟아지는 물줄기 + 꼬리 물기둥 + 거품"""
    im = drips(im, [a[f"w{k}"] for k in range(1, 9)], t, th_up); x, y = a["st"]; im = ring(im, x, y + 4, 50, t, 8 + 7 * th_up); return splash(im, x, y + 6, v, t, 1.15) if 0 < v < 1.29 else im
def s1(t):
    im, a = ground("a", fr(t, 0, 53), t); im = gulls(im, t, G1); im = rising(im, a, t, 1 - .75 * seg(t, .9, 3.2), t - 1.0); im = FM(im, [(a["tg"][0] + 10 * k - 10, a["tg"][1] + 4, 5) for k in range(5)], t, 7, .9, FOAM); return air(im, t)
def s2(t):
    im, a = ground("b", fr(t, T2, 60), t); im = FM(im, [(x, y + 2, 5) for x, y in (a[f"w{k}"] for k in range(8))], t, 5, .9, FOAM); x, y = a["tug"]; im = FM(im, [(x - 11 * k - 6, y + 4 + 4.2 * k, 6.5 - k * .5) for k in range(7)], t, 8, 1.1, FOAM); x, y = a["bo"]; im = ring(im, x, y, 30, t, 6); return gulls(im, t, ((250, 236, 10, -14), (90, 250, 8, -11)))
def s3(t):
    im, a = ground("c", fr(t, T3, 60), t); x, y = a["base"]; im = ring(im, x, y, 66, t, 5, 12); x, y = a["tug"]; im = FM(im, [(x + 9 * k - 18, y + 3, 5.5 - .3 * k) for k in range(8)], t, 8, 1.0, FOAM); x, y = a["heli"]; u = t - T3
    if u < .8: im = FM(im, [(x + 12 * k - 30, 494, 6 * (1 - u)) for k in range(6)], t, 9, 1.0, FOAM)
    return air(gulls(im, t, ((330, 300, 8, -17), (20, 330, 7, 12))), t)
def s4(t):
    u = t - T4; im, a = ground("d", fr(t, T4, 60), t); x, y = a["sb"]; im = ring(im, x, y, 34, t, 6); x, y = a["tb"]; im = ring(im, x, y, 36, t, 5); k = 1 - seg(u, .7, 1.3)
    if k > 0: im = FM(im, [(x + 40 + 13 * j, y + 2, (9 - j * .7) * k) for j in range(9)], t, 8, 1.1, FOAM)
    v = u - .95
    if 0 < v < 1.0: im = L.spray(im, x - 38, y + 4, 14, 60, v * 1.8, t, 6, -.25, (FO[0], FO[0], FO[1], FO[2], FO[3]))
    b = band(46, 9, 22, 21, 1); im = paste(im, b, -40 - 16 * u, 134 + 2 * math.sin(t * 2)); im = paste(im, band(26, 7, 16, 25, 1), -260 + 10 * u, 214); return air(gulls(im, t, ((180, 380, 9, 18), (60, 420, 7, 15))), t)
def s5(t):
    u = t - T5; im, a = ground("e", fr(t, T5, 60), t); im = gulls(im, t, ((250, 250, 11, -20), (300, 450, 9, 14))); k = in_cubic(seg(u, .08, .80)); b = band(56, 11, 26, 33, 2)
    if k < 1: im = paste(im, b[:, 260:730], -290 - 440 * k, 96 + 10 * k); im = paste(im, b[:, 700:1200], 128 + 430 * k, 110 - 8 * k); b2 = band(40, 9, 20, 37, 2); im = paste(im, b2[:, 300:760], -300 - 520 * k, 270); im = paste(im, b2[:, 760:1260], 120 + 520 * k, 292)
    im = L.cloud_row(im, 556, 30 + t * 22, 44, 40, 10, 24, (CL[0], CL[1], CL[2], CL[2]), 46, 720, 130, .08); return air(im, t)
FISH = ((120, 500, -26), (300, 430, 22), (60, 560, -20), (330, 590, 24), (200, 610, 18))
def s6(t):
    u = t - T6; i = fr(t, T6, 60); q = K0("f", i); a = A(q); s = np.asarray(PP.seq(D, q, None, 0)); hy = a["wl"][1] + 3; hz = int(max(-9, min(600, a['far'][1]))); im = base(max(hz, 24), int(t * 6)).copy(); im = L.ocean(im, hz, t, 0, 70, -900, 1.0) if 24 < hz < hy else im; hy2 = min(hy, 700)
    if hy2 < 640: im = L.under(im, hy2, t)
    b = np.array(im); al = s[..., 3] > 0; wv = hy + 2.4 * np.sin(XS / 17 + t * 1.6) + 1.6 * np.sin(XS / 7.3 - t * 2.3); up = al & (YS < wv); dn = al & (YS >= wv); b[up] = s[..., :3][up]; g = s[..., :3].astype(np.float32) @ np.array((.3, .59, .11), np.float32) / 255; dp = np.clip((YS - wv) / 420, 0, 1); ray = np.clip(np.sin((XS + (YS - wv) * .55) / 23 + math.sin(t * .3)) - .2, 0, 1) * (1 - dp)
    c = L.steps(np.clip(g * 1.35 + .02 - .22 * dp + .14 * ray, 0, 1), DEEP + (SE[2],), .45); keep = dn & (BT > .22 + .75 * dp); c[keep] = (s[..., :3] * .72 + np.array((20, 70, 90)) * .28).astype(np.uint8)[keep] // 16 * 16; b[dn] = c[dn]; ln = np.abs(YS - wv) < 1.6; b[ln] = FO[3]; ln = (YS - wv > 1.6) & (YS - wv < 4) & (BT < .6); b[ln] = FO[1]; im = Image.fromarray(b); d = ImageDraw.Draw(im)
    for k, (x, y, v) in enumerate(FISH):                                                               # 물고기 떼
        if y > hy + 26:
            for j in range(5): xx = (x + v * u + j * 13 * (1 if v > 0 else -1)) % 400 - 20; yy = y + (j % 3) * 8 + 3 * math.sin(t * 5 + j); s_ = 1 if v > 0 else -1; d.polygon([(xx - 5 * s_, yy), (xx - 9 * s_, yy - 3), (xx - 9 * s_, yy + 3)], fill=GOLD[1], outline=INK); d.ellipse([xx - 5, yy - 3, xx + 5, yy + 3], fill=GOLD[1], outline=INK); d.point((xx + 3 * s_, yy - 1), fill=INK)
    k = seg(u, 2.5, 3.6)
    if k > 0 and hy < 560: [L.bubbles(im, t, x, hy + 6, 620, int(8 + 22 * k), 40, 4 + j, 70 + 60 * k, (FO[2], FO[1], SE[2])) for j, x in enumerate((60, 180, 300))]
    return im
def s7(t):
    u = t - T7; im, a = ground("g", fr(t, T7, 68), t); k = 1 - .55 * seg(u, 1.6, 2.6); r_ = seg(u, 0, .4); im = FM(im, [(x, y + 2, (7 + 7 * k * abs(math.sin(j * 1.7 + t * 6)) * (u < 1.9)) * r_) for j, (x, y) in enumerate(a[f"f{j}"] for j in range(8)) if a["tb"][1] < y + 30], t, 5, 1.0, FOAM)
    for j in range(5):
        t0 = .10 + .28 * j; v = (u - t0) / .95; x, y = a[f"f{(j * 3 + 1) % 7}"]
        if 0 < v < 1.29: im = L.spray(im, x, y + 4, 16, 74 - 6 * j, v * 1.55, t, 6 + j, (-.2, .15)[j % 2], (FO[0], FO[0], FO[1], FO[2], FO[3]))
    x, y = a["sb"]; im = ring(im, x, y, 26, t, 6); return air(gulls(im, t, ((60, 232, 9, 20), (120, 250, 7, 22))), t)
def s8(t):
    u = t - T8; im, a = ground("h", fr(t, T8, 60), t); im = FM(im, [(x + 3, y + 2, 5 + 7 * max(0, 1 - abs(u - 1.0) * 1.4)) for x, y in (a[f"w{k}"] for k in range(9))], t, 5, 1.0 * seg(u, .5, .8), FOAM) if u > .5 else im; v = u - .74
    if 0 < v < .9: x, y = a["w4"]; im = L.debris(im, v, 46, x + 10, y, 4, spd=(80, 260), ang=(-120, 40), cols=(FO[1], FO[2], FO[3])); im = L.streaks(im, x + 10, y, -30, 170, 22, 50 + 200 * v, 90 + 330 * v, 5, (FO[2], FO[3])) if v < .28 else im
    for k in range(3):
        v = u - (1.75 + .32 * k + .38); x, y = a[f"p{k}"]
        if 0 < v < .6: im = L.debris(im, v, 24, x + 22, y + 10, 7 + k, spd=(70, 190), ang=(-90, 60), cols=(FO[1], FO[2], FO[3]))
    return gulls(im, t, ((60, 236, 11, 16), (20, 420, 9, 13)))
def s9(t):
    u = t - T9
    if t < TJ:
        im, a = ground("i", fr(t, T9, 33), t); im = FM(im, [(x, y + 2, 6) for x, y in (a[f"f{j}"] for j in range(8))], t, 5, 1.0, FOAM); v = u - .75; x, y = a["ft"]
        if 0 < v < .9: im = L.debris(im, v, 30, x, y, 4, spd=(50, 170), cols=(SMT.NM["sol"][1][1], SMT.NM["tre"][1][1], CREAM[1])); im = L.smoke(im, [(x + s_ * (22 + 60 * out_cubic(min(1, v * 1.5)) + 9 * j), y - 2, (10 - 2.2 * j) * (1 - v / .9)) for s_ in (-1, 1) for j in range(3)], 7, CL, .9, 12, t) if v < .75 else im
        if u < .5: x, y = a["st"]; im = drips(im, [(x, y)], t, .8, 4, 90)
        return air(gulls(im, t, ((320, 260, 9, -20), (40, 380, 7, 14))), t)
    v = t - TJ; im, a = ground("j", fr(t, TJ, 27), t); im = gulls(im, t - T, G1); k = seg(v, 1.2, 1.8); im = drips(im, [a[f"w{j}"] for j in range(1, 9)], t - T, k); x, y = a["st"]; im = ring(im, x, y + 4, 50, t - T, 8 + 7 * k); w = v - .48
    if 0 < w < 1.0:
        for j in (1, 3, 5, 7): x, y = a[f"w{j}"]; im = L.spray(im, x + 6, y + 6, 20, 96 - 8 * j, w * 1.7, t, 5 + j, .15, (FO[0], FO[0], FO[1], FO[2], FO[3]))
    return air(im, t - T)

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK, t1=None, hold="?"):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); on = t1 is None or t >= t1; k2 = pop(t, t1) if t1 is not None and on else 0; px.text(d, (180, 150 + k + k2), large if on else hold, c if on else L.RED, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k])
def chip(h, t, t0, s, x=22, y=462): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def big(h, x, y, s, c, sc=2): L.title(h, int(x), int(y), s, c, sc)
def o1(h, t): card(h, t, 1, -1, "항공모함을 세우면", "남산타워보다 높다?", L.RED)
def o2(h, t):
    u = t - T2; i = fr(t, T2, 60); L_ = 332.85 * ease_(seg(u, .25, 2.75)); card(h, t, 2, T2 + .1, "미 해군 니미츠급", "길이 약 333m", L.RED, T2 + 2.75, f"{int(L_)}m")
    if .3 < u: x, y = at("b", i, t, "end"); big(h, clamp(x - 34, 84, 250), clamp(y - 100, 200, 330), f"{int(round(L_))}m" if u > 2.75 else f"{int(L_)}m", GOLD[1])
    if u > 2.95: chip(h, t, T2 + 2.95, "남산타워는 몇 m일까?")
def o3(h, t):
    u = t - T3; i = fr(t, T3, 60); v = 236.7 * ease_(seg(u, .2, 2.7)); card(h, t, 3, T3 + .1, "N서울타워 탑 높이", "236.7m", L.RED, T3 + 2.7, f"{v:.1f}m")
    if u > 2.8: tag(h, at("c", i, t, "top"), (206, 206), "안테나 끝까지")
    if .7 < u: tag(h, at("c", i, t, "foot"), (20, 452), "탑 바닥부터")
def o4(h, t):
    u = t - T4; card(h, t, 4, T4 + .1, "바다에 나란히", "누가 높을까?", L.RED)
    if u > 1.1: big(h, 180, 330 + 5 * math.sin(t * 6), "?", GOLD[1], 4 if u < 1.22 else 3)
    i = fr(t, T4, 60)
    if u > 1.7: x, y = at("d", i, t, "sb"); tag(h, (x, y - 50), (20, 462), "배 333m")
    if u > 2.1: x, y = at("d", i, t, "tb"); tag(h, (x, y - 40), (196, 462), "탑 236.7m")
def o5(h, t):
    u = t - T5; i = fr(t, T5, 60); v = ease_(seg(u, 1.0, 2.0)); card(h, t, 5, T5 + .1, "배가 더 높다", "약 96m 차이", L.RED, T5 + 2.0, "얼마나?")
    if u > 1.0: x, y = at("e", i, t, "lo"); x2, y2 = at("e", i, t, "hi"); big(h, 224, (y + y2) / 2 - 20, f"+{int(round(96.15 * v))}m", GOLD[1])
    if u > 2.6: chip(h, t, T5 + 2.6, "그런데 타워 밑엔 뭐가 있지?")
def o6(h, t):
    u = t - T6; i = fr(t, T6, 60); card(h, t, 6, T6 + .1, "그런데 타워는", "어디에 서 있지?", L.RED)
    if 2.5 < u: tag(h, at("f", i, t, "mtn"), (22, 452), "물 밑에 산?")
def o7(h, t):
    u = t - T7; i = fr(t, T7, 68); a = A(K0("g", i)); R_ = max(0, min(1, (a["sb"][1] - a["tb"][1]) / max(1, a["sb"][1] - a["tt"][1]))); v = 236.7 + 243 * ease_(seg(u, .15, 1.9)); card(h, t, 7, T7 + .1, "남산까지 더하면", "해발 479.7m", L.RED, T7 + 1.95, f"{v:.1f}m")
    if u > 2.1: tag(h, at("g", i, t, "lv"), (20, 204), "타워 끝 479.7m")
    if u > 2.4: x, y = at("g", i, t, "bow"); tag(h, (x, y + 4), (20, 246), "배 333m")
    if u > 2.8: chip(h, t, T7 + 2.8, "크기 비교 더 보기는 프로필에")
def o8(h, t):
    u = t - T8; i = fr(t, T8, 60); card(h, t, 8, T8 + .1, "갑판을 쫙 펴면", "축구장 약 2.5개", L.RED, T8 + 2.75, "축구장 몇 개?")
    for k, (t0, s) in enumerate(((2.13, "1"), (2.45, "2"), (2.77, "2.5"))):
        if u > t0 and (k == 2 or u < (2.45, 2.77)[k]): x, y = at("h", i, t, f"p{k}"); big(h, clamp(x + 2, 40, 232 if u < t0 + .12 else 250), clamp(y - 22, 200, 400), s, GOLD[1], 3 if u < t0 + .12 else 2)
def o9(h, t):
    if t < TJ:
        card(h, t, 9, T9 + .1, "배를 남산에 세우면", "해발 몇 m?", L.RED)
        if t > T9 + 1.0: big(h, 66, 236 + 4 * math.sin(t * 6), "?", GOLD[1], 3)
    else: card(h, t, 9, T9 + .1, "배를 남산에 세우면", "해발 몇 m?", L.RED)
P1 = lambda t, ts, k=.05: sum(k * math.exp(-(t - a) * 9) for a in ts if t >= a)
ep.scenes = [(0, s1, lambda t: (185, 350, 1.0 + P1(t, (1.05,), .07) + .03 * seg(t, 1.2, T2)), o1), (T2, s2, lambda t: (180, 380, z(t, T2, T3, 1.0, 1.05)), o2), (T3, s3, lambda t: (180, 370, 1.0 + .03 * seg(t, T3, T4) + P1(t, (T3 + 2.7,), .03)), o3),
             (T4, s4, lambda t: (180, 370, z(t, T4, T5, 1.06, 1.0) + P1(t, (T4 + 1.0,), .04)), o4), (T5, s5, lambda t: (178, 330, 1.0 + P1(t, (T5 + 2.0,), .05) + .03 * seg(t, T5 + 2, T6)), o5), (T6, s6, lambda t: (180, 360, 1.0 + .04 * seg(t, T6 + 2.4, T7)), o6),
             (T7, s7, lambda t: (180, 370, 1.0 + P1(t, (T7 + 1.75,), .06) + .03 * seg(t, T7 + 2, T8)), o7), (T8, s8, lambda t: (180, 350, z(t, T8, T9, 1.05, 1.0) + P1(t, (T8 + .75,), .05)), o8), (T9, s9, lambda t: (180, 360, 1.0 + (P1(t, (T9 + .75,), .06) if t < TJ else P1(t, (TJ + .5,), .05))), o9)]
ep.shakes = [(1.05, 3), (T4 + 1.0, 2), (T5 + 2.0, 1), (T6 + 2.8, 1), (T6 + 3.2, 2), (T6 + 3.6, 2), (T7 + .3, 2), (T7 + .7, 2), (T7 + 1.1, 2), (T7 + 1.75, 3), (T8 + .75, 3), (T8 + 2.13, 1), (T8 + 2.45, 1), (T8 + 2.77, 2), (T9 + .75, 3), (TJ + .5, 3)]
SFX = [(0, "launch_roar"), (.05, "whoosh_rise"), (1.05, "boom"), (1.12, "hit_crunch"), (1.7, "whoosh_soft"), (2.3, "blip"), (2.9, "clank"), (T2, "whoosh_soft"), (T2 + .25, "whoosh_rise")] + [(T2 + .55 + .28 * k, "tick") for k in range(8)] + [(T2 + 2.75, "coin_get"), (T2 + 3.0, "blip_soft"), (T3, "whoosh_soft"), (T3 + .2, "launch_roar")] + [(T3 + .5 + .28 * k, "tick") for k in range(8)] + [(T3 + 2.7, "coin_get"), (T3 + 3.3, "blip_soft")]
SFX += [(T4, "whoosh_rise"), (T4 + 1.0, "boom"), (T4 + 1.15, "pop_8bit"), (T4 + 1.7, "pop_low"), (T4 + 2.1, "pop_low"), (T4 + 2.9, "tick"), (T4 + 3.4, "tick"), (T5 + .1, "whoosh_rise"), (T5 + .6, "zap"), (T5 + 1.05, "tick"), (T5 + 1.3, "tick"), (T5 + 1.55, "tick"), (T5 + 1.8, "tick"), (T5 + 2.0, "jingle_up"), (T5 + 2.65, "blip_soft"), (T5 + 3.3, "blip"), (T6, "whoosh_soft"), (T6 + .5, "buzz_down"), (T6 + 1.4, "blip_soft"), (T6 + 2.0, "radar_ping"), (T6 + 2.55, "pop_low"), (T6 + 2.8, "launch_roar"), (T6 + 3.3, "whoosh_rise")]
SFX += [(T7, "launch_roar"), (T7 + .3, "hit_crunch"), (T7 + .7, "hit_crunch"), (T7 + 1.1, "hit_crunch"), (T7 + 1.75, "boom"), (T7 + 1.95, "fanfare_short"), (T7 + 2.8, "coin_get"), (T7 + 3.4, "blip"), (T7 + 4.0, "blip_soft"), (T8, "whoosh_rise"), (T8 + .75, "boom"), (T8 + .95, "whoosh_soft"), (T8 + 1.5, "tick"), (T8 + 2.13, "pop_low"), (T8 + 2.45, "pop_low"), (T8 + 2.77, "coin_get"), (T8 + 3.35, "pop_8bit"), (T8 + 3.7, "tick"), (T9, "whoosh_rise"), (T9 + .75, "boom"), (T9 + 1.1, "pop_8bit"), (T9 + 1.7, "blip"), (TJ, "whoosh_soft"), (TJ + .5, "boom"), (TJ + 1.2, "whoosh_rise")]
SFX.sort()
def frame(t):
    out = ep.frame(t); return px.dissolve(out, ep.frame(0), seg(t, T - .10, T)) if t > T - .10 else out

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
