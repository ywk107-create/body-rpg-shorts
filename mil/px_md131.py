"""MD131 폭발로 폭발을 막는다? 반응장갑 (원리 과학, 픽셀 v3 화풍 첫 편, 34초) → out/MD131/MD131.mp4 + contact.png
사용: python mil/px_md131.py [--preview]   (3D 층은 mil/assets_px_scene.py → out/px3: open·open0·openhit·frz0·frzrk·cut00~10·end)
흐름: 0초 노을 벌판, 로켓탄이 날아와 1.9초 명중·폭발 → 벽돌로 줌인 → 100→10cm 카운트다운 = 순간 멈춤 1 → 벽돌 속으로 줌인 = 단면(철판·폭약·철판)
→ 분사 줄기가 닿는 순간 = 멈춤 2 → 폭약이 터지며 철판이 벌어짐 = 멈춤 3 → 다시 흘러 줄기가 흩어짐 → 벽돌이 빠진 전차, 3겹 → 0겹, 파편 위험, 질문.
장면 시간 w(t)는 멈춤 구간에서 흐르지 않는다(먼지·연기·불길이 함께 선다). 글자는 모두 px.overlay 고정층."""
import json, math, os, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px, px_look as L
from px import W, H, INK, CREAM, GOLD, FB11, FB22, text, big, sign, tag, leader, brackets, chip, seg, in_out, out_cubic, in_cubic, out_back, step, clamp, overlay
from px_look import K, E, O, S, XS, YS, BT, put, title
FPS, T, OUT, D = 30, 34.0, "out/MD131", "out/px3"
HIT, B0, STOP, B1, C0, JET, BOOM, C1 = 1.9, 6.2, 8.0, 12.2, 12.2, 16.9, 18.4, 25.0
FREEZE = [(STOP, 10.6), (JET, BOOM), (20.2, 22.4)]
def w(t):
    """장면 시간: 멈춤 구간만큼 흐르지 않는다"""
    return t - sum(clamp(t - a, 0, b - a) for a, b in FREEZE)
def frozen(t): return any(a <= t < b for a, b in FREEZE)
anc = lru_cache(None)(lambda n: json.load(open(f"{D}/{n}_anchors.json")))

# ---------------- 고정 층(한 번만 계산) ----------------
@lru_cache(None)
def back(hz, drift=0, sun=None, r=(62, 27)):
    im = L.sky(hz, 3, drift=drift, sun=sun or (330, None)); im = L.ridge(im, hz, r[0], 5, (K[1], K[2], K[3])); return L.ridge(im, hz, r[1], 11, (K[0], K[1], K[2]), 40, 46)
@lru_cache(None)
def t3(n, hz=None, grime=.10): return L.toon3(D, n, hz=hz, grime=grime)
@lru_cache(None)
def split(n, hz, grime=.10):
    """(배경+땅 그림, 장비 RGBA) — 충격 때 장비만 흔들기 위해 나눔"""
    t, cls, _ = t3(n, hz, grime); a = np.array(t); im = back(hz).copy() if n != "end" else back(hz, 40).copy(); im.paste(t, (0, 0), t); a[cls == "soil", 3] = 0; a[YS > 432, 3] = 0; return im, Image.fromarray(a)
@lru_cache(None)
def cutout(n, want, hz=None):
    t, cls, _ = t3(n, hz); a = np.array(t); a[~want(cls)] = 0; b = a[..., 3] > 0; sil = np.zeros_like(b)
    for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)): sil |= np.roll(b, sh, (0, 1))
    sil &= ~b; a[sil, :3] = INK; a[sil, 3] = 255; return Image.fromarray(a)
def over(im, spr, dx=0, dy=0): im.paste(spr, (int(round(dx)), int(round(dy))), spr); return im

# ---------------- A) 벌판: 날아와 명중 (0~6.2초) ----------------
HZ_A = anc("open")["hz"][1] + 1; RKA = anc("open")["rk"]; BRA = (150, 318)
bags = lambda: cutout("open", lambda c: (c == "bag") & (YS > 440))
def rkt_a():
    x, y = RKA; return cutout("open", lambda c: (YS <= y + 12) & (XS >= x - 6), HZ_A)
RKA_T = lru_cache(None)(rkt_a); BAGS = lru_cache(None)(bags)
def scene_a(t):
    ts = step(t, 15); a = ts - HIT; hit = a >= 0; base, veh = split("openhit" if hit else "open0", HZ_A); im = base.copy()
    if 0 <= a < .5:                                                                                     # 전차가 왼쪽으로 밀렸다 돌아옴(현가 눌림)
        k = (3, 4, 3, 1, -1, -1, 0, 0)[min(7, int(a * 15))]; over(im, veh, -k, max(0, k - 2))
    im = L.dust(im, t, 26, 5, 380, 600)
    if not hit:                                                                                         # 로켓: 포탑 옆 벽돌로 곧게
        u = .34 + .66 * seg(t, 0, HIT) ** 1.7; sx, sy = 372, 178; x = sx + (BRA[0] - sx) * u; y = sy + (BRA[1] - sy) * u; dx, dy = x - RKA[0], y - RKA[1]; vx, vy = (sx - BRA[0]), (sy - BRA[1]); n = math.hypot(vx, vy); vx, vy = vx / n, vy / n
        im = L.smoke(im, [(x + vx * (84 + i * 13), y + vy * (84 + i * 13) - i * .8, 5 + i * 1.15) for i in range(16)], 6, (K[1], K[2], K[3], K[4]), .92, 9, t=ts)
        im = L.fire(im, [(x + vx * 86, y + vy * 86, 13 + 3 * math.sin(ts * 40), 5, math.degrees(math.atan2(vy, vx)))], 2, 6, t=ts); im = over(im, RKA_T(), dx, dy)
    else:
        x, y = BRA; g = out_cubic(seg(a, 0, .45)); fall = seg(a, .5, 1.6); p = w(ts)
        im = L.smoke(im, [(x + 4 - i * 9 * min(1, a) - i * i * .5, y - 8 - i * 17 * min(1.0, a / 1.2) - a * 3, (15 + i * 3.6) * g) for i in range(9)], 8, (K[0], K[1], K[2], K[3]), 1 - .18 * seg(a, 2, 4.3), 14, t=ts)
        if a < 1.8:
            q = 1 + .12 * math.sin(ts * 23); im = L.fire(im, [(x + 2, y - 4, 50 * g * q, 42 * g, -20), (x + 34 * g, y - 26 * g, 30 * g, 20 * g, -40), (x - 28 * g, y - 14 * g, 26 * g, 18 * g, 25)], 3, 15, t=ts, heat=1 - fall)
            im = L.light_splash(im, YS > HZ_A + 16, x + 10, HZ_A + 58, 120, K[4], K[5], .55 * (1 - seg(a, 0, .9)))
        im = L.debris(im, a, 34, x, y, 4, (50, 210)); im = L.debris(im, a, 16, x + 20, y + 74, 9, (30, 90), (-160, -20), life=.9, cols=(E[1], E[2], K[3]))
        if a < .07: px.star(ImageDraw.Draw(im), x + 6, y, 58)
        elif a < .14: px.star(ImageDraw.Draw(im), x + 6, y, 34)
    pan = 10 * in_out(seg(t, 0, B0)); bob = (6, -4, 3, -1)[int(a * 15)] if 0 <= a < 4 / 15 else 0
    return over(im, BAGS(), -pan, bob)                                                                  # 전경은 더 빨리 흐름(깊이)

# ---------------- B) 100cm → 10cm (6.2~12.2초) ----------------
HZ_B = anc("freeze")["hz"][1]; TIP = anc("freeze")["tip"]; TAIL = anc("freeze")["tail"]; BRB = anc("freeze")["brick"]
def cm(t): return 10 + 90 * (1 - seg(t, B0 + .15, STOP)) ** 1.5
RKB = lru_cache(None)(lambda: cutout("frzrk", lambda c: YS >= 0))
def scene_b(t):
    f = w(t); near = 1 - (cm(t) - 10) / 90; base, _ = split("frz0", HZ_B, .05); im = base.copy(); off = (cm(t) - 10) / 100 * 167
    vx, vy = TAIL[0] - TIP[0], TAIL[1] - TIP[1]; n = math.hypot(vx, vy); dx, dy = vx / n * off, vy / n * off; x, y = TIP[0] + dx, TIP[1] + dy
    _, cls, _ = t3("frz0", HZ_B, .05); im = L.light_splash(im, (cls != "soil") & (cls != "white") & (YS > 240), TIP[0] - 2, TIP[1], 36, K[4], K[5], .66 * near)
    im = L.streaks(im, x + 60, y - 6, -6, 9, 18, 40, 250, 4 + int(step(f, 15) * 15), (K[4], K[5], CREAM[1])); im = over(im, RKB(), dx, dy)
    im = L.dust(im, f * 3, 40, 12, 250, 470, -30, (E[2], K[4], K[5], S[1]))
    if t >= STOP: brackets(ImageDraw.Draw(im), [TIP[0] - 26, TIP[1] - 24, TIP[0] + 26, TIP[1] + 24], GOLD[1], int(3 + 6 * out_back(seg(t, STOP, STOP + .3))), int(12 * (1 - out_cubic(seg(t, STOP, STOP + .3)))))
    return im

# ---------------- C) 벽돌 단면 (12.2~25초) ----------------
AC = anc("cut05"); EX = AC["ex"]; U = (0, .12, .3, .55, .8, 1.0, 1.25, 1.6, 2.1, 2.8, 3.6)
@lru_cache(None)
def cut_back():
    hz = 430; im = back(hz, 0, (330, 400), (58, 25)).copy(); gz = np.clip(YS - hz, 3, None); im = put(im, L.steps(np.clip(L.fbm((XS - 180) / gz * 9 + 40, 900 / gz, 12) * 1.1 - .05, 0, 1), E, .6), YS >= hz)
    t, cls, _ = t3("cut05", None, .06); ob = np.asarray(t)[..., 3] > 0; wall = ob & np.isin(cls, ("sec", "secb", "t0", "brick")) & (XS < 260); left = np.where(wall.any(1), wall.argmax(1), 999); yy = np.arange(H); ok = left < 900
    p = np.polyfit(yy[ok][20:-60], left[ok][20:-60], 1); inside = XS < np.polyval(p, yy)[:, None] + 1; room = Image.new("RGB", (W, H), K[0]); d = ImageDraw.Draw(room)
    for y in range(0, H, 46):
        for x in range(-20, 200, 58): px.panel(d, [x, y, x + 57, y + 45], (INK, K[0], K[1])); d.point((x + 5, y + 5), fill=K[2])
    for x, q in ((14, 9), (30, 6), (44, 4)):
        d.rectangle([x, 0, x + q, H], fill=K[1], outline=INK); d.line([x + q - 2, 0, x + q - 2, H], fill=K[3]); d.line([x + 1, 0, x + 1, H], fill=K[0])
        for y in range(30 + x, H, 92): d.rectangle([x - 2, y, x + q + 2, y + 8], fill=K[2], outline=INK)
    px.panel(d, [6, 330, 74, 400], (K[0], K[1], K[2]), bevel=2); d.ellipse([14, 340, 38, 364], fill=O[0], outline=INK); d.arc([17, 343, 35, 361], 200, 330, fill=O[2]); d.line([26, 352, 33, 346], fill=CREAM[2])
    for i in range(3): d.rectangle([46, 342 + i * 16, 64, 350 + i * 16], fill=(GOLD[1], O[1], L.RED)[i], outline=INK)
    return put(im, np.asarray(room), inside)
@lru_cache(None)
def cut_layer(i):
    """단계 i의 단면 + 금속 결 → (RGBA, 단면 마스크들)"""
    t, cls, _ = t3(f"cut{i:02d}", None, .06); a = np.array(t); ob = a[..., 3] > 0; im = Image.fromarray(a[..., :3]); im = L.hatch(im, ob & (cls == "sec"), S[1], 1, 6); im = L.hatch(im, ob & (cls == "secb"), E[1], -1, 5, 6)
    im = L.hatch(im, ob & (cls == "expl"), K[3], 1, 4, 9); a[..., :3] = np.asarray(im); return Image.fromarray(a), ob, cls
def bar(d, p, q, wd):
    for k, col in ((wd + 2, INK), (wd, K[4]), (wd - 3, K[5]), (wd - 5, CREAM[2])):
        if k > 0: d.line([*p, *q], fill=col, width=k)
def scene_c(t):
    f = w(t); ts = step(f, 12); j0 = w(JET); b0 = w(BOOM); a = ts - b0; f3 = w(20.2) - b0                  # f3: 멈춤 3까지 흐른 시간(=u 1)
    u = 0 if t < BOOM else (1.0 * out_cubic(clamp((f - b0 + .04) / f3)) if f - b0 <= f3 else 1 + (f - b0 - f3) * 1.25); i = 0 if t < BOOM else max(1, int(np.argmin([abs(u - q) for q in U]))) 
    lay, ob, cls = cut_layer(i); A = anc(f"cut{i:02d}"); im = cut_back().copy(); fade = seg(f, b0 + f3 + .5, b0 + f3 + 2.3)
    if t >= BOOM:
        g = min(1, .25 + u); im = L.smoke(im, [(EX[0] + 60 * g + q * 17 * g, EX[1] - 70 * g - q * 26 * g - 8 * max(0, u - 1), 26 * g + q * 6 * g + 5 * max(0, u - 1)) for q in range(5)] + [(EX[0] + 90 * g, EX[1] + 70 * g, 34 * g), (330, 400, 40 * g)], 5, (K[0], K[1], K[2], K[3]), .95, t=f)
        k = 1 + .10 * math.sin(ts * 21); im = L.fire(im, [(EX[0] + 6, EX[1], 34 * g, 92 * g, -14), (EX[0] + 26 * g, EX[1] - 8, 46 * g * k, 60 * g, -14), (EX[0] + 62 * g, EX[1] - 62 * g, 40 * g, 24 * g, -40), (EX[0] + 70 * g, EX[1] + 34 * g, 44 * g, 22 * g, 30)], 3, 17, t=f, heat=1 - fade)
    im.paste(lay, (0, 0), lay)
    if t >= BOOM:
        hot = 1 - fade; m = ob & (cls != "burnt"); im = L.light_splash(im, m & (XS < EX[0] - 4), EX[0] - 6, EX[1], 74, K[4], K[5], .7 * hot); im = L.light_splash(im, m & (XS >= EX[0] - 4), EX[0] + 16, EX[1], 92, K[4], K[5], .6 * hot)
        im = L.fire(im, [(EX[0] - 2, EX[1], 15, 70 * min(1, .4 + u), -14)], 9, 11, t=f, heat=1 - fade)
    d = ImageDraw.Draw(im); jet = seg(f, j0 - .35, j0)
    if jet > 0 and fade < .8:                                                                            # 분사 줄기: 오른쪽에서 곧게 → 벌어진 철판을 지나며 물결치고 토막남
        x0, y0 = W + 4, AC["hit"][1] - 34; x1, y1 = (A["hit"] if t >= BOOM else AC["face"]); x1 = min(x1, W + 4); y1 = y1 if x1 < W else y0; ex, ey = x0 + (x1 - x0) * jet, y0 + (y1 - y0) * jet; th = int(round(9 * (1 - seg(fade, .1, .8)))) 
        if x1 < W and th > 2: bar(d, (x0, y0), (ex, ey), th)
        if t >= BOOM:
            br = min(1, u); X1, Y1 = min(x1, 262), AC["hit"][1] if x1 > 262 else y1; ux, uy = AC["jet1"][0] - X1, AC["jet1"][1] - Y1
            for q in range(7):
                s_ = (q + .5) / 7; X = X1 + ux * s_ + max(0, u - 1) * 10 * math.sin(q * 2.7); Y = Y1 + uy * s_ + math.sin(q * 2.1 + (ts * 5 if u > 1 else 0)) * (3 + q * 2.6) * br * max(1, u * .9); r = (5 - q * .45) * (1 - fade); an = math.atan2(uy, ux) + math.sin(q * 1.7) * .7 * br
                for g_, col in ((r + 2, INK), (r + 1, K[4]), (r - 1, CREAM[2])):
                    if r > 1: d.line([X - math.cos(an) * g_ * 1.6, Y - math.sin(an) * g_ * 1.6, X + math.cos(an) * g_ * 1.6, Y + math.sin(an) * g_ * 1.6], fill=col, width=max(1, int(g_)))
        elif jet >= 1: im = L.streaks(im, *AC["face"], -10, 70, 26, 4, 30, 3); px.star(ImageDraw.Draw(im), AC["face"][0] + 3, AC["face"][1], 15)
    if t >= BOOM:
        im = L.streaks(im, EX[0], EX[1], -10, 75, int(34 * (1 - fade)), 40 + 26 * u, 90 + 60 * u, 7)
        if 0 <= t - BOOM < .07: px.star(ImageDraw.Draw(im), EX[0] + 10, EX[1], 72)
        elif t - BOOM < .14: px.star(ImageDraw.Draw(im), EX[0] + 10, EX[1], 44)
    return L.dust(im, f * 2, 22, 21, 180, 470, -20, (K[4], K[5], S[1]))

# ---------------- D) 비어 버린 자리 (25~34초) ----------------
HZ_D = anc("end")["hz"][1] + 1; HOLE = anc("end")["hole"]
@lru_cache(None)
def end_base():
    x, y = HOLE; im, _ = split("end", HZ_D); t, cls, _ = t3("end", HZ_D); tank = (np.asarray(t)[..., 3] > 0) & (cls != "soil"); q = 1.15 - np.hypot((XS - x) / 1.4, YS - y - 2) / (30 * (.6 + L.fbm(XS / 9, YS / 9, 3) * .8))
    im = put(im, INK, tank & (q * .9 > BT)); return put(im, K[1], tank & (cls != "burnt") & (q > .55) & (L.fbm(XS / 4, YS / 4, 8) > .55))
RING = (150, 398, 142, 58)
def scene_d(t):
    x, y = HOLE; ts = step(t, 15); im = end_base().copy()
    if 29.6 <= t < 31.6:                                                                                # 파편 위험 구역: 땅 위 빨간 점선 타원(전차 앞쪽 반)
        r = out_back(seg(t, 29.6, 30.1)); d = ImageDraw.Draw(im); cx, cy, rx, ry = RING
        for k in range(0, 60):
            an = math.radians(k * 6 + int(ts * 15) % 6); X, Y = cx + math.cos(an) * rx * r, cy + math.sin(an) * ry * r
            if (k // 2) % 2 == 0 and Y > 402: d.rectangle([X - 4, Y - 2, X + 4, Y + 2], fill=INK); d.rectangle([X - 3, Y - 1, X + 3, Y + 1], fill=L.RED)
        im = L.debris(im, (ts - 29.7) % 1.0, 14, x + 10, y, 30 + int(ts - 29.7), (40, 150), life=1.0)
    im = L.smoke(im, [(x + 1 - q * 5 - q * q * .55 + 3 * math.sin(ts * .9 + q * .7), y - 4 - q * 15, 9 + q * 3.4) for q in range(10)], 8, (K[0], K[1], K[2], K[3]), .95 - .25 * seg(t, 25, 34), 13, t=ts)
    d = ImageDraw.Draw(im)
    for q in range(6):                                                                                   # 잔불·불티
        if int(ts * 15 + q * 3) % 5 < 3: d.point((x + (-6, 7, 3, -10, 1, 10)[q], y + (8, 3, 14, -3, 5, 10)[q]), fill=(K[4], GOLD[1])[q % 2])
        p = (ts * .5 + q / 6) % 1; d.point((x - 10 + q * 4 - p * 26, y - p * 90), fill=(K[4], K[5])[q % 2])
    if t >= 31.9:                                                                                       # 같은 자리로 또 한 발 → 첫 장면으로 이어짐(반복 재생)
        u = seg(t, 31.9, 34.6) ** .8; vx, vy = .85, -.527; X, Y = x + vx * (300 - 215 * u), y + vy * (300 - 215 * u)
        im = L.smoke(im, [(X + vx * (84 + i * 13), Y + vy * (84 + i * 13), 5 + i * 1.15) for i in range(14)], 6, (K[1], K[2], K[3], K[4]), .92, 9, t=ts); im = L.fire(im, [(X + vx * 86, Y + vy * 86, 13, 5, -32)], 2, 6, t=ts); im = over(im, RKA_T(), X - RKA[0], Y - RKA[1])
    return L.dust(im, t, 26, 5, 380, 600)

# ---------------- 카메라 ----------------
def scene_at(t):
    if t < B0: u = in_cubic(seg(t, 5.3, B0)); return scene_a, 180 + (BRA[0] - 180) * u, 320 + (BRA[1] - 320) * u, 1.0 + .05 * in_out(seg(t, 0, 5.3)) + 2.6 * u, ov_a
    if t < B1: u = in_cubic(seg(t, 11.3, B1)); z = 1.35 - .35 * out_cubic(seg(t, B0, B0 + .7)) + .10 * in_out(seg(t, STOP, 10.6)); return scene_b, 180 + (BRB[0] + 14 - 180) * u, 320 + (BRB[1] - 320) * u, z + 3.6 * u, ov_b
    if t < C1: z = 1.6 - .6 * out_cubic(seg(t, C0, C0 + .8)); return scene_c, 190, 330, z, ov_c
    return scene_d, 165, 320, 1.12 - .12 * out_cubic(seg(t, C1, C1 + 1.2)) + .07 * in_out(seg(t, 31.4, T)), ov_d
def scr(cx, cy, z, x, y):
    """장면 좌표 → 화면 좌표(지시선용)"""
    x0, y0 = clamp(cx - W / z / 2, 0, W - W / z), clamp(cy - H / z / 2, 0, H - H / z); return (x - x0) * z, (y - y0) * z
def at(t, p): _, cx, cy, z, _ = scene_at(t); return scr(cx, cy, max(1, z), *p)

# ---------------- 글자(고정층) ----------------
def pop(t, t0, d=.35, h=26): return int(round(-h * (1 - out_back(seg(t, t0, t0 + d)))))
def ov_a(h, t):
    if t < 4.6:
        y = min(0, int(-2 * seg(t, HIT, HIT + .05) * (1 - seg(t, HIT + .05, HIT + .2)))) + 2; d = sign(h, [34, 104 + y, 326, 202 + y], None); text(d, (190, 116 + y), "폭발로 폭발을 막는다?", INK, FB22, "mt")
        b = big(h, (128, 170 + y), str(min(3, 1 + int(t / .22))), GOLD[1], scale=2); text(ImageDraw.Draw(h), (b[2] + 10, 160 + y), "겹짜리 벽돌", INK, FB22)
def ov_b(h, t):
    if t >= 11.5: return
    if STOP <= t < 10.6: chip(h, (18, 106), "순간 멈춤 1 / 3")
    title(h, 180, 130, "벽돌까지 남은 거리", CREAM[1], 1); v = int(round(cm(t))); r = title(h, 160, 160, str(v), GOLD[1], 4, w=3); title(h, min(r[2] + 34, 318), r[3] - 34, "cm", CREAM[2], 2)
    if STOP + .5 <= t < 10.9:
        bx, by = at(t, (BRB[0] - 30, BRB[1] + 6)); leader(ImageDraw.Draw(h), [bx, by, bx - 14, by - 58], GOLD[1]); tag(h, (max(18, int(bx) - 40), int(by) - 76), "반응장갑")
LAY = ((13.0, "b1", "철판", 198), (13.8, "b2", "폭약", 217), (14.6, "b3", "철판", 236))
def ov_c(h, t):
    for k, (a, b) in enumerate(FREEZE[1:]):
        if a <= t < b: chip(h, (338, 106), f"순간 멈춤 {k + 2} / 3", anchor="r")
    n = sum(t >= q for q, *_ in LAY)
    if n and t < 22.4:
        s = max(q for q, *_ in LAY if t >= q); y = pop(t, s, .25, 8) if t < s + .25 else 0; r = title(h, 266, 128 + y, str(n), GOLD[1], 3, w=3); title(h, r[2] + 28, 159, "겹", CREAM[2], 2)
        for k, (q, a, s_, yy) in enumerate(LAY):
            if t >= q: p = at(t, (AC[a][0], AC[a][1] + 4 - k * 3)); leader(ImageDraw.Draw(h), [*p, 222, yy + 8, 252, yy + 8], GOLD[1]); tag(h, (252, yy), s_)
    if JET <= t < BOOM: tag(h, (222, 352), "분사 줄기"); leader(ImageDraw.Draw(h), [250, 350, 262, 318], GOLD[1])
    if 22.6 <= t < C1: p = at(t, (AC["main"][0] - 4, AC["main"][1])); leader(ImageDraw.Draw(h), [*p, 206, 452, 226, 452], GOLD[1]); tag(h, (226, 444), "주장갑")
def ov_d(h, t):
    y = pop(t, C1 + .2) if t < C1 + .6 else 0; y = max(y, -18) + 2
    if t < C1 + .2: return
    d = sign(h, [40, 104 + max(y, 0), 320, 202 + max(y, 0)], "벽돌이 터진 자리"); y = max(y, 0); b = big(h, (112, 166 + y), "3", E[2], scale=2); d = ImageDraw.Draw(h); text(d, (b[2] + 7, 168 + y), "겹", INK, FB22)
    if t >= 25.9: k = int(20 * out_cubic(seg(t, 25.9, 26.2))); d.rectangle([168, 164 + y, 168 + k, 168 + y], fill=INK); d.polygon([(168 + k, 158 + y), (178 + k, 166 + y), (168 + k, 174 + y)], fill=INK)
    if t >= 26.2: b = big(h, (232, 166 + y), str(max(0, 3 - int((t - 26.2) / .18))), GOLD[1], scale=2); text(d, (b[2] + 7, 168 + y), "겹", INK, FB22)
    if 27.0 <= t < 29.6: p = at(t, (HOLE[0] + 8, HOLE[1] + 4)); leader(d, [*p, 214, 244], GOLD[1]); tag(h, (214, 236), "비어 버린 자리")
    if 30.0 <= t < 31.6: tag(h, (186, 462), "파편 위험")

# ---------------- 타임라인 ----------------
CAPS = [(b["t"][0], b["t"][1], b["caption"], b["hl"]) for b in json.load(open(f"{px.ROOT}/mil/specs/MD131.json", encoding="utf-8"))["beats"]]
SHAKES = [(HIT, 3), (STOP, 2), (BOOM, 3)]
SFX = [(0.0, "whoosh_rise"), (HIT, "boom"), (HIT + .02, "hit_crunch"), (2.5, "clank"), (4.6, "radar_ping"), (5.3, "whoosh_rise"), (B0, "whoosh_soft")] + [(6.4 + i * .16, "tick") for i in range(10)] + \
      [(10.6, "pop_low"), (11.3, "whoosh_rise"), (B1, "clank")] + [(q, "clank") for q, *_ in LAY] + [(15.4, "blip"), (JET - .4, "zap"), (BOOM, "boom"), (BOOM + .02, "hit_crunch"), (18.9, "clank"),
      (22.4, "boom"), (22.7, "blip"), (23.4, "buzz_down"), (C1, "whoosh_soft"), (C1 + .3, "pop_low"), (26.2, "tick"), (26.38, "tick"), (26.56, "tick"), (26.74, "buzz_down"), (27.0, "blip"), (29.7, "hit_crunch"), (30.7, "clank"), (31.6, "lock_beep"), (31.9, "whoosh_rise")]
SILENT = [(HIT - .2, HIT)]                                                                              # 단면 폭발(18.4)은 멈춤 2의 무음이 곧 직전 무음
BOUNDS = [(6.05, B0), (12.05, B1), (24.7, C1)]
def frame(t):
    fn, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(fn(t), 18), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: g, ncx, ncy, nz, _ = scene_at(b + .001); out = px.dissolve(out, px.cam(px.limit(g(b + .001), 18), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD131", SFX, SILENT, only=[float(x) for x in sys.argv[sys.argv.index("--preview") + 1:]] or [.3, 1.5, 2.0, 2.4, 3.8, 7.0, 9.6, 11.9, 14.8, 17.6, 18.6, 21.0, 23.4, 26.0, 28.4, 30.6])
    else: px.render_video(frame, T, OUT, "MD131", SFX, SILENT, bgm="battle2", freeze=FREEZE); print("done")
