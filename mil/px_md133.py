"""MD133 영점사격 (군대 공감 원리, 픽셀 v3 밝은 톤, 33.8초) → out/MD133/MD133.mp4 + contact.png
사용: python mil/px_md133.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_zero.py → out/px3_md133)
흐름: 맑은 사격장의 엎드려쏴 → 옆에서: 곧은 조준선과 휘는 탄도 → 조준구 확대 → 두 번 가로지름·영점 → 표적지 3발·탄착군
→ 가늠쇠·가늠자 조정 → 다시 3발 → 첫 장면. 선과 휘어짐은 크게 과장한 개략 그림."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP; PP.setup()
px.SAFE = True
D = "out/px3_md133"; T = 33.8; ep = Ep("MD133", T, D, colors=22); A = ep.anc
z = lambda t, a, b, z0, z1, d=.8: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))

@lru_cache(None)
def backdrop(hz, seed=5):
    im = L.sky(hz, seed).copy(); im = L.ridge(im, hz, 48, 15, (K[1], K[2], K[3])); return L.ridge(im, hz, 22, 21, (K[0], K[1], K[2]), 40, 40)
def base(n):
    hz = max(100, min(470, int(A(n)["hz"][1]) + 1)); return ep.over(backdrop(hz).copy(), n, hz=hz)
def breeze(im, t, y0=250, y1=600): return L.dust(im, t, 24, 5, y0, y1, -20, (K[5], CREAM[1], E[2]))
def front(im, t, y): return L.meadow(im, t, y, 3, t * 5)

# ---------------- A) 사로의 엎드려쏴 ----------------
def hero(t):
    im = base("hero"); return front(breeze(im, t), t, 596)

# ---------------- B) 옆에서: 조준선과 탄도 ----------------
SA = A("side"); SG, MZ, TG = SA["sight"], SA["muz"], SA["tg"]; H_ = 66
def sl(u): return (SG[0] + (TG[0] - SG[0]) * u, SG[1] + (TG[1] - SG[1]) * u)
def traj(u): return (MZ[0] + (TG[0] - MZ[0]) * u, MZ[1] + (TG[1] - MZ[1]) * u - 4 * H_ * u * (1 - u))
def stroke(d, P, c, w=2):
    if len(P) > 1: d.line(P, fill=INK, width=w + 4, joint="curve"); d.line(P, fill=c, width=w, joint="curve")
def bullet(d, u):
    x, y = traj(u); x2, y2 = traj(max(0, u - .03)); d.line([x2, y2, x, y], fill=INK, width=7); d.line([x2, y2, x, y], fill=GOLD[1], width=4); d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=CREAM[2], outline=INK)
def side(t):
    im = base("side"); d = ImageDraw.Draw(im); eye = out_cubic(seg(t, 2.9, 3.8))
    if t < 5.8:                                                                                                  # 조준선
        stroke(d, [sl(0), sl(eye)], L.RED, 3); px.dotted(d, [sl(eye * q / 40) for q in range(41)], 1, CREAM[2], 4, 6, t * 30)
    elif t < 8.8:                                                                                                # 휘는 탄도
        stroke(d, [sl(0), sl(1)], L.RED, 2); u = seg(t, 6.0, 7.8) * 1.14; stroke(d, [traj(u * q / 40) for q in range(41)], GOLD[1], 3); bullet(d, min(1.14, u) if t < 7.8 else (t * .9) % 1.14)
    else:
        stroke(d, [sl(0), sl(1.12)], L.RED, 2); u = in_out(seg(t, 11.9, 13.8)) * 1.14 if t < 15 else 1.14
        stroke(d, [traj(u * q / 50) for q in range(51)], GOLD[1], 3); bullet(d, u if t < 13.8 else (t * .8) % 1.14)
        cross = next(q / 200 for q in range(1, 200) if traj(q / 200)[1] <= sl((traj(q / 200)[0] - SG[0]) / (TG[0] - SG[0]))[1])
        for k, q in enumerate((cross, 1.0)):
            if u >= q or t >= 15:
                x, y = traj(q); r = 8 + int(2 * math.sin(t * 7 + k * 2)); d.ellipse([x - r, y - r, x + r, y + r], outline=INK, width=4); d.ellipse([x - r, y - r, x + r, y + r], outline=CREAM[2], width=2)
    return front(breeze(im, t), t, 560)

# ---------------- C) 조준구 가까이 ----------------
RF = A("sight"); FR, RR, MU = RF["front"], RF["rear"], RF["muz"]
def shop(t):
    hz = 430; im = backdrop(hz, 11).copy(); g = np.clip(YS - hz, 3, None); im = put(im, L.steps(np.clip(L.fbm((XS - 180) / g * 9 + 40, 900 / g, 12) * 1.3 - .15, 0, 1), E, .6), YS >= hz); return L.meadow(im, t, 500, 9, t * 6)
def sight(t, adjust=False):
    im = shop(t); bob = int(round(2 * math.sin(t * 2.2))); im = ep.over(im, "sight", 0, bob); d = ImageDraw.Draw(im)
    fx, fy, rx, ry = FR[0], FR[1] + bob - 3, RR[0], RR[1] + bob - 3; m = (fy - ry) / (fx - rx); u = 1 if adjust else out_cubic(seg(t, 8.9, 9.7))
    x0 = max(18, rx - 40); x1 = x0 + (342 - x0) * u; stroke(d, [(x0, ry + (x0 - rx) * m), (x1, ry + (x1 - rx) * m)], L.RED, 2)
    if not adjust and t > 9.7:
        v = out_cubic(seg(t, 9.7, 10.4)); y = MU[1] + bob; stroke(d, [(MU[0] - 190, y), (MU[0] - 190 + 186 * v, y)], CREAM[2], 2)
        if t > 10.5:
            x = MU[0] - 30; yy = ry + (x - rx) * m
            for a, b, s in ((yy + 4, y - 4, 1), (y - 4, yy + 4, -1)): d.line([x, a, x, b], fill=GOLD[1], width=2); d.polygon([(x - 4, b - 6 * s), (x + 4, b - 6 * s), (x, b)], fill=GOLD[1])
    if adjust:
        for k, (x, y) in enumerate(((fx, fy), (rx, ry))):
            off = int(8 * math.sin(t * 5 + k * 1.6)); d.ellipse([x - 16, y - 14, x + 16, y + 18], outline=CREAM[2], width=2)
            for s in (-1, 1): yy = y + s * 30 + off; d.polygon([(x - 9, yy), (x + 9, yy), (x, yy + 11 * s)], fill=GOLD[1], outline=INK)
    return breeze(im, t, 200, 560)

# ---------------- D) 표적지 ----------------
TA = A("target"); C = TA["p0"]; UX = TA["p1"][0] - C[0]; UY = TA["p2"][1] - C[1]                      # UX·UY = 판의 0.24m
def at_board(a, b): return (C[0] + a * UX, C[1] + b * UY)
G1 = ((.62, .55), (1.02, .72), (.70, 1.04)); G2 = ((-.14, -.10), (.18, -.02), (-.02, .22))
def hole(d, x, y, age):
    if age < 0: return
    r = 5 + int(6 * max(0, 1 - age * 5)); d.ellipse([x - r - 2, y - r - 2, x + r + 2, y + r + 2], fill=CREAM[2], outline=INK); d.ellipse([x - r + 1, y - r + 1, x + r - 1, y + r - 1], fill=INK)
    if age < .15: px.star(d, x, y, 18)
def tri(d, P, c, t):
    for i in range(3): px.dotted(d, [(P[i][0] + (P[(i + 1) % 3][0] - P[i][0]) * q / 20, P[i][1] + (P[(i + 1) % 3][1] - P[i][1]) * q / 20) for q in range(21)], 1, c, 5, 3, t * 24)
def board(t):
    im = base("target"); d = ImageDraw.Draw(im)
    if t < 27:
        for i, p in enumerate(G1): hole(d, *at_board(*p), t - (18.5 + i * .7))
        if t >= 21.2:
            P = [at_board(*p) for p in G1]; tri(d, P, L.RED, t); cx, cy = sum(p[0] for p in P) / 3, sum(p[1] for p in P) / 3; r = 6; d.line([cx - r, cy, cx + r, cy], fill=L.RED, width=3); d.line([cx, cy - r, cx, cy + r], fill=L.RED, width=3)
            if t >= 22.2: v = out_cubic(seg(t, 22.2, 23.0)); e = (cx + (C[0] - cx) * v, cy + (C[1] - cy) * v); stroke(d, [(cx, cy), e], GOLD[1], 3)
    else:
        for p in G1: x, y = at_board(*p); d.ellipse([x - 4, y - 4, x + 4, y + 4], outline=S[1])
        for i, p in enumerate(G2): hole(d, *at_board(*p), t - (27.3 + i * .55))
        if t >= 29.0: tri(d, [at_board(*p) for p in G2], GOLD[1], t); r = 30 + 8 * math.sin(t * 6); d.ellipse([C[0] - r, C[1] - r, C[0] + r, C[1] + r], outline=GOLD[1], width=3)
    return front(breeze(im, t, 200, 600), t, 590)

c_side = lambda a, b, z0=1.12: (lambda t: (180, 345, z(t, a, b, z0, 1.04)))
ep.scenes = [(0, hero, lambda t: (196, 326, z(t, 0, 2.8, 1.16, 1.10))), (2.8, side, c_side(2.8, 8.8)), (8.8, sight, lambda t: (180, 320, z(t, 8.8, 11.8, 1.20, 1.02))),
    (11.8, side, c_side(11.8, 18.0, 1.14)), (18.0, board, lambda t: (180, 318, z(t, 18, 21, 1.02, 1.08))), (21.0, board, lambda t: (184, 322, 1.08 + .16 * in_out(seg(t, 21, 23.6)))),
    (24.0, lambda t: sight(t, True), lambda t: (180, 320, z(t, 24, 27, 1.16, 1.03))), (27.0, board, lambda t: (182, 320, z(t, 27, 30.4, 1.22, 1.08))),
    (30.4, hero, lambda t: (196, 326, 1.08 + .08 * seg(t, 30.4, T)))]

# ---------------- 글자(고정층) ----------------
def card(h, t, t0, small, large, c=INK):
    k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); px.text(d, (180, 150 + k), large, c, FB22, "mt")
def mini(h, t, t0):
    """빗나간 표적 작은 카드"""
    d = ImageDraw.Draw(h); x, y = 214, 196; d.rectangle([x + 3, y + 3, x + 83, y + 83], fill=INK); d.rectangle([x, y, x + 80, y + 80], fill=CREAM[2], outline=INK)
    for k in range(1, 4): d.line([x + k * 20, y + 4, x + k * 20, y + 76], fill=S[1]); d.line([x + 4, y + k * 20, x + 76, y + k * 20], fill=S[1])
    d.rectangle([x + 32, y + 32, x + 48, y + 48], fill=INK)
    for i, (a, b) in enumerate(((58, 56), (68, 60), (60, 68))):
        if t >= t0 + i * .3: d.ellipse([x + a - 4, y + b - 4, x + a + 4, y + b + 4], fill=L.RED, outline=INK)
def o1(h, t): card(h, t, -1, "똑바로 겨눠도 빗나간다?", "답은 25m · 3발", GOLD[0]); mini(h, t, -1 if t < 0 else .5)
def o2(h, t):
    if t < 5.8:
        card(h, t, 2.9, "눈이 보는 길", "조준선 = 직선", L.RED)
    else:
        card(h, t, 5.9, "총알이 가는 길", "탄도 = 곡선", GOLD[0])
        if t > 6.6: tag(h, ep.at(t, *traj(.5)), (150, 250), "총알")
    if t > 3.8: tag(h, ep.at(t, *sl(.7)), (210, 438), "조준선")
def o3(h, t):
    card(h, t, 8.9, "눈의 선은", "총열보다 위", GOLD[0])
    if t > 9.6: tag(h, ep.at(t, RR[0] + 46, RR[1] + (FR[1] - RR[1]) * .2 - 4), (96, 214), "조준선")
    if t > 10.3: tag(h, ep.at(t, MU[0] - 120, MU[1]), (64, 452), "총열의 선")
def o4(h, t):
    if t < 15:
        card(h, t, 11.9, "조준선을", "두 번 지난다", GOLD[0])
    else:
        card(h, t, 15.1, "정한 거리에서", "만나게 = 영점", L.RED)
        if t > 15.8: tag(h, ep.at(t, *TG), (256, 252), "표적")
    if t > 14.0: tag(h, ep.at(t, *traj(.5)), (150, 250), "탄도")
    tag(h, ep.at(t, *sl(.62)), (188, 438), "조준선")
def o5(h, t):
    card(h, t, 18.1, "25m 표적", "3발 사격", GOLD[0])
def o6(h, t):
    card(h, t, 21.1, "가운데보다", "모인 자리", L.RED)
    if t > 21.6: tag(h, ep.at(t, *at_board(.8, 1.1)), (188, 456), "탄착군")
def o7(h, t):
    card(h, t, 24.1, "가늠쇠·가늠자", "옮기기", GOLD[0])
    if t > 24.6: tag(h, ep.at(t, FR[0], FR[1]), (236, 214), "가늠쇠")
    if t > 25.2: tag(h, ep.at(t, RR[0], RR[1] + 14), (40, 452), "가늠자")
def o8(h, t):
    card(h, t, 27.1, "다시 3발" if t < 29 else "탄착군이 가운데로", "확인 사격" if t < 29 else "영점 완료", L.RED if t >= 29 else GOLD[0])
def o9(h, t):
    if t < 32.4: card(h, t, 30.5, "빗나갔다면", "영점부터!", L.RED)
    else: card(h, t, 32.4, "똑바로 겨눠도 빗나간다?", "답은 25m · 3발", GOLD[0])
    mini(h, t, 30.8)
ep.scenes = [(*q, o) for q, o in zip(ep.scenes, (o1, o2, o3, o4, o5, o6, o7, o8, o9))]
SFX = [(0, "whoosh_rise"), (.4, "pop_low"), (1.4, "blip"), (2.8, "whoosh_soft"), (2.9, "lock_beep"), (4.6, "blip_soft"), (5.8, "whoosh_soft"), (6.0, "zap"), (7.8, "blip"), (8.8, "whoosh_soft"), (8.9, "clank"), (9.7, "blip"), (10.5, "tick"), (11.8, "whoosh_rise"), (11.9, "zap"), (13.0, "blip"), (13.8, "coin_get"), (15.0, "pop_low"), (15.8, "lock_beep"), (17.0, "blip_soft"),
       (18.0, "whoosh_soft"), (18.5, "hit_crunch"), (19.2, "hit_crunch"), (19.9, "hit_crunch"), (21.0, "whoosh_soft"), (21.2, "blip"), (22.2, "tick"), (23.0, "pop_low"), (24.0, "whoosh_soft"), (24.6, "clank"), (25.2, "clank"), (26.0, "tick"), (26.4, "tick"), (27.0, "whoosh_soft"), (27.3, "hit_crunch"), (27.85, "hit_crunch"), (28.4, "hit_crunch"), (29.0, "coin_get"), (30.4, "whoosh_rise"), (30.5, "pop_low"), (32.0, "blip"), (33.0, "lock_beep")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "briefing")
