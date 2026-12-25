"""MD114 행군 근육통은 왜 하루 뒤에 올까 (픽셀 v3, 34초) → out/MD114/MD114.mp4 + contact.png
사용: python mil/px_md114.py [--preview 초 초 …]   (3D 층은 mil/assets_px_hill.py → out/MD114/px3)
흐름: 해 뜨는 산길을 내려가는 병사들 → 허벅지로 줌인 = 근섬유 다발(젖산은 1시간 안에 빠져나감) → 내리막에서 늘어나며 버티는 허벅지 근육
→ 근섬유가 늘어나다 작은 손상, 고치는 세포가 모여듦(91장 슬로 모션) → 앉아 쉬는 병사 + 1~3일 그래프 → 두 번째 오르막은 덜 아픔 → 첫 장면으로 이어짐
사실·출처는 mil/specs/MD114.json. 근육·세포는 설명용으로 크게 그린 개략 그림. 글자는 모두 px.overlay 고정층."""
import json, math, os, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px, px_ppl as PP
from px import W, H, INK, CREAM, GOLD, FB11, FB22, text, big, sign, tag, leader, chip, seg, in_out, out_cubic, in_cubic, out_back, clamp, overlay
import px_tone; px_tone.day()                                                   # 밝은 톤(사용자 확정 2026-12-25)
L = PP.setup(); K, E, O, S, XS, YS, BT, title = L.K, L.E, L.O, L.S, L.XS, L.YS, L.BT, L.title
px.SAFE = True
FPS, T, OUT, D = 30, 34.0, "out/MD114", "out/MD114/px3"
B0, C0, D0, E0, F0, G0, H0 = 5.2, 10.6, 13.4, 17.0, 20.8, 25.0, 29.6
anc = lru_cache(None)(lambda n: json.load(open(f"{D}/{n}_anchors.json")))
def over(im, s, dx=0, dy=0): im.paste(s, (int(round(dx)), int(round(dy))), s); return im
BLUE = PP.PM["blue"][1]
@lru_cache(64)
def back(hz, drift):
    im = L.sky(hz, 3, drift=drift, sun=(318, None)); im = L.ridge(im, hz + 6, 74, 5, (K[1], K[2], K[3]), 90); im = L.ridge(im, hz + 16, 44, 11, (K[0], K[1], K[2]), 60); im = L.smoke(im, [(x, hz + 2 + 5 * math.sin(x), 17) for x in range(-10, 380, 34)], 5, (K[2], K[3], K[3], K[4]), .55, 14)
    return L.ridge(im, hz + 40, 34, 23, (K[0], K[1], K[2]), 46, 60)
def outdoor(t, n, i, wide=0):
    a = anc(f"{n}{i:03d}"); hz = int(a["hz"][1]); im = back(hz, int(t * 4)).copy(); im = L.dust(im, t, 18, 5, 120, 330, -9, (K[4], K[5], S[1])); im = over(im, PP.seq(D, n, i, hz)); return PP.grade(L.dust(im, t, 26, 9, 330, 620, -20), PP.DAWN)
def scene_a(t): return outdoor(t, "trail", int(clamp(t * 12, 0, 63)))
def scene_h(t): return outdoor(t - H0, "trail", int(clamp((t - H0) * 12, 0, 63)))
def scene_c(t): return outdoor(t, "leg", int(clamp((t - C0) * 12, 0, 35)))
def scene_f(t): i = int(t * 8) % 16; return outdoor(t, "sit", i)
def scene_g(t): return outdoor(t, "ridge", int(clamp((t - G0) * 12, 0, 55)))

# ---------------- 근섬유 다발과 젖산 (5.2~10.6초) ----------------
LAC = ((150, 104, 26), (232, 176, 48), (255, 232, 150))
def scene_b(t):
    i = int(t * 10) % 32; im = PP.tissue(t); im = over(im, PP.seq(D, "fib", i)); a = anc(f"fib{i:03d}"); vx, vy = a["ves"]; rn = np.random.RandomState(4)
    for k in range(34):                                                              # 젖산 알갱이: 근섬유 사이에 떠 있다가 혈관으로 모여 빠져나간다
        x0, y0 = rn.uniform(20, 300), rn.uniform(215, 440); ph = rn.uniform(0, 6.3); go = 7.4 + k * .075; u = seg(t, go, go + .8); w = seg(t, go + .8, go + 1.5); x = x0 + 7 * math.sin(t * 1.1 + ph); y = y0 + 6 * math.cos(t * 1.4 + ph * 2); jx, jy = 60 + k * 4, vy - 52 + k * 1.3; x += (jx - x) * in_out(u); y += (jy - y) * in_out(u); x += (vx - jx) * w; y += (vy - jy) * w + 120 * max(0, w - .7)
        if w < 1: PP.ball(im, x, y, 3 + k % 3, LAC)
    for k in range(7):                                                               # 혈관 속 흐름
        u = (t * .5 + k / 7) % 1; x, y = 6 + (vx - 6) * u, vy - 86 + 86 * u ** .8; ImageDraw.Draw(im).rectangle([x - 2, y - 1, x + 2, y + 1], fill=(236, 120, 96))
    return L.dust(im, t, 30, 8, 180, 600, -12, (S[1], CREAM[1], K[4]))

# ---------------- 근섬유 손상과 회복 (13.4~20.8초) ----------------
CELLC = {(18, 46, 48): (58, 112, 98), (42, 98, 92): (112, 164, 130), (122, 172, 144): (188, 214, 164), (44, 52, 34): (46, 94, 84), (100, 110, 58): (78, 130, 106), (182, 172, 98): (104, 154, 122)}   # 고치는 세포: 옅은 연두빛 몸, 핵은 한 톤만 진하게
def scene_d(t):
    i = int(clamp((t - D0) * 12, 0, 90)); im = PP.tissue(t, 9); im = PP.grade(over(im, PP.seq(D, "tear", i)), CELLC); q = np.asarray(PP.seq(D, "tear", i)); a = (q[..., 3] > 0) & ~np.any([(q[..., :3] == c).all(-1) for c in CELLC], axis=0); hot = seg(t, E0, E0 + 2.0); cx, cy = anc(f"tear{i:03d}")["cut"]
    for k, (dx, dy, r) in enumerate(((0, 0, 92), (-112, -78, 70), (-16, 88, 66))): im = L.light_splash(im, a, cx + dx, cy + dy, r * (1 + .10 * math.sin(t * 5 + k)), L.RED, K[4], (.16 + .62 * hot) * seg(t, 15, 16))
    if D0 + 1.6 < t < E0: im = L.debris(im, (t - D0 - 1.6) % .9, 10, cx, cy, 3 + int((t - D0) / .9), (20, 70), (-200, 20), 60, .9, ((250, 238, 204), (212, 92, 70)))
    return L.dust(im, t * 1.4, 34, 8, 130, 560, -16, (S[1], CREAM[1], K[4]))

# ---------------- 카메라 ----------------
def scene_at(t):
    if t < B0: x, y = anc(f"trail{int(clamp(t * 12, 0, 63)):03d}")["thigh"]; u = in_cubic(seg(t, 4.2, B0)); return scene_a, 180 + (x - 180) * u, 320 + (y - 75 - 320) * u, 1 + .05 * in_out(seg(t, 0, 4.2)) + 1.3 * u, ov_a
    if t < C0: return scene_b, 190, 320, 1.7 - .7 * out_cubic(seg(t, B0, B0 + .8)) + .06 * seg(t, B0 + .8, C0), ov_b
    if t < D0: u = in_cubic(seg(t, 12.7, D0)); x, y = anc(f"leg{int(clamp((t - C0) * 12, 0, 35)):03d}")["thigh"]; return scene_c, 180 + (x - 180) * u, 320 + (y - 320) * u, 1.08 - .08 * out_cubic(seg(t, C0, C0 + .8)) + 2.6 * u, ov_c
    if t < F0: return scene_d, 180, 320, 1.5 - .5 * out_cubic(seg(t, D0, D0 + .8)) + .10 * seg(t, D0 + .8, F0), ov_d
    if t < G0: return scene_f, 185, 340, 1 + .07 * seg(t, F0, G0), ov_f
    if t < H0: return scene_g, 180, 320, 1.06 - .06 * out_cubic(seg(t, G0, G0 + 1)), ov_g
    return scene_h, 180, 320, 1.0, ov_h
def at(t, p): _, cx, cy, z, _ = scene_at(t); x0, y0 = clamp(cx - W / z / 2, 0, W - W / z), clamp(cy - H / z / 2, 0, H - H / z); return (p[0] - x0) * z, (p[1] - y0) * z

# ---------------- 글자(고정층) ----------------
def pop(t, t0, h=26): return max(0, int(round(h * (1 - out_back(seg(t, t0, t0 + .35))))))
def ov_a(h, t):
    if t > 4.5: return
    d = sign(h, [50, 104, 310, 188], "근육통이 가장 아픈 때"); b = big(h, (150, 156), f"24~{24 + int(48 * out_cubic(seg(t, .2, 1.4)))}" if t > .1 else "24~72", GOLD[1], scale=2); text(ImageDraw.Draw(h), (b[2] + 7, b[3] - 24), "시간 뒤", INK, FB11)
def ov_b(h, t):
    if t < 8.0: y = pop(t, B0); d = sign(h, [50, 104 + y, 310, 180 + y], "흔한 이야기"); text(d, (180, 138 + y), "젖산 때문이다?", INK, FB22, "mt")
    elif t < C0 - .1: y = pop(t, 8.0); d = sign(h, [50, 104 + y, 310, 188 + y], "젖산이 정상으로 돌아오는 시간"); b = big(h, (150, 156 + y), "1", GOLD[1], scale=2); text(ImageDraw.Draw(h), (b[2] + 8, b[3] - 24), "시간 안", INK, FB22)
    if 5.9 <= t < 8.8: leader(ImageDraw.Draw(h), [150, 420, 92, 462], GOLD[1]); tag(h, (58, 460), "젖산")
    if t >= 8.8: leader(ImageDraw.Draw(h), [232, 420, 214, 462], GOLD[1]); tag(h, (190, 460), "혈관")
def ov_c(h, t):
    if t > 12.9: return
    y = pop(t, C0); d = sign(h, [50, 104 + y, 310, 180 + y], "진짜 원인은 내리막"); text(d, (180, 138 + y), "늘어나며 버틴다", INK, FB22, "mt")
    if t > 11.1: x, yy = at(t, anc(f"leg{int((t - C0) * 12):03d}")["thigh"]); leader(ImageDraw.Draw(h), [x + 12, yy, 226, 236], GOLD[1]); tag(h, (196, 220), "허벅지 앞 근육")
def ov_d(h, t):
    if t < E0:
        y = pop(t, D0); d = sign(h, [50, 104 + y, 310, 180 + y], "근섬유를 확대하면"); text(d, (180, 138 + y), "아주 작은 손상", INK, FB22, "mt")
        if t > 15.4: x, yy = at(t, anc(f"tear{int((t - D0) * 12):03d}")["cut"]); leader(ImageDraw.Draw(h), [x, yy + 6, 150, 452], GOLD[1]); tag(h, (118, 452), "미세 손상")
    else:
        y = pop(t, E0); d = sign(h, [50, 104 + y, 310, 180 + y], "몸이 상처를 고치는 중"); text(d, (180, 138 + y), "염증 → 통증", INK, FB22, "mt")
        if t > 18.8: tag(h, (118, 452), "고치는 세포")
def ov_f(h, t):
    y = pop(t, F0); d = sign(h, [36, 104 + y, 324, 238 + y], "행군 뒤 며칠"); d = ImageDraw.Draw(h); x0, y0, x1, y1 = 56, 142 + y, 300, 216 + y; q = (x1 - x0) / 4; u = seg(t, 21.1, 23.6); d.rectangle([x0 + q, y0 - 2, x0 + 3 * q, y1], fill=(236, 196, 120)); d.line([x0, y0 - 4, x0, y1, x1, y1], fill=INK, width=2)
    for k in range(5): d.line([x0 + q * k, y1, x0 + q * k, y1 + 3], fill=INK); text(d, (x0 + q * k, y1 + 5), ("끝", "1일", "2일", "3일", "4일")[k], INK, FB11, "mt")
    xs = np.linspace(0, 4, 90); lac = [y1 - 58 * math.exp(-(x / .06)) for x in xs]; so = [y1 - 64 * math.exp(-((x - 1.9) / (.95 if x < 1.9 else 1.05)) ** 2) * min(1, x / .3) for x in xs]; n = max(2, int(90 * u))
    for ys, c, w in ((lac, BLUE[1], 2), (so, L.RED, 3)): p = [(x0 + a * q, b) for a, b in zip(xs[:n], ys[:n])]; d.line(p, fill=c, width=w)
    text(d, (x0 + 10, y0 + 2), "젖산", BLUE[1], FB11)
    if u > .6: text(d, (x0 + 2 * q, y0 + 26), "근육통", L.RED, FB11, "mt")
def ov_g(h, t):
    y = pop(t, G0); d = sign(h, [40, 104 + y, 320, 184 + y], "같은 행군, 근육통 크기"); d = ImageDraw.Draw(h); text(d, (54, 134 + y), "첫 번째", INK, FB11); text(d, (54, 158 + y), "두 번째", INK, FB11); a, b = int(190 * out_cubic(seg(t, 25.4, 26.2))), int(84 * out_back(seg(t, 26.6, 27.2)))
    for yy, w, c in ((132 + y, a, (L.RED, (232, 112, 78))), (156 + y, b, (GOLD[1], GOLD[2]))):
        if w > 3: d.rectangle([106, yy, 106 + w, yy + 14], fill=INK); d.rectangle([107, yy + 1, 105 + w, yy + 13], fill=c[0]); d.line([108, yy + 3, 103 + w, yy + 3], fill=c[1], width=2)
    if t >= 27.3: text(d, (200, 158 + y), "근육이 적응", INK, FB11)
def ov_h(h, t):
    y = pop(t, H0); d = sign(h, [50, 104 + y, 310, 188 + y], "근육통이 가장 심한 때"); b = big(h, (150, 156 + y), "1~3", GOLD[1], scale=2); text(ImageDraw.Draw(h), (b[2] + 8, b[3] - 24), "일째", INK, FB22)

# ---------------- 타임라인 ----------------
CAPS = [(b["t"][0], b["t"][1], b["caption"], b["hl"]) for b in json.load(open(f"{px.ROOT}/mil/specs/MD114.json", encoding="utf-8"))["beats"]]
STEPS = [(round(a + i * 7 / 12, 2), "tick") for a, b in ((0.1, 4.2), (G0 + .1, H0 - .4), (H0 + .1, T - .3)) for i in range(int((b - a) * 12 / 7))]
SFX = STEPS + [(0.0, "whoosh_soft"), (0.05, "pop_low"), (1.4, "clank"), (2.6, "blip"), (4.2, "whoosh_rise"), (B0, "pop_low"), (5.9, "pop_8bit"), (7.4, "whoosh_soft"), (8.0, "pop_low"), (8.8, "blip"), (10.2, "coin_get"), (C0, "whoosh_soft"), (11.1, "pop_8bit"), (12.7, "whoosh_rise"), (D0, "pop_low"), (14.9, "hit_crunch"), (15.4, "blip"),
       (E0, "pop_low"), (17.6, "pop_8bit"), (18.2, "pop_8bit"), (18.8, "blip"), (F0, "whoosh_soft"), (20.9, "pop_low")] + [(21.1 + i * .25, "tick") for i in range(10)] + [(23.6, "lock_beep"), (G0, "whoosh_soft"), (25.4, "pop_low"), (26.6, "coin_get"), (27.3, "blip"), (H0, "pop_low"), (30.0, "clank"), (33.4, "whoosh_rise")]
BOUNDS = [(C0 - .3, C0), (F0 - .3, F0), (G0 - .3, G0), (H0 - .3, H0)]
def frame(t):
    fn, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(fn(t), 56), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: g, ncx, ncy, nz, _ = scene_at(b + .001); out = px.dissolve(out, px.cam(px.limit(g(b + .001), 56), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, [(14.9, 3)]); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD114", SFX, (), only=[float(x) for x in sys.argv[sys.argv.index("--preview") + 1:]] or [.5, 4.9, 6.5, 9, 11.8, 13.3, 14.6, 16, 18, 20, 23.5, 27, 32])
    else: px.render_video(frame, T, OUT, "MD114", SFX, (), bgm="lab"); print("done")
