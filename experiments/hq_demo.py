"""품질 비교 데모: (A) 현재  (B) 현재 + 후처리(2배 업스케일·외곽선·조명·글로우)  (C) 360해상도 네이티브 + 셰이딩"""
import sys, os, math, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, f"{ROOT}/engine"]
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import lib, anim, scenes, hudx
from lib import text, tw, box
INK, CREAM, GOLD, WARN = anim.INK, anim.CREAM, anim.GOLD, anim.WARN
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.5

# ---------- 후처리 도구 ----------
def epx2(im):
    """EPX/Scale2x: 픽셀아트 전용 2배 업스케일 (계단 모서리를 더 고운 픽셀로)"""
    a = np.asarray(im).astype(np.int32); h, w, _ = a.shape
    P = a; A = np.pad(a, ((1, 0), (0, 0), (0, 0)), mode="edge")[:-1]; D = np.pad(a, ((0, 1), (0, 0), (0, 0)), mode="edge")[1:]
    C = np.pad(a, ((0, 0), (1, 0), (0, 0)), mode="edge")[:, :-1]; B = np.pad(a, ((0, 0), (0, 1), (0, 0)), mode="edge")[:, 1:]
    eq = lambda x, y: np.all(x == y, axis=2)
    o = np.zeros((h * 2, w * 2, 3), np.int32)
    o[0::2, 0::2] = np.where((eq(C, A) & ~eq(C, D) & ~eq(A, B))[..., None], A, P)
    o[0::2, 1::2] = np.where((eq(A, B) & ~eq(A, C) & ~eq(B, D))[..., None], B, P)
    o[1::2, 0::2] = np.where((eq(D, C) & ~eq(D, B) & ~eq(C, A))[..., None], C, P)
    o[1::2, 1::2] = np.where((eq(B, D) & ~eq(B, A) & ~eq(D, C))[..., None], D, P)
    return Image.fromarray(o.astype(np.uint8))

def outline(im, strength=0.45):
    a = np.asarray(im).astype(np.float32); lum = a.mean(2)
    edge = np.zeros_like(lum)
    for dy, dx in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        edge = np.maximum(edge, np.abs(lum - np.roll(np.roll(lum, dy, 0), dx, 1)))
    m = (edge > 28) & (lum < np.roll(lum, 1, 0) + 1)
    a[m] *= (1 - strength)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

def light_dither(im, top=1.12, bottom=0.72, levels=6):
    a = np.asarray(im).astype(np.float32); h, w, _ = a.shape
    g = np.linspace(top, bottom, h)[:, None]
    g = g + np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w] * (1.0 / levels)
    g = np.round(g * levels) / levels
    return Image.fromarray((a * g[..., None]).clip(0, 255).astype(np.uint8))

def bloom(im, thresh=200, radius=6, amount=0.9):
    a = np.asarray(im).astype(np.float32)
    bright = np.where(a.max(2, keepdims=True) > thresh, a, 0)
    b = np.asarray(Image.fromarray(bright.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius))).astype(np.float32)
    return Image.fromarray((a + b * amount).clip(0, 255).astype(np.uint8))

def vignette(im, k=0.35):
    a = np.asarray(im).astype(np.float32); h, w, _ = a.shape
    y, x = np.mgrid[0:h, 0:w]; r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
    return Image.fromarray((a * (1 - k * np.clip(r - 0.6, 0, 1))[..., None]).clip(0, 255).astype(np.uint8))

# ---------- 네이티브 360 셰이딩 도구 ----------
def ramp(base, n=5):
    base = np.array(base, np.float32)
    dark = base * 0.35 + np.array([20, 10, 30]); light = base + (255 - base) * 0.55
    return [tuple((dark + (base - dark) * (i / (n // 2))).astype(int)) if i <= n // 2 else tuple((base + (light - base) * ((i - n // 2) / (n - 1 - n // 2))).astype(int)) for i in range(n)]

def shaded_disc(a, cx, cy, r, base, light=(-0.55, -0.65), n=5, rim=None):
    h, w, _ = a.shape; R = ramp(base, n)
    y0, y1, x0, x1 = max(0, int(cy - r - 1)), min(h, int(cy + r + 2)), max(0, int(cx - r - 1)), min(w, int(cx + r + 2))
    y, x = np.mgrid[y0:y1, x0:x1]; dx, dy = (x - cx) / r, (y - cy) / r; d2 = dx * dx + dy * dy
    m = d2 <= 1.0
    nz = np.sqrt(np.clip(1 - d2, 0, 1)); lz = 0.45
    lam = np.clip(-(dx * light[0] + dy * light[1]) * 0.8 + nz * lz, 0, 1)
    lam = lam + BAYER[(y % 4), (x % 4)] * (1.0 / n)
    idx = np.clip((lam * n).astype(int), 0, n - 1)
    pal = np.array(R)
    sub = a[y0:y1, x0:x1]
    sub[m] = pal[idx[m]]
    edge = m & (d2 > (1 - 2.2 / r) ** 2)
    sub[edge] = np.array(rim if rim else R[0])
    a[y0:y1, x0:x1] = sub

def grad_bg(w, h, top, bottom, levels=10):
    t = np.linspace(0, 1, h)[:, None] + np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w] / levels
    t = np.clip(np.round(t * levels) / levels, 0, 1)[..., None]
    return (np.array(top) * (1 - t) + np.array(bottom) * t).astype(np.uint8)

def native_microtear(t):
    W2, H2 = 360, 640
    a = grad_bg(W2, H2, (110, 24, 40), (40, 8, 20))
    rnd = random.Random(3)
    # 결합조직 섬유 질감
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for _ in range(140):
        x, y = rnd.randint(0, W2), rnd.randint(0, H2); L = rnd.randint(8, 30)
        d.line([x, y, x + L, y + rnd.randint(-3, 3)], fill=(130, 40, 56))
    a = np.asarray(im).copy()
    load = 0.5 + 0.5 * math.sin(t * 6)
    fas = []
    for _ in range(16):
        fas.append((rnd.randint(30, 330), rnd.randint(150, 600), rnd.randint(30, 46)))
    fas.sort(key=lambda f: f[1])
    for k, (fx, fy, fr) in enumerate(fas):
        fy2 = fy + load * 4 * (fy / 640)
        shaded_disc(a, fx, fy2, fr + 3, (236, 214, 196), rim=(90, 30, 40))  # 근막(perimysium)
        shaded_disc(a, fx, fy2, fr, (176, 46, 60))
        r2 = random.Random(k)
        for _ in range(int(fr * 0.45)):  # 근섬유 단면
            ang, rr = r2.uniform(0, 6.28), r2.uniform(0, fr - 7)
            shaded_disc(a, fx + math.cos(ang) * rr, fy2 + math.sin(ang) * rr, r2.randint(5, 7), (226, 92, 100), rim=(120, 26, 40))
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    # 미세손상: 빛나는 균열
    tears = [(80, 240), (190, 330), (260, 420), (120, 480), (240, 230), (170, 400)]
    for k, (x, y) in enumerate(tears):
        if t > 0.3 + k * 0.3:
            pts = [(x - 18, y - 8), (x - 6, y + 6), (x + 4, y - 4), (x + 18, y + 8)]
            d.line(pts, fill=(255, 150, 60), width=5); d.line(pts, fill=(255, 240, 200), width=2)
            for s in range(6):
                ang = random.Random(k * 10 + s).uniform(0, 6.28); rr = (t * 30 + s * 5) % 22
                d.rectangle([x + math.cos(ang) * rr, y + math.sin(ang) * rr, x + math.cos(ang) * rr + 2, y + math.sin(ang) * rr + 2], fill=(255, 220, 140))
    im = bloom(im, thresh=215, radius=7, amount=1.1)
    # 떠다니는 먼지 입자(깊이감)
    d = ImageDraw.Draw(im)
    for k in range(30):
        x = (rnd.randint(0, W2) + t * 8 * (1 + k % 3)) % W2; y = rnd.randint(0, H2)
        d.point((int(x), y), fill=(255, 200, 200)) if k % 3 else d.rectangle([int(x), y, int(x) + 1, y + 1], fill=(255, 180, 180))
    return vignette(im, 0.45)

def title_card(im, num, s, sub=None):
    """챕터 제목 카드 (자체 디자인: 국방 HUD 스타일 — 모서리 브래킷 + 스텐실 번호)"""
    d = ImageDraw.Draw(im); W2 = im.width
    k = 3; tw_ = tw(s, k); x = (W2 - tw_) // 2; y = 140
    d.rectangle([x - 18, y - 14, x + tw_ + 18, y + 7 * k + 14], fill=(22, 26, 16))
    for (bx, by, sx, sy) in ((x - 18, y - 14, 1, 1), (x + tw_ + 18, y - 14, -1, 1), (x - 18, y + 7 * k + 14, 1, -1), (x + tw_ + 18, y + 7 * k + 14, -1, -1)):
        d.line([bx, by, bx + 14 * sx, by], fill=GOLD, width=3); d.line([bx, by, bx, by + 14 * sy], fill=GOLD, width=3)
    d.rectangle([x - 18, y - 36, x + 10, y - 16], fill=GOLD); text(d, x - 12, y - 31, "%02d" % num, INK, 2)
    text(d, x, y, s, CREAM, k, (60, 20, 22))
    if sub:
        tk = 2; sw = tw(sub, tk); text(d, (W2 - sw) // 2, y + 7 * k + 24, sub, GOLD, tk, INK)
    return im

def ui_layer(spec_beat, prev_hp, lt):
    """HUD·자막은 180 해상도로 그려 2배 → 굵고 선명한 UI (레퍼런스처럼 큼직하게)"""
    ui = Image.new("RGBA", (180, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(ui)
    hudx.hud(d, spec_beat["hp"], prev_hp, lt, spec_beat["status"]); anim.timeb(d, spec_beat["time"])
    ui = hudx.caption(ui, spec_beat["say"], 9, spec_beat.get("hl"))
    return ui.resize((360, 640), Image.NEAREST)

if __name__ == "__main__":
    t = 2.2
    beat = dict(hp=80, status=["SORE"], time="SET 3", say="Under the load, muscle fibers get tiny micro-tears.", hl="micro-tears")
    ctx = dict(region="leg")
    # A 현재
    A = scenes.sc_microtear(t, ctx); dA = ImageDraw.Draw(A)
    hudx.hud(dA, 80, 100, 2, ["SORE"]); anim.timeb(dA, "SET 3"); A = hudx.caption(A, beat["say"], 9, beat["hl"])
    A = A.resize((360, 640), Image.NEAREST)
    # B 후처리만
    B = scenes.sc_microtear(t, ctx)
    B = vignette(bloom(light_dither(outline(epx2(B))), thresh=205, radius=5, amount=0.8))
    ui = ui_layer(beat, 100, 2); B.paste(ui, (0, 0), ui)
    # C 네이티브 360 + 셰이딩 + 제목카드
    C = native_microtear(t); C = title_card(C, 2, "WHY IT HURTS", "MICRO-TEARS")
    ui = ui_layer(beat, 100, 2); C.paste(ui, (0, 0), ui)
    out = Image.new("RGB", (360 * 3 + 40, 640 + 50), (14, 14, 20)); d = ImageDraw.Draw(out)
    for i, (im, lab) in enumerate(((A, "A  NOW"), (B, "B  POST-FX"), (C, "C  NATIVE 2X + SHADING"))):
        out.paste(im, (10 + i * 370, 40)); text(d, 10 + i * 370, 12, lab, GOLD, 2)
    os.makedirs(f"{ROOT}/out", exist_ok=True)
    out.save(f"{ROOT}/out/hq_compare.png")
    C.resize((1080, 1920), Image.NEAREST).save(f"{ROOT}/out/hq_C_full.png")
    print("ok")
