"""픽셀 v2 시험 스틸 3장 (K2 주포): 오프닝·확대 단면·엔딩 → out/px/still_*.png + contact
사용: python mil/px_stills.py   (먼저 px_bpy.py로 k2_open·k2_side 렌더)"""
import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
import numpy as np
import px
from px import W, H, INK, NIGHT, OLIVE, STEEL, CREAM, GOLD, panel, screw, text, big, sign, tag, leader, caption
OUT = "out/px"
DARK = (NIGHT[0], NIGHT[2], STEEL[1]); RUB = (INK, NIGHT[1], NIGHT[2])
RAMPS = [((149, 158, 115), OLIVE), ((69, 72, 63), DARK), ((48, 48, 48), RUB), ((160, 162, 158), STEEL),
         ((13, 20, 25), RUB), ((255, 255, 255), CREAM)]

def tank(name):
    t, sh = px.toon(Image.open(f"{OUT}/{name}_lit.png"), Image.open(f"{OUT}/{name}_alb.png"), RAMPS); return t, sh

# ---------------- 격납고 배경 ----------------
def hangar(floor_y=330):
    im = px.canvas(NIGHT[0]); d = ImageDraw.Draw(im)
    # 뒷벽: 골판 패널 (3단 세로줄)
    for x in range(0, W, 24):
        panel(d, [x, 0, x + 23, floor_y], NIGHT, bevel=1)
        for xx in (x + 8, x + 16): d.line([xx, 2, xx, floor_y - 2], fill=NIGHT[0])
    # 높은 창 띠 (바깥 빛은 디더)
    for x in range(12, W, 84):
        panel(d, [x, 196, x + 60, 232], STEEL, bevel=1)
        d.rectangle([x + 4, 200, x + 56, 228], fill=NIGHT[1])
        im = px.dither(im, [x + 4, 200, x + 57, 229], NIGHT[2], 0.5); d = ImageDraw.Draw(im)
        for xx in (x + 21, x + 39): d.line([xx, 200, xx, 228], fill=STEEL[0])
    # 천장 등 + 빛 원뿔(디더)
    for x in (60, 300):
        d.rectangle([x - 1, 0, x + 1, 176], fill=NIGHT[1])
        panel(d, [x - 14, 176, x + 14, 184], STEEL, bevel=1); d.rectangle([x - 10, 184, x + 10, 186], fill=GOLD[2])
        cone = np.zeros((H, W), bool)
        for yy in range(187, floor_y):
            w = (yy - 187) * 0.45 + 10; cone[yy, max(0, int(x - w)):min(W, int(x + w))] = True
        im = px.dither_mask(im, cone, NIGHT[2], 0.18); d = ImageDraw.Draw(im)
    # 바닥: 원근 줄눈 + 노란 안전선
    d.rectangle([0, floor_y, W, H], fill=NIGHT[1]); d.line([0, floor_y, W, floor_y], fill=INK, width=2)
    for k in range(1, 9):
        y = floor_y + int(k * k * 4.2); d.line([0, y, W, y], fill=NIGHT[0])
    for xv in range(-400, 800, 70): d.line([W // 2 + (xv - W // 2) * 0.25, floor_y, xv, H], fill=NIGHT[0])
    d.polygon([(0, 560), (W, 470), (W, 478), (0, 572)], fill=GOLD[0])
    # 소품: 상자 더미(왼쪽), 드럼통(오른쪽), 소화기함
    for bx, by, bw, bh in ((6, 270, 44, 34), (14, 238, 34, 32), (52, 286, 30, 22)):
        panel(d, [bx, by, bx + bw, by + bh], OLIVE, bevel=2); d.line([bx + 3, by + bh // 2, bx + bw - 3, by + bh // 2], fill=OLIVE[0])
        screw(d, bx + 4, by + 4)
    for dx in (300, 326):
        panel(d, [dx, 280, dx + 22, 320], STEEL, bevel=2)
        for yy in (290, 308): d.line([dx + 1, yy, dx + 21, yy], fill=STEEL[0])
    panel(d, [168, 240, 184, 262], GOLD, bevel=1); d.rectangle([172, 244, 180, 258], fill=GOLD[0])
    return im

def ground_shadow(im, sh, extra=None):
    im = px.dither_mask(im, sh, INK, 0.75)
    if extra:
        cx, cy, rx, ry = extra; ys, xs = np.mgrid[0:H, 0:W]
        m = ((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2 < 1; im = px.dither_mask(im, m, INK, 0.5)
    return im

def soldier_fg(im, x0, y0, flip=False):
    """전경: 크게 잘린 병사 어깨·철모 실루엣 (어두운 3단 명암)"""
    d = ImageDraw.Draw(im); R = (INK, NIGHT[1], OLIVE[0])
    sx = -1 if flip else 1
    body = [(x0 - 90 * sx, H), (x0 - 70 * sx, y0 + 70), (x0 + 10 * sx, y0 + 52), (x0 + 70 * sx, y0 + 80), (x0 + 96 * sx, H)]
    d.polygon(body, fill=R[1], outline=INK)
    d.line([(x0 - 66 * sx, y0 + 72), (x0 + 8 * sx, y0 + 55)], fill=R[2], width=3)  # 어깨 하이라이트
    d.polygon([(x0 - 30, y0 + 64), (x0 + 30, y0 + 64), (x0 + 20, y0 + 100), (x0 - 20, y0 + 100)], fill=INK)  # 목·옷깃 그림자
    d.ellipse([x0 - 46, y0 - 10, x0 + 46, y0 + 64], fill=R[1], outline=INK)  # 철모
    d.chord([x0 - 46, y0 + 20, x0 + 46, y0 + 64], 0, 180, fill=R[0])
    d.arc([x0 - 42, y0 - 6, x0 + 42, y0 + 60], 190, 300, fill=R[2], width=3)
    for k in range(6): d.point((x0 - 30 + k * 11, y0 + 8 + (k % 2) * 6), fill=R[2])  # 철모 망
    d.rectangle([x0 - 50, y0 + 46, x0 + 50, y0 + 54], fill=INK)
    d.line([x0 - 44, y0 + 47, x0 + 44, y0 + 47], fill=R[2])

def crate_fg(im, x0, y0):
    """전경: 화면 밖으로 잘린 큰 탄약 상자 (한 단계 어두운 올리브 3단 명암)"""
    d = ImageDraw.Draw(im); R = (INK, OLIVE[0], OLIVE[1])
    d.polygon([(x0 - 6, y0 + 10), (x0 + 30, y0 - 14), (W + 10, y0 - 14), (W + 10, y0 + 10)], fill=R[2], outline=INK)  # 윗면
    panel(d, [x0 - 6, y0 + 10, W + 10, H + 10], R, bevel=3)
    for yy in range(y0 + 40, H, 34): d.line([x0 - 4, yy, W, yy], fill=INK); d.line([x0 - 4, yy + 1, W, yy + 1], fill=R[2])
    for xx in (x0 + 4, x0 + 26): d.rectangle([xx, y0 + 12, xx + 8, H], fill=R[0])
    panel(d, [x0 + 50, y0 + 52, x0 + 96, y0 + 64], STEEL, bevel=1)  # 손잡이
    text(d, (x0 + 50, y0 + 18), "120mm", R[0], px.FB22)

# ---------------- 1) 오프닝 ----------------
def opening():
    im = hangar(330)
    t, sh = tank("k2_open"); im = ground_shadow(im, sh, (170, 420, 170, 16)); im.paste(t, (0, 22), t)
    crate_fg(im, 222, 462)
    d = sign(im, [40, 30, 280, 164], "K2 전차 주포")
    bx = big(im, (150, 92), "120", GOLD[1], scale=2, shadow=INK); text(d, (bx[2] + 4, bx[3] - 14), "mm", INK, px.FB11)
    text(d, (160, 136), "이 포탄이 장갑에 닿으면?", INK, px.FB11, "mt")
    caption(im, "120mm 포탄, 닿는 순간 무슨 일이?", "120mm")
    return im

# ---------------- 2) 확대 단면 ----------------
def cutaway():
    im = px.canvas(NIGHT[0]); d = ImageDraw.Draw(im); rnd = random.Random(3)
    # 배경: 차체 안쪽 벽 (리벳 패널·배관·경고등)
    for y in range(0, 600, 60):
        for x in range(0, W, 90): panel(d, [x, y, x + 89, y + 59], NIGHT, bevel=1); screw(d, x + 5, y + 5, NIGHT); screw(d, x + 84, y + 5, NIGHT)
    for py in (430, 446):
        d.rectangle([0, py, W, py + 10], fill=STEEL[1], outline=INK); d.line([0, py + 2, W, py + 2], fill=STEEL[2]); d.line([0, py + 8, W, py + 8], fill=STEEL[0])
        for x in range(30, W, 70): d.rectangle([x, py - 2, x + 6, py + 12], fill=STEEL[0], outline=INK)
    panel(d, [318, 120, 344, 150], STEEL, bevel=1); d.ellipse([323, 125, 339, 145], fill=GOLD[1], outline=INK); d.point((327, 129), fill=GOLD[2])
    for k in range(5): d.line([300 + k * 4, 380, 290 + k * 6, 600], fill=(NIGHT[2] if k % 2 else STEEL[0]), width=2)
    # 중경: 장갑판 단면 (바깥판·안쪽층·뒤판) + 단면 빗금
    X0, X1, Y0, Y1 = 150, 250, 110, 520
    layers = [(X0, X0 + 34, STEEL), (X0 + 34, X1 - 22, OLIVE), (X1 - 22, X1, STEEL)]
    hy = 300  # 명중 높이
    for a, b, rp in layers:
        panel(d, [a, Y0, b, Y1], rp, bevel=2)
        for k in range(Y0 - (b - a), Y1, 9): d.line([a + 2, k + (b - a) - 2, b - 2, k + 2], fill=rp[0])  # 빗금
    # 원인→결과: 앞면이 찌그러져 파이고, 뒷면이 부풀며 금이 감
    d.polygon([(X0 - 14, hy - 34), (X0 + 22, hy - 12), (X0 + 40, hy), (X0 + 22, hy + 12), (X0 - 14, hy + 34), (X0, hy)], fill=NIGHT[0], outline=INK)
    for s in (-1, 1): d.polygon([(X0, hy + s * 22), (X0 - 16, hy + s * 40), (X0 - 4, hy + s * 44), (X0 + 4, hy + s * 28)], fill=STEEL[2], outline=INK)  # 바깥으로 말린 입술
    d.polygon([(X1, hy - 44), (X1 + 22, hy - 16), (X1 + 26, hy), (X1 + 22, hy + 16), (X1, hy + 44)], fill=STEEL[1], outline=INK)
    d.line([(X1 + 2, hy - 40), (X1 + 18, hy - 14)], fill=STEEL[2], width=2)
    for k in range(6):  # 금
        a = math.radians(-70 + k * 28); d.line([X1 - 6, hy, X1 - 6 + math.cos(a) * 26, hy + math.sin(a) * 34], fill=INK)
    # 탄심(긴 화살 모양) — 왼쪽 화면 밖에서 들어와 박힘
    d.rectangle([0, hy - 6, X0 + 30, hy + 6], fill=STEEL[1], outline=INK); d.line([0, hy - 4, X0 + 26, hy - 4], fill=STEEL[2]); d.line([0, hy + 4, X0 + 26, hy + 4], fill=STEEL[0])
    d.polygon([(X0 + 30, hy - 6), (X0 + 44, hy), (X0 + 30, hy + 6)], fill=STEEL[2], outline=INK)
    for k in range(4): d.line([8 + k * 10, hy - 6, 2 + k * 10, hy + 6], fill=STEEL[0])
    # 충격 섬광(강조색) + 파편 + 먼지 연기
    for r, c in ((40, GOLD[0]), (28, GOLD[1]), (14, GOLD[2])):
        pts = [(X0 - 6 + math.cos(i * math.pi / 6) * (r if i % 2 else r * 0.45), hy + math.sin(i * math.pi / 6) * (r if i % 2 else r * 0.45)) for i in range(12)]
        d.polygon(pts, fill=c)
    for k in range(16):
        ang = math.radians(rnd.uniform(-60, 60)); dist = rnd.uniform(34, 96); x = X1 + 26 + math.cos(ang) * dist; y = hy + math.sin(ang) * dist
        sz = rnd.choice((2, 3, 4)); d.line([x - math.cos(ang) * 10, y - math.sin(ang) * 10, x, y], fill=NIGHT[2])  # 움직임 줄
        d.rectangle([x - sz, y - sz, x + sz, y + sz], fill=STEEL[1], outline=INK); d.point((x - sz + 1, y - sz + 1), fill=STEEL[2])
    smoke = np.zeros((H, W), bool); ys, xs = np.mgrid[0:H, 0:W]
    for cx, cy, r in ((X0 - 30, hy - 40, 26), (X0 - 46, hy + 30, 22), (X0 - 70, hy - 6, 18)): smoke |= (xs - cx) ** 2 + (ys - cy) ** 2 < r * r
    im = px.dither_mask(im, smoke, NIGHT[2], 0.5); im = px.dither_mask(im, smoke & (ys < hy - 30), CREAM[0], 0.25); d = ImageDraw.Draw(im)
    # 전경: 크게 잘린 바깥 장갑 모서리 두 개(화면 테두리)
    d.polygon([(0, 0), (120, 0), (64, 60), (0, 92)], fill=OLIVE[1], outline=INK); d.line([(4, 86), (60, 58), (114, 4)], fill=OLIVE[2], width=2)
    d.polygon([(W, 470), (W, 600), (250, 600)], fill=OLIVE[0], outline=INK); d.line([(W - 2, 474), (256, 598)], fill=OLIVE[1], width=2)
    # 소품 글자: 슬로 명판, 충격 게이지, 지시선 라벨(하나만 켜짐)
    s = sign(im, [196, 26, 344, 90], None, chains=False, ramp=CREAM); text(s, (206, 36), "슬로모션", INK, px.FB11)
    big(im, (270, 66), "1/1000", GOLD[1], scale=1)
    d = ImageDraw.Draw(im); panel(d, [12, 150, 112, 174], NIGHT); text(d, (18, 156), "충격", CREAM[1], px.FB11)
    d.rectangle([50, 157, 106, 167], fill=INK); d.rectangle([51, 158, 51 + 44, 166], fill=GOLD[1]); d.line([51, 158, 95, 158], fill=GOLD[2])
    leader(d, [X1 + 20, hy + 22, X1 + 18, hy + 76]); tag(im, (X1 + 12, hy + 76), "뒷면이 부푼다")
    d = ImageDraw.Draw(im); leader(d, [X0 + 8, Y0 + 30, X0 - 20, Y0 + 10], NIGHT[2]); tag(im, (X0 - 20, Y0 + 2), "장갑판", on=False, anchor="r")
    caption(im, "탄이 닿으면 장갑이 먼저 찌그러진다", "찌그러진다")
    return im

# ---------------- 3) 엔딩 ----------------
def ending():
    im = hangar(352)
    t, sh = tank("k2_side"); im = ground_shadow(im, sh, (170, 440, 175, 12)); im.paste(t, (0, 58), t)
    d = ImageDraw.Draw(im)
    # 포신 위 줄자 (길이 대비)
    y = 364; d.rectangle([180, y, 318, y + 8], fill=GOLD[1], outline=INK)
    for x in range(184, 316, 12): d.line([x, y + 1, x, y + (6 if (x // 12) % 2 else 4)], fill=INK)
    # 전경: 바닥에 세운 포탄 (크게, 아래 잘림)
    d.rectangle([30, 470, 86, H], fill=CREAM[1], outline=INK); d.rectangle([30, 470, 38, H], fill=CREAM[2]); d.rectangle([76, 470, 86, H], fill=CREAM[0])
    d.polygon([(30, 470), (58, 412), (86, 470)], fill=STEEL[1], outline=INK); d.line([(36, 466), (56, 418)], fill=STEEL[2], width=2)
    for yy in (500, 512): d.line([31, yy, 85, yy], fill=INK)
    leader(d, [86, 500, 104, 500]); tag(im, (104, 492), "지름 12cm")
    leader(d, [300, y, 300, y - 18]); tag(im, (322, y - 34), "포신 6.6m", anchor="r")
    s = sign(im, [24, 34, 336, 170], "같은 주포, 두 숫자")
    big(im, (96, 104), "12", GOLD[1], scale=2); text(s, (130, 112), "cm", INK, px.FB11)
    d2 = ImageDraw.Draw(im); d2.line([164, 104, 196, 104], fill=INK, width=3); d2.polygon([(160, 104), (168, 98), (168, 110)], fill=INK); d2.polygon([(200, 104), (192, 98), (192, 110)], fill=INK)
    big(im, (248, 104), "6.6", GOLD[1], scale=2); text(s, (290, 112), "m", INK, px.FB11)
    text(s, (180, 140), "120mm 55구경 = 포신 6.6m", INK, px.FB11, "mt")
    caption(im, "지름 12cm 탄, 길이 6.6m 포신", "6.6m")
    return im

if __name__ == "__main__":
    shots = [("opening", opening()), ("cutaway", cutaway()), ("ending", ending())]
    for n, im in shots: px.up(im).save(f"{OUT}/still_{n}.png"); print(n, "색", px.count(im))
    sheet = Image.new("RGB", (W * 3 * 2 + 40, H * 2 + 20), INK)
    for i, (_, im) in enumerate(shots): sheet.paste(im.resize((W * 2, H * 2), Image.NEAREST), (10 + i * (W * 2 + 10), 10))
    sheet.save(f"{OUT}/stills_contact.png")
