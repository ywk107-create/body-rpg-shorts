"""MD118 낙하산은 어떻게 속도를 줄일까 (원리 과학, 픽셀 v3, 34초) → out/MD118/MD118.mp4 + contact.png
사용: python mil/px_md118.py [--preview 초 초 …]   (3D 층은 mil/assets_px_chute.py → out/px3_md118)
흐름: 노을 구름바다 위 엎드려 떨어지는 강하병 → 몸 옆에서 본 공기 흐름(빠를수록 배 밑이 눌려 밝아짐, 무게 = 저항이면 종단속도)
→ 천이 풀려 뻗고 꼭대기부터 부푸는 낙하산(68장 슬로 모션) → 하늘 가득 군 강하 낙하산, 더 넓은 덮개 → 다시 떨어지는 사람 + 속도 대비(첫 장면으로 이어짐)
사실·출처는 mil/specs/MD118.json. 사람·낙하산은 특정 장비가 아닌 개략 그림. 글자는 모두 px.overlay 고정층."""
import json, math, os, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px, px_ppl as PP
from px import W, H, INK, CREAM, GOLD, FB11, FB22, text, big, sign, tag, leader, chip, seg, in_out, out_cubic, in_cubic, out_back, step, clamp, overlay
L = PP.setup(); K, E, O, S, XS, YS, BT, title = L.K, L.E, L.O, L.S, L.XS, L.YS, L.BT, L.title
px.SAFE = True
FPS, T, OUT, D = 30, 34.0, "out/MD118", "out/px3_md118"
B0, C0, D0, D1, E0 = 5.2, 16.4, 22.0, 25.0, 31.0
anc = lru_cache(None)(lambda n: json.load(open(f"{D}/{n}_anchors.json")))
def over(im, s, dx=0, dy=0): im.paste(s, (int(round(dx)), int(round(dy))), s); return im
sky = lru_cache(None)(lambda hz, drift, sun=330: L.sky(hz, 3, drift=drift, sun=(sun, None)))
def wisps(im, t, spd, seed, n, cols, r=(12, 26), dens=.8, side=False):
    """아래에서 위로 스쳐 지나가는 구름 조각(떨어지는 느낌)"""
    rn = np.random.RandomState(seed)
    for k in range(n):
        x, y0, q, v = rn.uniform(-20, W + 20), rn.uniform(0, 1), rn.uniform(*r), rn.uniform(.8, 1.3); y = H + 90 - ((y0 * 900 + spd * v) % 900)
        if side: x = x * .22 - 30 if k % 2 else W + 30 - x * .22
        im = L.smoke(im, [(x + j * q * .8 - q, y + (j % 2) * q * .35, q * (1 - .18 * abs(j - 1))) for j in range(3)], seed + k, cols, dens, 11, t=t * .4)
    return im
def rush(im, off, n, seed, ln, cols=(K[4], S[1], CREAM[1])):
    d = ImageDraw.Draw(im); rn = np.random.RandomState(seed)
    for k in range(n):
        x = rn.randint(0, W); v = rn.uniform(.8, 1.5); y = H + 60 - (rn.uniform(0, 760) + off * v) % 760; d.line([x, y, x, y + ln * v], fill=cols[k % 3])
    return im

# ---------------- A) 자유낙하 (0~5.2초, 31~34초) ----------------
def scene_a(t):
    im = sky(330, int(t * 5)).copy(); im = L.cloudsea(im, 330, t * 26, 20, True, 5 * math.sin(t * .9)); im = wisps(im, t, t * 420, 3, 4, (K[1], K[2], K[3], K[4]), (9, 17), .75); im = rush(im, t * 1000, 20, 4, 24)
    i = int(t * 12) % 16; im = over(im, PP.seq(D, "dive", i), 4 + 5 * math.sin(t * 1.1), 72 + 6 * math.sin(t * 1.7))
    im = wisps(im, t, t * 900, 8, 4, (K[0], K[1], K[2], K[3]), (22, 38), .9, True); return rush(im, t * 1500, 8, 9, 40)

# ---------------- B) 공기 흐름 (5.2~16.4초) ----------------
CX, CY, AX, AY, DY = 176, 300, 158, 46, 110
def vfun(t): return .22 + .78 * (1 - (1 - seg(t, B0 + .2, 12.6)) ** 2.0)
@lru_cache(None)
def paths(n=54):
    """몸(타원)을 돌아가는 공기 길: 아래에서 올라와 배 밑에서 느려지고 양옆으로 빠져나간다"""
    out = []
    for j in range(n):
        x, y = -70 + (W + 140) * (j + .5) / n, H + 20.; p = []
        for _ in range(420):
            X, Y = (x - CX) / AX, (y - CY) / AY; r2 = max(1.02, X * X + Y * Y); q = r2 * r2; vx, vy = -(-2 * X * Y / q) * -1, -(1 - (Y * Y - X * X) / q); p.append((x, y)); x += vx * 2.2 * (AX / AY) ** .5 * -1; y += vy * 2.2
            if y < -20: break
        out.append(p)
    return out
def scene_b(t):
    v = vfun(t); im = sky(470, 60 + int(t * 3)).copy(); im = L.cloudsea(im, 474, t * 14 + 200, 27, True); im = wisps(im, t, t * 500 * v, 5, 3, (K[1], K[2], K[2], K[3]), (10, 18), .6)
    lay = PP.seq(D, "dside", int(t * 12) % 16); a = np.asarray(lay)[..., 3] > 0; body = np.roll(a, DY, 0); low = np.where(body.any(0), H - 1 - body[::-1].argmax(0), 0)
    ok = low > 0; base = np.where(ok, low, CY + 10).astype(np.float32); base = np.convolve(np.pad(base, 12, "edge"), np.ones(25) / 25, "valid"); dx = np.abs(XS - CX) / AX; g = YS - base[None]; n = L.flow(0, 26, 26, 31); rise = (t * 90 * v) % 512
    press = np.where(g > -6, np.exp(-np.maximum(g, 0) / (26 + 40 * v)) * np.clip(1.15 - dx ** 2, 0, 1), 0) * v * v * (1.05 + (L.fbm(XS / 16, (YS + rise) / 24, 6, 3) - .5) * 1.3); im = L.put(im, L.steps(np.clip(press, 0, 1), (K[2], K[3], K[4], K[5], CREAM[2]), .6), press > .10 + BT * .30)
    d = ImageDraw.Draw(im)
    for j, p in enumerate(paths()):
        for q in range(3):
            m = len(p); u = (t * (60 + 250 * v) + q * m / 3 + j * 37) % m; i = int(u); x, y = p[i]; tail = p[max(0, i - 4 - int(13 * v))]; near = np.clip(press[int(clamp(y, 0, H - 1)), int(clamp(x, 0, W - 1))], 0, 1); c = (S[1], CREAM[1], CREAM[2])[min(2, int(near * 3 + v * 1.2))]
            d.line([*tail, x, y], fill=(K[2], S[1], K[4])[min(2, int(v * 1.6 + near * 2))]); d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=c); d.point((x + 1, y + 2), fill=INK)
    im = L.smoke(im, [(70 + k * 38 + 6 * math.sin(t * 3 + k), CY - 54 - (k % 3) * 15 - (t * 60 * v + k * 13) % 34, 9 + 5 * v) for k in range(6)], 12, (K[0], K[1], K[2], K[3]), .55 * v, 9, t=t)   # 등 뒤 소용돌이
    im = over(im, lay, 0, DY + 2 * math.sin(t * 9) * v)
    if t >= 6.0: arrow(im, 104, CY + 34, 112, 1, ((92, 24, 22), L.RED, (232, 112, 78)))
    dr = v * v * (1.0 + .03 * math.sin(t * 14))
    if t >= 6.4: arrow(im, 220, CY + 146 + 0 * dr, max(14, 112 * dr), -1, (GOLD[0], GOLD[1], GOLD[2]))
    return L.dust(im, t, 24, 7, 340, 620, -14, (K[4], S[1], K[5]))
def arrow(im, x, y, ln, s, c, w=9):
    """입체 화살표(3단 명암 + 외곽선): (x, y)에서 시작, s=1 아래 / -1 위"""
    d = ImageDraw.Draw(im); y1 = y + s * ln; hh = 17; b = y1 - s * hh
    d.polygon([(x - w - 1, y), (x + w + 1, y), (x + w + 1, b), (x + w + 10, b), (x, y1 + s * 3), (x - w - 10, b), (x - w - 1, b)], fill=INK); d.rectangle([x - w + 1, min(y, b) + 1, x + w - 1, max(y, b) - 1], fill=c[1]) if abs(b - y) > 3 else None
    if abs(b - y) > 3: d.rectangle([x + w - 5, min(y, b) + 1, x + w - 1, max(y, b) - 1], fill=c[2]); d.rectangle([x - w + 1, min(y, b) + 1, x - w + 4, max(y, b) - 1], fill=c[0])
    d.polygon([(x + w + 7, b + s), (x, y1), (x - w - 7, b + s)], fill=c[1]); d.polygon([(x + w + 7, b + s), (x, y1), (x + 2, b + s)], fill=c[2]); d.polygon([(x - w - 7, b + s), (x, y1), (x - w + 1, b + s)], fill=c[0])

# ---------------- C) 펴지는 낙하산 (16.4~22초) ----------------
def fi(t): return int(clamp((t - C0) * 12, 0, 67))
def speed(t): return int(round(200 - 178 * in_out(seg(t, 18.3, 20.7))))
@lru_cache(None)
def fallen():                                                                     # 누적 낙하 거리(빠르다가 느려짐)
    o, a = [], 0.
    for i in range(0, 200): o.append(a); a += speed(C0 + i / 30) / 200 / 30
    return o
def scene_c(t):
    s = fallen()[int(clamp((t - C0) * 30, 0, 199))]; im = sky(372, 30 + int(t * 4)).copy(); im = L.cloudsea(im, 372, t * 18, 23, True, 4 * math.sin(t)); im = wisps(im, t, s * 760 + t * 20, 3, 4, (K[1], K[2], K[3], K[4]), (9, 17), .75); im = rush(im, s * 1700, int(4 + 20 * speed(t) / 200), 4, 6 + 26 * speed(t) / 200)
    im = over(im, PP.seq(D, "open", fi(t)), 0, 30 + 2 * math.sin(t * 2.2)); return wisps(im, t, s * 1100 + t * 30, 8, 3, (K[0], K[1], K[2], K[3]), (22, 36), .9, True)

# ---------------- D) 하늘 가득 (22~31초) ----------------
FARS = [(40, 150, 1, 0), (300, 128, .5, 3), (246, 232, .5, 7), (18, 262, .5, 5), (118, 116, .5, 9), (318, 236, 1, 2), (82, 316, .5, 1), (206, 330, .5, 4), (286, 330, .5, 8), (150, 262, .5, 6)]
@lru_cache(None)
def farspr(i, s):
    a = PP.seq(D, "far", i); a = a.crop((120, 240, 240, 400)); return a if s == 1 else a.resize((60, 80), Image.NEAREST)
@lru_cache(None)
def dz_back(n, hz, drift): im = L.sky(hz, 3, drift=drift, sun=(322, None)); im = L.ridge(im, hz, 46, 5, (K[1], K[2], K[3])); return L.ridge(im, hz, 22, 11, (K[0], K[1], K[2]), 40, 40)
def scene_d(t):
    second = t >= D1; n = "field2" if second else "field"; u = seg(t, D0, D1) if not second else seg(t, D1, E0); hz = 352 if not second else 366
    im = dz_back(n, hz, int(t * 3)).copy(); f = PP.land(D, n); h0 = anc(n)["hz"][1]; im = over(im, f, 0, hz - h0)
    for k, (x, y, s, ph) in enumerate(FARS):
        if second and k in (0, 5): continue
        yy = y + (t - D0) * (9 if s == 1 else 5) - (30 if second else 0); im = over(im, farspr((int(t * 12) + ph) % 12, s), x - 60 * s + 3 * math.sin(t * .7 + ph), yy - 80 * s)
    i = int(t * 12) % 24 if not second else int(t * 8) % 24
    im = over(im, PP.seq(D, "wide" if second else "drop", i), 0, 34 + 3 * math.sin(t * 1.3)); im = L.dust(im, t, 22, 5, 400, 620)
    return L.meadow(im, t, 690 - 130 * in_out(seg(t, 27.5, E0)), 3, t * 6) if second else wisps(im, t, t * 60, 12, 2, (K[1], K[2], K[3], K[4]), (16, 26), .7, True)

# ---------------- 카메라 ----------------
def scene_at(t):
    if t < B0: u = in_cubic(seg(t, 4.3, B0)); uc = out_cubic(seg(t, 4.3, 4.8)); x, y = anc(f"dive{int(t * 12) % 16:03d}")["head"]; return scene_a, 180 + (x - 8 - 180) * uc, 330 + (y + 92 - 330) * uc, 1.0 + .06 * in_out(seg(t, 0, 4.3)) + .75 * u, ov_a
    if t < C0: return scene_b, 180, 330, 1.5 - .5 * out_cubic(seg(t, B0, B0 + .8)) + .05 * in_out(seg(t, 9, C0)), ov_b
    if t < D0: return scene_c, 180, 330, 1.0 + .04 * math.sin(seg(t, C0, D0) * 3.14), ov_c
    if t < E0: return scene_d, 180, 320, (1.07 - .07 * out_cubic(seg(t, D0, D0 + 1.2))) if t < D1 else 1.0 + .05 * seg(t, D1, E0), ov_d
    return scene_a, 180, 330, 1.08 - .08 * in_out(seg(t, E0, T)), ov_e
def at(t, p):
    _, cx, cy, z, _ = scene_at(t); x0, y0 = clamp(cx - W / z / 2, 0, W - W / z), clamp(cy - H / z / 2, 0, H - H / z); return (p[0] - x0) * z, (p[1] - y0) * z

# ---------------- 글자(고정층) ----------------
def pop(t, t0, h=26): return max(0, int(round(h * (1 - out_back(seg(t, t0, t0 + .35))))))
def unit(h, b, s="km/h", pre="약"): d = ImageDraw.Draw(h); text(d, (b[2] + 7, b[3] - 27), pre, INK, FB11); text(d, (b[2] + 7, b[3] - 14), s, INK, FB11)
def ov_a(h, t):
    if t > 4.7: return
    sign(h, [62, 104, 298, 196], "떨어지는 몸의 속도"); n = int(200 * out_cubic(seg(t, 0, 1.1))) if t > 1 / 15 else 200; unit(h, big(h, (166, 162), str(max(n, 40)), GOLD[1], scale=2))
    if t >= 2.6: chip(h, (180 - 58, 206 + pop(t, 2.6, 10)), "펴면 시속 20km대")
def ov_b(h, t):
    d = None
    if t < 8.0: y = pop(t, B0); d = sign(h, [50, 104 + y, 310, 180 + y], "몸 밑으로 몰리는 공기"); text(d, (180, 138 + y), "빠를수록 세게 민다", INK, FB22, "mt")
    elif t < 10.8:
        y = pop(t, 8.0); d = sign(h, [50, 104 + y, 310, 190 + y], "속도가 2배면 공기 저항은"); big(h, (104, 156 + y), "×2", INK, scale=2); d = ImageDraw.Draw(h); d.line([146, 158 + y, 186, 158 + y], fill=INK, width=3); d.polygon([(194, 158 + y), (184, 151 + y), (184, 165 + y)], fill=INK); big(h, (244, 156 + y), "×4" if t >= 9.0 else "?", GOLD[1], scale=2)
    elif t < 13.6: y = pop(t, 10.8); d = sign(h, [50, 104 + y, 310, 180 + y], "저항 = 무게가 되면"); text(d, (180, 138 + y), "더 빨라지지 않는다", INK, FB22, "mt")
    elif t < C0 - .1: y = pop(t, 13.6); sign(h, [62, 104 + y, 298, 190 + y], "종단속도(엎드린 자세)"); unit(h, big(h, (166, 156 + y), "200", GOLD[1], scale=2))
    if t >= 6.0: tag(h, (at(t, (104, 0))[0] - 16, 446), "무게")
    if t >= 6.4: tag(h, (at(t, (220, 0))[0] - 26, 446), "공기 저항")
def ov_c(h, t):
    r = title(h, 156, 108, str(speed(t)), GOLD[1] if t > 20.7 else CREAM[2], 3, w=3); title(h, r[2] + 34, r[3] - 22, "km/h", CREAM[1], 1)
    if 20.4 <= t < D0 - .2: a = anc(f"open{fi(t):03d}"); p, q = at(t, (a["skl"][0], a["skl"][1] + 32)), at(t, (a["sk"][0], a["sk"][1] + 32)); y = 300; d = ImageDraw.Draw(h); x0, x1 = max(20, p[0]), min(294, q[0]); d.line([x0, y, x1, y], fill=INK, width=4); d.line([x0, y, x1, y], fill=GOLD[1], width=2); [d.line([x, y - 6, x, y + 6], fill=GOLD[1], width=2) for x in (x0, x1)]; tag(h, (118, 308), "넓어진 면적")
def ov_d(h, t):
    if t < D1: y = pop(t, D0); sign(h, [70, 104 + y, 290, 176 + y], None); d = ImageDraw.Draw(h); text(d, (102, 112 + y), "군 강하용, 1초에", INK, FB11); b = big(h, (176, 148 + y), "6~7", GOLD[1], scale=2); text(d, (b[2] + 6, b[3] - 24), "m", INK, FB22); text(d, (b[0] - 5, b[3] - 14), "약", INK, FB11, "ra")
    else:
        y = pop(t, D1); sign(h, [62, 104 + y, 298, 176 + y], None); d = ImageDraw.Draw(h); text(d, (94, 112 + y), "새 낙하산(미 육군 T-11)", INK, FB11); text(d, (80, 138 + y), "면적", INK, FB22); big(h, (206, 148 + y), "+28%", GOLD[1], scale=2)
        if t >= 28.2: chip(h, (30, 446), "덜 흔들리게 설계")
def ov_e(h, t):
    y = pop(t, E0); sign(h, [24, 104 + y, 336, 244 + y], "같은 사람, 떨어지는 속도"); d = ImageDraw.Draw(h); big(h, (150, 163 + y), "약 200", INK, scale=2, shadow=CREAM[0]); text(d, (246, 151 + y), "km/h", INK, FB11); text(d, (246, 166 + y), "자유낙하", INK, FB11); big(h, (150, 215 + y), "20~25", GOLD[1], scale=2); text(d, (246, 203 + y), "km/h", INK, FB11); text(d, (246, 218 + y), "낙하산", INK, FB11)

# ---------------- 타임라인 ----------------
CAPS = [(b["t"][0], b["t"][1], b["caption"], b["hl"]) for b in json.load(open(f"{px.ROOT}/mil/specs/MD118.json", encoding="utf-8"))["beats"]]
SFX = [(0.0, "whoosh_rise"), (0.05, "pop_low")] + [(0.1 + i * 0.1, "tick") for i in range(10)] + [(1.1, "clank"), (2.6, "blip"), (4.3, "whoosh_rise"), (5.2, "pop_low"), (5.6, "whoosh_soft"), (6.0, "pop_8bit"), (6.4, "pop_8bit"), (8.0, "pop_low"), (9.0, "coin_get"), (10.8, "pop_low"), (12.6, "lock_beep"), (13.6, "pop_low"), (14.0, "clank"),
       (16.4, "whoosh_rise"), (17.6, "whoosh_soft"), (19.6, "hit_crunch"), (19.62, "whoosh_soft")] + [(18.4 + i * 0.12, "tick") for i in range(18)] + [(20.7, "clank"), (22.0, "whoosh_soft"), (22.3, "pop_low"), (25.0, "pop_low"), (25.5, "pop_8bit"), (28.2, "blip"), (31.0, "clank"), (31.4, "jingle_up")]
BOUNDS = [(C0 - .3, C0), (D0 - .3, D0), (D1 - .25, D1), (E0 - .3, E0)]
def frame(t):
    fn, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(fn(t), 20), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: g, ncx, ncy, nz, _ = scene_at(b + .001); out = px.dissolve(out, px.cam(px.limit(g(b + .001), 20), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, [(19.6, 3)]); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD118", SFX, (), only=[float(x) for x in sys.argv[sys.argv.index("--preview") + 1:]] or [.5, 4.9, 7, 9.6, 13, 17, 18.6, 19.6, 21.5, 23.5, 26.5, 30, 33])
    else: px.render_video(frame, T, OUT, "MD118", SFX, (), bgm="horizon"); print("done")
