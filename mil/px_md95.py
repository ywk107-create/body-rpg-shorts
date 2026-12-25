"""MD95 소화기사용법 (픽셀 v3, 36초) → out/MD95/MD95.mp4 + contact.png
사용: python mil/px_md95.py [--warm | --still 초… | --preview 초…]   (3D = mil/assets_px_exting.py → out/px3_md95)
흐름: 복도 소화기로 다가가 바늘 확대(빨강→초록 칸) → 4단계 → 옮기고 → 안전핀 뽑고 → 바람 등지고 → 쓸듯이 → 식용유 불에 물 금지(튀는 순간) → 수명 → 첫 장면
안전 정보: 순서·문장은 mil/specs/MD95.json(행안부·소방청)과 같다. 생활관·부엌은 개략."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px, px_ppl as PP, px_eset as G
from px_kit3 import Ep, pop, tag
from px import W, H, INK, CREAM, GOLD, FB11, FB22, text, big, sign, chip, seg, in_out, out_cubic, clamp
import px_tone; px_tone.day()                                                   # 밝은 톤(사용자 확정 2026-12-25)
L = PP.setup(); K, E, S = L.K, L.E, L.S; px.SAFE = True
D, T = "out/px3_md95", 36.0
ep = Ep("MD95", T, D, 48)
GA, ST, S1, S2, S3, S4, OI, BO, LI, QU = 3.0, 6.4, 9.0, 12.2, 15.4, 18.8, 22.4, 25.4, 29.0, 32.4
N = dict(hall=24, gauge=44, carry=42, bin=24, pin=40, aim=48, pan=24, boom=44)
LAMP = dict(hall=(190, 350, 250, 330), gauge=(200, 330, 260, 360), carry=(200, 330, 260, 330), bin=(190, 370, 260, 300), pin=(180, 370, 250, 330), aim=(200, 380, 300, 250), pan=(190, 360, 250, 300), boom=(190, 350, 250, 330))
def kw(n, i): return dict(hz=int(clamp(G.anc(D, n, i)["hz"][1], -400, 600)) if n != "gauge" else 60)
def lay(n, i): i = int(clamp(i, 0, N[n] - 1)); return G.lay(D, n, i, **kw(n, i))
def sky(hz, t): return L.ridge(L.sky(int(clamp(hz, 60, 600)), 3, drift=int(t * 5)), clamp(hz, 60, 600), 46, 5, (K[0], K[1], K[2]), trees=0)
def shot(n, i, t, hz=None): i = int(clamp(i, 0, N[n] - 1)); im = sky(hz or G.anc(D, n, i)["hz"][1], t).copy(); q = lay(n, i); im.paste(q, (0, 0), q); return im
def an(n, i, k): return G.anc(D, n, int(clamp(i, 0, N[n] - 1)))[k][:2]
def motes(im, t, n=18): return L.dust(im, t, n, 4, 100, 520, -9, (CREAM[1], S[1], K[4]))
def blaze(im, t, x, y, s, k=1.0, seed=1):
    """불: 일렁이는 불덩이 + 연기 + 둘레에 번지는 빛"""
    if k <= .02: return im
    im = L.smoke(im, [(x + 7 * j + 5 * math.sin(t * 2 + j), y - s * (1.3 + .55 * j) - (t * 26 + j * 9) % 18, s * (.34 + .13 * j)) for j in range(5)], 3, (K[0], K[1], K[2], (92, 88, 92)), .85, 15, t)
    im = L.light_splash(im, np.ones((H, W), bool), x, y - s * .4, s * 3.0, (226, 132, 58), (250, 196, 104), .24 * k * (1 + .1 * math.sin(t * 13)))
    return L.fire(im, [(x + s * .10 * math.sin(t * 9), y - s * .38, s * .52, s * .62, 0), (x - s * .28, y - s * .20, s * .30, s * .42, -8), (x + s * .30, y - s * .22, s * .28, s * .46, 8), (x + s * .06 * math.sin(t * 7), y - s * 1.0, s * .24, s * .48 * (1 + .15 * math.sin(t * 11)), 0)], seed, 13 * s / 60 + 5, t=t, heat=k)
def s_hall(t): return motes(shot("hall", int(t * 12) % 24, t), t)
def s_gauge(t): return motes(shot("gauge", (t - GA) * 12, t), t)
def s_step(t):
    im = shot("pan", int(t * 12) % 24, t); return blaze(im, t, *an("pan", int(t * 12) % 24, "oil"), 62)
def s_bin(t): i = int(t * 12) % 24; x, y = an("bin", i, "fire"); return blaze(shot("bin", i, t), t, x, y + 6, 84)
def s_carry(t):
    i = (t - S1) * 12.6; im = shot("carry", i, t); x, y = an("carry", i, "fire"); return blaze(im, t, x, y + 4, 60) if x < 460 else motes(im, t)
def s_pin(t): return motes(shot("pin", (t - S2) * 12.6, t), t)
def powder(im, t, p, q, k):
    """노즐에서 불까지 뿜는 하얀 분말"""
    for j in range(9): u = ((t * 1.9 + j / 9) % 1); x, y = p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u + 16 * math.sin(math.pi * u) * -.5; im = L.smoke(im, [(x, y, (5 + 24 * u) * k), (x + 5, y - 6 * u, (4 + 16 * u) * k)], 5 + j, ((150, 156, 164), (196, 196, 190), (228, 222, 204), (246, 242, 226)), .95 * (1 - .35 * u), 10, t)
    return im
def wind(im, t, k=1.0):
    d = ImageDraw.Draw(im)
    for j in range(12):
        y = 236 + j * 21 + 5 * math.sin(j * 2.2); x = (t * (150 + 13 * (j % 4)) + j * 97) % 520 - 110; w = 34 + 9 * (j % 4); pts = [(x + s, y + 3 * math.sin((x + s) / 26 + j)) for s in range(0, w, 3)]; d.line(pts, fill=(196, 208, 204) if j % 2 else (132, 152, 158), width=2 if j % 3 == 0 else 1)
    return L.dust(im, t, 26, 6, 380, 560, 90, (E[2], (170, 160, 130), K[3]))
def s_aim(t):
    if t < S4: i = int((t - S3) * 12) % 24; im = shot("aim", i, t); return wind(blaze(im, t, *an("aim", i, "fire"), 58), t)
    i = 24 + int((t - S4) * 12) % 24; im = shot("aim", i, t); k = 1 - in_out(seg(t, S4 + .8, S4 + 3.2)); x, y = an("aim", i, "fire"); im = blaze(im, t, x, y + 4 * (1 - k), 22 + 38 * k, .35 + .65 * k) if k > .02 else im
    im = L.smoke(im, [(x + 9 * j - 16, y - 6 - 5 * (j % 2), 15 + 4 * (j % 3)) for j in range(5)], 9, ((110, 116, 126), (168, 172, 172), (214, 210, 194), (240, 236, 220)), (1 - k) * .9, 12, t) if k < .9 else im; return powder(im, t, an("aim", i, "tip"), an("aim", i, "to"), min(1, (t - S4) * 3))
def s_boom(t):
    i = (t - BO) * 12.4; im = shot("boom", i, t); p = an("boom", i, "oil"); h = clamp((i - 12) / 5) * (1 - .35 * clamp((i - 28) / 16)); im = blaze(im, t, p[0], p[1], 58 + 74 * h)
    return L.debris(im, max(0, (i - 12) / 12.4), 46, p[0], p[1] - 10, 3, (60, 230), (-165, -15), 260, 1.6, (K[4], K[5], GOLD[1], (206, 120, 58))) if i > 12 else im
def s_life(t): return motes(shot("gauge", 28 + int((t - LI) * 5) % 16, t), t)

# ---------------- 글자(고정층) ----------------
def card(h, t, t0, small, large, box=(50, 104, 310, 180)): y = pop(t, t0); sign(h, [box[0], box[1] + y, box[2], box[3] + y], small); large and text(ImageDraw.Draw(h), (180, 138 + y), large, INK, FB22, "mt"); return y
def stepc(h, t, t0, n, small, large):
    """단계 카드: 큰 번호 + 동작"""
    y = pop(t, t0); sign(h, [50, 104 + y, 310, 188 + y], small); big(h, (92, 158 + y), str(n), GOLD[1], scale=2); text(ImageDraw.Draw(h), (196, 146 + y), large, INK, FB22, "mt")
    for k in range(4): d = ImageDraw.Draw(h); x = 128 + k * 28; d.rectangle([x, 196, x + 21, 201], fill=GOLD[1] if k < n else (52, 56, 62), outline=INK)
def at(t, n, i, k): return ep.at(t, *an(n, i, k))
def ov_h(h, t): card(h, t, 0, "소화기 바늘, 지금", "무슨 색인가요?"); t > .7 and tag(h, at(t, "hall", 0, "g"), (212, 236), "압력계")
def ov_g(h, t):
    card(h, t, GA, "소방청 점검 안내", "초록 칸이 정상"); i = (t - GA) * 12; t > GA + 1.7 and tag(h, at(t, "gauge", i, "gr"), (34, 212), "초록 칸 = 정상")
def ov_s(h, t):
    card(h, t, ST, "불이 났다면", "딱 4단계")
    for k, s in enumerate(("옮기고", "뽑고", "등지고", "쓸고")):
        if t > ST + .5 + k * .4: chip(h, (30 + k * 64, 454), s)
def ov_1(h, t): stepc(h, t, S1, 1, "불난 곳으로", "옮긴다")
def ov_2(h, t): stepc(h, t, S2, 2, "손잡이에 꽂힌", "안전핀 뽑기"); t < S2 + 1.0 and tag(h, at(t, "pin", (t - S2) * 12.6, "pin"), (30, 240), "안전핀")
def ov_3(h, t): stepc(h, t, S3, 3, "호스는 불 쪽으로", "바람 등지기"); t > S3 + .6 and chip(h, (40, 462), "바람 →"); 
def ov_4(h, t): stepc(h, t, S4, 4, "손잡이를 꽉 쥐고", "빗자루처럼")
def ov_o(h, t): card(h, t, OI, "식용유에 붙은 불에", "물은 절대 금지"); t > OI + .5 and tag(h, at(t, "pan", 0, "oil"), (212, 440), "뜨거운 기름")
def ov_b(h, t): t < BO + 1.0 and card(h, t, BO, "물이 닿는 순간", "폭발하듯 튄다") or t >= BO + 1.0 and card(h, 99, BO, "물이 닿는 순간", "폭발하듯 튄다")
def ov_l(h, t):
    y = pop(t, LI); d = sign(h, [50, 104 + y, 310, 188 + y], "소화기 수명(2026.12 기준)"); d = ImageDraw.Draw(h); b = big(h, (116, 158 + y), "10", GOLD[1], scale=2); text(d, (b[2] + 5, b[3] - 24), "년", INK, FB22)
    if t > LI + 1.3: b = big(h, (222, 158 + y), "+3", GOLD[1], scale=2); text(d, (b[2] + 5, b[3] - 24), "년", INK, FB22); chip(h, (72, 462), "검사 합격하면 1회 연장")
def ov_q(h, t): card(h, t, QU, "우리 집 소화기 바늘은", "무슨 색?"); tag(h, at(t, "hall", 0, "g"), (212, 236), "압력계")
z = lambda a, b, z0, z1, cx=180, cy=330: (lambda t: (cx, cy, z0 + (z1 - z0) * in_out(seg(t, a, b))))
def push(t): x, y = an("hall", 0, "g"); return x, y + 60 * (1 - seg(t, 1.6, GA)), 1.0 + .06 * seg(t, 0, 1.6) + 1.2 * in_out(seg(t, 1.6, GA)) ** 1.6
ep.scenes = [(0, s_hall, push, ov_h), (GA, s_gauge, z(GA, ST, 1.0, 1.10, 180, 290), ov_g), (ST, s_bin, z(ST, S1, 1.0, 1.10, 180, 360), ov_s), (S1, s_carry, z(S1, S2, 1.06, 1.0), ov_1), (S2, s_pin, z(S2, S3, 1.0, 1.10, 150, 380), ov_2), (S3, s_aim, z(S3, S4, 1.10, 1.14, 215, 350), ov_3), (S4, s_aim, z(S4, OI, 1.14, 1.18, 215, 350), ov_4),
    (OI, s_step, z(OI, BO, 1.12, 1.0, 180, 360), ov_o), (BO, s_boom, z(BO, LI, 1.08, 1.0, 180, 360), ov_b), (LI, s_life, z(LI, QU, 1.10, 1.0, 180, 290), ov_l), (QU, s_hall, z(QU, T, 1.14, 1.0, 180, 340), ov_q)]
ep.shakes = [(BO + 1.0, 3)]
SFX = [(0.0, "whoosh_soft"), (.7, "blip"), (1.8, "whoosh_rise"), (GA, "pop_low"), (GA + 1.6, "lock_beep"), (ST, "whoosh_soft"), (S1, "whoosh_rise"), (S2, "pop_low"), (S2 + 1.2, "clank"), (S3, "whoosh_soft"), (S3 + .6, "whoosh_soft"), (S3 + 1.7, "whoosh_soft"), (S3 + 2.6, "whoosh_soft"), (S4, "pop_low"), (S4 + .2, "whoosh_rise"), (S4 + 1.2, "whoosh_soft"), (S4 + 2.2, "whoosh_soft"), (S4 + 3.1, "coin_get"), (OI, "whoosh_soft"), (OI + .5, "blip"), (BO, "whoosh_soft"), (BO + 1.0, "boom"), (BO + 1.1, "clank"), (LI, "pop_low"), (LI + 1.3, "clank"), (QU, "whoosh_soft"), (QU + .8, "blip"), (QU + 1.8, "coin_get")] + \
      [(round(ST + .5 + k * .4, 2), "clank") for k in range(4)] + [(round(S1 + .15 + k * .52, 2), "tick") for k in range(6)] + [(round(GA + .4 + k * .2, 2), "tick") for k in range(7)] + [(round(BO + 1.3 + k * .25, 2), "tick") for k in range(8)] + [(round(LI + .1 + k * .12, 2), "tick") for k in range(9)]
frame = ep.frame
if __name__ == "__main__":
    if "--warm" in sys.argv: G.warm([(D, n, i, kw(n, i)) for n in N for i in range(N[n])])
    else: ep.run(SFX, "briefing")
