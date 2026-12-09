"""군사 채널 그래픽 모듈 — 270x480 네이티브 픽셀 (최종 4배 → 1080x1920)
픽셀화(고정 팔레트+디더), 배경, 지도, 궤적, 콜아웃, 게이지, 타이틀 카드, 한글 자막"""
import os, math, random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageColor

W, H, S = 270, 480, 4
FD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engine", "fonts")
F11 = ImageFont.truetype(f"{FD}/Galmuri11.ttf", 11)
FB11 = ImageFont.truetype(f"{FD}/Galmuri11-Bold.ttf", 11)
FB22 = ImageFont.truetype(f"{FD}/Galmuri11-Bold.ttf", 22)
# 하단 자막만 최종 해상도(1080x1920)에서 갈무리14로 그림(글꼴 1픽셀 = 화면 3픽셀) → 획 많은 한글도 또렷
F14 = ImageFont.truetype(f"{FD}/Galmuri14.ttf", 42)
HI = {"on": False, "ops": []}  # on이면 caption은 상자만 그리고 글자는 ops에 기록 → episodes가 4배 확대 후 hitext로 그림

def hitext(big, ops):
    d = ImageDraw.Draw(big)
    for kind, xy, s, col, sh in ops:
        if kind == "rect": d.rectangle(xy, fill=col); continue
        if kind == "g":
            f, b = sh
            for dx in range(0, b + 1, 3) if b else (0,): d.text((xy[0] + dx, xy[1]), s, font=f, fill=col, fontmode="1")  # 굵게: 3픽셀씩 겹쳐 찍기(제목은 3번)
            continue
        bold = kind == "bold"  # 강조어: 3픽셀 옆으로 한 번 더 찍어 굵게
        for dx in ((0, 3) if bold else (0,)):
            if sh: d.text((xy[0] + dx + 3, xy[1] + 3), s, font=F14, fill=sh, fontmode="1")
        for dx in ((0, 3) if bold else (0,)): d.text((xy[0] + dx, xy[1]), s, font=F14, fill=col, fontmode="1")
    return big

# 화면 글자 전부 최종 해상도로: REC 켜진 동안 갈무리11 글자는 270x480 그림에 찍지 않고 기록만 → rec_ops로 바꿔 hitext가 갈무리14로 그림
HIF = {F11: (1, False), FB11: (1, True), FB22: (2, True)}  # 글꼴 → (크기 배수, 굵게)
REC = {"on": False, "ops": []}
_draw_text = ImageDraw.ImageDraw.text
def _rec_text(self, xy, text, fill=None, font=None, *a, **kw):
    if (REC["on"] and font in HIF and fill is not None and not a and set(kw) <= {"fontmode"} and isinstance(text, str) and "\n" not in text
            and getattr(self, "_image", None) is not None and self._image.size == (W, H)):
        col = ImageColor.getrgb(fill) if isinstance(fill, str) else tuple(fill)[:3]
        REC["ops"].append((self._image, tuple(xy), text, col, font)); return
    return _draw_text(self, xy, text, fill, font, *a, **kw)
ImageDraw.ImageDraw.text = _rec_text

@lru_cache(None)
def f14(size): return ImageFont.truetype(f"{FD}/Galmuri14.ttf", size)

def rec_ops(ops, cam=None):
    """기록된 글자 → hitext 조작. cam=(x0, y0, z): 카메라 줌·흔들림을 글자 위치·크기에도 똑같이"""
    x0, y0, z = cam or (0, 0, 1); out = []
    for _, (x, y), s, col, font in ops:
        k, bold = HIF[font]; f = f14(max(8, round(42 * k * z)))
        X = (x - x0) * z * S + (font.getlength(s) * z * S - f.getlength(s)) / 2  # 폭 차이는 가운데 맞춤
        out.append(("g", (X, (y - y0) * z * S + round(k * z)), s, col, (f, round(3 * k * z) if bold else 0)))
    return out

INK = (16, 18, 12); CREAM = (240, 232, 206); GOLD = (250, 204, 72); RED = (226, 64, 48)
HUD = (150, 230, 120); CYAN = (110, 200, 230); OLV = (92, 104, 56)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.5

# 고정 팔레트: 모든 샷이 같은 색 세계를 공유 → 채널 통일감
PALETTE = np.array([
    (16, 18, 12), (30, 34, 22), (46, 52, 32), (62, 70, 40), (80, 90, 50), (100, 112, 62), (124, 136, 78), (152, 162, 100),  # 올리브 램프
    (48, 42, 34), (74, 64, 50), (104, 90, 68), (138, 122, 92), (176, 160, 122),  # 흙/카키
    (40, 42, 46), (70, 74, 80), (110, 116, 120), (160, 166, 168), (210, 212, 206), (240, 232, 206),  # 금속/흰색
    (200, 160, 70), (250, 204, 72), (240, 130, 40), (226, 64, 48), (130, 30, 26),  # 황동/불꽃
    (24, 26, 46), (40, 44, 78), (70, 66, 112), (120, 96, 140), (210, 140, 110),  # 밤하늘/여명
    (110, 200, 230), (150, 230, 120),  # HUD
], np.float32)

def quantize(rgb, strength=22, pal=None):
    pal = PALETTE if pal is None else pal
    a = np.asarray(rgb).astype(np.float32)[..., :3]; h, w, _ = a.shape
    a = a + np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None] * strength
    d = ((a[:, :, None, :] - pal[None, None]) ** 2).sum(-1)
    return pal[d.argmin(-1)].astype(np.uint8)

def shot_palette(rgba, n=40):
    """샷 고유 팔레트: 한 샷 안에서는 고정(깜빡임 방지) + 기본 팔레트의 외곽선·하이라이트색 포함"""
    a = np.asarray(rgba); m = a[..., 3] > 127
    px = a[..., :3][m].reshape(-1, 1, 3)
    if len(px) < 10: return PALETTE
    q = Image.fromarray(px.astype(np.uint8)).quantize(colors=n, method=Image.Quantize.MEDIANCUT)
    p = np.array(q.getpalette()[:n * 3]).reshape(-1, 3).astype(np.float32)
    return np.vstack([p, PALETTE[[0, 1, 18, 20, 21]]])

def pixelize(rgba, contrast=1.12, bright=1.0, pal=None, strength=14):
    a = np.asarray(rgba).astype(np.float32); alpha = a[..., 3] > 127
    rgb = ((a[..., :3] - 128) * contrast + 128) * bright
    if pal is None or isinstance(pal, str):  # 채널 포스터라이즈 + 디더: 색상(위장무늬 등)을 살리는 기본 모드
        lv = 9; h, w_ = alpha.shape
        th = np.tile(BAYER, (h // 4 + 1, w_ // 4 + 1))[:h, :w_][..., None]
        q = (np.round(np.clip(rgb, 0, 255) / 255 * lv + th) / lv * 255).clip(0, 255).astype(np.uint8)
    else:
        q = quantize(np.clip(rgb, 0, 255), strength, pal)
    out = np.zeros(a.shape, np.uint8); out[..., :3] = q; out[..., 3] = alpha * 255
    al = alpha.astype(np.uint8); grow = np.zeros_like(al)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): grow |= np.roll(np.roll(al, dy, 0), dx, 1)
    out[(grow == 1) & (al == 0)] = (16, 18, 12, 255)  # 실루엣 외곽선
    return Image.fromarray(out)

def grad(top, bottom, levels=12, w=W, h=H):
    t = np.linspace(0, 1, h)[:, None] + np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w] / levels
    t = np.clip(np.round(t * levels) / levels, 0, 1)[..., None]
    return Image.fromarray((np.array(top) * (1 - t) + np.array(bottom) * t).astype(np.uint8))

def bloom(im, thresh=225, radius=5, amount=1.0):
    a = np.asarray(im).astype(np.float32)
    b = np.where(a.max(2, keepdims=True) > thresh, a, 0)
    b = np.asarray(Image.fromarray(b.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius))).astype(np.float32)
    return Image.fromarray((a + b * amount).clip(0, 255).astype(np.uint8))

def vignette(im, k=0.4):
    a = np.asarray(im).astype(np.float32); y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return Image.fromarray((a * (1 - k * np.clip(r - 0.65, 0, 1))[..., None]).clip(0, 255).astype(np.uint8))

# ---------------- 배경 ----------------
def mountains(d, base_y, col, seed, amp=30, step=6):
    rnd = random.Random(seed); y = base_y; pts = [(0, H)]
    for x in range(0, W + step, step):
        y = base_y - abs(math.sin(x / 40 + seed) * amp) - rnd.randint(0, amp // 3)
        pts.append((x, y))
    pts.append((W, H)); d.polygon(pts, fill=col)

def bg_dawn(t=0, pan=0):
    im = grad((40, 44, 78), (210, 140, 110)); d = ImageDraw.Draw(im)
    rnd = random.Random(1)
    for _ in range(18): d.point((rnd.randint(0, W), rnd.randint(0, 120)), fill=CREAM)
    d.ellipse([180 - pan * 0.2, 160, 214 - pan * 0.2, 194], fill=(250, 204, 120))
    mountains(d, 230, (70, 66, 112), 2, 40); mountains(d, 260, (46, 52, 32), 5, 24)
    return im

def bg_night(t=0):
    im = grad((14, 16, 30), (40, 44, 78)); d = ImageDraw.Draw(im); rnd = random.Random(3)
    for k in range(50):
        x, y = rnd.randint(0, W), rnd.randint(0, 300)
        if (k + int(t * 4)) % 9: d.point((x, y), fill=CREAM if k % 4 else GOLD)
    mountains(d, 300, (30, 34, 50), 4, 30)
    return im

def bg_grid(col1=(30, 34, 22), col2=(16, 18, 12), line=(46, 52, 32)):
    im = grad(col1, col2); d = ImageDraw.Draw(im)
    for x in range(0, W, 27): d.line([x, 0, x, H], fill=line)
    for y in range(0, H, 27): d.line([0, y, W, y], fill=line)
    return im

# ---------------- 텍스트 ----------------
def ktext(d, xy, s, fill=CREAM, font=F11, shadow=INK):
    x, y = xy
    if shadow: d.text((x + 1, y + 1), s, font=font, fill=shadow, fontmode="1")
    d.text((x, y), s, font=font, fill=fill, fontmode="1")
    return font.getlength(s)

def wrap(s, font=F11, maxw=W - 28):
    out, cur = [], ""
    for ch in s:
        if ch == "\n": out.append(cur); cur = ""; continue
        if font.getlength(cur + ch) > maxw:
            cut = cur.rfind(" ")
            if cut > len(cur) * 0.5: out.append(cur[:cut]); cur = cur[cut + 1:] + ch
            else: out.append(cur); cur = ch
        else: cur += ch
    if cur: out.append(cur)
    return out

def caption(im, s, lt, hl=None, y=356, pop=True):
    if not s: return im
    hi = HI["on"]; d = ImageDraw.Draw(im)
    lines = (wrap(s, F14, (W - 28) * S) if hi else wrap(s))[:3]; h = 10 + 15 * len(lines)
    d.rectangle([6, y - 2, W - 7, y + h + 1], fill=INK); d.rectangle([8, y, W - 9, y + h - 1], fill=(28, 32, 20))
    d.line([8, y, 30, y], fill=GOLD, width=2)
    def put(x, yy, t, col=CREAM, font=F11, sh=INK):  # 글자 1조각 → 폭(저해상도 단위)
        if not hi: return ktext(d, (x, yy), t, col, font, sh)
        HI["ops"].append(("bold" if font is FB11 else "text", (x * S, yy * S + 2), t, col, sh)); return (F14.getlength(t) + (3 if font is FB11 else 0)) / S
    def block(x, yy, w):
        if hi: HI["ops"].append(("rect", [(x - 2) * S, (yy - 2) * S, (x + w + 1) * S, (yy + 13) * S], "", GOLD, None))
        else: d.rectangle([x - 2, yy - 2, x + w + 1, yy + 13], fill=GOLD)
    n = int(lt * 26); shown = 0
    for i, ln in enumerate(lines):
        part = ln[:max(0, n - shown)]; shown += len(ln); x = 14; yy = y + 5 + i * 15
        if hl and hl in part:
            a, b = part.split(hl, 1)
            x += put(x, yy, a)
            if pop and 0 <= lt - hl_t(lines, hl) < 0.3:  # 강조어 팝: 다 찍힌 순간 0.3초 금색 블록으로 반전
                block(x, yy, F14.getlength(hl) / S if hi else FB11.getlength(hl)); x += put(x, yy, hl, INK, FB11, None)
            else: x += put(x, yy, hl, GOLD, FB11)
            put(x, yy, b)
        else: put(x, yy, part)
    return im

def hl_t(lines, hl):
    """강조어가 자막에 다 찍히는 시각(초) — caption 타자 속도 26자/초와 같은 계산"""
    j = "".join(lines).find(hl); return -1 if j < 0 else (j + len(hl)) / 26

def read_time(s): return 0 if not s else 1.2 + len(s.replace(" ", "")) / 7.5

# ---------------- UI 위젯 ----------------
def series_tag(d, series, sub):
    w1 = F11.getlength(series) + 12
    d.rectangle([6, 8, 6 + w1, 24], fill=GOLD); d.text((12, 10), series, font=FB11, fill=INK, fontmode="1")
    d.rectangle([6 + w1, 8, 6 + w1 + F11.getlength(sub) + 12, 24], fill=INK)
    d.text((12 + w1, 10), sub, font=F11, fill=CREAM, fontmode="1")

def chip(d, xy, s, col=CYAN, font=FB11):
    x, y = xy; w = font.getlength(s) + 12
    d.rectangle([x - 1, y - 1, x + w + 1, y + 16], fill=INK); d.rectangle([x, y, x + w, y + 15], fill=col)
    d.rectangle([x + 1, y + 1, x + w - 1, y + 14], fill=INK); d.text((x + 6, y + 2), s, font=font, fill=col, fontmode="1")
    return w

def timer(d, t_sec, label="T+", col=RED, right=True, blink=False):
    s = f"{label}{int(t_sec // 60):02d}:{int(t_sec % 60):02d}"
    w = FB11.getlength(s) + 14; x = W - w - 6 if right else 6
    d.rectangle([x, 8, x + w, 24], fill=INK)
    if not blink or int(t_sec * 4) % 2: d.ellipse([x + 4, 13, x + 9, 18], fill=col)
    d.text((x + 12, 10), s, font=FB11, fill=col, fontmode="1")

def callout(d, anchor, label_xy, s, col=GOLD, num=None):
    ax, ay = anchor; lx, ly = label_xy; w = FB11.getlength(s) + 12
    bx = lx if lx < ax else lx - w; ex = bx + w if lx < ax else bx
    d.line([ax, ay, ex, ly + 8], fill=INK, width=3); d.line([ax, ay, ex, ly + 8], fill=col, width=1)
    d.rectangle([ax - 2, ay - 2, ax + 2, ay + 2], fill=col)
    d.rectangle([bx - 1, ly - 1, bx + w + 1, ly + 17], fill=INK); d.rectangle([bx, ly, bx + w, ly + 16], fill=col)
    d.rectangle([bx + 1, ly + 1, bx + w - 1, ly + 15], fill=INK); d.text((bx + 6, ly + 2), s, font=FB11, fill=col, fontmode="1")
    if num:
        d.rectangle([bx, ly - 15, bx + 14, ly - 1], fill=col); d.text((bx + 4, ly - 14), str(num), font=FB11, fill=INK, fontmode="1")

DEFER = {"on": False, "last": None}
def title_card(im, num, s, p=1.0):
    """챕터 카드: 번호 스텐실 + 굵은 한글 제목 (아래→위 슬라이드). DEFER 중엔 UI층에서 따로 그림(카메라 효과 미적용)"""
    if DEFER["on"]: DEFER["last"] = (num, s, p); return im
    d = ImageDraw.Draw(im); tw_ = FB22.getlength(s); x = (W - tw_) / 2; y = 52 + (1 - p) * 20
    if p <= 0: return im
    d.rectangle([x - 12, y - 6, x + tw_ + 12, y + 30], fill=INK)
    for (bx, by, sx, sy) in ((x - 12, y - 6, 1, 1), (x + tw_ + 12, y - 6, -1, 1), (x - 12, y + 30, 1, -1), (x + tw_ + 12, y + 30, -1, -1)):
        d.line([bx, by, bx + 10 * sx, by], fill=GOLD, width=2); d.line([bx, by, bx, by + 10 * sy], fill=GOLD, width=2)
    d.rectangle([x - 12, y - 22, x + 14, y - 7], fill=GOLD); d.text((x - 8, y - 21), f"{num:02d}", font=FB11, fill=INK, fontmode="1")
    d.text((x + 2, y + 2), s, font=FB22, fill=INK, fontmode="1"); d.text((x, y), s, font=FB22, fill=CREAM, fontmode="1")
    return im

def gauge(d, cx, cy, r, v, label, sub, col=RED):
    d.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], fill=INK)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(62, 70, 40), width=2)
    for k in range(9):
        a = math.radians(210 - k * 30)
        d.line([cx + math.cos(a) * (r - 3), cy - math.sin(a) * (r - 3), cx + math.cos(a) * (r - 8), cy - math.sin(a) * (r - 8)], fill=col if k >= 6 else CREAM, width=1)
    a = math.radians(210 - v * 240); d.line([cx, cy, cx + math.cos(a) * (r - 9), cy - math.sin(a) * (r - 9)], fill=col, width=2)
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=CREAM)
    d.text((cx - FB11.getlength(label) / 2, cy + 8), label, font=FB11, fill=GOLD, fontmode="1")
    d.text((cx - F11.getlength(sub) / 2, cy + r + 4), sub, font=F11, fill=CREAM, fontmode="1")

def flash(im, xy, r, t):
    """포구 화염/폭발: 원+광선+글로우"""
    if t < 0 or t > 0.35: return im
    d = ImageDraw.Draw(im); x, y = xy; k = 1 - t / 0.35; rr = r * (0.6 + 0.8 * (1 - k))
    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(240, 130, 40)); d.ellipse([x - rr * 0.6, y - rr * 0.6, x + rr * 0.6, y + rr * 0.6], fill=(250, 230, 150))
    for a in range(8):
        ang = a * math.pi / 4 + t * 3; d.line([x, y, x + math.cos(ang) * rr * 1.8, y + math.sin(ang) * rr * 1.8], fill=(250, 204, 72), width=2)
    return bloom(im, 230, 6, 1.2 * k)

def smoke(d, origin, t, seed=0, n=10, col=(176, 160, 122), up=-1):
    rnd = random.Random(seed); ox, oy = origin
    for i in range(n):
        age = t - i * 0.05
        if age < 0 or age > 1.6: continue
        r = 3 + age * 10; x = ox + rnd.uniform(-12, 12) * age + rnd.uniform(-3, 3); y = oy + up * age * 18 + rnd.uniform(-4, 4)
        shade = tuple(int(c * (1 - age * 0.25)) for c in col)
        d.ellipse([x - r, y - r, x + r, y + r], fill=shade)

# ---------------- 한반도 지도 ----------------
KOREA = [(124.3, 39.9), (125.4, 40.6), (126.0, 41.4), (127.2, 41.5), (128.2, 41.9), (129.0, 42.3), (129.7, 42.4), (130.6, 42.3),
         (129.8, 41.4), (129.3, 40.8), (128.6, 40.2), (127.6, 39.7), (127.5, 39.2), (128.0, 38.8), (128.4, 38.4), (128.6, 38.0),
         (129.0, 37.5), (129.4, 36.9), (129.5, 36.0), (129.4, 35.5), (129.1, 35.1), (128.5, 34.9), (127.8, 34.7), (127.0, 34.5),
         (126.4, 34.4), (126.2, 34.7), (126.3, 35.3), (126.6, 35.9), (126.5, 36.4), (126.2, 36.9), (126.7, 37.4), (126.4, 37.8),
         (125.7, 37.8), (125.1, 38.0), (124.9, 38.4), (125.3, 38.7), (125.1, 39.2), (124.7, 39.6)]
DMZ = [(126.1, 37.75), (126.7, 37.95), (127.2, 38.25), (127.8, 38.3), (128.35, 38.6)]

def geo(lon, lat): return (10 + (lon - 124.0) * 36, 40 + (43.0 - lat) * 40)

def korea_map(t=0, dim=False):
    im = grad((20, 26, 40), (14, 18, 30)); d = ImageDraw.Draw(im)
    for y in range(0, H, 3): d.line([0, y, W, y], fill=(18, 23, 36))  # 주사선
    for lon in range(124, 132): d.line([geo(lon, 43), geo(lon, 33)], fill=(30, 38, 58))
    for lat in range(33, 44): d.line([geo(123, lat), geo(132, lat)], fill=(30, 38, 58))
    pts = [geo(*p) for p in KOREA]
    d.polygon([(x + 2, y + 3) for x, y in pts], fill=(10, 12, 20))
    d.polygon(pts, fill=(62, 70, 40) if not dim else (46, 52, 32)); d.line(pts + [pts[0]], fill=(152, 162, 100), width=1)
    d.ellipse([geo(126.15, 33.55)[0], geo(126.15, 33.55)[1], geo(126.95, 33.2)[0], geo(126.95, 33.2)[1]], fill=(62, 70, 40))  # 제주
    for lon, lat in ((124.7, 37.95), (124.85, 37.7), (125.7, 37.65), (130.9, 37.5)):  # 백령·대청·연평·울릉 (점)
        x, y = geo(lon, lat); d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=(152, 162, 100))
    dz = [geo(*p) for p in DMZ]
    for i in range(len(dz) - 1):
        (x0, y0), (x1, y1) = dz[i], dz[i + 1]; n = int(math.hypot(x1 - x0, y1 - y0) / 3)
        for k in range(0, n, 2): d.point((x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n), fill=RED)
    return im

def dotted_arc(d, p0, p1, height, prog, col=RED, step=4, width=2):
    n = 60; pts = []
    for i in range(int(n * prog) + 1):
        u = i / n; x = p0[0] + (p1[0] - p0[0]) * u; y = p0[1] + (p1[1] - p0[1]) * u - math.sin(u * math.pi) * height
        pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        if i % 2 == 0: d.rectangle([x - width / 2, y - width / 2, x + width / 2, y + width / 2], fill=col)
    return pts[-1] if pts else p0

def radar_fan(d, origin, ang0, ang1, r, sweep, col=HUD):
    ox, oy = origin
    for k in range(4): d.arc([ox - r * (k + 1) / 4, oy - r * (k + 1) / 4, ox + r * (k + 1) / 4, oy + r * (k + 1) / 4], ang0, ang1, fill=(46, 90, 50))
    a = math.radians(ang0 + (ang1 - ang0) * sweep)
    d.line([ox, oy, ox + math.cos(a) * r, oy + math.sin(a) * r], fill=col, width=2)
    d.rectangle([ox - 3, oy - 3, ox + 3, oy + 3], fill=col)
