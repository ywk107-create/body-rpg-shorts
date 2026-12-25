"""MD126 DMZ 평화의 길 (픽셀 v3, 34초) → out/MD126/MD126.mp4 + contact.png
사용: python mil/px_md126.py [--preview 초 초 …]   (사람·해안 = mil/assets_px_coast.py, 지도 = mil/assets_px_map.py → out/px3_md126)
흐름: 해돋이 동해 해안 철책 옆길을 걷는 여행자들 → 실제 해안선 입체 지도 위로 강화→고성 길이 이어짐(코스 35개·시군 10곳) → 모래밭에 발자국을 남기며 걷는 뒷모습(2019.4.27)
→ 한반도 둘레길이 한 바퀴로 이어짐(2024.9.23, 약 4,500km) → 테마노선 입구 → 첫 장면으로 이어짐
사실·출처는 mil/specs/MD126.json. 휴전선·길 위치는 단순화, 풍경은 개략. 글자는 모두 px.overlay 고정층."""
import json, math, os, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px, px_ppl as PP, assets_px_map as MP
from px import W, H, INK, CREAM, GOLD, FB11, FB22, text, big, sign, tag, leader, chip, seg, in_out, out_cubic, in_cubic, out_back, clamp, overlay
import px_tone; px_tone.day()                                                   # 밝은 톤(사용자 확정 2026-12-25)
L = PP.setup(); K, E, O, S, XS, YS, BT, title = L.K, L.E, L.O, L.S, L.XS, L.YS, L.BT, L.title
px.SAFE = True
FPS, T, OUT, D = 30, 34.0, "out/MD126", "out/px3_md126"
B0, C0, D0, E0, F0 = 5.4, 13.8, 19.4, 28.0, 31.0
anc = lru_cache(None)(lambda n: json.load(open(f"{D}/{n}_anchors.json")))
view = lru_cache(None)(lambda n: MP.View(D, n))
RED3, GRN, BLU, TEAL = PP.PM["red"][1], ((44, 74, 40), (96, 140, 70), (190, 214, 130)), PP.PM["blue"][1], PP.PM["teal"][1]
@lru_cache(64)
def back(hz, drift, sun): return L.sky(hz, 3, drift=drift, sun=(sun, None))
def gulls(im, t, y0, seed=2, n=5):
    d = ImageDraw.Draw(im); rn = np.random.RandomState(seed)
    for k in range(n): x = (rn.uniform(0, 400) + t * rn.uniform(8, 15)) % 400 - 20; y = y0 + rn.uniform(-40, 40) + 5 * math.sin(t + k); f = 3.5 * math.sin(t * 7 + k * 2); d.line([x - 6, y - f, x - 2, y, x + 2, y, x + 6, y - f], fill=CREAM[2] if k % 2 else S[1], width=2)
    return im
def shore(t, n, i, sun=318, dx=0, gy=230):
    a = anc(f"{n}{i:03d}"); hz = int(a["hz"][1]); im = gulls(back(hz, int(t * 4), sun).copy(), t, gy); im = PP.seafill(im, PP.seq(D, n, i, hz), hz, t, dx, sun, 9); return PP.grade(L.dust(im, t, 22, 9, 330, 620, -20, (E[2], K[4], K[5])), PP.SUNRISE)
def scene_a(t): i = int(clamp(t * 12, 0, 64)); return shore(t, "walk", i, dx=t * 18)
def scene_g(t): i = 65 + int(clamp((t - F0) * 12, 0, 36)); return shore(t, "walk", i, dx=(t - F0 + 5.4) * 18)
def scene_c(t): i = int(clamp((t - C0) * 12, 0, 67)); return shore(t, "sand", i, 300, gy=250)
def scene_f(t): return shore(t, "gate", int(t * 8) % 24)

# ---------------- 접경 지도 (5.4~13.8초) ----------------
MDL = ((126.05, 37.74), (126.68, 37.77), (126.68, 37.96), (127.0, 38.02), (127.2, 38.25), (127.5, 38.3), (127.9, 38.3), (128.1, 38.33), (128.3, 38.55), (128.37, 38.62))
TOWNS = (("강화", 126.45, 37.72), ("김포", 126.64, 37.66), ("고양", 126.84, 37.64), ("파주", 126.80, 37.86), ("연천", 127.07, 38.06), ("철원", 127.31, 38.15), ("화천", 127.71, 38.10), ("양구", 127.99, 38.11), ("인제", 128.17, 38.07), ("고성", 128.47, 38.38))
def smooth(P, k=6):
    P = np.array(P, float)
    for _ in range(3): q = np.empty((2 * len(P), 2)); q[0::2] = P * .75 + np.roll(P, -1, 0) * .25; q[1::2] = P * .25 + np.roll(P, -1, 0) * .75; P = np.vstack([P[:1], q[:-2], P[-1:]])
    return P
def prog(t): return in_out(seg(t, 6.0, 11.6))
def scene_b(t):
    v = view("dmz"); im = v.frame(t); d = ImageDraw.Draw(im); m = [v.px(a, b, .05) for a, b in smooth(MDL)]; P = np.array(m); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    for k, q in enumerate(np.arange(0, s[-1], 7)):
        if k % 2 == 0: x, y = np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1]); d.rectangle([x - 3, y - 2, x + 3, y + 2], fill=INK); d.rectangle([x - 2, y - 1, x + 2, y + 1], fill=(224, 72, 48))
    u = prog(t); im, e = PP.road(im, [v.px(a, b, .06) for a, b in smooth([q[1:] for q in TOWNS])], u, 5)
    for k, (_, a, b) in enumerate(TOWNS): x, y = v.px(a, b, .06); g = clamp((u * 9.6 - k) * 2.5); PP.pin(im, x, y, GRN if k not in (0, 9) else (GOLD[0], GOLD[1], GOLD[2]), 15 if k not in (0, 9) else 21, out_back(g) if g > 0 else 0)
    if 0 < u < 1: r = 6 + 3 * math.sin(t * 9); ImageDraw.Draw(im).ellipse([e[0] - r, e[1] - r * .6, e[0] + r, e[1] + r * .6], outline=CREAM[2]); PP.ball(im, *e, 4, RED3)
    return im

# ---------------- 한 바퀴 지도 (19.4~28초) ----------------
EASTC = ((128.40, 38.55), (128.47, 38.40), (128.6, 38.2), (128.85, 37.80), (129.05, 37.5), (129.30, 37.1), (129.38, 36.5), (129.45, 36.05), (129.36, 35.5), (129.2, 35.2), (129.05, 35.12)); SOUTHC = ((129.05, 35.12), (128.6, 35.05), (128.4, 34.95), (128.0, 34.95), (127.7, 34.75), (127.4, 34.65), (127.0, 34.5), (126.53, 34.33)); WESTC = ((126.53, 34.33), (126.45, 34.7), (126.40, 35.0), (126.5, 35.4), (126.62, 35.95), (126.58, 36.4), (126.35, 36.75), (126.6, 36.95), (126.80, 37.05), (126.68, 37.4), (126.45, 37.72))
RING = ((WESTC[::-1], TEAL, 19.7, 20.5), (SOUTHC[::-1], GRN, 20.1, 20.9), (EASTC[::-1], BLU, 20.5, 21.3), (tuple(q[1:] for q in TOWNS), (GOLD[0], GOLD[1], GOLD[2]), 21.4, 22.3))
def scene_e(t):
    v = view("korea"); im = v.frame(t)
    for P, c, a, b in RING:
        if t > a: im, e = PP.road(im, [v.px(x, y, .05) for x, y in smooth(P)], out_cubic(seg(t, a, b)), 5 if c is not RING[3][1] else 6, c, 3)
    if t > 22.6:                                                                  # 한 바퀴를 도는 빛
        A = np.vstack([smooth(P) for P in (tuple(q[1:] for q in TOWNS), EASTC, SOUTHC, WESTC)]); q = np.array([v.px(x, y, .05) for x, y in A]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        for j in range(3):
            for k in range(6): r = ((t - 22.6) * 210 + j * s[-1] / 3 - k * 5) % s[-1]; x, y = np.interp(r, s, q[:, 0]), np.interp(r, s, q[:, 1]); w = 3 - k // 2; ImageDraw.Draw(im).ellipse([x - w, y - w, x + w, y + w], fill=CREAM[2] if k < 3 else GOLD[2])
    x, y = v.px(128.42, 38.52, .05); t > 21.4 and PP.pin(im, x, y, RED3, 22, out_back(seg(t, 21.4, 21.8))); return im

# ---------------- 카메라 ----------------
def scene_at(t):
    if t < B0: return scene_a, 180, 320, 1.0 + .06 * in_out(seg(t, 0, B0)), ov_a
    if t < C0: return scene_b, 180, 320, 1.25 - .25 * out_cubic(seg(t, B0, B0 + .9)) + .05 * seg(t, 11, C0), ov_b
    if t < D0: return scene_c, 180, 320, 1.08 - .08 * out_cubic(seg(t, C0, C0 + 1)), ov_c
    if t < E0: return scene_e, 180, 320, 1.0 + .05 * in_out(seg(t, 22.4, E0)), ov_e
    if t < F0: return scene_f, 180, 320, 1.0 + .05 * seg(t, E0, F0), ov_f
    return scene_g, 180, 320, 1.06 - .06 * in_out(seg(t, F0, T)), ov_g
def at(t, p): _, cx, cy, z, _ = scene_at(t); x0, y0 = clamp(cx - W / z / 2, 0, W - W / z), clamp(cy - H / z / 2, 0, H - H / z); return (p[0] - x0) * z, (p[1] - y0) * z

# ---------------- 글자(고정층) ----------------
def pop(t, t0, h=26): return max(0, int(round(h * (1 - out_back(seg(t, t0, t0 + .35))))))
def unit(h, b, a, s, pre=None): d = ImageDraw.Draw(h); text(d, (b[2] + 7, b[3] - 24), s, INK, FB22); pre and text(d, (b[0] - 6, b[3] - 14), pre, INK, FB11, "ra")
def ov_a(h, t):
    if t < 2.6: sign(h, [50, 104, 310, 188], "강화에서 고성까지 걷는 길"); n = int(510 * out_cubic(seg(t, 0, 1.2))) if t > .06 else 510; unit(h, big(h, (160, 156), str(max(60, n)), GOLD[1], scale=2), 0, "km")
    else: y = pop(t, 2.6); d = sign(h, [50, 104 + y, 310, 180 + y], "휴전선과 가까운 땅을 잇는"); text(d, (180, 138 + y), "DMZ 평화의 길", INK, FB22, "mt")
def ov_b(h, t):
    if t < 8.2: y = pop(t, B0); d = sign(h, [50, 104 + y, 310, 180 + y], "서쪽 끝에서 동쪽 끝까지"); text(d, (180, 138 + y), "강화 → 고성", INK, FB22, "mt")
    elif t < 11: y = pop(t, 8.2); d = sign(h, [50, 104 + y, 310, 188 + y], "코스 / 시·군"); b = big(h, (118, 156 + y), "35", GOLD[1], scale=2); d = ImageDraw.Draw(h); text(d, (b[2] + 6, b[3] - 14), "개", INK, FB11); b = big(h, (226, 156 + y), str(int(clamp(prog(t) * 9.6 + 1, 1, 10))), GOLD[1], scale=2); text(d, (b[2] + 6, b[3] - 14), "곳", INK, FB11)
    elif t < C0 - .1: y = pop(t, 11.0); d = sign(h, [50, 104 + y, 310, 180 + y], "인천·경기를 지나"); text(d, (180, 138 + y), "강원 철원~고성", INK, FB22, "mt")
    v = view("dmz"); u = prog(t)
    for k, dx, dy in ((0, -10, 14), (3, -30, -48), (5, -22, -50), (9, -40, -52)):
        if u * 9.6 > k + .4: x, y = at(t, v.px(*TOWNS[k][1:], .06)); tag(h, (int(clamp(x + dx, 18, 252)), int(min(462, y + dy))), TOWNS[k][0])
    if t > 6.6: x, y = at(t, v.px(127.72, 38.30, .05)); tag(h, (int(x) - 24, int(y) - 42), "휴전선(개략)")
def ov_c(h, t):
    if t < 16.6: y = pop(t, C0); d = sign(h, [50, 104 + y, 310, 188 + y], "첫 구간이 열린 날 · 고성"); d = ImageDraw.Draw(h); text(d, (66, 142 + y), "2019년", INK, FB22); big(h, (222, 158 + y), "4.27", GOLD[1], scale=2)
    elif t < D0 - .1: y = pop(t, 16.6); d = sign(h, [50, 104 + y, 310, 180 + y], "바닷가 철책 옆길"); text(d, (180, 138 + y), "일반인에게 첫 개방", INK, FB22, "mt")
def ov_e(h, t):
    if t < 22.2: y = pop(t, D0); d = sign(h, [50, 104 + y, 310, 188 + y], "DMZ 구간까지 이어진 날"); d = ImageDraw.Draw(h); text(d, (66, 142 + y), "2024년", INK, FB22); big(h, (222, 158 + y), "9.23", GOLD[1], scale=2)
    elif t < 25: y = pop(t, 22.2); d = sign(h, [50, 104 + y, 310, 180 + y], "네 길이 이어져"); text(d, (180, 138 + y), "한 바퀴", INK, FB22, "mt")
    elif t < E0 - .1: y = pop(t, 25.0); sign(h, [40, 104 + y, 320, 188 + y], "코리아둘레길"); n = int(4500 * out_cubic(seg(t, 25.0, 26.2))); unit(h, big(h, (170, 156 + y), f"{max(500, n):,}", GOLD[1], scale=2), 0, "km", "약")
    v = view("korea")
    for s, a, b, dx, dy, t0 in (("서해랑길", 126.5, 36.3, -78, -4, 20.6), ("남파랑길", 127.7, 34.75, -30, 18, 21.0), ("해파랑길", 129.38, 36.6, 0, -8, 21.4), ("DMZ 평화의 길", 127.4, 38.1, -30, 16, 22.4)):
        if t > t0: x, y = at(t, v.px(a, b, .05)); tag(h, (int(clamp(x + dx, 18, 284 - 12 * len(s))), int(min(462, y + dy))), s)
def ov_f(h, t):
    y = pop(t, E0); d = sign(h, [50, 104 + y, 310, 188 + y], "미리 신청하고 걷는 테마노선"); b = big(h, (150, 156 + y), "12", GOLD[1], scale=2); text(ImageDraw.Draw(h), (b[2] + 7, b[3] - 24), "개 구간", INK, FB22)
    if t > 29.0: chip(h, (96, 446), "2026년 운영은 11.30 종료")
def ov_g(h, t): y = pop(t, F0); d = sign(h, [50, 104 + y, 310, 188 + y], "걸어 보고 싶은 구간은?"); unit(h, big(h, (160, 156 + y), "510", GOLD[1], scale=2), 0, "km")

# ---------------- 타임라인 ----------------
CAPS = [(b["t"][0], b["t"][1], b["caption"], b["hl"]) for b in json.load(open(f"{px.ROOT}/mil/specs/MD126.json", encoding="utf-8"))["beats"]]
SFX = [(round(a + i * 8 / 12, 2), "tick") for a, b in ((.2, 5.2), (C0 + .1, D0 - .3), (F0 + .1, T - .3)) for i in range(int((b - a) * 1.5))] + [(0.0, "whoosh_rise"), (1.2, "clank"), (2.6, "pop_low"), (4.6, "whoosh_soft"), (B0, "whoosh_rise"), (5.6, "pop_low")] + [(round(6.0 + 5.6 * q, 2), "blip") for q in (.12, .24, .33, .41, .48, .53, .58, .66, .76, .92)] + \
      [(8.2, "pop_low"), (11.0, "pop_low"), (12.6, "lock_beep"), (C0, "whoosh_soft"), (13.9, "pop_low"), (15.2, "blip"), (16.6, "pop_low"), (18.2, "coin_get"), (D0, "whoosh_rise"), (19.6, "pop_low"), (20.5, "pop_8bit"), (21.4, "clank"), (22.2, "coin_get"), (23.4, "blip"), (25.0, "pop_low")] + [(25.1 + i * .1, "tick") for i in range(11)] + [(26.2, "lock_beep"), (27.7, "whoosh_soft"), (E0, "pop_low"), (29.0, "blip"), (F0, "whoosh_soft"), (31.1, "pop_low"), (32.0, "clank")]
BOUNDS = [(B0 - .3, B0), (C0 - .3, C0), (D0 - .3, D0), (E0 - .3, E0), (F0 - .3, F0)]
def frame(t):
    fn, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(fn(t), 56), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: g, ncx, ncy, nz, _ = scene_at(b + .001); out = px.dissolve(out, px.cam(px.limit(g(b + .001), 56), ncx, ncy, nz), seg(t, a, b))
    out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD126", SFX, (), only=[float(x) for x in sys.argv[sys.argv.index("--preview") + 1:]] or [.5, 4, 6.8, 9.6, 12.6, 14.6, 18, 20.6, 23.4, 26.6, 29.6, 32.5])
    else: px.render_video(frame, T, OUT, "MD126", SFX, (), bgm="ocean"); print("done")
