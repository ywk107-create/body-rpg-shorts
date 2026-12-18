"""픽셀 v2 도구 — 360x640 격자, 3배 nearest 확대(1080x1920). 안티앨리어싱·블러·그라데이션 없음.
명암은 3단계(그림자·기본·하이라이트) + 진한 외곽선, 단계 사이는 Bayer 디더. 장면당 12~18색(px.count로 확인)."""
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
    x0, y0, x1, y1 = map(int, box); x0, x1 = max(0, x0), min(W, x1); y0, y1 = max(0, y0), min(H, y1); a = np.array(im)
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
    rp = ramp if on else NIGHT
    d.rectangle([x + 2, y + 2, x + w + 2, y + 17], fill=INK); panel(d, [x, y, x + w, y + 15], rp)
    screw(d, x + 3, y + 3); text(d, (x + 5 + 1, y + 2), s, INK if on else NIGHT[2], FB11)
    return (x, y, x + w, y + 15)

def leader(d, pts, c=GOLD[1]):
    """지시선: 끝점에 점, 꺾은선 1px"""
    d.line(pts, fill=c, width=1); x, y = pts[:2]; d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=c, outline=INK)

def caption(im, s, hl=None):
    """하단 자막 1줄 (화면 맨 아래 명판형 바)"""
    d = ImageDraw.Draw(im); y = 596
    d.rectangle([8, y + 2, W - 6, y + 26], fill=INK); panel(d, [6, y, W - 8, y + 24], NIGHT, bevel=1)
    d.rectangle([6, y, 20, y + 2], fill=GOLD[1])
    x = 14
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

def count(im): return len(np.unique(np.asarray(im.convert("RGB")).reshape(-1, 3), axis=0))

# ---- 움직임 ----
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def out_back(u, k=1.70158): u -= 1; return u * u * ((k + 1) * u + k) + 1          # 등장: 살짝 넘쳤다 제자리
def in_out(u): return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2
def out_cubic(u): return 1 - (1 - u) ** 3
def in_cubic(u): return u ** 3
def step(t, fps=12): return int(t * fps) / fps                                     # 오브젝트 변형은 12fps로 끊기
