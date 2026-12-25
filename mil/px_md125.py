"""MD125 '0600 집합'은 아침일까 저녁일까: 군대 24시 (픽셀 v3, 34초) → out/MD125/MD125.mp4 + contact.png
사용: python mil/px_md125.py [--preview 초 초 …]   (3D 층은 mil/assets_px_room.py → out/MD125/px3)
흐름: 새벽 생활관에서 기지개 켜는 병사와 플립 시계 0600 → 12시간 문자판을 하루 두 바퀴 도는 시침 → 24시간 문자판 한 바퀴 → 플립 시계 0600·1800·1300·2130
→ 오후는 +12 → 옛 군함(1920·1942년부터) → 시간대 지구본 Z·I → 자정 2359→0000 → 첫 장면으로 이어짐
사실·출처는 mil/specs/MD125.json. 생활관·군함·지구본은 개략. 글자는 모두 px.overlay 고정층."""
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
FPS, T, OUT, D = 30, 34.0, "out/MD125", "out/MD125/px3"
B0, C0, D0, D1, D2, E0, F0, G0, G1, H0, I0 = 2.6, 5.4, 8.2, 11.0, 13.8, 16.6, 19.4, 22.2, 25.0, 28.0, 31.0
anc = lru_cache(None)(lambda n: json.load(open(f"{D}/{n}_anchors.json")))
def over(im, s, dx=0, dy=0): im.paste(s, (int(round(dx)), int(round(dy))), s); return im
@lru_cache(64)
def back(hz, drift): im = L.sky(hz, 3, drift=drift, sun=(318, None)); im = L.ridge(im, hz + 6, 74, 5, (K[1], K[2], K[3]), 90); return L.ridge(im, hz + 20, 44, 11, (K[0], K[1], K[2]), 54, 40)
MOTE = (K[4], K[5], CREAM[1])
def motes(im, t, n=34, y0=150, y1=560): return L.dust(im, t, n, 8, y0, y1, -9, MOTE)                 # 빛줄기 속 먼지
def wake(t): i = int(t * 11) % 32; im = back(330, int(t * 5)).copy(); return motes(PP.grade(over(im, PP.seq(D, "wake", i)), PP.DAWN), t)
def scene_a(t): return wake(t)
def scene_i(t): return wake(t - T + 32 * 4 / 11)
def di(t): return int(clamp((t - B0) * 11.6, 0, 31)) if t < C0 else 32 + int(clamp((t - C0) * 16.5, 0, 43)) if t < D0 else 75
def scene_b(t): return motes(PP.seq(D, "dial", di(t)).convert("RGB"), t)
def scene_d(t):
    if D1 <= t < D2: i = 11                                                                    # 1800에 멈춰 있고 카메라만 움직인다
    elif D2 <= t < E0: i = 12 + int(clamp((t - D2 - .1) * 18, 0, 11)) if t < D2 + 1.3 else 24 + int(clamp((t - D2 - 1.3) * 18, 0, 11))
    elif t < D1: i = int(clamp((t - D0 - .9) * 18, 0, 11))
    else: i = 36 + int(clamp((t - H0 + .2) * 18, 0, 11)) if t < H0 + 1.3 else 48 + int(clamp((t - H0 - 1.3) * 18, 0, 11))
    im = PP.seq(D, "flip", i).convert("RGB")
    if t >= H0 - .5: lit = im; im = Image.fromarray((255 * (np.asarray(L.night(im.convert("RGBA")).convert("RGB")) / 255.) ** 1.75).astype(np.uint8)); im = lampglow(im, lit, t)                    # 밝은 톤이 밤을 들어 올리는 만큼 미리 어둡게
    return motes(im, t)
def lampglow(im, lit, t):
    """밤: 책상 등불이 왼쪽 위에서 비춘다"""
    q = np.asarray(lit); a = np.array(im); d = np.hypot((XS - 150) / 1.3, YS - 300) + 5 * math.sin(t * 2.1); m = d / 250 < .62 + (BT - .5) * .22; a[m] = q[m]; return Image.fromarray(a)
def scene_e(t): return motes(PP.seq(D, "dial", 75).convert("RGB"), t)
_oc = L.ocean
def _day_sea(im, hz, *a, **k):
    """낮 바다: 노을색 반짝임을 하얀 물비늘로"""
    q = np.array(_oc(im, hz, *a, **k)); s = q[max(0, int(hz)):]
    for c, n in ((K[3], L.Q[2]), (K[4], L.Q[3]), (K[5], CREAM[1])): s[(s == c).all(-1)] = n
    return Image.fromarray(q)
L.ocean = _day_sea
def scene_f(t):
    i = int(t * 8) % 12; a = anc(f"ship{i:03d}"); hz = int(a["hz"][1]) + 40; wl = a["wl"][1] + 40; s = 26 - (t - F0) * 17; im = back(hz, int(t * 6)).copy()
    for f in ("f0", "f1"): x, y = a[f]; x += s; y += 40; im = L.smoke(im, [(x - 10 * k - 3 * math.sin(t + k), y - 6 - 7 * k - 5 * math.sin(t * .8 + k * 2), 7 + 3.2 * k) for k in range(12)], 6, (K[0], K[1], (92, 90, 98), (136, 136, 142)), .95, 13, t)
    im = L.ocean(im, hz, t, t * 26, 70, 318); im = over(im, PP.seq(D, "ship", i), s, 40); w = (YS > wl - 2 + 5 * (L.fbm((XS + t * 26) / 26, YS / 12, 4, 2) - .5) - (XS - 180) * .02) & (YS > wl - 30)
    sea = np.asarray(L.ocean(back(hz, int(t * 6)).copy(), hz, t, t * 26, 70, 318)); im = L.put(im, sea, w); bx, by = a["bow"]; sx, sy = a["stern"]
    im = L.foam(im, [(sx + s + (bx - sx) * u, wl + (sy - by) * (.5 - u) * .2 + 2, 4 + 5 * abs(u - .5)) for u in np.linspace(0, 1, 16)], t * 1.5, 5, 6); return L.dust(im, t, 26, 9, hz + 20, 620, -40, (S[1], CREAM[1], L.Q[3]))
def gi(t): return int(clamp((t - G0) * 12, 0, 26)) if t < G1 else 26 + int(clamp((t - G1) * 20, 0, 39))
def scene_g(t): return motes(PP.seq(D, "globe", gi(t)).convert("RGB"), t)

# ---------------- 카메라 ----------------
def scene_at(t):
    if t < B0: return scene_a, 170, 600, 1.09 + .05 * in_out(seg(t, 0, B0)), ov_a
    if t < C0: return scene_b, 180, 310, 1.30 - .30 * out_cubic(seg(t, B0, B0 + .8)) + .04 * seg(t, B0 + .8, C0), ov_b
    if t < D0: return scene_b, 180, 310, 1.04 + .05 * seg(t, C0, D0), ov_c
    if t < D1: return scene_d, 180, 320, 1.16 - .14 * out_cubic(seg(t, D0, D0 + .8)) + .03 * seg(t, D0 + .8, D1), ov_d
    if t < D2: return scene_d, 180 + 8 * math.sin((t - D1) * 1.1), 320, 1.05 + .10 * in_out(seg(t, D1, D2)), ov_d1
    if t < E0: return scene_d, 180, 320, 1.05 + .04 * seg(t, D2, E0), ov_d2
    if t < F0: return scene_e, 190, 300, 1.05 + .10 * in_out(seg(t, E0, F0)), ov_e
    if t < G0: return scene_f, 180, 320, 1.0 + .05 * seg(t, F0, G0), ov_f
    if t < H0: x, y = anc(f"globe{gi(t):03d}")["kr"]; u = in_out(seg(t, 25.8, 27.2)); return scene_g, 180 + (x - 180) * u * .6, 320 + (y + 40 - 320) * u * .6, 1.0 + .03 * seg(t, G0, G1) + .62 * u, ov_g
    if t < I0: return scene_d, 180, 320, 1.12 - .08 * out_cubic(seg(t, H0, H0 + .8)) + .05 * seg(t, H0 + 1, I0), ov_h
    return scene_i, 170, 600, 1.14 - .05 * in_out(seg(t, I0, T)), ov_i
def at(t, p): _, cx, cy, z, _ = scene_at(t); x0, y0 = clamp(cx - W / z / 2, 0, W - W / z), clamp(cy - H / z / 2, 0, H - H / z); return (p[0] - x0) * z, (p[1] - y0) * z

# ---------------- 글자(고정층) ----------------
def pop(t, t0, h=26): return max(0, int(round(h * (1 - out_back(seg(t, t0, t0 + .35))))))
def card(h, t, t0, a, b): y = pop(t, t0) if t0 else 0; d = sign(h, [50, 104 + y, 310, 180 + y], a); text(d, (180, 138 + y), b, INK, FB22, "mt")
def two(h, t, t0, a, l, r):
    y = pop(t, t0); sign(h, [40, 104 + y, 320, 192 + y], a)
    for x, (s, n) in ((110, l), (250, r)): b = big(h, (x, 154 + y), n, GOLD[1], scale=1); text(ImageDraw.Draw(h), (x, 170 + y), s, INK, FB11, "mt")
    d = ImageDraw.Draw(h); d.line([166, 154 + y, 190, 154 + y], fill=INK, width=2); d.polygon([(190, 149 + y), (198, 154 + y), (190, 159 + y)], fill=INK)
def ov_a(h, t): sign(h, [50, 104, 310, 188], "0600 집합!"); d = ImageDraw.Draw(h); text(d, (180, 142), "아침? 저녁?", INK, FB22, "mt")
def ov_b(h, t): card(h, t, B0, "그냥 '6시'라고 하면", "하루에 두 번")
def ov_c(h, t): t < D0 - .1 and card(h, t, C0, "군대는 하루를", "24시간으로 센다")
def ov_d(h, t): two(h, t, D0, "아침 6시와 저녁 6시", ("아침 6시", "0600"), ("저녁 6시", "1800"))
def ov_d1(h, t):
    card(h, t, D1, "쌍점 없이", "네 자리 숫자"); a = anc("flip011"); d = ImageDraw.Draw(h)
    for k, (n, s, t0) in enumerate((("hh", "앞 두 자리 = 시", 11.8), ("mm", "뒤 두 자리 = 분", 12.5))):
        if t > t0: x, y = at(t, a[n]); X = int(x); Y = int(y) - 26; d.line([X - 46, Y + 6, X - 46, Y, X + 46, Y, X + 46, Y + 6], fill=GOLD[1], width=2); tag(h, (int(clamp(X - 46, 18, 190)), Y - 24), s)
def ov_d2(h, t): two(h, t, D2, "오후와 밤 시각", ("오후 1시", "1300"), ("밤 9시 30분", "2130"))
def ov_e(h, t):
    y = pop(t, E0); sign(h, [50, 104 + y, 310, 188 + y], "오후 시각은 12를 더한다"); d = ImageDraw.Draw(h); text(d, (180, 142 + y), "1시 + 12 = 13시" if t < 18.1 else "9시 + 12 = 21시", INK, FB22, "mt")
    a, r = anc("dial075")["c"], 118; q = 12 * out_cubic(seg(t, 17.0, 17.8) if t < 18.1 else seg(t, 18.2, 19.0)); s = 1 if t < 18.1 else 9; d = ImageDraw.Draw(h); P = [at(t, (a[0] + r * .52 * math.sin(math.radians(15 * (s + k * q / 24))), a[1] - r * .52 * math.cos(math.radians(15 * (s + k * q / 24))))) for k in range(25)]
    if q > .3: d.line(P, fill=INK, width=7); d.line(P, fill=GOLD[1], width=4); x, yy = P[-1]; d.ellipse([x - 6, yy - 6, x + 6, yy + 6], fill=L.RED, outline=INK)
def ov_f(h, t): two(h, t, F0, "미군이 24시간제를 쓴 때", ("해군", "1920년"), ("육군", "1942년"))
def ov_g(h, t):
    if t < G1: card(h, t, G0, "끝에 붙는 글자는 시간대", "Z = UTC 기준")
    elif t < H0 - .1: card(h, t, G1, "한국이 속한 UTC+9", "글자는 I")
    if t > 26.9 and t < H0 - .1: x, y = at(t, anc(f"globe{gi(t):03d}")["kr"]); X, Y = int(clamp(x - 90, 20, 200)), int(clamp(y + 60, 215, 430)); leader(ImageDraw.Draw(h), [int(x), int(y), X + 16, Y + 8], GOLD[1]); tag(h, (X, Y), "한국")
def ov_h(h, t): two(h, t, H0, "자정을 넘기면", ("자정 1분 전", "2359"), ("자정", "0000"))
def ov_i(h, t): card(h, t, I0, "지금은 군대 시간으로", "몇 시인가요?")

# ---------------- 타임라인 ----------------
CAPS = [(b["t"][0], b["t"][1], b["caption"], b["hl"]) for b in json.load(open(f"{px.ROOT}/mil/specs/MD125.json", encoding="utf-8"))["beats"]]
def clack(t0): return [(round(t0 + i * .13, 2), "tick") for i in range(4)] + [(round(t0 + .55, 2), "clank")]
SFX = [(0.0, "whoosh_rise"), (.3, "lock_beep"), (.6, "lock_beep"), (1.0, "blip"), (1.7, "tick"), (2.2, "tick"), (B0, "whoosh_soft")] + [(round(2.8 + i * .22, 2), "tick") for i in range(12)] + [(C0, "pop_low")] + [(round(5.6 + i * .22, 2), "tick") for i in range(12)] + [(D0, "whoosh_soft"), (8.3, "pop_low")] + clack(D0 + .9) + [(10.3, "coin_get"), (D1, "pop_low"), (11.8, "blip"), (12.5, "blip"), (13.2, "tick"), (D2, "pop_low")] + clack(D2 + .1) + clack(D2 + 1.3) + \
      [(E0, "whoosh_soft"), (16.7, "pop_low"), (17.0, "whoosh_rise"), (17.8, "clank"), (18.2, "whoosh_rise"), (19.0, "clank"), (F0, "whoosh_soft"), (19.6, "pop_low"), (20.4, "blip"), (21.2, "blip"), (G0, "whoosh_soft"), (22.4, "pop_low"), (23.4, "tick"), (24.2, "tick"), (G1, "whoosh_rise"), (25.2, "pop_low"), (26.4, "lock_beep"), (26.9, "blip"), (H0 - .1, "pop_low")] + clack(H0 + 1.3) + [(30.2, "coin_get"), (I0, "whoosh_soft"), (31.1, "pop_low"), (32.0, "tick"), (32.6, "tick"), (33.2, "tick")]
BOUNDS = [(b - .3, b) for b in (B0, D0, E0, F0, G0, H0, I0)]
def frame(t):
    fn, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(fn(t), 56), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: g, ncx, ncy, nz, _ = scene_at(b + .001); out = px.dissolve(out, px.cam(px.limit(g(b + .001), 56), ncx, ncy, nz), seg(t, a, b))
    out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD125", SFX, (), only=[float(x) for x in sys.argv[sys.argv.index("--preview") + 1:]] or [.8, 4, 7, 10.4, 12.9, 15.9, 18, 20.8, 23.6, 27.4, 29.8, 32.4])
    else: px.render_video(frame, T, OUT, "MD125", SFX, (), bgm="lab"); print("done")
