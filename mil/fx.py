"""옵션형 영상 효과 — 비트마다 필요한 것만 켠다.
fx = {
  "grade": "dawn|night|noon|cold|crt|archive",          # 색보정
  "weather": "snow|rain|fog|ash",                         # 날씨(원근 2겹)
  "particles": [{"type": "dust|sparks|debris|embers|shockring", "at": 1.3, "xy": (x, y), "n": 20}],
  "camera": {"punch": [(t, 0.25)], "dolly": (1.0, 1.12), "shake": [(t, 4)], "center": (x, y)},
  "slowmo": (a, b, rate),                                  # a~b초 구간을 rate배속(예: 0.25)
  "flash": [t],                                            # 임팩트 프레임(화면 전체 번쩍)
}
※ make.py가 자동으로 붙임(그날의 기록 제외): 첫 비트 강조어 순간 펀치 줌, boom·hit_crunch 효과음 순간 흔들림+번쩍
모두 생략 가능. 생략하면 효과 없음."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from ui import W, H, BAYER, INK, CREAM, GOLD, RED, chip

_BT = np.tile(BAYER + 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W]

def clamp(x, a=0, b=1): return max(a, min(b, x))

# ---------- 시간 ----------
def slowmo_map(lt, sm):
    if not sm: return lt
    a, b, r = sm; slow_len = (b - a) / r
    if lt < a: return lt
    if lt < a + slow_len: return a + (lt - a) * r
    return b + (lt - a - slow_len)

def slowmo_extra(sm):
    return 0 if not sm else (sm[1] - sm[0]) * (1 / sm[2] - 1)

def in_slowmo(lt, sm):
    return bool(sm) and sm[0] <= lt < sm[0] + (sm[1] - sm[0]) / sm[2]

# ---------- 디더 알파 합성 (픽셀 느낌 유지한 반투명) ----------
def dither_blend(base, over_rgb, alpha):
    """alpha: HxW float 0~1 → 베이어 임계로 픽셀 단위 on/off"""
    A = np.asarray(base).copy(); O = np.asarray(over_rgb)
    m = alpha > _BT
    A[m] = O[m]; return Image.fromarray(A)

# ---------- 색보정 ----------
GRADES = {
    "dawn":    dict(mul=(1.04, 0.99, 0.94), add=(6, 2, -2), sat=1.12),
    "night":   dict(mul=(0.92, 0.98, 1.08), add=(0, 2, 8), sat=0.95),
    "noon":    dict(mul=(1.03, 1.03, 0.98), add=(4, 4, 0), sat=1.1),
    "cold":    dict(mul=(0.90, 0.98, 1.10), add=(0, 4, 12), sat=0.75),
    "crt":     dict(mul=(0.70, 1.15, 0.75), add=(0, 6, 0), sat=0.6, scan=True),
    "archive": dict(mul=(1.05, 0.95, 0.78), add=(12, 6, -4), sat=0.15, grain=True),  # 그날의 기록: 바랜 기록영상 톤
}

def grade(im, name):
    if not name: return im
    g = GRADES[name]; a = np.asarray(im).astype(np.float32)
    lum = a.mean(2, keepdims=True); a = lum + (a - lum) * g["sat"]
    a = a * np.array(g["mul"]) + np.array(g["add"])
    if g.get("scan"): a[::2] *= 0.82
    if g.get("grain"):
        r = np.random.default_rng(int(a.sum()) % 9999).random(a.shape[:2])
        a += ((r > 0.97) * 30 - (r < 0.03) * 30)[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

# ---------- 날씨 (먼 층: 작고 느림 / 가까운 층: 크고 빠름) ----------
def weather(im, kind, t):
    if not kind: return im
    d = ImageDraw.Draw(im)
    if kind in ("snow", "ash"):
        col_far, col_near = ((200, 204, 210), CREAM) if kind == "snow" else ((70, 66, 60), (40, 38, 34))
        for layer, (n, sp, sz, col) in enumerate(((60, 14, 1, col_far), (24, 34, 2, col_near))):
            rnd = random.Random(10 + layer)
            for _ in range(n):
                x0, y0, ph = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(0, 6.28)
                y = (y0 + t * sp) % H; x = (x0 + math.sin(t * 1.5 + ph) * 6 + t * 4) % W
                xi, yi = int(x), int(y); e = sz - 1 + layer; d.rectangle([xi, yi, xi + e, yi + e], fill=col)
    elif kind == "rain":
        for layer, (n, sp, ln, col) in enumerate(((50, 220, 5, (110, 120, 140)), (20, 380, 10, (170, 180, 200)))):
            rnd = random.Random(20 + layer)
            for _ in range(n):
                x0, y0 = rnd.uniform(0, W), rnd.uniform(0, H)
                y = (y0 + t * sp) % H; x = (x0 - t * sp * 0.2) % W
                d.line([x, y, x - ln * 0.25, y + ln], fill=col)
    elif kind == "fog":
        y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
        alpha = 0.32 * (0.5 + 0.5 * np.sin(x / 37 + t * 0.6 + y / 23)) * np.clip((y - 120) / 260, 0, 1)
        im = dither_blend(im, Image.new("RGB", (W, H), (176, 178, 170)), alpha)
    return im

# ---------- 파티클 ----------
def particles(im, specs, t):
    if not specs: return im
    d = ImageDraw.Draw(im)
    for k, p in enumerate(specs):
        age = t - p["at"]; x0, y0 = p["xy"]; n = p.get("n", 20); rnd = random.Random(k * 31 + int(p["at"] * 10))
        if age < 0: continue
        ty = p["type"]
        if ty == "dust" and age < 2.2:  # 흙먼지: 퍼지며 옅어짐(디더)
            ov = Image.new("RGB", (W, H), (138, 122, 92)); m = Image.new("L", (W, H), 0); md = ImageDraw.Draw(m)
            for i in range(n):
                ang = rnd.uniform(math.pi, 2 * math.pi); sp = rnd.uniform(10, 40)
                x = x0 + math.cos(ang) * sp * age * 1.4; y = y0 + math.sin(ang) * sp * age * 0.5 - age * 6
                r = 3 + age * rnd.uniform(6, 12); md.ellipse([x - r, y - r, x + r, y + r], fill=int(255 * clamp(1 - age / 2.2) * 0.8))
            im = dither_blend(im, ov, np.asarray(m) / 255.0); d = ImageDraw.Draw(im)
        elif ty == "sparks" and age < 1.0:  # 불티: 포물선 낙하
            for i in range(n):
                ang = rnd.uniform(-math.pi, 0); sp = rnd.uniform(40, 120)
                x = x0 + math.cos(ang) * sp * age; y = y0 + math.sin(ang) * sp * age + 120 * age * age
                c = GOLD if age < 0.5 else (240, 130, 40)
                d.rectangle([x, y, x + 1, y + 1], fill=c)
        elif ty == "debris" and age < 1.6:  # 파편: 회전하는 검은 조각
            for i in range(n):
                ang = rnd.uniform(-math.pi * 0.95, -math.pi * 0.05); sp = rnd.uniform(30, 90)
                x = x0 + math.cos(ang) * sp * age; y = y0 + math.sin(ang) * sp * age + 90 * age * age
                s = rnd.randint(1, 3); d.rectangle([x, y, x + s, y + s], fill=(40, 38, 34))
        elif ty == "embers" and age < 3.0:  # 불씨: 위로 흩날림
            for i in range(n):
                x = x0 + rnd.uniform(-20, 20) + math.sin(age * 3 + i) * 6; y = y0 - age * rnd.uniform(20, 50)
                if int(age * 10 + i) % 4: d.point((x, y), fill=(240, 130, 40))
        elif ty == "shockring" and age < 0.6:  # 충격파 고리
            r = 8 + age * 160; k_ = 1 - age / 0.6
            d.ellipse([x0 - r, y0 - r * 0.45, x0 + r, y0 + r * 0.45], outline=CREAM if k_ > 0.5 else (176, 160, 122), width=max(1, int(3 * k_)))
    return im

# ---------- 카메라 (후처리) ----------
CAM = {"last": None}  # 마지막 카메라 변환 (x0, y0, z) — 최종 해상도 글자도 같은 위치로 옮기려고
def camera(im, cam, t):
    CAM["last"] = None
    if not cam: return im
    z = 1.0
    if "dolly" in cam: z0, z1 = cam["dolly"]; z *= z0 + (z1 - z0) * clamp(t / cam.get("dolly_t", 4.0))
    for tp, s in cam.get("punch", []):
        a = t - tp
        if 0 <= a < 0.6: z *= 1 + s * (1 - a / 0.6) ** 2 * min(1, a / 0.04)
    dx = dy = 0
    for tp, amp in cam.get("shake", []):
        a = t - tp
        if 0 <= a < 0.4:
            r = random.Random(int(t * 60)); k = amp * (1 - a / 0.4); dx += r.uniform(-k, k); dy += r.uniform(-k, k)
    if z == 1.0 and dx == 0 and dy == 0: return im
    cx, cy = cam.get("center", (W / 2, H / 2)); w, h = W / z, H / z
    x0, y0 = cx - w / 2 + dx, cy - h / 2 + dy; CAM["last"] = (x0, y0, z)
    return im.transform((W, H), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.NEAREST, fillcolor=INK)

def apply(img, fx, lt, st):
    """lt: 실제 비트 시간, st: 슬로모 반영된 장면 시간"""
    CAM["last"] = None
    if not fx: return img
    img = particles(img, fx.get("particles"), st)
    img = weather(img, fx.get("weather"), lt)
    img = camera(img, fx.get("camera"), st)
    img = grade(img, fx.get("grade"))
    for tp in fx.get("flash", []):  # 임팩트 프레임: 화면 전체가 0.1초 하얗게 번쩍
        a = st - tp
        if 0 <= a < 0.1: img = Image.blend(img.convert("RGB"), Image.new("RGB", img.size, CREAM), 0.85 * (1 - a / 0.1))
    if in_slowmo(lt, fx.get("slowmo")):
        d = ImageDraw.Draw(img); r = fx["slowmo"][2]
        chip(d, (W - 96, 30), f"|| SLOW-MO 1/{round(1 / r)}", (110, 200, 230))
    return img
