"""3D 렌더 → 픽셀아트 후처리 + 정보형 UI (콜아웃 라벨·번호 태그·게이지·챕터 카드)
python pixel_post.py raw.png out.png"""
import sys, os, json, math, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, f"{ROOT}/engine", f"{ROOT}/experiments"]
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import lib, anim, hudx
from lib import text, tw, box
from hq_demo import grad_bg, bloom, vignette, BAYER, title_card
INK, CREAM, GOLD, WARN = anim.INK, anim.CREAM, anim.GOLD, anim.WARN
CYAN = (120, 200, 230)

def pixelize(rgba, colors=28, px=1):
    a = np.asarray(rgba).astype(np.float32); alpha = a[..., 3] > 127
    rgb = Image.fromarray(a[..., :3].astype(np.uint8))
    pal_img = rgb.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = np.array(pal_img.getpalette()[:colors * 3]).reshape(-1, 3).astype(np.float32)
    h, w = alpha.shape
    noise = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None] * 28  # 순서 디더링
    x = a[..., :3] + noise
    d = ((x[:, :, None, :] - pal[None, None]) ** 2).sum(-1); q = pal[d.argmin(-1)]
    out = np.zeros((h, w, 4), np.uint8); out[..., :3] = q; out[..., 3] = alpha * 255
    # 실루엣 외곽선
    al = alpha.astype(np.uint8); grow = np.zeros_like(al)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): grow |= np.roll(np.roll(al, dy, 0), dx, 1)
    edge = (grow == 1) & (al == 0)
    out[edge] = (18, 10, 14, 255)
    return Image.fromarray(out)

def background(w, h, t=0):
    a = grad_bg(w, h, (46, 52, 34), (18, 20, 14)); im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for x in range(0, w, 36): d.line([x, 0, x, h], fill=(54, 62, 40))   # 설계도 격자
    for y in range(0, h, 36): d.line([0, y, w, y], fill=(54, 62, 40))
    for x in range(0, w, 6):
        for y in range(0, h, 6):
            if (x // 6 + y // 6) % 7 == 0: d.point((x, y), fill=(66, 74, 48))
    return im

def callout(d, anchor, label_xy, s, col, num=None):
    ax, ay = anchor; lx, ly = label_xy; k = 2
    w_ = tw(s, k) + 14; h_ = 7 * k + 10
    bx = lx if lx < ax else lx - w_
    d.line([ax, ay, lx if lx < ax else lx, ly + h_ // 2], fill=INK, width=4)
    d.line([ax, ay, lx if lx < ax else lx, ly + h_ // 2], fill=col, width=2)
    d.rectangle([ax - 3, ay - 3, ax + 3, ay + 3], fill=col); d.rectangle([ax - 1, ay - 1, ax + 1, ay + 1], fill=INK)
    d.rectangle([bx - 2, ly - 2, bx + w_ + 2, ly + h_ + 2], fill=INK); d.rectangle([bx, ly, bx + w_, ly + h_], fill=col)
    d.rectangle([bx + 2, ly + 2, bx + w_ - 2, ly + h_ - 2], fill=INK)
    text(d, bx + 7, ly + 5, s, col, k)
    if num:
        d.rectangle([bx - 2, ly - 22, bx + 18, ly - 2], fill=INK); text(d, bx + 3, ly - 19, str(num), CREAM, 2)

def gauge(d, cx, cy, r, v, label, sub):
    d.ellipse([cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3], fill=INK)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(90, 96, 70), width=3)
    for k in range(11):
        a = math.radians(210 - k * 24); x0, y0 = cx + math.cos(a) * (r - 4), cy - math.sin(a) * (r - 4)
        x1, y1 = cx + math.cos(a) * (r - 10), cy - math.sin(a) * (r - 10)
        d.line([x0, y0, x1, y1], fill=WARN if k >= 8 else CREAM, width=2)
    a = math.radians(210 - v * 240)
    d.line([cx, cy, cx + math.cos(a) * (r - 12), cy - math.sin(a) * (r - 12)], fill=WARN, width=3)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=CREAM)
    text(d, cx - tw(label, 2) // 2, cy + 12, label, GOLD, 2); text(d, cx - tw(sub) // 2, cy + 30, sub, CREAM)

if __name__ == "__main__":
    raw, out = sys.argv[1], sys.argv[2]
    pts = json.load(open(raw + ".json"))
    W, H = 360, 640
    bg = background(W, H)
    obj = pixelize(Image.open(raw).convert("RGBA"))
    bg.paste(obj, (0, 40), obj)  # 3D 렌더 합성
    bg = bloom(bg, thresh=230, radius=4, amount=0.5)
    d = ImageDraw.Draw(bg)
    off = lambda p: (p[0], p[1] + 40)
    callout(d, off(pts["rectus_femoris"]), (12, 236), "RECTUS", GOLD, 1)
    callout(d, off(pts["vastus_lateralis"]), (348, 236), "LATERALIS", GOLD, 2)
    callout(d, off(pts["vastus_medialis"]), (12, 360), "MEDIALIS", GOLD, 3)
    callout(d, off(pts["femur"]), (348, 400), "FEMUR", CYAN)
    # 슬로모 태그 + 챕터 카드
    d.rectangle([206, 100, 352, 122], fill=INK); d.rectangle([208, 102, 350, 120], fill=CYAN); d.rectangle([210, 104, 348, 118], fill=INK)
    text(d, 216, 107, "|| X-SECTION", CYAN, 2)
    bg = title_card(bg, 1, "THE 4 QUADS", None)
    d = ImageDraw.Draw(bg)
    # 하중 게이지 + 세트 표시
    gauge(d, 300, 520, 44, 0.78, "78%", "LOAD 1RM")
    text(d, 14, 470, "REPS", CREAM, 2)
    for i in range(10):
        x = 14 + i * 22; on = i < 7
        d.rectangle([x, 490, x + 18, 512], fill=INK); d.rectangle([x + 2, 492, x + 16, 510], fill=GOLD if on else (60, 64, 46))
        if on: text(d, x + 6, 498, str(i + 1)[-1], INK)
    bg = vignette(bg, 0.4)
    # 상단 HUD (기존 180 UI 2배)
    ui = Image.new("RGBA", (180, 320), (0, 0, 0, 0)); u = ImageDraw.Draw(ui)
    hudx.hud(u, 90, 100, 2, ["PUMP"]); anim.timeb(u, "SET 1")
    ui = ui.resize((360, 640), Image.NEAREST); bg.paste(ui, (0, 0), ui)
    bg.save(out); bg.resize((1080, 1920), Image.NEAREST).save(out.replace(".png", "_1080.png"))
    print("ok")
