"""MD96 핫팩 (픽셀 v3, 38.6초) → out/MD96/MD96.mp4 + contact.png
사용: python mil/px_md96.py [--warm | --still 초… | --preview 초…]   (3D = mil/assets_px_hotpack.py → out/px3_md96)
흐름: 눈 오는 밤 초소에서 핫팩을 흔들어 쥔 병사 → 속 재료 네 무더기 → 쇳가루 확대(산소가 붙어 녹슬며 열) → 덩어리 대 고운 가루 → 흔들기 → 겉비닐 → 다 녹슬면 끝 → 저온화상·흐르는 물 → 첫 장면
사실·출처는 mil/specs/MD96.json. 초소·병사는 개략, 알갱이 크기는 설명용."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px, px_ppl as PP, px_eset as G
from px_kit3 import Ep, pop, tag
from px import W, H, INK, CREAM, GOLD, FB11, FB22, text, big, sign, chip, seg, in_out, out_cubic, clamp
L = PP.setup(); K, E, S = L.K, L.E, L.S; px.SAFE = True
D, T = "out/px3_md96", 38.6
ep = Ep("MD96", T, D, 24)
B, C, C2, F, A2, V_, R2, BU, CO, A3 = 4.2, 8.2, 11.8, 15.2, 18.8, 22.0, 25.4, 28.4, 32.0, 35.0
N = dict(shake=24, hold=56, mix=48, rust=120, fine=44, film=44, burn=44, cool=24)
def kw(n, i):
    hz = None if n in ("rust", "burn", "cool") else int(G.anc(D, n, i)["hz"][1])
    return dict(shake=dict(lamp=(180, 330, 250, 330), hz=hz), hold=dict(lamp=(205, 330, 215, 330), hz=hz), mix=dict(lamp=(200, 380, 260, 215), hz=hz), rust=dict(lamp=(190, 330, 250, 330)), fine=dict(lamp=(200, 370, 270, 175), hz=hz), film=dict(lamp=(195, 370, 190, 260), hz=hz), burn=dict(lamp=(200, 340, 300, 290), hz=60), cool=dict(lamp=(180, 330, 300, 330), hz=60))[n]
def lay(n, i): i = int(clamp(i, 0, N[n] - 1)); return G.lay(D, n, i, **kw(n, i))
def sky(n, i, t): hz = int(G.anc(D, n, i)["hz"][1]); im = L.night_sky(clamp(hz, 60, 600), 3, t * 5, (302, 96, 13) if n == "film" else None, 80, t); return L.ridge(im, clamp(hz, 60, 600), 46, 5, (K[0], K[1], (52, 60, 82)), trees=0)
def snowy(n, i, t, k=80): im = sky(n, i, t).copy(); PP.snowfall(im, t, k, 5, 0, -16); q = lay(n, i); im.paste(q, (0, 0), q); return im
def hold(t, t0, shake):
    """shake초까지 흔들고 그 뒤 감싸 쥔다"""
    u = t - t0; i = int(u * 12) % 24 if u < shake else 24 + int((u - shake) * 12) % 32; a = G.anc(D, "hold", i); im = snowy("hold", i, t, 90); x, y = a["pack"][:2]
    im = G.heat(im, t, *a["lamp"][:2], 60, .8); k = clamp((u - shake * .5) / 1.6); im = G.heat(im, t, x, y, 92, .55 * k, np.asarray(lay("hold", i))[..., 3] > 0) if k > 0 else im
    if u >= shake - .4: im = G.breath(im, t, a["mouth"][0] - 4, a["mouth"][1] + 6, dx=-15, dy=-6, t0=t0 + shake - .4)
    return PP.snowfall(im, t, 50, 3, 14, -26)
def s_a(t): return hold(t, 0, 2.0)
def s_a2(t):
    """손·핫팩 확대(얼굴은 화면 밖): 흔들수록 온기가 번진다"""
    i = int((t - A2) * 12) % 24; im = snowy("shake", i, t, 60); x, y = G.anc(D, "shake", i)["pack"][:2]; im = G.heat(im, t, x, y, 130, .5 * clamp((t - A2 - .8) / 1.8), np.asarray(lay("shake", i))[..., 3] > 0); return PP.snowfall(im, t, 46, 3, 14, -26)
def s_a3(t): return hold(t, A3, 0)
def s_b(t): i = int((t - B) * 12); i = min(i, 47); im = snowy("mix", i, t); return PP.snowfall(im, t, 40, 3, 6, -22)
def s_rust(t, i):
    im = Image.fromarray(np.full((H, W, 3), K[0], np.uint8)); i = int(clamp(i, 0, 119)); q = lay("rust", i); im.paste(q, (0, 0), q); hot = clamp(i / 40) * (1 if i < 90 else clamp(1 - (i - 90) / 24))
    if hot > 0: 
        for k, (x, y, r) in enumerate(((186, 320, 190), (80, 210, 100), (290, 420, 110))): im = G.heat(im, t + k, x + 6 * math.sin(t + k), y, r, .20 * hot)
        im = L.dust(im, t, int(46 * hot), 9, 60, 620, -10, (K[4], K[5], CREAM[2]))
    return im
def s_c(t): return s_rust(t, (t - C) * 12)
def s_r2(t): return s_rust(t, 84 + (t - R2) * 12)
def s_f(t): return PP.snowfall(snowy("fine", min(43, int((t - F) * 12)), t), t, 40, 3, 6, -22)
def s_v(t): return PP.snowfall(snowy("film", min(43, int((t - V_) * 12)), t), t, 40, 3, 6, -22)
def solid(n, i, c): im = Image.new("RGB", (W, H), c); q = lay(n, i); im.paste(q, (0, 0), q); return im
def s_bu(t):
    i = min(43, int((t - BU) * 12)); im = solid("burn", i, K[1]); a = G.anc(D, "burn", i); return L.dust(G.heat(im, t, *a["pack"][:2], 62, .75), t, 16, 4, 120, 420, -8, (CREAM[1], S[1], K[4]))
def s_co(t): return solid("cool", int((t - CO) * 12) % 24, K[1])

# ---------------- 글자(고정층) ----------------
def card(h, t, t0, small, large, box=(50, 104, 310, 180), sz=FB22):
    y = pop(t, t0); b = (box[0], box[1] + y, box[2], box[3] + y); d = sign(h, list(b), small); large and text(ImageDraw.Draw(h), (180, 138 + y), large, INK, sz, "mt"); return y
def num(h, y, x, s, u): b = big(h, (x, 157 + y), s, GOLD[1], scale=2); text(ImageDraw.Draw(h), (b[2] + 7, b[3] - 24), u, INK, FB22)
def at(t, n, i, k): p = G.anc(D, n, int(clamp(i, 0, N[n] - 1)))[k]; return ep.at(t, p[0], p[1])
def ov_a(h, t): y = card(h, t, 0, "불도 없는데", None, (50, 104, 310, 188)); num(h, y, 160, str(int(8 + 32 * out_cubic(seg(t, 0, 1.6)))) if t > .06 else "40", "도?")
def ov_b(h, t):
    card(h, t, B, "핫팩 속(개념도)", "무엇이 들었을까"); i = (t - B) * 12
    for k, (nm, a, dx, dy, t0) in enumerate((("쇳가루", "iron", 0, 44, .5), ("소금", "salt", -12, 52, 1.1), ("활성탄(숯)", "carb", -46, 46, 1.7), ("질석", "verm", 14, -46, 2.3))):
        if t > B + t0: x, y = at(t, "mix", i, a); tag(h, (x, y), (int(clamp(x + dx, 18, 288 - 12 * len(nm))), int(y + dy)), nm)
def ov_c(h, t):
    i = (t - C) * 12
    if t < C2: card(h, t, C, "산소와 만나면(확대)", "쇠가 녹슨다"); t > C + .5 and tag(h, at(t, "rust", i, "iron"), (28, 432), "쇳가루"); t > C + 1.2 and chip(h, (196, 446), "파란 쌍 = 산소")
    else: card(h, t, C2, "녹스는 속도를 올리는", "소금 + 숯가루"); tag(h, at(t, "rust", i, "salt"), (236, 236), "소금"); t > C2 + .6 and tag(h, at(t, "rust", i, "carb"), (28, 236), "숯가루")
def ov_f(h, t):
    card(h, t, F, "같은 양이라면(개념도)", "덩어리 → 고운 가루"); i = (t - F) * 12; tag(h, at(t, "fine", i, "l"), (40, 212), "덩어리"); t > F + .5 and tag(h, at(t, "fine", i, "r"), (222, 212), "고운 가루")
def ov_a2(h, t): card(h, t, A2, "다들 하던 그 동작", "흔들흔들"); t > A2 + .8 and chip(h, (118, 468), "공기가 더 닿게")
def ov_v(h, t): card(h, t, V_, "뜯기 전", "산소 차단"); i = (t - V_) * 12; t > V_ + .4 and tag(h, at(t, "film", i, "film"), (230, 452), "겉비닐"); t > V_ + 1 and tag(h, at(t, "film", i, "pack"), (30, 452), "속 핫팩")
def ov_r(h, t): card(h, t, R2, "쇳가루가 다 녹슬면", "반응 끝, 식는다"); t > R2 + 1 and chip(h, (60, 456), "제품마다 다름, 보통 수 시간")
def ov_bu(h, t): y = card(h, t, BU, "피부에 오래 닿으면", None, (50, 104, 310, 188)); num(h, y, 160, "40~45", "도"); t > BU + 1.8 and tag(h, at(t, "burn", (t - BU) * 12, "red"), (150, 446), "저온화상")
def ov_co(h, t): y = card(h, t, CO, "흐르는 물에", None, (50, 104, 310, 188)); num(h, y, 160, str(max(1, int(10 * out_cubic(seg(t, CO, CO + 1.2))))), "분"); chip(h, (60, 470), "질병관리청 권고(언론 인용)")
def ov_e(h, t): card(h, t, A3, "근무 때 핫팩 명당은?", "주머니·발·허리")
z = lambda a, b, z0, z1, cx=180, cy=330: (lambda t: (cx, cy, z0 + (z1 - z0) * in_out(seg(t, a, b))))
ep.scenes = [(0, s_a, z(0, B, 1.0, 1.04, 190, 330), ov_a), (B, s_b, z(B, C, 1.12, 1.0, 180, 380), ov_b), (C, s_c, lambda t: (180, 330, 1.45 - .45 * out_cubic(seg(t, C, C + 1.2)) + .10 * in_out(seg(t, C2, F))), ov_c),
    (F, s_f, z(F, A2, 1.0, 1.05, 180, 370), ov_f), (A2, s_a2, z(A2, V_, 1.0, 1.03, 180, 340), ov_a2), (V_, s_v, z(V_, R2, 1.0, 1.07, 190, 370), ov_v), (R2, s_r2, z(R2, BU, 1.12, 1.0), ov_r), (BU, s_bu, z(BU, CO, 1.0, 1.08, 170, 360), ov_bu), (CO, s_co, z(CO, A3, 1.06, 1.0, 170, 330), ov_co), (A3, s_a3, z(A3, T, 1.04, 1.0, 190, 330), ov_e)]
SFX = [(round(.05 + i * .25, 2), "tick") for i in range(8)] + [(0.0, "whoosh_soft"), (1.0, "whoosh_soft"), (2.0, "pop_low"), (3.2, "blip"), (B, "whoosh_rise"), (B + .5, "pop_low"), (B + 1.1, "pop_low"), (B + 1.7, "pop_low"), (B + 2.3, "pop_low"), (C, "whoosh_rise"), (C + .5, "blip"), (C2, "pop_low"), (C2 + .6, "blip"), (F, "whoosh_soft"), (F + .5, "blip"), (A2, "whoosh_rise"), (A2 + .8, "pop_low"), (V_, "whoosh_soft"), (V_ + .4, "blip"), (V_ + 1, "blip"), (R2, "whoosh_soft"), (R2 + 1, "pop_low"), (BU, "whoosh_soft"), (BU + 1.8, "lock_beep"), (CO, "whoosh_soft"), (A3, "pop_low"), (A3 + 1.6, "coin_get")] + \
      [(round(B + .4 + i * .17, 2), "tick") for i in range(18)] + [(round(C + 1 + i * .5, 2), "blip") for i in range(11)] + [(round(F + .7 + i * .22, 2), "tick") for i in range(12)] + [(round(A2 + .1 + i * .25, 2), "tick") for i in range(12)] + [(round(V_ + .6 + i * .45, 2), "tick") for i in range(6)] + [(round(CO + i * .12, 2), "tick") for i in range(10)]
frame = ep.frame
if __name__ == "__main__":
    if "--warm" in sys.argv: G.warm([(D, n, i, kw(n, i)) for n in N for i in range(N[n])])
    else: ep.run(SFX, "ocean")
