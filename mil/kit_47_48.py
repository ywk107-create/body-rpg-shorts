"""47편 헬기 원리(airfoil·heli·topview·swash), 48편 공중급유기 KC-330(mrtt·boomop).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
모두 원리 설명용 개략 그림(실제 기체 치수·구조·성능과 다름, 특정 기체 아님)."""
import math, random
from PIL import ImageDraw
import ui
from ui import W, INK, CREAM, GOLD, RED, CYAN, F11, FB11
from kit import clamp, ease, eout
from kit_43_44 import chip_c, frame, arrow, rot
from kit_45_46 import jet_icon, cloud, mix

OLIVE, OLIVE_D, OLIVE_L = (96, 108, 66), (62, 72, 44), (128, 142, 90)
GRAYB, GRAYB_D = (70, 74, 80), (44, 46, 52)
WHITE_P, WHITE_D = (232, 234, 236), (176, 182, 190)
GLASS = (120, 170, 200)
AIR = (150, 210, 236)

def keyval(keys, t, default=0.0):
    """[[t,v],...] 선형 보간(부드럽게)"""
    if not keys: return default
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1: return v0 + (v1 - v0) * ease((t - t0) / max(1e-6, t1 - t0))
    return keys[-1][1]

def sky(t, ground=True, scroll=0.0):
    im = ui.grad((92, 146, 200), (188, 214, 232)); d = ImageDraw.Draw(im)
    r = random.Random(5)
    for i in range(5):
        x = (r.uniform(0, 330) - scroll * r.uniform(0.3, 0.6) - t * 6) % 330 - 40
        cloud(d, x, r.uniform(110, 200), r.uniform(0.5, 1.0), (232, 240, 246))
    if ground:
        d.rectangle([0, 318, W, 345], fill=(108, 132, 76))
        for i in range(12):
            x = (i * 31 - scroll) % 300 - 15
            d.rectangle([x, 318, x + 10, 321], fill=(86, 108, 60))
    return im, d

def label(d, xy, s, c=CREAM, font=FB11):
    ui.ktext(d, xy, s, c, font)

# ---------------- 47편: 헬기 ----------------
def airfoil_pts(cx, cy, chord, an):
    """대칭 날개 단면(NACA 0015 근사). an=받음각(라디안, +는 앞이 들림). 앞이 왼쪽"""
    up, lo = [], []
    for i in range(25):
        x = (i / 24) ** 1.6
        yt = 5 * 0.15 * (0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1015 * x ** 4)
        up.append(((x - 0.3) * chord, -yt * chord)); lo.append(((x - 0.3) * chord, yt * chord))
    pts = up + lo[::-1]
    return rot(pts, cx, cy, an)

def airfoil(t, a):
    """로터 날개 하나의 단면 + 공기 흐름 + 양력 화살표. args: ang[[t,도]], lift_text, ang_text, air_text, top, foot"""
    im = ui.grad((30, 44, 66), (58, 78, 104)); d = ImageDraw.Draw(im)
    deg = keyval(a.get("ang", [[0, 4]]), t, 4); an = math.radians(deg)
    cx, cy = 140, 228
    # 공기 흐름(왼쪽에서 오른쪽, 날개 위는 휘어 지나감)
    for k in range(9):
        y0 = 150 + k * 18
        pts = []
        for i in range(29):
            x = -10 + i * 10
            dy = y0 - cy
            bend = math.exp(-((x - cx) / 70) ** 2) * (10 if dy < 0 else 4) * (1 if dy < 0 else -1) * (1 - min(1, abs(dy) / 90))
            yy = y0 - bend - (x - cx) * math.sin(an) * 0.35 * math.exp(-(abs(dy) / 60)) * (1 if x > cx else 0)
            pts.append((x, yy))
        d.line(pts, fill=(70, 104, 132), width=1)
        for j in range(3):
            q = ((t * 0.9 + j / 3 + k * 0.13) % 1)
            i = int(q * 28); x, y = pts[i]
            d.rectangle([x - 2, y - 1, x + 2, y + 1], fill=AIR)
    d.polygon(airfoil_pts(cx, cy, 150, an), fill=(200, 206, 214), outline=INK)
    # 받음각 표시
    d.line([cx - 70, cy, cx + 90, cy], fill=(110, 120, 140), width=1)
    if a.get("ang_text"):
        label(d, (18, 300), a["ang_text"], GOLD)
    L = 26 + deg * 5
    arrow(d, cx, cy - 12, cx, cy - 12 - L, GOLD, 4, 8)
    if a.get("lift_text"): label(d, (cx + 8, cy - 12 - L), a["lift_text"], GOLD)
    if a.get("air_text"): label(d, (10, 128), a["air_text"], AIR, F11)
    frame(d, a)
    return im

def heli(d, cx, cy, s=1.0, tilt=0.0, ph=0.0, body=OLIVE, pitch=0.0):
    """옆에서 본 단순 헬기(오른쪽이 앞). tilt=회전면 기울기(도, +는 앞이 숙여짐), pitch=몸통 기울기(도)"""
    pr = math.radians(pitch)
    def P(pts): return rot([(x * s, y * s) for x, y in pts], cx, cy, pr)
    d.polygon(P([(-24, -4), (-82, -2), (-82, 2), (-20, 8)]), fill=mix(body, INK, 0.2), outline=INK)   # 꼬리 붐
    d.polygon(P([(-80, -2), (-90, -18), (-84, -18), (-74, -2)]), fill=mix(body, INK, 0.25), outline=INK)  # 꼬리 날개
    d.polygon(P([(-28, -10), (6, -16), (24, -10), (32, 2), (24, 12), (-22, 12), (-30, 2)]), fill=body, outline=INK)  # 몸통
    d.polygon(P([(10, -13), (22, -9), (30, 1), (14, 1)]), fill=GLASS, outline=INK)  # 조종석
    for x0, x1, y in ((-20, 22, 20),):
        d.line(P([(x0, y), (x1, y)]), fill=INK, width=2)
        d.line(P([(-12, 12), (-14, y)]), fill=INK, width=2); d.line(P([(14, 12), (16, y)]), fill=INK, width=2)
    # 꼬리 로터(옆에서 보면 원판)
    tx, ty = P([(-86, -6)])[0]
    rr = 9 * s
    d.ellipse([tx - rr, ty - rr, tx + rr, ty + rr], outline=(90, 96, 104))
    bl = ph * 3.1
    d.line([tx - rr * math.cos(bl), ty - rr * math.sin(bl), tx + rr * math.cos(bl), ty + rr * math.sin(bl)], fill=GRAYB, width=2)
    # 마스트 + 주 로터(회전면)
    mx, my = P([(0, -16)])[0]; hx, hy = P([(0, -24)])[0]
    d.line([mx, my, hx, hy], fill=GRAYB_D, width=3)
    tr = math.radians(tilt) + pr
    R = 78 * s
    x0, y0 = hx - R * math.cos(tr), hy - R * math.sin(tr)
    x1, y1 = hx + R * math.cos(tr), hy + R * math.sin(tr)
    d.line([x0, y0, x1, y1], fill=(150, 156, 164), width=2)
    for k in range(2):  # 회전하는 날개 깜빡
        c = math.cos(ph * 5 + k * math.pi)
        d.line([hx, hy, hx + R * c * math.cos(tr), hy + R * c * math.sin(tr)], fill=GRAYB, width=3)
    d.ellipse([hx - 3, hy - 3, hx + 3, hy + 3], fill=GRAYB_D)
    return hx, hy, tr

def lever(d, x, y, kind, v, text):
    """조종간 작은 그림. kind=collective(위로 당김 v 0~1)|cyclic(앞으로 기울임 v 0~1)|pedal(-1~1)"""
    d.rectangle([x - 2, y - 2, x + 62, y + 46], fill=(26, 30, 34), outline=(90, 96, 104))
    bx, by = x + 14, y + 38
    if kind == "collective":
        an = math.radians(-12 - 26 * v)
        ex, ey = bx + 34 * math.cos(an), by + 34 * math.sin(an)
        d.line([bx, by, ex, ey], fill=(200, 200, 190), width=3); d.rectangle([ex - 3, ey - 3, ex + 3, ey + 3], fill=GOLD)
    elif kind == "cyclic":
        bx = x + 30; an = math.radians(-90 + 28 * v)
        ex, ey = bx + 32 * math.cos(an), by + 32 * math.sin(an)
        d.line([bx, by, ex, ey], fill=(200, 200, 190), width=3); d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=GOLD)
    else:
        for i, sx in enumerate((-1, 1)):
            push = max(0, v * sx)
            d.rectangle([x + 10 + i * 26, y + 16 + push * 8, x + 26 + i * 26, y + 30 + push * 8], fill=GOLD if push > 0.2 else (160, 160, 150), outline=INK)
    ui.ktext(d, (x + 2, y - 15), text, GOLD, FB11)

def heli_scene(t, a):
    """옆에서 본 헬기. mode=hover(내려 미는 바람·양력/무게)|climb(집단 피치: 위로)|tilt(주기 피치: 회전면 기울어 앞으로)|auto(엔진 꺼짐: 아래서 올라오는 바람에 로터가 돎).
    args: t0, lift_text, weight_text, air_text, lever_text, chip, chip_t, top, foot"""
    mode = a.get("mode", "hover"); t0 = a.get("t0", 0.8)
    p = eout((t - t0) / 2.4)
    scroll = 0.0; tilt = 0.0; pitch = 0.0
    cx, cy = 140, 222 + math.sin(t * 2) * 1.5
    if mode == "climb": cy = 284 - 58 * p + math.sin(t * 2) * 1.2
    if mode == "tilt":
        tilt = 11 * eout((t - t0) / 0.8); pitch = 5 * eout((t - t0) / 0.8)
        scroll = max(0, t - t0) ** 1.4 * 60
    if mode == "auto": cy = 150 + 26 * t
    im, d = sky(t, True, scroll)
    if mode == "auto" and cy > 230: cy = 230 + (cy - 230) * 0.4
    ph = t * (6 if mode != "auto" else 4.5)
    # 내려 미는 바람(hover·climb·tilt)
    if mode in ("hover", "climb", "tilt"):
        r = random.Random(9)
        for i in range(26):
            q = (t * 1.3 + r.random()) % 1
            x = cx + r.uniform(-70, 70) * (1 + q * 0.4) - 18 * q * (tilt / 11 if tilt else 0)
            y = cy - 16 + q * 120
            if y < 318: d.line([x, y, x, y + 6], fill=AIR, width=1)
    hx, hy, tr = heli(d, cx, cy, 1.0, tilt, ph, pitch=pitch)
    if mode == "auto":  # 아래에서 올라오는 공기
        r = random.Random(4)
        for i in range(22):
            q = (t * 1.1 + r.random()) % 1
            x = cx + r.uniform(-74, 74); y = cy + 60 - q * 110
            arrow(d, x, y + 8, x, y, CYAN, 1, 3)
        if a.get("air_text"): label(d, (12, 300), a["air_text"], CYAN)
    # 양력(로터 회전면에 수직) / 무게
    Lk = {"hover": 1.0, "climb": 1.0 + 0.35 * clamp((t - t0) / 0.6) * (1 - clamp((t - t0 - 2.6) / 0.6) * 0.5), "tilt": 1.15, "auto": 0.8}[mode]
    L = (50 if mode == "climb" else 56) * Lk; nx, ny = math.sin(tr), -math.cos(tr)
    arrow(d, hx, hy - 4, hx + nx * L, hy - 4 + ny * L, GOLD, 4, 8)
    if a.get("lift_text"): label(d, (hx + nx * L + 8, hy + ny * L - 8), a["lift_text"], GOLD)
    if mode == "tilt" and t > t0 + 0.6:
        arrow(d, hx, hy - 4, hx + nx * L, hy - 4, RED, 2, 5)
        label(d, (hx + nx * L + 6, hy - 14), a.get("fwd_text", "앞으로"), RED)
    if a.get("weight_text"):
        arrow(d, cx - 4, cy + 14, cx - 4, cy + 58, RED, 4, 8)
        label(d, (cx + 4, cy + 46), a["weight_text"], RED)
    if a.get("lever_text"):
        v = {"climb": clamp((t - t0 + 0.4) / 0.6), "tilt": clamp((t - t0 + 0.3) / 0.6)}.get(mode, 0)
        lever(d, 196, 262, "collective" if mode in ("climb", "auto", "hover") else "cyclic", v if mode != "auto" else 0.1, a["lever_text"])
    if a.get("chip") and t >= a.get("chip_t", 0.4):
        if mode != "auto" or int(t * 3) % 3: chip_c(d, 120, a["chip"], RED if mode == "auto" else GOLD)
    frame(d, a)
    return im

def top_heli(d, cx, cy, body_an, ph, s=1.0, tail_push=0.0, rotor=True, twin=False):
    """위에서 본 헬기(위쪽이 앞). body_an=몸통 회전(라디안). 주 로터 4날개는 반시계(ph 증가)"""
    def P(pts): return rot([(x * s, y * s) for x, y in pts], cx, cy, body_an)
    if twin:
        d.polygon(P([(-14, -78), (14, -78), (16, 78), (-16, 78)]), fill=OLIVE, outline=INK)
        d.polygon(P([(-9, -78), (9, -78), (6, -88), (-6, -88)]), fill=GLASS, outline=INK)
        for hy, sg in ((-56, 1), (56, -1)):
            hx_, hy_ = P([(0, hy)])[0]
            for k in range(3):
                an = sg * ph * 4 + k * 2 * math.pi / 3
                d.line([hx_, hy_, hx_ + 62 * s * math.cos(an), hy_ + 62 * s * math.sin(an)], fill=GRAYB, width=3)
            d.ellipse([hx_ - 62 * s, hy_ - 62 * s, hx_ + 62 * s, hy_ + 62 * s], outline=(120, 126, 134))
            d.ellipse([hx_ - 4, hy_ - 4, hx_ + 4, hy_ + 4], fill=GRAYB_D)
        return
    d.polygon(P([(-4, 20), (4, 20), (3, 96), (-3, 96)]), fill=mix(OLIVE, INK, 0.2), outline=INK)    # 꼬리 붐
    d.polygon(P([(-17, -30), (17, -30), (20, 0), (13, 24), (-13, 24), (-20, 0)]), fill=OLIVE, outline=INK)
    d.polygon(P([(-12, -30), (12, -30), (8, -42), (-8, -42)]), fill=GLASS, outline=INK)
    # 꼬리 로터(오른쪽 옆에 붙음)
    d.line(P([(6, 86), (6, 104)]), fill=GRAYB, width=3)
    if tail_push:
        tx, ty = P([(10, 95)])[0]
        ex, ey = P([(10 + 34 * tail_push, 95)])[0]
        arrow(d, tx, ty, ex, ey, CYAN, 3, 6)
    if rotor:
        for k in range(4):
            an = -ph * 4 + k * math.pi / 2
            d.line([cx, cy, cx + 92 * s * math.cos(an), cy + 92 * s * math.sin(an)], fill=GRAYB, width=3)
        d.ellipse([cx - 92 * s, cy - 92 * s, cx + 92 * s, cy + 92 * s], outline=(120, 126, 134))
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=GRAYB_D)

def curl(d, cx, cy, r, a0, a1, c, w=2):
    """원호 화살표(도, 시계 방향 증가)"""
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(int(a0), int(a1), 4 if a1 > a0 else -4)]
    if len(pts) < 2: return
    d.line(pts, fill=c, width=w)
    arrow(d, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1], c, w, 6)

def topview(t, a):
    """위에서 본 헬기. mode=torque(로터 반시계 → 몸통 시계로 돌아감)|tail(꼬리 로터 바람으로 버팀)|yaw(페달로 기수 돌림)|twin(로터 둘이 반대로 돎).
    args: t0, rotor_text, body_text, tail_text, pedal_text, twin_text, top, foot"""
    im = ui.grad((84, 104, 70), (112, 132, 88)); d = ImageDraw.Draw(im)
    for i in range(14):  # 땅 무늬
        r = random.Random(i); x, y = r.uniform(0, 270), r.uniform(105, 340)
        d.rectangle([x, y, x + 8, y + 3], fill=(98, 120, 80))
    mode = a.get("mode", "torque"); t0 = a.get("t0", 0.8)
    cx, cy = 135, 214; ph = t * 1.6
    if mode == "twin":
        top_heli(d, cx, cy, 0, ph, 1.0, twin=True)
        curl(d, cx, cy - 56, 72, -150, -40, GOLD); curl(d, cx, cy + 56, 72, 150, 40, CYAN)
        if a.get("twin_text"): chip_c(d, 314, a["twin_text"], GOLD)
        frame(d, a); return im
    body = 0.0; push = 0.0
    if mode == "torque": body = 0.9 * max(0, t - t0) ** 1.5
    if mode == "tail": push = 1.0 if t > t0 else 0.0; body = math.sin(t * 2) * 0.02
    if mode == "yaw":
        v = math.sin(clamp((t - t0) / 2.6) * math.pi) if t > t0 else 0
        body = 0.7 * ease(clamp((t - t0) / 2.6)); push = 1.0 + 0.6 * v
    top_heli(d, cx, cy, body, ph, 1.0, push)
    # 로터 방향 화살표
    curl(d, cx, cy, 104, -30, -150, GOLD, 2)
    if a.get("rotor_text"): label(d, (14, 124), a["rotor_text"], GOLD)
    if mode == "torque" and t > t0:
        curl(d, cx, cy, 40, 200, 320, RED, 3)
        if a.get("body_text"): chip_c(d, 314, a["body_text"], RED)
    if mode in ("tail", "yaw") and a.get("tail_text") and t > t0:
        label(d, (170, 300), a["tail_text"], CYAN)
    if mode == "yaw":
        lever(d, 12, 272, "pedal", 1 if t > t0 and t < t0 + 2.6 else 0, a.get("pedal_text", "페달"))
    frame(d, a)
    return im

def swash(t, a):
    """스와시플레이트 개략 단면. mode=collective(판이 위로 → 양쪽 날개 각도↑)|cyclic(판이 기울어 → 한쪽↑ 한쪽↓).
    args: t0, plate_text, blade_text, top, foot"""
    im = ui.grad((28, 34, 44), (52, 60, 74)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "collective"); t0 = a.get("t0", 0.8)
    p = math.sin(clamp((t - t0) / 3.0) * math.pi) if t > t0 else 0.0
    cx = 135; hub = 160
    d.rectangle([cx - 3, hub, cx + 3, 330], fill=(140, 146, 156), outline=INK)   # 마스트
    lift = 14 * p if mode == "collective" else 0
    tilt = math.radians(9 * p) if mode == "cyclic" else 0
    py = 262 - lift
    def plate(y, half, c, th):
        pts = rot([(-half, -th), (half, -th), (half, th), (-half, th)], cx, y, tilt)
        d.polygon(pts, fill=c, outline=INK)
    plate(py + 9, 52, (120, 126, 136), 4)   # 아래 고정판
    plate(py, 46, GOLD, 4)                  # 위 회전판
    # 아래 조종 막대
    for sx in (-40, 40):
        bx, by = rot([(sx, 4)], cx, py + 9, tilt)[0]
        d.line([bx, by, cx + sx, 334], fill=(170, 176, 186), width=2)
    # 날개 2개(끝 단면) + 피치 링크
    for sx in (-1, 1):
        ex, ey = rot([(sx * 40, -4)], cx, py, tilt)[0]
        root = cx + sx * 40
        d.line([cx, hub, cx + sx * 112, hub], fill=(150, 156, 164), width=4)
        d.line([ex, ey, root, hub + 8], fill=CYAN, width=2)
        rise = (py - 4) - ey   # 링크가 올라간 만큼(+) 날개 각도↑
        deg = clamp(4 + rise * 1.6, -8, 26)
        pts = airfoil_pts(cx + sx * 92, hub, 40, math.radians(deg))
        if sx < 0: pts = [(2 * (cx + sx * 92) - x, y) for x, y in pts]
        d.polygon(pts, fill=(210, 214, 222), outline=INK)
        if mode == "cyclic" and p > 0.3:
            up = (ey < py - 4)
            label(d, (cx + sx * 92 - 18, hub - 34), "각도↑" if up else "각도↓", GOLD if up else CYAN)
    d.ellipse([cx - 6, hub - 6, cx + 6, hub + 6], fill=GRAYB_D)
    if mode == "collective" and p > 0.3: label(d, (cx - 22, hub - 34), "모두 각도↑", GOLD)
    if a.get("plate_text"): label(d, (14, py - 30), a["plate_text"], GOLD)
    if a.get("blade_text"): label(d, (14, 118), a["blade_text"], CREAM, F11)
    frame(d, a)
    return im

# ---------------- 48편: 공중급유기 ----------------
def fighter(d, x, y, s=1.0, probe=False, c=(150, 160, 170)):
    jet_icon(d, x, y, s, c)
    if probe:
        d.line([x + 30 * s, y - 4 * s, x + 54 * s, y - 9 * s], fill=INK, width=3)
        d.line([x + 30 * s, y - 4 * s, x + 54 * s, y - 9 * s], fill=(200, 200, 196), width=1)

def tanker_body(d, x, y, s=1.0):
    """큰 급유 수송기 옆모습(개략, 오른쪽이 앞). (x,y)=동체 중심. 반환: 꼬리 붐 뿌리, 날개 포드 위치"""
    def P(pts): return [(x + px * s, y + py * s) for px, py in pts]
    d.polygon(P([(-118, -6), (-80, -12), (96, -12), (112, -6), (118, 2), (110, 10), (-80, 10), (-118, 2)]), fill=WHITE_P, outline=INK)
    d.polygon(P([(-112, -6), (-128, -42), (-112, -42), (-90, -10)]), fill=WHITE_D, outline=INK)   # 꼬리 날개
    d.polygon(P([(-118, -2), (-138, -4), (-138, 2), (-112, 4)]), fill=WHITE_D, outline=INK)
    d.polygon(P([(98, -10), (110, -6), (106, -3), (96, -4)]), fill=GLASS, outline=INK)               # 조종석
    for i in range(12): d.rectangle(P([(-60 + i * 12, -6), (-57 + i * 12, -3)]), fill=(120, 140, 160))
    d.polygon(P([(-10, 4), (-56, 20), (-40, 20), (20, 6)]), fill=WHITE_D, outline=INK)               # 날개
    d.rounded_rectangle(P([(-4, 10), (22, 17)]), 2, fill=(160, 166, 176), outline=INK)            # 엔진
    pod = P([(-40, 22)])[0]
    d.rectangle([pod[0] - 6 * s, pod[1] - 2 * s, pod[0] + 4 * s, pod[1] + 2 * s], fill=(200, 80, 60), outline=INK)
    return P([(-100, 10)])[0], pod

def mrtt(t, a):
    """공중급유(개략). mode=boom(꼬리 붐이 전투기 등에 꽂힘)|drogue(날개 밑 호스 끝 바구니에 전투기가 프로브를 꽂음)|both(붐+호스 함께).
    args: link_t, fuel_text, op_text, top, foot"""
    im = ui.grad((86, 140, 196), (176, 206, 226)); d = ImageDraw.Draw(im)
    r = random.Random(7)
    for i in range(7):
        x = (r.uniform(0, 330) - t * r.uniform(40, 70)) % 330 - 40; y = r.uniform(110, 330)
        cloud(d, x, y, r.uniform(0.6, 1.2), (236, 242, 246) if y > 200 else (214, 228, 240))
    mode = a.get("mode", "boom"); lt = a.get("link_t", 1.2)
    bob = math.sin(t * 1.5) * 1.5
    def dots(x0, y0, x1, y1):
        if t < lt: return
        for k in range(6):
            q = ((t - lt) * 1.4 + k / 6) % 1
            px, py = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q
            d.rectangle([px - 1, py - 1, px + 1, py + 1], fill=GOLD)
    if mode in ("boom", "both"):
        s = 1.0 if mode == "boom" else 0.82
        tx, ty = (190, 150 + bob) if mode == "boom" else (150, 150 + bob)
        root, pod = tanker_body(d, tx, ty, s)
        p = eout((t - (lt - 1.0)) / 1.0)
        rx, ry = (60, 262) if mode == "boom" else (52, 250)
        rx += (1 - p) * -16; ry += math.sin(t * 1.5 + 0.4) * 1.5
        tip = (rx + 10 * s, ry - 6)
        ex, ey = root[0] + (tip[0] - root[0]) * (0.55 + 0.45 * p), root[1] + (tip[1] - root[1]) * (0.55 + 0.45 * p)
        d.line([root[0], root[1], ex, ey], fill=INK, width=6); d.line([root[0], root[1], ex, ey], fill=(206, 208, 212), width=4)
        mx, my = root[0] + (ex - root[0]) * 0.3, root[1] + (ey - root[1]) * 0.3
        d.line([mx - 9, my - 2, mx + 9, my + 2], fill=INK, width=3)   # 붐 작은 날개
        fighter(d, rx, ry, 1.05 * s)
        dots(root[0], root[1], ex, ey)
        if mode == "both":  # 날개 호스 + 뒤 전투기 하나 더
            hb = (pod[0] - 78, pod[1] + 52)
            d.line([pod[0], pod[1], (pod[0] + hb[0]) / 2, pod[1] + 40, hb[0], hb[1]], fill=INK, width=2)
            d.polygon([(hb[0], hb[1]), (hb[0] - 8, hb[1] - 6), (hb[0] - 8, hb[1] + 6)], fill=(200, 200, 196), outline=INK)
            fighter(d, hb[0] - 62, hb[1] + 8 + math.sin(t * 1.5 + 1) * 1.5, 0.75, probe=True)
        if a.get("op_text") and t > lt - 0.6: label(d, (150, 290), a["op_text"], INK)
    else:  # drogue: 확대한 날개 포드 → 호스 → 바구니
        tx, ty = 230, 140 + bob
        d.polygon([(tx - 140, ty + 6), (tx + 60, ty - 8), (tx + 60, ty + 4), (tx - 140, ty + 14)], fill=WHITE_D, outline=INK)  # 날개 확대
        px, py = tx - 60, ty + 16
        d.rounded_rectangle([px - 18, py - 5, px + 14, py + 6], 3, fill=(200, 80, 60), outline=INK)
        bx, by = 96 + math.sin(t * 2.2) * 2, 238 + math.sin(t * 1.7) * 3
        d.line([px - 18, py, (px + bx) / 2, py + 50, bx, by], fill=INK, width=4)
        d.line([px - 18, py, (px + bx) / 2, py + 50, bx, by], fill=(60, 64, 70), width=2)
        d.polygon([(bx, by - 3), (bx - 16, by - 12), (bx - 16, by + 12), (bx, by + 3)], fill=(210, 210, 204), outline=INK)
        for k in range(4): d.line([bx, by, bx - 16, by - 12 + k * 8], fill=(120, 120, 120))
        p = eout((t - (lt - 1.2)) / 1.2)
        fx, fy = -60 + (bx - 54 + 60) * p, by + 9
        fighter(d, fx, fy, 1.0, probe=True)
        dots(px - 18, py, bx, by)
        if a.get("op_text") and t > lt: label(d, (14, 300), a["op_text"], INK)
    if a.get("fuel_text") and t >= lt and int((t - lt) * 3) % 4 != 3: chip_c(d, 318, a["fuel_text"], GOLD)
    frame(d, a)
    return im

def boomop(t, a):
    """붐 조작사 화면(개략): 뒤에서 다가오는 전투기 + 붐 끝, link_t에 연결. args: link_t, screen_text, top, foot"""
    im = ui.grad((20, 24, 28), (36, 40, 46)); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 22, 120, 248, 300
    d.rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], fill=(60, 64, 70), outline=INK)
    d.rectangle([x0, y0, x1, y1], fill=(40, 70, 52))
    for i in range(0, y1 - y0, 3): d.line([x0, y0 + i, x1, y0 + i], fill=(36, 64, 48))
    lt = a.get("link_t", 2.0); p = eout(t / max(0.5, lt))
    cx, cy = 135, 236 - 18 * p; sc = 0.6 + 0.6 * p
    G = (150, 230, 150)
    # 뒤에서 본 전투기
    d.polygon([(cx - 70 * sc, cy + 6 * sc), (cx, cy - 4 * sc), (cx + 70 * sc, cy + 6 * sc), (cx, cy + 10 * sc)], outline=G, fill=(52, 90, 64))
    d.polygon([(cx - 10 * sc, cy + 4 * sc), (cx, cy - 22 * sc), (cx + 10 * sc, cy + 4 * sc)], outline=G)
    d.line([cx - 22 * sc, cy, cx - 26 * sc, cy - 26 * sc], fill=G); d.line([cx + 22 * sc, cy, cx + 26 * sc, cy - 26 * sc], fill=G)
    d.rectangle([cx - 3, cy - 12 * sc, cx + 3, cy - 8 * sc], outline=GOLD)   # 급유구
    # 붐(위에서 내려옴)
    by = y0 + 40 + (cy - 12 * sc - y0 - 40) * clamp((t - lt + 0.8) / 0.8)
    d.line([cx, y0, cx, by], fill=(200, 210, 200), width=4)
    d.line([cx - 3, y0 + 30, cx - 18, y0 + 26], fill=(200, 210, 200), width=2); d.line([cx + 3, y0 + 30, cx + 18, y0 + 26], fill=(200, 210, 200), width=2)
    # 조준선
    d.line([x0 + 10, (y0 + y1) / 2, x0 + 30, (y0 + y1) / 2], fill=G); d.line([x1 - 30, (y0 + y1) / 2, x1 - 10, (y0 + y1) / 2], fill=G)
    if t >= lt and int(t * 3) % 2 == 0: label(d, (x0 + 8, y1 - 18), "CONTACT", GOLD)
    if a.get("screen_text"): chip_c(d, 314, a["screen_text"], CYAN)
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "airfoil": _k(airfoil, "로터 날개 단면+공기 흐름+양력 화살표. args: ang[[t,도]](받음각 변화), lift_text, ang_text, air_text, top, foot"),
    "heli":    _k(heli_scene, "옆에서 본 헬기(개략). mode=hover(내려 미는 바람)|climb(집단 피치로 상승)|tilt(주기 피치: 회전면 기울어 앞으로)|auto(자동회전: 아래서 올라오는 바람). args: t0, lift_text, weight_text, fwd_text, air_text, lever_text(조종간 그림), chip, chip_t, top, foot"),
    "topview": _k(topview, "위에서 본 헬기. mode=torque(몸통이 반대로 돎)|tail(꼬리 로터 바람)|yaw(페달로 기수 돌림)|twin(로터 둘 반대 회전). args: t0, rotor_text, body_text, tail_text, pedal_text, twin_text, top, foot"),
    "swash":   _k(swash, "스와시플레이트 개략 단면. mode=collective(판이 올라 모든 날개 각도↑)|cyclic(판이 기울어 한쪽↑ 한쪽↓). args: t0, plate_text, blade_text, top, foot"),
    "mrtt":    _k(mrtt, "공중급유(개략). mode=boom(꼬리 붐→전투기 등)|drogue(날개 포드 호스 바구니←프로브)|both(붐+호스). args: link_t, fuel_text, op_text, top, foot"),
    "boomop":  _k(boomop, "붐 조작사 화면(개략): 다가오는 전투기+붐, link_t에 CONTACT. args: link_t, screen_text, top, foot"),
}
