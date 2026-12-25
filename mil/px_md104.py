"""MD104 병사 휴대폰은 언제부터 됐을까 (픽셀 v3, 33초) → out/MD104/MD104.mp4 + contact.png
사용: python mil/px_md104.py [--preview 초 초 …]   (3D 층은 mil/assets_px_phone.py → out/px3_md104)
흐름: 17:59가 18:00으로 넘어가며 폰이 켜짐 → 저녁 생활관에서 폰 보는 병사 → 달력 2019.4 → 2020.7.1 → 일과 마치고 돌아오는 병사들 → 24시간 문자판(평일 3시간·휴일)
→ 폰 뒷면 카메라로 줌 → 카메라 단면(보안 앱이 촬영 차단) → 주말의 훈련병 → 다시 생활관
사실·출처는 mil/specs/MD104.json. 휴대폰·생활관은 개략 그림. 글자는 모두 px.overlay 고정층."""
import json, math, os, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px, px_ppl as PP
from px import W, H, INK, CREAM, GOLD, FB11, FB22, text, big, sign, tag, leader, chip, seg, in_out, out_cubic, in_cubic, out_back, clamp, overlay
import px_tone; px_tone.day()                                                   # 밝은 톤(사용자 확정 2026-12-25)
L = PP.setup(); K, E, O, S, XS, YS, BT = L.K, L.E, L.O, L.S, L.XS, L.YS, L.BT
px.SAFE = True
FPS, T, OUT, D = 30, 33.0, "out/MD104", "out/px3_md104"
B0, C0, C1, D0, E0, E1, F0, F1, G0, H0, I0 = 2.4, 6.2, 8.4, 11.0, 13.0, 15.8, 19.6, 22.4, 26.0, 28.6, 30.8
anc = lru_cache(None)(lambda n: json.load(open(f"{D}/{n}_anchors.json")))
def over(im, s, dx=0, dy=0): im.paste(s, (int(round(dx)), int(round(dy))), s); return im
@lru_cache(64)
def back(hz, drift): im = L.sky(hz, 3, drift=drift, sun=(318, None)); im = L.ridge(im, hz + 6, 74, 5, (K[1], K[2], K[3]), 90); return L.ridge(im, hz + 20, 44, 11, (K[0], K[1], K[2]), 54, 40)
MOTE = (K[4], K[5], CREAM[1]); SCR = ((86, 160, 176), (190, 232, 232))
def motes(im, t, n=34, y0=150, y1=560): return L.dust(im, t, n, 8, y0, y1, -9, MOTE)
def glow(im, lay, p, t, r=46, k=.55):
    """폰 화면 빛이 얼굴·손을 물들임"""
    m = np.asarray(lay)[..., 3] > 0; return L.light_splash(im, m, p[0], p[1] - 10, r + 3 * math.sin(t * 7) + 2 * math.sin(t * 17), SCR[0], SCR[1], k)
def scene_a(t):
    i = int(clamp(t * 12, 0, 29)); im = over(back(330, int(t * 5)).copy(), PP.seq(D, "desk", i)); x, y = anc(f"desk{i:03d}")["ph"]; u = seg(t, 1.45, 1.75)
    if u > 0: im = glow(im, PP.seq(D, "desk", i), (x, y), t, 78 * out_back(u), .42)
    if 1.42 < t < 2.2:                                                          # 켜지는 순간 진동 선
        d = ImageDraw.Draw(im)
        for s in (-1, 1):
            for q in range(3): r = 46 + 9 * q + int(t * 24) % 3; d.arc([x - r, y - r, x + r, y + r], (150 if s < 0 else -30), (210 if s < 0 else 30), fill=SCR[1] if q < 2 else SCR[0], width=2)
    return motes(im, t)
def use(t):
    i = int(t * 10) % 24; lay = PP.seq(D, "use", i); im = over(back(330, int(t * 5)).copy(), lay); return motes(glow(im, lay, anc(f"use{i:03d}")["ph"], t, 24, .16), t)
def scene_c(t): i = int(clamp((t - C0) * 9, 0, 13)) if t < C1 - .6 else 14 + int(clamp((t - C1 + .6) * 16, 0, 25)); return motes(PP.seq(D, "cal", i).convert("RGB"), t)
def scene_d(t): i = int(clamp((t - D0) * 12, 0, 29)); hz = int(anc(f"back{i:03d}")["hz"][1]); im = over(back(hz, int(t * 5)).copy(), PP.seq(D, "back", i, hz)); return L.dust(im, t, 30, 9, 300, 620, -20)
def scene_e(t): i = int(clamp((t - E0) * 12, 0, 19)) if t < E1 else 20 + int(clamp((t - E1) * 12, 0, 39)); return motes(PP.seq(D, "hours", i).convert("RGB"), t)
def ri(t): return int(clamp((t - F0) * 12, 0, 29))
def scene_f(t): return motes(PP.seq(D, "rear", ri(t)).convert("RGB"), t)
def li(t): return int(clamp((t - F1) * 15, 0, 59))
CIR = ((10, 20, 30), (16, 34, 46), (26, 54, 66), (44, 84, 92))
def scene_g(t):
    """카메라 단면: 빛줄기가 렌즈를 지나 모이다가 붉은 막에 막힌다"""
    i = li(t); im = PP.tissue(t, 12, CIR); d = ImageDraw.Draw(im); rn = np.random.RandomState(3)
    for k in range(9):                                                          # 뒤의 회로 줄
        x = rn.randint(6, 350); y = rn.randint(110, 560); w = rn.randint(40, 120); d.line([x, y, x, y + w, x + 24, y + w + 24], fill=CIR[3], width=2); d.ellipse([x + 21, y + w + 21, x + 28, y + w + 28], fill=CIR[2], outline=CIR[3]); q = (t * 40 + k * 23) % w; d.rectangle([x - 1, y + q, x + 1, y + q + 5], fill=SCR[1])
    im = over(im, PP.seq(D, "lens", i)); a = anc(f"lens{i:03d}"); (tx, ty), (bx, by), (sx, sy), (rx, _), (ex, _), (bl, _) = a["top"], a["blk"], a["sen"], a["r1"], a["edge"], a["blx"]; d = ImageDraw.Draw(im); shut = bl > bx - 30; yb = by - 8 if shut else sy; w0, w1 = (rx - tx), (ex - sx) * .55
    for k in range(-3, 4):                                                      # 빛줄기: 렌즈에서 꺾여 모임
        P = [(tx + k / 3 * w0 * 1.25 + (ty - 96) * .10, 96), (tx + k / 3 * w0, ty), (tx + k / 3 * w0 * .95, ty + (by - ty) * .30), (sx + k / 3 * w0 * .55, ty + (by - ty) * .62), (sx + k / 3 * w1 * (.75 if shut else 1), yb)]
        d.line(P, fill=GOLD[1], width=3); d.line(P, fill=K[5], width=1); seglen = [math.dist(p, q) for p, q in zip(P, P[1:])]; tot = sum(seglen)
        for q in range(4):
            r = ((t * 190 + q * tot / 4 + k * 17) % tot)
            for (p, e), l in zip(zip(P, P[1:]), seglen):
                if r <= l: x, y = p[0] + (e[0] - p[0]) * r / l, p[1] + (e[1] - p[1]) * r / l; d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=CREAM[2], outline=INK); break
                r -= l
        if shut: im = L.debris(im, (t * 1.4 + k * .21) % .8, 2, P[-1][0], P[-1][1], 9 + k, (30, 90), (-160, -20), 90, .8, (K[5], GOLD[1])); d = ImageDraw.Draw(im)
    if shut: m = np.asarray(PP.seq(D, "lens", i))[..., 3] > 0; im = L.light_splash(im, m, bx, by - 10, 70 + 8 * math.sin(t * 8), L.RED, K[4], .5)
    return L.dust(im, t, 30, 8, 110, 600, -10, (SCR[0], SCR[1], S[1]))
def scene_h(t):
    i = int(t * 10) % 24; lay = PP.seq(D, "tri", i); im = over(back(300, int(t * 5)).copy(), lay); a = anc(f"tri{i:03d}")
    for k in range(3): im = glow(im, lay, a[f"p{k}"], t + k, 24, .35)
    return motes(PP.grade(im, PP.DAWN), t)

# ---------------- 카메라 ----------------
def scene_at(t):
    if t < B0: x, y = anc("desk029")["ph"]; u = in_cubic(seg(t, 1.9, B0)); return scene_a, 180 + (x - 180) * u, 320 + (y - 320) * u, 1.0 + .06 * in_out(seg(t, 0, 1.9)) + 1.5 * u, ov_a
    if t < C0: return use, 170, 340, 1.35 - .35 * out_cubic(seg(t, B0, B0 + .8)) + .07 * seg(t, B0 + .8, C0), ov_b
    if t < D0: return scene_c, 180, 320, 1.0 + .10 * seg(t, C0, D0), ov_c
    if t < E0: return scene_d, 180, 320, 1.0 + .04 * seg(t, D0, E0), ov_d
    if t < F0: return scene_e, 180, 310, 1.10 - .10 * out_cubic(seg(t, E0, E0 + .8)) + .14 * seg(t, E0 + .4, F0), ov_e
    if t < F1: x, y = anc(f"rear{ri(t):03d}")["cam_"]; u = in_cubic(seg(t, 21.3, F1)); uc = out_cubic(seg(t, 21.3, 21.75)); return scene_f, 180 + (x - 180) * uc, 320 + (y - 320) * uc, 1.0 + .04 * seg(t, F0, 21.3) + 4.2 * u, ov_f
    if t < G0: return scene_g, 180, 330, 1.7 - .7 * out_cubic(seg(t, F1, F1 + .8)) + .05 * seg(t, F1 + .8, G0), ov_g
    if t < H0: return scene_h, 180, 330, 1.08 - .06 * out_cubic(seg(t, G0, G0 + .8)) + .03 * seg(t, G0 + 1, H0), ov_h
    return use, 170, 340, 1.0 + .10 * in_out(seg(t, H0, T)), ov_i
def at(t, p): _, cx, cy, z, _ = scene_at(t); x0, y0 = clamp(cx - W / z / 2, 0, W - W / z), clamp(cy - H / z / 2, 0, H - H / z); return (p[0] - x0) * z, (p[1] - y0) * z

# ---------------- 글자(고정층) ----------------
def pop(t, t0, h=26): return max(0, int(round(h * (1 - out_back(seg(t, t0, t0 + .35))))))
def card(h, t, t0, a, b): y = pop(t, t0) if t0 else 0; d = sign(h, [50, 104 + y, 310, 180 + y], a); text(d, (180, 138 + y), b, INK, FB22, "mt")
def num(h, t, t0, a, n, u, pre=None, x=165):
    y = pop(t, t0) if t0 else 0; sign(h, [50, 104 + y, 310, 188 + y], a); b = big(h, (x, 156 + y), n, GOLD[1], scale=2); d = ImageDraw.Draw(h); text(d, (b[2] + 7, b[3] - 24), u, INK, FB22); pre and text(d, (b[0] - 7, b[3] - 14), pre, INK, FB11, "ra")
def lab(h, t, p, dx, dy, s, y1=440):
    x, y = at(t, p); X, Y = int(clamp(x + dx, 20, 284 - 11 * len(s))), int(clamp(y + dy, 200, y1)); leader(ImageDraw.Draw(h), [int(clamp(x, 20, 292)), int(clamp(y, 196, y1 + 14)), X + 10, Y + 8], GOLD[1]); tag(h, (X, Y), s)
def ov_a(h, t):
    if t < 2.1: num(h, t, 0, "평일 저녁, 병사 폰이 켜진다", "18:00" if t > 1.35 or t < .07 else "17:59", "")
def ov_b(h, t):
    if t < 4.4: num(h, t, B0, "평일 일과 후", "18~21", "시", x=160)
    else: card(h, t, 4.4, "이건 언제부터", "됐을까?")
def ov_c(h, t):
    y = pop(t, C0 if t < C1 else C1); d = sign(h, [50, 104 + y, 310, 180 + y], "전 부대에서 시범 시작" if t < C1 else "모든 부대에서"); text(d, (180, 138 + y), "2019년 4월" if t < C1 else "2020.7.1 전면 시행", INK, FB22, "mt")
def ov_d(h, t): t < E0 - .1 and card(h, t, D0, "쓰는 때는", "일과를 마친 뒤")
def ov_e(h, t):
    if t < E1: num(h, t, E0, "평일 18:00 ~ 21:00", "3", "시간", "하루", 170)
    elif t < 17.9: card(h, t, E1, "휴일은 아침부터", "08:30 ~ 21:00")
    elif t < F0 - .1: y = pop(t, 17.9); sign(h, [40, 104 + y, 320, 188 + y], "휴일에 쓰는 시간"); b = big(h, (112, 156 + y), "12", GOLD[1], scale=2); d = ImageDraw.Draw(h); text(d, (b[2] + 6, b[3] - 24), "시간", INK, FB22); b2 = big(h, (b[2] + 88, 162 + y), "30", GOLD[1], scale=1); text(d, (b2[2] + 6, b2[3] - 20), "분", INK, FB22)
def ov_f(h, t):
    if t < 22.0: card(h, t, F0, "부대 안에서", "카메라는?")
def ov_g(h, t):
    if t < G0 - .1: card(h, t, F1, "보안 앱이", "촬영을 막는다")
    a = anc(f"lens{li(t):03d}")
    if 23.0 < t < G0 - .1: lab(h, t, a["sen"], -150, 40, "빛을 받는 센서", 450)
    if 24.4 < t < G0 - .1: lab(h, t, a["blk"], 60, -90, "촬영 차단")
def ov_h(h, t): t < H0 - .1 and num(h, t, G0, "2024년, 훈련병도 주말에", "1", "시간", "하루", 170)
def ov_i(h, t):
    if t < I0: card(h, t, H0, "병사는 그대로", "일과 후 원칙")
    else: num(h, t, I0, "충분할까요?", "3", "시간", "하루", 170)
    if t < I0: chip(h, (206, 196 + pop(t, H0 + .3, 10)), "2026년 12월 기준")

# ---------------- 타임라인 ----------------
CAPS = [(b["t"][0], b["t"][1], b["caption"], b["hl"]) for b in json.load(open(f"{px.ROOT}/mil/specs/MD104.json", encoding="utf-8"))["beats"]]
SFX = [(0.0, "whoosh_soft"), (.05, "pop_low")] + [(round(.2 + i * .1, 2), "tick") for i in range(9)] + [(1.35, "clank"), (1.45, "lock_beep"), (1.7, "blip"), (B0, "pop_low"), (3.0, "blip"), (3.6, "tick"), (4.4, "pop_low"), (5.2, "blip"), (5.8, "tick"), (C0, "whoosh_soft"), (6.3, "pop_low"), (7.0, "tick"), (7.8, "whoosh_rise"), (8.6, "clank"), (8.7, "coin_get"), (9.6, "blip"), (10.4, "tick")] + [(round(D0 + i * .667, 2), "tick") for i in range(3)] + [(D0, "whoosh_soft"), (11.1, "pop_low"), (E0, "pop_low")] + \
      [(round(13.2 + i * .16, 2), "tick") for i in range(7)] + [(14.4, "lock_beep"), (15.2, "blip"), (E1, "pop_low")] + [(round(16.0 + i * .16, 2), "tick") for i in range(12)] + [(17.9, "pop_low"), (18.1, "coin_get"), (19.0, "tick"), (F0, "whoosh_soft"), (19.8, "whoosh_rise"), (20.9, "clank"), (21.6, "whoosh_rise"), (F1, "pop_low"), (23.0, "blip"), (23.9, "whoosh_soft"), (24.4, "clank"), (24.5, "lock_beep"), (25.3, "tick"), (G0, "whoosh_soft"), (26.2, "pop_low"), (27.0, "blip"), (27.8, "blip"), (H0, "pop_low"), (29.0, "blip"), (29.8, "tick"), (I0, "pop_low"), (31.6, "blip"), (32.4, "tick")]
CUTS = (C0, D0, E0, F0, G0, H0)
BOUNDS = [(b - .3, b) for b in CUTS]
def frame(t):
    fn, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(fn(t), 24), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: g, ncx, ncy, nz, _ = scene_at(b + .001); out = px.dissolve(out, px.cam(px.limit(g(b + .001), 24), ncx, ncy, nz), seg(t, a, b))
    out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD104", SFX, (), only=[float(x) for x in sys.argv[sys.argv.index("--preview") + 1:]] or [1.1, 1.8, 3.4, 5.4, 7.4, 9.8, 12, 14.6, 18.6, 20.9, 23.4, 25.2, 27.4, 32])
    else: px.render_video(frame, T, OUT, "MD104", SFX, (), bgm="lab"); print("done")
