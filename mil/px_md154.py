"""MD154 SR-71은 왜 땅에서 기름이 샐까(병기 해부, 픽셀 v3, 36초, 노을 톤). 3D = mil/assets_px_sr71.py → out/MD154/px3. 부대 표지·번호 없음, 이음매 단면·기름방울 크기는 개략.
흐름: 방울이 첨벙 → 마하 3+ 순항 → 양동이 든 정비사 "왜?" → 설계도에 '정상' 도장 쾅 → 코끝부터 달아오름 → 뜨거운 판이 쭈욱 → 단면: 데워진 판이 늘어나 틈이 꽉 → 급유하러 속도를 줄이니 식어서 또 샘 → 착륙해 식고 다시 방울, 첫 장면
사용은 mil/px_template.py와 같다"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
from px_kit3 import *
import px_ppl as PP, px_sr_mat as SMT; SMT.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 36.0; BGM = "recon"
ep = Ep(ID, T, D, colors=56); A = ep.anc
T2, T3, T4, T5, T6, T7, T8, T9 = 3.5, 7.5, 11.5, 15.5, 19.5, 23.5, 28.0, 32.0; TJ = T - 1.6; F = 15
@lru_cache(None)
def have(n, i):
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
fr = lambda t, t0, n, fps=F: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
ease_ = lambda q: q * q * (3 - 2 * q)
FU = SMT.NM["fuel"][1]
@lru_cache(16)
def base(hz, dr, rd=1): im = L.sky(hz, 5, drift=dr).copy(); return L.ridge(im, hz, 26, 15, (K[1], K[2], K[3])) if rd else im
def ground(n, i, t):
    q = K0(n, i); a = A(q); hz = int(max(60, min(600, a["hz"][1]))); im = base(hz, int(t * 5)).copy(); s = PP.seq(D, q, None, hz); im.paste(s, (0, 0), s); return im, a
def air(im, t, n=18, wind=-18, y0=200): return L.dust(im, t, n, 5, y0, 610, wind, (K[3], K[4], CREAM[1]))
def glow(im, a, r=26, k=1.0, t=0, both=True):
    """노즐 뒤 불빛이 번진다"""
    for e in ("eL", "eR"): x, y = a[e]; im = L.fire(im, [(x - 2, y, r * k, r * .55 * k, 0)], 3, 9, t=t, heat=.8)
    return im
def axis(a):
    """기체 앞뒤 자리: 코끝 1 → 꼬리 0"""
    n, q = np.array(a["nose"]), np.array(a["tail"]); d = n - q; return ((XS - q[0]) * d[0] + (YS - q[1]) * d[1]) / max(1, d @ d)
def hotbird(s, a, front, top=1.0, t=0):
    """코끝부터 front(0~1)까지 달아오른 겉면"""
    s = np.array(s); x = axis(a); n = L.fbm(XS / 17 + t * 1.2, YS / 11, 8) - .5; h = np.clip((front * 1.35 - (1 - x)) * 3.2, 0, 1) * (.50 + .52 * np.clip(x, 0, 1) ** 1.5) * top + n * .30 * (front > .02); return Image.fromarray(SMT.heat(s, np.clip(h, 0, 1), L))
def wind(im, t, sp=900, n=26, seed=3, ang=0.0, cols=(K[4], CREAM[1], K[3]), y0=196, y1=600, ln=(30, 120)):
    """휙휙 지나가는 바람 줄"""
    d = ImageDraw.Draw(im); rn = random.Random(seed); s_ = math.tan(math.radians(ang))
    for _ in range(n): y = rn.uniform(y0, y1); l = rn.uniform(*ln); v = sp * rn.uniform(.7, 1.3); x = 520 - (rn.uniform(0, 900) + v * t) % 900; d.line([x, y + s_ * (x - 180), x + l, y + s_ * (x + l - 180)], fill=rn.choice(cols), width=rn.choice((1, 1, 2)))
    return im

# ---------------- 장면 그림 ----------------
def leak(n, i, t):
    im, a = ground(n, i, t); return air(im, t)
def s1(t): return leak("a", fr(t, 0, 53), t)
def clouds(im, hz, dx, t): return L.cloudsea(im, hz, dx, 20, True, 0)
def s2(t):
    u = t - T2; i = fr(t, T2, 60); q = K0("c", i); a = A(q); sp = 260 + 620 * ease_(seg(u, .2, 1.8)); dx = 260 * u + 310 * max(0, u - .2) ** 2 * .6; im = clouds(base(372, int(dx * .05), 0).copy(), 372, dx, t); im = wind(im, t, sp * 1.6, int(12 + 26 * seg(u, .3, 1.8)), 7, 5); s = PP.seq(D, q, None, 330); k = seg(u, 1.3, 2.3); s = hotbird(s, a, .28 * k, .5, t); im = glow(im, a, 20, 1, t); im.paste(s, (0, 0), s)
    return im
def s3(t): im, a = ground("d", fr(t, T3, 60), t); return air(im, t)
def s4(t):
    u = t - T4; im, a = ground("k", fr(t, T4, 60), t); x, y = a["st"]
    if u >= 1.42:                                                                   # 도장 자국: 거친 빨간 테두리(글자는 고정층)
        d = ImageDraw.Draw(im); q = 5 * math.exp(-(u - 1.42) * 9); d.rectangle([x - 60, y - 29, x + 60, y + 29], fill=CREAM[1]) if u > 1.95 else None; [d.rectangle([x - 60 - q - k, y - 29 - q - k, x + 60 + q + k, y + 29 + q + k], outline=L.RED if k % 4 else INK) for k in range(5)] if u > 1.95 else None
        if u < 2.1: v = u - 1.42; im = L.streaks(im, x, y, 0, 360, 24, 44 + 120 * v, 70 + 200 * v, 5, (CREAM[2], GOLD[1])) if v < .25 else im; im = L.debris(im, v, 20, x, y, 6, (60, 170), cols=(K[5], CREAM[2], GOLD[1]))
    return air(im, t)
def s5(t):
    u = t - T5; i = fr(t, T5, 60); q = K0("e", i); a = A(q); im = clouds(base(250, int(t * 30), 0).copy(), 250, 500 * u + 900, t); im = wind(im, t, 1300, 34, 9, 16, (K[4], K[5], CREAM[1])); s = hotbird(PP.seq(D, q, None, 330), a, ease_(seg(u, .25, 2.6)), 1, t); m = np.asarray(s)[..., 3] > 0; k = seg(u, .8, 2.6)
    if k > 0: im = L.sheath(im, m, t, .55 * k, 13, 26, (E[1], L.RED, K[4], K[5], CREAM[2]))
    im.paste(s, (0, 0), s); x, y = a["nose"]; im = L.streaks(im, x - 6, y - 4, 205, 60, int(16 * k), 6, 60, int(t * 15), (K[5], K[4])) if k > .1 else im
    h = PP.seq(D, K0("th", i), None, 330); h = h.crop((112, 124, 226, 552)).resize((66, 248), 0); h2 = Image.new("RGBA", h.size); dx = int(-70 * (1 - out_cubic(seg(u, .1, .5)))); im.paste(h, (18 + dx, 214), h); return im
def s6(t):
    u = t - T6; i = fr(t, T6, 60); a = A(K0("m", i)); im = clouds(base(200, int(t * 40), 0).copy(), 200, 520 * u + 500, t); im = wind(im, t, 1200, 24, 11, 8, (K[3], K[4], CREAM[1]), 200, 600); s = np.array(PP.seq(D, K0("m", i), None, 330)); k = ease_(seg(u, .15, 2.4)); n = L.fbm(XS / 23, YS / 15 - t * 1.3, 8) - .5; e = np.clip(1 - np.abs(XS - 180) / 260, 0, 1)
    h = np.clip(k * (.62 + .55 * e) + n * .30 * (k > .03), 0, 1); s = SMT.heat(s, h, L, ("tia", "tib", "silv") if "silv" in SMT.NM else ("tia", "tib")); S_ = Image.fromarray(s)
    if k > .1: x, y = a["gp"]; im = L.sheath(im, s[..., 3] > 0, t, .35 * k, 8, 18, (E[1], L.RED, K[4], K[5], CREAM[2]))
    im.paste(S_, (0, 0), S_)
    if k > .3:                                                                      # 판 끝에서 피어오르는 열기
        for q in ("eL", "eR"): x, y = a[q]; im = L.fire(im, [(x + 4 * math.sin(t * 5 + j), y - 16 - 26 * j, 12 - 3 * j, 8, 0) for j in range(2)], 5, 8, t=t, heat=.55 * k)
    return im
def s7(t):
    u = t - T7; i = fr(t, T7, 68); q = K0("g", i); a = A(q); im = clouds(base(520, int(t * 40), 0).copy(), 470, 420 * u + 300, t); im = wind(im, t, 1000, 22, 11, 0, (K[3], K[4], CREAM[1]), 380, 600); s = np.array(PP.seq(D, q, None, 330)); c = s[..., :3].astype(int)
    # 연료: 천천히 흐르는 물결 무늬
    m = (c == SMT.NM["fueld"][1][1]).all(-1) | (c == SMT.NM["fueld"][1][0]).all(-1) | (c == SMT.NM["fueld"][1][2]).all(-1); w = L.fbm((XS + 9 * np.sin(YS / 13 + t * 2)) / 40 + t * .35, YS / 9 - t * .2, 6); dp = np.clip((YS - 200) / 200, 0, 1); s[m, :3] = L.steps(np.clip((w - .5) * 1.0 + .60 - .40 * dp, 0, 1), SMT.NM["fueld"][1] + (FU[1], FU[2]), .5)[m]
    k = .22 + .78 * ease_(seg(u, .55, 2.5))
    for jn, sg in (("joint", 1), ("joint2", -1)): q3 = SMT.NM[jn][1]; j = np.logical_or.reduce([(c == q).all(-1) for q in q3]); hat = ((XS + sg * YS).astype(int) % 8 < 1) & j; s[j & ~hat, :3] = q3[1]; s[hat, :3] = q3[0]
    n = L.fbm(XS / 21, YS / 13 - t * 1.6, 8) - .5; far = np.clip((YS - a["pl"][1]) / 70 + .5, 0, 1); h = np.clip(k * 1.5 - (1 - far) * .7, 0, 1) * (.92) + n * .34 * (k > .02); s = SMT.heat(s, np.clip(h, 0, 1), L, ("tia", "tib", "joint", "joint2")); im.paste(Image.fromarray(s), (0, 0), Image.fromarray(s))
    if k > .15:                                                                     # 겉면 아래로 이글거리는 열기
        y = a["gb"][1]; im = L.fire(im, [(x + 20 * math.sin(t * 3 + x), y + 4, 40, 7 + 6 * k, 0) for x in range(-10, 390, 44)], 5, 11, (E[1], L.RED, K[4], K[5]), .9, t, .52 * k)
        s2_ = Image.fromarray(s); b = np.array(im); mm = (s[..., 3] > 0); b[mm] = s[..., :3][mm]; im = Image.fromarray(b)
    v = u - 2.75
    if 0 < v < .8:
        for p in ("gt", "gb"): x, y = a[p]; im = L.streaks(im, x, y, 0, 180, 18, 10 + 110 * v, 24 + 190 * v, 5, (CREAM[2], K[5])) if v < .3 else im; im = L.debris(im, v, 14, x, y, 6, (40, 150), cols=(K[5], CREAM[2], GOLD[1]))
    return im
def s8(t):
    u = t - T8; i = fr(t, T8, 60); q = K0("r", i); a = A(q); im = clouds(base(410, int(t * 12), 0).copy(), 410, 170 * u + 700, t); im = wind(im, t, 480, 14, 13, 0, (K[3], K[4], CREAM[1]), 200, 560); s = PP.seq(D, q, None, 330); k = 1 - ease_(seg(u, .2, 1.8)); s = hotbird(s, a, 1.0, .85 * k, t) if k > .02 else s; v = ease_(seg(u, 1.75, 2.5))
    if v > 0:                                                                       # 배와 꼬리에서 길게 남는 흰 줄
        for j, p in enumerate(("lk", "lk2")): x, y = a[p]; im = L.contrail(im, (x, y + 3), (x - 330 * v, y + 20 + 9 * j), 3, 15 + 6 * v, t, 260, 1.15, cols=(S[1], CREAM[1], CREAM[2], (255, 255, 250)))
    im = glow(im, a, 9, 1, t); im.paste(s, (0, 0), s)
    if v > 0:
        d = ImageDraw.Draw(im); rn = random.Random(4)
        for j in range(34):
            p = (rn.random() + t * rn.uniform(1.2, 2.0)) % 1; x, y = a["lk" if j % 2 else "lk2"]; x -= p * 150 * v; y += 2 + p * rn.uniform(4, 24); r = rn.choice((1, 2, 2)); d.ellipse([x - r, y - r, x + r, y + r], fill=(CREAM[2], CREAM[1], FU[2])[j % 3])
    if u > .5: x, y = a["bt"]; d = ImageDraw.Draw(im); r = 5 + 2 * math.sin(t * 9); d.ellipse([x - r, y - r, x + r, y + r], outline=GOLD[1], width=2)
    return im
def s9(t):
    if t >= TJ: return leak("j", fr(t, TJ, 24), t - T)
    u = t - T9; i = fr(t, T9, 36); q = K0("i", i); a = A(q); hz = int(max(60, min(600, a["hz"][1]))); im = base(hz, int(t * 5)).copy(); k = 1 - ease_(seg(u, .35, 2.0)); s = hotbird(PP.seq(D, q, None, hz), a, 1.0, k * .62, t); s = Image.fromarray(np.where((k > .02), np.asarray(s), np.asarray(PP.seq(D, q, None, hz)))); im.paste(s, (0, 0), s)
    return air(im, t)

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK, t1=None, hold="?"):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); on = t1 is None or t >= t1; k2 = pop(t, t1) if t1 is not None and on else 0; px.text(d, (180, 150 + k + k2), large if on else hold, c if on else L.RED, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k])
def chip(h, t, t0, s, x=22, y=462): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def big(h, x, y, s, c, sc=2): L.title(h, int(x), int(y), s, c, sc)
def o1(h, t):
    card(h, t, 1, -1, "마하 3 정찰기가", "기름이 줄줄?", L.RED)
    for t0, x, y in ((.42, 92, 330), (1.34, 78, 300), (2.26, 92, 330)):
        if t0 < t < t0 + .62: big(h, x, y - 26 * out_cubic(seg(t, t0, t0 + .5)), "똑!", GOLD[1], 3 if t < t0 + .1 else 2)
def o2(h, t):
    u = t - T2; v = 3.0 * ease_(seg(u, .2, 2.0)); on = u > 2.0; card(h, t, 2, T2 + .1, "SR-71 정찰기", "마하 3 넘게", L.RED, T2 + 2.0, f"마하 {v:.1f}"); big(h, 96, 424, "마하", CREAM[2], 1); big(h, 168, 408, "3+" if on else f"{v:.1f}", GOLD[1], 3 if on and u < 2.12 else 2)
    if u > 2.6: chip(h, t, T2 + 2.6, "땅에선 왜 줄줄 샐까?", 100)
def o3(h, t):
    u = t - T3; i = fr(t, T3, 60); card(h, t, 3, T3 + .1, "하늘에선 멀쩡한데", "왜 땅에서만?", L.RED)
    if u > 2.5: x, y = at("d", i, t, "head"); big(h, clamp(x - 62, 50, 250), clamp(y - 70 + 4 * math.sin(t * 7), 200, 400), "?", GOLD[1], 4 if u < 2.62 else 3)
def o4(h, t):
    u = t - T4; i = fr(t, T4, 60); card(h, t, 4, T4 + .1, "땅에서 새는 기름", "고장이 아니다", L.RED, T4 + 1.42, "고장일까?")
    if u > 1.95: x, y = at("k", i, t, "st"); big(h, min(x, 232), y - 14, "정상", L.RED, 2)
def o5(h, t):
    u = t - T5; v = 316 * ease_(seg(u, .3, 2.5)); card(h, t, 5, T5 + .1, "빠르게 날면 겉면이", "약 316도", L.RED, T5 + 2.5, f"{int(v)}도")
    if u > .3: big(h, 198, 396, f"{int(round(v))}℃" if False else f"{int(round(v))}도", GOLD[1], 3 if 2.5 < u < 2.62 else 2)
    if u > 2.8: chip(h, t, T5 + 2.8, "뜨거워지면 무슨 일이?", 100)
def o6(h, t):
    u = t - T6; i = fr(t, T6, 60); card(h, t, 6, T6 + .1, "금속은 뜨거워지면", "늘어난다", L.RED, T6 + 1.6, "어떻게 될까?")
    if u > 1.6: x, y = at("m", i, t, "gp"); w = 5 * math.sin(t * 9); big(h, 92 + w, 420, "쭈욱→", GOLD[1], 2); big(h, 262 - w, 420, "←", GOLD[1], 2)
    if .4 < u < 1.6: tag(h, at("m", i, t, "gp"), (24, 206), "식었을 땐 벌어진 틈")
def o7(h, t):
    u = t - T7; i = fr(t, T7, 68); card(h, t, 7, T7 + .1, "뜨거워 늘어나면", "틈이 꽉!", L.RED, T7 + 2.75, "틈이 어떻게 될까?")
    if .3 < u < 2.6: tag(h, at("g", i, t, "fu"), (24, 206), "연료탱크 안")
    if .6 < u < 2.6: tag(h, at("g", i, t, "gb"), (196, 432), "판 사이 이음매")
    if 1.0 < u < 2.7: x, y = at("g", i, t, "gt"); big(h, 82 + 4 * math.sin(t * 9), y - 2, "늘어난다→", CREAM[2], 1); big(h, 268 - 4 * math.sin(t * 9), y - 2, "←", CREAM[2], 1)
    if u > 2.75: x, y = at("g", i, t, "gb"); big(h, 150, 386, "꽉!", GOLD[1], 4 if u < 2.87 else 3)
    if u > 2.95: chip(h, t, T7 + 2.95, "신기한 원리 더 보기는 프로필에")
def o8(h, t):
    u = t - T8; i = fr(t, T8, 60); card(h, t, 8, T8 + .1, "급유하러 속도를 줄이면", "식어서 또 샌다", L.RED, T8 + 1.8, "이제 안 샐까?")
    if .4 < u < 1.75: big(h, 92, 408, "식는 중…", CREAM[2], 1)
    if u > 1.8: big(h, 104, 420, "또 샌다!", GOLD[1], 2)
    if u > .6: tag(h, at("r", i, t, "bt"), (24, 214), "공중급유 중")
def o9(h, t):
    card(h, t, 9, T9 + .1, "착륙해 식으면", "다시 똑똑", L.RED, TJ, "또 샐까?")
    if t < TJ and t > T9 + .5: big(h, 212, 440, f"{int(316 - 290 * ease_(seg(t, T9 + .5, T9 + 2.1)))}도" if False else "식는 중…", CREAM[2], 1)
P1 = lambda t, ts, k=.05: sum(k * math.exp(-(t - a) * 9) for a in ts if t >= a)
ep.scenes = [(0, s1, lambda t: (178, 380, 1.03 + P1(t, (.42, 1.34, 2.26), .05) + .03 * seg(t, 0, T2)), o1), (T2, s2, lambda t: (180, 350, 1.0 + .05 * seg(t, T2, T3) + P1(t, (T2 + 2.0,), .06)), o2), (T3, s3, lambda t: (175, 370, z(t, T3, T4, 1.05, 1.0)), o3),
             (T4, s4, lambda t: (190, 340, 1.0 + P1(t, (T4 + 1.42,), .09) + .05 * seg(t, T4 + 1.4, T5)), o4), (T5, s5, lambda t: (190, 340, 1.0 + P1(t, (T5 + 2.5,), .05) + .03 * seg(t, T5, T6)), o5), (T6, s6, lambda t: (180, 330, z(t, T6, T7, 1.0, 1.08) + P1(t, (T6 + 1.6,), .04)), o6),
             (T7, s7, lambda t: (175, 350, z(t, T7, T8, 1.0, 1.06) + P1(t, (T7 + 2.75,), .07)), o7), (T8, s8, lambda t: (170, 350, 1.0 + .05 * seg(t, T8, T9) + P1(t, (T8 + 1.8,), .05)), o8), (T9, s9, lambda t: (180, 350, z(t, T9, TJ, 1.0, 1.06)) if t < TJ else (178, 380, 1.03), o9)]
ep.shakes = [(.42, 3), (1.34, 2), (2.26, 2), (T2 + 2.0, 2), (T4 + 1.42, 3), (T6 + 1.6, 2), (T7 + 2.75, 3), (T8 + 1.8, 2)]
SFX = [(0, "whoosh_soft"), (.42, "hit_crunch"), (.44, "pop_low"), (.9, "blip_soft"), (1.34, "pop_low"), (1.8, "blip_soft"), (2.26, "pop_low"), (2.8, "blip"), (T2, "launch_roar")] + [(T2 + .4 + .3 * k, "tick") for k in range(5)] + [(T2 + 2.0, "boom"), (T2 + 2.6, "blip_soft"), (T2 + 3.3, "whoosh_soft")]
SFX += [(T3, "whoosh_soft"), (T3 + .45, "pop_low"), (T3 + .9, "blip_soft"), (T3 + 1.4, "pop_8bit"), (T3 + 1.95, "blip_soft"), (T3 + 2.5, "pop_8bit"), (T3 + 3.1, "pop_low"), (T3 + 3.6, "blip"), (T4, "whoosh_soft"), (T4 + .55, "whoosh_rise"), (T4 + 1.0, "tick"), (T4 + 1.42, "boom"), (T4 + 1.45, "hit_crunch"), (T4 + 1.95, "jingle_up"), (T4 + 2.6, "pop_8bit"), (T4 + 3.2, "blip_soft")]
SFX += [(T5, "whoosh_rise")] + [(T5 + .5 + .3 * k, "tick") for k in range(6)] + [(T5 + 2.5, "alarm_2tone"), (T5 + 2.85, "blip_soft"), (T5 + 3.4, "blip"), (T6, "whoosh_soft"), (T6 + .4, "blip"), (T6 + .8, "tick"), (T6 + 1.2, "tick"), (T6 + 1.6, "whoosh_rise"), (T6 + 2.1, "clank"), (T6 + 2.6, "tick"), (T6 + 3.1, "clank"), (T6 + 3.6, "blip_soft")]
SFX += [(T7, "whoosh_soft"), (T7 + .4, "pop_low"), (T7 + .85, "blip_soft"), (T7 + 1.3, "whoosh_rise"), (T7 + 1.8, "tick"), (T7 + 2.2, "tick"), (T7 + 2.75, "clank"), (T7 + 2.8, "boom"), (T7 + 2.98, "coin_get"), (T7 + 3.6, "blip"), (T7 + 4.1, "blip_soft")]
SFX += [(T8, "launch_roar"), (T8 + .6, "clank"), (T8 + 1.1, "tick"), (T8 + 1.8, "buzz_down"), (T8 + 1.85, "pop_low"), (T8 + 2.3, "whoosh_soft"), (T8 + 2.9, "pop_low"), (T8 + 3.5, "blip"), (T9, "whoosh_soft"), (T9 + .7, "buzz_down"), (T9 + 1.5, "tick"), (T9 + 1.9, "tick"), (TJ, "whoosh_soft"), (TJ + .45, "pop_low"), (TJ + 1.0, "blip_soft"), (TJ + 1.35, "pop_8bit")]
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
