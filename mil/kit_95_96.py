"""95편 소화기 사용법(extgauge·extuse·extfront·oilpan), 96편 핫팩(packhold·packcut·grain·skinpack).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
모두 이해를 돕는 개략 그림(특정 제품·부대·시설과 무관, 상징 없음). 글자는 270x480 프레임에 F11/FB11/FB22로 직접 찍음."""
import math, random
from PIL import ImageDraw
import ui
from ui import W, INK, CREAM, GOLD, RED, CYAN, F11, FB11, FB22
from kit import clamp, ease, eout, col
from kit_43_44 import frame, arrow
from kit_85_86 import chips, person, SKIN

GREEN = (110, 210, 120)
GREY = (150, 150, 160)
ORANGE = (250, 140, 40)
EXT_R = (210, 46, 40)
EXT_D = (140, 26, 24)
METAL = (176, 180, 186)
RUST = (178, 84, 40)
IRON = (120, 124, 134)
SALT = (236, 236, 236)
CARB = (34, 34, 38)
VERM = (204, 170, 110)
O2C = (120, 200, 255)

def _tx(d, x, y, s, c=CREAM, font=FB11):
    ui.ktext(d, (clamp(x, 4, W - font.getlength(s) - 4), y), s, c, font)

def _kf(keys, t, default=0.0):
    """[[t, v], ...] 선형 보간"""
    if not keys: return default
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1: return v0 + (v1 - v0) * ease((t - t0) / max(1e-6, t1 - t0))
    return keys[-1][1]

def badge(d, a):
    if a.get("step"):
        d.ellipse([10, 116, 44, 150], fill=GOLD, outline=INK, width=2)
        s = str(a["step"]); ui.ktext(d, (27 - FB22.getlength(s) / 2, 120), s, INK, FB22)

def flames(d, x, y, s, t, seed=0):
    """바닥 (x,y) 불꽃. s: 크기(0이면 없음)"""
    if s <= 0.02: return
    rnd = random.Random(seed)
    for i, (c, k) in enumerate(((RED, 1.0), (ORANGE, 0.72), (GOLD, 0.42))):
        pts = []
        n = 7
        for j in range(n + 1):
            u = j / n
            px = x + (u - 0.5) * 60 * s * k
            h = (math.sin(u * math.pi) ** 0.8) * 70 * s * k * (0.8 + 0.25 * math.sin(t * 12 + j * 1.7 + i + rnd.random()))
            if j % 2: h *= 0.55
            pts.append((px, y - h))
        pts = [(x - 30 * s * k, y)] + pts + [(x + 30 * s * k, y)]
        d.polygon(pts, fill=c)

def ext(d, x, y, s=1.0, pin=True, pin_off=(0, 0), hose=None, gauge_ok=True):
    """발(바닥) 중심 (x,y) 소화기. hose=(nx,ny) 노즐 끝 위치(없으면 몸통에 감김)"""
    k = lambda v: v * s
    bw, bh = k(12), k(50)
    d.rounded_rectangle([x - bw, y - bh, x + bw, y], radius=int(k(5)), fill=EXT_R, outline=INK)
    d.rectangle([x - bw + k(3), y - bh + k(14), x - bw + k(6), y - k(6)], fill=(236, 90, 80))  # 빛
    d.rectangle([x - bw + k(2), y - k(30), x + bw - k(2), y - k(18)], fill=CREAM, outline=INK)  # 라벨(글 없음)
    d.rectangle([x - k(5), y - bh - k(8), x + k(5), y - bh], fill=METAL, outline=INK)  # 목
    d.polygon([(x - k(5), y - bh - k(8)), (x + k(16), y - bh - k(12)), (x + k(16), y - bh - k(9)), (x - k(5), y - bh - k(5))], fill=(70, 72, 78), outline=INK)  # 손잡이 위
    d.polygon([(x - k(4), y - bh - k(3)), (x + k(14), y - bh + k(4)), (x + k(14), y - bh + k(7)), (x - k(4), y - bh)], fill=(70, 72, 78), outline=INK)  # 손잡이 아래
    gx, gy = x - k(8), y - bh - k(6)
    d.ellipse([gx - k(4), gy - k(4), gx + k(4), gy + k(4)], fill=CREAM, outline=INK)
    d.ellipse([gx - k(1.5), gy - k(1.5), gx + k(1.5), gy + k(1.5)], fill=GREEN if gauge_ok else RED)
    if pin:
        px, py = x + k(4) + pin_off[0], y - bh - k(4) + pin_off[1]
        d.line([px, py, px + k(8), py], fill=METAL, width=max(1, int(k(1.5))))
        d.ellipse([px + k(6), py - k(4), px + k(14), py + k(4)], outline=GOLD, width=max(2, int(k(2))))
    hx, hy = x + k(4), y - bh - k(6)
    if hose is None:
        d.line([hx, hy, x + bw + k(3), y - bh + k(10), x + bw + k(3), y - k(20)], fill=INK, width=max(2, int(k(3))))
    else:
        nx, ny = hose
        mx, my = (hx + nx) / 2, max(hy, ny) + k(18)
        d.line([hx, hy, mx, my, nx, ny], fill=INK, width=max(2, int(k(3))), joint="curve")
        d.rectangle([nx - k(3), ny - k(3), nx + k(3), ny + k(3)], fill=(60, 60, 66))

# ── 95편 소화기 ──
def extgauge(t, a):
    """지시압력계 크게: 초록 구간 + 바늘. args: needle[[t,0~1]](0 왼끝 1 오른끝, 초록 0.35~0.65), green_text, ok_t(✓ 정상), chips, top, foot"""
    im = ui.grad((26, 28, 34), (44, 46, 52)); d = ImageDraw.Draw(im)
    cx, cy, r = 135, 222, 78
    d.ellipse([cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10], fill=(60, 62, 68), outline=INK, width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(236, 232, 218), outline=INK, width=2)
    A0, SW = 135, 270
    zones = [(0, 0.35, (200, 90, 80)), (0.35, 0.65, GREEN), (0.65, 1.0, (200, 90, 80))]
    for z0, z1, c in zones:
        d.arc([cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8], A0 + SW * z0, A0 + SW * z1, fill=c, width=14)
    for i in range(11):
        an = math.radians(A0 + SW * i / 10)
        d.line([cx + math.cos(an) * (r - 26), cy + math.sin(an) * (r - 26), cx + math.cos(an) * (r - 18), cy + math.sin(an) * (r - 18)], fill=INK, width=2)
    v = _kf(a.get("needle", [[0, 0.5]]), t, 0.5)
    v += math.sin(t * 9) * 0.004
    an = math.radians(A0 + SW * v)
    d.line([cx, cy, cx + math.cos(an) * (r - 20), cy + math.sin(an) * (r - 20)], fill=RED, width=4)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=INK)
    if a.get("green_text"):
        s = a["green_text"]; _tx(d, cx - FB11.getlength(s) / 2, cy + 30, s, (40, 120, 50), FB11)
    ok = a.get("ok_t")
    if ok is not None and t >= ok:
        p = eout((t - ok) / 0.25)
        s = a.get("ok_text", "정상")
        w = FB22.getlength(s) + 20
        d.rounded_rectangle([cx - w / 2, cy + 26, cx + w / 2, cy + 26 + 30 * p], radius=4, fill=GREEN, outline=INK)
        if p > 0.8: ui.ktext(d, (cx - FB22.getlength(s) / 2, cy + 29), s, INK, FB22)
    chips(d, t, a)
    frame(d, a)
    return im

def _indoor(t, dark=False):
    im = ui.grad((58, 62, 72) if dark else (120, 118, 112), (86, 88, 94) if dark else (150, 146, 136)); d = ImageDraw.Draw(im)
    FY = 302
    d.rectangle([0, FY, W, 345], fill=(96, 88, 78)); d.line([0, FY, W, FY], fill=(60, 54, 48), width=2)
    return im, d, FY

def extuse(t, a):
    """소화기 쓰는 장면(옆모습 개략). mode=carry(왼→가운데로 들고 감)|pin(pin_t 안전핀 뽑음)|aim(바람 화살표+호스 불 쪽)|sweep(가루 분사·노즐 위아래 쓸기)|idle
    args: fire[[t,크기]](오른쪽 불), wind_t(바람 화살표 등 뒤→앞), step(왼쪽 위 숫자), hl_t+hl_at[x,y](원 강조), chips, top, foot"""
    im, d, FY = _indoor(t)
    mode = a.get("mode", "idle")
    fs = _kf(a.get("fire", [[0, 0.9]]), t, 0.9)
    smoke_on = fs > 0.1
    if smoke_on:
        for i in range(6):
            p = (t * 0.35 + i / 6) % 1
            rr = 8 + 18 * p
            sx, sy = 212 + math.sin(i * 2.1 + t) * 10 + p * 12, FY - 50 * fs - p * 110
            d.ellipse([sx - rr, sy - rr * 0.7, sx + rr, sy + rr * 0.7], fill=(92, 92, 96))
    flames(d, 214, FY, fs, t)
    # 바람 화살표(등 뒤 → 불 쪽)
    wt = a.get("wind_t")
    if wt is not None and t >= wt:
        for i in range(4):
            ph = ((t - wt) * 1.1 + i / 4) % 1
            y = 160 + i * 26
            x0 = -30 + ph * 220
            c = (190, 220, 240)
            d.line([x0, y, x0 + 34, y], fill=c, width=2)
            d.line([x0 + 34, y, x0 + 28, y - 4], fill=c, width=2); d.line([x0 + 34, y, x0 + 28, y + 4], fill=c, width=2)
    px = 96
    if mode == "carry":
        p = eout(t / 2.4)
        px = 30 + 66 * p
        walk = t * 9 if p < 0.98 else 0
        person(d, px, FY, 1.6, walk, 1)
        ext(d, px + 12, FY - 22 - abs(math.sin(walk)) * 2, 0.62)
    else:
        person(d, px, FY, 1.6, 0, 1)
        if mode == "pin":
            pt = a.get("pin_t", 0.8)
            q = eout((t - pt) / 0.35)
            ex, ey = 124, FY
            ext(d, ex, ey, 1.0, pin=True, pin_off=(14 * q, -22 * q))
            if 0 < t - pt < 0.5:
                for i in range(5):
                    an = i * 1.25 + 0.3
                    d.line([ex + 20 + math.cos(an) * 6, ey - 74 + math.sin(an) * 6, ex + 20 + math.cos(an) * 12, ey - 74 + math.sin(an) * 12], fill=GOLD, width=2)
        else:
            sweep = mode == "sweep"
            ny = FY - 28 + (math.sin(t * 5) * 14 if sweep else 0)
            nx = 152
            ext(d, 118, FY, 0.9, pin=False, hose=(nx, ny))
            if sweep:
                for i in range(40):
                    u = ((t * 1.6) + i / 40) % 1
                    spread = (i * 37 % 11 - 5) / 5
                    sx = nx + 6 + u * 54
                    sy = ny + spread * u * 18 + (FY - 8 - ny) * u * 0.6
                    r = 1.5 + u * 3.5
                    d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(236, 236, 230))
            else:
                arrow(d, nx + 8, ny, 188, FY - 10, GOLD, 2, 6)
    hl = a.get("hl_t")
    if hl is not None and t >= hl:
        hx, hy = a.get("hl_at", [140, 230]); rr = 16 + 2 * math.sin(t * 8)
        d.ellipse([hx - rr, hy - rr, hx + rr, hy + rr], outline=GOLD, width=2)
    badge(d, a)
    chips(d, t, a)
    frame(d, a)
    return im

ICON = {"ok": GREEN, "x": RED}

def extfront(t, a):
    """왼쪽 큰 소화기 + 오른쪽 체크 줄. args: items[{text,t,icon:ok|x|sun|drop|dot,color}], gauge_hl_t, hl(body|pin|gauge)+hl_t, chips, top, foot"""
    im = ui.grad((40, 44, 50), (64, 66, 70)); d = ImageDraw.Draw(im)
    d.rectangle([0, 300, W, 345], fill=(80, 74, 66))
    ext(d, 66, 300, 2.3, pin=True)
    hl = a.get("hl"); ht = a.get("hl_t", 0)
    if hl and t >= ht:
        rr = 18 + 2 * math.sin(t * 8)
        at = {"body": (66, 230), "pin": (95, 175), "gauge": (48, 170)}[hl]
        d.ellipse([at[0] - rr, at[1] - rr, at[0] + rr, at[1] + rr], outline=GOLD, width=3)
    y = 140
    for it in a.get("items", []):
        if t >= it.get("t", 0):
            p = eout((t - it.get("t", 0)) / 0.25)
            x = 134 + (1 - p) * 20
            ic = it.get("icon", "dot")
            cx, cy = x + 8, y + 8
            if ic == "ok":
                d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=GREEN, outline=INK)
                d.line([cx - 4, cy, cx - 1, cy + 4, cx + 5, cy - 4], fill=INK, width=2)
            elif ic == "x":
                d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED, outline=INK)
                d.line([cx - 4, cy - 4, cx + 4, cy + 4], fill=CREAM, width=2); d.line([cx - 4, cy + 4, cx + 4, cy - 4], fill=CREAM, width=2)
            elif ic == "sun":
                d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=GOLD)
                for k in range(8):
                    an = k * math.pi / 4
                    d.line([cx + math.cos(an) * 7, cy + math.sin(an) * 7, cx + math.cos(an) * 10, cy + math.sin(an) * 10], fill=GOLD)
                d.line([cx - 9, cy + 9, cx + 9, cy - 9], fill=RED, width=2)
            elif ic == "drop":
                d.polygon([(cx, cy - 9), (cx - 6, cy + 2), (cx + 6, cy + 2)], fill=CYAN); d.ellipse([cx - 6, cy - 3, cx + 6, cy + 8], fill=CYAN)
                d.line([cx - 9, cy + 9, cx + 9, cy - 9], fill=RED, width=2)
            else:
                d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=col(it.get("color"), GOLD))
            ui.ktext(d, (x + 22, y + 2), it["text"], col(it.get("color"), CREAM), FB11)
        y += 30
    chips(d, t, a)
    frame(d, a)
    return im

def oilpan(t, a):
    """가스레인지 위 기름 냄비 불 + 물컵. args: pour_t(컵이 기울어 물 붓기 → 불길 확 솟음), x_t(큰 X), fire0, chips, top, foot"""
    im, d, FY = _indoor(t, dark=True)
    d.rectangle([40, 250, 230, FY], fill=(170, 170, 166), outline=INK)
    d.rectangle([44, 244, 226, 250], fill=(60, 62, 68))
    d.rectangle([90, 226, 180, 244], fill=(70, 72, 80), outline=INK)  # 냄비
    d.rectangle([180, 230, 214, 234], fill=(70, 72, 80), outline=INK)  # 손잡이
    d.rectangle([94, 226, 176, 230], fill=(200, 160, 60))  # 기름
    pt = a.get("pour_t")
    boost = 0.0
    if pt is not None and t >= pt + 0.4:
        boost = math.exp(-(t - pt - 0.4) * 1.2) * 1.6
    flames(d, 135, 226, a.get("fire0", 0.7) + boost, t, 3)
    if pt is not None:
        q = eout((t - pt + 0.6) / 0.6)
        cx, cy = 60 + 34 * q, 170 - 6 * q
        ang = -50 * eout((t - pt) / 0.3)
        c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        pts = [(-10, -14), (10, -14), (8, 14), (-8, 14)]
        d.polygon([(cx + x * c - y * s_, cy + x * s_ + y * c) for x, y in pts], fill=(200, 220, 236), outline=INK)
        if pt <= t < pt + 0.6:
            for i in range(8):
                u = ((t - pt) * 3 + i / 8) % 1
                d.ellipse([cx + 10 + u * 24 - 2, cy - 6 + u * 50 - 2, cx + 10 + u * 24 + 2, cy - 6 + u * 50 + 2], fill=CYAN)
        if boost > 0.3:
            for i in range(14):
                an = i / 14 * math.pi + math.pi
                rr = 30 + 40 * (1 - boost / 1.6)
                d.ellipse([135 + math.cos(an) * rr - 2, 220 + math.sin(an) * rr * 0.8 - 2, 135 + math.cos(an) * rr + 2, 220 + math.sin(an) * rr * 0.8 + 2], fill=GOLD)
    xt = a.get("x_t")
    if xt is not None and t >= xt:
        p = eout((t - xt) / 0.25)
        cx, cy, rr = 135, 196, 60 * p
        d.line([cx - rr, cy - rr, cx + rr, cy + rr], fill=RED, width=8); d.line([cx - rr, cy + rr, cx + rr, cy - rr], fill=RED, width=8)
    chips(d, t, a)
    frame(d, a)
    return im

# ── 96편 핫팩 ──
def packhold(t, a):
    """밤 눈밭, 장갑 낀 두 손이 핫팩을 쥠(개략). args: shake[t0,t1](흔들기), heat[[t,0~1]](열기 물결), breath(입김), dark, chips, top, foot"""
    im = ui.grad((14, 18, 36), (40, 46, 70)); d = ImageDraw.Draw(im)
    rnd = random.Random(5)
    for i in range(30):  # 별
        x, y = rnd.randint(0, W), rnd.randint(104, 200)
        if (int(t * 3) + i) % 7: d.point([(x, y)], fill=(200, 206, 230))
    d.polygon([(0, 270), (60, 250), (140, 262), (210, 244), (270, 258), (270, 345), (0, 345)], fill=(200, 208, 222))
    sh = a.get("shake")
    off = 0
    if sh and sh[0] <= t < sh[1]:
        off = math.sin(t * 34) * 10
    h = _kf(a.get("heat", [[0, 0]]), t, 0)
    cx, cy = 135 + off, 226
    # 소매
    d.polygon([(0, 300), (70, 250), (96, 278), (20, 345), (0, 345)], fill=(84, 96, 70), outline=INK)
    d.polygon([(270, 300), (200, 250), (174, 278), (250, 345), (270, 345)], fill=(84, 96, 70), outline=INK)
    # 핫팩
    pw, ph = 62, 84
    d.rounded_rectangle([cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2], radius=6, fill=(236, 230, 214), outline=INK, width=2)
    for i in range(5):
        d.line([cx - pw / 2 + 6, cy - ph / 2 + 10 + i * 10, cx + pw / 2 - 6, cy - ph / 2 + 10 + i * 10], fill=(214, 206, 188))
    if h > 0:
        g = int(120 * h)
        d.rounded_rectangle([cx - pw / 2 + 4, cy - ph / 2 + 4, cx + pw / 2 - 4, cy + ph / 2 - 4], radius=4, outline=(250, 140 + g // 3, 60), width=2)
        for i in range(3):
            x0 = cx - 16 + i * 16
            pts = [(x0 + math.sin(t * 5 + j * 0.9 + i) * 4, cy - ph / 2 - 6 - j * 6) for j in range(int(2 + 5 * h))]
            if len(pts) > 1: d.line(pts, fill=(250, 170, 90), width=2)
    # 장갑 두 손
    for sx in (-1, 1):
        hx = cx + sx * (pw / 2 + 2)
        d.rounded_rectangle([hx - 14, cy - 18, hx + 14, cy + 22], radius=8, fill=(58, 66, 50), outline=INK)
        for j in range(3):
            d.line([hx - sx * 12, cy - 10 + j * 9, hx - sx * 2, cy - 10 + j * 9], fill=INK)
    if a.get("breath"):
        for i in range(3):
            u = (t * 0.5 + i / 3) % 1
            rr = 6 + u * 14
            d.ellipse([135 - rr, 140 - u * 20 - rr * 0.6, 135 + rr, 140 - u * 20 + rr * 0.6], outline=(210, 220, 236))
    chips(d, t, a)
    frame(d, a)
    return im

def packcut(t, a):
    """핫팩 단면(개념도): 속주머니 안 쇳가루(회색)·소금(흰)·활성탄(검정)·질석/톱밥(황토).
    args: show[[t,'iron'|'salt'|'carb'|'verm']] 등장 시각, legend(아래 범례), rust[[t,0~1]] 쇳가루 녹 색, heat[[t,0~1]] 열기,
          o2(0~2 산소 유입량), shake[t0,t1], outer(겉 비닐: 산소 막힘), hl('iron'|'salt'|'carb'|'verm')+hl_t, trap(열 화살표가 안에서 되돌아옴), chips, top, foot"""
    im = ui.grad((26, 30, 40), (40, 44, 56)); d = ImageDraw.Draw(im)
    off = 0
    sh = a.get("shake")
    if sh and sh[0] <= t < sh[1]: off = math.sin(t * 30) * 8
    X0, X1, Y0, Y1 = 46 + off, 224 + off, 146, 264
    h = _kf(a.get("heat", [[0, 0]]), t, 0)
    if h > 0:
        for k in range(3):
            g = 4 + k * 4
            c = (int(60 + 140 * h), int(40 + 50 * h), 30)
            d.rounded_rectangle([X0 - g, Y0 - g, X1 + g, Y1 + g], radius=10 + g, outline=c, width=2)
    d.rounded_rectangle([X0, Y0, X1, Y1], radius=10, fill=(222, 214, 196), outline=INK, width=2)
    for x in range(int(X0) + 6, int(X1) - 4, 6):  # 부직포 결
        d.point([(x, Y0 + 3), (x + 3, Y1 - 3)], fill=(170, 160, 140))
    rust = _kf(a.get("rust", [[0, 0]]), t, 0)
    shown = {k: tt for tt, k in a.get("show", [[0, "iron"], [0, "salt"], [0, "carb"], [0, "verm"]])}
    hl = a.get("hl"); hl_on = hl and t >= a.get("hl_t", 0)
    rnd = random.Random(11)
    kinds = ["iron"] * 70 + ["salt"] * 12 + ["carb"] * 14 + ["verm"] * 12
    for i, kd in enumerate(kinds):
        x = rnd.uniform(X0 + 10, X1 - 10); y = rnd.uniform(Y0 + 10, Y1 - 10)
        if kd not in shown or t < shown[kd]: continue
        p = eout((t - shown[kd]) / 0.3)
        if kd == "iron":
            rr = 2.5
            rv = clamp(rust * 1.4 - (i % 7) * 0.06)
            c = tuple(int(a0 + (b0 - a0) * rv) for a0, b0 in zip(IRON, RUST))
        elif kd == "salt": rr = 2; c = SALT
        elif kd == "carb": rr = 2.5; c = CARB
        else: rr = 4.5; c = VERM
        rr *= p
        if kd == "salt": d.rectangle([x - rr, y - rr, x + rr, y + rr], fill=c)
        else: d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=c)
        if hl_on and kd == hl:
            d.ellipse([x - rr - 2, y - rr - 2, x + rr + 2, y + rr + 2], outline=GOLD)
    # 산소 유입
    o2 = a.get("o2", 0)
    outer = a.get("outer")
    if outer:
        d.rounded_rectangle([X0 - 14, Y0 - 14, X1 + 14, Y1 + 14], radius=14, outline=(180, 220, 240), width=3)
        d.line([X0 - 14, Y0 - 6, X1 + 14, Y0 - 6], fill=(180, 220, 240))
    if o2 > 0 or outer:
        n = int(6 + 6 * (o2 or 1))
        for i in range(n):
            u = (t * (0.45 + 0.25 * (o2 or 1)) + i / n) % 1
            side = i % 4
            sx = [X0 - 40, X1 + 40, 70 + i * 13 % 140, 70 + i * 17 % 140][side]
            sy = [150 + i * 23 % 100, 150 + i * 29 % 100, Y0 - 40, Y1 + 40][side]
            tx, ty = (X0 + X1) / 2 + (i * 31 % 60 - 30), (Y0 + Y1) / 2 + (i * 19 % 40 - 20)
            if outer:
                uu = min(u, 0.35) if u < 0.7 else 0.35 - (u - 0.7)
                bx, by = sx + (tx - sx) * uu * 0.6, sy + (ty - sy) * uu * 0.6
            else:
                bx, by = sx + (tx - sx) * u, sy + (ty - sy) * u
            if 0 <= by < 345:
                d.ellipse([bx - 3, by - 3, bx + 1, by + 1], fill=O2C); d.ellipse([bx, by - 3, bx + 4, by + 1], fill=O2C)
    if a.get("trap"):
        for i in range(4):
            u = (t * 0.8 + i / 4) % 1
            x = X0 + 30 + i * 38
            y = Y0 + 20 + abs(math.sin(u * math.pi)) * 0 + (1 - abs(1 - 2 * u)) * -40 + 60
            d.line([x, Y1 - 30, x, y], fill=ORANGE, width=2)
            d.line([x, y, x - 4, y + 5], fill=ORANGE, width=2); d.line([x, y, x + 4, y + 5], fill=ORANGE, width=2)
    # 범례
    names = a.get("legend")
    if names:
        cols = [(46, 284), (146, 284), (46, 304), (146, 304)]
        cmap = {"iron": IRON if rust < 0.5 else RUST, "salt": SALT, "carb": CARB, "verm": VERM}
        for (lx, ly), (kd, s) in zip(cols, names):
            if kd in shown and t >= shown[kd]:
                d.rectangle([lx, ly + 3, lx + 10, ly + 13], fill=cmap.get(kd, GOLD), outline=CREAM if kd == "carb" else INK)
                ui.ktext(d, (lx + 16, ly + 1), s, GOLD if (hl_on and kd == hl) else CREAM, FB11)
    chips(d, t, a)
    frame(d, a)
    return im

def grain(t, a):
    """같은 양: 왼 덩어리 vs 오른 고운 가루. 산소 닿는 겉면이 주황으로 빛남. args: left_text, right_text, t0, glow_t, chips, top, foot"""
    im = ui.grad((26, 30, 40), (40, 44, 56)); d = ImageDraw.Draw(im)
    d.line([135, 130, 135, 300], fill=(80, 84, 96), width=2)
    g = eout((t - a.get("glow_t", 1.0)) / 0.8)
    edge = tuple(int(a0 + (b0 - a0) * g) for a0, b0 in zip(INK, ORANGE))
    d.rectangle([40, 180, 96, 236], fill=IRON, outline=edge, width=3)
    p = eout((t - a.get("t0", 0.4)) / 0.6)
    n = 6; cell = 56 / n
    for i in range(n):
        for j in range(n):
            gap = 4 * p
            x = 164 + i * (cell + gap); y = 180 + j * (cell + gap) - 12 * p
            d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=IRON, outline=edge if p > 0.5 else IRON)
    for i in range(10):
        u = (t * 0.6 + i / 10) % 1
        for sx, tx in ((20, 40), (150, 180)):
            bx = sx + (tx - sx) * u + (i % 3) * 10 + (60 if i % 2 else 0)
            by = 140 + (i * 23 % 150)
            d.ellipse([bx - 2, by - 2, bx + 2, by + 2], fill=O2C)
    if a.get("left_text"): _tx(d, 68 - FB11.getlength(a["left_text"]) / 2, 258, a["left_text"])
    if a.get("right_text"): _tx(d, 202 - FB11.getlength(a["right_text"]) / 2, 258, a["right_text"], GOLD)
    chips(d, t, a)
    frame(d, a)
    return im

def skinpack(t, a):
    """팔 위 핫팩(개략). mode=burn(red[[t,0~1]] 피부가 붉어짐, clock 시계 돌기)|cool(수도꼭지 물줄기, 핫팩 치움). args: therm_text, chips, top, foot"""
    im = ui.grad((40, 44, 52), (66, 66, 70)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "burn")
    AY = 250
    d.rounded_rectangle([-20, AY - 22, 250, AY + 22], radius=20, fill=SKIN, outline=INK, width=2)
    d.ellipse([228, AY - 28, 272, AY + 26], fill=SKIN, outline=INK, width=2)
    red = _kf(a.get("red", [[0, 0]]), t, 0) if mode == "burn" else 0.6
    if red > 0:
        c = tuple(int(a0 + (b0 - a0) * red) for a0, b0 in zip(SKIN, (230, 96, 80)))
        d.ellipse([92, AY - 18, 178, AY + 18], fill=c)
    if mode == "burn":
        d.rounded_rectangle([100, AY - 48, 170, AY - 14], radius=5, fill=(236, 230, 214), outline=INK, width=2)
        for i in range(3):
            x0 = 115 + i * 20
            pts = [(x0 + math.sin(t * 5 + j + i) * 3, AY - 54 - j * 6) for j in range(5)]
            d.line(pts, fill=(250, 170, 90), width=2)
        cx, cy, r = 60, 150, 22
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CREAM, outline=INK, width=2)
        an = t * 2.4 - math.pi / 2
        d.line([cx, cy, cx + math.cos(an) * (r - 5), cy + math.sin(an) * (r - 5)], fill=RED, width=3)
        d.line([cx, cy, cx + math.cos(an / 12) * (r - 10), cy + math.sin(an / 12) * (r - 10)], fill=INK, width=3)
    else:
        d.rectangle([110, 110, 160, 124], fill=METAL, outline=INK)
        d.rectangle([146, 124, 160, 146], fill=METAL, outline=INK)
        for i in range(12):
            u = (t * 2.2 + i / 12) % 1
            y = 148 + u * (AY - 20 - 148)
            d.ellipse([150 + (i % 3) * 3 - 3, y - 4, 150 + (i % 3) * 3 + 3, y + 4], fill=CYAN)
        for i in range(5):
            u = (t * 1.5 + i / 5) % 1
            d.ellipse([140 + i * 6 - u * 30, AY - 20 + u * 10 - 2, 144 + i * 6 - u * 30, AY - 20 + u * 10 + 2], fill=CYAN)
    if a.get("therm_text"):
        s = a["therm_text"]; _tx(d, 230 - FB22.getlength(s), 138, s, GOLD, FB22)
    chips(d, t, a)
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "extgauge": _k(extgauge, "소화기 지시압력계 크게(초록 구간 0.35~0.65). args: needle[[t,0~1]], green_text, ok_t+ok_text, chips, top, foot"),
    "extuse":   _k(extuse, "소화기 쓰는 장면(옆모습 개략, 실내). mode=carry|pin(pin_t)|aim|sweep|idle, fire[[t,크기]], wind_t(바람 화살표), step(숫자 배지), hl_t+hl_at, chips, top, foot"),
    "extfront": _k(extfront, "왼쪽 큰 소화기 + 오른쪽 체크 줄. args: items[{text,t,icon:ok|x|sun|drop|dot,color}], hl(body|pin|gauge)+hl_t, chips, top, foot"),
    "oilpan":   _k(oilpan, "기름 냄비 불 + 물컵(pour_t에 붓자 불길 솟음), x_t 큰 X, fire0, chips, top, foot"),
    "packhold": _k(packhold, "밤 눈밭, 장갑 낀 두 손이 핫팩을 쥠. args: shake[t0,t1], heat[[t,0~1]], breath, chips, top, foot"),
    "packcut":  _k(packcut, "핫팩 단면 개념도. args: show[[t,iron|salt|carb|verm]], legend[[kind,이름]], rust[[t,0~1]], heat[[t,0~1]], o2(0~2), shake[t0,t1], outer(겉 비닐), hl+hl_t, trap(열 되돌아옴), chips, top, foot"),
    "grain":    _k(grain, "같은 양: 덩어리 vs 고운 가루, 산소 닿는 겉면 빛남. args: left_text, right_text, t0, glow_t, chips, top, foot"),
    "skinpack": _k(skinpack, "팔 위 핫팩. mode=burn(red[[t,0~1]], 시계)|cool(수도꼭지 물). args: therm_text, chips, top, foot"),
}
