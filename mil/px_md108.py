"""MD108 나침반 N은 진짜 북쪽이 아니다: 편각 (픽셀 v3, 34초) → out/MD108/MD108.mp4 + contact.png
사용: python mil/px_md108.py [--preview 초 초 …]   (3D 층은 mil/assets_px_compass.py → out/px3_md108)
흐름: 산꼭대기 지도 위 나침반, 바늘이 흔들리다 9도 서쪽에 멈춤 → 유리를 걷고 자기장을 따르는 바늘 → 자기장에 싸인 지구 → 북극 위에서 자북극 이동 → 세계자기장모델
→ 9도 어긋난 길을 걷는 병사(1km에 약 160m) → 지도 여백의 편각 → 2011년 약 8도·지금 약 9도 → 첫 장면으로 이어짐
사실·출처는 mil/specs/MD108.json. 지도 등고선은 가상의 산, 자기장 줄·자북극 길은 개략. 글자는 모두 px.overlay 고정층."""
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
FPS, T, OUT, D = 30, 34.0, "out/MD108", "out/px3_md108"
B0, C0, D0, E0, F0, F1, G0, H0, I0 = 5.2, 8.0, 11.0, 14.2, 17.0, 20.2, 23.6, 27.0, 30.4
anc = lru_cache(None)(lambda n: json.load(open(f"{D}/{n}_anchors.json")))
def over(im, s, dx=0, dy=0): im.paste(s, (int(round(dx)), int(round(dy))), s); return im
@lru_cache(64)
def valley(d, seed=8):
    """산꼭대기에서 내려다본 골짜기 구름과 능선(나침반 샷 뒤)"""
    im = L.sky(70, 3, drift=d, sun=(318, None)); im = L.ridge(im, 96, 50, 5, (K[1], K[2], K[3]), 90); im = L.ridge(im, 150, 60, 11, (K[0], K[1], K[2]), 70); im = L.cloudsea(im, 150, d * 1.5, 22, True); return im
def top(t, n, i): im = over(valley(int(t * 6)).copy(), PP.seq(D, n, i)); return PP.grade(L.dust(im, t, 30, 9, 110, 620, -24, (K[4], K[5], S[1])), PP.DAWN)
def glint(im, c, t, t0, r=96):
    """유리에 스치는 반사"""
    u = (t - t0) / .9
    if not 0 < u < 1: return im
    x = c[0] - r * 1.3 + 2.6 * r * u; m = (np.abs(XS - x + (YS - c[1]) * .5) < 9) & (((XS - c[0]) / r) ** 2 + ((YS - c[1]) / (r * .80)) ** 2 < .62) & (BT < .55); return L.put(im, CREAM[2], m)
def ci(t): return int(clamp(t * 13.5, 0, 71))
def scene_a(t): i = ci(t); im = top(t, "comp", i); return glint(glint(im, anc(f"comp{i:03d}")["c"], t, .3), anc(f"comp{i:03d}")["c"], t, 3.4)
def scene_i(t): i = 71 - int(clamp((t - I0) * 3, 0, 9)); im = top(t, "comp", i); a = anc(f"comp{i:03d}")["c"]; return glint(glint(im, a, t, 31.0), a, t, 32.8)
def scene_b(t): return top(t, "field", int(clamp((t - B0) * 20, 0, 55)))
SPACE = ((10, 14, 24), (16, 24, 40), (24, 36, 56), (38, 54, 78))
def orbit(t, n, i):
    im = PP.tissue(t * .5, 21, SPACE); im = L.dust(im, t * .3, 90, 4, 0, 640, -8, (CREAM[1], S[1], K[5])); im = over(im, PP.seq(D, n, i)); return L.dust(im, t, 26, 9, 90, 600, -26, (PP.PM["teal"][1][2], CREAM[1]))
def pi(t): return int(clamp((t - C0) * 12, 0, 33)) if t < 10.8 else 34 + int(clamp((t - 10.8) * 19, 0, 61))
def scene_c(t): return orbit(t, "pole", pi(t))
def scene_e(t): return orbit(t, "wmm", int((t - E0) * 12) % 40)
DY = 62
def oi(t): return int(clamp((t - F0) * 9.6, 0, 63))
def scene_f(t): i = oi(t); hz = int(anc(f"off{i:03d}")["hz"][1]); hs = hz; hz += DY; im = L.sky(hz, 3, drift=int(t * 5), sun=(318, None)); im = L.ridge(im, hz + 6, 74, 5, (K[1], K[2], K[3]), 90); im = L.ridge(im, hz + 18, 44, 11, (K[0], K[1], K[2]), 54, 40); im = over(im, PP.seq(D, "off", i, hs).crop((0, 2, W, H)), 0, DY + 2); return PP.grade(L.dust(im, t, 30, 9, 300, 620, -20), PP.DAWN)
def scene_g(t): return top(t, "marg", int(clamp((t - G0) * 12, 0, 39)))
def scene_h(t): i = int(clamp((t - H0) * 12, 0, 39)); return glint(top(t, "yr", i), anc(f"yr{i:03d}")["n1"], t, 27.4, 150)

# ---------------- 카메라 ----------------
def scene_at(t):
    if t < B0: x, y = anc("comp071")["c"]; u = in_cubic(seg(t, 4.6, B0)); return scene_a, 180 + (x - 180) * u, 320 + (y - 320) * u, 1.12 - .12 * out_cubic(seg(t, 0, 1.2)) + .10 * in_out(seg(t, 1.8, 3.4)) + 1.3 * u, ov_a
    if t < C0: return scene_b, 180, 320, 1.5 - .5 * out_cubic(seg(t, B0, B0 + .7)) + .05 * seg(t, B0 + .7, C0), ov_b
    if t < E0: return scene_c, 180, 320, 1.10 - .10 * out_cubic(seg(t, C0, C0 + .8)) + .04 * seg(t, 11.6, E0), ov_c
    if t < F0: return scene_e, 180, 320, 1.0 + .06 * seg(t, E0, F0), ov_e
    if t < G0: return scene_f, 180, 320, 1.0 + .05 * seg(t, F0, G0), ov_f
    if t < H0: return scene_g, 180, 320, 1.0 + .08 * in_out(seg(t, G0, H0)), ov_g
    if t < I0: return scene_h, 180, 320, 1.0 + .06 * in_out(seg(t, H0, I0)), ov_h
    return scene_i, 180, 320, 1.0 + .12 * in_out(seg(t, I0, T)), ov_i
def at(t, p): _, cx, cy, z, _ = scene_at(t); x0, y0 = clamp(cx - W / z / 2, 0, W - W / z), clamp(cy - H / z / 2, 0, H - H / z); return (p[0] - x0) * z, (p[1] - y0) * z

# ---------------- 글자(고정층) ----------------
def pop(t, t0, h=26): return max(0, int(round(h * (1 - out_back(seg(t, t0, t0 + .35))))))
def card(h, t, t0, a, b): y = pop(t, t0) if t0 else 0; d = sign(h, [50, 104 + y, 310, 180 + y], a); text(d, (180, 138 + y), b, INK, FB22, "mt")
def num(h, t, t0, a, n, u, pre=None, x=165):
    y = pop(t, t0) if t0 else 0; sign(h, [50, 104 + y, 310, 188 + y], a); b = big(h, (x, 156 + y), n, GOLD[1], scale=2); d = ImageDraw.Draw(h); text(d, (b[2] + 7, b[3] - 24), u, INK, FB22); pre and text(d, (b[0] - 7, b[3] - 14), pre, INK, FB11, "ra")
def lab(h, t, p, dx, dy, s, y1=440):
    x, y = at(t, p); X, Y = int(clamp(x + dx, 20, 274 - 11 * len(s))), int(clamp(y + dy, 200, y1)); leader(ImageDraw.Draw(h), [int(clamp(x, 20, 292)), int(clamp(y, 196, y1 + 14)), X + 10, Y + 8], GOLD[1]); tag(h, (X, Y), s)
def ov_a(h, t):
    if t > 4.9: return
    if t < 2.6: card(h, t, 0, "나침반 N은", "진짜 북쪽이 아니다?")
    else: num(h, t, 2.6, "서울에서 어긋나는 각도", "9", "도 서쪽", "약", 135)
    if t > 2.9: a = anc(f"comp{ci(t):03d}"); lab(h, t, a["tip"], -110, 170, "바늘(자북)"); lab(h, t, a["tn"], 40, 60, "진짜 북쪽")
def ov_b(h, t):
    if t < C0 - .1: card(h, t, B0, "바늘은", "작은 자석")
    if 6.2 < t < C0 - .1: a = anc(f"field{int(clamp((t - B0) * 20, 0, 55)):03d}"); lab(h, t, a["line"], -30, 150, "지구 자기장")
def ov_c(h, t):
    a = anc(f"pole{pi(t):03d}")
    if t < D0: card(h, t, C0, "자북극과 북극점은", "다른 곳")
    elif t < E0 - .1: card(h, t, D0, "자북극이 움직인다", "시베리아 쪽으로")
    if 8.9 < t < 10.7 or t > 12.0 and t < E0 - .1: lab(h, t, a["np_"], -118, -48, "북극점"); lab(h, t, a["mp"], 40, -56 if t < 11 else 26, "자북극")
    if 12.2 < t < E0 - .1:
        for k, s in (("ca", "캐나다 쪽"), ("sb", "시베리아 쪽")): x, y = at(t, a[k]); tag(h, (int(clamp(x - 26, 18, 210)), int(clamp(y, 206, 446))), s)
def ov_e(h, t): t < F0 - .1 and num(h, t, E0, "세계자기장모델을 고치는 때", "5", "년마다", None, 140)
def ov_f(h, t):
    if t < F1: num(h, t, F0, "9도 어긋난 채 걸으면?", "1", "km", None, 165)
    elif t < G0 - .1: num(h, t, F1, "목표에서 옆으로", str(int(max(10, 160 * out_cubic(seg(t, F1, F1 + 1.1))))), "m", "약", 165)
    a = anc(f"off{oi(t):03d}"); x0, y0 = at(t, (a["tr"][0], a["tr"][1] + DY)); x1, y1 = at(t, (a["tb"][0], a["tb"][1] + DY))
    if t > F1 + .3 and t < G0 - .1:
        d = ImageDraw.Draw(h); u = out_cubic(seg(t, F1 + .3, F1 + .9)); y = (y0 + y1) / 2 + 6; X = x1 + (x0 - x1) * u; d.line([X, y, x1, y], fill=INK, width=6); d.line([X, y, x1, y], fill=GOLD[1], width=3); [d.line([q, y - 6, q, y + 6], fill=GOLD[1], width=3) for q in (X, x1)]
    if t > 18.0 and t < G0 - .1: tag(h, (int(clamp(x1 - 6, 150, 244)), int(clamp(y1 + 22, 200, 440))), "목표"); tag(h, (int(clamp(x0 - 56, 18, 130)), int(clamp(y0 + 22, 200, 440))), "도착한 곳")
def ov_g(h, t):
    if t < H0 - .1: card(h, t, G0, "지도 여백에 적힌", "편각만큼 고친다")
    a = anc(f"marg{int(clamp((t - G0) * 12, 0, 39)):03d}")
    if 24.6 < t < H0 - .1: lab(h, t, a["tn"], 26, -44, "진북"); lab(h, t, a["mn"], -50, -44, "자북")
def ov_h(h, t):
    y = pop(t, H0); sign(h, [40, 104 + y, 320, 192 + y], "서울의 편각(서쪽)"); d = ImageDraw.Draw(h)
    for x, n, s in ((108, "8°", "2011년 약 8도"), (252, "9°", "지금 약 9도")): (x < 200 or t > 28.4) and (big(h, (x, 152 + y), n, GOLD[1], scale=1), text(ImageDraw.Draw(h), (x, 172 + y), s, INK, FB11, "mt"))
    d = ImageDraw.Draw(h); d.line([164, 152 + y, 190, 152 + y], fill=INK, width=2); d.polygon([(190, 147 + y), (198, 152 + y), (190, 157 + y)], fill=INK); chip(h, (120, 200 + y), "2026년 12월 기준")
def ov_i(h, t): card(h, t, I0, "당신 동네 나침반은", "몇 도 어긋날까?")

# ---------------- 타임라인 ----------------
CAPS = [(b["t"][0], b["t"][1], b["caption"], b["hl"]) for b in json.load(open(f"{px.ROOT}/mil/specs/MD108.json", encoding="utf-8"))["beats"]]
SFX = [(0.0, "whoosh_soft"), (.05, "pop_low")] + [(round(.15 + i * .2, 2), "tick") for i in range(10)] + [(2.3, "clank"), (2.6, "lock_beep"), (2.9, "blip"), (3.6, "tick"), (4.6, "whoosh_rise"), (B0, "pop_low"), (5.6, "tick"), (6.2, "blip"), (6.9, "tick"), (7.5, "tick"), (C0, "whoosh_soft"), (8.2, "pop_low"), (8.9, "blip"), (9.8, "tick"), (10.8, "whoosh_rise"), (D0, "pop_low"), (12.0, "blip")] + [(round(12.3 + i * .2, 2), "tick") for i in range(8)] + [(E0, "whoosh_soft"), (14.4, "pop_low"), (15.0, "lock_beep"), (15.8, "tick"), (16.4, "blip")] + \
      [(round(F0 + .2 + i * .42, 2), "tick") for i in range(15)] + [(F0, "whoosh_soft"), (17.2, "pop_low"), (18.0, "blip"), (F1, "pop_low"), (20.5, "whoosh_rise"), (21.3, "lock_beep"), (G0, "whoosh_soft"), (23.8, "pop_low"), (24.6, "blip")] + [(round(24.6 + i * .15, 2), "tick") for i in range(9)] + [(26.0, "clank"), (H0, "whoosh_soft"), (27.2, "pop_low"), (28.2, "tick"), (28.4, "lock_beep"), (29.4, "tick"), (I0, "whoosh_soft"), (30.6, "pop_low"), (31.4, "blip"), (32.2, "tick"), (33.0, "tick"), (33.6, "tick")]
CUTS = (C0, E0, F0, G0, H0, I0)
BOUNDS = [(b - .3, b) for b in CUTS]
def frame(t):
    fn, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(fn(t), 56), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: g, ncx, ncy, nz, _ = scene_at(b + .001); out = px.dissolve(out, px.cam(px.limit(g(b + .001), 56), ncx, ncy, nz), seg(t, a, b))
    out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD108", SFX, (), only=[float(x) for x in sys.argv[sys.argv.index("--preview") + 1:]] or [.8, 4, 7, 9.6, 11.6, 13.6, 15.6, 18.8, 22.4, 26, 29.4, 33])
    else: px.render_video(frame, T, OUT, "MD108", SFX, (), bgm="lab"); print("done")
