"""픽셀 v2 도구 — 360x640 격자, 3배 nearest 확대(1080x1920). 안티앨리어싱·블러·그라데이션 없음.
명암은 3단계(그림자·기본·하이라이트) + 진한 외곽선, 단계 사이는 Bayer 디더. 장면당 12~18색(px.count로 확인)."""
import math as _math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, S = 360, 640, 3
FD = __import__("os").path.join(__import__("os").path.dirname(__file__), "..", "engine", "fonts")
def _f(n, s): f = ImageFont.truetype(f"{FD}/{n}", s); return f
F11, FB11, FB22 = _f("Galmuri11.ttf", 11), _f("Galmuri11-Bold.ttf", 11), _f("Galmuri11-Bold.ttf", 22)
B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0

# ---- 팔레트 (어두운 채널 톤). 램프 = (그림자, 기본, 하이라이트) ----
INK = (10, 11, 9)
NIGHT = ((16, 18, 14), (28, 32, 25), (46, 52, 40))      # 격납고 벽·바닥
OLIVE = ((50, 60, 30), (88, 100, 50), (136, 146, 82))   # 장비 고유색
STEEL = ((28, 32, 25), (88, 92, 86), (150, 152, 140))   # 궤도·금속 (그림자는 NIGHT와 공유)
CREAM = ((150, 136, 104), (214, 202, 168), (240, 232, 204))  # 간판·글자
GOLD = ((150, 104, 26), (232, 176, 48), (255, 222, 120))     # 강조색 1개
ALL = [INK, *NIGHT, *OLIVE, *STEEL, *CREAM, *GOLD]

def canvas(c=NIGHT[0]): return Image.new("RGB", (W, H), c)

def dither(im, box, c, density):
    """box 영역에 c를 density(0~1)만큼 점 패턴으로"""
    x0, y0, x1, y1 = map(int, box); x0, x1 = max(0, x0), min(W, x1); y0, y1 = max(0, y0), min(H, y1)
    if x1 <= x0 or y1 <= y0: return im
    a = np.array(im)
    ys, xs = np.mgrid[y0:y1, x0:x1]; m = B4[ys % 4, xs % 4] < density
    a[y0:y1, x0:x1][m] = c; return Image.fromarray(a)

BT = np.tile(B4, (H // 4, W // 4))  # 화면 전체 디더 문턱

def dither_mask(im, mask, c, density):
    a = np.array(im); m = mask & (BT < density)
    a[m] = c; return Image.fromarray(a)

def panel(d, box, ramp, ink=True, bevel=1, light="tl"):
    """3단 명암 상자: 기본색 + 왼위 하이라이트 + 오른아래 그림자 + 외곽선"""
    x0, y0, x1, y1 = box; sh, base, hi = ramp
    d.rectangle(box, fill=base)
    d.rectangle([x0, y1 - bevel - 1, x1, y1], fill=sh); d.rectangle([x1 - bevel - 1, y0, x1, y1], fill=sh)
    d.line([x0, y0, x1 - bevel - 1, y0], fill=hi, width=bevel); d.line([x0, y0, x0, y1 - bevel - 1], fill=hi, width=bevel)
    if ink: d.rectangle(box, outline=INK)

def screw(d, x, y, ramp=STEEL):
    d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=ramp[0]); d.point((x - 1, y - 1), fill=ramp[2])

def text(d, xy, s, c, f=FB11, anchor="la"):
    d.fontmode = "1"; d.text(xy, s, fill=c, font=f, anchor=anchor)

def big(im, xy, s, c, scale=2, f=FB22, shadow=INK, anchor="mm"):
    """큰 숫자: 22px 픽셀 글꼴을 격자 정수배로 키워 그림자와 함께 찍는다"""
    l, t, r, b = f.getbbox(s); m = Image.new("L", (r - l + 2, b - t + 2)); md = ImageDraw.Draw(m); md.fontmode = "1"
    md.text((1 - l, 1 - t), s, fill=255, font=f); m = m.resize((m.width * scale, m.height * scale), Image.NEAREST)
    x, y = xy; w, h = m.size
    if anchor == "mm": x, y = x - w // 2, y - h // 2
    elif anchor == "rm": x, y = x - w, y - h // 2
    elif anchor == "lm": y = y - h // 2
    if shadow: im.paste(shadow, (x + scale, y + scale), m)
    im.paste(c, (x, y), m); return (x, y, x + w, y + h)

def sign(im, box, title=None, chains=True, ramp=CREAM, frame=STEEL):
    """천장에 매단 명판: 금속 테두리 + 크림 판 + 나사 4개 + 드롭 그림자 + 사슬"""
    if BRAND: return brand_card(im, box, title, ramp)
    d = ImageDraw.Draw(im); x0, y0, x1, y1 = box
    d.rectangle([x0 + 3, y0 + 3, x1 + 3, y1 + 3], fill=INK)  # 드롭 그림자
    if chains:
        for cx in (x0 + 14, x1 - 14):
            for yy in range(0, y0, 4): d.rectangle([cx - 1, yy, cx + 1, yy + 2], outline=frame[1] if (yy // 4) % 2 else frame[0])
    panel(d, box, frame, bevel=2); panel(d, [x0 + 4, y0 + 4, x1 - 4, y1 - 4], ramp, bevel=1)
    for sx, sy in ((x0 + 8, y0 + 8), (x1 - 8, y0 + 8), (x0 + 8, y1 - 8), (x1 - 8, y1 - 8)): screw(d, sx, sy)
    if title: text(d, ((x0 + x1) // 2, y0 + 14), title, INK, FB11, "mt")
    return d

def tag(im, xy, s, on=True, ramp=CREAM, anchor="l"):
    """작은 명판 라벨 (지시선 끝에 붙는 것)"""
    d = ImageDraw.Draw(im); w = int(FB11.getlength(s)) + 10; x, y = xy
    if anchor == "r": x -= w
    x, y = _fit(x, y, w, 15)
    rp = ramp if on else NIGHT
    d.rectangle([x + 2, y + 2, x + w + 2, y + 17], fill=INK); panel(d, [x, y, x + w, y + 15], rp)
    screw(d, x + 3, y + 3); text(d, (x + 5 + 1, y + 2), s, INK if on else NIGHT[2], FB11)
    return (x, y, x + w, y + 15)

def leader(d, pts, c=GOLD[1]):
    """지시선: 끝점에 점, 꺾은선 1px"""
    d.line(pts, fill=c, width=1); x, y = pts[:2]; d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=c, outline=INK)

def caption(im, s, hl=None):
    """하단 자막 1줄 (화면 맨 아래 명판형 바)"""
    d = ImageDraw.Draw(im); y, x0, x1 = (SAFE_B - 27, SAFE_L, SAFE_R2 - 3) if safe_on() else (596, 6, W - 8)
    d.rectangle([x0 + 2, y + 2, x1 + 2, y + 26], fill=INK); panel(d, [x0, y, x1, y + 24], NIGHT, bevel=1)
    d.rectangle([x0, y, x0 + 14, y + 2], fill=GOLD[1])
    x = x0 + 8
    if hl and hl in s:
        a, b = s.split(hl, 1)
        for part, c in ((a, CREAM[1]), (hl, GOLD[1]), (b, CREAM[1])):
            text(d, (x, y + 6), part, c, FB11); x += int(FB11.getlength(part))
    else: text(d, (x, y + 6), s, CREAM[1], FB11)

def toon(lit, alb, ramps, bands=(0.62, 0.86), dj=0.03):
    """3D 2패스 → 3단 명암 픽셀 장비 RGBA. ramps: [(평면색 대표 RGB, 램프), ...] 가장 가까운 것으로 분류.
    lit = 흰 재질 명암, alb = 평면색. 단계 경계는 Bayer 디더, 재질 경계와 실루엣은 INK."""
    L = np.asarray(lit.convert("RGBA")).astype(np.float32); A_ = np.asarray(alb.convert("RGBA")).astype(np.float32)
    obj = A_[..., 3] > 127; s = L[..., :3].mean(-1) / 255.0
    ys, xs = np.mgrid[0:lit.height, 0:lit.width]; s = s + (B4[ys % 4, xs % 4] - 0.5) * dj * 2
    keys = np.array([k for k, _ in ramps], np.float32)
    cls = np.argmin(((A_[..., None, :3] - keys[None, None]) ** 2).sum(-1), -1)
    band = (s > bands[0]).astype(int) + (s > bands[1]).astype(int)
    out = np.zeros((lit.height, lit.width, 4), np.uint8)
    for i, (_, rp) in enumerate(ramps):
        for b in range(3):
            m = obj & (cls == i) & (band == b); out[m, :3] = rp[b]; out[m, 3] = 255
    # 외곽선: 실루엣 바깥 1px + 재질 경계(위·왼쪽 화소에 찍어 한 줄로)
    sil = np.zeros_like(obj)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): sil |= np.roll(np.roll(obj, dy, 0), dx, 1)
    edge = sil & ~obj; out[edge, :3] = INK; out[edge, 3] = 255
    ce = obj & ((cls != np.roll(cls, -1, 0)) | (cls != np.roll(cls, -1, 1))) & np.roll(obj, -1, 0) & np.roll(obj, -1, 1)
    out[ce, :3] = INK
    # 바닥 그림자(그림자 캐처 알파) → 디더 그림자 마스크로 돌려준다
    shadow = (~obj) & (L[..., 3] > 40)
    return Image.fromarray(out), shadow

def up(im): return im.resize((W * S, H * S), Image.NEAREST)

def _pack(a): a = a.astype(np.int32); return ((a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]).reshape(-1)   # RGB → 정수 하나
def count(im): return len(np.unique(_pack(np.asarray(im.convert("RGB")))))

# ---- 움직임 ----
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def out_back(u, k=1.70158): u -= 1; return u * u * ((k + 1) * u + k) + 1          # 등장: 살짝 넘쳤다 제자리
def in_out(u): return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2
def out_cubic(u): return 1 - (1 - u) ** 3
def in_cubic(u): return u ** 3
def step(t, fps=12): return int(t * fps) / fps                                     # 오브젝트 변형은 12fps로 끊기

# ======== 공통 부품 (MD99·MD100에서 추가: 바다·궤적·입자·카메라·영상 출력) ========
import math as _m, random as _r, os as _os, subprocess as _sp, wave as _wv
SEA = ((14, 24, 30), (24, 42, 52), (44, 70, 78))          # 밤바다·저녁 하늘
HAZE = ((44, 50, 54), (100, 108, 112), (162, 168, 166))   # 회색 함정
DECKR = ((30, 34, 37), (64, 70, 74), (100, 108, 112))    # 짙은 갑판·기계
GLASSR = (INK, (24, 52, 70), (70, 120, 140))              # 유리·탐색기 창
HOT = ((70, 72, 68), (170, 172, 164), (248, 248, 238))    # 열영상(검정 바탕 + 흰 열)

def seascape(hy=300, seed=1, islands=True, moon=True):
    """저녁 바다: 하늘 3단 디더 띠 + 수평선 + 먼 섬 실루엣 + 등대 + 원근 물결 줄"""
    im = canvas(SEA[0]); d = ImageDraw.Draw(im)
    for y0, y1, c, dn in ((0, hy, SEA[1], 0.25), (hy - 90, hy, SEA[1], 0.6), (hy - 34, hy, SEA[2], 0.35)):
        im = dither(im, [0, y0, W, y1], c, dn)
    d = ImageDraw.Draw(im)
    if moon:
        d.ellipse([286, 54, 314, 82], fill=CREAM[1], outline=INK); d.chord([286, 54, 314, 82], 300, 120, fill=CREAM[2]); d.ellipse([292, 64, 298, 70], fill=CREAM[0])
    if islands:
        rnd = _r.Random(seed)
        for x0, w, h in ((-20, 120, 22), (90, 70, 12), (250, 140, 18)):
            pts = [(x0, hy)] + [(x0 + w * k / 6, hy - h * (0.5 + 0.5 * _m.sin(k + rnd.random()))) for k in range(1, 6)] + [(x0 + w, hy)]
            d.polygon(pts, fill=SEA[0], outline=INK)
        d.rectangle([40, hy - 50, 45, hy - 20], fill=CREAM[0], outline=INK); d.rectangle([39, hy - 56, 46, hy - 50], fill=GOLD[1], outline=INK)  # 등대
    d.rectangle([0, hy, W, H], fill=SEA[1]); d.line([0, hy, W, hy], fill=SEA[2])
    im = dither(im, [0, hy + 1, W, hy + 40], SEA[0], 0.35); d = ImageDraw.Draw(im)
    return im

def waves(d, hy, t, seed=2, speed=12.0):
    """원근 물결 짧은 줄: 아래로 갈수록 길고 성기게, 시간에 따라 흐른다(30fps)"""
    rnd = _r.Random(seed); y = hy + 6; k = 0
    while y < H:
        gap = 3 + int((y - hy) * 0.06); ln = 3 + int((y - hy) * 0.08); sp = 26 + int((y - hy) * 0.3)
        off = (rnd.random() * sp + t * speed * (1 + (y - hy) / 120)) % sp
        for x in range(-sp, W + sp, sp):
            xx = int(x + off + (k % 2) * sp / 2); d.line([xx, y, xx + ln, y], fill=SEA[2] if k % 3 else SEA[0])
        y += gap; k += 1

def arc_pts(p0, p1, h, n=40):
    """p0→p1 포물선(꼭대기 h px 위) 점 목록"""
    (x0, y0), (x1, y1) = p0, p1
    return [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - h * 4 * u * (1 - u)) for u in (i / n for i in range(n + 1))]

def dotted(d, pts, u=1.0, c=GOLD[1], on=3, off=3, phase=0.0):
    """점선 궤적: 경로 길이의 u만큼만 그림. phase로 점이 흐름"""
    seglen = [_m.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(seglen) * u; s = -phase % (on + off); acc = 0.0
    for i, L in enumerate(seglen):
        if acc > tot: break
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; k = 0.0
        while k < L and acc + k < tot:
            if (acc + k + s) % (on + off) < on: d.rectangle([int(x0 + (x1 - x0) * k / L), int(y0 + (y1 - y0) * k / L)] * 2, fill=c)
            k += 1.0
        acc += L

def point_on(pts, u):
    seglen = [_m.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(seglen) * clamp(u); acc = 0.0
    for i, L in enumerate(seglen):
        if acc + L >= tot and L > 0:
            k = (tot - acc) / L; (x0, y0), (x1, y1) = pts[i], pts[i + 1]; return (x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, _m.atan2(y1 - y0, x1 - x0))
        acc += L
    (x0, y0), (x1, y1) = pts[-2], pts[-1]; return (x1, y1, _m.atan2(y1 - y0, x1 - x0))

def chip(im, xy, s, ramp=GOLD, anchor="l"):
    """HUD 숫자 칩: 짙은 판 + 강조색 글자 + 왼쪽 띠 (숫자를 남겨 두는 용도)"""
    d = ImageDraw.Draw(im); w = int(FB11.getlength(s)) + 12; x, y = xy
    if anchor == "r": x -= w
    elif anchor == "m": x -= w // 2
    x, y = _fit(x, y, w, 15)
    d.rectangle([x + 2, y + 2, x + w + 2, y + 17], fill=INK); panel(d, [x, y, x + w, y + 15], NIGHT); d.rectangle([x, y, x + 2, y + 15], fill=ramp[1])
    text(d, (x + 7, y + 2), s, ramp[2], FB11); return (x, y, x + w, y + 15)

def rocket2d(d, x, y, L, D, ang=0.0, ramp=CREAM, flame=False, t=0.0):
    """옆에서 본 작은 로켓(몸통·머리 창·날개) — 회전각 ang(라디안). 멀리 나는 로켓·발사 순간용"""
    ca, sa = _m.cos(ang), _m.sin(ang); P = lambda a, b: (x + a * ca - b * sa, y + a * sa + b * ca); r = D / 2
    if flame:
        fl = L * (0.5 + 0.25 * _m.sin(t * 60))
        d.polygon([P(-L / 2, -r), P(-L / 2 - fl, 0), P(-L / 2, r)], fill=GOLD[1]); d.polygon([P(-L / 2, -r * 0.5), P(-L / 2 - fl * 0.5, 0), P(-L / 2, r * 0.5)], fill=GOLD[2])
    d.polygon([P(-L / 2, -r), P(L / 2 - r, -r), P(L / 2, 0), P(L / 2 - r, r), P(-L / 2, r)], fill=ramp[1], outline=INK)
    d.line([P(-L / 2 + 1, -r + 1), P(L / 2 - r, -r + 1)], fill=ramp[2]); d.point(P(L / 2 - 1, 0), fill=GLASSR[2])
    d.polygon([P(-L / 2, -r), P(-L / 2 - 2, -r - 3), P(-L / 2 + 3, -r)], fill=INK); d.polygon([P(-L / 2, r), P(-L / 2 - 2, r + 3), P(-L / 2 + 3, r)], fill=INK)

def burst(seed, t0, n, x, y, spd, ang, spread, g=60.0, life=1.0):
    r = _r.Random(seed)
    return [(t0, x, y, _m.cos(a) * v, _m.sin(a) * v, g, life * r.uniform(0.6, 1.0), r.choice((1, 2, 2, 3)))
            for a, v in ((_m.radians(ang + r.uniform(-spread, spread)), spd * r.uniform(0.4, 1.0)) for _ in range(n))]

def draw_parts(d, parts, t, ramp, streak=True):
    for t0, x, y, vx, vy, g, life, sz in parts:
        u = t - t0
        if u < 0 or u > life: continue
        X, Y = x + vx * u, y + vy * u + 0.5 * g * u * u
        if streak: d.line([X - vx * 0.03, Y - (vy + g * u) * 0.03, X, Y], fill=ramp[0])
        c = ramp[2] if u < life * 0.3 else ramp[1] if u < life * 0.7 else ramp[0]
        d.rectangle([X - sz // 2, Y - sz // 2, X + sz // 2, Y + sz // 2], fill=c)

_YS, _XS = np.mgrid[0:H, 0:W]
def smoke(im, puffs, t, c=NIGHT[2], c2=None):
    """연기 (t0, x, y, r0, r1, vx, vy, life): 커지며 옅어지는 디더 원"""
    for t0, x, y, r0, r1, vx, vy, life in puffs:
        u = (t - t0) / life
        if not 0 <= u <= 1: continue
        r = r0 + (r1 - r0) * out_cubic(u); cx, cy = x + vx * u * life, y + vy * u * life
        mm = (_XS - cx) ** 2 + (_YS - cy) ** 2 < r * r
        im = dither_mask(im, mm, c, 0.75 * (1 - u) + 0.1)
        if c2: im = dither_mask(im, mm & (_YS < cy - r * 0.3), c2, 0.4 * (1 - u))
    return im

def star(d, cx, cy, r, cols=None):
    cols = cols or (GOLD[0], GOLD[1], GOLD[2])
    for k, c in zip((1.0, 0.7, 0.36), cols):
        rr = r * k; d.polygon([(cx + _m.cos(i * _m.pi / 6) * (rr if i % 2 else rr * 0.42), cy + _m.sin(i * _m.pi / 6) * (rr if i % 2 else rr * 0.42)) for i in range(12)], fill=c)

def oval_shadow(im, cx, cy, rx, ry, dn=0.6):
    return dither_mask(im, ((_XS - cx) / rx) ** 2 + ((_YS - cy) / ry) ** 2 < 1, INK, dn)

def cam(im, cx, cy, z):
    """카메라: 3배 확대 후 (cx,cy) 중심 z배 줌. z<1은 가운데 두고 둘레 어둡게"""
    cards = _CARDS[:] if 100 <= _ep() <= 106 and legacy() else []; _CARDS.clear()
    if cards:                                                                               # MD100~106: 간판을 그림에서 떼어 화면에 고정(줌으로 잘리거나 띠를 덮지 않게)
        a = np.array(im); g = Image.new("RGB", (W, H), (255, 0, 255))
        for x0, y0, x1, y1 in cards:
            g.paste(im.crop((x0, y0, x1, y1)), (x0, y0)); c = a[y0:y1, max(0, x0 - 9):max(1, x0 - 1)] if x0 > 9 else a[y0:y1, x1 + 1:x1 + 9]
            if c.shape[1]: a[y0:y1, x0:x1] = c[:, np.arange(x1 - x0) % c.shape[1]]
        _CARDS[:] = cards; out = cam2(Image.fromarray(a), cx, cy, z); out.info["cards"] = _lift(g); return out
    return cam2(im, cx, cy, z)
def cam2(im, cx, cy, z):
    cw, ch = W * S / z, H * S / z
    if z == 1: return up(im)
    if z < 1:
        big_ = up(im); out = Image.new("RGB", (W * S, H * S), NIGHT[0]); sm = big_.resize((int(W * S * z), int(H * S * z)), Image.NEAREST)
        out.paste(sm, ((W * S - sm.width) // 2, (H * S - sm.height) // 2)); return out
    x0 = clamp(cx * S - cw / 2, 0, W * S - cw); y0 = clamp(cy * S - ch / 2, 0, H * S - ch)
    x1, y1 = int(x0 + cw), int(y0 + ch); x0, y0 = int(x0), int(y0)
    pick = lambda a, b, n: np.asarray(Image.fromarray(np.arange(a, b, dtype=np.int32)[None]).resize((n, 1), Image.NEAREST))[0] // S
    ix, iy = pick(x0, x1, W * S), pick(y0, y1, H * S)
    return Image.fromarray(np.asarray(im)[iy][:, ix])

def dissolve(a, b, u):
    m = np.repeat(np.repeat(BT < u, S, 0), S, 1); A_ = np.asarray(a).copy(); A_[m] = np.asarray(b)[m]; o = Image.fromarray(A_); o.info.update(a.info if u < .5 else b.info); return o

def shake(out, t, shakes, fps=30):
    for st, n in shakes:
        k = int((t - st) * fps)
        if 0 <= k < n:
            dx, dy = ((3, -2), (-2, 2), (1, -1))[k]; o = Image.fromarray(np.roll(np.roll(np.asarray(out), dy * S, 0), dx * S, 1)); o.info.update(out.info); return o
    return out

# ---- 앱 화면 안전 영역 (사용자 지시 2026-12-24): 릴스·쇼츠의 위 메뉴, 오른쪽 버튼 줄, 아래 제목·설명 칸에 글자가 가리지 않게 ----
# 일반 릴스·쇼츠용 공식 수치는 공개된 것이 없어 안내 글들의 값보다 넉넉히 잡음: 위 252px / 아래 384px / 오른쪽 버튼 192px(y 870px부터) / 좌우 48px
SAFE_L, SAFE_T, SAFE_R, SAFE_B, SAFE_Y2, SAFE_R2 = 16, 84, 344, 512, 290, 296   # SAFE_Y2 아래로는 오른쪽 끝이 SAFE_R2
SAFE = None                      # None = MD100부터 자동으로 켬, True/False = 직접 지정
def _ep():
    n = _os.path.basename(_sys.argv[0]).replace(".py", ""); return int(n[5:]) if n.startswith("px_md") and n[5:].isdigit() else 0
# MD100~130은 자막이 맨 아래·간판이 맨 위인 옛 배치로 그려져 있다 → 그림·글자층을 통째로 LEG_DY만큼 내리고(위는 하늘 무늬로 채움) 라벨·칩은 가려지지 않는 자리로 밀어 넣는다
LEG_DY = 90
# 화면 아래까지 쓰는 장면만 그림 이동량을 따로: 편 → [(시작, 끝, 아래로, 오른쪽으로)]. 글자층(간판)은 늘 LEG_DY
LEG_PAN = {101: [(4.9, 11.9, -45, -42), (20, 25.4, 90, -30)], 104: [(6, 12.9, 80, 0), (12.9, 19.5, 42, 0)], 108: [(0, 7.9, 50, -8), (7.9, 16.9, -45, 0), (16.9, 26.8, -20, 0), (26.8, 99, 46, -8)],
           109: [(0, 5, -56, -11), (5, 8.3, -40, 0), (19, 22, -28, -18), (22, 99, 60, -20)], 111: [(12, 17.5, -43, 0)], 114: [(20, 25.5, 54, 0)], 116: [(17, 22, 58, 0)], 117: [(8, 11.5, -55, 0), (14, 17.5, -37, 0), (19, 23, -72, 0), (23, 26.5, -55, 0)],
           107: [(25.2, 99, 90, -18)], 120: [(0, 24, 84, -22), (24, 26.7, 52, -14), (26.7, 99, 84, -22)], 123: [(5, 28.5, 64, 0)], 125: [(5.5, 11, -8, -24), (11, 19, 90, -14), (19, 22, 90, -22), (22, 28.2, 46, -4), (28.2, 99, 90, -14)], 122: [(2.6, 11, 30, 0), (17, 23, 30, 0), (26, 32, 30, 0)], 128: [(2.8, 5.6, -20, 0)], 126: [(8.5, 23, 24, -10), (23, 25.5, -65, -8), (25.5, 99, 24, -10)],
           129: [(8.4, 11.6, -10, 0), (14, 22.4, -10, 0), (28.5, 31, 46, 0)], 130: [(16.8, 19.6, 70, 0)]}
_CUR, _INOV = [0.0], [False]                                                                              # 지금 그리는 초 / 글자층을 그리는 중인지
def _pan(): return next(((dy, dx) for a, b, dy, dx in LEG_PAN.get(_ep(), ()) if a <= _CUR[0] < b), (LEG_DY, 0))
_PUT, _CARDS = [[], []], []
def legacy(): return 100 <= _ep() <= 130 and SAFE is None
def _fit(x, y, w, h):
    if not legacy(): return x, y
    dy, dx = (LEG_DY, 0) if _INOV[0] else _pan(); X, Y = x, max(14 if dy > 40 else 200 - dy, min(y, SAFE_B - 29 - dy - h)); X = max(SAFE_L - dx, min(X, (SAFE_R2 if Y + h + 2 + dy > SAFE_Y2 else SAFE_R) - dx - w - 3))
    put = _PUT[_INOV[0]]
    if (X, Y) != (x, y):
        for _ in range(12):                                                                            # 밀려난 라벨끼리 겹치면 위로 쌓는다
            if not any(X < b + 2 and a < X + w + 2 and Y < d_ + 2 and c < Y + h + 2 for a, c, b, d_ in put): break
            Y -= h + 4
    put.append((X, Y, X + w, Y + h)); return X, Y
def _lift(h):
    """맨 아래에 있던 카드를 자막 바로 위로 올려 쌓는다(글자층 h)"""
    lim = SAFE_B - 31 - LEG_DY; low = sorted((c for c in _CARDS if c[3] > lim), key=lambda c: -c[3])
    if low:
        cut = [(c, h.crop(c)) for c in low]
        for c, _ in cut: h.paste((255, 0, 255), c)
        for (x0, y0, x1, y1), g in cut: h.paste(g, (x0, lim - (y1 - y0))); lim -= y1 - y0 + 1
    _CARDS.clear(); return h
def _down(im, k, fill=None, dy=LEG_DY, dx=0):
    """그림을 dy칸 아래로·dx칸 오른쪽으로(k배) 옮긴다. 빈 곳은 가장자리 8칸 무늬를 되풀이"""
    a = np.asarray(im); h_, w_ = a.shape[:2]; m = 8 * k
    t = _CUR[0]; sway = (round(11 * _math.cos(t * .52)), round(15 * _math.sin(t * .52))) if fill is None else (0, 0)   # 그림층은 늘 천천히 흐른다(멈춤 화면 방지). 간판·자막은 고정
    def idx(n, d, o=0):
        q = np.arange(n) - d * k - o; return np.where(q < 0, q % m, np.where(q >= n, n - m + (q - n) % m, q))
    o = a[idx(h_, dy, sway[0])][:, idx(w_, dx, sway[1])]
    if fill is not None and dy > 0: o[:dy * k] = fill
    return Image.fromarray(o)
def safe_on():
    if SAFE is not None: return SAFE
    return _ep() >= 100
def _hidden():
    m = np.zeros((H, W), bool); m[:SAFE_T] = m[SAFE_B:] = True; m[:, :SAFE_L] = m[:, SAFE_R:] = True; m[SAFE_Y2:, SAFE_R2:] = True; return m
def safe_check(h):
    """글자층(자홍 = 투명)이 가려지는 자리에 있으면 렌더를 멈춘다"""
    bad = (np.asarray(h) != (255, 0, 255)).any(-1) & _hidden()
    if bad.any(): y, x = np.where(bad); raise ValueError(f"글자가 앱 화면에 가려짐: x {x.min()}~{x.max()}, y {y.min()}~{y.max()} (허용 x {SAFE_L}~{SAFE_R}, y {SAFE_T}~{SAFE_B}, y {SAFE_Y2}부터 x {SAFE_R2}까지)")
def safe_view(im):
    """점검용: 앱 화면에 가려지는 자리를 어둡게 하고 버튼·제목 칸 자리를 표시(최종 영상에는 쓰지 않음)"""
    k = im.width // W; m = np.repeat(np.repeat(_hidden(), k, 0), k, 1); a = np.asarray(im).copy(); a[m] = a[m] // 3; im = Image.fromarray(a); d = ImageDraw.Draw(im); c = (150, 150, 150)
    for y in range(330, 510, 38): d.ellipse([322 * k, y * k, 342 * k, (y + 20) * k], outline=c, width=k)
    d.ellipse([16 * k, 530 * k, 34 * k, 548 * k], outline=c, width=k)
    for y, w in ((536, 90), (560, 230), (574, 180)): d.rectangle([(40 if y == 536 else 16) * k, y * k, ((40 if y == 536 else 16) + w) * k, (y + 5) * k], fill=c)
    return im

def stamp(out, h, check=True):
    """360x640 글자층 h(자홍 = 투명)를 최종 그림 위에 3배로 얹는다"""
    if check and safe_on(): safe_check(h)
    key = Image.fromarray(((np.asarray(h) != (255, 0, 255)).any(-1) * 255).astype(np.uint8)); out = out.copy(); out.paste(up(h), (0, 0), up(key)); return out

def motes(out, t, n=80):
    """옛 편용: 그림이 0.5초 넘게 그대로 있으면 멈춘 것처럼 보인다(사용자 지시 2026-12-24) → 떠다니는 먼지 도트를 늘 흘린다. 바탕이 밝으면 어둡게, 어두우면 밝게. 글자층 아래"""
    a = np.array(out)
    for i in range(n):
        q = (i * .61803) % 1; near = i % 3 == 0; v = (15 if near else 7) + q * 8
        x = int((i * 83.7 + t * v) % (W + 8)) - 4; y = int((i * 131.3 - t * v * .45 + 5 * _math.sin(t * .9 + i)) % H); w = 2 if near else 1
        if x < 0 or x + w > W or y + w > H: continue
        b = a[y * S:(y + w) * S, x * S:(x + w) * S]; m = int(b.mean()); b[:] = np.clip(b.astype(int) + ((-70 if m > 120 else 78) if near else (-44 if m > 120 else 46)), 0, 255)
    return Image.fromarray(a)

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정. fn(h, t)가 h에 그린다(새 편은 이것을 쓰고 따로 만들지 않는다)"""
    h = Image.new("RGB", (W, H), (255, 0, 255))
    if legacy(): _CARDS.clear(); _INOV[0] = True; _PUT[1].clear()
    fn(h, t); _INOV[0] = False
    if legacy(): dy, dx = _pan(); out = motes(_down(out, S, None, dy, dx), t); h = _down(_lift(h), 1, (255, 0, 255)); out = stamp(out, h, False); out.info["down"] = True; return out
    return stamp(out, h)

def hud(out, t, caps):
    """하단 자막 1줄을 최종 해상도 위에 얹음(카메라 줌과 무관하게 고정)"""
    if legacy():
        _PUT[0].clear(); _PUT[1].clear()
        if not out.info.get("down"): dy, dx = _pan(); g = out.info.get("cards"); out = motes(_down(out, S, None, dy, dx), t); out = stamp(out, _down(g, 1, (255, 0, 255)), False) if g else out
    h = Image.new("RGB", (W, H), (255, 0, 255))
    for a, b, s_, hl in caps:
        if a <= t < b: caption(h, s_, hl)
    if BRAND: brand_bar(h)
    return stamp(out, h)

ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
def _load(p):
    with _wv.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32767.0

def audio(path, T, sfx, silent=(), bgm="battle", vol=0.3):
    sr = 44100; N = int(T * sr); bg = _load(f"{ROOT}/audio/bgm/{bgm}.wav"); bg = np.tile(bg, N // len(bg) + 1)[:N] * vol
    env = np.ones(N)                                              # 배경음악은 끊지 않는다(사용자 지시 2026-12-24). silent는 옛 편 호환용으로 받기만 함
    k = int(.5 * sr); env[N - k:] *= np.linspace(1, .45, k); fx = np.zeros(N)   # 끝도 0으로 줄이지 않는다(반복 재생 때 끊겨 들림)
    for t, nm in sfx:
        s_ = _load(f"{ROOT}/audio/sfx/{nm}.wav") * (0.45 if nm == "tick" else 0.9); a = int(t * sr); b = min(N, a + len(s_))
        if a < N: fx[a:b] += s_[:b - a]
    out = np.tanh(bg * env + fx) * 0.9
    with _wv.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

# ---- 병렬 렌더: 프레임은 서로 독립(frame(t)만의 함수). 카드 번호(01, 02…)만 처음 나온 순서에 달려 있어 먼저 훑어 정한다 ----
JOBS = int(_os.environ.get("MIL_JOBS", "0")) or max(1, min(4, (_os.cpu_count() or 4) // 3))   # 다른 세션도 함께 돌리므로 최대 4
_FR = None
def _winit(path):
    global _FR
    import importlib.util, sys
    m = sys.modules.get("__mp_main__")
    if m is None or not hasattr(m, "frame"):
        sp = importlib.util.spec_from_file_location("px_episode", path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    _FR = m.frame
def _wscan(t): _NUM.clear(); _CUR[0] = t; _FR(t); return list(_NUM)
def _wframe(a): _NUM.clear(); _NUM.update(a[1]); _CUR[0] = a[0]; return _FR(a[0]).tobytes()
def frames(frame, T, fps=30, jobs=None):
    """프레임 바이트를 순서대로 내놓는다. jobs=1이거나 실행 파일의 frame이 아니면 한 줄로"""
    import sys, multiprocessing as mp
    jobs = jobs or JOBS; main = sys.modules["__main__"]; ts = [i / fps for i in range(int(T * fps))]
    if jobs < 2 or getattr(main, "frame", None) is not frame or not getattr(main, "__file__", None):
        for t in ts: _CUR[0] = t; yield frame(t).tobytes()
        return
    num = {}
    with mp.get_context("spawn").Pool(jobs, _winit, (_os.path.abspath(main.__file__),)) as p:
        if BRAND and not memorial():
            for keys in p.imap(_wscan, ts[::6], 4):
                for k in keys: num.setdefault(k, len(num) + 1)
        yield from p.imap(_wframe, [(t, num) for t in ts], 4)

def check_motion(mp4):
    """멈춤·무음 검사(사용자 지시 2026-12-24: 영상 중간에 멈추는 일이 절대 없게). 0.5초 이상 같은 화면·0.25초 이상 무음 구간 목록, 없으면 []"""
    import re
    r = _sp.run(["ffmpeg", "-hide_banner", "-nostats", "-i", mp4, "-vf", "scale=360:-1,freezedetect=n=0.0003:d=0.5", "-af", "silencedetect=n=-45dB:d=0.25", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or "Video:" not in r.stderr or "Audio:" not in r.stderr: raise RuntimeError(f"멈춤 검사를 못 돌렸다(영상·소리 확인): {mp4}\n{r.stderr[-300:]}")
    return [f"{'멈춤' if k == 'freeze' else '무음'} {float(v):.1f}초" for k, v in re.findall(r"(freeze|silence)_start: ([-0-9.]+)", r.stderr)]

def precheck(frame, T, out_dir, sfx, bgm):
    """만들기 전 검사(사용자 지시: 다 만든 뒤 고치면 낭비). 소리를 먼저 만들어 무음을 찾고, 0.5초 간격 그림만 그려 멈춘 구간을 찾는다. 미리보기·렌더 앞에서 자동 실행"""
    p = f"{out_dir}/_pre.wav"; audio(p, T, sfx, (), bgm); w = _load(p); _os.remove(p); n = int(44100 * .125); k = len(w) // n   # 모노·스테레오 모두 짧게 잘라 크기만 본다
    rms = np.sqrt((w[:k * n].reshape(k, n) ** 2).mean(1)); sec = T / k; bad = [f"무음 {i * sec:.1f}초" for i in range(k - 1) if rms[i] < .0056 and rms[i + 1] < .0056]
    P = None
    for i, f in enumerate(frames(frame, T, 2)):
        a = np.frombuffer(f, np.uint8).reshape(H * S, W * S, 3)[1::S, 1::S].astype(np.int16)
        if P is not None and np.abs(a - P).mean() / 255 < .0003: bad.append(f"멈춤 {(i - 1) / 2:.1f}초")
        P = a
    if bad: raise RuntimeError("렌더 전에 고칠 곳: " + ", ".join(bad))

def render_video(frame, T, out_dir, name, sfx, silent, bgm="battle", fps=30, only=None):
    """frame(t)→1080x1920 그림. mp4 + contact.png(0·2·5·10·20초·마지막). only=[초...]면 contact만 빠르게"""
    _os.makedirs(out_dir, exist_ok=True); picks = (0, 2, 5, 10, 20, T - 1 / fps); shots = []; early = None
    if only is not None: import px_gate; px_gate.low(); px_gate.wait("preview", 1)                       # 미리보기는 하나씩, 최종 렌더에 CPU 양보
    try: precheck(frame, T, out_dir, sfx, bgm)
    except RuntimeError as e:
        if only is None: raise
        early = e                                                                                       # 미리보기는 그림까지 보여 준 뒤 알린다
    if only is None:
        pr = _sp.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W*S}x{H*S}", "-r", str(fps), "-i", "-",
                        "-vf", "scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                        "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "16", f"{out_dir}/silent.mp4"], stdin=_sp.PIPE)
        pk = {int(round(s * fps)): s for s in picks}
        for i, f in enumerate(frames(frame, T, fps)):
            pr.stdin.write(f)
            if i in pk: shots.append((pk[i], Image.frombytes("RGB", (W * S, H * S), f)))
        pr.stdin.close()
        if pr.wait(): raise RuntimeError("ffmpeg 인코딩 실패")
        audio(f"{out_dir}/audio.wav", T, sfx, silent, bgm)
        _sp.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{out_dir}/silent.mp4", "-i", f"{out_dir}/audio.wav", "-map", "0:v", "-map", "1:a",
                 "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", f"{out_dir}/{name}.mp4"], check=True)
        _os.remove(f"{out_dir}/silent.mp4"); _os.remove(f"{out_dir}/audio.wav")
    else: shots = [(s, safe_view(frame(s)) if safe_on() else frame(s)) for s in only]
    sw, sh_ = 270, 480; sheet = Image.new("RGB", (sw * len(shots) + 10 * (len(shots) + 1), sh_ + 40), INK); dd = ImageDraw.Draw(sheet)
    for k, (s_, f) in enumerate(shots):
        sheet.paste(f.resize((sw, sh_), Image.NEAREST), (10 + k * (sw + 10), 30)); dd.text((10 + k * (sw + 10), 8), f"{s_:.1f}s", fill=CREAM[1], font=FB11)
    sheet.save(f"{out_dir}/contact.png" if only is None else f"{out_dir}/preview.png")
    if early: print("⚠", early)
    if only is None:                                                                                    # 멈추거나 소리가 끊긴 영상은 완성본 이름을 못 갖는다
        bad = check_motion(f"{out_dir}/{name}.mp4")
        if bad: _os.replace(f"{out_dir}/{name}.mp4", f"{out_dir}/{name}_불합격.mp4"); raise RuntimeError(f"{name} 불합격: {', '.join(bad)} → 그 구간의 카메라·배경·입자를 움직이게 고친 뒤 다시 렌더")

DISCLAIMER = "※ 공개 자료만 사용합니다. 이 채널은 개인 채널이며 군 공식 채널이 아닙니다."
def publish(spec_path):
    """픽셀 v2 편 마무리: 대본(specs/<ID>.json)으로 out/<ID>/upload.txt를 쓰고 mp4·contact·upload를 ../milidot_out/episodes/<ID>_<부제>/에 복사.
    upload.txt 형식은 make.py upload_text와 같다(자막 원고는 beats의 caption)."""
    import json, shutil
    s = json.load(open(spec_path, encoding="utf-8")); sid = s["id"]; od = f"{ROOT}/out/{sid}"; p = s.get("post") or {}
    tags = " ".join(s.get("tags") or []); src = "\n".join(f"- {x}" for x in s["sources"]); q = p.get("question", "")
    script = "\n".join(f"{i + 1}. {b.get('caption', '')}" for i, b in enumerate(s["beats"]))
    txt = (f"[유튜브 제목]\n{p.get('yt_title', s['title'])}\n\n[유튜브 설명]\n{p.get('body', '')}\n\n{q}\n\n출처\n{src}\n\n{DISCLAIMER}\n{tags}\n\n"
           f"[인스타 캡션]\n{p.get('insta', p.get('body', ''))}\n\n{q}\n\n{tags}\n\n[고정댓글]\n📌 {s['note']}\n출처: {' / '.join(s['sources'])}\n\n"
           f"[자막 원고]\n{script}\n\n[길이] {s.get('dur', '')}s\n")
    open(f"{od}/upload.txt", "w", encoding="utf-8").write(txt)
    bad = check_motion(f"{od}/{sid}.mp4")
    if bad: raise RuntimeError(f"{sid} 배포 중단: {', '.join(bad)}")
    pub = f"{ROOT}/../milidot_out/episodes/{sid}_{s['sub'].replace(' ', '_')}"; _os.makedirs(pub, exist_ok=True)
    for f in (f"{sid}.mp4", "contact.png", "upload.txt"): shutil.copy2(f"{od}/{f}", f"{pub}/{f}")
    return pub

# ======== MD103·MD104에서 추가: 2D 도형을 3단 명암 픽셀 스프라이트로 ========
def sprite(w, h, parts, sh=4, hi=1):
    """parts = [(도형, 램프), ...] 도형은 점 목록(다각형) 또는 ("e", 상자)(타원)·("r", 상자)(사각). 뒤에 그린 것이 위.
    각 도형마다 기본색 + 아래쪽 sh px 그림자 + 그 위 디더 띠 + 위·왼쪽 1px 하이라이트, 전체 실루엣에 INK 외곽선 → RGBA"""
    out = np.zeros((h, w, 4), np.uint8); uni = np.zeros((h, w), bool)
    ys, xs = np.mgrid[0:h, 0:w]; bt = B4[ys % 4, xs % 4]
    for shp, rp in parts:
        m = Image.new("L", (w, h)); md = ImageDraw.Draw(m)
        if shp and shp[0] == "e": md.ellipse(shp[1], fill=255)
        elif shp and shp[0] == "r": md.rectangle(shp[1], fill=255)
        else: md.polygon(shp, fill=255)
        M = np.asarray(m) > 0
        if not M.any(): continue
        low = M & ~np.roll(M, -sh, 0); band = M & ~np.roll(M, -sh * 2, 0) & (bt < 0.5)
        top = M & (~np.roll(M, hi, 0) | ~np.roll(M, hi, 1))
        out[M, :3] = rp[1]; out[band, :3] = rp[0]; out[low, :3] = rp[0]; out[top & ~low, :3] = rp[2]; out[M, 3] = 255
        edge = M & uni & ~np.roll(M, 1, 0)  # 앞 도형 윗변이 뒤 도형과 맞닿는 곳에 선
        out[edge, :3] = INK; uni |= M
    sil = np.zeros_like(uni)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): sil |= np.roll(np.roll(uni, dy, 0), dx, 1)
    e = sil & ~uni; out[e, :3] = INK; out[e, 3] = 255
    return Image.fromarray(out)

def mirror(spr): return spr.transpose(Image.FLIP_LEFT_RIGHT)

# ======== MD119·MD120에서 추가: 장면 색 수 제한 ========
def limit(im, n=18):
    """장면 그림의 색을 n개 이하로: 적게 쓰인 색을 가장 가까운 많이 쓰인 색으로 바꾼다(디더 점은 그대로 남는다)"""
    a = np.asarray(im.convert("RGB")); code = _pack(a); u = np.flatnonzero(np.bincount(code >> 8, minlength=65536)); hi = np.zeros(65536, np.int32); hi[u] = np.arange(len(u))
    cnt = np.bincount((hi[code >> 8] << 8) | (code & 255)); k = np.flatnonzero(cnt); cols = np.stack([u[k >> 8] >> 8, u[k >> 8] & 255, k & 255], 1); cnt = cnt[k]   # 정렬 없이 세기(색 순서는 예전과 같음)
    if len(cols) <= n: return im
    lut = np.zeros(len(u) << 8, np.int32); lut[k] = np.arange(len(k)); inv = lut[(hi[code >> 8] << 8) | (code & 255)]
    keep = np.argsort(-cnt)[:n]; kc = cols[keep].astype(np.int32)
    near = np.argmin(((cols[:, None, :].astype(np.int32) - kc[None]) ** 2).sum(-1), 1)
    return Image.fromarray(kc[near][inv.reshape(-1)].reshape(a.shape).astype(np.uint8))

# ======== 밀리도트 브랜드 층 (2026-12-20): 예전 편의 HUD 정체성을 v2 위에 얹음 ========
# 시리즈·부제 칩(왼쪽 위) + 조준경 로고(오른쪽 위) + 간판 = 작전 문서 카드(번호 탭·금색 모서리 괄호).
# 기본으로 켜짐(사용자 확정 2026-12-20). MIL_BRAND=0 이면 끔. 편 정보는 실행 스크립트 이름 px_mdNN → mil/specs/MDNN.json
import json as _js, sys as _sys
BRAND = _os.environ.get("MIL_BRAND", "1") != "0"
_SPEC = {}
def _spec():
    if not _SPEC:
        n = _os.path.basename(_sys.argv[0]).replace(".py", "")
        p = f"{ROOT}/mil/specs/{n.replace('px_md', 'MD')}.json"
        _SPEC.update(_js.load(open(p, encoding="utf-8")) if n.startswith("px_md") and _os.path.exists(p) else {"series": "", "sub": ""})
    return _SPEC
def memorial(): return _spec().get("series") == "그날의 기록"

def brackets(d, box, c, L=7, g=3):
    """예전 편 제목의 모서리 괄호 ⌜ ⌟ (상자 바깥 g px)"""
    x0, y0, x1, y1 = box[0] - g, box[1] - g, box[2] + g, box[3] + g
    for x, y, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([x, y, x + sx * L, y], fill=c, width=2); d.line([x, y, x, y + sy * L], fill=c, width=2)

_NUM = {}
def brand_card(im, box, title=None, ramp=CREAM):
    """작전 문서 카드: 크림 종이 + 외곽선 + 드롭 그림자 + 금색 모서리 괄호 + 번호 탭(01, 02…)"""
    d = ImageDraw.Draw(im); x0, y0, x1, y1 = box; mem = memorial()
    if legacy(): b = (max(0, int(x0) - 5), max(0, int(y0) - 5), min(W, int(x1) + 6), min(H, int(y1) + 6)); b not in _CARDS and b[3] > b[1] and _CARDS.append(b)
    d.rectangle([x0 + 3, y0 + 3, x1 + 3, y1 + 3], fill=INK)
    panel(d, box, ramp, bevel=1)
    brackets(d, box, STEEL[2] if mem else GOLD[1])
    if not mem:
        k = _NUM.setdefault(title or f"{x0},{x1}", len(_NUM) + 1); s = f"{k:02d}"
        w = int(FB11.getlength(s)) + 6; d.rectangle([x0 + 4, y0 + 4, x0 + 4 + w, y0 + 17], fill=GOLD[1], outline=INK); text(d, (x0 + 7, y0 + 5), s, INK, FB11)
    if title: text(d, ((x0 + x1) // 2, y0 + 14), title, INK, FB11, "mt")   # 제목 위치는 예전 명판과 같게(편 스크립트 배치 유지)
    return d

def crosshair(d, cx, cy, r, c):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c); d.line([cx - r - 2, cy, cx + r + 2, cy], fill=c); d.line([cx, cy - r - 2, cx, cy + r + 2], fill=c)

def brand_bar(h):
    """맨 위 띠: [시리즈] [부제]  ……  ⌖ 밀리도트 (카메라와 무관하게 고정)"""
    sp = _spec(); d = ImageDraw.Draw(h); mem = memorial(); safe = safe_on(); x, y = (SAFE_L, SAFE_T) if safe else (4, 0)   # 간판(y0≥14)과 안 겹치게 맨 위 12px 띠
    for s, bg, fg in ((sp.get("series", ""), STEEL[1] if mem else GOLD[1], INK), (sp.get("sub", ""), NIGHT[1], CREAM[1])):
        if not s: continue
        w = int(FB11.getlength(s)) + 8; d.rectangle([x, y, x + w, y + 13], fill=bg, outline=INK)
        text(d, (x + 4, y + 2), s, fg, FB11); x += w + 2
    lw = int(FB11.getlength("밀리도트")); lx = (SAFE_R if safe else W - 5) - lw
    crosshair(d, lx - 8, y + 7, 3, STEEL[2] if mem else GOLD[1]); text(d, (lx, y + 1), "밀리도트", CREAM[1], FB11)
