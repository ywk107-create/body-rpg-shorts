"""97편 전차 3종 비교(tank3), 98편 소닉붐(boomsky·nwave·boomalt·card).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
모두 이해를 돕는 개략 그림(실제 전차·기체 모양과 다름, 국기·상징 없음). 글자는 270x480 프레임에 F11/FB11/FB22로 직접 찍음."""
import math
from PIL import ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, F11, FB11, FB22
from kit import clamp, ease, eout, col
from kit_43_44 import frame, arrow
from kit_73_74 import label
from kit_77_78 import keyval, dashed

GREEN = (120, 220, 130)
ORANGE = (236, 140, 60)
DIM = (110, 114, 120)
TANKC = [(120, 138, 96), (170, 150, 108), (112, 128, 128)]   # 세 전차 몸 색(구분용, 상징 아님)

def ctext(d, y, s, c=CREAM, font=FB11):
    ui.ktext(d, ((W - font.getlength(s)) / 2, y), s, c, font)

def chips(d, t, a):
    for c in a.get("chips", []):
        if c.get("t", 0) <= t < c.get("until", 99):
            s = c["text"]; x = c.get("x"); w = FB11.getlength(s) + 12
            if x is None: x = (W - w) / 2
            ui.chip(d, (clamp(x, 4, W - w - 4), c.get("y", 120)), s, col(c.get("color"), GOLD))

def shade(c, k=0.7): return tuple(int(v * k) for v in c)

# ── 97편 전차 ──
def tank(d, x, y, c, gun=70, s=1.0, wob=0.0):
    """오른쪽을 향한 전차 옆모습(개략). (x,y)=궤도 바닥 왼쪽 끝, gun=포신 길이 px(포탑 앞에서부터)"""
    k = lambda v: v * s
    dk = shade(c)
    L = k(112)
    # 궤도·바퀴
    d.rounded_rectangle([x, y - k(14), x + L, y], radius=int(k(7)), fill=(54, 56, 58), outline=INK)
    for i in range(6):
        cx = x + k(12) + i * (L - k(24)) / 5
        d.ellipse([cx - k(6), y - k(13), cx + k(6), y - k(1)], fill=(92, 94, 90), outline=INK)
    # 차체
    d.polygon([(x - k(2), y - k(14)), (x + L + k(4), y - k(14)), (x + L - k(6), y - k(26)), (x + k(4), y - k(26))], fill=c, outline=INK)
    # 포탑
    ty = y - k(26) + wob
    tx0, tx1 = x + k(26), x + k(82)
    d.polygon([(tx0 - k(10), ty), (tx1 + k(4), ty), (tx1 - k(2), ty - k(14)), (tx0, ty - k(15))], fill=dk, outline=INK)
    d.rectangle([tx0 + k(10), ty - k(19), tx0 + k(22), ty - k(15)], fill=dk, outline=INK)   # 해치
    # 포신
    gy = ty - k(8)
    d.rectangle([tx1, gy - k(2), tx1 + gun, gy + k(2)], fill=shade(c, 0.85), outline=INK)
    d.rectangle([tx1 + gun * 0.55, gy - k(3), tx1 + gun * 0.62, gy + k(3)], fill=dk, outline=INK)   # 배연기(개략)
    return tx1, gy

def seat(d, x, y, c, on=True, txt=None):
    """승무원 아이콘(머리+어깨)"""
    cc = c if on else (70, 72, 76)
    d.ellipse([x - 5, y - 16, x + 5, y - 6], fill=cc, outline=INK)
    d.rounded_rectangle([x - 8, y - 6, x + 8, y + 4], radius=3, fill=cc, outline=INK)
    if txt: ui.ktext(d, (x - F11.getlength(txt) / 2, y + 6), txt, cc, F11)

def tank3(t, a):
    """전차 3대 위→아래(개략). items[{name,sub,crew,cal,engine,year,color}], mode=lineup(차례로 들어옴)|crew(승무원 아이콘, loader_t 장전수 강조, auto_t K2 자동장전 상자)
    |gun(포신을 구경장 비율로, ruler_t 길이 자·ruler_text)|engine(엔진 칸 이름, hl+hl_t)|year(year 큰 글). hl(강조 index)+hl_t 나머지 흐리게, t0, gap, top, foot"""
    mode = a.get("mode", "lineup")
    im = ui.grad((46, 54, 62), (28, 30, 34)); d = ImageDraw.Draw(im)
    items = a.get("items", [])
    t0, gap = a.get("t0", 0.2), a.get("gap", 0.35)
    hl, hl_t = a.get("hl"), a.get("hl_t", 0)
    for i, it in enumerate(items):
        yb = 182 + i * 72                     # 궤도 바닥
        ti = t0 + i * gap if mode == "lineup" else -1
        if t < ti: continue
        p = eout((t - ti) / 0.5) if mode == "lineup" else 1
        c = col(it.get("color"), TANKC[i % 3])
        x = 14 - (1 - p) * 160
        dim = hl is not None and t >= hl_t and hl != i
        if mode == "gun":
            gun = it.get("cal", 50) * 1.6
        else:
            gun = 64
        wob = math.sin(t * 9 + i) * 0.6 if mode == "lineup" and p < 1 else 0
        gx, gy = tank(d, x, yb, c, gun=gun, wob=wob)
        nc = DIM if dim else GOLD
        ui.ktext(d, (8, yb - 66), it["name"], nc, FB11)
        if it.get("sub") and mode in ("lineup", "year"):
            ui.ktext(d, (14 + FB11.getlength(it["name"]), yb - 65), it["sub"], DIM if dim else CREAM, F11)
        if mode == "crew":
            n = it.get("crew", 4)
            sx0 = 180
            for j in range(4):
                sx = sx0 + j * 24
                if j == 3 and n == 3:
                    if t >= a.get("auto_t", 0):
                        d.rectangle([sx - 12, yb - 44, sx + 12, yb - 22], fill=(44, 60, 70), outline=CYAN)
                        ui.ktext(d, (sx - F11.getlength("자동") / 2, yb - 40), "자동", CYAN, F11)
                        ui.ktext(d, (sx - F11.getlength("장전") / 2, yb - 28), "장전", CYAN, F11)
                    else:
                        d.rectangle([sx - 12, yb - 44, sx + 12, yb - 22], outline=(80, 84, 90))
                    continue
                loader = j == 3 and t >= a.get("loader_t", 99)
                cc = GOLD if loader else CREAM
                if dim: cc = DIM
                seat(d, sx, yb - 30, cc, txt=("장전수" if loader else None))
            ui.ktext(d, (W - 8 - FB11.getlength(f"{n}명"), yb - 66), f"{n}명", nc, FB11)
        elif mode == "gun":
            if t >= a.get("ruler_t", 0.8):
                q = eout((t - a.get("ruler_t", 0.8)) / 0.5)
                rx0, rx1 = gx, gx + gun * q
                ry = gy - 12
                d.line([rx0, ry, rx1, ry], fill=nc, width=1)
                d.line([rx0, ry - 3, rx0, ry + 3], fill=nc); d.line([rx1, ry - 3, rx1, ry + 3], fill=nc)
                if q > 0.95:
                    s = it.get("gun_text", f"{it.get('cal')}구경장")
                    ui.ktext(d, (clamp(rx1 - FB11.getlength(s), 120, W - 8 - FB11.getlength(s)), yb - 66), s, nc, FB11)
        elif mode == "engine":
            e = it.get("engine", "")
            hot = e == a.get("hot", "가스터빈")
            ec = (DIM if dim else (ORANGE if hot else CREAM))
            bx = 30
            d.rectangle([x + 4, yb - 26, x + bx, yb - 15], fill=ec, outline=INK)   # 엔진칸(뒤쪽)
            if hot and not dim:
                for k_ in range(3):
                    hx = x - 4 - k_ * 7 - (t * 30) % 7
                    d.line([hx, yb - 22, hx - 4, yb - 20], fill=ORANGE)
            ui.ktext(d, (W - 8 - FB11.getlength(e), yb - 66), e, ec, FB11)
        elif mode == "year" and it.get("year"):
            s = str(it["year"])
            ui.ktext(d, (W - 10 - FB22.getlength(s), yb - 72), s, DIM if dim else (GOLD if hl == i else CREAM), FB22)
        if dim:
            ov = ImageDraw.Draw(im, "RGBA"); ov.rectangle([0, yb - 70, W, yb + 4], fill=(20, 22, 26, 140)); d = ImageDraw.Draw(im)
            ui.ktext(d, (8, yb - 66), it["name"], DIM, FB11)
    chips(d, t, a)
    frame(d, a)
    return im

# ── 98편 소닉붐 ──
SKY0, SKY1 = (120, 170, 214), (196, 220, 236)
GROUND = 300

def plane(d, x, y, kind="jet", s=1.0, c=(150, 156, 166)):
    """오른쪽을 향한 비행기 옆모습(개략). (x,y)=기수 끝"""
    k = lambda v: v * s
    dk = shade(c)
    if kind == "x1":   # 총알 모양 로켓기
        c = (232, 150, 60); dk = shade(c)
        d.polygon([(x, y), (x - k(12), y - k(5)), (x - k(44), y - k(5)), (x - k(44), y + k(5)), (x - k(12), y + k(5))], fill=c, outline=INK)
        d.polygon([(x - k(22), y + k(2)), (x - k(32), y + k(2)), (x - k(36), y + k(10))], fill=dk, outline=INK)
        d.polygon([(x - k(38), y - k(5)), (x - k(44), y - k(5)), (x - k(46), y - k(15)), (x - k(42), y - k(15))], fill=dk, outline=INK)
        fl = k(10 + 3 * math.sin(x))
        d.polygon([(x - k(44), y - k(3)), (x - k(44) - fl, y), (x - k(44), y + k(3))], fill=(255, 220, 120))
    elif kind == "x59":  # 아주 긴 코
        c = (226, 228, 232); dk = (150, 160, 176)
        d.polygon([(x, y), (x - k(30), y - k(3)), (x - k(66), y - k(4)), (x - k(70), y - k(1)), (x - k(70), y + k(3)), (x - k(30), y + k(2))], fill=c, outline=INK)
        d.polygon([(x - k(36), y + k(1)), (x - k(56), y + k(1)), (x - k(62), y + k(7))], fill=dk, outline=INK)
        d.polygon([(x - k(58), y - k(4)), (x - k(66), y - k(4)), (x - k(70), y - k(14)), (x - k(64), y - k(14))], fill=dk, outline=INK)
        d.rectangle([x - k(54), y - k(9), x - k(42), y - k(4)], fill=dk, outline=INK)   # 위쪽 엔진(개략)
    else:
        d.polygon([(x, y), (x - k(16), y - k(4)), (x - k(62), y - k(4)), (x - k(62), y + k(4)), (x - k(16), y + k(4))], fill=c, outline=INK)
        d.polygon([(x - k(12), y - k(4)), (x - k(22), y - k(7)), (x - k(28), y - k(3))], fill=(90, 130, 170), outline=INK)
        d.polygon([(x - k(28), y + k(1)), (x - k(48), y + k(1)), (x - k(52), y + k(9))], fill=dk, outline=INK)
        d.polygon([(x - k(52), y - k(4)), (x - k(62), y - k(4)), (x - k(62), y - k(17)), (x - k(56), y - k(17))], fill=dk, outline=INK)

def house(d, x, y, lit=0.0, c=(196, 170, 140)):
    cc = tuple(int(v + (255 - v) * lit * 0.5) for v in c)
    d.rectangle([x - 8, y - 12, x + 8, y], fill=cc, outline=INK)
    d.polygon([(x - 10, y - 12), (x, y - 20), (x + 10, y - 12)], fill=(150, 80, 70), outline=INK)
    d.rectangle([x - 2, y - 7, x + 2, y], fill=INK)

def boomsky(t, a):
    """하늘 옆모습: 초음속 비행기 뒤 원뿔 충격파(옆에서 보면 V자 선)가 땅에 닿는 곳마다 '쾅'.
    args: plane=jet|x1|x59, mach(1.0~2, V자 각도), alt(기수 높이 y, 기본 170), speed(px/s), x0(시작 기수 x), t0(움직임 시작),
    cone(V선 그림, 기본 True), cone_t, boom(땅 닿는 곳 '쾅'), boom_text, carpet(지나간 땅에 띠), power(0~1 세기), houses(집 수),
    ring(땅에 닿는 점 표시), chips, top, foot"""
    im = ui.grad(SKY0, SKY1); d = ImageDraw.Draw(im)
    alt = a.get("alt", 170); m = max(1.01, a.get("mach", 1.6))
    mu = math.asin(1 / m)
    x = a.get("x0", 120) + a.get("speed", 40) * max(0, t - a.get("t0", 0))
    gx = x - (GROUND - alt) / math.tan(mu)            # 아래 선이 땅에 닿는 x
    pw = a.get("power", 1.0)
    # 땅
    d.rectangle([0, GROUND, W, H], fill=(120, 150, 92)); d.line([0, GROUND, W, GROUND], fill=(80, 104, 62), width=2)
    carpet = a.get("carpet") and t >= a.get("carpet_t", 0)
    if carpet:
        x0c = max(0, a.get("carpet_x0", 0))
        if gx > x0c:
            d.rectangle([x0c, GROUND + 3, min(W, gx), GROUND + 9], fill=(232, 120, 80) if pw > 0.5 else (236, 200, 120))
    nh = a.get("houses", 5)
    boom_on = a.get("boom", True)
    for i in range(nh):
        hx = 26 + i * (W - 52) / max(1, nh - 1)
        since = (gx - hx) / max(1, a.get("speed", 40))
        lit = clamp(1 - since / 0.6) if 0 <= since and boom_on else 0
        house(d, hx, GROUND, lit)
        if boom_on and 0 <= since < 0.6:
            s = a.get("boom_text", "쾅!")
            font = FB22 if pw > 0.5 else FB11
            cc = RED if pw > 0.5 else (200, 120, 40)
            ui.ktext(d, (hx - font.getlength(s) / 2, GROUND - 30 - (FB22.size if pw > 0.5 else 14) - since * 10), s, cc, font)
    # 원뿔(V)
    if a.get("cone", True) and t >= a.get("cone_t", 0):
        q = eout((t - a.get("cone_t", 0)) / 0.5)
        cc = (200, 70, 60) if pw > 0.5 else (236, 170, 90)
        for sg in (1, -1):
            L = ((GROUND - alt) if sg > 0 else max(0, alt - 116)) / math.sin(mu) * q
            ex, ey = x - L * math.cos(mu), alt + sg * L * math.sin(mu)
            if pw > 0.5: d.line([x, alt, ex, ey], fill=cc, width=2)
            else: dashed(d, x, alt, ex, ey, cc, 5)
        if a.get("ring") and q >= 1:
            r = 3 + (t * 8 % 4)
            d.ellipse([gx - r, GROUND - r, gx + r, GROUND + r], outline=RED)
    plane(d, x, alt, a.get("plane", "jet"), a.get("scale", 0.8))
    chips(d, t, a)
    frame(d, a)
    return im

def nwave(t, a):
    """땅에서 잰 공기 압력-시간 그래프(개념도, 수치 없음). mode=n(N자: 확 오름→천천히 내려감→확 돌아옴)|thump(N자 흐리게+부드러운 작은 곡선 겹침).
    args: draw[t0,t1] 그려지는 시간, marks_t('쾅' 두 표시)+mark_text, y_text, x_text, base_text, soft_text, soft_t, chips, top, foot"""
    im = ui.grad((26, 32, 46), (16, 20, 30)); d = ImageDraw.Draw(im)
    X0, X1, Y0 = 30, 250, 225
    d.line([X0, 130, X0, 320], fill=(150, 160, 176)); d.line([X0, Y0, X1, Y0], fill=(150, 160, 176))
    arrow(d, X0, 320, X0, 126, (150, 160, 176), 1, 4); arrow(d, X0, Y0, X1 + 6, Y0, (150, 160, 176), 1, 4)
    ui.ktext(d, (X0 + 6, 124), a.get("y_text", "공기 압력"), (170, 180, 196), F11)
    ui.ktext(d, (X1 - F11.getlength(a.get("x_text", "시간")), Y0 + 6), a.get("x_text", "시간"), (170, 180, 196), F11)
    if a.get("base_text"): ui.ktext(d, (X0 + 6, Y0 + 4), a["base_text"], (130, 140, 156), F11)
    # N자 점
    xa, xb, xc = 80, 82, 190
    amp = 62
    pts = [(X0, Y0), (xa, Y0), (xb, Y0 - amp), (xc, Y0 + amp), (xc + 2, Y0), (X1, Y0)]
    t0, t1 = a.get("draw", [0.2, 2.0])
    p = clamp((t - t0) / max(0.01, t1 - t0))
    xm = X0 + (X1 - X0) * p
    soft = a.get("mode") == "thump" and t >= a.get("soft_t", 0)
    nc = (110, 70, 70) if soft else RED
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 >= xm: break
        if x1 > xm and x1 != x0:
            k = (xm - x0) / (x1 - x0); x1, y1 = xm, y0 + (y1 - y0) * k
        d.line([x0, y0, x1, y1], fill=nc, width=3)
    if t >= a.get("marks_t", 99) and not soft:
        for i, xx in enumerate((xa + 1, xc + 1)):
            if t >= a["marks_t"] + i * 0.4:
                s = a.get("mark_text", "쾅!")
                yy = Y0 - amp - 26 if i == 0 else Y0 + amp + 6
                ui.ktext(d, (xx - FB22.getlength(s) / 2, yy), s, GOLD, FB22)
                d.ellipse([xx - 5, (Y0 - amp if i == 0 else Y0 + amp) - 5, xx + 5, (Y0 - amp if i == 0 else Y0 + amp) + 5], outline=GOLD)
    if soft:
        q = eout((t - a.get("soft_t", 0)) / 1.2)
        prev = None
        for i in range(0, 121):
            u = i / 120; xx = xa - 10 + (xc - xa + 30) * u
            if xx > xa - 10 + (xc - xa + 30) * q: break
            yy = Y0 - 22 * math.sin(u * 2 * math.pi) * math.sin(u * math.pi)
            if prev: d.line([prev[0], prev[1], xx, yy], fill=CYAN, width=3)
            prev = (xx, yy)
        if q > 0.9 and a.get("soft_text"):
            label(d, 150, Y0 + 76, a["soft_text"], CYAN)
    chips(d, t, a)
    frame(d, a)
    return im

def boomalt(t, a):
    """위·아래 두 칸: 낮게 나는 비행기(땅 압력 막대 큼) vs 높이 나는 비행기(작음). args: t0, low_text, high_text, bar_text, chips, top, foot"""
    im = ui.grad(SKY0, SKY1); d = ImageDraw.Draw(im)
    t0 = a.get("t0", 0.3)
    for i, (alt, gy, txt, pwr) in enumerate([(150, 210, a.get("low_text", "낮게"), 1.0), (240, 330, a.get("high_text", "높이"), 0.35)]):
        top = 112 if i == 0 else 222
        # 칸
        d.rectangle([0, top, W, gy], outline=(90, 110, 130))
        d.rectangle([0, gy - 6, W, gy], fill=(120, 150, 92))
        h = gy - 6 - alt if i == 0 else gy - 6 - (top + 22)
        ay = gy - 6 - h
        m = 1.5; mu = math.asin(1 / m)
        x = 200
        L = h / math.sin(mu) * eout((t - t0) / 0.6)
        cc = (200, 70, 60) if i == 0 else (236, 170, 90)
        ex, ey = x - L * math.cos(mu), ay + L * math.sin(mu)
        d.line([x, ay, ex, ey], fill=cc, width=2)
        plane(d, x, ay, "jet", 0.6)
        ui.ktext(d, (8, top + 4), txt, GOLD if i == 0 else CREAM, FB11)
        # 땅 압력 막대(오른쪽 위로 솟음)
        if t > t0 + 0.6:
            q = eout((t - t0 - 0.6) / 0.5)
            bx = ex
            bh = 40 * pwr * q if i == 0 else 14 * q
            d.rectangle([bx - 5, gy - 6 - bh, bx + 5, gy - 6], fill=cc, outline=INK)
    if a.get("bar_text") and t > t0 + 1.2:
        label(d, 70, 340 - 4, a["bar_text"], CREAM)
    chips(d, t, a)
    frame(d, a)
    return im

def card(t, a):
    """큰 글자 카드(FB22로 270x480에 직접). args: lines[{text,big,color,t}] 위→아래 가운데, y0, gap, bg=dark|sky, chips, top, foot"""
    im = ui.grad((24, 28, 40), (14, 16, 24)) if a.get("bg", "dark") == "dark" else ui.grad(SKY0, SKY1)
    d = ImageDraw.Draw(im)
    y = a.get("y0", 160)
    for ln in a.get("lines", []):
        big = ln.get("big", False); font = FB22 if big else FB11
        if t >= ln.get("t", 0):
            p = eout((t - ln.get("t", 0)) / 0.3)
            ctext(d, y + (1 - p) * 8, ln["text"], col(ln.get("color"), GOLD if big else CREAM), font)
        y += (FB22.size + 10) if big else 20
    chips(d, t, a)
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "tank3":   _k(tank3, "전차 3대 위→아래(개략, 상징 없음). items[{name,sub,crew,cal,gun_text,engine,year,color}], mode=lineup(차례로 들어옴)|crew(승무원 아이콘, loader_t 장전수, auto_t 자동장전 상자)|gun(포신을 구경장 비율로, ruler_t 길이 자)|engine(엔진칸, hot='가스터빈' 주황)|year(큰 연도). hl+hl_t 나머지 흐리게, t0, gap, chips, top, foot"),
    "boomsky": _k(boomsky, "하늘 옆모습: 초음속기 뒤 원뿔 충격파(V선)가 땅에 닿는 곳마다 '쾅'. args: plane=jet|x1|x59, mach, alt, speed, x0, t0, cone, cone_t, boom, boom_text, carpet(+carpet_t, carpet_x0 지나간 땅 띠), power(0~1, 약하면 점선·작은 글), houses, ring, scale, chips, top, foot"),
    "nwave":   _k(nwave, "땅에서 잰 공기 압력 그래프(개념도, 수치 없음). mode=n(N자)|thump(N자 흐리게+부드러운 작은 곡선, soft_t, soft_text). args: draw[t0,t1], marks_t+mark_text('쾅' 두 번), y_text, x_text, base_text, chips, top, foot"),
    "boomalt": _k(boomalt, "위·아래 두 칸: 낮게 나는 비행기(땅 압력 막대 큼) vs 높이 나는 비행기(작음). args: t0, low_text, high_text, bar_text, chips, top, foot"),
    "card":    _k(card, "큰 글자 카드(FB22 직접, 카운트 없음). args: lines[{text,big,color,t}], y0, bg=dark|sky, chips, top, foot"),
}
