"""MD130 총은 왜 뒤로 튈까 (원리 과학, 픽셀 v3, 34초) → out/MD130/MD130.mp4 + contact.png
사용: python mil/px_md130.py [--preview 초 초 …]   (3D 층은 mil/assets_px_range.py → out/MD130/px3)
흐름: 노을 사격장 엎드려쏴 → 느린 재생(총알은 앞, 총은 뒤) → 총 안 단면: 가스가 양쪽을 밂 → 저울: 총알 1발 vs 소총, 800발 넘게 쌓아야 수평
→ 줄에 매단 총이 초속 약 1m로 밀림 → 총구 가스 → 어깨: 틈이 있으면 때리고, 붙이면 함께 밀림 → 다시 사격(첫 장면으로 이어짐)
사실·출처는 mil/specs/MD130.json(초속 약 1m = 0.004kg×920m/s÷3.3kg, 총알만 계산). 총·사수는 개략. 글자는 모두 px.overlay 고정층."""
import json, math, os, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px, px_ppl as PP
from px import W, H, INK, CREAM, GOLD, FB11, FB22, text, big, sign, tag, leader, chip, seg, in_out, out_cubic, in_cubic, out_back, clamp, overlay
L = PP.setup(); K, E, O, S, XS, YS, BT, title = L.K, L.E, L.O, L.S, L.XS, L.YS, L.BT, L.title
px.SAFE = True
FPS, T, OUT, D = 30, 34.0, "out/MD130", "out/MD130/px3"
B0, C0, D0, E0, F0, G0, H0, I0 = 2.8, 5.6, 8.4, 16.8, 19.6, 22.4, 28.0, 31.0
anc = lru_cache(None)(lambda n: json.load(open(f"{D}/{n}_anchors.json")))
def over(im, s, dx=0, dy=0): im.paste(s, (int(round(dx)), int(round(dy))), s); return im
@lru_cache(64)
def back(hz, drift): im = L.sky(hz, 3, drift=drift, sun=(322, None)); im = L.ridge(im, hz + 4, 66, 5, (K[1], K[2], K[3]), 90); return L.ridge(im, hz + 8, 34, 11, (K[0], K[1], K[2]), 60, 30)
def world(t, n, i, dx=0, dy=0):
    q = n if i is None else f"{n}{i:03d}"; hz = int(anc(q)["hz"][1]); im = back(hz + dy, int(t * 4)).copy(); im = L.dust(im, t, 18, 5, 120, 330, -9, (K[4], K[5], S[1])); return over(im, PP.seq(D, n, i, hz), dx, dy)
def flash(im, x, y, a, ang=0, k=1.0, side=True):
    """총구 불꽃(a = 발사 뒤 초): 앞으로 긴 불 + 옆으로 갈라진 불 → 연기"""
    if a < 0: return im
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); g = min(1, a / .05) * k; h = 1 - seg(a, .05, .24)
    im = L.smoke(im, [(x + c * (12 + 20 * q) * (1 + a) * k, y + s * (12 + 20 * q) - q * 3 - 26 * a, (7 + 5 * q) * g * (1 + a * 1.2)) for q in range(4)], 6, (K[1], K[2], K[3], K[4]), .85 * (1 - seg(a, .3, 1.3)), 9, t=a)
    if h > 0:
        im = L.fire(im, [(x + c * 26 * g, y + s * 26 * g, 32 * g, 10 * g, ang)] + ([(x + 8, y - 12 * g, 13 * g, 5 * g, -62), (x + 8, y + 12 * g, 13 * g, 5 * g, 62)] if side else []), 3, 7, t=a, heat=h)
        if a < .05: px.star(ImageDraw.Draw(im), x + 6, y, 24 * k)
    return im
SHOTS = [5 / 12, 3 + 5 / 12]
def prone(t, dy=0):
    i = int(t * 12) % 36; a = t % 3 - 5 / 12; im = world(t, "prone", i, 0, dy); A = anc(f"prone{i:03d}"); x, y = A["muz"]; y += dy; ang = math.degrees(math.atan2(A["muz"][1] - A["butt"][1], A["muz"][0] - A["butt"][0]))
    if 0 <= a < 1.4:
        im = flash(im, x, y, a, ang, 1.15); im = L.light_splash(im, (np.asarray(PP.seq(D, "prone", i, int(A["hz"][1])))[..., 3] > 0) & (YS > 200), x - 10, y + 10, 120, K[4], K[5], .55 * (1 - seg(a, 0, .16)))
        im = L.debris(im, a, 1, A["ej"][0], A["ej"][1] + dy, 5, (110, 130), (-120, -100), 330, 2.2, (GOLD[1],)); im = L.smoke(im, [(x - 12 + 16 * q, A["mat"][1] + 0 if "mat" in A else y + 62, 6 + 8 * min(1, a * 3)) for q in range(4)], 9, (E[1], E[2], K[3]), .5 * (1 - seg(a, .1, 1.1)), 8, t=a)
        if a < .10: c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); r = a * 3600; ImageDraw.Draw(im).line([x + c * r, y + s * r, x + c * (r + 70), y + s * (r + 70)], fill=CREAM[2], width=2)
    return L.meadow(L.dust(im, t, 26, 5, 380, 600), t, 566, 3, 8 * math.sin(t * .2))
def scene_a(t): return prone(t, 40)
def scene_h(t): return prone(t - H0 + 0.0, 40)

# ---------------- 느린 재생 (2.8~5.6초) ----------------
def scene_b(t):
    i = int(clamp((t - B0) * 12, 0, 33)); im = world(t, "close", i, 0, 46); A = anc(f"close{i:03d}"); x, y = A["muz"]; y += 46; a = (t - B0 - 5 / 12) / 3.0
    if a > 0: im = flash(im, x, y, a * .55, -3, 1.5); u = a * 150; BX = x + 20 + u; bullet2(im, BX, y - 3 - u * .05, 1.0) if BX < W + 20 else None; im = L.debris(im, a, 1, A["ej"][0], A["ej"][1] + 46, 5, (110, 130), (-120, -100), 330, 2.2, (GOLD[1],))
    return L.dust(im, t, 30, 5, 330, 600)
def bullet2(im, x, y, k):
    d = ImageDraw.Draw(im); C = PP.PM["wood"][1]; d.polygon([(x - 9 * k, y - 4 * k), (x + 1 * k, y - 4 * k), (x + 9 * k, y), (x + 1 * k, y + 4 * k), (x - 9 * k, y + 4 * k)], fill=E[2], outline=INK); d.line([x - 7 * k, y - 2 * k, x + 2 * k, y - 2 * k], fill=K[5], width=2); [d.line([x - (16 + 9 * j) * k, y + (j % 3 - 1) * 4, x - (24 + 12 * j) * k, y + (j % 3 - 1) * 4], fill=(K[4], K[5], CREAM[1])[j % 3]) for j in range(5)]

# ---------------- 총 안 단면 (5.6~8.4초) ----------------
def scene_c(t):
    i = int(clamp((t - C0) * 24, 0, 67)); im = back(470, int(t * 4) + 60).copy(); im = L.smoke(im, [(x, 440 + 8 * math.sin(x + t * .4), 40) for x in range(0, 380, 60)], 4, (K[0], K[1], K[2], K[3]), .8, t=t * .3); lay = PP.seq(D, "cut", i); A = anc(f"cut{i:03d}"); a = (i - 9) / 24
    im = over(im, lay); x0, y0 = A["gl"]; x1, _ = A["gr"]; r = abs(A["top"][1] - y0) + 5
    if a > 0:
        k = clamp(a * 6); w = min(x1, W + 30) - x0; n = max(2, int(w / 24)); q = 1 + .08 * math.sin(t * 31); im2 = L.fire(im, [(x0 + 10 + (w - 20) * (j + .5) / n, y0 + 2 * math.sin(j * 2 + t * 20), w / n * .95 + 8, r * 1.5 * k * q, 0) for j in range(n)], 5, 10, t=t, heat=1.0 - .25 * seg(a, 1, 2.2)); yy = np.abs(YS - y0) < r * (1 + .45 * (XS < x0 + 30)); m = yy & (XS > x0 - 1) & (XS < x1 + 1); im = L.put(im, np.asarray(im2), m); ob = np.asarray(lay)[..., 3] > 0; im = L.light_splash(im, ob & ~m, (x0 + min(x1, W)) / 2, y0, 130, K[4], K[5], .42 * k)
        d = ImageDraw.Draw(im)
        for j in range(5): u = (t * 2.2 + j / 5) % 1; X = x1 - 40 + 34 * u; d.line([X - 8, y0 + (j - 2) * 4, X, y0 + (j - 2) * 4], fill=CREAM[2]); X = x0 + 40 - 34 * u; d.line([X, y0 + (j - 2) * 6, X + 8, y0 + (j - 2) * 6], fill=CREAM[2])
        if a > .15: arrow(im, min(x1 + 34, 300), y0 + 92, 58 * clamp((a - .15) * 5), 1); arrow(im, x0 - 6, y0 + 92, 58 * clamp((a - .15) * 5), -1)
    return L.dust(im, t, 30, 8, 180, 600, -12, (S[1], CREAM[1], K[4]))
def arrow(im, x, y, ln, s, c=(GOLD[0], GOLD[1], GOLD[2]), w=8):
    """가로 입체 화살표: s=1 오른쪽 / -1 왼쪽"""
    if ln < 20: return
    d = ImageDraw.Draw(im); x1 = x + s * ln; b = x1 - s * 16; d.polygon([(x, y - w - 1), (b, y - w - 1), (b, y - w - 10), (x1 + s * 3, y), (b, y + w + 10), (b, y + w + 1), (x, y + w + 1)], fill=INK)
    d.rectangle([min(x, b) + 1, y - w + 1, max(x, b) - 1, y + w - 1], fill=c[1]); d.rectangle([min(x, b) + 1, y - w + 1, max(x, b) - 1, y - w + 4], fill=c[2]); d.rectangle([min(x, b) + 1, y + w - 4, max(x, b) - 1, y + w - 1], fill=c[0]); d.polygon([(b, y - w - 7), (x1, y), (b, y + w + 7)], fill=c[1]); d.polygon([(b, y - w - 7), (x1, y), (b, y - 2)], fill=c[2])

# ---------------- 저울 (8.4~16.8초) ----------------
def bi(t): return int(clamp((t - D0) * 12, 0, 100))
def scene_d(t):
    i = bi(t); im = world(t, "bal", i, 0, 14); A = anc(f"bal{i:03d}")
    if i < 34: x, y = A["bl"]; r = 14 + 2 * math.sin(t * 5); px.brackets(ImageDraw.Draw(im), [x - r - 6, y + 14 - r, x + r + 6, y + 10 + r], GOLD[1], 6)
    if 43 <= i < 56: im = L.dust(im, t * 5, 20, 3, A["panr"][1] - 20, A["panr"][1] + 30, 30)
    return L.dust(im, t, 26, 5, 380, 600)

# ---------------- 줄에 매단 총 (16.8~19.6초), 총구 가스 (19.6~22.4초) ----------------
def scene_e(t):
    i = int(clamp((t - E0) * 12, 0, 33)); im = world(t, "hang", i, 0, 20); A = anc(f"hang{i:03d}"); a = t - E0 - 5 / 12; x, y = A["muz"]; y += 20; m0 = anc("hang005")["muz"]
    if a > 0:
        im = flash(im, m0[0] + 3, m0[1] + 20, a, 0, 1.2)
        if a < .12: r = a * 3000; ImageDraw.Draw(im).line([m0[0] + r, m0[1] + 20, m0[0] + r + 60, m0[1] + 20], fill=CREAM[2], width=2)
    return L.dust(im, t, 26, 5, 380, 600)
def scene_f(t):
    a = (t - F0) / 1.6; rc = 13 * math.sin(min(1, max(0, a) * 1.6) * 3.14) + 2 * math.sin(t * 9); im = world(t, "muz", None, -rc, 30); x, y = anc("muz")["muz"]; x -= rc; y += 30; p = .72 + .28 * math.sin(t * 17) * .4; g = clamp(a * 6 + .3); k = 1 - .35 * seg(t, 21.2, C1)
    lit = np.roll(np.roll(np.asarray(PP.seq(D, "muz", None, int(anc("muz")["hz"][1])))[..., 3] > 0, 30, 0), -int(round(rc)), 1)          # 총열·땅에만 닿는 빛
    im = L.light_splash(im, lit, x + 26 * g, y + 6, 118 + 10 * p, K[4], K[5], .62 * k * min(1, g))                                    # 불꽃 가운데서 둥글게, 끝으로 갈수록 성기게(연기·불꽃보다 먼저)
    im = L.smoke(im, [(x + 30 + 30 * j + 8 * math.sin(t * 2 + j), y - j * 3 - 6 * math.sin(t + j * 2), 20 + 13 * j) for j in range(6)], 6, (K[1], K[2], K[3], K[4]), .95, 13, t=t * 3)
    im = L.fire(im, [(x + 42 * g, y, 52 * g * p, 19 * g, 0), (x + 18, y - 26 * g, 30 * g * p, 9 * g, -58), (x + 18, y + 26 * g, 30 * g * p, 9 * g, 58), (x + 84 * g, y, 40 * g, 30 * g * p, 0)], 3, 11, t=t * 2, heat=k); im = L.streaks(im, x + 20, y, 0, 26, 26, 30, 190, 3 + int(t * 15), (K[5], CREAM[2]))
    arrow(im, x - 30, y + 76, 70 * out_back(seg(t, F0 + .5, F0 + .9)), -1, ((92, 24, 22), L.RED, (232, 112, 78))) if t > F0 + .55 else None
    return L.dust(im, t, 26, 5, 380, 600)
C1 = G0

# ---------------- 어깨 (22.4~28초) ----------------
def scene_g(t):
    i = int(clamp((t - G0) * 12, 0, 33)) if t < 25.2 else 34 + int(clamp((t - 25.2) * 12, 0, 33)); br = int(round(4 * math.sin(t * 3.4))); im = world(t, "shd", i, 0, 30 + br); A = anc(f"shd{i:03d}"); a = (i % 34 - 9) / 12; x, y = A["butt"]; y += 30 + br; loose = t < 25.2
    if 0 <= a < .5 and loose: d = ImageDraw.Draw(im); px.star(d, x + 2, y - 6, int(26 * (1 - a)) + 6); im = L.streaks(im, x, y - 6, 180, 70, 16, 24, 60, 4, (L.RED, K[5]))
    if 0 <= a < 1.6 and not loose:
        for q in range(4): r = 24 + 26 * q + a * 60; d = ImageDraw.Draw(im); d.arc([x - r, y - r * .8, x + r, y + r * .8], 130, 232, fill=(GOLD[1], GOLD[2], K[4], K[3])[q], width=2)
    return L.dust(im, t, 26, 5, 380, 600)

# ---------------- 카메라 ----------------
def scene_at(t):
    if t < B0: return scene_a, 180, 330, 1.0 + .05 * in_out(seg(t, 0, B0)), ov_a
    if t < C0: x, y = 160, 385; u = in_cubic(seg(t, 4.7, C0)); return scene_b, 180 + (x - 180) * u, 330 + (y - 330) * u, 1 + .05 * seg(t, B0, 4.7) + 1.1 * u, ov_b
    if t < D0: return scene_c, 180, 320, 1.7 - .7 * out_cubic(seg(t, C0, C0 + .5)) + .06 * seg(t, C0 + .5, D0), ov_c
    if t < E0: return scene_d, 180, 320, 1.10 - .10 * in_out(seg(t, 10.8, 11.6)) + .03 * seg(t, 14, E0), ov_d
    if t < F0: return scene_e, 180, 320, 1.0 + .04 * seg(t, E0, F0), ov_e
    if t < G0: return scene_f, 172, 330, 1.15 - .06 * out_cubic(seg(t, F0, F0 + .7)), ov_f   # 반동으로 층이 -15~+2칸 밀려도 끝이 안 비게
    if t < H0: return scene_g, 170, 330, 1.0 + .06 * in_out(seg(t, G0, H0)), ov_g
    return scene_h, 180, 330, 1.10 - .10 * in_out(seg(t, H0, T - .2)), ov_h
def at(t, p): _, cx, cy, z, _ = scene_at(t); x0, y0 = clamp(cx - W / z / 2, 0, W - W / z), clamp(cy - H / z / 2, 0, H - H / z); return (p[0] - x0) * z, (p[1] - y0) * z

# ---------------- 글자(고정층) ----------------
def pop(t, t0, h=26): return max(0, int(round(h * (1 - out_back(seg(t, t0, t0 + .35))))))
def card(h, t, t0, head, body): y = pop(t, t0); d = sign(h, [50, 104 + y, 310, 180 + y], head); text(d, (180, 138 + y), body, INK, FB22, "mt")
def ov_a(h, t):
    y = 0; d = sign(h, [50, 104, 310, 188], "총구를 떠나는 총알 속도"); n = int(920 * out_cubic(seg(t, .35, .9))) if t >= .1 else 920; b = big(h, (160, 156), str(max(n, 100)), GOLD[1], scale=2); d = ImageDraw.Draw(h); text(d, (b[2] + 7, b[3] - 27), "초속", INK, FB11); text(d, (b[2] + 7, b[3] - 14), "m", INK, FB11)
    if t >= 1.4: chip(h, (124, 198 + pop(t, 1.4, 10)), "그런데 총은 뒤로?")
def ov_b(h, t):
    if t > 4.9: return
    card(h, t, B0, "작용 = 반작용", "미는 만큼 밀린다")
    if t > 3.6: tag(h, (206, 446), "총알은 앞으로"); tag(h, (30, 446), "총은 뒤로")
def ov_c(h, t):
    card(h, t, C0, "총 안을 잘라 보면", "가스가 양쪽을 민다")
    if t > 6.6: tag(h, (30, 446), "총을 뒤로"); tag(h, (212, 446), "총알을 앞으로")
def ov_d(h, t):
    if t < 11.2: y = pop(t, D0); d = sign(h, [50, 104 + y, 310, 188 + y], "5.56mm 총알 하나"); b = big(h, (170, 156 + y), "4", GOLD[1], scale=2); d = ImageDraw.Draw(h); text(d, (b[0] - 6, b[3] - 14), "약", INK, FB11, "ra"); text(d, (b[2] + 7, b[3] - 24), "g", INK, FB22)
    elif t < 14: y = pop(t, 11.2); d = sign(h, [50, 104 + y, 310, 188 + y], "K2 소총(탄창 없이)"); b = big(h, (140, 156 + y), "3", GOLD[1], scale=2); d = ImageDraw.Draw(h); text(d, (b[2] + 7, b[3] - 24), "kg 남짓", INK, FB22)
    elif t < E0 - .1: y = pop(t, 14.0); d = sign(h, [50, 104 + y, 310, 188 + y], "총이 총알보다 무거운 정도"); n = int(800 * ease2(seg(t, 14.0, 16.0))); b = big(h, (140, 156 + y), str(max(1, n)), GOLD[1], scale=2); d = ImageDraw.Draw(h); text(d, (b[2] + 7, b[3] - 24), "배 넘게", INK, FB22)
    A = anc(f"bal{bi(t):03d}")
    x, y = at(t, (A["panl"][0], A["panl"][1] + 14)); tag(h, (max(20, int(x) - 30), min(478, int(y) + 22)), "총알 1발" if t < 14 else "총알 800발+")
    if t >= 11.9: x, y = at(t, (A["panr"][0], A["panr"][1] + 14)); tag(h, (min(236, int(x) - 26), min(478, int(y) + 22)), "소총")
def ease2(u): return u * u * (3 - 2 * u)
def ov_e(h, t):
    y = pop(t, E0); d = sign(h, [50, 104 + y, 310, 188 + y], "총이 뒤로 밀리는 속도"); b = big(h, (180, 156 + y), "1", GOLD[1], scale=2); d = ImageDraw.Draw(h); text(d, (b[0] - 8, b[3] - 24), "초속 약", INK, FB22, "ra"); text(d, (b[2] + 7, b[3] - 24), "m", INK, FB22)
    if t > 18.0: chip(h, (88, 446), "총알만 계산 · 가스 빼고")
def ov_f(h, t): card(h, t, F0, "총구 끝에서 한 번 더", "가스도 총을 민다")
def ov_g(h, t):
    if t < 25.2: card(h, t, G0, "어깨에서 떨어지면", "총이 어깨를 때린다"); (t > 23.0) and tag(h, (30, 446), "틈")
    else: card(h, t, 25.2, "어깨에 꽉 붙이면", "총 + 몸 한 덩어리"); (t > 25.8) and tag(h, (30, 446), "꽉 밀착")
    A = anc(f"shd{(int(clamp((t - G0) * 12, 0, 33)) if t < 25.2 else 34 + int(clamp((t - 25.2) * 12, 0, 33))):03d}"); x, y = at(t, (A["butt"][0], A["butt"][1] + 40))
    if t > 23.0 and not 25.2 <= t < 25.8: leader(ImageDraw.Draw(h), [x, y, 60, 446], GOLD[1])
def ov_h(h, t):
    if t < I0: y = pop(t, H0); d = sign(h, [40, 104 + y, 320, 184 + y], "반동으로 밀리는 정도"); d = ImageDraw.Draw(h); a, b = int(168 * out_cubic(seg(t, 28.4, 29.0))), int(40 * out_back(seg(t, 29.3, 29.8)))
    else: card(h, t, I0, "다음 사격 때", "어깨에 꽉!"); return
    for yy, w, c, s in ((132 + y, a, (L.RED, (232, 112, 78)), "총만"), (156 + y, b, (GOLD[1], GOLD[2]), "총 + 몸")):
        text(d, (54, yy + 2), s, INK, FB11)
        if w > 3: d.rectangle([112, yy, 112 + w, yy + 14], fill=INK); d.rectangle([113, yy + 1, 111 + w, yy + 13], fill=c[0]); d.line([114, yy + 3, 109 + w, yy + 3], fill=c[1], width=2)

# ---------------- 타임라인 ----------------
CAPS = [(b["t"][0], b["t"][1], b["caption"], b["hl"]) for b in json.load(open(f"{px.ROOT}/mil/specs/MD130.json", encoding="utf-8"))["beats"]]
FIRE = [5 / 12, H0 + 5 / 12, H0 + 3 + 5 / 12]
SFX = [(q, "boom") for q in FIRE] + [(q + .02, "hit_crunch") for q in FIRE] + [(q + .75, "clank") for q in FIRE] + [(0.0, "whoosh_rise"), (1.4, "pop_low"), (B0, "whoosh_soft"), (B0 + .42, "hit_crunch"), (3.6, "blip"), (4.7, "whoosh_rise"), (C0, "clank"), (C0 + .38, "zap"), (6.6, "pop_8bit"), (7.4, "whoosh_soft"), (D0, "pop_low"), (8.9, "blip"), (10.0, "tick"), (11.2, "pop_low"), (11.95, "clank"), (12.0, "hit_crunch"), (13.2, "blip"), (14.0, "pop_low")] + \
      [(14.1 + i * .11, "tick") for i in range(18)] + [(16.1, "coin_get"), (E0, "pop_low"), (E0 + 5 / 12, "boom"), (17.6, "whoosh_soft"), (18.0, "blip"), (F0, "zap"), (F0 + .5, "whoosh_rise"), (21.2, "whoosh_soft"), (G0, "pop_low"), (23.0, "blip"), (23.15, "hit_crunch"), (24.4, "buzz_down"), (25.2, "pop_low"), (25.8, "clank"), (25.95, "whoosh_soft"), (27.0, "coin_get"), (28.45, "pop_low"), (29.3, "coin_get"), (30.2, "blip"), (I0, "pop_low"), (32.6, "clank")]
BOUNDS = [(B0 - .2, B0), (D0 - .3, D0), (E0 - .3, E0), (F0 - .2, F0), (G0 - .3, G0), (H0 - .3, H0)]
def frame(t):
    fn, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(fn(t), 22), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: g, ncx, ncy, nz, _ = scene_at(b + .001); out = px.dissolve(out, px.cam(px.limit(g(b + .001), 22), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, [(q, 3) for q in FIRE] + [(E0 + 5 / 12, 3), (23.15, 3), (11.95, 3)]); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD130", SFX, (), only=[float(x) for x in sys.argv[sys.argv.index("--preview") + 1:]] or [.45, 1.8, 4.2, 6.4, 7.6, 10, 12.6, 16.3, 17.8, 21, 23.3, 26.2, 29.9])
    else: px.render_video(frame, T, OUT, "MD130", SFX, (), bgm="lab"); print("done")
