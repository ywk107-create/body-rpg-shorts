"""MD155 전차 잠수도하(병기 해부, 픽셀 v3, 36초, 맑은 낮 톤). 3D = mil/assets_px_ford.py → out/MD155/px3. 부대 표지·장소 없음, 스노클 굵기·차내·공기 길은 개략.
흐름: 강둑을 달려 풍덩 → 강바닥을 달리는 K2와 4.1m 눈금 → 뜨는 장갑차 밑으로 → 포탑까지 잠김 → 숨 참는 승무원 "?" → 수면 위 굵은 통에서 고개 쏙 → 단면: 공기가 통을 타고 사람과 엔진까지 → 포구 앞 물고기 → 수룡에 실린 전차, 다음 전차가 풍덩(첫 장면)
사용은 mil/px_template.py와 같다"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_fd_mat as FMT; FMT.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 36.0; BGM = "ocean"
ep = Ep(ID, T, D, colors=60); A = ep.anc
T2, T3, T4, T5, T6, T7, T8, T9 = 3.5, 7.5, 11.5, 15.5, 19.5, 23.5, 28.0, 32.0; TJ = T - 1.6; F = 15
@lru_cache(None)
def have(n, i):
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
fr = lambda t, t0, n, fps=F: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
ease_ = lambda q: q * q * (3 - 2 * q)
# 강물색: 위에서 본 물 / 흰 거품 / 물속(깊은 곳 → 수면 가까이)
SE = ((22, 78, 104), (36, 114, 138), (70, 156, 170), (156, 214, 210)); FO = ((116, 192, 200), (192, 228, 226), (238, 246, 238), (255, 255, 250)); DEEP = ((14, 52, 78), (20, 72, 100), (30, 98, 126), (48, 128, 150), (86, 164, 178))
px_tone.KEEP.update(SE + FO + DEEP); L.Q = SE
WR = L.RAMP["water"]; FOAM = FO; TN = np.array((38, 120, 146), np.float32)
def FM(im, pts, t, seed=5, dens=1.0): return L.foam(im, pts, t, seed, 7, dens, FOAM)
@lru_cache(16)
def base(hz, dr, rd=1): im = px_tone.sky(max(60, hz + 4), 5, drift=dr); return L.ridge(im, hz, 26, 15, (K[1], K[2], K[3])).copy() if rd else im.copy()
def isw(a): return sum((a[..., :3] == c).all(-1).astype(np.uint8) * (k + 1) for k, c in enumerate(WR)) * (a[..., 3] > 0)
def ground(n, i, t):
    """하늘 + 살아 있는 강물 + 3D 한 장 + 물에 닿은 자리마다 거품"""
    q = K0(n, i); a = A(q); hz = int(max(60, min(600, a["hz"][1]))); s = np.asarray(PP.seq(D, q, None, hz)); w = isw(s); sh = w == 1; im = L.ocean(base(hz, int(t * 5)).copy(), hz, t, 0, 70, -900, 1.0, w > 0, sh); b = np.array(im); m = (s[..., 3] > 0) & (w == 0); b[m] = s[..., :3][m]
    e = np.zeros_like(m); n_ = L.fbm((XS + t * 20) / 7, YS / 3, 5, 3)
    for k in range(1, 6): e[k:] |= m[:-k] & (n_[k:] > .30 + .055 * k)
    e &= w > 0; b[e] = L.steps(np.clip((n_ - .3) * 2.2, 0, 1), FOAM, .5)[e]; return Image.fromarray(b), a
def air(im, t, n=12, wind=-14): return L.dust(im, t, n, 5, 200, 600, wind, (CREAM[2], FO[2], FO[1]))
def splash(im, x, y, u, t, k=1.0, w=40, h=120):
    for s_, q in ((-1, 1.0), (1, .85)): im = L.spray(im, x + s_ * w, y + 3, 24 * k, h * k * q, u, t, 6 + s_, .22 * s_, (FO[0], FO[0], FO[1], FO[2], FO[3]))
    return im
def flip(a): return {k: (359 - v[0], v[1]) if len(v) == 2 else (359 - v[0], v[1], *v[2:]) for k, v in a.items()}
def uw(n, i, t, hy=None, dry=None, fl=False, deep=1.0):
    """물을 잘라 본 장면: 수면 위는 하늘, 아래는 물빛 + 비스듬한 빛줄기 + 모랫바닥에 어른거리는 빛. dry(a)=물이 안 든 자리(차 안) 다각형들"""
    q = K0(n, i); a = A(q); s = np.asarray(PP.seq(D, q, None, 0))
    if fl: a = flip(a); s = s[:, ::-1]
    hy = a["wl"][1] if hy is None else hy; hy = min(hy, 640); wv = hy + 2.2 * np.sin(XS / 17 + t * 1.6) + 1.5 * np.sin(XS / 7.3 - t * 2.3); u = YS - wv; un = u >= 0; dp = np.clip(u / 330, 0, 1)
    im = base(int(clamp(hy, 60, 600)), int(t * 5)) if hy > 0 else Image.new("RGB", (W, H)); b = np.array(im); ry = np.clip(np.sin((XS + u * .55) / 23 + math.sin(t * .3) + 3 * L.fbm((XS + u * .55) / 60, XS * 0 + t * .12, 4)) - .1, 0, 1) * (1 - dp * .8)
    v = .84 - .62 * dp * deep + .20 * ry + .10 * (L.fbm(XS / 30 + t * .4, YS / 11, 7) - .5); c = L.steps(np.clip(v, 0, 1), DEEP, .55); b[un] = c[un]; al = s[..., 3] > 0; up = al & ~un; b[up] = s[..., :3][up]
    dn = al & un; g = s[..., :3].astype(np.float32); lum = g.mean(-1); ca = L.fbm((XS + t * 9) / 11, (YS * 2.2 - t * 7) / 11, 12, 3); ca = np.abs(ca - .5) < .035; k = (.17 + .28 * dp)[..., None]; g = g * (1 - k) + TN * k * (.55 + .75 * lum[..., None] / 200); g = g * (1 + .20 * (ry > .45))[..., None]; g[ca & (lum > 84)] *= 1.22
    g = np.clip(g, 0, 255) // 10 * 10
    if dry is not None:
        mk = Image.new("1", (W, H)); dr = ImageDraw.Draw(mk); [dr.polygon([(359 - 0, 0)] if 0 else P, fill=1) for P in dry(a)]; mk = np.asarray(mk); g[mk] = s[..., :3][mk]; b[mk & al] = s[..., :3][mk & al]; dn = dn | (mk & al)
    b[dn] = g.astype(np.uint8)[dn]
    if hy > 0: b[(np.abs(u - .8) < 1.4) & ~(al & (u < 0))] = FO[3]; b[(u > 2) & (u < 5) & (BT < .55)] = FO[1]
    return Image.fromarray(b), a
def bub(im, t, x, y, y1, n=14, w=9, seed=4, sp=80): return L.bubbles(im, t, x, y, y1, n, w, seed, sp, (FO[2], FO[1], DEEP[4])) if y1 < y else im
def motes(im, t): return L.dust(im, t, 26, 9, 200, 620, -9, (FO[0], DEEP[4], FO[1]))

# ---------------- 장면 그림 ----------------
def dive(n, i, t, u):
    """u=첫 장면 시각. 코가 물에 닿으면 큰 물보라, 잠기면서 물결 고리"""
    im, a = ground(n, i, t); x, y = a["wn"]; xt, yt = a["wt"]
    if u > .28: im = splash(im, clamp(x, 60, 300), y, (u - .28) * 1.35, t, 1.15, 34, 150)
    if u > .95: im = splash(im, clamp(xt + 20, 60, 300), yt, (u - .95) * 1.6, t, .85, 46, 120)
    if u > .5: r = 46 + 34 * min(1, (u - .5)); im = FM(im, [(xt + 10 + r * math.cos(k * .7), yt + 6 + r * .24 * math.sin(k * .7), 6 + 2 * math.sin(k * 2 + t * 5)) for k in range(9)], t, 5, clamp(1.5 - .28 * u, .5, 1))
    if u > 1.6: im = bub(im, t, xt - 38, yt + 22, yt - 4, 12, 26, 6, 30)
    return air(im, t)
def s1(t): return dive("a", fr(t, 0, 53), t, t)
def s2(t):
    im, a = uw("b", fr(t, T2, 60), t); x, y = a["rear"]; im = bub(im, t, x - 8, y, a["wl"][1] + 4, 22, 12, 4, 95); d = ImageDraw.Draw(im); u = t - T2; k = ease_(seg(u, .9, 2.3)); gx, gy = a["g0"]; gy1 = gy + (a["g1"][1] - gy) * k                       # 강바닥에서 수면까지 자라는 치수선
    if k > 0:
        X = int(gx - 20); d.line([X, gy, X, gy1], fill=INK, width=5); d.line([X, gy, X, gy1], fill=GOLD[1], width=3); [d.line([X - 7, q, X + 7, q], fill=INK, width=5) for q in (gy, gy1)]; [d.line([X - 6, q, X + 6, q], fill=GOLD[1], width=3) for q in (gy, gy1)]
    return motes(im, t)
def s3(t):
    im, a = uw("c", fr(t, T3, 60), t); x, y = a["rear"]; im = bub(im, t, x - 8, y, a["wl"][1] + 4, 22, 12, 4, 95); hy = a["wl"][1]; x0, x1 = sorted((a["a0"][0], a["a1"][0])); im = FM(im, [(x0 - 6 + (x1 - x0 + 34) * k / 8, hy + 2, 3.5 + 1.5 * math.sin(t * 6 + k)) for k in range(9)], t); return motes(im, t)
def s4(t):
    im, a = uw("d", fr(t, T4, 60), t); u = t - T4; hy = a["wl"][1]; x, y = a["eng"]
    if y > hy + 8: im = bub(im, t, x, y, hy + 4, 26, 26, 4, 110)
    im = FM(im, [(a["sb"][0] + (k - 4) * 22, hy + 1, 3 + 1.6 * math.sin(t * 7 + k)) for k in range(9)], t)
    v = u - 1.15
    if 0 < v < 1.6: im = splash(im, a["sb"][0], hy, v * 1.35, t, .8, 40, 96)
    return motes(im, t)
def s5(t):
    im, a = uw("k", fr(t, T5, 60), t, None, dryg0, True, .8); d = ImageDraw.Draw(im)
    for j, n in enumerate(("cm", "gn")):                                             # 볼 부풀린 숨: 땀방울과 몽글몽글한 김
        x, y = a[n]
        for q in range(3): p = (t * .9 + q / 3 + j * .2) % 1; r = 2 + 3 * p; X, Y = x + (18 if q % 2 else -18) + 6 * math.sin(t * 4 + q), y + 14 - 26 * p; d.polygon([(X, Y - r - 2), (X - r * .7, Y + 1), (X + r * .7, Y + 1)], fill=(92, 220, 240)); d.ellipse([X - r * .7, Y - r * .4, X + r * .7, Y + r], fill=(92, 220, 240), outline=INK)
    im = bub(im, t, a["ti"][0] - 60, a["ti"][1] - 4, a["wl"][1] + 6, 12, 40, 4, 70); return motes(im, t)
def s6(t):
    u = t - T6; im, a = ground("f", fr(t, T6, 60), t); x, y = a["wl"]; w_ = 34 + 10 * seg(u, 0, 3); im = FM(im, [(x + 4 - k * 15, y + 3 + k * 1.2 + 2 * math.sin(k + t * 4), 6.5 - .55 * k) for k in range(9)], t, 5, .95); xb, yb = a["wb"]; im = FM(im, [(xb - k * 9, yb + 1, 3 - .3 * k) for k in range(6)], t, 7, .9); im = bub(im, t, x - 48, y + 48, y + 14, 14, 30, 6, 34)
    v = u - 2.18
    if 0 < v < .7: xx, yy = a["top"]; im = L.streaks(im, xx, yy - 20, -90, 200, 16, 30 + 80 * v, 50 + 150 * v, 5, (CREAM[2], GOLD[1])) if v < .28 else im; im = L.debris(im, v, 16, xx, yy, 6, (50, 150), cols=(FO[3], FO[1], GOLD[1]))
    return air(im, t)
dryg0 = lambda a: [[tuple(a[f"k{k}"][:2]) for k in range(13)]]
def dryg(a): return [[tuple(a[f"k{k}"][:2]) for k in range(13)], [tuple(a[k][:2]) for k in ("ti", "tj", "tk", "tl")]]
def s7(t):
    u = t - T7; im, a = uw("g", fr(t, T7, 68), t, None, dryg, True, .8); x, y = a["eng"]; k = ease_(seg(u, 1.9, 2.5))
    if k > 0: r = 22 + 4 * math.sin(t * 18); im = L.streaks(im, x, y + 12, 0, 360, int(16 * k), r + 16, r + 34 * k + 10, int(t * 12), (GOLD[1], K[5]))
    im = bub(im, t, a["k11"][0] - 8, a["k11"][1], a["wl"][1] + 4, int(8 + 18 * k), 10, 4, 95); xt, yt = a["top"]; d = ImageDraw.Draw(im)
    for j in range(7):                                                              # 통 입구로 빨려드는 바람
        p = (t * 1.3 + j / 7) % 1; an = math.radians(-165 + 25 * j); r = 48 * (1 - p) + 5; X, Y = xt + r * math.cos(an), yt - 2 + r * .8 * math.sin(an); X2, Y2 = xt + (r + 8) * math.cos(an), yt - 2 + (r + 8) * .8 * math.sin(an); d.line([X, Y, X2, Y2], fill=FO[3] if j % 2 else (92, 220, 240), width=2)
    return motes(im, t)
def s8(t):
    u = t - T8; im, a = uw("h", fr(t, T8, 60), t, deep=.8); x, y = a["muz"]
    if u > 1.7: im = bub(im, t, x + 5, y, 200, 12, 7, 4, 90)
    v = u - 2.5
    if 0 < v < .9: im = L.airbub(im, [(x + 8 + 34 * v * math.cos(k * 1.3), y - 6 - 90 * v + 12 * math.sin(k * 2.1), 7 - 5 * v + k % 3) for k in range(8)], t, (FO[0], FO[2], FO[3]))
    return motes(im, t)
def s9(t):
    if t >= TJ: return dive("j", fr(t, TJ, 24), t - T, t - T)
    u = t - T9; im, a = ground("i", fr(t, T9, 36), t); d = ImageDraw.Draw(im); rn = random.Random(6); w = isw(np.asarray(PP.seq(D, K0("i", fr(t, T9, 36)), None, int(max(60, min(600, a["hz"][1])))))) > 0
    for _ in range(46):                                                              # 거센 물살: 비스듬히 흐르는 흰 줄
        x0, y0 = rn.uniform(-60, 420), rn.uniform(-40, 330); v = rn.uniform(150, 260); q = (y0 + v * t * .55) % 340; y = 300 + q; x = (x0 - v * t * .55) % 480 - 60; l = 8 + q * .10
        if 0 <= int(x) < W and 0 <= int(y) < H and w[int(y), int(x)]: d.line([x, y, x - l, y + l * .62], fill=FO[2] if rn.random() < .5 else FO[1], width=rn.choice((1, 2)))
    im = FM(im, [(a[f"w{k}"][0], a[f"w{k}"][1] + 2 + 2 * math.sin(t * 6 + k), 5.5) for k in range(10)], t); im = FM(im, [(a[f"b{k}"][0] + 3, a[f"b{k}"][1] + 2, 5) for k in range(9)], t, 8); return air(im, t)

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK, t1=None, hold="?"):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); on = t1 is None or t >= t1; k2 = pop(t, t1) if t1 is not None and on else 0; px.text(d, (180, 150 + k + k2), large if on else hold, c if on else L.RED, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k][:2])
def atf(n, i, t, k): x, y = A(K0(n, i))[k][:2]; return ep.at(t, 359 - x, y)
def chip(h, t, t0, s, x=22, y=462): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def big(h, x, y, s, c, sc=2): L.title(h, int(x) + (4 * sc if "m" in s else 0), int(y), s + " " if "m" in s else s, c, sc)   # 'm'이 이어지면 글자 폭이 실제보다 좁게 재져 끝이 잘린다 → 빈칸 하나로 여유
def o1(h, t):
    card(h, t, 1, -1, "전차가 강물 속으로", "그대로 들어간다?", L.RED)
    if .36 < t < 1.35: big(h, 132, 394 - 4 * out_cubic(seg(t, .36, .9)), "풍덩!", CREAM[2], 4 if t < .46 else 3)
    if t > 2.0: big(h, 132, 420, "사라졌다?", GOLD[1], 2)
def o2(h, t):
    u = t - T2; v = 4.1 * ease_(seg(u, .9, 2.3)); card(h, t, 2, T2 + .1, "K2 전차 잠수도하", "수심 4.1m까지", L.RED, T2 + 2.3, f"{v:.1f}m")
    if u > .6: big(h, 126, 392, f"{v:.1f}m", GOLD[1], 4 if 2.3 < u < 2.42 else 3)
def o3(h, t):
    u = t - T3; i = fr(t, T3, 60); card(h, t, 3, T3 + .1, "뜨는 장갑차와 달리", "잠겨서 간다", L.RED, T3 + 1.7, "전차는 어떻게?")
    if .5 < u < 3.7: tag(h, at("c", i, t, "apc"), (206, 200), "뜨는 장갑차")
    if u > 1.7: tag(h, at("c", i, t, "tur"), (24, 412), "K2는 강바닥으로")
    if u > 2.6: chip(h, t, T3 + 2.6, "안에 탄 사람은 괜찮을까?")
def o4(h, t):
    u = t - T4; i = fr(t, T4, 60); card(h, t, 4, T4 + .1, "높이 2.4m 전차가", "포신까지 잠긴다", L.RED, T4 + 2.0, "꼬르륵…")
    if .5 < u < 2.0: big(h, 84, 412, "2.4m", CREAM[2], 2)
    if u > 2.0: big(h, 150, 412, "2.4m<4.1m", GOLD[1], 2)
def o5(h, t):
    u = t - T5; i = fr(t, T5, 60); card(h, t, 5, T5 + .1, "그럼 안에 탄 사람은", "숨을 어떻게 쉴까?", L.RED)
    if u > 1.0: x, y = atf("k", i, t, "cm"); big(h, clamp(x, 50, 250), max(200, y - 62 + 4 * math.sin(t * 7)), "?", GOLD[1], 4 if u < 1.12 else 3)
    if u > 1.9: x, y = atf("k", i, t, "gn"); big(h, clamp(x, 50, 262), max(200, y - 52 + 4 * math.sin(t * 7 + 1)), "?", CREAM[2], 3 if u < 2.02 else 2)
    if u > .4: big(h, 92, 420, "흡!", CREAM[2], 3 if u < .52 else 2)
def o6(h, t):
    u = t - T6; i = fr(t, T6, 60); card(h, t, 6, T6 + .1, "물 위에 남은 굵은 통", "저건 뭘까?", L.RED)
    if .7 < u < 2.15: big(h, 84, 404, "굴뚝?", CREAM[2], 2)
    if u > 2.3: big(h, 84, 390, "쏙!", GOLD[1], 4 if u < 2.42 else 3)
def o7(h, t):
    u = t - T7; i = fr(t, T7, 68); card(h, t, 7, T7 + .1, "정답은 스노클", "사람도 엔진도 숨 쉰다", L.RED, T7 + 2.0, "통 속으로 뭐가?")
    if .35 < u: tag(h, atf("g", i, t, "ti"), (24, 214), "스노클")
    if u > 1.0 and u < 3.0: tag(h, atf("g", i, t, "crew"), (196, 214), "승무원")
    if u > 2.0: tag(h, atf("g", i, t, "eng"), (24, 440), "엔진")
    if u > 3.0: chip(h, t, T7 + 3.0, "신기한 원리 더 보기는 프로필에", 100, 462)
def o8(h, t):
    u = t - T8; i = fr(t, T8, 60); card(h, t, 8, T8 + .1, "대신 물속에선", "포를 못 쓴다", L.RED, T8 + 1.7, "못 하는 게 하나?")
    if u > 1.7: big(h, 122, 410, "사격 X", L.RED, 3 if u < 1.82 else 2)
def o9(h, t):
    u = t - T9; card(h, t, 9, T9 + .1, "물살이 세면 '수룡'이", "태워서 건넌다", L.RED) if t < TJ else card(h, t, 9, TJ, "다음 전차도", "그대로 풍덩!", L.RED)
    if .4 < u and t < TJ: tag(h, at("i", fr(t, T9, 36), t, "rg"), (24, 452), "물에 뜨는 다리 장비")
P1 = lambda t, ts, k=.05: sum(k * math.exp(-(t - a) * 9) for a in ts if t >= a)
ep.scenes = [(0, s1, lambda t: (190, 360, 1.03 + P1(t, (.34, .98), .06) + .05 * seg(t, 1.6, T2)), o1), (T2, s2, lambda t: (190, 340, z(t, T2, T3, 1.0, 1.05) + P1(t, (T2 + 2.3,), .05)), o2), (T3, s3, lambda t: (180, 340, 1.0 + .05 * seg(t, T3, T4) + P1(t, (T3 + 1.7,), .04)), o3),
             (T4, s4, lambda t: (180, 340, z(t, T4, T5, 1.05, 1.0) + P1(t, (T4 + 1.15, T4 + 2.0), .04)), o4), (T5, s5, lambda t: (190, 360, 1.0 + P1(t, (T5 + 1.5,), .04) + .05 * seg(t, T5, T6)), o5), (T6, s6, lambda t: (190, 340, 1.0 + P1(t, (T6 + 2.2,), .07) + .02 * seg(t, T6, T7)), o6),
             (T7, s7, lambda t: (180, 340, z(t, T7, T8, 1.0, 1.05) + P1(t, (T7 + 2.0,), .06)), o7), (T8, s8, lambda t: (180, 340, 1.0 + .05 * seg(t, T8, T9) + P1(t, (T8 + 1.7,), .05)), o8), (T9, s9, lambda t: (180, 350, z(t, T9, TJ, 1.0, 1.05)) if t < TJ else (190, 360, 1.03), o9)]
ep.shakes = [(.34, 3), (.98, 3), (T2 + 2.3, 2), (T3 + 1.7, 2), (T4 + 1.15, 2), (T4 + 2.0, 3), (T6 + 2.2, 2), (T7 + 2.0, 3), (T8 + 1.7, 2)]
SFX = [(0, "launch_roar"), (.02, "whoosh_rise"), (.34, "boom"), (.38, "hit_crunch"), (.98, "boom"), (1.5, "whoosh_soft"), (2.05, "pop_8bit"), (2.6, "pop_low"), (3.0, "blip_soft"), (T2, "whoosh_soft"), (T2 + .4, "pop_low")] + [(T2 + .95 + .22 * k, "tick") for k in range(6)] + [(T2 + 2.3, "coin_get"), (T2 + 2.9, "pop_low"), (T2 + 3.4, "blip_soft")]
SFX += [(T3, "whoosh_soft"), (T3 + .5, "blip"), (T3 + 1.0, "pop_low"), (T3 + 1.7, "boom"), (T3 + 2.1, "pop_low"), (T3 + 2.6, "blip_soft"), (T3 + 3.2, "pop_low"), (T4, "whoosh_rise"), (T4 + .5, "pop_low"), (T4 + 1.15, "hit_crunch"), (T4 + 1.6, "pop_low"), (T4 + 2.0, "boom"), (T4 + 2.8, "pop_low"), (T4 + 3.4, "blip_soft")]
SFX += [(T5, "whoosh_soft"), (T5 + .5, "blip"), (T5 + 1.0, "pop_low"), (T5 + 1.5, "pop_8bit"), (T5 + 2.1, "pop_low"), (T5 + 2.7, "blip_soft"), (T5 + 3.3, "pop_low"), (T6, "whoosh_soft"), (T6 + .7, "pop_8bit"), (T6 + 1.3, "blip_soft"), (T6 + 1.8, "whoosh_rise"), (T6 + 2.2, "coin_get"), (T6 + 2.8, "pop_8bit"), (T6 + 3.4, "blip")]
SFX += [(T7, "whoosh_soft"), (T7 + .35, "whoosh_rise"), (T7 + .8, "tick"), (T7 + 1.0, "blip"), (T7 + 1.4, "tick"), (T7 + 1.7, "tick"), (T7 + 2.0, "launch_roar"), (T7 + 2.05, "jingle_up"), (T7 + 3.0, "coin_get"), (T7 + 3.6, "blip_soft"), (T7 + 4.1, "pop_low"), (T8, "whoosh_soft"), (T8 + .5, "pop_low"), (T8 + 1.1, "pop_low"), (T8 + 1.7, "buzz_down"), (T8 + 2.5, "pop_8bit"), (T8 + 3.0, "pop_low"), (T8 + 3.5, "blip_soft")]
SFX += [(T9, "launch_roar"), (T9 + .4, "blip"), (T9 + .9, "whoosh_soft"), (T9 + 1.4, "clank"), (T9 + 1.9, "whoosh_soft"), (TJ, "whoosh_rise"), (TJ + .1, "launch_roar"), (TJ + .8, "blip"), (TJ + 1.2, "whoosh_soft")]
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
