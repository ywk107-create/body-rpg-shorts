"""77편 평화의 댐(dam·rivchain), 78편 105mm vs 155mm(shells·cubes·howitzer).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
모두 원리 설명용 개략 그림(실제 댐 단면·포탄 치수·차량 모양과 다름). 글자는 270x480 프레임에 F11로 직접 찍음."""
import math, random
from PIL import ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, F11, FB11
from kit import clamp, ease, eout, col
from kit_43_44 import frame, arrow
from kit_73_74 import label

SKY0, SKY1 = (128, 160, 190), (200, 212, 214)
HILL, HILL_D = (88, 104, 78), (64, 78, 58)
ROCK, ROCK_D, ROCK_L = (150, 150, 146), (112, 112, 110), (184, 184, 178)
WATER, WATER_D, WATER_L = (70, 120, 170), (48, 90, 136), (130, 176, 210)
EARTH, EARTH_D = (118, 100, 76), (90, 76, 58)
GREEN = (120, 220, 130)

def keyval(keys, t, default=0.0):
    """[[t,v],...] 선형 보간"""
    if not keys: return default
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1: return v0 + (v1 - v0) * ease((t - t0) / max(1e-6, t1 - t0))
    return keys[-1][1]

def dashed(d, x0, y0, x1, y1, c, step=6):
    L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / step))
    for i in range(0, n, 2):
        p0, p1 = i / n, min(1, (i + 1) / n)
        d.line([x0 + (x1 - x0) * p0, y0 + (y1 - y0) * p0, x0 + (x1 - x0) * p1, y0 + (y1 - y0) * p1], fill=c)

# ── 77편 평화의 댐 ──
BED = 300          # 강바닥 높이(y)
HMAX = 150         # 125m 높이 = 150px
DXL, DXR = 84, 220 # 바닥 폭(상류 면 왼쪽 ~ 하류 면 오른쪽)
CREST = 22         # 꼭대기 폭

def _face(hpx):
    """높이 hpx에서 상류 면 x, 하류 면 x"""
    cl = 152 - CREST / 2; cr = 152 + CREST / 2
    xl = DXL + (cl - DXL) * hpx / HMAX; xr = DXR + (cr - DXR) * hpx / HMAX
    return xl, xr

def dam_side(t, a):
    """댐 옆 단면(왼쪽=상류·북, 오른쪽=하류). mode는 없음: level[[t,0~1]](상류 물높이, 1=꼭대기), h[[t,m]](댐 높이 m, 80/125),
    flow(아래 수로로 흐르는 물), surge_t(상류에서 큰 물이 밀려옴), ghost(80m 점선), h_text(높이 자), tags[{text,at,t,color}], top, foot"""
    im = ui.grad(SKY0, SKY1); d = ImageDraw.Draw(im)
    ui.mountains(d, 200, (150, 166, 170), 4, 26); ui.mountains(d, 230, HILL, 9, 30)
    hm = keyval(a.get("h"), t, 125); hpx = HMAX * hm / 125
    lv = clamp(keyval(a.get("level"), t, 0.0)) * hpx
    # 땅·강바닥
    d.rectangle([0, BED, W, 345], fill=EARTH); d.rectangle([0, BED, W, BED + 2], fill=EARTH_D)
    rnd = random.Random(2)
    for i in range(30): x = rnd.uniform(0, W); y = rnd.uniform(BED + 6, 342); d.rectangle([x, y, x + 2, y + 1], fill=EARTH_D)
    # 평소 흐르는 물(얕게)
    d.rectangle([0, BED - 4, W, BED], fill=WATER)
    # 상류 고인 물
    if lv > 1:
        xl, _ = _face(lv); wy = BED - lv
        d.polygon([(0, wy), (xl, wy), (DXL, BED), (0, BED)], fill=WATER)
        for i in range(6):
            x = (i * 22 + t * 18) % (xl + 10) - 10
            if x < xl - 8: d.line([x, wy + 2, x + 8, wy + 2], fill=WATER_L)
    # 몰려오는 큰 물
    st = a.get("surge_t")
    if st is not None and t >= st:
        k = clamp((t - st) / 1.2); x = -40 + k * (DXL + 30)
        if k < 1:
            d.polygon([(x - 80, BED - 4), (x - 60, BED - 44), (x, BED - 30), (x + 14, BED - 4)], fill=WATER_D)
            for j in range(3): d.arc([x - 30 + j * 10, BED - 52, x + j * 10, BED - 28], 200, 330, fill=WATER_L, width=2)
            arrow(d, x - 30, BED - 60, x + 6, BED - 60, WATER_D, 2, 5)
    # 댐 몸체
    xl, xr = _face(hpx); top = BED - hpx
    d.polygon([(DXL, BED), (xl, top), (xr, top), (DXR, BED)], fill=ROCK, outline=INK)
    for i in range(1, int(hpx / 16) + 1):  # 층 줄무늬
        y = BED - i * 16; a1, b1 = _face(i * 16)
        d.line([a1 + 2, y, b1 - 2, y], fill=ROCK_D)
    d.line([xl + 1, top + 1, xr - 1, top + 1], fill=ROCK_L)
    # 아래 수로(바닥을 관통)
    d.rectangle([DXL - 2, BED - 14, DXR + 2, BED - 4], fill=(30, 34, 40), outline=INK)
    if a.get("flow", True):
        sp = 40 if lv < 2 else 70
        for i in range(8):
            x = DXL + ((i * 17 + t * sp) % (DXR - DXL))
            d.line([x, BED - 9, x + 7, BED - 9], fill=WATER_L)
        d.rectangle([DXR + 2, BED - 8, W, BED], fill=WATER_D if lv > 2 else WATER)
    # 80m 점선
    if a.get("ghost"):
        gy = BED - HMAX * 80 / 125; g0, g1 = _face(HMAX * 80 / 125)
        dashed(d, g0 - 30, gy, g1 + 40, gy, CREAM)
        label(d, g0 - 24, gy - 14, "80m", CREAM)
    # 높이 자
    if a.get("h_text"):
        rx = 236
        d.line([rx, BED, rx, top], fill=GOLD, width=2); d.line([rx - 4, top, rx + 4, top], fill=GOLD, width=2); d.line([rx - 4, BED, rx + 4, BED], fill=GOLD, width=2)
        label(d, rx - 6, (BED + top) / 2 - 6, a["h_text"].replace("{h}", str(int(round(hm)))), GOLD)
    for g in a.get("tags", []):
        if t >= g.get("t", 0): label(d, g["at"][0], g["at"][1], g["text"], col(g.get("color"), CREAM))
    frame(d, a)
    return im

def dam_front(t, a):
    """하류에서 본 댐 정면(개략): 골짜기를 가로막은 벽 + 바닥 수로 구멍(holes개), 평소엔 물이 구멍으로만 흐름.
    args: holes, hl_t(구멍 강조), tags[{text,at,t,color}], h_text(높이 자), top, foot"""
    im = ui.grad(SKY0, SKY1); d = ImageDraw.Draw(im)
    ui.mountains(d, 170, (150, 166, 170), 3, 24)
    # 골짜기 양쪽 산
    d.polygon([(0, 140), (60, 150), (70, 300), (0, 345)], fill=HILL); d.polygon([(W, 130), (204, 146), (196, 300), (W, 345)], fill=HILL)
    d.polygon([(0, 190), (40, 200), (60, 300), (0, 345)], fill=HILL_D); d.polygon([(W, 180), (226, 196), (210, 300), (W, 345)], fill=HILL_D)
    # 댐 벽
    d.polygon([(52, 150), (218, 150), (196, 300), (74, 300)], fill=ROCK, outline=INK)
    for i in range(1, 9):
        y = 150 + i * 16.6; dx = 22 * i / 9
        d.line([52 + dx + 2, y, 218 - dx - 2, y], fill=ROCK_D)
    d.rectangle([52, 146, 218, 151], fill=ROCK_L, outline=INK)
    # 바닥 수로 구멍
    n = a.get("holes", 4); ht = a.get("hl_t")
    on = ht is not None and t >= ht and int((t - ht) * 4) % 2 == 0
    for i in range(n):
        cx = 135 + (i - (n - 1) / 2) * 24
        d.rectangle([cx - 7, 284, cx + 7, 300], fill=(26, 30, 36), outline=GOLD if on else INK)
        d.pieslice([cx - 7, 277, cx + 7, 291], 180, 360, fill=(26, 30, 36))
        for j in range(3):
            y = 300 + ((t * 30 + j * 7 + i * 3) % 20)
            d.line([cx - 4 + j * 4, 300, cx - 4 + j * 4, y], fill=WATER_L)
    d.polygon([(60, 345), (110, 300), (160, 300), (210, 345)], fill=WATER)
    if a.get("h_text"):
        rx = 232
        d.line([rx, 300, rx, 150], fill=GOLD, width=2); d.line([rx - 4, 150, rx + 4, 150], fill=GOLD, width=2); d.line([rx - 4, 300, rx + 4, 300], fill=GOLD, width=2)
        label(d, rx - 8, 218, a["h_text"], GOLD)
    for g in a.get("tags", []):
        if t >= g.get("t", 0): label(d, g["at"][0], g["at"][1], g["text"], col(g.get("color"), CREAM))
    frame(d, a)
    return im

def dam(t, a):
    """평화의 댐(개략). mode=side(옆 단면: level·h·flow·surge_t·ghost·h_text·tags)|front(하류 정면: holes·hl_t·h_text·tags), top, foot"""
    return dam_front(t, a) if a.get("mode") == "front" else dam_side(t, a)

def rivchain(t, a):
    """강줄기 개략도(왼=상류·북 → 오른=하류·남): 위쪽 큰 댐(물 가득) — 거리 괄호 — 아래쪽 빈 댐. 가운데 점선 경계.
    args: up_text, down_text, dist_text, dist_t, line_text(점선 이름, 없으면 점선 안 그림), wave_t(큰 물이 흘러 내려옴), top, foot"""
    im = ui.grad((40, 52, 62), (70, 84, 92)); d = ImageDraw.Draw(im)
    y = 250
    d.rectangle([0, y, W, 345], fill=(60, 70, 60))
    # 강줄기
    pts = [(0, y - 4)]
    for x in range(0, W + 10, 10): pts.append((x, y - 4 + 3 * math.sin(x / 30)))
    d.line(pts, fill=WATER, width=5)
    # 위쪽 댐(물 가득)
    d.rectangle([20, y - 40, 74, y - 2], fill=WATER); d.polygon([(74, y - 46), (86, y - 46), (92, y), (70, y)], fill=ROCK, outline=INK)
    label(d, 54, y - 64, a.get("up_text", "임남댐"), CYAN)
    # 아래쪽 댐(빈 댐)
    d.polygon([(206, y - 50), (218, y - 50), (226, y), (198, y)], fill=ROCK, outline=INK)
    d.rectangle([200, y - 8, 224, y - 3], fill=(26, 30, 36))
    label(d, 212, y - 68, a.get("down_text", "평화의 댐"), GOLD)
    if a.get("line_text"):
        dashed(d, 140, 130, 140, 330, RED, 5); label(d, 140, 314, a["line_text"], RED)
    dt = a.get("dist_t", 0.6)
    if a.get("dist_text") and t >= dt:
        k = eout((t - dt) / 0.8); x1 = 92 + (198 - 92) * k
        d.line([92, y + 22, x1, y + 22], fill=CREAM, width=2); d.line([92, y + 16, 92, y + 28], fill=CREAM, width=2)
        if k >= 1: d.line([198, y + 16, 198, y + 28], fill=CREAM, width=2); label(d, 145, y + 32, a["dist_text"], CREAM)
    wt = a.get("wave_t")
    if wt is not None and t >= wt:
        k = clamp((t - wt) / 2.0); x = 92 + k * (198 - 92 - 8)
        d.ellipse([x - 10, y - 14, x + 10, y + 4], fill=WATER_D); arrow(d, x - 4, y - 22, x + 14, y - 22, WATER_L, 2, 4)
        if k >= 1: d.rectangle([150, y - 34, 198, y - 4], fill=WATER_D)
    frame(d, a)
    return im

# ── 78편 105mm vs 155mm ──
SHELL, SHELL_D, BAND, FUZE = (120, 128, 96), (84, 92, 66), (196, 120, 70), (176, 176, 170)
PX_MM = 0.33   # 지름 1mm = 0.33px (155mm ≈ 51px)

def draw_shell(d, cx, base, dmm, cut=False, fill_c=GOLD, k=1.0):
    """세운 포탄(개략, 위=탄두). 길이/지름 비는 같게 둔 모식도"""
    w = dmm * PX_MM * k; L = w * 3.0; r = w / 2
    body0 = base - L * 0.62
    d.rectangle([cx - r, body0, cx + r, base - 6], fill=SHELL, outline=INK)
    d.polygon([(cx - r, base - 6), (cx + r, base - 6), (cx + r * 0.82, base), (cx - r * 0.82, base)], fill=SHELL_D, outline=INK)
    d.rectangle([cx - r - 1, base - 18, cx + r + 1, base - 13], fill=BAND, outline=INK)
    nose = [(cx - r, body0)]
    for i in range(1, 11):
        p = i / 10; nose.append((cx - r * math.cos(p * math.pi / 2) * (1 - 0.18 * p), body0 - L * 0.32 * math.sin(p * math.pi / 2)))
    tip = nose[-1][1]
    nose += [(2 * cx - x, y) for x, y in reversed(nose)]
    d.polygon(nose, fill=SHELL, outline=INK)
    d.polygon([(cx - r * 0.3, tip + L * 0.08), (cx + r * 0.3, tip + L * 0.08), (cx, tip - 4)], fill=FUZE, outline=INK)
    d.line([cx - r + 3, body0 + 4, cx - r + 3, base - 22], fill=(150, 158, 120))
    if cut:  # 작약(가운데 노랑)
        ir = r * 0.62
        d.rectangle([cx - ir, body0 - L * 0.12, cx + ir, base - 24], fill=fill_c, outline=INK)
        d.pieslice([cx - ir, body0 - L * 0.12 - ir, cx + ir, body0 - L * 0.12 + ir], 180, 360, fill=fill_c, outline=INK)
    return tip

def shells(t, a):
    """105mm·155mm 포탄 나란히(개략, 지름 비율만 실제와 같게). mode=size(지름 자 + left/right 글)|fill(단면: 작약 노랑, fill_t)|bore(포구 정면 원 두 개: 안지름 화살표).
    args: left_text, right_text, sub_l, sub_r(아래 작은 글, sub_t), grow[t0,t1](커지며 등장), top, foot"""
    im = ui.grad((54, 58, 52), (92, 96, 84)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "size")
    d.rectangle([0, 318, W, 345], fill=(70, 70, 64)); d.rectangle([0, 318, W, 320], fill=(100, 100, 92))
    if mode == "bore":
        for cx, dmm, txt, c in ((66, 105, a.get("left_text", "105mm"), CYAN), (192, 155, a.get("right_text", "155mm"), GOLD)):
            r = dmm * 0.36; cy = 214
            d.ellipse([cx - r - 12, cy - r - 12, cx + r + 12, cy + r + 12], fill=(92, 100, 74), outline=INK)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(14, 16, 14), outline=INK)
            for i in range(12):
                an = i * math.pi / 6 + 0.2; d.line([cx + r * 0.85 * math.cos(an), cy + r * 0.85 * math.sin(an), cx + r * math.cos(an), cy + r * math.sin(an)], fill=(60, 64, 56))
            k = eout((t - a.get("arrow_t", 0.6)) / 0.6)
            if k > 0:
                d.line([cx - r * k, cy, cx + r * k, cy], fill=c, width=2)
                if k >= 1: arrow(d, cx, cy, cx - r + 1, cy, c, 2, 4); arrow(d, cx, cy, cx + r - 1, cy, c, 2, 4); label(d, cx, cy + r + 20, txt, c)
        frame(d, a)
        return im
    g0, g1 = a.get("grow", [0.0, 0.01]); kg = eout((t - g0) / max(0.01, g1 - g0))
    ft = a.get("fill_t", 0.6)
    for cx, dmm, txt, sub, c in ((84, 105, a.get("left_text"), a.get("sub_l"), CYAN), (188, 155, a.get("right_text"), a.get("sub_r"), GOLD)):
        draw_shell(d, cx, 316, dmm, cut=(mode == "fill" and t >= ft), k=max(0.4, kg))
        w = dmm * PX_MM * kg
        if mode == "size" and kg >= 1:
            d.line([cx - w / 2, 330, cx + w / 2, 330], fill=c, width=2)
            d.line([cx - w / 2, 326, cx - w / 2, 334], fill=c); d.line([cx + w / 2, 326, cx + w / 2, 334], fill=c)
        if txt and kg >= 1: label(d, cx, 108, txt, c)
        if sub and t >= a.get("sub_t", 1.2): label(d, cx, 126, sub, CREAM)
    frame(d, a)
    return im

def _cube(d, x, y, s, face=(120, 128, 96), grid=0):
    """등각 정육면체: (x,y)=앞 아래 모서리, s=변"""
    dx, dy = s * 0.5, s * 0.3
    front = [(x, y), (x + s, y), (x + s, y - s), (x, y - s)]
    topf = [(x, y - s), (x + s, y - s), (x + s + dx, y - s - dy), (x + dx, y - s - dy)]
    side = [(x + s, y), (x + s + dx, y - dy), (x + s + dx, y - s - dy), (x + s, y - s)]
    d.polygon(front, fill=face, outline=INK)
    d.polygon(topf, fill=tuple(min(255, c + 30) for c in face), outline=INK)
    d.polygon(side, fill=tuple(int(c * 0.72) for c in face), outline=INK)
    if grid:
        for i in range(1, grid):
            p = i / grid
            d.line([x + s * p, y, x + s * p, y - s], fill=INK); d.line([x, y - s * p, x + s, y - s * p], fill=INK)
            d.line([x + s * p, y - s, x + s * p + dx, y - s - dy], fill=INK); d.line([x + dx * p, y - s - dy * p, x + s + dx * p, y - s - dy * p], fill=INK)
            d.line([x + s + dx * p, y - dy * p, x + s + dx * p, y - s - dy * p], fill=INK); d.line([x + s, y - s * p, x + s + dx, y - s * p - dy], fill=INK)

def cubes(t, a):
    """크기 1 정육면체 vs 1.5배 정육면체(개념도): 가로·세로·높이가 모두 1.5배 → 부피 약 3.4배.
    args: edge_t(변마다 ×1.5 표시), result_t+result_text, left_text, right_text, top, foot"""
    im = ui.grad((48, 52, 60), (84, 88, 96)); d = ImageDraw.Draw(im)
    s0 = 46; s1 = s0 * 1.5
    _cube(d, 30, 286, s0, (110, 170, 200)); _cube(d, 128, 286, s1, (210, 170, 80))
    label(d, 30 + s0 * 0.75, 196, a.get("left_text", "1"), CYAN); label(d, 128 + s1 * 0.75, 176, a.get("right_text", "?"), GOLD)
    et = a.get("edge_t", 0.6)
    if t >= et:
        x, y, s = 128, 286, s1; dx, dy = s * 0.5, s * 0.3
        k = int(clamp((t - et) / 0.4) * 3 + 0.999)
        marks = [((x + s / 2, y + 6), "×1.5"), ((x + s + dx + 22, y - s / 2 - dy / 2 - 6), "×1.5"), ((x + s + dx * 0.5 + 8, y - s - dy - 18), "×1.5")]
        for i in range(min(3, k)): label(d, marks[i][0][0], marks[i][0][1], marks[i][1], RED)
    rt = a.get("result_t")
    if rt is not None and t >= rt and a.get("result_text"):
        s = a["result_text"]; w = FB11.getlength(s) + 16; x = (W - w) / 2
        d.rectangle([x, 136, x + w, 158], fill=(20, 24, 32), outline=GOLD); ui.ktext(d, (x + 8, 141), s, GOLD, FB11)
    frame(d, a)
    return im

OLV, OLV_D, OLV_L = (98, 110, 70), (66, 76, 48), (130, 142, 96)

def _truck(d, x, gy, bed=True):
    """옆모습 5톤급 트럭(개략, 앞=오른쪽). x=차체 뒤끝"""
    d.rectangle([x, gy - 34, x + 96, gy - 14], fill=OLV, outline=INK)          # 적재함/차대
    d.rectangle([x + 96, gy - 44, x + 128, gy - 14], fill=OLV_L, outline=INK)  # 운전석
    d.rectangle([x + 106, gy - 40, x + 122, gy - 30], fill=(170, 196, 200))
    for wx in (x + 20, x + 44, x + 112):
        d.ellipse([wx - 10, gy - 20, wx + 10, gy], fill=(36, 36, 36), outline=INK); d.ellipse([wx - 3, gy - 13, wx + 3, gy - 7], fill=(110, 110, 110))

def _gun(d, px, py, elev, L=72, towed=False):
    """포(개략): 회전축 (px,py), elev 도(왼쪽 위로)"""
    an = math.radians(180 - elev); ca, sa = math.cos(an), -math.sin(an)
    ex, ey = px + ca * L, py + sa * L
    d.line([px, py, ex, ey], fill=(60, 68, 44), width=5); d.line([px, py, px + ca * 20, py + sa * 20], fill=(46, 52, 34), width=8)
    d.rectangle([px - 8, py - 6, px + 8, py + 6], fill=OLV_D, outline=INK)
    if towed:
        d.polygon([(px - 6, py - 12), (px + 10, py - 12), (px + 10, py + 2), (px - 6, py + 2)], fill=OLV, outline=INK)  # 방패
    return ex, ey

def _person(d, x, gy, c=(90, 100, 80)):
    d.rectangle([x - 3, gy - 18, x + 3, gy - 6], fill=c); d.rectangle([x - 3, gy - 6, x - 1, gy], fill=(50, 50, 46)); d.rectangle([x + 1, gy - 6, x + 3, gy], fill=(50, 50, 46))
    d.ellipse([x - 3, gy - 25, x + 3, gy - 19], fill=(150, 120, 96))

def howitzer(t, a):
    """포 옆모습(개략, 들판). mode=towed(트럭이 바퀴 달린 견인포를 끌고 옴 → stop_t 정차 → crew명이 내려 포를 펼침)|sp(트럭 적재함에 포를 얹음 → stop_t 정차 → 받침 내리고 포를 듦 → fire_t 발사)|load(적재함 탄 칸이 n개 켜짐, load_t).
    args: stop_t, crew, fire_t, chip+chip_t(위 칩), clock(정차 후 초 카운트 표시), tags[{text,at,t,color}], top, foot"""
    im = ui.grad((150, 176, 196), (206, 214, 206)); d = ImageDraw.Draw(im); gy = 292
    ui.mountains(d, 236, (150, 166, 160), 6, 20)
    d.rectangle([0, gy, W, 345], fill=(122, 132, 92)); d.rectangle([0, gy, W, gy + 2], fill=(146, 156, 110))
    mode = a.get("mode", "sp"); st = a.get("stop_t", 1.2)
    drive = clamp(t / max(0.1, st)); x = -140 + eout(drive) * 190
    if mode == "towed":
        x = -170 + eout(drive) * 200
        _truck(d, x + 84, gy)
        # 견인포: 바퀴 + 다리 → 트럭 고리
        k = clamp((t - st - 0.4) / 1.2)
        wx = x + 30; d.line([wx, gy - 12, x + 84, gy - 22 + 10 * k], fill=(60, 68, 44), width=3)
        d.ellipse([wx - 11, gy - 22, wx + 11, gy], fill=(36, 36, 36), outline=INK)
        _gun(d, wx, gy - 16, 8 + 30 * k, 60, towed=True)
        n = a.get("crew", 0)
        for i in range(n):
            p = clamp((t - st - 0.2 - i * 0.08) / 0.8)
            if p <= 0: continue
            _person(d, x + 200 - p * (190 - i * 13), gy)
    else:
        _truck(d, x, gy)
        k = clamp((t - st - 0.3) / 1.0)
        if k > 0:  # 받침(뒤 잭) 내림
            d.rectangle([x - 4, gy - 30, x + 2, gy - 30 + 30 * k], fill=OLV_D, outline=INK)
        ex, ey = _gun(d, x + 40, gy - 44, 4 + 36 * k, 80)
        if mode == "load":
            n = a.get("n", 12); lt = a.get("load_t", 0.4); lit = int(clamp((t - lt) / 1.6) * n)
            for i in range(n):
                cx = x + 58 + (i % 6) * 6; cy = gy - 30 + (i // 6) * 6
                d.rectangle([cx, cy, cx + 4, cy + 4], fill=GOLD if i < lit else (70, 70, 60))
        ftm = a.get("fire_t")
        if ftm is not None and t >= ftm:
            ui.smoke(d, (ex, ey), t - ftm, seed=3, n=10, col=(200, 196, 184))
            im = ui.flash(im, (ex, ey), 10, t - ftm); d = ImageDraw.Draw(im)
        if a.get("clock") and t >= st:
            s = f"정차 후 {min(a['clock'], t - st):.0f}초" if a.get("clock_fmt") is None else a["clock_fmt"]
            label(d, 200, 120, s, CREAM)
    ct = a.get("chip_t", 0.3)
    if a.get("chip") and t >= ct: label(d, 135, 118, a["chip"], GOLD)
    for g in a.get("tags", []):
        if t >= g.get("t", 0): label(d, g["at"][0], g["at"][1], g["text"], col(g.get("color"), CREAM))
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "dam":      _k(dam, "평화의 댐(개략). mode=side(옆 단면, 왼=상류: level[[t,0~1]] 상류 물높이, h[[t,m]] 댐 높이 80/125, flow, surge_t 큰 물 밀려옴, ghost 80m 점선, h_text '{h}m' 높이 자, tags[{text,at,t,color}])|front(하류 정면: holes 바닥 수로 수, hl_t 깜빡, h_text, tags), top, foot"),
    "rivchain": _k(rivchain, "강줄기 개략도(왼=상류·북→오른=하류·남): 물 가득한 위쪽 댐—거리 괄호—빈 아래쪽 댐. args: up_text, down_text, dist_text, dist_t, line_text(가운데 빨간 점선 이름), wave_t(큰 물이 내려옴), top, foot"),
    "shells":   _k(shells, "105mm·155mm 포탄 나란히(개략, 지름 비율만 실제). mode=size(지름 자, grow[t0,t1])|fill(단면 작약 노랑, fill_t)|bore(포구 정면 원 2개 안지름 화살표, arrow_t). args: left_text, right_text, sub_l, sub_r, sub_t, top, foot"),
    "cubes":    _k(cubes, "정육면체 1 vs 1.5배(개념도): edge_t에 변마다 ×1.5, result_t+result_text(가운데 결과 띠), left_text, right_text, top, foot"),
    "howitzer": _k(howitzer, "포 옆모습(개략, 들판). mode=towed(트럭+견인포, stop_t 정차, crew명 내려 펼침)|sp(트럭 적재함에 포, stop_t 정차→받침·포 들기, fire_t 발사, clock 정차 후 초)|load(적재함 탄 n칸 켜짐, load_t). args: chip+chip_t, tags, top, foot"),
}
