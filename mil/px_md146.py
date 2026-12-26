"""MD146 전투기 세대(비교·랭킹, 픽셀 v3, 35.5초, 맑은 낮 톤). 3D = mil/assets_px_gen.py → out/MD146/px3, 하늘 장면의 땅은 MD139의 산골짜기 층(out/MD139/px3 ht·lt)을 다시 쓴다. 특정 기종은 F-86 하나뿐이고 나머지는 개략, 국기·글자 없음.
흐름: F-86이 1번 칸에 쿵 → 2번 칸으로 튕김 → 1 제트엔진 → 2 초음속 → 3 레이더·미사일 → 4 전기 신호 → 5 스텔스 → 다섯 칸이 찼는데 F-86만 사이에 → 팝업북 두 권(1:2) → 머뭇거리다 다시 두 칸을 오가며 첫 장면"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_gen_mat as GMT; GMT.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 35.5; BGM = "hangar"
ep = Ep(ID, T, D, colors=56); A = ep.anc; D139 = "out/MD139/px3"
T2, T3, T4, T5, T6, T7, T8, T9 = 4.0, 8.0, 12.0, 16.0, 20.0, 24.0, 27.5, 31.5; F = 15
SCR = ((8, 34, 34), (16, 62, 56), (40, 118, 92), (112, 206, 140), (216, 252, 190)); WAVE = ((46, 104, 178), (120, 196, 236), (250, 252, 246)); px_tone.KEEP.update(SCR + WAVE)
@lru_cache(None)
def have(n, i):
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
fr = lambda t, t0, n, fps=F: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
ease_ = lambda q: q * q * (3 - 2 * q)
@lru_cache(64)
def back(hz, dr, e=0): im = L.sky(max(60, hz + 4), 5, drift=dr).copy(); im = L.ridge(im, hz + 14, 46 + e, 15, (K[1], K[2], K[3])); return L.ridge(im, hz + 20, 24 + e // 2, 9, (K[0], K[1], K[2]), 44, 0)
def lay(n, i, t, wind=5):
    q = K0(n, i); hz = int(max(20, min(560, A(q)["hz"][1]))) if "hz" in A(q) else None; im = back(hz or 330, int(t * wind)).copy(); s = PP.seq(D, q, None, hz); im.paste(s, (0, 0), s); return im, A(q), np.asarray(s)
@lru_cache(None)
def cut(q):
    s = PP.seq(D, q, None, None); bb = s.getbbox(); return s.crop(bb), {k: (v[0] - bb[0], v[1] - bb[1]) for k, v in A(q).items()}
def stick(im, q, x, y, s=1.0):
    c, a = cut(q); c = c if s == 1 else c.resize((max(1, round(c.width * s)), max(1, round(c.height * s))), Image.NEAREST); ox, oy = round(x - a["c"][0] * s), round(y - a["c"][1] * s); im.paste(c, (ox, oy), c); return {k: (v[0] * s + ox, v[1] * s + oy) for k, v in a.items()}
@lru_cache(None)
def valley(n, i):
    """MD139 산골짜기 층을 맑은 낮 색으로: 먼 산은 하늘빛 안개로 묻는다"""
    q = f"{n}{i:03d}"; hz = json.load(open(f"{D139}/{q}_anchors.json"))["hz"][1]; s = np.array(PP.seq(D139, q, None, None, bands=(.40, .74), grime=.05)); v = np.clip(1 - (YS - hz + 4) / 130, 0, 1) ** 1.2; m = (s[..., 3] > 0) & (v > BT * .7 + .12); lum = s[..., :3].mean(-1); s[m, :3] = np.where((lum > 96)[..., None], px_tone.FAR[2], px_tone.FAR[1])[m]; return Image.fromarray(s), int(hz)
def sky_(n, i, t, dy=0): s, hz = valley(n, i); im = back(hz + dy, int(t * 14), 10).copy(); im.paste(s, (0, dy), s); return im
def air(im, t, n=20, wind=-16): return L.dust(im, t, n, 5, 200, 600, wind, (CREAM[1], CREAM[2], K[5]))
PUFF = ((150, 160, 168), (204, 210, 208), (244, 242, 230))
def thud(im, t, t0, p, k=1.0):
    """착지: 옆으로 퍼지는 먼지 고리 + 짧은 선"""
    u = t - t0
    if not 0 <= u < .75: return im
    w = 60 + 95 * out_cubic(u / .75); P = [(p[0] + w * k * math.cos(a), p[1] + 8 + w * .34 * k * math.sin(a), (15 - 12 * u / .75) * k) for a in np.linspace(.1, math.pi - .1, 11)]; im = L.smoke(im, P, 4, PUFF, .85 * (1 - u / .8), 12, t)
    return L.streaks(im, p[0], p[1] - 10, -90, 200, 18, 50 + 200 * u, 82 + 330 * u, 6, (K[5], CREAM[2])) if u < .22 else im

# ---------------- 장면 그림 ----------------
def s1(t):
    im, a, s = lay("a", fr(t, 0, 60), t)
    for t0, q in ((.30, "q1"), (1.14, "q2"), (2.62, "q1"), (3.55, "q2")): im = thud(im, t, t0, a[q], 1.0 if q == "q1" else .72)
    return air(im, t)
def s9(t):
    im, a, s = lay("i", fr(t, T9, 60), t)
    for t0, q in ((1.75, "q1"), (2.75, "q2")): im = thud(im, t, T9 + t0, a[q], 1.0 if q == "q1" else .72)
    return air(im, t)
def s2(t):
    u = t - T2; im = sky_("ht", fr(t, T2, 60) + 20, t); q = K0("b", fr(t, T2, 60)); s = PP.seq(D, q, None, None); a = A(q); e, n = np.array(a["je"]), np.array(a["jn"]); d = (e - n) / max(1, np.hypot(*(e - n))); r = max(3, min(26, np.hypot(*(e - n)) * .085))
    if e[1] < 700: im = L.contrail(im, tuple(e + d * r * 3), tuple(e + d * 420), r * .35, r * .9, t, 220, dens=.8)
    im.paste(s, (0, 0), s)
    if e[1] < 660: im = fire(im, [(e[0] + d[0] * r * k * .55, e[1] + d[1] * r * k * .55, r * (.80 - .10 * k)) for k in range(7)], int(t * 15) % 97)
    return L.streaks(im, 200, 330, 200, 60, 9, 150, 330, int(t * 12), (CREAM[2], px_tone.CLOUD[1]))
MACH = lambda u: .50 + .52 * ease_(seg(u, .2, 1.95)) + .62 * ease_(seg(u, 1.95, 3.0)); CS = 74
_G = np.arange(-7, 5, .02); _I = np.cumsum([MACH(g) for g in _G]) * .02 * CS
def s3(t):
    """소리 물결: 비행기가 지나온 자리마다 원이 같은 빠르기로 퍼진다. 비행기가 소리보다 빨라지면 원이 모두 뒤로 밀려 뾰족한 모양이 된다"""
    u = t - T3; im = sky_("lt", fr(t, T3, 54, 13), t); y = 318 + 4 * math.sin(t * 2.1); x = 146 + 26 * ease_(seg(u, 1.6, 2.6)) - 8 * seg(u, 3, 4); q = K0("c", int(t * 12) % 12); nx, ny = x + (A(q)["nose"][0] - A(q)["c"][0]) * .86, y + (A(q)["nose"][1] - A(q)["c"][1]) * .86; d = ImageDraw.Draw(im); now = np.interp(u, _G, _I)
    for k in range(34):
        te = math.floor(u / .19) * .19 - .19 * k; r = CS * (u - te)
        if te < -6 or r > 170: break
        cx = nx - (now - np.interp(te, _G, _I)); r = max(r, 3); w = 3 if r < 120 else 2; c = (WAVE[2] if k % 2 == 0 else WAVE[1]); w = 1 if r > 140 else w; d.ellipse([cx - r, ny - r, cx + r, ny + r], outline=WAVE[0], width=w + 2); d.ellipse([cx - r + 1, ny - r + 1, cx + r - 1, ny + r - 1], outline=c, width=w)
    M_ = MACH(u)
    if M_ > 1.06:                                                                                   # 물결을 앞지른 뒤: 원들이 겹쳐 생긴 뾰족한 선
        an = math.asin(1 / M_); k = seg(u, 2.05, 2.6)
        for s_ in (-1, 1): e = (nx - 330 * k * math.cos(an), ny + s_ * 330 * k * math.sin(an)); [d.line([(nx, ny), e], fill=c, width=w) for c, w in ((WAVE[0], 9), (K[5], 5), (CREAM[2], 2))]
    b = stick(im, q, x, y, .86); e, n = np.array(b["e"]), np.array(b["nose"]); v = (e - n) / np.hypot(*(e - n)); R_ = 9 + 3 * seg(u, 1.6, 2.2); im = fire(im, [(e[0] + v[0] * R_ * k * .62, e[1] + v[1] * R_ * k * .62, R_ * (1 - .11 * k)) for k in range(8)], int(t * 15) % 97)
    if 1.95 < u < 2.35: im = L.streaks(im, nx, ny, 180, 330, 30, 20 + 300 * (u - 1.95), 80 + 480 * (u - 1.95), 5, (CREAM[2], K[5]))
    return L.streaks(im, 260, 330, 180, 40, int(4 + 10 * seg(u, 1.6, 2.6)), 150, 330, int(t * 12), (CREAM[2], px_tone.CLOUD[1]))
def scope(im, c, ax_, ay_, t, blips, sweep=2.6):
    """둥근 레이더 화면: c=가운데, ax_·ay_=오른쪽·위쪽 끝까지의 벡터, blips=[(가로 -1~1, 세로 -1~1, 반지름, 밝기)]"""
    (a, b), (e, f) = ax_, ay_; det = a * f - b * e; X, Y = XS - c[0], YS - c[1]; p, q = (X * f - Y * e) / det, (Y * a - X * b) / det; r = np.hypot(p, q); m = r < 1; th = np.arctan2(q, p); ph = ((-t * sweep - th) % (2 * math.pi)) / (2 * math.pi); v = .16 + .52 * np.clip(1 - ph * 2.6, 0, 1) * (r > .02); o = np.array(im); o[m] = L.steps(v, SCR[:4], .5)[m]; px1 = 1.2 / math.hypot(a, b); g = m & ((np.abs(r - .5) < px1) | (np.abs(r - .97) < px1 * 1.6) | (np.abs(p) < px1 * .6) | (np.abs(q) < px1 * .6)); o[g] = SCR[2]
    for bx, by, br, k in blips:
        w = np.hypot(p - bx, q - by) / br; o[m & (w < 1.5) & (BT < .7 * k)] = SCR[2]; o[m & (w < 1.0) & (k > .15)] = SCR[3]; o[m & (w < .62) & (k > .45)] = SCR[4]
    return Image.fromarray(o)
FARP = (208, 238)
def s4(t):
    u = t - T4; q = K0("d", fr(t, T4, 48, 12)); a = A(q); im = sky_("lt", fr(t, T4, 54, 13), t, 46); n = a["nose"]; k = in_out(seg(u, 2.25, 3.1))
    if k > 0:                                                                                      # 멀리 이어지는 선(표적을 맞히는 그림은 그리지 않는다)
        d = ImageDraw.Draw(im); N = 15
        for j in range(N):
            v = (j + (t * 1.6) % 1) / N
            if v < k: g = v ** .55; x, y = n[0] + (FARP[0] - n[0]) * g, n[1] - 6 + (FARP[1] - n[1] + 6) * g - 26 * math.sin(math.pi * g); r = 7.5 * (1 - g) + 1.4; d.ellipse([x - r - 2, y - r - 1, x + r + 2, y + r + 1], fill=INK); d.ellipse([x - r, y - r * .8, x + r, y + r * .8], fill=K[5]); d.ellipse([x - r * .2, y - r * .6, x + r * .7, y + r * .1], fill=CREAM[2])
        if k > .92: r = 13 + 2 * math.sin(t * 9); px.brackets(d, [int(FARP[0] - r), int(FARP[1] - r), int(FARP[0] + r), int(FARP[1] + r)], L.RED, 7, 0); d.point([FARP], fill=INK)
    s = PP.seq(D, q, None, None); im.paste(s, (0, 0), s); on = seg(u, 1.1, 1.3); bl = [(.30, .52, .085 + .05 * (1 - seg(u, 1.1, 1.5)), (.55 + .45 * abs(math.cos(t * 5))) * on)] if on > 0 else []
    im = scope(im, a["s"], (a["sy"][0] - a["s"][0], a["sy"][1] - a["s"][1]), (a["sz"][0] - a["s"][0], a["sz"][1] - a["s"][1]), t, bl)
    if 1.1 < u < 1.8: x, y = a["s"][0] + .30 * (a["sy"][0] - a["s"][0]) + .52 * (a["sz"][0] - a["s"][0]), a["s"][1] + .30 * (a["sy"][1] - a["s"][1]) + .52 * (a["sz"][1] - a["s"][1]); r = 5 + 46 * (u - 1.1); ImageDraw.Draw(im).ellipse([x - r, y - r, x + r, y + r], outline=SCR[4], width=2)
    return air(im, t, 12)
def s5(t):
    u = t - T5; im, a, s = lay("e", fr(t, T5, 60), t); m = s[..., 3] > 0
    for t0 in (.45, 2.45):
        if 0 <= u - t0 < 1.45: p = a["pulse"]; im = L.light_splash(im, m, *p, 30 + 6 * math.sin(t * 22), K[5], CREAM[2], .55)
    for t0 in (1.45, 3.40):
        if 0 <= u - t0 < .30: v = u - t0; im = L.streaks(im, *a["flap"], 180, 340, 18, 18 + 130 * v, 44 + 230 * v, 5, (CREAM[2], K[5]))
    return air(im, t, 14)
def arcs(im, p, ang, half, t, r0, r1, n=4, sp=.9, w=4, col=WAVE):
    d = ImageDraw.Draw(im)
    for k in range(n):
        v = (t * sp + k / n) % 1; r = r0 + (r1 - r0) * v; ww = max(2, round(w * (1 - .4 * v))); b = [p[0] - r, p[1] - r, p[0] + r, p[1] + r]; d.arc(b, ang - half - 1, ang + half + 1, fill=col[0], width=ww + 3); b = [b[0] + 1, b[1] + 1, b[2] - 1, b[3] - 1]; d.arc(b, ang - half, ang + half, fill=col[2] if k % 2 else col[1], width=ww)
    return im
SW = 1.75; SCO = (10, 66)
def s6(t):
    u = t - T6; im = sky_("ht", 20 + fr(t, T6, 60), t); a = A("sc"); s = PP.seq(D, "sc", None, None); top = (a["top"][0] + SCO[0], a["top"][1] + SCO[1] - 8); i = int(t * 12) % 12; q1 = in_cubic(seg(u, SW - .25, SW + .35)); q0 = 1 - out_cubic(seg(u, 0, .5)); w = 3 * math.sin(t * 2.3); J0 = (180 - 200 * q0 + 300 * q1, 262 - 120 * q0 + 190 * q1 + w); e = 1 - out_cubic(seg(u, SW, SW + .6)); J1 = (184 - 290 * e, 262 - 170 * e + w); im = arcs(im, top, -90, 38, t, 14, 118, 4, 1.0)
    if u < SW - .1 and u > .4: im = arcs(im, (J0[0], J0[1] + 8), 90, 44, t + .1, 16, 96, 3, 1.0, 5, ((150, 60, 30), K[5], CREAM[2]))
    if u > SW + .5: im = arcs(im, (J1[0] - 52, J1[1]), 196, 26, t, 14, 150, 3, 1.0, 4, ((150, 60, 30), K[5], CREAM[2])); im = arcs(im, (J1[0] + 66, J1[1] + 8), -24, 26, t + .15, 14, 150, 3, 1.0, 4, ((150, 60, 30), K[5], CREAM[2]))
    if q1 < 1: stick(im, K0("f0", i), *J0, .66)
    if u > SW: stick(im, K0("f1", i), *J1, .74)
    im.paste(s, SCO, s); R_ = .24 - .185 * ease_(seg(u, SW + .5, SW + 1.1)); c = (a["s"][0] + SCO[0], a["s"][1] + SCO[1]); sx, sz_ = a["sx"], a["sz"]
    return air(scope(im, c, (sx[0] - a["s"][0], sx[1] - a["s"][1]), (sz_[0] - a["s"][0], sz_[1] - a["s"][1]), t, [(.12, .34, R_ * (1 + .06 * math.sin(t * 8)), .62 + .38 * abs(math.cos(t * 4)))]), t, 14)
def s7(t):
    im, a, s = lay("g", fr(t, T7, 52), t)
    for k in range(5): im = thud(im, t, T7 + .52 + .18 * k, a[f"q{k + 1}"], (.72, .62, .55, .48, .42)[k])
    return air(im, t)
def s8(t):
    u = t - T8; im, a, s = lay("h", fr(t, T8, 60), t)
    for k, t0 in ((1, .62), (2, 1.77)):
        if 0 <= u - t0 < .4: v = u - t0; im = L.streaks(im, *a[f"p{k}"], -90, 330, 26, 40 + 170 * v, 74 + 320 * v, 5 + k, (K[5], CREAM[2]))
        if 0 <= u - t0 < 1.3: im = L.debris(im, u - t0, 16, *a[f"p{k}"], k, (50, 130), (-165, -15), 170, 1.3, (K[5], L.RED, CREAM[2], WAVE[1]))
    return air(im, t)

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); px.text(d, (180, 150 + k), large, c, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k])
def chip(h, t, t0, s, x=22, y=460): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def strip(h, t, now, t0):
    """1~5번 칸이 하나씩 켜지는 진행 줄(끝이 보이게)"""
    d = ImageDraw.Draw(h); w, x0, y = 26, 180 - 73, 194
    for k in range(5):
        x = x0 + k * 30; on = k + 1 < now or (k + 1 == now and t > t0); j = -int(3 * math.sin(math.pi * seg(t, t0, t0 + .25))) if k + 1 == now else 0; d.rectangle([x, y + j, x + w - 1, y + 15 + j], fill=GOLD[1] if on else px.NIGHT[1], outline=INK); d.line([x + 1, y + 1 + j, x + w - 2, y + 1 + j], fill=GOLD[2] if on else px.NIGHT[2]); px.text(d, (x + w // 2, y + 3 + j), str(k + 1), INK if on else CREAM[1], FB11, "mt")
def o1(h, t):
    card(h, t, 1, -1, "같은 전투기인데", "1세대? 2세대?", L.RED); i = fr(t, 0, 60)
    if 1.35 < t < 2.0: tag(h, at("a", i, t, "nose"), (24, 214), "F-86 세이버")
    if t > 3.0 and t < 3.9: tag(h, at("a", i, t, "nose"), (24, 214), "F-86 세이버")
def o2(h, t):
    u = t - T2; i = fr(t, T2, 60); card(h, t, 2, T2 + .1, "1세대의 새 기술", "제트엔진", GOLD[0]); strip(h, t, 1, T2 + .3)
    if .3 < u < 1.6: tag(h, at("b", i, t, "pt"), (24, 222), "프로펠러")
    if 1.75 < u < 3.3: x, y = at("b", i, t, "jt"); tag(h, (x, y), (206, 440), "제트엔진")
    if u > 2.2: chip(h, t, T2 + 2.2, "왜 두 칸일까? 답은 끝에")
def o3(h, t):
    u = t - T3; card(h, t, 3, T3 + .1, "국내 자료에선", "2세대: 초음속", GOLD[0]); strip(h, t, 2, T3 + .3)
    if .35 < u < 1.8: tag(h, ep.at(t, 292, 330), (212, 440), "소리 물결")
    if u > 2.3: chip(h, t, T3 + 2.3, "물결보다 앞에 있다")
def o4(h, t):
    u = t - T4; i = fr(t, T4, 48, 12); card(h, t, 4, T4 + .1, "3세대의 새 기술", "레이더 · 미사일", GOLD[0]); strip(h, t, 3, T4 + .3)
    if .3 < u < 1.05: tag(h, ep.at(t, 176, 240), (206, 222), "맨눈엔 빈 하늘")
    if 1.35 < u < 2.2: tag(h, at("d", i, t, "s"), (24, 440), "레이더엔 보인다")
    if u > 2.3: chip(h, t, T4 + 2.3, "5세대가 꼭 갖춘 것은?")
def o5(h, t):
    u = t - T5; i = fr(t, T5, 60); card(h, t, 5, T5 + .1, "4세대의 새 기술", "전기 신호", GOLD[0]); strip(h, t, 4, T5 + .3)
    if .2 < u < 1.4: tag(h, at("e", i, t, "stick"), (222, 222), "조종간")
    if 1.5 < u < 3.0: tag(h, at("e", i, t, "flap"), (24, 456), "날개 끝이 움직임")
    if u > 3.0: tag(h, at("e", i, t, "pc"), (24, 222), "컴퓨터")
def o6(h, t):
    u = t - T6; card(h, t, 6, T6 + .1, "5세대의 필수 조건", "스텔스", GOLD[0]); strip(h, t, 5, T6 + .3); a = A("sc"); p = (a["s"][0] + SCO[0] + 5, a["s"][1] + SCO[1] - 18)
    if .55 < u < SW: tag(h, ep.at(t, *p), (24, 440), "돌아온 전파: 큰 점")
    if u > SW + 1.0: tag(h, ep.at(t, *p), (24, 440), "딴 데로 튕김: 작은 점")
def o7(h, t):
    u = t - T7; i = fr(t, T7, 52); card(h, t, 7, T7 + .1, "그런데 F-86만", "왜 두 칸?", L.RED)
    if u > 1.9: x, y = at("g", i, t, "top"); L.title(h, int(clamp(x + 12, 60, 280)), int(clamp(y - 30, 214, 420)), "?", L.RED, 2)
def o8(h, t):
    u = t - T8; i = fr(t, T8, 60); card(h, t, 8, T8 + .1, "책마다 다르다", "1세대 : 2세대", L.RED)
    if u > .55: tag(h, at("h", i, t, "b1"), (24, 440), "국방일보(2022)")
    if u > 1.70: tag(h, at("h", i, t, "t2"), (24, 212), "미 공군협회지(2008)")
    if u > 2.4: chip(h, t, T8 + 2.4, "더 신기한 비교는 프로필에", 22, 464)
def o9(h, t):
    u = t - T9; card(h, t, 9, T9 + .1, "나라가 정한 기준?", "없다!", L.RED)
    if .35 < u < 1.6: tag(h, at("i", fr(t, T9, 60), t, "c"), (24, 214), "어디로 갈까?")
ep.scenes = [(0, s1, lambda t: (176, 330, z(t, 0, T2, 1.10, 1.0)), o1), (T2, s2, lambda t: (180, 330, z(t, T2, T3, 1.0, 1.05)), o2), (T3, s3, lambda t: (190, 325, z(t, T3, T4, 1.0, 1.06)), o3), (T4, s4, lambda t: (170, 330, z(t, T4, T5, 1.0, 1.07)), o4), (T5, s5, lambda t: (170, 330, z(t, T5, T6, 1.08, 1.0)), o5),
             (T6, s6, lambda t: (180, 330, z(t, T6, T7, 1.0, 1.05)), o6), (T7, s7, lambda t: (176, 340, 1.0 + .10 * in_out(seg(t, T7 + 1.35, T8))), o7), (T8, s8, lambda t: (176, 330, z(t, T8, T9, 1.0, 1.06)), o8), (T9, s9, lambda t: (176, 330, 1.0 + .10 * in_out(seg(t, T9 + 2.4, T))), o9)]
ep.shakes = [(.30, 3), (1.14, 3), (2.62, 3), (3.55, 2), (T3 + 1.95, 3), (T5 + 1.46, 2), (T7 + .54, 2), (T7 + .9, 2), (T8 + .62, 2), (T8 + 1.77, 2), (T9 + 1.75, 3), (T9 + 2.75, 3)]
SFX = [(0, "whoosh_rise"), (.30, "hit_crunch"), (.55, "whoosh_soft"), (1.14, "clank"), (1.4, "blip"), (2.02, "whoosh_soft"), (2.62, "hit_crunch"), (2.98, "whoosh_soft"), (3.55, "clank"), (T2, "whoosh_soft"), (T2 + .35, "blip"), (T2 + .9, "whoosh_rise"), (T2 + 1.75, "launch_roar"), (T2 + 2.25, "blip_soft"), (T2 + 3.2, "tick"), (T3, "whoosh_soft"), (T3 + .35, "blip"), (T3 + 1.1, "whoosh_rise"), (T3 + 1.95, "boom"), (T3 + 2.35, "blip_soft"), (T3 + 3.2, "tick"),
       (T4, "whoosh_soft"), (T4 + .35, "blip"), (T4 + 1.1, "radar_ping"), (T4 + 1.9, "tick"), (T4 + 2.3, "whoosh_rise"), (T4 + 3.1, "lock_beep"), (T5, "whoosh_soft"), (T5 + .1, "clank"), (T5 + .5, "zap"), (T5 + 1.46, "pop_low"), (T5 + 2.05, "clank"), (T5 + 2.5, "zap"), (T5 + 3.42, "pop_low"), (T6, "whoosh_soft"), (T6 + .5, "radar_ping"), (T6 + 1.2, "tick"), (T6 + 1.75, "whoosh_rise"), (T6 + 2.5, "buzz_down"), (T6 + 3.2, "radar_ping")] + \
      [(T7 + .52 + .18 * k, "clank") for k in range(5)] + [(T7 + 1.4, "whoosh_rise"), (T7 + 1.95, "alarm_2tone"), (T7 + 2.8, "tick"), (T8, "whoosh_soft"), (T8 + .62, "coin_get"), (T8 + 1.2, "whoosh_soft"), (T8 + 1.77, "coin_get"), (T8 + 2.45, "blip_soft"), (T8 + 3.3, "tick"), (T9, "whoosh_soft"), (T9 + .4, "blip"), (T9 + .9, "blip"), (T9 + 1.75, "hit_crunch"), (T9 + 2.15, "whoosh_soft"), (T9 + 2.75, "clank"), (T9 + 3.1, "whoosh_rise")]
def frame(t):
    out = ep.frame(t); return px.dissolve(out, ep.frame(0), seg(t, T - .15, T)) if t > T - .15 else out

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
