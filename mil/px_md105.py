"""MD105 홍상어 대잠어뢰 해부 (픽셀 v2, 35초, 병기 해부) → out/MD105/MD105.mp4 + contact.png
사용: python mil/px_md105.py [--preview]   (먼저 assets_px_shark.py로 rs_side·rs_34·rs_torp를 out/MD105/3d에 렌더)
흐름: 0초 구축함 갑판에서 수직으로 솟는 홍상어 + 간판(사거리 약 20km) → 하늘길 비행(구축함→잠수함 해역 경로판)
→ 몸통으로 줌인 단면: 앞 경어뢰·가운데 낙하산·뒤 로켓 → 목표 해역 위에서 분리, 낙하산으로 내려가 입수(직전 0.2초 무음)
→ 물속에서 낙하산을 떼고 잠수함을 쫓음 → 처음 구축함으로 돌아와 '9년'(2000년 착수·2009년 개발 완료) + 질문.
사실은 정책브리핑(국방일보 제공)·연합뉴스(경향 전재)·뉴데일리·데일리안·세계일보 원문 중 공식·주요 언론 2곳 이상 확인된 것만.
카메라·입자 30fps, 오브젝트 12fps 스텝. 편 전용 부품은 이 파일 안에 둔다(공용 px.py는 건드리지 않음)."""
import math, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, INK, NIGHT, STEEL, CREAM, GOLD, SEA, HAZE, DECKR, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, arc_pts, point_on, burst, draw_parts,
                smoke, star, oval_shadow, sprite)
FPS, T = 30, 35.0
SRC, OUT = "out/MD105/3d", "out/MD105"
DEEP = (INK, (10, 26, 34), (22, 48, 58))                  # 깊은 물속
FOAM = (HAZE[1], HAZE[2], (236, 240, 236))                 # 물보라
RAMPS = [((228, 228, 222), CREAM), ((110, 113, 117), (INK, DECKR[0], DECKR[1])), ((170, 172, 176), STEEL),
         ((62, 62, 64), (INK, INK, DECKR[0])), ((236, 172, 80), GOLD)]
_YS, _XS = np.mgrid[0:H, 0:W]

def shot(n):
    """3D 2패스 → 툰 RGBA를 물체 크기로 잘라 (그림, 앵커)"""
    t, _ = px.toon(Image.open(f"{SRC}/{n}_lit.png"), Image.open(f"{SRC}/{n}_alb.png"), RAMPS)
    an = json.load(open(f"{SRC}/{n}_anchors.json")); bb = t.getbbox(); t = t.crop(bb)
    return t, {k: (x - bb[0], y - bb[1]) for k, (x, y) in an.items()}
RS, R34, RT = shot("rs_side"), shot("rs_34"), shot("rs_torp")
def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im
def rot(s, k):
    """90도 단위 회전(무손실). k=1 반시계(코 위), k=3 시계(코 아래). 앵커도 같이 돌림"""
    img, an = s; w, h = img.size
    if k == 1: return img.transpose(Image.ROTATE_90), {a: (y, w - 1 - x) for a, (x, y) in an.items()}
    return img.transpose(Image.ROTATE_270), {a: (h - 1 - y, x) for a, (x, y) in an.items()}
RSV = rot(RS, 1)                                   # 수직 발사(코가 위)
TDN = rot(RT, 3)                                   # 물속으로 들어올 때 코가 아래
TDS = (TDN[0].resize((TDN[0].width * 3 // 5, TDN[0].height * 3 // 5), Image.NEAREST), {k: (x * 3 // 5, y * 3 // 5) for k, (x, y) in TDN[1].items()})  # 낙하산에 매달린 작은 모습
SEPX = RS[1]["sep"][0]                             # 어뢰부/뒤쪽 분리선(x)
FRONT = (RS[0].crop((SEPX, 0, RS[0].width, RS[0].height)), None)
REAR = RS[0].crop((0, 0, SEPX, RS[0].height))

def big_top(im, cx, ytop, s, c, scale=2):
    """큰 숫자를 위쪽 기준으로 찍음(간판 제목과 겹치지 않게)"""
    l, t, r, b = px.FB22.getbbox(s); h = (b - t + 2) * scale
    return big(im, (cx, ytop + h // 2), s, c, scale=scale)

# ---------------- 소품: 구축함(옆, 2D 3단 명암 스프라이트) ----------------
def destroyer(hatch=True):
    """600x330 구축함 앞쪽 절반(오른쪽이 함수). 갑판 y=180, 수직발사대 칸은 x 214~326"""
    parts = [([(0, 180), (600, 164), (600, 330), (0, 330)], HAZE),
             (("r", (0, 174, 600, 182)), DECKR),
             (("r", (214, 164, 326, 180)), DECKR),
             ([(0, 70), (130, 70), (168, 174), (0, 174)], HAZE),
             (("r", (0, 40, 104, 72)), HAZE),
             (("r", (34, 0, 46, 42)), STEEL),
             (("r", (440, 148, 500, 172)), HAZE)]
    spr = sprite(600, 330, parts); d = ImageDraw.Draw(spr); k = INK + (255,)
    a = np.array(spr); ys, xs = np.mgrid[0:330, 0:600]; m = (a[..., 3] > 0) & (ys > 240) & (px.B4[ys % 4, xs % 4] < (ys - 240) / 120)
    a[m & (a[..., :3] == HAZE[1]).all(-1), :3] = HAZE[0]; spr = Image.fromarray(a); d = ImageDraw.Draw(spr)   # 선체 아래로 갈수록 어둡게(디더)
    for x in range(222, 322, 12): d.line([x, 166, x, 178], fill=k)               # 발사대 칸
    d.line([216, 172, 324, 172], fill=k)
    for x in range(12, 100, 20): d.rectangle([x, 50, x + 12, 58], fill=k); d.point((x + 2, 51), fill=GLASS)  # 함교 창
    d.polygon([(40, 96), (84, 96), (100, 120), (84, 144), (40, 144)], fill=DECKR[0] + (255,), outline=k); d.line([42, 98, 82, 98], fill=DECKR[2] + (255,))  # 레이더 면
    d.line([10, 14, 70, 14], fill=STEEL[1] + (255,), width=2); d.line([10, 24, 70, 24], fill=STEEL[1] + (255,), width=2)  # 돛대 가로대
    d.line([498, 156, 590, 148], fill=k, width=4); d.line([498, 155, 588, 147], fill=STEEL[2] + (255,))            # 함포 포신
    for x in range(160, 600, 48): d.line([x, 200, x, 214], fill=HAZE[0] + (255,))                                    # 선체 판 이음
    for x in range(380, 560, 26): d.ellipse([x, 206, x + 5, 211], fill=k)                                            # 현창
    d.line([0, 312, 600, 304], fill=INK + (255,), width=2)                                                            # 흘수선
    if hatch: d.rectangle([264, 166, 276, 173], fill=k); d.line([264, 165, 258, 154], fill=STEEL[2] + (255,), width=2)  # 열린 칸
    return spr
GLASS = px.GLASSR[2] + (255,)
SHIP, SHIPC = destroyer(True), destroyer(False)
SX, SY = -40, 300                                  # 화면에 붙일 위치 → 열린 칸 중심 (230, 469)
CELL = (SX + 270, SY + 169)

def ship_layer(im, t, hatch=True):
    im = paste(im, SHIP if hatch else SHIPC, SX, SY + int(2 * math.sin(step(t) * 2)))
    im = px.dither(im, [0, SY + 318, W, SY + 330], SEA[0], 0.6)                # 물에 닿은 선 그림자
    return im

# ---------------- 1) 0초: 수직 발사 + 간판(사거리 약 20km) ----------------
BG1 = px.seascape(400, 4)
LAUNCH = 0.25
SMK1 = [(LAUNCH + i * 0.07, CELL[0] + (i % 3 - 1) * 10, CELL[1] - 6, 8, 34 + (i % 4) * 6, (-1) ** i * 14, -18 - i, 2.2) for i in range(18)]
def hook(t, closing=False):
    im = BG1.copy(); d = ImageDraw.Draw(im); px.waves(d, 400, t); ts = step(t)
    if not closing:
        rise = -40 + 760 * in_cubic(seg(ts, 0.0, 3.6)) if ts >= LAUNCH else -40  # 꼬리 높이(칸에서 위로)
        im = smoke(im, SMK1, t, HAZE[0], HAZE[1]); d = ImageDraw.Draw(im)
        img, an = RSV; tx, ty = CELL[0] - an["tail"][0], CELL[1] - an["tail"][1] - rise
        if ts >= LAUNCH and rise < 700:
            tl = (tx + an["tail"][0], ty + an["tail"][1]); fl = 40 + 14 * math.sin(t * 50)
            d.polygon([(tl[0] - 9, tl[1]), (tl[0], tl[1] + fl), (tl[0] + 9, tl[1])], fill=GOLD[1], outline=INK); d.polygon([(tl[0] - 4, tl[1]), (tl[0], tl[1] + fl * 0.6), (tl[0] + 4, tl[1])], fill=GOLD[2])
        im = paste(im, img, tx, ty)
    im = ship_layer(im, t, not closing); d = ImageDraw.Draw(im)
    if not closing and LAUNCH <= t < LAUNCH + 0.15: star(d, CELL[0], CELL[1] - 4, 40)
    if not closing:
        im = smoke(im, [(LAUNCH + 0.05 * i, CELL[0] + 30 * (i - 2), CELL[1] + 6, 10, 46, 40 * (i - 2), -4, 1.6) for i in range(5)], t, HAZE[1], HAZE[2])
        d = ImageDraw.Draw(im)
        if ts >= 2.6: leader(d, [CELL[0] + 16, CELL[1] + 2, 250, 540]); tag(im, (250, 532), "수직 발사대")
        # 간판(왼쪽): 제목 → 큰 숫자 → 단위·설명 순서로 아래로
        y = int(-170 + 170 * out_back(seg(ts, 0.0, 0.3))) if t > 0 else 0
        x0, y0, x1, y1 = 14, 40 + y, 214, 186 + y
        s = sign(im, [x0, y0, x1, y1], "어뢰를 하늘로 쏜다?")
        text(s, (x0 + 16, y0 + 54), "사거리", INK, px.FB11)
        text(s, (x0 + 16, y0 + 68), "약", INK, px.FB11)
        v = 20 * out_cubic(seg(t, 0.1, 1.4)); bx = big_top(im, (x0 + x1) // 2 + 8, y0 + 36, f"{int(round(v))}", GOLD[1], scale=3)
        text(s, (bx[2] + 4, bx[3] - 16), "km", INK, px.FB11)
        if ts >= 1.6: text(s, ((x0 + x1) // 2, y1 - 26), "대잠어뢰 '홍상어'", INK, px.FB11, "mt")
    return im

# ---------------- 2) 하늘길: 구축함 → 잠수함이 있는 바다 ----------------
BG2 = px.seascape(452, 9, moon=False)
def cloud(d, x, y, w, ramp=HAZE):
    bl = [(x + w * a, y + w * b, w * c) for a, b, c in ((0, 0.1, 0.32), (0.3, -0.1, 0.4), (0.65, 0.05, 0.34), (0.95, 0.15, 0.26))]
    for cx, cy, r in bl: d.ellipse([cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1], fill=INK)
    for cx, cy, r in bl: d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ramp[0])
    for cx, cy, r in bl: d.ellipse([cx - r, cy - r - 2, cx + r - 2, cy + r - 5], fill=ramp[1])
    for cx, cy, r in bl[:2]: d.ellipse([cx - r * 0.6, cy - r * 0.8, cx + r * 0.2, cy - r * 0.2], fill=ramp[2])

def speedlines(d, t, n, y0, y1, v=700, c=SEA[2]):
    r = np.random.RandomState(7)
    for k in range(n):
        y = r.randint(y0, y1); L = r.randint(20, 60); x = W - ((t * v * (0.6 + r.rand()) + r.randint(0, W)) % (W + 80))
        d.line([x, y, x + L, y], fill=c)

def route(im, box, u, t):
    """경로판(간판 안): 왼쪽 구축함 아이콘 → 점선 포물선 → 오른쪽 목표 해역(X) + 움직이는 점"""
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(im); base = y1 - 16
    d.rectangle([x0 + 8, base, x1 - 8, base + 2], fill=SEA[1])
    d.polygon([(x0 + 14, base - 1), (x0 + 44, base - 1), (x0 + 40, base + 4), (x0 + 18, base + 4)], fill=HAZE[1], outline=INK)
    d.rectangle([x0 + 22, base - 8, x0 + 32, base - 1], fill=HAZE[1], outline=INK)
    tx = x1 - 30; d.line([tx - 6, base - 6, tx + 6, base + 6], fill=GOLD[0], width=3); d.line([tx - 6, base + 6, tx + 6, base - 6], fill=GOLD[0], width=3)
    pts = arc_pts((x0 + 40, base - 6), (tx, base - 8), 34, 50); dotted(d, pts, 1.0, CREAM[0], 2, 3)
    dotted(d, pts, u, GOLD[1], 3, 2, t * 20)
    x, y, a = point_on(pts, u); px.rocket2d(d, x, y, 14, 4, a, CREAM, flame=u < 1, t=t)
    text(d, (x0 + 28, base + 6), "구축함", INK, px.FB11, "mt"); text(d, (tx, base + 6), "잠수함 해역", INK, px.FB11, "mt")

def flight(t):
    im = BG2.copy(); d = ImageDraw.Draw(im); px.waves(d, 452, t, speed=40); ts = step(t)
    speedlines(d, t, 12, 160, 440)
    img, an = RS; vx = int(-180 + 182 * out_cubic(seg(ts, 5.0, 6.2)) + 6 * seg(ts, 6.2, 11.0)); vy = int(286 + 3 * math.sin(ts * 5))
    x, y = (W - img.width) // 2 + vx, vy - an["nose"][1]
    im = oval_shadow(im, x + img.width // 2, 520, img.width * 0.42, 6, 0.55)          # 바다 위 그림자
    tl = (x + an["tail"][0], y + an["tail"][1])
    im = smoke(im, [(5.0 + i * 0.15, tl[0] - 10, tl[1], 6, 22, -260, 4, 1.4) for i in range(40)], t, HAZE[0]); d = ImageDraw.Draw(im)
    fl = 34 + 10 * math.sin(t * 50)
    d.polygon([(tl[0], tl[1] - 8), (tl[0] - fl, tl[1]), (tl[0], tl[1] + 8)], fill=GOLD[1], outline=INK); d.polygon([(tl[0], tl[1] - 4), (tl[0] - fl * 0.6, tl[1]), (tl[0], tl[1] + 4)], fill=GOLD[2])
    im = paste(im, img, x, y); d = ImageDraw.Draw(im)
    for k, (w, dy) in enumerate(((170, 0), (120, 26), (200, 10))):                     # 전경: 크게 잘린 구름이 빠르게 지나감
        cloud(d, W + 80 - ((t * 420 + k * 330) % (W + 480)), 560 + dy - k * 6, w)
    if ts >= 8.0: leader(d, [x + an["tmid"][0], y + an["tmid"][1] - 4, 300, 214]); tag(im, (W - 12, 198), "어뢰가 실려 있다", anchor="r")
    yy = int(-170 + 170 * out_back(seg(ts, 5.0, 5.35)))
    b = [20, 34 + yy, 340, 156 + yy]; sign(im, b, "하늘로 날아서 간다"); route(im, [b[0] + 8, b[1] + 26, b[2] - 8, b[3] - 4], in_out(seg(t, 5.2, 10.6)), t)
    return im

# ---------------- 3) 단면: 앞 경어뢰 · 가운데 낙하산 · 뒤 로켓 ----------------
BG3 = px.dither(px.dither(px.canvas(SEA[0]), [0, 0, W, H], SEA[1], 0.3), [0, 380, W, H], NIGHT[0], 0.5)
def grid_bg():
    im = BG3.copy(); d = ImageDraw.Draw(im)
    for x in range(0, W, 24): d.line([x, 180, x, 560], fill=SEA[1])
    for y in range(180, 561, 24): d.line([0, y, W, y], fill=SEA[1])
    return im
BG3 = grid_bg()
CY, R_ = 330, 56                     # 확대한 몸통 중심선·반지름
PARTS = ((214, 420, "torp"), (130, 214, "chute"), (-60, 130, "motor"))
def cutaway(t):
    im = BG3.copy(); d = ImageDraw.Draw(im); ts = step(t)
    gap = 10 * out_back(seg(ts, 16.2, 16.6))                                             # 마지막에 세 덩이가 살짝 벌어짐(분리 예고)
    off = {"torp": gap, "chute": 0, "motor": -gap}
    im = oval_shadow(im, 180, CY + R_ + 34, 220, 8, 0.6); d = ImageDraw.Draw(im)
    for x0, x1, nm in PARTS:
        o = off[nm]; a, b = x0 + o, x1 + o
        d.rectangle([a, CY - R_ - 4, b, CY + R_ + 4], fill=INK)                         # 껍데기 바깥선
        panel(d, [a + 2, CY - R_ - 2, b - 2, CY - R_ + 8], CREAM, ink=False); panel(d, [a + 2, CY + R_ - 8, b - 2, CY + R_ + 2], CREAM, ink=False)
        d.rectangle([a + 2, CY - R_ + 9, b - 2, CY + R_ - 9], fill=NIGHT[0])           # 잘라 낸 안쪽
        im = px.dither(im, [a + 2, CY - R_ + 9, b - 2, CY - R_ + 20], NIGHT[1], 0.5); d = ImageDraw.Draw(im)
    o = off["torp"]                                                                       # 경어뢰(통째로)
    d.rounded_rectangle([226 + o, CY - 30, 440 + o, CY + 30], radius=28, fill=DECKR[1], outline=INK)
    d.rectangle([226 + o, CY + 14, 430 + o, CY + 30], fill=DECKR[0]); d.line([236 + o, CY - 22, 420 + o, CY - 22], fill=DECKR[2], width=2)
    d.rectangle([330 + o, CY - 30, 340 + o, CY + 30], fill=GOLD[1], outline=INK); d.line([331 + o, CY - 28, 331 + o, CY + 28], fill=GOLD[2])
    d.polygon([(226 + o, CY - 26), (206 + o, CY - 14), (206 + o, CY + 14), (226 + o, CY + 26)], fill=DECKR[0], outline=INK)
    d.rectangle([200 + o, CY - 12, 207 + o, CY + 12], fill=INK)
    o = off["chute"]                                                                      # 접힌 낙하산: 주름 띠
    for k in range(5):
        yy = CY - 36 + k * 15; d.rectangle([140 + o, yy, 206 + o, yy + 11], fill=CREAM[1] if k % 2 else CREAM[0], outline=INK)
        d.line([142 + o, yy + 2, 204 + o, yy + 2], fill=CREAM[2])
    for k in range(4): d.line([206 + o, CY - 30 + k * 20, 214 + o + 6, CY], fill=STEEL[2])  # 줄
    o = off["motor"]                                                                       # 로켓 모터: 추진제 + 가운데 구멍
    d.rectangle([-50 + o, CY - 40, 122 + o, CY + 40], fill=GOLD[0], outline=INK)
    im = px.dither(im, [-50 + o, CY - 40, 122 + o, CY - 20], GOLD[1], 0.5); d = ImageDraw.Draw(im)
    d.rectangle([-50 + o, CY - 8, 122 + o, CY + 8], fill=INK)
    burn = seg(t, 15.0, 16.0)
    if burn > 0: d.rectangle([-50 + o, CY - 6, int(-50 + 172 * burn) + o, CY + 6], fill=GOLD[2] if int(t * 15) % 2 else GOLD[1])
    for x in (130, 214): d.line([x - 1, CY - R_ - 8, x - 1, CY + R_ + 8], fill=GOLD[2] if ts >= 16.2 else STEEL[1], width=2)  # 분리선
    # 하나씩 라벨(지시선 + 명판)
    if ts >= 11.6: leader(d, [300 + off["torp"], CY - 34, 300, 236], GOLD[1] if ts < 13.0 else NIGHT[2]); tag(im, (W - 12, 220), "경어뢰", on=ts < 13.0, anchor="r")
    if ts >= 13.2: leader(d, [170, CY + 40, 170, 430], GOLD[1] if ts < 15.0 else NIGHT[2]); tag(im, (170, 430), "낙하산", on=ts < 15.0, anchor="r")
    if ts >= 15.0: leader(d, [40 + off["motor"], CY + 40, 40, 470]); tag(im, (14, 470), "로켓 모터")
    yy = int(-170 + 170 * out_back(seg(ts, 11.0, 11.35)))
    s = sign(im, [30, 40 + yy, 330, 140 + yy], "속을 잘라 보면")
    line = "어뢰 + 낙하산 + 로켓" if ts >= 15.0 else "어뢰 + 낙하산" if ts >= 13.2 else "어뢰"
    text(s, (180, 78 + yy), line, INK, px.FB22, "mt")
    return im

# ---------------- 4) 목표 해역 위: 분리 → 낙하산 → 입수 ----------------
BG4 = px.seascape(470, 12)
SEP, SPL = 18.0, 21.6
def canopy(d, cx, cy, w, k):
    """낙하산 갓(3단 명암) + 줄. k=펼침 0~1"""
    w = int(w * (0.3 + 0.7 * k)); h = max(8, int(w * 0.55))
    d.chord([cx - w, cy - h, cx + w, cy + h], 180, 360, fill=INK)
    d.chord([cx - w + 2, cy - h + 2, cx + w - 2, cy + h - 2], 180, 360, fill=CREAM[0])
    d.chord([cx - w + 2, cy - h + 2, cx + w - 2, cy + h - 8], 180, 360, fill=CREAM[1])
    if h > 16: d.chord([cx - w + 8, cy - h + 4, cx - 4, cy + h - 22], 190, 270, fill=CREAM[2])
    for g in (-0.5, 0, 0.5): d.line([cx + g * w, cy - h * math.sqrt(1 - g * g) + 2, cx + g * w, cy], fill=CREAM[0])
    return [(cx - w + 4, cy), (cx - w // 2, cy), (cx + w // 2, cy), (cx + w - 4, cy)]

def drop(t):
    im = BG4.copy(); d = ImageDraw.Draw(im); px.waves(d, 470, t); ts = step(t)
    if ts < SEP:  # 미사일이 들어와 감속
        img, an = RS; x = int(-300 + 330 * out_cubic(seg(ts, 17.0, 17.9))); y = 200
        tl = (x + an["tail"][0], y + an["tail"][1]); fl = 24 + 8 * math.sin(t * 50)
        d.polygon([(tl[0], tl[1] - 6), (tl[0] - fl, tl[1]), (tl[0], tl[1] + 6)], fill=GOLD[1], outline=INK)
        im = paste(im, img, x, y)
    else:
        x0, y0 = 30, 200
        u = seg(t, SEP, SEP + 2.0); rr = REAR.rotate(-int(step(t - SEP) * 12) * 15, Image.NEAREST, expand=True)  # 뒤쪽은 돌며 떨어짐
        ry = y0 + 340 * u * u - rr.height // 2 + REAR.height // 2
        if ry < 470 - rr.height // 3: im = paste(im, rr, x0 - 60 * u - rr.width // 2 + REAR.width // 2, ry)
        if t < SEP + 0.4:  # 분리 직후 앞쪽은 잠깐 옆 자세로
            im = paste(im, FRONT[0], x0 + SEPX + 10 * seg(t, SEP, SEP + 0.4), y0); d = ImageDraw.Draw(im)
            star(d, x0 + SEPX, y0 + RS[1]["sep"][1] + 4, 24)
        elif t < SPL:
            img, an = TDS; k = out_back(seg(ts, SEP + 0.4, SEP + 1.0))
            sway = 10 * math.sin(ts * 2.2); cx = 230 + sway; ty = 230 + (470 - 230 - img.height + 14) * in_out(seg(t, SEP + 0.6, SPL))
            im = oval_shadow(im, cx, 486, 30 + 40 * seg(t, SEP + 0.6, SPL), 5, 0.6); d = ImageDraw.Draw(im)
            ct = (cx - an["ttail"][0] + an["ttail"][0], ty)  # 꼬리 위치(위쪽)
            lines = canopy(d, cx, ty - 80, 66, k)
            for p in lines: d.line([p, (cx, ty)], fill=CREAM[0])
            im = paste(im, img, cx - an["ttail"][0], ty - an["ttail"][1])
    if t >= SPL:  # 입수: 물보라 + 고리
        u = t - SPL; d = ImageDraw.Draw(im)
        for r_, c in ((20 + u * 120, FOAM[1]), (10 + u * 70, FOAM[2])):
            if u < 1.4: d.ellipse([230 - r_, 482 - r_ * 0.18, 230 + r_, 482 + r_ * 0.18], outline=c, width=2)
        draw_parts(d, burst(5, SPL, 40, 230, 478, 220, -90, 50, 380, 1.0), t, FOAM)
        if u < 1.2:  # 물 위에 남은 낙하산이 주저앉음
            k = 1 - seg(t, SPL, SPL + 1.2); canopy(d, 250 + 30 * u, 470 - 20 * k, 70, max(0.05, k))
    d = ImageDraw.Draw(im)
    for xx, w in ((-60, 160), (300, 140)):                                              # 전경: 크게 잘린 파도 마루
        yy = 560 + int(4 * math.sin(t * 3 + xx)); d.polygon([(xx, H), (xx + w // 2, yy), (xx + w, H)], fill=SEA[1], outline=INK); d.line([xx + w // 2 - 20, yy + 10, xx + w // 2, yy + 1], fill=SEA[2], width=2)
    # 간판: 3단계 램프
    yy = int(-170 + 170 * out_back(seg(ts, 17.0, 17.35)))
    s = sign(im, [24, 34 + yy, 336, 136 + yy], "목표 바다 위에서")
    for k, (nm, t0) in enumerate((("분리", SEP), ("낙하산", SEP + 0.6), ("입수", SPL))):
        on = ts >= t0; x = 52 + k * 100; cyy = 92 + yy
        d = ImageDraw.Draw(im); d.ellipse([x - 9, cyy - 9, x + 9, cyy + 9], fill=GOLD[1] if on else NIGHT[1], outline=INK)
        if on: d.point((x - 3, cyy - 3), fill=GOLD[2])
        text(d, (x + 14, cyy - 7), nm, INK, px.FB11)
        if k < 2: d.line([x + 60, cyy, x + 86, cyy], fill=INK, width=2)
    return im

# ---------------- 5) 물속: 낙하산을 떼고 잠수함을 쫓는다 ----------------
def deep_bg():
    im = px.canvas(DEEP[1]); im = px.dither(im, [0, 500, W, H], DEEP[0], 0.4); im = px.dither(im, [0, 0, W, 160], DEEP[2], 0.35)
    for k in range(4):  # 비스듬한 빛줄기(디더)
        m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon([(40 + k * 90, 40), (70 + k * 90, 40), (-20 + k * 90, 560), (-60 + k * 90, 560)], fill=255)
        im = px.dither_mask(im, np.asarray(m) > 0, DEEP[2], 0.2)
    d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 40], fill=SEA[1]); d.line([0, 40, W, 40], fill=SEA[2])
    for x in range(0, W, 18): d.line([x, 42, x + 8, 42], fill=SEA[2])
    return im
BG5 = deep_bg()
SUBR = (NIGHT[1], DECKR[0], DECKR[1])
SUB = sprite(200, 70, [(("e", (0, 20, 200, 64)), SUBR), (("r", (80, 0, 118, 30)), SUBR), ([(186, 40), (200, 26), (200, 58)], SUBR)])
LOCK = 27.6
def seabed(d, t):
    off = (t * 60) % 80
    d.polygon([(0, 560), (60, 548), (140, 556), (220, 542), (300, 552), (W, 546), (W, H), (0, H)], fill=NIGHT[1], outline=INK)
    for k in range(-1, 6):
        x = int(k * 80 - off); d.ellipse([x, 548, x + 46, 576], fill=NIGHT[2], outline=INK); d.ellipse([x + 6, 550, x + 26, 560], fill=STEEL[1])

def under(t):
    im = BG5.copy(); d = ImageDraw.Draw(im); ts = step(t)
    sx = int(400 - 236 * out_cubic(seg(ts, 25.0, 27.0))); im = paste(im, SUB, sx, 400)            # 먼 잠수함(어둡게)
    d = ImageDraw.Draw(im)
    seabed(d, t)
    if ts < 24.2:  # 코를 아래로 들어와 → 비스듬히 → 수평
        if ts < 23.6: img, an = TDN; cx, cy = 150, int(60 + 160 * out_cubic(seg(ts, 23.0, 23.6)))
        else:
            img = RT[0].rotate(-40, Image.NEAREST, expand=True); an = {"nose": (img.width - 20, img.height - 20)}; cx, cy = 150, 240
        im = paste(im, img, cx - img.width // 2, cy - img.height // 2); d = ImageDraw.Draw(im)
    else:
        img, an = RT; x = int(36 + 30 * in_out(seg(ts, 24.2, 30.0))); y = int(250 + 4 * math.sin(ts * 3))
        tl = (x + an["ttail"][0], y + an["ttail"][1]); nose = (x + an["nose"][0], y + an["nose"][1])
        for i in range(16):  # 추진기 뒤 기포
            u = (t * 3 + i * 0.13) % 1.6; bx = tl[0] - 8 - u * 90; by = tl[1] + math.sin(i * 2.1) * (2 + u * 10) - u * 14
            d.ellipse([bx - 2, by - 2, bx + 2, by + 2], outline=DEEP[2] if u > 0.8 else HAZE[2])
        im = paste(im, img, x, y); d = ImageDraw.Draw(im)
        if ts >= 25.6:  # 추적선
            tgt = (sx + 100, 440); dotted(d, [nose, tgt], seg(t, 25.6, 27.0), GOLD[1], 3, 3, t * 30)
        if ts >= LOCK:
            k = out_back(seg(ts, LOCK, LOCK + 0.3)); r = int(60 - 22 * k); cx, cy = sx + 100, 442
            for ax in (-1, 1):
                for ay in (-1, 1):
                    px_, py_ = cx + ax * r, cy + ay * r * 0.5; d.line([px_, py_, px_ - ax * 10, py_], fill=GOLD[2], width=2); d.line([px_, py_, px_, py_ - ay * 8], fill=GOLD[2], width=2)
    if t < 25.0:  # 떨어진 낙하산이 위로 떠오름
        u = seg(t, 23.4, 25.0); canopy(d, 180 + 40 * u, int(170 - 120 * u), 54, 0.5 + 0.3 * math.sin(t * 6))
    for poly, kx in (([(-40, H), (-20, 520), (24, 500), (56, H)], (6, 20, 34)), ([(310, H), (330, 516), (380, 496), (380, H)], (318, 332, 346))):  # 전경: 크게 잘린 바위·해초
        d.polygon(poly, fill=NIGHT[0], outline=INK); d.line(poly[1:3], fill=NIGHT[2])
        for k, bx in enumerate(kx): sw = int(6 * math.sin(step(t) * 2 + k)); d.line([bx, H, bx + sw, 470 - k * 30], fill=(40, 70, 44), width=3)
    for i in range(12):  # 떠오르는 작은 기포(30fps)
        u = (t * 0.4 + i * 0.083) % 1.0; d.point((int(20 + i * 29 + 6 * math.sin(t * 2 + i)), int(600 - u * 540)), fill=DEEP[2])
    yy = int(-170 + 170 * out_back(seg(ts, 23.0, 23.35)))
    s = sign(im, [40, 60 + yy, 320, 150 + yy], "이제부터는 어뢰")
    text(s, (180, 96 + yy), "스스로 쫓아간다" if ts >= 25.6 else "낙하산을 떼고", INK, px.FB22, "mt")
    if ts >= LOCK and int(t * 4) % 2: chip(im, (sx + 100, 368), "추적", anchor="m")
    return im

# ---------------- 6) 처음 구축함으로: 9년 ----------------
def closing(t):
    im = hook(t, closing=True); ts = step(t)
    yy = int(-200 + 200 * out_back(seg(ts, 30.0, 30.35)))
    x0, y0, x1, y1 = 40, 60 + yy, 320, 230 + yy
    s = sign(im, [x0, y0, x1, y1], "국방과학연구소 개발")
    text(s, (x0 + 20, y0 + 60), "개발", INK, px.FB11)
    v = 9 * out_cubic(seg(t, 30.2, 31.2)); bx = big_top(im, 180, y0 + 34, f"{int(round(v))}", GOLD[1], scale=3)
    text(s, (bx[2] + 6, bx[3] - 16), "년", INK, px.FB11)
    if ts >= 31.0: text(s, (180, y1 - 30), "2000년 착수 → 2009년 완료", INK, px.FB11, "mt")
    if ts >= 32.6:
        u = out_back(seg(ts, 32.6, 33.0)); y2 = int(250 + 60 * (1 - u)); s2 = sign(im, [20, y2, 340, y2 + 36], None, chains=False)
        text(s2, (180, y2 + 11), "하늘로 약 20km, 마지막은 물속에서", INK, px.FB11, "mt")
    return im

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "어뢰를 하늘로 쏜다? 홍상어", "하늘"), (2.6, 5.0, "구축함 갑판에서 수직으로 발사", "수직"),
        (5.0, 8.0, "잠수함이 숨은 바다까지", "잠수함"), (8.0, 11.0, "어뢰를 싣고 하늘로 날아간다", "하늘"),
        (11.0, 13.2, "속을 열면 어뢰가 통째로", "어뢰"), (13.2, 15.0, "그 뒤엔 접힌 낙하산", "낙하산"),
        (15.0, 17.0, "맨 뒤는 날게 해 주는 로켓", "로켓"), (17.0, 19.4, "목표 바다 위에서 분리", "분리"),
        (19.4, SPL, "낙하산을 펴고 내려가", "낙하산"), (SPL, 23.0, "충격을 줄이며 입수", "입수"),
        (23.0, 25.6, "낙하산을 떼고 물속으로", "떼고"), (25.6, 28.4, "이제 잠수함을 쫓아간다", "쫓아간다"),
        (28.4, 30.0, "하늘 한 번, 바다 한 번", "바다"), (30.0, 32.6, "2000년 착수, 9년 만에 개발", "9년"),
        (32.6, T, "다음엔 어떤 무기를 열어 볼까?", "열어 볼까")]
SHAKES = [(LAUNCH, 3), (SEP, 2), (SPL, 3)]
SFX = [(0.0, "pop_low"), (LAUNCH, "launch_roar"), (LAUNCH + 0.02, "boom")] + [(0.1 + i * 0.065, "tick") for i in range(20)] + \
      [(1.4, "clank"), (2.6, "blip"), (5.0, "pop_low"), (5.2, "whoosh_rise"), (8.0, "blip_soft"), (10.2, "whoosh_soft"),
       (11.0, "pop_low"), (11.6, "blip"), (13.2, "blip"), (15.0, "blip"), (15.0, "zap"), (16.2, "clank"),
       (17.0, "pop_low"), (17.2, "whoosh_soft"), (SEP, "hit_crunch"), (SEP + 0.6, "pop_8bit"), (SPL, "boom"), (SPL + 0.05, "whoosh_soft"),
       (23.0, "pop_low"), (23.4, "blip_soft"), (24.2, "whoosh_rise"), (25.6, "radar_ping"), (26.6, "radar_ping"), (LOCK, "lock_beep"),
       (28.4, "whoosh_soft"), (30.0, "pop_low")] + [(30.2 + i * 0.11, "tick") for i in range(9)] + [(31.2, "coin_get"), (32.6, "jingle_up")]
SILENT = [(LAUNCH - 0.2, LAUNCH), (SPL - 0.2, SPL)]

def scene_at(t):
    if t < 5.0:
        z = 1.04 - 0.04 * out_cubic(seg(t, 0, 1.4)) + 0.03 * in_out(seg(t, 2.6, 5.0)); return hook(t), 180, 320 - 10 * seg(t, 0, 5), z
    if t < 11.0:  # 끝에 몸통(낙하산 부분)으로 파고듦
        img, an = RS; vx = int(-180 + 182 * out_cubic(seg(step(t), 5.0, 6.2)) + 6 * seg(step(t), 6.2, 11.0))
        c = ((W - img.width) // 2 + vx + an["chute"][0], 286 - an["nose"][1] + an["chute"][1] + 10); u = in_out(seg(t, 9.8, 11.0))
        z = 1.04 - 0.04 * out_cubic(seg(t, 5.0, 5.8)) + 3.0 * in_cubic(seg(t, 9.8, 11.0)); return flight(t), 180 + (c[0] - 180) * u, 320 + (c[1] - 320) * u, z
    if t < 17.0:
        z = 1.0 + 1.2 * (1 - out_cubic(seg(t, 11.0, 11.7))); return cutaway(t), 180 - 10 * (1 - out_cubic(seg(t, 11.0, 11.7))), 330 - 10 * out_cubic(seg(t, 11.0, 11.7)), z
    if t < 23.0:
        z = 1.0 + 0.04 * seg(t, SEP + 0.6, SPL); return drop(t), 180, 320, z
    if t < 30.0:
        z = 1.03 - 0.03 * out_cubic(seg(t, 23.0, 24.0)) + 0.03 * seg(t, 27.6, 30.0); return under(t), 180, 320, z
    z = 1.03 - 0.03 * out_cubic(seg(t, 30.0, 31.0)); return closing(t), 180, 320, z

BOUNDS = [(4.7, 5.0), (16.7, 17.0), (22.7, 23.0), (29.7, 30.0)]
def frame(t):
    im, cx, cy, z = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    if 10.85 <= t < 11.0: nim, ncx, ncy, nz = scene_at(11.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, 10.85, 11.0))
    return px.hud(px.shake(out, t, SHAKES), t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD105", SFX, SILENT, only=[0, 2, 4, 7, 10.5, 12, 16.5, 17.5, 19, 21.7, 24.5, 28, 31.5, 34.9])
    else: px.render_video(frame, T, OUT, "MD105", SFX, SILENT, bgm="battle2"); print("done")
