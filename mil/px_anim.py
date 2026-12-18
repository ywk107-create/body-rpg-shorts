"""픽셀 v2 시험 애니 (K2 주포, 약 34초) → out/px/PX01/PX01.mp4 + contact.png
사용: python mil/px_anim.py   (먼저 px_bpy.py로 k2_open·k2_fire·k2_side 렌더)
카메라·입자 = 30fps 연속, 오브젝트 변형·이동 = 12fps 스텝. 충격 직전 0.2초 무음."""
import math, random, os, sys, subprocess, wave
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import W, H, S, INK, NIGHT, OLIVE, STEEL, CREAM, GOLD, panel, screw, text, big, sign, tag, leader, caption
from px import seg, out_back, in_out, out_cubic, in_cubic, step, clamp
import px_stills as ST
FPS, T = 30, 34.0
OUT = "out/px/PX01"; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------- 재료 미리 준비 ----------------
FIRE = [px.toon(Image.open(f"out/px/k2_fire/lit_{i:04d}.png"), Image.open(f"out/px/k2_fire/alb_{i:04d}.png"), ST.RAMPS) for i in range(18)]
SIDE = ST.tank("k2_side")
HANG1, HANG3 = ST.hangar(330), ST.hangar(352)

# ---------------- 입자 (상태 없이 시간만으로 계산) ----------------
def burst(seed, t0, n, x, y, spd, ang, spread, g=60.0, life=1.0):
    r = random.Random(seed)
    return [(t0, x, y, math.cos(a) * v, math.sin(a) * v, g, life * r.uniform(0.6, 1.0), r.choice((1, 2, 2, 3)))
            for a, v in ((math.radians(ang + r.uniform(-spread, spread)), spd * r.uniform(0.4, 1.0)) for _ in range(n))]

def draw_parts(d, parts, t, ramp, streak=True):
    for t0, x, y, vx, vy, g, life, sz in parts:
        u = t - t0
        if u < 0 or u > life: continue
        px_, py_ = x + vx * u, y + vy * u + 0.5 * g * u * u
        if streak: d.line([px_ - vx * 0.03, py_ - (vy + g * u) * 0.03, px_, py_], fill=ramp[0])
        c = ramp[2] if u < life * 0.3 else ramp[1] if u < life * 0.7 else ramp[0]
        d.rectangle([px_ - sz // 2, py_ - sz // 2, px_ + sz // 2, py_ + sz // 2], fill=c)

def smoke(im, puffs, t, c=NIGHT[2], c2=None):
    """연기: 커지며 옅어지는 디더 원 (블러 없음)"""
    ys, xs = np.mgrid[0:H, 0:W]; m = np.zeros((H, W), bool); dens = 0
    for t0, x, y, r0, r1, vx, vy, life in puffs:
        u = (t - t0) / life
        if not 0 <= u <= 1: continue
        r = r0 + (r1 - r0) * out_cubic(u); cx, cy = x + vx * u * life, y + vy * u * life
        mm = (xs - cx) ** 2 + (ys - cy) ** 2 < r * r
        im = px.dither_mask(im, mm, c, 0.75 * (1 - u) + 0.1)
        if c2: im = px.dither_mask(im, mm & (ys < cy - r * 0.3), c2, 0.4 * (1 - u))
    return im

def star(d, cx, cy, r, cols=(GOLD[0], GOLD[1], GOLD[2])):
    for k, c in zip((1.0, 0.7, 0.36), cols):
        rr = r * k; d.polygon([(cx + math.cos(i * math.pi / 6) * (rr if i % 2 else rr * 0.42), cy + math.sin(i * math.pi / 6) * (rr if i % 2 else rr * 0.42)) for i in range(12)], fill=c)

# ---------------- 장면 1: 오프닝 (격납고 + 발사) ----------------
FIRE_T = 3.0
SPARK1 = burst(1, FIRE_T, 26, 352, 262, 260, 200, 35, 120, 0.7)
DUST1 = burst(2, FIRE_T, 30, 180, 432, 90, 180, 70, 200, 0.8) + burst(3, FIRE_T, 30, 180, 432, 90, 0, 70, 200, 0.8)
SMOKE1 = [(FIRE_T + i * 0.05, 360 - i * 6, 258 - i * 3, 6, 34 + i * 4, -30 - i * 6, -12, 1.6) for i in range(5)]

def opening(t):
    im = HANG1.copy(); ts = step(t)
    f = int(clamp((ts - (FIRE_T - 0.2)) * 15, 0, 17)) if ts >= FIRE_T - 0.2 else 0
    tk, sh = FIRE[f]; im = ST.ground_shadow(im, sh, (170, 420, 170, 16)); im.paste(tk, (0, 22), tk)
    d = ImageDraw.Draw(im)
    if FIRE_T <= t < FIRE_T + 0.25:  # 포구 섬광(화면 밖 포구 → 오른쪽 끝에서 터짐)
        u = seg(t, FIRE_T, FIRE_T + 0.25); star(d, 356, 262, 44 * (1 - u * 0.6))
    draw_parts(d, SPARK1, t, GOLD); draw_parts(d, DUST1, t, NIGHT, streak=False)
    im = smoke(im, SMOKE1, t, NIGHT[2], CREAM[0])
    ST.crate_fg(im, 222, 462)
    # 간판: 위에서 내려와 살짝 넘침(12fps 스텝) + 숫자 카운터
    y = int(-150 + 150 * out_back(seg(ts, 0.0, 0.6)))
    box = [40, 30 + y, 280, 164 + y]; s = sign(im, box, "K2 전차 주포")
    n = int(120 * out_cubic(seg(t, 0.4, 1.6)))
    bx = big(im, (150, 92 + y), f"{n}", GOLD[1], scale=2); text(s, (214, bx[3] - 14), "mm", INK, px.FB11)
    if t > 1.7: text(s, (160, 136 + y), "이 포탄이 장갑에 닿으면?", INK, px.FB11, "mt")
    return im

# ---------------- 장면 2: 확대 단면 (슬로모션) ----------------
X0, X1, Y0, Y1, HY = 150, 250, 110, 520, 300
IMP = 11.2
SPARK2 = burst(4, IMP, 30, X0 - 4, HY, 220, 180, 60, 80, 0.6)
SPALL = [(t0, x, y, vx, vy, g, life, sz + 2) for t0, x, y, vx, vy, g, life, sz in burst(5, 17.0, 34, X1 + 22, HY, 110, 0, 55, 30, 3.5)]
SMOKE2 = [(IMP + i * 0.15, X0 - 20 - i * 14, HY + (i % 2 * 2 - 1) * 24, 8, 30, -6, -4, 4.0) for i in range(4)] + \
         [(17.2 + i * 0.3, X1 + 40 + i * 10, HY + (i % 3 - 1) * 30, 6, 24, 8, -3, 3.5) for i in range(4)]

def cutbg():
    im = px.canvas(NIGHT[0]); d = ImageDraw.Draw(im)
    for y in range(0, 600, 60):
        for x in range(0, W, 90): panel(d, [x, y, x + 89, y + 59], NIGHT, bevel=1); screw(d, x + 5, y + 5, NIGHT); screw(d, x + 84, y + 5, NIGHT)
    for py in (430, 446):
        d.rectangle([0, py, W, py + 10], fill=STEEL[1], outline=INK); d.line([0, py + 2, W, py + 2], fill=STEEL[2]); d.line([0, py + 8, W, py + 8], fill=STEEL[0])
        for x in range(30, W, 70): d.rectangle([x, py - 2, x + 6, py + 12], fill=STEEL[0], outline=INK)
    panel(d, [318, 120, 344, 150], STEEL, bevel=1); d.ellipse([323, 125, 339, 145], fill=GOLD[1], outline=INK); d.point((327, 129), fill=GOLD[2])
    return im
CUTBG = cutbg()

def cutaway(t):
    im = CUTBG.copy(); d = ImageDraw.Draw(im); ts = step(t)
    dent = out_cubic(seg(ts, IMP, IMP + 0.7)); bulge = out_cubic(seg(ts, 14.0, 15.6)); crack = seg(ts, 14.6, 16.2)
    # 장갑 단면
    for a, b, rp in ((X0, X0 + 34, STEEL), (X0 + 34, X1 - 22, OLIVE), (X1 - 22, X1, STEEL)):
        panel(d, [a, Y0, b, Y1], rp, bevel=2)
        for k in range(Y0 - (b - a), Y1, 9): d.line([a + 2, k + (b - a) - 2, b - 2, k + 2], fill=rp[0])
    if dent > 0:  # 앞면이 파임 + 바깥으로 말린 입술
        dp = 40 * dent; w = 34 * dent + 4
        d.polygon([(X0 - 2, HY - w), (X0 + dp * 0.55, HY - w * 0.35), (X0 + dp, HY), (X0 + dp * 0.55, HY + w * 0.35), (X0 - 2, HY + w)], fill=NIGHT[0], outline=INK)
        for s_ in (-1, 1): d.polygon([(X0, HY + s_ * w * 0.65), (X0 - 16 * dent, HY + s_ * (w + 6)), (X0 - 4 * dent, HY + s_ * (w + 10)), (X0 + 4, HY + s_ * w * 0.8)], fill=STEEL[2], outline=INK)
    if bulge > 0:  # 뒷면이 부풂 + 금
        bw = 44 * bulge; bx = 26 * bulge
        d.polygon([(X1, HY - bw), (X1 + bx * 0.85, HY - bw * 0.36), (X1 + bx, HY), (X1 + bx * 0.85, HY + bw * 0.36), (X1, HY + bw)], fill=STEEL[1], outline=INK)
        d.line([(X1 + 2, HY - bw + 4), (X1 + bx * 0.7, HY - bw * 0.3)], fill=STEEL[2], width=2)
        for k in range(6):
            a = math.radians(-70 + k * 28); L = crack * (24 + k % 3 * 6)
            if L > 1: d.line([X1 - 6, HY, X1 - 6 + math.cos(a) * L, HY + math.sin(a) * L * 1.3], fill=INK)
    # 탄심: 다가옴(스텝) → 닿는 순간 squash(짧고 두껍게) → 박힘
    tip = X0 - 150 + 150 * seg(ts, 7.6, IMP) if ts < IMP else X0 + 40 * dent * 0.9
    sq = 1.0 - 0.25 * (1 - seg(ts, IMP, IMP + 0.25)) if ts >= IMP else 1.0
    th = int(6 / sq); L = int(240 * sq)
    if ts >= 7.6:
        d.rectangle([tip - L, HY - th, tip - 12, HY + th], fill=STEEL[1], outline=INK)
        d.line([tip - L, HY - th + 2, tip - 14, HY - th + 2], fill=STEEL[2]); d.line([tip - L, HY + th - 2, tip - 14, HY + th - 2], fill=STEEL[0])
        d.polygon([(tip - 12, HY - th), (tip + 2, HY), (tip - 12, HY + th)], fill=STEEL[2], outline=INK)
        for k in range(4): d.line([tip - L + 8 + k * 10, HY - th, tip - L + 2 + k * 10, HY + th], fill=STEEL[0])
        if ts < IMP:  # 슬로모션 속도선
            for k in range(3): d.line([tip - 60 - k * 40, HY - 16 + k * 16, tip - 30 - k * 40, HY - 16 + k * 16], fill=NIGHT[2])
    if IMP <= t < IMP + 0.5:
        u = seg(t, IMP, IMP + 0.5); star(d, X0 - 6, HY, 46 * out_back(min(1, u * 3)) * (1 - 0.7 * u))
    draw_parts(d, SPARK2, t, GOLD)
    im = smoke(im, SMOKE2, t, NIGHT[2], CREAM[0]); d = ImageDraw.Draw(im)
    draw_parts(d, SPALL, t, (STEEL[0], STEEL[2], CREAM[2]))
    # 전경: 크게 잘린 바깥 장갑 모서리
    d.polygon([(0, 0), (120, 0), (64, 60), (0, 92)], fill=OLIVE[1], outline=INK); d.line([(4, 86), (60, 58), (114, 4)], fill=OLIVE[2], width=2)
    d.polygon([(W, 470), (W, 600), (250, 600)], fill=OLIVE[0], outline=INK); d.line([(W - 2, 474), (256, 598)], fill=OLIVE[1], width=2)
    # 슬로모션 명판(내려옴) + 충격 게이지(카운터) + 라벨 하나씩
    y = int(-100 + 100 * out_back(seg(ts, 7.0, 7.5)))
    s = sign(im, [196, 26 + y, 344, 90 + y], None, chains=False); text(s, (206, 36 + y), "슬로모션", INK, px.FB11); big(im, (270, 66 + y), "1/1000", GOLD[1], scale=1)
    d = ImageDraw.Draw(im); g = int(100 * out_cubic(seg(t, IMP, IMP + 4.5)))
    panel(d, [12, 150, 120, 174], NIGHT); text(d, (18, 156), "충격", CREAM[1], px.FB11)
    d.rectangle([48, 157, 92, 167], fill=INK)
    if g: d.rectangle([49, 158, 49 + int(42 * g / 100), 166], fill=GOLD[1]); d.line([49, 158, 49 + int(42 * g / 100), 158], fill=GOLD[2])
    text(d, (114, 157), f"{g}%", CREAM[2], px.FB11, "ra")
    labels = [(11.6, [X0 + 10, HY - 30, X0 - 20, HY - 70], (X0 - 20, HY - 78), "앞면이 파인다", "r"),
              (14.6, [X1 + 20, HY + 22, X1 + 18, HY + 76], (X1 + 12, HY + 76), "뒷면이 부푼다", "l"),
              (17.6, [X1 + 70, HY - 30, X1 + 60, HY - 80], (X1 + 6, HY - 96), "안쪽 파편", "l")]
    on = [i for i, L in enumerate(labels) if ts >= L[0]]
    for i in on:
        _, pts, xy, s_, an = labels[i]; cur = i == on[-1]
        leader(d, pts, GOLD[1] if cur else NIGHT[2]); tag(im, xy, s_, on=cur, anchor=an); d = ImageDraw.Draw(im)
    return im

# ---------------- 장면 3: 엔딩 (대비 숫자) ----------------
def ending(t):
    im = HANG3.copy(); ts = step(t)
    tk, sh = SIDE; im = ST.ground_shadow(im, sh, (170, 440, 175, 12)); im.paste(tk, (0, 58), tk); d = ImageDraw.Draw(im)
    rl = out_cubic(seg(ts, 25.4, 27.0)); y = 364
    if rl > 0:
        x1 = 180 + int(138 * rl); d.rectangle([180, y, x1, y + 8], fill=GOLD[1], outline=INK)
        for x in range(184, x1 - 2, 12): d.line([x, y + 1, x, y + (6 if (x // 12) % 2 else 4)], fill=INK)
    sy = min(160, int(200 * (1 - out_back(seg(ts, 23.4, 24.0)))))  # 포탄이 아래에서 솟아오름(넘침)
    d.rectangle([30, 470 + sy, 86, H], fill=CREAM[1], outline=INK); d.rectangle([30, 470 + sy, 38, H], fill=CREAM[2]); d.rectangle([76, 470 + sy, 86, H], fill=CREAM[0])
    d.polygon([(30, 470 + sy), (58, 412 + sy), (86, 470 + sy)], fill=STEEL[1], outline=INK); d.line([(36, 466 + sy), (56, 418 + sy)], fill=STEEL[2], width=2)
    for yy in (500, 512): d.line([31, yy + sy, 85, yy + sy], fill=INK)
    if ts >= 24.4: leader(d, [86, 500, 104, 500], GOLD[1] if ts < 27.2 else NIGHT[2]); tag(im, (104, 492), "지름 12cm", on=ts < 27.2)
    if ts >= 27.2: d = ImageDraw.Draw(im); leader(d, [300, y, 300, y - 18]); tag(im, (322, y - 34), "포신 6.6m", anchor="r")
    yy = int(-160 + 160 * out_back(seg(ts, 23.0, 23.6)))
    s = sign(im, [24, 34 + yy, 336, 170 + yy], "같은 주포, 두 숫자")
    a = int(12 * out_cubic(seg(t, 24.2, 25.0))); b = 6.6 * out_cubic(seg(t, 25.4, 27.0))
    big(im, (96, 104 + yy), f"{a}", GOLD[1], scale=2); text(s, (130, 112 + yy), "cm", INK, px.FB11)
    d2 = ImageDraw.Draw(im); d2.line([164, 104 + yy, 196, 104 + yy], fill=INK, width=3); d2.polygon([(160, 104 + yy), (168, 98 + yy), (168, 110 + yy)], fill=INK); d2.polygon([(200, 104 + yy), (192, 98 + yy), (192, 110 + yy)], fill=INK)
    big(im, (248, 104 + yy), f"{b:.1f}", GOLD[1], scale=2); text(s, (290, 112 + yy), "m", INK, px.FB11)
    if ts >= 28.0: text(s, (180, 140 + yy), "120mm 55구경 = 포신 6.6m", INK, px.FB11, "mt")
    return im

# ---------------- 타임라인: 장면·카메라·자막·흔들림·소리 ----------------
CAPS = [(0, 2.6, "120mm 포탄, 닿는 순간 무슨 일이?", "120mm"), (2.6, 5.0, "실제 속도로는 눈 깜짝할 새", "눈 깜짝할 새"),
        (5.0, 7.4, "천 배 느리게, 더 가까이", "천 배"), (7.4, IMP, "탄이 장갑 앞으로 다가온다", "다가온다"),
        (IMP, 14.0, "닿는 순간 앞면이 찌그러진다", "찌그러진다"), (14.0, 17.0, "힘이 장갑을 타고 뒷면까지", "뒷면까지"),
        (17.0, 21.6, "뒷면에서 파편이 안쪽으로 튄다", "파편"), (21.6, 23.0, "다시 바깥으로", None),
        (23.0, T, "지름 12cm 탄, 길이 6.6m 포신", "6.6m")]
SHAKES = [(FIRE_T, 3), (IMP, 3), (14.0, 2)]
SFX = [(0.0, "whoosh_soft"), (0.55, "pop_low")] + [(0.4 + i * 0.1, "tick") for i in range(12)] + \
      [(FIRE_T, "boom"), (5.0, "whoosh_rise"), (7.0, "pop_low")] + [(7.6 + i * 0.6, "tick") for i in range(6)] + \
      [(IMP, "hit_crunch"), (11.6, "blip"), (14.0, "clank"), (14.6, "blip"), (17.0, "zap"), (17.6, "blip"), (21.6, "whoosh_soft"),
       (23.0, "pop_low"), (23.4, "clank"), (24.4, "blip")] + [(24.2 + i * 0.07, "tick") for i in range(12)] + \
      [(25.4 + i * 0.12, "tick") for i in range(12)] + [(27.2, "blip"), (28.0, "coin_get")]
SILENT = [(FIRE_T - 0.2, FIRE_T), (IMP - 0.2, IMP)]  # 충격 직전 0.2초 무음

def scene_at(t):
    """(그림, 카메라 중심 x,y, 줌) — 장면 사이는 줌 + 디더 녹아들기로 이어짐"""
    if t < 6.4:
        z = 1 + 0.06 * in_out(seg(t, 0, 2.6)) + 5.0 * in_cubic(seg(t, 5.0, 6.4))  # 포탑 앞 장갑 쪽으로 파고듦
        cx = 180 + (292 - 180) * in_out(seg(t, 5.0, 6.4)); cy = 320 + (318 - 320) * in_out(seg(t, 5.0, 6.4))
        return opening(t), cx, cy, z
    if t < 22.6:
        z = 1 + 1.4 * (1 - out_cubic(seg(t, 6.4, 7.6))) - 0.45 * in_cubic(seg(t, 21.6, 22.6))
        return cutaway(t), 180 + (X0 - 180) * (1 - out_cubic(seg(t, 6.4, 7.6))), 320, z
    z = 1 + 0.15 * (1 - out_cubic(seg(t, 22.6, 24.6)))
    return ending(t), 180, 320, z

def camera(im, cx, cy, z):
    big_ = px.up(im); cw, ch = W * S / z, H * S / z
    x0 = clamp(cx * S - cw / 2, 0, W * S - cw); y0 = clamp(cy * S - ch / 2, 0, H * S - ch)
    if z <= 1:  # 줌아웃: 가운데 두고 둘레를 어둡게
        out = Image.new("RGB", (W * S, H * S), NIGHT[0]); sm = big_.resize((int(W * S * z), int(H * S * z)), Image.NEAREST)
        out.paste(sm, ((W * S - sm.width) // 2, (H * S - sm.height) // 2)); return out
    return big_.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W * S, H * S), Image.NEAREST)

def dissolve(a, b, u):
    """디더 녹아들기(블러 없는 장면 전환): Bayer 문턱으로 b가 점점 늘어남"""
    m = np.repeat(np.repeat(px.BT < u, S, 0), S, 1)
    A_ = np.asarray(a).copy(); A_[m] = np.asarray(b)[m]; return Image.fromarray(A_)

def frame(t):
    im, cx, cy, z = scene_at(t); out = camera(im, cx, cy, z)
    for a, b in ((6.1, 6.4), (22.3, 22.6)):  # 장면 경계: 다음 장면을 디더로 섞기
        if a <= t < b:
            nim, ncx, ncy, nz = scene_at(b + 0.001); out = dissolve(out, camera(nim, ncx, ncy, nz), seg(t, a, b))
    for st, n in SHAKES:  # 충격 순간 2~3프레임 흔들림 (격자 단위)
        k = int((t - st) * FPS)
        if 0 <= k < n: dx, dy = ((3, -2), (-2, 2), (1, -1))[k]; out = Image.fromarray(np.roll(np.roll(np.asarray(out), dy * S, 0), dx * S, 1))
    hud = Image.new("RGB", (W, H), (255, 0, 255))
    for a, b, s_, hl in CAPS:
        if a <= t < b: caption(hud, s_, hl)
    m = np.asarray(hud).copy(); key = (m == (255, 0, 255)).all(-1)
    O = np.asarray(out).copy(); U = np.asarray(px.up(hud)); K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]
    return Image.fromarray(O)

# ---------------- 소리 ----------------
def load(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32767.0
def clank():
    """금속음: 짧은 노이즈 + 감쇠하는 두 높은 음 (경로 audio/sfx/clank.wav, 없을 때만 만듦)"""
    p = f"{ROOT}/audio/sfx/clank.wav"
    if os.path.exists(p): return
    sr = 44100; n = int(0.35 * sr); t = np.arange(n) / sr
    x = (np.sign(np.sin(2 * np.pi * 1180 * t)) * 0.3 + np.sign(np.sin(2 * np.pi * 1730 * t)) * 0.2) * np.exp(-t * 14)
    x += np.random.default_rng(1).uniform(-1, 1, n) * np.exp(-t * 60) * 0.5
    with wave.open(p, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 0.8 * 32767).astype(np.int16).tobytes())

def audio(path):
    sr = 44100; N = int(T * sr); bg = load(f"{ROOT}/audio/bgm/battle.wav"); bg = np.tile(bg, N // len(bg) + 1)[:N] * 0.32
    env = np.ones(N)
    for a, b in SILENT: env[int(a * sr):int(b * sr)] = 0
    k = int(1.5 * sr); env[N - k:] *= np.linspace(1, 0, k)
    fx = np.zeros(N)
    for t, nm in SFX:
        s_ = load(f"{ROOT}/audio/sfx/{nm}.wav") * (0.45 if nm == "tick" else 0.9); a = int(t * sr); b = min(N, a + len(s_)); fx[a:b] += s_[:b - a]
    out = np.tanh(bg * env + fx) * 0.9
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); clank()
    n = int(T * FPS); picks = {int(s * FPS): s for s in (0, 2, 5, 10, 20, T - 1 / FPS)}; shots = []
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W*S}x{H*S}", "-r", str(FPS), "-i", "-",
                           "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "16", f"{OUT}/silent.mp4"], stdin=subprocess.PIPE)
    for i in range(n):
        f = frame(i / FPS); pr.stdin.write(f.tobytes())
        if i in picks: shots.append((picks[i], f))
    pr.stdin.close(); pr.wait(); audio(f"{OUT}/audio.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/silent.mp4", "-i", f"{OUT}/audio.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", f"{OUT}/PX01.mp4"], check=True)
    os.remove(f"{OUT}/silent.mp4"); os.remove(f"{OUT}/audio.wav")
    sw, sh_ = 270, 480; sheet = Image.new("RGB", (sw * 6 + 70, sh_ + 40), INK); dd = ImageDraw.Draw(sheet)
    for k, (s_, f) in enumerate(shots):
        sheet.paste(f.resize((sw, sh_), Image.NEAREST), (10 + k * (sw + 10), 30)); dd.text((10 + k * (sw + 10), 8), f"{s_:.1f}s", fill=CREAM[1], font=px.FB11)
    sheet.save(f"{OUT}/contact.png"); print("done", n, "frames")
