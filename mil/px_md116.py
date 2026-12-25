"""MD116 제설제는 어떻게 눈을 녹일까 (픽셀 v3, 34초) → out/MD116/MD116.mp4 + contact.png
사용: python mil/px_md116.py [--preview 초 초 …]   (3D 층은 mil/assets_px_snow.py → out/px3_md116)
흐름: 눈 오는 새벽 막사 앞에서 제설제를 뿌리는 병사 → 눈 결정 위로 떨어진 알갱이 → 얼음 격자가 소금기에 풀림(어는점 내림) → 염화칼슘 알갱이가 습기를 모아 녹음(조해성)
→ 온도계 0 → 약 영하 50도 → 미리 뿌린 길과 안 뿌린 길 → 녹스는 난간·바퀴 → 넉가래 → 첫 장면으로 이어짐
사실·출처는 mil/specs/MD116.json. 결정·분자·막사는 설명용 개략 그림. 글자는 모두 px.overlay 고정층."""
import json, math, os, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px, px_ppl as PP
from px import W, H, INK, CREAM, GOLD, FB11, FB22, text, big, sign, tag, leader, chip, seg, in_out, out_cubic, in_cubic, out_back, clamp, overlay
import px_tone; px_tone.day()                                                   # 밝은 톤(사용자 확정 2026-12-25)
L = PP.setup(); K, E, O, S = L.K, L.E, L.O, L.S
px.SAFE = True
FPS, T, OUT, D = 30, 34.0, "out/MD116", "out/px3_md116"
B0, C0, C1, D0, D1, E0, F0, G0, H0, Z0 = 2.6, 5.2, 8.4, 11.6, 14.8, 18.0, 21.6, 25.2, 28.8, 33.2
anc = lru_cache(None)(lambda n: json.load(open(f"{D}/{n}_anchors.json")))
def over(im, s, dx=0, dy=0): im.paste(s, (int(round(dx)), int(round(dy))), s); return im
ICE, SALT = PP.PM["ice"][1], PP.PM["salt"][1]; COLD = ((14, 22, 40), (24, 40, 64), (40, 66, 94), (66, 102, 130))
@lru_cache(64)
def back(hz, drift):
    im = L.sky(hz, 3, drift=drift, sun=(318, None)); im = L.ridge(im, hz + 6, 66, 5, (K[1], K[2], K[3]), 90); return L.ridge(im, hz + 18, 40, 11, (K[0], K[1], K[2]), 54, 40)
def nightfall(im, u):
    """'오늘 밤' 자막 장면: 밝은 톤이 들어 올리는 만큼 미리 어둡게, 켜진 창은 그대로"""
    if u <= 0: return im
    a = np.asarray(im); q = (a * (.46, .46, .62) + (6, 10, 22)) / 255; v = q.max(-1, keepdims=True); b = (255 * q / v * v ** 1.61).astype(np.uint8); m = (a == (236, 170, 84)).all(-1); b[m] = a[m]; k = L.BT >= u; b[k] = a[k]; return Image.fromarray(b)
def outdoor(t, n, i, snow=True):
    a = anc(f"{n}{i:03d}"); hz = int(a["hz"][1]); im = PP.snowfall(back(hz, int(t * 5)).copy(), t, 60, 7, 0); im = over(im, PP.seq(D, n, i, hz)); return PP.grade(im, PP.SNOWY)
def thrown(im, t, t0, i0):
    """손에서 뿌려진 알갱이: 포물선으로 날아가 바닥에 닿고 잠깐 반짝인다"""
    if not 0 <= t - t0 < 1.7: return im
    rn = np.random.RandomState(5); d = ImageDraw.Draw(im); gx, gy = anc("cast000")["spot"]
    for k in range(110):
        s = t0 + k / 110 * .42; j = int(clamp(i0 + (s - t0) * 12, 0, 29)); hx, hy = anc(f"cast{j:03d}")["hand"]; tx, ty = gx + rn.uniform(-90, 95), gy + rn.uniform(-26, 40); du = rn.uniform(.45, .75); u = (t - s) / du; r = 2 if k % 3 else 3
        if u < 0: continue
        if u < 1: x, y = hx + (tx - hx) * u, hy + (ty - hy) * u - 74 * 4 * u * (1 - u) * .6; d.line([x - (tx - hx) * .02, y + 1, x, y], fill=S[1], width=1)
        elif u < 1.9 and k % 2: x, y = tx, ty - 3 * math.sin((u - 1) * 3.4)
        else: continue
        d.rectangle([x - 1, y - 1, x + r, y + r], fill=INK); d.rectangle([x, y, x + r - 1, y + r - 1], fill=CREAM[2] if k % 4 else GOLD[2])
    return im
def cast(t, i): im = outdoor(t, "cast", i); return im
def scene_a(t): i = int(10 + t * 12) % 30; im = cast(t, i); im = thrown(im, t, .22, 12); im = thrown(im, t, 2.72, 12); return PP.snowfall(im, t)
def scene_z(t): i = int(10 + (t - T) * 12) % 30; return PP.snowfall(cast(t, i), t)
def scene_b(t): i = int(clamp((t - B0) / (C0 - B0) * 60, 0, 65)); im = outdoor(t, "flake", i); return PP.snowfall(im, t, 24, 5, 8)
def scene_c(t):
    i = int(clamp(26 * seg(t, C0, C1) + 52 * seg(t, C1, D0), 0, 77)); im = PP.tissue(t, 4, COLD); im = L.dust(im, t, 40, 3, 60, 600, -10, (ICE[1], ICE[2], S[1])); im = over(im, PP.seq(D, "lat", i)); return L.dust(im, t, 26, 12, 90, 600, -26, (ICE[2], ICE[1]))
def gi(t): return int(clamp(36 * seg(t, D0, D1) + 42 * seg(t, D1, E0), 0, 77))
def scene_d(t):
    i = gi(t); im = outdoor(t, "grain", i); a = anc(f"grain{i:03d}"); hot = seg(t, D1, D1 + 1.2)
    if hot > 0:                                                                     # 녹으며 나는 열: 붉은 빛 + 피어오르는 김
        m = np.asarray(PP.seq(D, "grain", i, int(a["hz"][1])))[..., 3] > 0; x, y = a["side"]; im = L.light_splash(im, m, x - 30, y, 120 + 10 * math.sin(t * 5), L.RED, K[4], .42 * hot); tx, ty = a["top"]
        im = L.smoke(im, [(tx + 34 * math.sin(k * 2.1) + 8 * math.sin(t * 2 + k), ty - 10 - (t * 46 + k * 31) % 150, 7 + ((t * 46 + k * 31) % 150) / 11) for k in range(6)], 5, (ICE[1], (170, 190, 200), S[1], CREAM[2]), .42 * hot, 12, t)
    return PP.snowfall(im, t, 30, 5, 4)
def ei(t): return int(clamp((t - E0) * 12, 0, 43))
def scene_e(t): return PP.snowfall(outdoor(t, "therm", ei(t)), t, 90, 4, 8)
def scene_f(t): return PP.snowfall(outdoor(t, "pre", int(clamp((t - F0) * 12, 0, 43))), t, 190, 3, 26)
def scene_g(t): return PP.snowfall(outdoor(t, "rust", int(clamp((t - G0) * 12, 0, 43))), t, 70, 6, 8)
def scene_h(t): im = outdoor(t, "push", int(clamp((t - H0) * 12, 0, 63))); return PP.snowfall(nightfall(im, seg(t, 31.4, 32.0)), t, 120, 8, 14, 20)

# ---------------- 카메라 ----------------
def scene_at(t):
    if t < B0: x, y = anc("cast000")["spot"]; u = in_cubic(seg(t, 1.9, B0)); return scene_a, 180 + (x - 180) * u, 320 + (y - 320) * u, 1 + .05 * in_out(seg(t, 0, 1.9)) + 2.6 * u, ov_a
    if t < C0: u = in_cubic(seg(t, 4.7, C0)); return scene_b, 180, 320, 1.6 - .6 * out_cubic(seg(t, B0, B0 + .7)) + 1.6 * u, ov_b
    if t < D0: return scene_c, 180, 320, 1.5 - .5 * out_cubic(seg(t, C0, C0 + .8)) + .06 * seg(t, C0 + .8, D0), ov_c
    if t < E0: return scene_d, 180, 320, 1.3 - .3 * out_cubic(seg(t, D0, D0 + .8)) + .06 * seg(t, D0 + .8, E0), ov_d
    if t < F0: return scene_e, 180, 320, 1.08 - .08 * out_cubic(seg(t, E0, E0 + .8)), ov_e
    if t < G0: return scene_f, 180, 320, 1.0 + .05 * seg(t, F0, G0), ov_f
    if t < H0: return scene_g, 180, 320, 1.0 + .05 * seg(t, G0, H0), ov_g
    if t < Z0: return scene_h, 180, 320, 1.0, ov_h
    return scene_z, 180, 320, 1.0, ov_h
def at(t, p): _, cx, cy, z, _ = scene_at(t); x0, y0 = clamp(cx - W / z / 2, 0, W - W / z), clamp(cy - H / z / 2, 0, H - H / z); return (p[0] - x0) * z, (p[1] - y0) * z

# ---------------- 글자(고정층) ----------------
def pop(t, t0, h=26): return max(0, int(round(h * (1 - out_back(seg(t, t0, t0 + .35))))))
def card(h, t, t0, a, b): y = pop(t, t0); d = sign(h, [50, 104 + y, 310, 180 + y], a); text(d, (180, 138 + y), b, INK, FB22, "mt")
def deg(h, t, t0, a, s, pre=None):
    y = pop(t, t0) if t0 else 0; sign(h, [50, 104 + y, 310, 188 + y], a); b = big(h, (172, 156 + y), s, GOLD[1], scale=2); d = ImageDraw.Draw(h); text(d, (b[2] + 7, b[3] - 24), "°C", INK, FB22); pre and text(d, (b[0] - 6, b[3] - 14), pre, INK, FB11, "ra")
def lab(h, t, p, dx, dy, s):
    x, y = at(t, p); X, Y = int(clamp(x + dx, 20, 284 - 11 * len(s))), int(clamp(y + dy, 200, 440)); leader(ImageDraw.Draw(h), [int(clamp(x, 20, 292)), int(clamp(y, 200, 450)), X + 10, Y + 8], GOLD[1]); tag(h, (X, Y), s)
def ov_a(h, t): t < 2.3 and card(h, 9, 0, "하얀 가루 한 줌에", "눈이 녹는다?")
def ov_b(h, t): t < 5.0 and card(h, t, B0, "비밀은", "물이 어는 온도")
def ov_c(h, t):
    if t < C1: deg(h, t, C0 + .1, "물이 어는 온도", "0")
    elif t < D0 - .1: card(h, t, C1, "소금기가 섞이면", "어는점 내림")
    if 6.2 < t < C1: lab(h, t, anc("lat010")["w"], 30, 120, "얼음 = 줄 맞춘 물")
    if t > 9.2: lab(h, t, anc("lat060")["ion"], -60, 200, "끼어든 소금기")
def ov_d(h, t):
    if t < D1: card(h, t, D0, "습기를 빨아들인다", "조해성")
    elif t < E0 - .1: card(h, t, D1, "물에 녹으면서", "열까지 낸다")
    if 12.5 < t < 17.7: lab(h, t, anc(f"grain{gi(t):03d}")["side"], -170, 110, "염화칼슘 알갱이")
def ov_e(h, t):
    u = clamp((ei(t) - 4) / 26); v = int(round(50 * in_out(u))); deg(h, t, E0, "진한 염화칼슘 물이 어는 온도", f"-{v}" if v else "0", "약" if v >= 50 else None)
    a = anc(f"therm{ei(t):03d}"); x, y = at(t, a["l"]); xr, _ = at(t, a["r"])
    if t > 18.8: tag(h, (int(clamp(x - 26, 18, 200)), int(min(y + 14, 448))), "그냥 물"); tag(h, (int(clamp(xr - 48, 100, 200)), int(min(y + 14, 448))), "염화칼슘 물")
def ov_f(h, t):
    t < G0 - .1 and card(h, t, F0, "눈 오기 전에", "미리 뿌린다"); a = anc("pre020"); x, y = at(t, a["l"]); xr, _ = at(t, a["r"])
    if t > 22.3: tag(h, (int(clamp(x - 30, 18, 200)), 436), "안 뿌림"); tag(h, (int(clamp(xr - 34, 150, 226)), 436), "미리 뿌림")
def ov_g(h, t):
    t < H0 - .1 and card(h, t, G0, "단점은", "쇠가 녹슨다"); a = anc(f"rust{int(clamp((t - G0) * 12, 0, 43)):03d}")
    if 26 < t < H0 - .1: lab(h, t, a["rail"], -30, -70, "다리 난간"); lab(h, t, a["rim"], 10, 100, "차 바퀴")
def ov_h(h, t):
    if t < 31.6: card(h, t, H0, "쌓인 눈은", "빨리 치운다")
    else: card(h, t, 31.6, "오늘 밤 제설", "몇 번 밀었나요?")

# ---------------- 타임라인 ----------------
CAPS = [(b["t"][0], b["t"][1], b["caption"], b["hl"]) for b in json.load(open(f"{px.ROOT}/mil/specs/MD116.json", encoding="utf-8"))["beats"]]
SFX = [(0.0, "whoosh_soft"), (.2, "whoosh_rise")] + [(round(.7 + i * .07, 2), "tick") for i in range(9)] + [(1.9, "whoosh_rise"), (B0, "pop_low")] + [(round(2.8 + i * .16, 2), "tick") for i in range(5)] + [(3.7, "blip"), (4.7, "whoosh_rise"), (C0, "pop_low"), (6.2, "blip"), (7.2, "tick"), (C1, "whoosh_soft"), (8.5, "pop_8bit"), (8.9, "pop_8bit"), (9.2, "clank"), (9.8, "tick"), (10.4, "tick"), (11.0, "blip"),
      (D0, "whoosh_soft"), (11.8, "pop_low")] + [(round(12.4 + i * .3, 2), "blip") for i in range(7)] + [(D1, "whoosh_rise"), (15.0, "pop_low"), (16.0, "whoosh_soft"), (17.0, "blip"), (E0, "pop_low")] + [(round(18.4 + i * .17, 2), "tick") for i in range(12)] + [(20.6, "lock_beep"), (21.2, "blip"), (F0, "whoosh_soft"), (21.8, "pop_low"), (22.9, "tick"), (23.6, "tick"), (24.3, "coin_get"), (G0, "whoosh_soft"), (25.4, "clank"), (26.2, "tick"), (26.8, "clank"), (27.6, "tick"), (28.2, "clank")] + \
      [(round(H0 + i * .667, 2), "whoosh_soft") for i in range(7)] + [(29.0, "pop_low"), (31.6, "pop_low"), (32.4, "clank"), (33.5, "whoosh_soft")]
BOUNDS = [(D0 - .3, D0), (E0 - .3, E0), (F0 - .3, F0), (G0 - .3, G0), (H0 - .3, H0), (Z0 - .4, Z0)]
def frame(t):
    fn, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(fn(t), 56), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: g, ncx, ncy, nz, _ = scene_at(b + .001); out = px.dissolve(out, px.cam(px.limit(g(b + .001), 56), ncx, ncy, nz), seg(t, a, b))
    out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD116", SFX, (), only=[float(x) for x in sys.argv[sys.argv.index("--preview") + 1:]] or [.9, 4.2, 7, 10.6, 13.6, 16.6, 20.8, 23.6, 27.6, 30.4, 33.6])
    else: px.render_video(frame, T, OUT, "MD116", SFX, (), bgm="horizon"); print("done")
