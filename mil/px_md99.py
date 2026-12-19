"""MD99 비룡 해부 (픽셀 v2, 36초) → out/MD99/MD99.mp4 + contact.png
사용: python mil/px_md99.py [--preview]   (먼저 px_bpy.py로 pkmr_side·pkmr_pod·rk_side·rk_cmp를 out/px99에 렌더)
흐름: 0~2초 간판(20km·130mm) → 실제 속도 발사 → 발사대 칸으로 줌 → 로켓 → 머리 단면 → 열영상(데이터링크→자기 눈, 동시 3표적)
→ 비궁 70mm vs 비룡 130mm → 1척에 12발 → 질문. 카메라·입자 30fps, 오브젝트 12fps 스텝."""
import math, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, INK, NIGHT, STEEL, CREAM, GOLD, SEA, HAZE, DECKR, GLASSR, HOT, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, arc_pts, point_on, rocket2d, burst, draw_parts,
                smoke, star, oval_shadow, waves)
FPS, T = 30, 36.0
SRC, OUT = "out/px99", "out/MD99"
RAMPS = [((174, 177, 181), HAZE), ((111, 114, 117), DECKR), ((48, 50, 52), (INK, DECKR[0], DECKR[1])), ((80, 82, 85), (INK, DECKR[0], DECKR[1])),
         ((229, 226, 215), CREAM), ((238, 238, 234), CREAM), ((39, 84, 111), GLASSR), ((63, 111, 130), GLASSR), ((194, 173, 79), GOLD)]

def shot(n):
    t, sh = px.toon(Image.open(f"{SRC}/{n}_lit.png"), Image.open(f"{SRC}/{n}_alb.png"), RAMPS)
    return t, sh, json.load(open(f"{SRC}/{n}_anchors.json"))
SIDE, POD, RK, CMP = shot("pkmr_side"), shot("pkmr_pod"), shot("rk_side"), shot("rk_cmp")

def paste(im, s, dx, dy, shadow=0.75):
    t, sh, _ = s
    m = np.roll(np.roll(sh, dy, 0), dx, 1); im = px.dither_mask(im, m, INK, shadow); im.paste(t, (dx, dy), t); return im

def A(s, k, dx=0, dy=0): x, y = s[2][k]; return (x + dx, y + dy)

# ---------------- 배경: 작업 갑판(벽 패널·바닥·소품) ----------------
def workshop(fy=410):
    im = px.canvas(NIGHT[0]); d = ImageDraw.Draw(im)
    for y in range(0, fy, 56):
        for x in range(0, W, 90): panel(d, [x, y, x + 89, y + 55], NIGHT, bevel=1); screw(d, x + 5, y + 5, NIGHT); screw(d, x + 84, y + 5, NIGHT)
    for py_ in (300, 314):  # 배관
        d.rectangle([0, py_, W, py_ + 8], fill=STEEL[1], outline=INK); d.line([0, py_ + 2, W, py_ + 2], fill=STEEL[2])
        for x in range(26, W, 64): d.rectangle([x, py_ - 2, x + 5, py_ + 10], fill=STEEL[0], outline=INK)
    panel(d, [300, 196, 336, 250], STEEL, bevel=1); d.rectangle([306, 204, 330, 214], fill=GOLD[1], outline=INK); d.rectangle([306, 222, 330, 242], fill=INK)  # 배전함
    for x in (60, 300):  # 천장등 + 빛 원뿔
        d.rectangle([x - 12, 0, x + 12, 8], fill=STEEL[1], outline=INK); d.rectangle([x - 8, 8, x + 8, 10], fill=GOLD[2])
        cone = np.zeros((H, W), bool)
        for yy in range(11, fy):
            w = (yy - 11) * 0.38 + 8; cone[yy, max(0, int(x - w)):min(W, int(x + w))] = True
        im = px.dither_mask(im, cone, NIGHT[2], 0.16); d = ImageDraw.Draw(im)
    d.rectangle([0, fy, W, H], fill=NIGHT[1]); d.line([0, fy, W, fy], fill=INK, width=2)
    for k in range(1, 9): y = fy + int(k * k * 3.4); d.line([0, y, W, y], fill=NIGHT[0])
    for xv in range(-400, 800, 70): d.line([W // 2 + (xv - W // 2) * 0.25, fy, xv, H], fill=NIGHT[0])
    d.polygon([(0, 556), (W, 500), (W, 508), (0, 568)], fill=GOLD[0])
    for bx, by, bw, bh in ((6, fy - 52, 50, 52), (14, fy - 84, 36, 32)):  # 캐니스터 상자 더미
        panel(d, [bx, by, bx + bw, by + bh], HAZE, bevel=2); d.line([bx + 3, by + bh // 2, bx + bw - 3, by + bh // 2], fill=HAZE[0]); screw(d, bx + 4, by + 4, HAZE)
    for dx, dy in ((14, fy + 40),):  # 바닥 앞쪽 공구 수레
        panel(d, [dx, dy, dx + 64, dy + 26], GOLD, bevel=2); d.rectangle([dx + 6, dy + 6, dx + 58, dy + 10], fill=GOLD[0])
        for wx in (dx + 10, dx + 54): d.ellipse([wx - 5, dy + 24, wx + 5, dy + 34], fill=INK)
        d.line([dx + 64, dy + 2, dx + 78, dy - 14], fill=STEEL[1], width=2)
    return im

def canister_fg(im, side="both"):
    """전경: 크게 잘린 발사 캐니스터 테두리(화면 모서리)"""
    d = ImageDraw.Draw(im); R = (INK, HAZE[0], HAZE[1])
    if side in ("both", "tl"):
        d.polygon([(0, 0), (150, 0), (150, 14), (14, 14), (14, 120), (0, 120)], fill=R[1], outline=INK); d.line([(2, 118), (2, 2), (148, 2)], fill=R[2], width=2)
        screw(d, 8, 8, HAZE)
    if side in ("both", "br"):
        d.polygon([(W, 450), (W, 600), (230, 600), (230, 586), (W - 14, 586), (W - 14, 450)], fill=R[1], outline=INK); d.line([(232, 588), (W - 16, 588), (W - 16, 452)], fill=R[2], width=2)
        screw(d, W - 8, 594, HAZE)

def wave_fg(im, t):
    """전경: 화면 아래 크게 잘린 파도 마루 + 부표"""
    d = ImageDraw.Draw(im); ph = step(t, 12) * 2.0
    for x0, base, amp, flip in ((-40, 560, 46, 1), (200, 590, 34, -1)):
        pts = [(x0 + k * 10, base - amp * max(0, math.sin(k * 0.35 + ph * flip)) ** 1.5) for k in range(0, 22)]
        d.polygon(pts + [(x0 + 210, H), (x0, H)], fill=SEA[0], outline=INK)
        d.line(pts[2:9], fill=SEA[2], width=2)
    bx, by = 312, 520 + int(3 * math.sin(step(t, 12) * 3))
    d.polygon([(bx - 16, by + 30), (bx - 10, by - 4), (bx + 10, by - 4), (bx + 16, by + 30)], fill=GOLD[0], outline=INK); d.line([(bx - 8, by), (bx - 12, by + 28)], fill=GOLD[1], width=2)
    d.rectangle([bx - 3, by - 22, bx + 3, by - 4], fill=DECKR[1], outline=INK); d.rectangle([bx - 4, by - 28, bx + 4, by - 22], fill=GOLD[2] if int(t * 2) % 2 else GOLD[0], outline=INK)
    d.rectangle([bx - 18, by + 12, bx + 18, by + 16], fill=CREAM[1], outline=INK)

def foam(im, x0, x1, y, t, dn=0.5):
    """선체 물선 거품(디더)"""
    im = px.dither(im, [x0, y - 3, x1, y + 4], CREAM[0], dn)
    d = ImageDraw.Draw(im)
    for k in range(6): xx = x0 + (k * 53 + int(t * 40)) % max(1, (x1 - x0)); d.line([xx, y + 2, xx + 6, y + 2], fill=CREAM[1])
    return im

# ---------------- 1) 발사 (실제 속도) ----------------
HY1, SDY = 300, 44
FIRE = 2.4
CELL1 = A(SIDE, "c5", 0, SDY); TGT1 = (346, HY1 - 3)
PATH1 = arc_pts((CELL1[0], CELL1[1] - 4), TGT1, 210, 60)
SPARK1 = burst(11, FIRE, 24, CELL1[0], CELL1[1], 160, -110, 40, 120, 0.6)
SMOKE1 = [(FIRE + i * 0.04, CELL1[0] + i * 3, CELL1[1] - 6 - i * 10, 6, 26 + i * 3, -10 - i * 2, -8, 1.8) for i in range(6)]
BG1 = px.seascape(HY1)

def boat_far(d, x, y, s=1.0, c=SEA[0], hot=None):
    """먼 수평선의 작은 배 실루엣"""
    d.polygon([(x - 10 * s, y), (x + 12 * s, y), (x + 9 * s, y + 4 * s), (x - 8 * s, y + 4 * s)], fill=c, outline=INK)
    d.rectangle([x - 4 * s, y - 5 * s, x + 3 * s, y], fill=c, outline=INK)
    if hot: d.rectangle([x - 8 * s, y + 1, x - 5 * s, y + 3 * s], fill=hot)

def launch(t):
    im = BG1.copy(); d = ImageDraw.Draw(im); ts = step(t); waves(d, HY1, t)
    boat_far(d, *TGT1, 1.2)
    bob = int(round(1.5 * math.sin(ts * 2.4))); kick = 2 if FIRE <= ts < FIRE + 0.25 else 0  # 발사 순간 배가 눌림
    im = paste(im, SIDE, 0, SDY + bob + kick); im = foam(im, 28, 336, 392 + SDY - 40 + bob, t)
    im = px.dither(im, [0, 392 + SDY - 40 + bob, 40, 398 + SDY - 40], CREAM[0], 0.35); d = ImageDraw.Draw(im)
    # 궤적: 로켓 위치까지 점선, 4.2초 이후 표적까지 이어짐
    u = 0.55 * out_cubic(seg(t, FIRE, FIRE + 0.9)); full = seg(t, 3.4, 4.4)
    if t >= FIRE: dotted(d, PATH1, max(u, full), GOLD[1], 3, 3, t * 20 if t > 4.4 else 0)
    if FIRE <= t < FIRE + 0.95:
        x, y, a = point_on(PATH1, u); k = 1 - 0.6 * seg(t, FIRE, FIRE + 0.95)
        rocket2d(d, x, y, 22 * k, 5 * k, a, flame=True, t=t)
    if FIRE <= t < FIRE + 0.2: star(d, CELL1[0], CELL1[1] - 4, 30 * (1 - seg(t, FIRE, FIRE + 0.2) * 0.5))
    draw_parts(d, SPARK1, t, GOLD); im = smoke(im, SMOKE1, t, SEA[2], CREAM[0]); d = ImageDraw.Draw(im)
    if t >= 4.4:  # 표적 괄호 + 거리 칩
        b = out_back(seg(t, 4.4, 4.7)); r = int(10 + 8 * (1 - b))
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = TGT1[0] + sx * r, TGT1[1] + sy * r * 0.8; d.line([cx, cy, cx - sx * 4, cy], fill=GOLD[2]); d.line([cx, cy, cx, cy - sy * 4], fill=GOLD[2])
    if t >= 3.6: x, y, _ = point_on(PATH1, 0.62); chip(im, (int(x) - 26, int(y) - 22), "약 20km")
    if t >= FIRE + 0.3: chip(im, (CELL1[0] - 6, CELL1[1] - 44), "130mm")
    wave_fg(im, t)
    # 간판: 위에서 내려와 넘침 + 숫자 카운터
    y = int(-8 + 8 * out_back(seg(ts, 0.0, 0.3)))
    s = sign(im, [30, 26 + y, 330, 156 + y], "비룡 (130mm 유도로켓)")
    n = 20; bx = big(im, (150, 88 + y), f"{n}", GOLD[1], scale=3); text(s, (bx[2] + 6, bx[3] - 16), "km", INK, px.FB11)
    text(s, (260, 72 + y), "밖의 배를", INK, px.FB11, "mt"); text(s, (260, 90 + y), "혼자 찾아간다?", INK, px.FB11, "mt")
    if t > 1.5: text(s, (180, 134 + y), "쏘고 나면 스스로 표적을 찾는 로켓", INK, px.FB11, "mt")
    return im

# ---------------- 2) 로켓 전체 (작업 갑판) ----------------
WS = workshop(410); RDY = 58
def whole(t):
    im = WS.copy(); ts = step(t)
    im = oval_shadow(im, 180, 412, 170, 8, 0.5); im = paste(im, RK, 0, RDY)
    d = ImageDraw.Draw(im); y = int(-150 + 150 * out_back(seg(ts, 6.6, 7.2)))
    s = sign(im, [30, 34 + y, 330, 150 + y], "비룡 한 발")
    n = int(130 * out_cubic(seg(t, 6.9, 7.9))); bx = big(im, (150, 92 + y), f"{n}", GOLD[1], scale=3); text(s, (bx[2] + 6, bx[3] - 16), "mm", INK, px.FB11)
    text(s, (262, 84 + y), "지름", INK, px.FB11, "mt")
    hx, hy_ = A(RK, "head", 0, RDY); tx, _ = A(RK, "tail", 0, RDY)
    if ts >= 7.6:  # 길이 줄자
        L = out_cubic(seg(ts, 7.6, 8.4)); x1 = tx + int((hx - tx) * L); yy = hy_ + 34
        d.rectangle([tx, yy, x1, yy + 6], fill=GOLD[1], outline=INK)
        for x in range(tx + 4, x1 - 2, 10): d.line([x, yy + 1, x, yy + (4 if (x // 10) % 2 else 3)], fill=INK)
        if L >= 1: chip(im, ((tx + hx) // 2, yy + 12), "길이 3m 넘게", anchor="m")
    if ts >= 8.4:
        d = ImageDraw.Draw(im); leader(d, [hx - 6, hy_ - 4, hx - 30, hy_ - 60]); tag(im, (hx - 30, hy_ - 76), "머리 = 눈", anchor="r")
    canister_fg(im)
    return im

# ---------------- 3) 머리 단면 (확대) ----------------
CY, R3 = 330, 74
def head_cut(t):
    im = WS.copy(); d = ImageDraw.Draw(im); ts = step(t)
    im = oval_shadow(im, 150, 470, 190, 10, 0.55); d = ImageDraw.Draw(im)
    for x in (60, 230): panel(d, [x - 14, CY + R3, x + 14, 468], DECKR, bevel=2)  # 받침
    # 몸통(왼쪽 화면 밖에서) + 머리 덮개 + 탐색기 창(돔)
    x0, x1, xn = -10, 236, 296
    d.rectangle([x0, CY - R3, x1, CY + R3], fill=CREAM[1], outline=INK); d.rectangle([x0, CY - R3 + 2, x1, CY - R3 + 12], fill=CREAM[2]); d.rectangle([x0, CY + R3 - 16, x1, CY + R3 - 2], fill=CREAM[0])
    d.polygon([(x1, CY - R3), (xn, CY - R3 * 0.62), (xn, CY + R3 * 0.62), (x1, CY + R3)], fill=CREAM[1], outline=INK)
    d.polygon([(x1, CY + R3), (xn, CY + R3 * 0.62), (xn, CY + R3 * 0.5), (x1, CY + R3 - 16)], fill=CREAM[0])
    d.rectangle([150, CY - R3, 158, CY + R3], fill=GOLD[1], outline=INK)  # 띠
    for s_ in (-1, 1): d.polygon([(178, CY + s_ * R3), (206, CY + s_ * (R3 + 26)), (214, CY + s_ * (R3 + 26)), (204, CY + s_ * R3)], fill=DECKR[1], outline=INK)  # 조종날개
    dome = [xn - 30, CY - R3 * 0.62, xn + 44, CY + R3 * 0.62]; d.chord(dome, 270, 90, fill=GLASSR[1], outline=INK); d.arc([dome[0] + 6, dome[1] + 6, dome[2] - 6, dome[3] - 6], 290, 340, fill=GLASSR[2], width=3)
    # 잘라낸 창: 안쪽이 보인다 (열리는 데 12fps 스텝)
    op = out_back(seg(ts, 10.8, 11.6))
    if op > 0:
        cx0, cx1 = 172, 300; cy0, cy1 = CY - int(R3 * 0.5 * op), CY + int(R3 * 0.5 * op)
        d.rectangle([cx0, cy0, cx1, cy1], fill=NIGHT[0], outline=INK)
        im = px.dither(im, [cx0 + 1, cy0 + 1, cx1, cy0 + 8], NIGHT[2], 0.5); d = ImageDraw.Draw(im)
        for k in range(cx0 - 20, cx1, 8): d.line([max(cx0, k), cy0 - 1, min(cx1, k + 6), cy0 - 1], fill=INK)  # 단면 빗금 테두리
        if op > 0.6:
            # 적외선 카메라(짐벌) — 렌즈가 오른쪽(앞)을 봄. 모양은 원리 설명용 단순화
            gx, gy = 268, CY; gw = int(8 * math.sin(step(t, 12) * 2.0))
            d.ellipse([gx - 22, gy - 22, gx + 22, gy + 22], outline=STEEL[1], width=2)
            panel(d, [gx - 16, gy - 12 + gw, gx + 12, gy + 12 + gw], HAZE, bevel=1); d.rectangle([gx + 12, gy - 8 + gw, gx + 20, gy + 8 + gw], fill=INK)
            d.ellipse([gx + 13, gy - 6 + gw, gx + 21, gy + 6 + gw], fill=GLASSR[2], outline=INK)
            for k in range(3):  # 전자 기판 + 선
                panel(d, [184 + k * 22, CY - 26, 202 + k * 22, CY + 26], (INK, (40, 70, 44), (80, 120, 70)), bevel=1)
                for yy in range(CY - 18, CY + 20, 8): d.point((188 + k * 22, yy), fill=GOLD[2])
            d.line([(250, CY), (246 - 2, CY), (246, CY + 20), (180, CY + 20)], fill=GOLD[1])
    # 열(적외선)이 돔으로 들어옴: 오른쪽에서 물결선이 다가옴
    if ts >= 12.4:
        for k in range(4):
            xx = W + 10 - ((t - 12.4) * 70 + k * 20) % 90;
            for yy in range(CY - 30, CY + 32, 4): d.point((int(xx + 3 * math.sin(yy * 0.4)), yy), fill=GOLD[2] if k % 2 else GOLD[1])
    if ts >= 11.6: d = ImageDraw.Draw(im); leader(d, [262, CY - 18, 240, CY - 120]); tag(im, (240, CY - 136), "적외선 영상탐색기", anchor="r")
    if ts >= 12.6: d = ImageDraw.Draw(im); leader(d, [xn + 20, CY + 30, xn + 10, CY + 120], GOLD[1]); tag(im, (W - 6, CY + 120), "열을 영상으로", anchor="r")
    canister_fg(im, "tl")
    y = int(-120 + 120 * out_back(seg(ts, 10.4, 10.9)))
    s = sign(im, [150, 30 + y, 344, 104 + y], None, chains=False); text(s, (166, 44 + y), "머리를 열어 보면", INK, px.FB11); text(s, (166, 66 + y), "카메라가 있다", INK, px.FB22)
    return im

# ---------------- 4) 열영상 (탐색기가 본 화면) ----------------
HY4 = 330; BOATS = [(78, HY4 + 6, 1.6), (190, HY4 + 2, 1.15), (292, HY4 + 8, 1.9)]
def hot_boat(d, x, y, s, kind):
    c1, c2 = HOT[1], HOT[2]
    if kind == 0:  # 공기부양정형(둥근 치마 + 프로펠러 덮개) — 단순화
        d.rounded_rectangle([x - 18 * s, y - 2 * s, x + 18 * s, y + 6 * s], radius=int(4 * s), fill=c1, outline=INK)
        d.rectangle([x - 8 * s, y - 9 * s, x + 6 * s, y - 2 * s], fill=c1, outline=INK); d.ellipse([x - 20 * s, y - 14 * s, x - 10 * s, y - 2 * s], outline=c2, width=2)
        d.rectangle([x - 16 * s, y - 1, x - 10 * s, y + 4 * s], fill=c2)
    else:  # 고속정형
        d.polygon([(x - 18 * s, y - 2 * s), (x + 20 * s, y - 2 * s), (x + 14 * s, y + 5 * s), (x - 16 * s, y + 5 * s)], fill=c1, outline=INK)
        d.rectangle([x - 6 * s, y - 10 * s, x + 6 * s, y - 2 * s], fill=c1, outline=INK); d.rectangle([x - 16 * s, y, x - 9 * s, y + 4 * s], fill=c2)
def thermal(t):
    im = Image.new("RGB", (W, H), INK); ts = step(t)
    im = px.dither(im, [0, HY4 - 60, W, HY4], HOT[0], 0.12); im = px.dither(im, [0, HY4, W, H], HOT[0], 0.2); d = ImageDraw.Draw(im)
    d.line([0, HY4, W, HY4], fill=HOT[0])
    d.polygon([(0, HY4), (30, HY4 - 14), (80, HY4 - 10), (120, HY4 - 22), (170, HY4 - 8), (200, HY4)], fill=HOT[0], outline=INK)  # 먼 해안(식은 땅)
    d.polygon([(250, HY4), (290, HY4 - 12), (340, HY4 - 16), (W, HY4 - 6), (W, HY4)], fill=HOT[0], outline=INK)
    for k in range(5): d.rectangle([30 + k * 70, HY4 - 30 - k % 2 * 8, 33 + k * 70, HY4 - 27 - k % 2 * 8], fill=HOT[1])  # 먼 불빛
    for y in range(HY4 + 10, 560, 14):
        for x in range(int((t * 18 + y * 7) % 40) - 40, W, 40): d.line([x, y, x + 8 + (y - HY4) // 20, y], fill=HOT[0])
    jx = int(3 * math.sin(t * 7)) if ts < 18.0 else 0  # 데이터링크 구간은 살짝 흔들리며 찾는 중
    for i, (x, y, s) in enumerate(BOATS): hot_boat(d, x + jx, y, s, 0 if i == 0 else 1)
    # HUD: 가운데 십자, 모서리 괄호, 상태 칩
    cx, cy = W // 2, HY4
    d.line([cx - 10, cy, cx - 3, cy], fill=HOT[1]); d.line([cx + 3, cy, cx + 10, cy], fill=HOT[1]); d.line([cx, cy - 10, cx, cy - 3], fill=HOT[1]); d.line([cx, cy + 3, cx, cy + 10], fill=HOT[1])
    for sx, sy in ((14, 170), (W - 14, 170), (14, 520), (W - 14, 520)):
        d.line([sx, sy, sx + (10 if sx < 100 else -10), sy], fill=HOT[1], width=2); d.line([sx, sy, sx, sy + (10 if sy < 300 else -10)], fill=HOT[1], width=2)
    chip(im, (20, 180), "IR", HOT)
    if ts < 18.0:
        chip(im, (W - 20, 180), "중간: 함정 데이터링크", anchor="r")
        bl = int(t * 4) % 2; d = ImageDraw.Draw(im)
        for k in range(3): d.arc([W - 64 - k * 6, 206 - k * 6, W - 52 + k * 6, 218 + k * 6], 200, 340, fill=GOLD[2] if (bl or k == 0) else GOLD[0])
        u = out_cubic(seg(t, 15.6, 17.4)); mx, my = 200 + (BOATS[0][0] - 200) * u, 250 + (BOATS[0][1] - 250) * u  # 받은 위치 표시가 표적 쪽으로
        d.polygon([(mx, my - 6), (mx + 6, my), (mx, my + 6), (mx - 6, my)], outline=GOLD[1]); text(d, (mx + 8, my - 16), "받은 위치", GOLD[1], px.FB11)
    else:
        chip(im, (W - 20, 180), "끝: 자기 눈", anchor="r")
    d = ImageDraw.Draw(im)
    for i, t0 in enumerate((18.0, 20.4, 20.8)):
        if ts < t0: continue
        x, y, s = BOATS[i]; b = out_back(seg(ts, t0, t0 + 0.4)); r = int((24 * s) * (2.2 - 1.2 * b))
        c = GOLD[1] if i == 0 or ts >= 20.4 else GOLD[1]
        d.rectangle([x - r, y - r * 0.7, x + r, y + r * 0.6], outline=c, width=2)
        text(d, (x - r, y - r * 0.7 - 15), f"{i + 1}번 탄", GOLD[2], px.FB11)
    # 전경: 탐색기 창 테두리(크게 잘린 원 가장자리)
    ring = ((px._XS - W / 2) ** 2 / (W * 0.62) ** 2 + (px._YS - 340) ** 2 / (H * 0.5) ** 2) > 1
    im = px.dither_mask(im, ring, DECKR[0], 1.01); im = px.dither_mask(im, ring & ~(((px._XS - W / 2) ** 2 / (W * 0.66) ** 2 + (px._YS - 340) ** 2 / (H * 0.53) ** 2) > 1), DECKR[1], 1.01)
    if ts >= 20.4:
        y = int(-120 + 120 * out_back(seg(ts, 20.4, 20.9)))
        s = sign(im, [60, 34 + y, 300, 140 + y], "동시에")
        n = 1 + int(2 * out_cubic(seg(t, 20.4, 21.0))); bx = big(im, (150, 92 + y), f"{n}", GOLD[1], scale=3); text(s, (bx[2] + 6, bx[3] - 16), "표적", INK, px.FB11)
    return im

# ---------------- 5) 비궁 70mm vs 비룡 130mm ----------------
def compare(t):
    im = WS.copy(); ts = step(t); CDY = 64
    im = oval_shadow(im, 176, 412, 176, 10, 0.45); im = paste(im, CMP, 0, CDY); d = ImageDraw.Draw(im)
    y = int(-160 + 160 * out_back(seg(ts, 23.0, 23.6)))
    s = sign(im, [20, 30 + y, 340, 168 + y], "굵기 비교 (지름)")
    a = int(70 * out_cubic(seg(t, 23.4, 24.2))); b = int(130 * out_cubic(seg(t, 24.4, 25.4)))
    bx = big(im, (88, 100 + y), f"{a}", GOLD[1], scale=2); text(s, (bx[2] + 2, bx[3] - 14), "mm", INK, px.FB11); text(s, (88, 128 + y), "비궁", INK, px.FB11, "mt")
    d2 = ImageDraw.Draw(im); d2.line([150, 100 + y, 186, 100 + y], fill=INK, width=3); d2.polygon([(192, 100 + y), (182, 93 + y), (182, 107 + y)], fill=INK)
    bx = big(im, (252, 100 + y), f"{b}", GOLD[1], scale=2); text(s, (bx[2] + 2, bx[3] - 14), "mm", INK, px.FB11); text(s, (252, 128 + y), "비룡", INK, px.FB11, "mt")
    if ts >= 25.8: text(s, (180, 146 + y), "굵기 거의 2배", INK, px.FB11, "mt")
    d = ImageDraw.Draw(im)
    if ts >= 24.0: bh = A(CMP, "bg_top", 0, CDY); leader(d, [bh[0], bh[1] - 2, bh[0] - 20, bh[1] + 50], GOLD[1] if ts < 25.0 else NIGHT[2]); tag(im, (bh[0] - 20, bh[1] + 50), "비궁 70mm", on=ts < 25.0, anchor="r")
    if ts >= 25.0: d = ImageDraw.Draw(im); th = A(CMP, "by_top", 40, CDY); leader(d, [th[0], th[1] - 2, th[0] + 10, th[1] - 40]); tag(im, (th[0] - 4, th[1] - 56), "비룡 130mm")
    canister_fg(im, "br")
    return im

# ---------------- 6) 1척에 12발 ----------------
BG6 = px.seascape(250, seed=3, islands=True, moon=False)
def twelve(t):
    im = BG6.copy(); d = ImageDraw.Draw(im); ts = step(t); waves(d, 250, t)
    im = paste(im, POD, 0, 40); d = ImageDraw.Draw(im)
    n = min(12, int(12 * seg(t, 29.6, 31.8)) + (1 if t >= 29.6 else 0)) if t >= 29.6 else 0
    for i in range(12):
        x, y = A(POD, f"c{i}", 0, 40); on = i < n
        if on:
            d.rectangle([x - 24, y - 19, x + 24, y + 19], outline=GOLD[1], width=3); d.rectangle([x - 20, y - 15, x - 16, y - 11], fill=GOLD[2])
            text(d, (x, y - 6), str(i + 1), GOLD[2], px.FB11, "mt")
            if i == n - 1 and t < 31.9: star(d, x, y, 16)
    # 전경: 크게 잘린 난간(관찰자 쪽)
    for x in range(-10, W, 46): panel(d, [x, 520, x + 8, H], DECKR, bevel=1)
    d.rectangle([0, 520, W, 530], fill=DECKR[1], outline=INK); d.line([0, 522, W, 522], fill=DECKR[2])
    y = int(-160 + 160 * out_back(seg(ts, 29.0, 29.6)))
    s = sign(im, [40, 30 + y, 320, 150 + y], "고속정 1척에")
    bx = big(im, (160, 92 + y), f"{n}", GOLD[1], scale=3); text(s, (bx[2] + 6, bx[3] - 16), "발", INK, px.FB11)
    if ts >= 32.6:  # 대비 숫자 한 줄
        u = out_back(seg(ts, 32.6, 33.1)); yy = int(470 + 60 * (1 - u))
        s2 = sign(im, [14, yy, 346, yy + 40], None, chains=False); text(s2, (180, yy + 13), "지름 70→130mm · 12발 · 약 20km", INK, px.FB11, "mt")
    return im

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.4, "20km 밖 배를 혼자 찾아간다?", "20km"), (2.4, 4.6, "실제 속도: 눈으로 못 따라간다", "실제 속도"),
        (4.6, 6.4, "발사대 안, 다음 한 발", None), (6.4, 9.0, "지름 130mm, 길이 3m 넘는 로켓", "130mm"),
        (9.0, 10.4, "비밀은 머리에 있다", "머리"), (10.4, 12.6, "머리 안엔 적외선 카메라", "적외선"),
        (12.6, 15.0, "배의 열을 영상으로 본다", "열"), (15.0, 18.0, "날아가는 중엔 함정이 위치를 보정", "보정"),
        (18.0, 20.4, "마지막엔 자기 눈으로 잡는다", "자기 눈"), (20.4, 23.0, "3발이 1척씩, 동시에 3표적", "3표적"),
        (23.0, 25.8, "비궁 70mm, 비룡 130mm", "130mm"), (25.8, 29.0, "굵기는 거의 2배", "2배"),
        (29.0, 33.4, "고속정 1척에 12발", "12발"), (33.4, T, "미사일일까, 로켓일까?", "로켓")]
SHAKES = [(FIRE, 3), (18.0, 2), (31.8, 2)]
SFX = [(0.0, "whoosh_soft"), (0.55, "pop_low")] + [(0.3 + i * 0.055, "tick") for i in range(20)] + \
      [(FIRE, "launch_roar"), (FIRE + 0.02, "boom"), (3.6, "blip"), (4.4, "lock_beep"), (5.0, "whoosh_rise"), (6.6, "pop_low")] + \
      [(6.9 + i * 0.077, "tick") for i in range(13)] + [(7.6, "clank"), (8.4, "blip"), (9.2, "whoosh_rise"), (10.4, "pop_low"), (10.8, "clank"),
       (11.6, "blip"), (12.4, "zap"), (12.6, "blip"), (14.4, "whoosh_rise"), (15.0, "radar_ping"), (16.0, "radar_ping"), (17.0, "radar_ping"),
       (18.0, "lock_beep"), (20.4, "lock_beep"), (20.8, "lock_beep"), (20.5, "pop_low"), (23.0, "pop_low")] + \
      [(23.4 + i * 0.11, "tick") for i in range(7)] + [(24.4 + i * 0.077, "tick") for i in range(13)] + [(24.0, "blip"), (25.0, "blip"), (25.8, "coin_get"),
       (28.6, "whoosh_soft"), (29.0, "pop_low")] + [(29.6 + i * 0.2, "clank" if i == 11 else "tick") for i in range(12)] + [(32.6, "coin_get"), (33.4, "jingle_up")]
SILENT = [(FIRE - 0.2, FIRE), (17.8, 18.0)]

def scene_at(t):
    if t < 6.4:   # 발사 → 발사대 칸으로 파고듦
        z = 1 + 0.05 * in_out(seg(t, 0, 2.4)) + 5.5 * in_cubic(seg(t, 5.0, 6.4)); u = in_out(seg(t, 5.0, 6.4))
        return launch(t), 180 + (CELL1[0] - 180) * u, 320 + (CELL1[1] - 320) * u, z
    if t < 10.4:  # 로켓 전체 → 머리로 줌
        hx, hy_ = A(RK, "head", 0, RDY); u = in_out(seg(t, 9.2, 10.4))
        z = 1 + 1.6 * (1 - out_cubic(seg(t, 6.4, 7.2))) + 0.04 * seg(t, 7.2, 9.2) + 4.5 * in_cubic(seg(t, 9.2, 10.4))
        return whole(t), 180 + (hx - 20 - 180) * u, 320 + (hy_ - 320) * u, z
    if t < 15.0:  # 머리 단면 → 탐색기 렌즈로 줌
        u = in_out(seg(t, 14.2, 15.0)); z = 1 + 1.2 * (1 - out_cubic(seg(t, 10.4, 11.2))) + 0.05 * seg(t, 11.2, 14.2) + 6 * in_cubic(seg(t, 14.2, 15.0))
        return head_cut(t), 180 + (285 - 180) * u, 320 + (CY - 320) * u, z
    if t < 23.0:
        z = 1 + 1.0 * (1 - out_cubic(seg(t, 15.0, 15.8))) + 0.08 * in_out(seg(t, 15.8, 23.0))
        return thermal(t), 180, 330, z
    if t < 29.0:
        z = 1.12 - 0.12 * out_cubic(seg(t, 23.0, 25.0)); return compare(t), 180, 300, z
    z = 1.0 + 0.1 * in_out(seg(t, 29.0, 33.0)); return twelve(t), 180, 300, z

BOUNDS = [(6.1, 6.4), (10.1, 10.4), (14.7, 15.0), (22.7, 23.0), (28.7, 29.0)]
def frame(t):
    im, cx, cy, z = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    return px.hud(px.shake(out, t, SHAKES), t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD99", SFX, SILENT, only=[0, 2, 3.0, 5, 8.5, 10, 12.8, 16.5, 20, 22, 26, 31, 35.9])
    else: px.render_video(frame, T, OUT, "MD99", SFX, SILENT, bgm="battle2"); print("done")
