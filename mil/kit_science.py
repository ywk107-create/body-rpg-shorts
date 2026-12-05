"""'원리 과학'용 전용 장면 — 사출좌석(MD01)·강선(MD02). kit.py와 같은 규칙: f(t, a) → 270x480 RGB
좌석·낙하산·총알 등 부품 그림은 함수로 나눠 여러 장면에서 같이 쓴다."""
import math, random
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, HUD, CYAN, F11, FB11, FB22
from kit import clamp, eout, ease, col, center_text
from kit_record import keyed

STEEL = [(30, 32, 36), (40, 42, 46), (70, 74, 80), (110, 116, 120), (160, 166, 168), (210, 212, 206)]
SUIT = (100, 112, 62); SUIT_D = (62, 70, 40); SUIT_L = (124, 136, 78)
COPPER = (196, 118, 58); COPPER_L = (236, 168, 104); COPPER_D = (120, 66, 34)
ORANGE = (240, 130, 40); FLAME = (250, 230, 150)

def shade(c, k): return tuple(int(clamp(v * k, 0, 255)) for v in c)

def tf(pts, ox, oy, ang=0.0, sc=1.0):
    """로컬 점 → 화면: sc배, ang도 회전(+는 반시계), (ox, oy)로 이동"""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(ox + (x * ca + y * sa) * sc, oy + (-x * sa + y * ca) * sc) for x, y in pts]

def poly(d, pts, o, fill, outline=None):
    p = tf(pts, *o); d.polygon(p, fill=fill, outline=outline); return p

def thick(d, a, b, o, w, fill):
    p = tf([a, b], *o); d.line(p, fill=fill, width=max(1, int(w * o[3]))); return p

def sky(top=(40, 44, 78), bottom=(150, 170, 190)): return ui.grad(top, bottom)

def clouds(d, t, seed=1, n=6, vy=0.0, vx=0.0, y0=100, y1=340, c=(210, 212, 206)):
    rnd = random.Random(seed)
    for _ in range(n):
        x = (rnd.uniform(-40, W + 40) + vx * t) % (W + 80) - 40
        y = (rnd.uniform(y0, y1) + vy * t - y0) % (y1 - y0 + 60) + y0 - 30
        w = rnd.uniform(26, 60); h = w * 0.28
        d.ellipse([x - w / 2, y - h / 2 + 3, x + w / 2, y + h / 2 + 3], fill=shade(c, 0.78))
        d.ellipse([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=c)
        d.ellipse([x - w * 0.25, y - h, x + w * 0.2, y + h * 0.2], fill=c)

def steps_bar(d, names, lit, y=98):
    """위쪽 단계 표시줄: ①캐노피 ②사출 ... 지나간 단계는 금색"""
    n = len(names); w = (W - 12) / n
    for i, s in enumerate(names):
        x = 6 + i * w; on = lit >= i + 1; cur = on and lit < i + 2
        c = GOLD if on else (62, 70, 40)
        d.rectangle([x + 1, y, x + w - 2, y + 17], fill=INK, outline=c)
        if cur: d.rectangle([x + 2, y + 1, x + w - 3, y + 16], fill=(70, 58, 20))
        d.rectangle([x + 1, y, x + 13, y + 17], fill=c)
        d.text((x + 4, y + 2), str(i + 1), font=FB11, fill=INK, fontmode="1")
        d.text((x + 16, y + 2), s, font=F11, fill=CREAM if on else (110, 116, 120), fontmode="1")

# ======================= 사출좌석 부품 =======================
def draw_seat(d, ox, oy, ang=0, sc=1.0, pilot=True, straps=False, flame=0.0, drogue=0.0, t=0.0, handle_glow=False):
    """좌석(+조종사) 측면, 왼쪽이 앞. (ox,oy)=좌석 뒤 아래 모서리. 반환: 부위별 화면 좌표"""
    o = (ox, oy, ang, sc); pts = {}
    if flame > 0:  # 좌석 밑 로켓 화염 (아래·약간 뒤로)
        L = 26 + 18 * flame + math.sin(t * 40) * 4
        poly(d, [(-22, 9), (-6, 9), (-10 + 4, 9 + L), (-18, 9 + L * 0.85)], o, ORANGE)
        poly(d, [(-19, 9), (-9, 9), (-12, 9 + L * 0.6), (-16, 9 + L * 0.55)], o, FLAME)
        pts["nozzle"] = tf([(-14, 10)], *o)[0]
    if drogue > 0:  # 드로그 낙하산: 머리받침 위에서 뒤로 줄이 풀리며 펼쳐짐
        k = eout(drogue); tip = (40 * k + 6, -80 - 22 * k)
        thick(d, (4, -78), tip, o, 1, CREAM)
        r = 3 + 9 * k
        cpts = tf([(tip[0] + r * 0.9, tip[1] - r), (tip[0] + r * 0.9, tip[1] + r), (tip[0], tip[1])], *o)
        d.polygon([cpts[0], cpts[1], cpts[2]], fill=ORANGE)
        d.line([cpts[0], cpts[1]], fill=CREAM, width=max(1, int(2 * sc)))
        pts["drogue"] = tf([(tip[0] + r * 0.6, tip[1])], *o)[0]
    # 좌석 본체
    poly(d, [(-2, -78), (12, -78), (12, -58), (-2, -58)], o, STEEL[2])          # 머리받침(드로그 수납)
    poly(d, [(-1, -77), (11, -77), (11, -74), (-1, -74)], o, STEEL[3])
    poly(d, [(0, -60), (10, -60), (10, 2), (0, 2)], o, STEEL[1])                # 등판·레일 슬리브
    poly(d, [(2, -58), (4, -58), (4, 0), (2, 0)], o, STEEL[3])
    poly(d, [(-32, -8), (2, -8), (2, 2), (-30, 2)], o, STEEL[1])                # 시트 팬
    poly(d, [(-30, 2), (2, 2), (2, 9), (-26, 9)], o, STEEL[2])                  # 생존 키트·로켓 팩
    poly(d, [(-24, 7), (-6, 7), (-6, 10), (-24, 10)], o, (30, 32, 36))
    pts["seat"] = tf([(-14, 4)], *o)[0]; pts["head"] = tf([(5, -70)], *o)[0]
    if pilot:
        thick(d, (-16, -13), (-40, -9), o, 10, SUIT)                            # 허벅지
        thick(d, (-40, -9), (-41, 12), o, 8, SUIT_D)                            # 종아리
        poly(d, [(-46, 10), (-36, 10), (-36, 16), (-48, 16)], o, INK)           # 부츠
        poly(d, [(-15, -56), (1, -58), (1, -10), (-17, -10)], o, SUIT)          # 몸통
        poly(d, [(-15, -56), (-11, -56), (-13, -10), (-17, -10)], o, SUIT_L)
        sc_ = GOLD if straps and int(t * 8) % 2 else (176, 160, 122)
        thick(d, (0, -56), (-12, -26), o, 3, sc_); thick(d, (-2, -24), (-14, -24), o, 3, sc_)  # 하네스
        thick(d, (-6, -50), (-18, -30), o, 6, SUIT_D); thick(d, (-18, -30), (-30, -8), o, 5, SUIT_D)  # 팔
        poly(d, [(-34, -10), (-26, -10), (-26, -3), (-34, -3)], o, (74, 64, 50))  # 장갑
        c = tf([(-6, -66)], *o)[0]; r = 8 * sc                                   # 헬멧
        d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=STEEL[4])
        poly(d, [(-14, -70), (-7, -70), (-7, -63), (-13, -62)], o, GOLD)        # 바이저
        poly(d, [(-12, -61), (-6, -61), (-6, -56), (-11, -56)], o, (40, 42, 46)) # 마스크
        pts["chest"] = tf([(-8, -40)], *o)[0]
    hc = GOLD if not handle_glow or int(t * 6) % 2 else CREAM                    # 노랑·검정 사출 손잡이
    poly(d, [(-36, -14), (-30, -14), (-30, -6), (-36, -6)], o, hc)
    thick(d, (-36, -10), (-30, -10), o, 2, INK)
    pts["handle"] = tf([(-33, -10)], *o)[0]
    return pts

def draw_chute(d, cx, cy, w, k=1.0, to=None, gores=8, cols=(ORANGE, CREAM)):
    """주 낙하산: (cx,cy)=캐노피 아래 가장자리 중앙, w=폭, k=펼침(0~1), to=줄이 모이는 점"""
    if k <= 0: return
    ww = w * (0.25 + 0.75 * eout(k)); hh = ww * 0.42 * (0.6 + 0.4 * k)
    box = [cx - ww / 2, cy - hh, cx + ww / 2, cy + hh]
    for i in range(gores):
        d.pieslice(box, 180 + i * 180 / gores, 180 + (i + 1) * 180 / gores, fill=cols[i % 2])
    d.arc(box, 180, 360, fill=shade(cols[0], 0.6), width=1)
    d.rectangle([cx - ww / 2, cy - 1, cx + ww / 2, cy + 1], fill=shade(cols[0], 0.6))
    if to:
        for i in range(gores + 1):
            x = cx - ww / 2 + ww * i / gores; d.line([x, cy, to[0], to[1]], fill=(176, 160, 122))

def draw_hanging(d, x, y, sc=1.0, sway=0.0):
    """낙하산에 매달린 조종사 (x,y)=어깨 중앙"""
    o = (x, y, sway, sc)
    c = tf([(0, -7)], *o)[0]; r = 6 * sc
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=STEEL[4])
    poly(d, [(-4, -9), (3, -9), (3, -4), (-4, -4)], o, GOLD)
    poly(d, [(-6, -1), (6, -1), (5, 18), (-5, 18)], o, SUIT)
    thick(d, (-6, 0), (-10, -14), o, 3, SUIT_D); thick(d, (6, 0), (10, -14), o, 3, SUIT_D)  # 팔: 라이저 잡음
    thick(d, (-3, 18), (-4, 32), o, 4, SUIT_D); thick(d, (3, 18), (4, 32), o, 4, SUIT_D)
    poly(d, [(-7, 30), (-1, 30), (-1, 34), (-7, 34)], o, INK); poly(d, [(1, 30), (7, 30), (7, 34), (1, 34)], o, INK)
    return tf([(-10, -14)], *o)[0], tf([(10, -14)], *o)[0]

# ======================= 장면: 조종석 1인칭 =======================
def cockpit(t, a):
    """조종사 시점: 캔오피 너머 하늘(기울어짐)·계기판·경고등·다리 사이 노랑·검정 사출 손잡이.
    args: alarm=true(붉은 경고 펄스), roll=[[초, 각도]..], smoke=true, grab=[t0,t1](손이 손잡이로), pull_t(당기는 순간·섬광),
          glow=true(손잡이 깜빡임), hand=true"""
    roll = keyed(a.get("roll"), t, 0) + (math.sin(t * 3) * 2 if a.get("alarm") else 0)
    im = sky((40, 60, 110), (170, 190, 210)); d = ImageDraw.Draw(im)
    # 기울어진 지평선 아래 땅
    cx, cy = 135, 200 + keyed(a.get("pitch"), t, 0); L = 400
    ca, sa = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    gp = [(cx - L * ca, cy + L * sa), (cx + L * ca, cy - L * sa), (cx + L * ca + L * sa, cy - L * sa + L * ca), (cx - L * ca + L * sa, cy + L * sa + L * ca)]
    d.polygon(gp, fill=(80, 90, 50))
    for k in range(1, 6):  # 밭 띠
        off = k * k * 4
        d.line([(cx - L * ca + off * sa, cy + L * sa + off * ca), (cx + L * ca + off * sa, cy - L * sa + off * ca)], fill=(100, 112, 62) if k % 2 else (62, 70, 40), width=2)
    clouds(d, t, 4, 5, 0, -40, 110, 200)
    if a.get("smoke"):
        for i in range(10):
            age = (t * 1.3 + i * 0.37) % 3.0; x = 40 + i * 21 + age * 30; y = 150 - age * 22
            r = 6 + age * 9; d.ellipse([x - r, y - r, x + r, y + r], fill=(70, 74, 80) if i % 2 else (40, 42, 46))
    # 캐노피 프레임
    d.arc([-120, 70, 390, 560], 200, 340, fill=(30, 32, 36), width=9)
    d.polygon([(0, 140), (16, 140), (36, 230), (0, 236)], fill=(30, 32, 36))
    d.polygon([(270, 140), (254, 140), (234, 230), (270, 236)], fill=(30, 32, 36))
    d.line([(60, 112), (90, 104)], fill=(210, 230, 240)); d.line([(64, 118), (80, 114)], fill=(210, 230, 240))  # 유리 반사
    # HUD 유리
    d.polygon([(108, 186), (162, 186), (158, 222), (112, 222)], outline=(70, 74, 80))
    for k in range(3):
        yy = 194 + k * 9 + int(roll * 0.3) % 9; d.line([(120, yy), (130, yy)], fill=HUD); d.line([(140, yy), (150, yy)], fill=HUD)
    # 계기판
    panel = [(0, 236), (60, 222), (135, 216), (210, 222), (270, 236), (270, 480), (0, 480)]
    d.polygon(panel, fill=STEEL[1]); d.line(panel[:5], fill=STEEL[3], width=2)
    d.polygon([(40, 236), (135, 228), (230, 236), (230, 244), (40, 244)], fill=STEEL[0])  # 글레어실드 그늘
    alarm = a.get("alarm") and int(t * 4) % 2
    for i, x in enumerate((30, 172)):  # 다기능 화면
        d.rectangle([x, 252, x + 66, 304], fill=INK, outline=STEEL[3])
        d.rectangle([x + 3, 255, x + 63, 301], fill=(20, 40, 24))
        for k in range(5):
            w = (17 * (k + i * 3) % 40) + 12; d.line([x + 7, 260 + k * 8, x + 7 + w, 260 + k * 8], fill=HUD)
        if a.get("alarm") and i == 1 and alarm: ui.ktext(d, (x + 14, 284), "ENG", RED, FB11, None)
    # 경고등
    for i in range(6):
        x = 106 + i * 10; on = a.get("alarm") and (i + int(t * 6)) % 3 == 0
        d.rectangle([x, 252, x + 7, 258], fill=RED if on else (90, 40, 30) if i % 2 else (90, 80, 30))
    mc = RED if alarm else (110, 36, 28)
    d.rectangle([110, 264, 160, 282], fill=INK); d.rectangle([112, 266, 158, 280], fill=mc)
    ui.ktext(d, (123, 267), "경고", CREAM if alarm else (176, 160, 122), FB11, None)
    for i in range(4): d.ellipse([112 + i * 13, 290, 121 + i * 13, 299], fill=STEEL[0], outline=STEEL[3])
    # 무릎·다리
    for s in (-1, 1):
        x0 = 135 + s * 100; x1 = 135 + s * 40; x2 = 135 + s * 20
        d.polygon([(x0, 480), (x0 - s * 70, 480), (x2, 318), (x1, 306)], fill=SUIT)
        d.polygon([(x1, 306), (x2, 318), (x2 + s * 8, 330), (x1 + s * 6, 314)], fill=SUIT_L)
        d.line([(x0 - s * 36, 480), (x1 + s * 2, 330)], fill=SUIT_D, width=2)
    # 사출 손잡이 (노랑·검정 줄무늬 고리)
    pull = eout((t - a["pull_t"]) / 0.18) if a.get("pull_t") is not None else 0
    hy = 326 + pull * 22
    glow = a.get("glow") and int(t * 5) % 2
    if glow: d.rectangle([118, hy - 4, 152, hy + 18], fill=GOLD)
    d.rectangle([120, hy - 2, 150, hy + 16], fill=INK)
    for k in range(-2, 8):
        x = 120 + k * 5; d.polygon([(x, hy + 16), (x + 3, hy + 16), (x + 9, hy - 2), (x + 6, hy - 2)], fill=GOLD)
    d.rectangle([126, hy + 3, 144, hy + 11], fill=INK)
    d.rectangle([118, hy - 4, 152, hy + 18], outline=INK)
    # 손 (오른쪽 아래에서 손잡이로)
    if a.get("hand", True):
        g = a.get("grab", [0.4, 1.0]); p = ease((t - g[0]) / max(0.01, g[1] - g[0]))
        hx = 250 + (138 - 250) * p; hy2 = 470 + (hy + 4 - 470) * p
        d.line([(300, 480), (hx + 10, hy2 + 14)], fill=SUIT_D, width=22)
        d.line([(300, 480), (hx + 10, hy2 + 14)], fill=SUIT, width=16)
        d.rounded_rectangle([hx - 4, hy2 - 6, hx + 22, hy2 + 16], 4, fill=(74, 64, 50))
        for k in range(4): d.line([(hx - 2 + k * 6, hy2 - 6), (hx - 2 + k * 6, hy2 + 2)], fill=(48, 42, 34))
    # 경고 붉은 펄스 / 당김 섬광
    if a.get("alarm"):
        k = 0.18 * (0.5 + 0.5 * math.sin(t * 9))
        im = Image.blend(im, Image.new("RGB", (W, H), RED), k)
    if pull > 0 and t - a["pull_t"] < 0.6:
        im = Image.blend(im, Image.new("RGB", (W, H), (255, 250, 230)), 0.85 * (1 - (t - a["pull_t"]) / 0.6))
    return im

# ======================= 장면: 사출 단계 측면 단면 =======================
STEP_NAMES = ["고정", "캐노피", "사출", "로켓", "드로그"]

def eject(t, a):
    """전투기 조종석 측면(앞=왼쪽) → 좌석이 단계별로 튀어나감. 카메라가 좌석을 따라 올라감.
    args: s=[[초, 단계값]..] (0 대기 · 1 몸 고정 · 2 캐노피 분리 · 3 레일 상승 · 4 좌석 로켓 · 5 드로그),
          steps=true(위 단계표), callout=true(현재 단계 콜아웃), ground=false(활주로에 정지 = 제로-제로), names=[5개 이름]"""
    s = keyed(a.get("s"), t, 0); ground = a.get("ground", False)
    rise = 70 * ease(s - 2) + 150 * eout(s - 3) + 60 * ease(s - 4)
    drift = 0 if ground else max(0, rise - 60) * 0.12
    bx, by = 160 + drift + min(rise, 70) * 0.2, 300 - rise
    cam = max(0, 228 - by); by += cam
    if ground: im = sky((60, 90, 140), (190, 200, 200))
    else: im = sky((40, 60, 110), (150, 175, 200))
    d = ImageDraw.Draw(im)
    clouds(d, t, 2, 5, cam * 0 + 0, 0 if ground else 160, 110, 340)
    if ground:
        gy = min(H - 14, 344 + cam); d.rectangle([0, gy, W, H], fill=(70, 74, 80)); d.rectangle([0, gy + 12, W, H], fill=(62, 70, 40))
        for x in range(-20, W, 40): d.rectangle([x, gy + 5, x + 20, gy + 7], fill=CREAM)
    else:
        rnd = random.Random(7)
        for i in range(22):  # 속도선 (오른쪽으로 흘러감)
            y = rnd.uniform(100, 350); x = (rnd.uniform(0, W) + t * 420) % (W + 60) - 30
            d.line([x, y, x + rnd.uniform(14, 30), y], fill=(200, 215, 225))
    # --- 기체 ---
    def Y(y): return y + cam
    fus = [(-10, Y(296)), (40, Y(276)), (100, Y(266)), (280, Y(262)), (280, Y(320)), (60, Y(320)), (10, Y(310))]
    d.polygon(fus, fill=STEEL[3]); d.line(fus[:4], fill=STEEL[4], width=2)
    d.polygon([(60, Y(320)), (280, Y(320)), (280, Y(326)), (70, Y(326))], fill=STEEL[2])
    d.polygon([(200, Y(296)), (280, Y(292)), (280, Y(318)), (210, Y(318))], fill=STEEL[2])  # 공기흡입구
    d.polygon([(204, Y(298)), (218, Y(298)), (222, Y(316)), (210, Y(316))], fill=INK)
    d.rectangle([118, Y(274), 192, Y(304)], fill=(30, 32, 36))                         # 조종석 안
    d.polygon([(104, Y(268)), (120, Y(266)), (120, Y(290)), (110, Y(290))], fill=STEEL[1])  # 계기판 덮개
    for x in range(234, 280, 12): d.line([x, Y(268), x, Y(290)], fill=STEEL[2])          # 패널 라인
    ui.ktext(d, (226, Y(300)), "", CREAM)
    rx = 172; d.line([rx, Y(304), rx - 8, Y(250)], fill=STEEL[4], width=2)                  # 사출 레일
    if ground:
        d.line([60, Y(326), 60, Y(342)], fill=STEEL[0], width=3); d.ellipse([54, Y(336), 66, Y(348)], fill=INK)
        d.line([220, Y(326), 220, Y(342)], fill=STEEL[0], width=3); d.ellipse([212, Y(334), 228, Y(350)], fill=INK)
    # --- 캐노피 ---
    cp = ease((s - 1) / 1.0)
    can = [(-50, 0), (-36, -18), (-10, -28), (24, -26), (44, -12), (50, 0)]
    cox, coy = 152 + cp * 70, Y(268) - cp * 190; cang = -cp * 40
    if cp < 1:
        p = tf(can, cox, coy, cang); d.polygon(p, fill=(110, 170, 200)); d.line(p + [p[0]], fill=(30, 32, 36), width=2)
        h = tf([(-30, -14), (-10, -22)], cox, coy, cang); d.line(h, fill=(220, 240, 250), width=2)
        if 0.02 < cp < 0.75:  # 캐노피 앞쪽 로켓 2개 불꽃
            for fx_, fy_ in ((-40, -6), (-30, -14)):
                f = tf([(fx_, fy_), (fx_ - 6, fy_ + 14), (fx_ + 4, fy_ + 12)], cox, coy, cang); d.polygon(f, fill=ORANGE)
    if 2 <= s < 3.3 and not ground or 2 <= s < 3.3:  # 캐터펄트 가스
        k = clamp(s - 2)
        for i in range(6):
            yy = Y(304) - i * 9 * k; r = 3 + i * 1.5
            d.ellipse([rx - r - 6, yy - r, rx + r - 6, yy + r], fill=(176, 160, 122) if i % 2 else (210, 212, 206))
    # --- 좌석 ---
    ang = 0 if s < 3 else (math.sin(t * 7) * 6 * clamp(4.6 - s, 0, 1) + (8 if not ground else 0) * clamp(s - 3))
    flame = clamp((s - 3) * 3) * clamp((4.6 - s) * 2) if s > 3 else 0
    for i in range(12 if s > 3 else 0):  # 로켓 연기 꼬리
        age = i / 12; sx = bx - 14 + age * (drift * 0.6 + 10); sy = by + 20 + age * rise * 0.8
        r = 3 + age * 9; d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(176, 166, 150) if i % 2 else (210, 206, 196))
    pts = draw_seat(d, bx, by, ang, 1.0, True, straps=1 <= s < 1.9, flame=flame, drogue=clamp(s - 4), t=t)
    d.polygon([(104, Y(268)), (124, Y(268)), (124, Y(304)), (104, Y(304))], fill=STEEL[2]) if s < 2.4 else None  # 조종석 앞벽(다리 가림)
    if a.get("steps", True): steps_bar(d, a.get("names", STEP_NAMES), s)
    if a.get("callout", True) and s >= 0.6:
        k = min(5, int(s + 0.4)); names = a.get("names", STEP_NAMES)
        anchor = {1: pts.get("chest"), 2: tf([(0, -24)], cox, coy, cang)[0] if cp < 1 else None, 3: pts["seat"],
                  4: pts.get("nozzle", pts["seat"]), 5: pts.get("drogue", pts["head"])}.get(k)
        if anchor and 100 < anchor[1] < 340:
            lx = 14 if anchor[0] > 120 else 240; ly = clamp(anchor[1] - 46, 126, 316)
            ui.callout(d, anchor, (lx, ly), names[k - 1], GOLD, k)
    return im

# ======================= 장면: 고공 / 저공 분할 =======================
def alt_split(t, a):
    """왼쪽 고공(좌석째 드로그로 내려오다 기준선에서 주 낙하산) / 오른쪽 저공(바로 낙하산).
    args: left={chip, note, line(기준선 글자), sub}, right={chip, note}, drop=2.2(기준선 도달 시각)"""
    L, R = a.get("left", {}), a.get("right", {})
    im = Image.new("RGB", (W, H), INK); d = ImageDraw.Draw(im)
    left = ui.grad((10, 12, 34), (40, 44, 78), w=134); right = ui.grad((60, 90, 140), (170, 190, 200), w=134)
    im.paste(left, (0, 0)); im.paste(right, (136, 0)); d = ImageDraw.Draw(im)
    rnd = random.Random(5)
    for _ in range(26): d.point((rnd.uniform(2, 132), rnd.uniform(96, 220)), fill=CREAM)  # 고공: 별, 차가움
    for k in range(14):
        x = rnd.uniform(4, 128); y = (rnd.uniform(100, 340) - t * 60) % 240 + 100
        d.line([x, y, x, y + 6], fill=(150, 196, 220))
    clouds(d, t, 9, 3, -30, 0, 260, 340)
    d.rectangle([0, 330, 134, 345], fill=(40, 44, 78))
    d.rectangle([136, 318, W, 345], fill=(80, 90, 50)); d.line([136, 318, W, 318], fill=(124, 136, 78))
    d.rectangle([134, 95, 136, 345], fill=INK)
    # 왼쪽: 기준선
    drop = a.get("drop", 2.2); ly = 262
    for x in range(4, 130, 6): d.line([x, ly, x + 3, ly], fill=GOLD)
    ui.ktext(d, (6, ly + 3), L.get("line", "16,400ft"), GOLD, FB11)
    if L.get("sub"): ui.ktext(d, (6, ly + 17), L["sub"], CREAM, F11)
    p = clamp(t / drop); sy = 132 + (ly - 22 - 132) * ease(p)
    if t < drop:
        draw_seat(d, 74, sy, 10 + math.sin(t * 5) * 4, 0.55, True, drogue=1, t=t)
        for k in range(4): d.line([60 + k * 8, sy + 12, 60 + k * 8, sy + 22 + k % 2 * 6], fill=(150, 196, 220))
    else:
        q = t - drop; px, py = 62, ly - 26 + q * 6
        draw_chute(d, px, py - 46, 70, clamp(q / 0.5), None)
        lh, rh = draw_hanging(d, px, py, 0.8, math.sin(t * 2) * 4)
        draw_chute(d, px, py - 46, 70, clamp(q / 0.5), None)
        for x in (lh, rh): d.line([px - 30, py - 46, x[0], x[1]], fill=(176, 160, 122)); d.line([px + 30, py - 46, x[0], x[1]], fill=(176, 160, 122))
        draw_seat(d, 96 + q * 6, ly - 10 + q * q * 60, 30 + q * 120, 0.5, False, t=t)
    # 오른쪽: 바로 펼침
    q = t - 0.5; px, py = 203, 170 + max(0, t) * 10
    if q > 0:
        draw_chute(d, px, py - 46, 74, clamp(q / 0.45), None)
        lh, rh = draw_hanging(d, px, py, 0.8, math.sin(t * 2 + 1) * 4)
        for x in (lh, rh): d.line([px - 33, py - 46, x[0], x[1]], fill=(176, 160, 122)); d.line([px + 33, py - 46, x[0], x[1]], fill=(176, 160, 122))
        draw_seat(d, 222 + q * 5, py + 14 + q * q * 50, 20 + q * 140, 0.5, False, t=t)
    else:
        draw_seat(d, px + 10, py + 10, 6, 0.55, True, t=t)
    ui.chip(d, (6, 104), L.get("chip", "고공"), CYAN); ui.chip(d, (142, 104), R.get("chip", "저공"), GOLD)
    if L.get("note") and t > 0.4: ui.ktext(d, (6, 296), L["note"], CREAM, F11)
    if R.get("note") and t > 0.9: ui.ktext(d, (142, 296), R["note"], INK, F11, None)
    return im

# ======================= 장면: 낙하산으로 내려오는 조종사 =======================
def chute(t, a):
    """아침 하늘, 낙하산 아래 조종사가 천천히 내려오고 빈 좌석은 떨어져 나감. args: seat=true, ground=true, top"""
    im = sky((60, 80, 140), (230, 190, 150)); d = ImageDraw.Draw(im)
    d.ellipse([190, 120, 222, 152], fill=(250, 220, 150))
    clouds(d, t, 11, 6, -26, 8)
    if a.get("ground", True):
        gy = 330 - t * 4
        d.rectangle([0, gy, W, H], fill=(80, 90, 50))
        for k in range(8): d.rectangle([k * 36 - 10, gy + 4 + (k % 3) * 4, k * 36 + 18, gy + 8 + (k % 3) * 4], fill=(124, 136, 78) if k % 2 else (104, 90, 68))
    sw = math.sin(t * 1.6) * 6; px, py = 135 + sw * 0.6, 232 + t * 2
    lh, rh = draw_hanging(d, px, py, 1.2, sw)
    draw_chute(d, px - sw, py - 92, 150, clamp(0.3 + t), None, 10)
    for i in range(11):
        x = px - sw - 75 + 150 * i / 10; d.line([x, py - 92, (lh if i < 5 else rh)[0], (lh if i < 5 else rh)[1]], fill=(176, 160, 122))
    if a.get("seat", True):
        q = t; sx = 160 + q * 22; sy = 270 + q * q * 26
        if sy < 345: draw_seat(d, sx, sy, -20 - q * 90, clamp(0.9 - q * 0.12, 0.3, 1), False, t=t)
    if a.get("top"): ui.chip(d, (10, 104), a["top"], GOLD)
    return im

# ======================= 강선: 총구 정면 =======================
def muzzle(t, a):
    """총구 정면 → 줌 인. 안쪽으로 나선 홈이 꼬여 들어가는 터널. args: zoom=[t0,t1], grooves=6, spin=0.4, q=true(물음표)"""
    im = ui.grad((20, 22, 28), (40, 42, 46)); d = ImageDraw.Draw(im)
    for y in range(0, H, 4): d.line([0, y, W, y], fill=(24, 26, 32))
    z = a.get("zoom", [0.0, 2.0]); p = eout((t - z[0]) / max(0.01, z[1] - z[0]))
    cx, cy = 135, 222; R = 46 + 76 * p; r = R * 0.5; N = a.get("grooves", 6)
    d.ellipse([cx - R - 3, cy - R - 3, cx + R + 3, cy + R + 3], fill=INK)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=STEEL[2])
    d.ellipse([cx - R * 0.94, cy - R * 0.94, cx + R * 0.94, cy + R * 0.94], fill=STEEL[3])  # 총구 크라운
    d.arc([cx - R * 0.94, cy - R * 0.94, cx + R * 0.94, cy + R * 0.94], 200, 290, fill=STEEL[5], width=2)
    K = 16; spin = t * a.get("spin", 0.4)
    for k in range(K):
        rk = r / (1 + k * 0.32); f = 1 - k / K * 0.85
        tw = k * 0.32 + spin
        box = [cx - rk, cy - rk, cx + rk, cy + rk]
        d.ellipse(box, fill=shade(STEEL[3], f))
        for j in range(N):
            a0 = math.degrees(tw + j * 2 * math.pi / N); d.pieslice(box, a0, a0 + 360 / N * 0.45, fill=shade(STEEL[1], f))
        ri = rk * 0.9; d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=shade((54, 58, 64), f))
    lr = r / (1 + K * 0.32); d.ellipse([cx - lr, cy - lr, cx + lr, cy + lr], fill=(250, 240, 210))  # 반대편 빛
    if a.get("q", True) and t > 0.8 and int(t * 3) % 2:
        ui.ktext(d, (cx + R * 0.7, cy - R - 10), "?", GOLD, FB22)
    return im

# ======================= 강선: 총열 세로 단면 =======================
def bore_strip(L, r, P, N, x_off=0.0, back=True, land=STEEL[4], groove=STEEL[2], gold=None):
    """총열 안쪽 벽(뒤쪽 반) 그림: 폭 L, 높이 2r. 나선 홈을 곡선 띠로. gold=j(한 줄 강조)"""
    im = Image.new("RGB", (int(L), int(2 * r))); d = ImageDraw.Draw(im)
    for y in range(int(2 * r)):
        k = 0.55 + 0.45 * math.sin(math.pi * (y + 0.5) / (2 * r)); d.line([0, y, L, y], fill=shade(land, k))
    g = P / N * 0.48; th = [i / 16 * math.pi for i in range(17)]
    for cyc in range(-2, int(L / P) + 3):
        for j in range(N):
            x0 = cyc * P + j * P / N + x_off
            e1 = [(x0 + P * u / (2 * math.pi) * (1 if back else -1), r - r * math.cos(u)) for u in th]
            e2 = [(x + g, y) for x, y in e1]
            c = GOLD if gold is not None and j == gold and cyc == 0 else groove
            for (p0, p1), (q0, q1) in zip(zip(e1, e1[1:]), zip(e2, e2[1:])):
                k = 0.55 + 0.45 * math.sin(math.pi * clamp((p0[1] + p1[1]) / 2 / (2 * r), 0.01, 0.99))
                d.polygon([p0, p1, q1, q0], fill=shade(c, k) if c != GOLD else c)
    return im

def draw_bullet(d, x, cy, r, L, phase=0.0, P=60, N=6, engraved=True, marker=True):
    """총알 측면(오른쪽이 앞). x=뒤끝. 원통부에 강선 자국(앞면이라 홈과 반대 기울기), marker=회전 표시 줄"""
    body = L * 0.55; nose = L - body
    pts = [(x, cy - r), (x + body, cy - r)] + [(x + body + nose * math.sin(u * math.pi / 2), cy - r * math.cos(u * math.pi / 2) ) for u in [i / 6 for i in range(1, 7)]]
    pts += [(x + body + nose * math.sin(u * math.pi / 2), cy + r * math.cos(u * math.pi / 2)) for u in [i / 6 for i in range(5, -1, -1)]] + [(x, cy + r)]
    d.polygon(pts, fill=COPPER)
    d.polygon([(x, cy - r), (x + body, cy - r), (x + body + nose * 0.5, cy - r * 0.55), (x, cy - r * 0.55)], fill=COPPER_L)
    d.polygon([(x, cy + r * 0.6), (x + body + nose * 0.5, cy + r * 0.55), (x + body, cy + r), (x, cy + r)], fill=COPPER_D)
    if engraved:
        g = P / N * 0.48
        for j in range(-N * 2, N * 3):
            x0 = j * P / N + phase / (2 * math.pi) * P
            seg = [(x0 - P * (u / 8 * math.pi) / (2 * math.pi), cy - r * math.cos(u / 8 * math.pi)) for u in range(9)]
            seg = [(sx, sy) for sx, sy in seg if x + 1 <= sx <= x + body - 1]
            if len(seg) > 1: d.line(seg, fill=COPPER_D, width=max(1, int(g * 0.35)))
    if marker:
        u = phase % (2 * math.pi)
        if u < math.pi:
            my = cy - r * math.cos(u); d.line([x + 2, my, x + body - 2, my], fill=CREAM, width=2)
    d.line([x, cy - r, x, cy + r], fill=COPPER_D, width=2)

def spin_icon(d, cx, cy, r, t, c=GOLD, speed=1.0):
    a0 = (t * 360 * speed) % 360
    d.arc([cx - r, cy - r, cx + r, cy + r], a0, a0 + 270, fill=c, width=2)
    e = math.radians(a0 + 270); ex, ey = cx + r * math.cos(e), cy + r * math.sin(e)
    tx, ty = -math.sin(e), math.cos(e)
    d.polygon([(ex + tx * 5, ey + ty * 5), (ex - ty * 4, ey + tx * 4), (ex + ty * 4, ey - tx * 4)], fill=c)

def barrel(t, a):
    """총열 세로 단면(앞쪽 반을 잘라 안이 보임). 홈(파인 곳)·산(남은 곳) 나선. 총알이 지나가며 회전.
    args: rows=[{twist:1.0, label}](생략 시 큰 총열 1개), travel=[t0,t1](총알 이동, 없으면 총알 없음), loop=false,
          tags=true(홈/산 콜아웃), ruler=true(한 바퀴 길이 자), grooves=6, gas=true"""
    im = ui.grad((24, 26, 32), (40, 42, 46)); d = ImageDraw.Draw(im)
    for y in range(96, 346, 6): d.line([0, y, W, y], fill=(30, 32, 38))
    rows = a.get("rows") or [{"twist": a.get("twist", 1.0)}]
    single = len(rows) == 1 and not a.get("rows")
    N = a.get("grooves", 6)
    for ri, row in enumerate(rows):
        n = len(rows); r = 26 if single else 15; wall = 14 if single else 9
        cy = 214 if single else (165 + ri * 128 if n > 1 else 214)
        x0, x1 = 44, 258; P = (150 if single else 120) / row.get("twist", 1.0)
        # 약실(왼쪽 몸통)
        d.rectangle([6, cy - r - wall - 8, x0 + 4, cy + r + wall + 8], fill=STEEL[1]); d.rectangle([6, cy - r - wall - 8, x0 + 4, cy - r - wall - 5], fill=STEEL[3])
        strip = bore_strip(x1 - x0, r, P, N, 6, gold=row.get("gold"))
        im.paste(strip, (x0, int(cy - r))); d = ImageDraw.Draw(im)
        for yy, sgn in ((cy - r - wall, 1), (cy + r, -1)):  # 잘린 단면(빗금)
            d.rectangle([x0, yy, x1, yy + wall], fill=STEEL[3])
            for hx in range(x0 - wall, x1, 5): d.line([max(x0, hx), yy + (max(x0, hx) - hx), min(x1, hx + wall), yy + min(wall, x1 - hx)], fill=STEEL[2])
            d.line([x0, yy if sgn == 1 else yy + wall, x1, yy if sgn == 1 else yy + wall], fill=STEEL[5])
        # 단면 가장자리의 홈 톱니 (홈 깊이)
        for k in range(int((x1 - x0) / (P / N))):
            gx = x0 + 6 + k * P / N
            if gx < x1 - 3: d.rectangle([gx, cy - r - 2, gx + P / N * 0.48 * 0.5, cy - r], fill=STEEL[2]); d.rectangle([gx, cy + r, gx + P / N * 0.48 * 0.5, cy + r + 2], fill=STEEL[2])
        d.rectangle([x1, cy - r - wall, x1 + 3, cy + r + wall], fill=STEEL[4])
        if row.get("label"): ui.chip(d, (x0, cy - r - wall - 22), row["label"], col(row.get("color", "gold")))
        # 총알
        tv = a.get("travel")
        if tv:
            tt = t
            if a.get("loop"): span = tv[1] - tv[0] + 0.6; tt = tv[0] + ((t - tv[0]) % span if t > tv[0] else t - tv[0])
            p = ease((tt - tv[0]) / max(0.01, tv[1] - tv[0])); L = 2.6 * r
            bx = 10 + (x1 + 40 - 10) * p; phase = (bx - x0) / P * 2 * math.pi
            if a.get("gas", True) and 0 < p < 1 and bx > x0:
                for gx in range(int(x0), int(bx)):
                    k = (gx - x0) / max(1, bx - x0); c = shade(ORANGE, 0.4 + 0.6 * k)
                    if (gx + int(t * 30)) % 3: d.line([gx, cy - r + 3, gx, cy + r - 3], fill=c)
            if bx < x1 + 40:
                draw_bullet(d, bx, cy, r - 1, L, phase if bx > x0 else 0, P, N, engraved=bx > x0 + 4)
                if bx > x0 and bx < x1 + 20: spin_icon(d, bx + L * 0.5, cy - r - wall - 10 if single else cy, 8 if single else 6, phase / (2 * math.pi), GOLD if single else CREAM, 1)
        # 한 바퀴 길이 자
        if a.get("ruler"):
            g = eout((t - 0.4) / 0.9); ry = cy + r + wall + 8; rx0 = x0 + 6; rx1 = rx0 + P * g
            d.line([rx0, ry, rx1, ry], fill=GOLD, width=2); d.line([rx0, ry - 4, rx0, ry + 4], fill=GOLD, width=2)
            if g > 0.05: d.line([rx1, ry - 4, rx1, ry + 4], fill=GOLD, width=2)
            if g > 0.9: ui.ktext(d, (rx0 + 4, ry + 4), row.get("ruler_text", "1회전"), GOLD, FB11)
    if a.get("tags") and single:
        r = 26; cy = 214; P = 150 / rows[0].get("twist", 1.0); g = P / N * 0.48
        gx = 44 + 6 + P * 0.25 + 2 * P / N + g / 2; lx = gx + P / N / 2 + 2
        if t > 0.5: ui.callout(d, (gx, cy), (gx - 20, 126), a.get("groove_text", "홈"), RED, 1)
        if t > 1.0: ui.callout(d, (lx + 4, cy + 6), (lx + 40, 282), a.get("land_text", "산"), CYAN, 2)
    return im

# ======================= 강선: 총알 회전 클로즈업 =======================
def bullet(t, a):
    """큰 총알 측면이 회전하며 날아감(배경 속도선). 강선 자국이 미끄러지듯 움직임.
    args: spin=2.0(초당 바퀴), marks=true, blink=false(자국 깜빡 강조), bg="sky|dark" """
    dark = a.get("bg", "dark") == "dark"
    im = ui.grad((20, 22, 28), (40, 44, 60)) if dark else sky((70, 100, 150), (180, 200, 210)); d = ImageDraw.Draw(im)
    rnd = random.Random(2)
    for _ in range(26):
        y = rnd.uniform(100, 340); x = (rnd.uniform(0, W) - t * 500) % (W + 80) - 40
        d.line([x, y, x + rnd.uniform(18, 46), y], fill=(70, 74, 80) if dark else (220, 230, 235))
    cy = 222; r = 30; L = 190; x = 30 + math.sin(t * 2) * 2
    phase = t * a.get("spin", 2.0) * 2 * math.pi
    for k in range(5): d.line([x - 8 - k * 14, cy - 10 + k * 5, x - 30 - k * 14, cy - 10 + k * 5], fill=(110, 116, 120))
    draw_bullet(d, x, cy, r, L, phase, 70, 6, a.get("marks", True), True)
    if a.get("blink") and int(t * 4) % 2: d.rectangle([x, cy - r - 2, x + L * 0.55, cy + r + 2], outline=GOLD)
    spin_icon(d, x + L * 0.3, cy - r - 22, 11, t * a.get("spin", 2.0) * 0.5, GOLD)
    return im

# ======================= 강선: 회전 없음 vs 회전 =======================
def flight(t, a):
    """위: 회전 없는 총알이 뒤집히며 비틀거림 → 표적에 옆으로 구멍 / 아래: 회전하는 총알이 곧게 → 둥근 구멍.
    args: top="회전 없음", bottom="회전", fly=[0.3, 2.3]"""
    im = Image.new("RGB", (W, H), INK); d = ImageDraw.Draw(im)
    fl = a.get("fly", [0.3, 2.3]); p = clamp((t - fl[0]) / (fl[1] - fl[0]))
    for k, (y0, y1) in enumerate(((100, 218), (226, 344))):
        bg = ui.grad((70, 100, 150), (176, 190, 170), w=W, h=y1 - y0); im.paste(bg, (0, y0)); d = ImageDraw.Draw(im)
        d.rectangle([0, y1 - 16, W, y1], fill=(80, 90, 50))
        cy = (y0 + y1) / 2 + 4; tx = 236
        d.rectangle([tx + 6, y1 - 16, tx + 10, y1], fill=(104, 90, 68))
        d.rectangle([tx - 2, cy - 30, tx + 18, cy + 22], fill=CREAM)
        for rr, c in ((22, INK), (15, CREAM), (11, INK), (6, RED)):
            d.ellipse([tx + 8 - rr * 0.45, cy - 4 - rr, tx + 8 + rr * 0.45, cy - 4 + rr], outline=c if c != RED else RED, fill=RED if c == RED else None)
        bx = 16 + (tx - 26) * p
        if k == 0:
            by = cy - 4 + math.sin(p * 9) * 10 * p + p * p * 14; ang = -p * 900
            for i in range(10):
                q = p - i * 0.03
                if q > 0: d.point((16 + (tx - 26) * q, cy - 4 + math.sin(q * 9) * 10 * q + q * q * 14), fill=CREAM)
            if p < 1:
                pts = tf([(-9, -3), (4, -3), (9, 0), (4, 3), (-9, 3)], bx, by, ang); d.polygon(pts, fill=COPPER)
            else:
                d.ellipse([tx + 1, by - 3, tx + 15, by + 3], fill=INK)  # 옆으로 찢어진 구멍
            if t > fl[1] + 0.2: icon_x(d, 16, y0 + 24)
            ui.chip(d, (34, y0 + 18), a.get("top", "회전 없음"), RED)
        else:
            by = cy - 4
            for i in range(0, 60, 3):
                gx = bx - i
                if gx > 16: d.point((gx, by), fill=CREAM)
            if p < 1:
                d.polygon([(bx - 9, by - 3), (bx + 4, by - 3), (bx + 9, by), (bx + 4, by + 3), (bx - 9, by + 3)], fill=COPPER)
                ph = t * 20; d.line([bx - 8 + (ph * 4) % 12, by - 3, bx - 8 + (ph * 4) % 12, by + 3], fill=COPPER_D)
                spin_icon(d, bx, by - 14, 5, t * 2, GOLD, 1)
            else:
                d.ellipse([tx + 6, by - 2, tx + 10, by + 2], fill=INK)
            if t > fl[1] + 0.2: icon_check(d, 16, y0 + 24)
            ui.chip(d, (34, y0 + 18), a.get("bottom", "회전"), HUD)
    return im

def icon_x(d, x, y):
    d.line([x, y, x + 10, y + 10], fill=RED, width=3); d.line([x + 10, y, x, y + 10], fill=RED, width=3)

def icon_check(d, x, y):
    d.line([x, y + 5, x + 4, y + 10], fill=HUD, width=3); d.line([x + 4, y + 10, x + 11, y], fill=HUD, width=3)

# ======================= 팽이 비교 =======================
def draw_top(d, x, y, ang, spin, t, sc=1.0):
    """팽이: (x,y)=바닥 닿는 끝. ang=기울기. spin=회전 무늬 속도"""
    o = (x, y, ang, sc)
    poly(d, [(0, 0), (-26, -30), (26, -30)], o, (226, 64, 48))
    for k in range(5):  # 회전 줄무늬
        u = ((k / 5 + t * spin) % 1); xs = -26 + 52 * u
        poly(d, [(0, 0), (xs * 0.9, -30), (xs * 0.9 + 6, -30)], o, (250, 204, 72))
    poly(d, [(-30, -30), (30, -30), (30, -38), (-30, -38)], o, (130, 30, 26))
    poly(d, [(-30, -38), (30, -38), (24, -42), (-24, -42)], o, (240, 130, 40))
    poly(d, [(-3, -42), (3, -42), (3, -56), (-3, -56)], o, STEEL[4])

def tops(t, a):
    """왼쪽 도는 팽이(꼿꼿) / 오른쪽 멈춘 팽이(쓰러짐). args: left="돈다", right="멈춤", fall=[0.6, 1.4], result=["서 있음","쓰러짐"]"""
    im = ui.grad((74, 64, 50), (48, 42, 34)); d = ImageDraw.Draw(im)
    d.rectangle([0, 300, W, 345], fill=(104, 90, 68)); d.line([0, 300, W, 300], fill=(138, 122, 92))
    for x in range(0, W, 30): d.line([x, 300, x - 20, 345], fill=(88, 76, 58))
    lx, rx = 72, 196
    wob = math.sin(t * 5) * 3
    d.ellipse([lx - 22, 296, lx + 22, 304], fill=(74, 64, 50))
    draw_top(d, lx, 300, wob, 3.0, t)
    for k in range(3):  # 회전 호
        rr = 34 + k * 6; a0 = (t * 500 + k * 120) % 360; d.arc([lx - rr, 248 - rr * 0.3, lx + rr, 248 + rr * 0.3], a0, a0 + 70, fill=CREAM)
    fa = a.get("fall", [0.6, 1.4]); p = ease((t - fa[0]) / (fa[1] - fa[0]))
    bounce = abs(math.sin(clamp(t - fa[1], 0, 0.5) * 12)) * 4 * clamp(1 - (t - fa[1]) * 2) if t > fa[1] else 0
    draw_top(d, rx, 300, -72 * p + bounce, 0.0, t)
    ui.chip(d, (lx - 26, 112), a.get("left", "돈다"), HUD); ui.chip(d, (rx - 26, 112), a.get("right", "멈춤"), RED)
    res = a.get("result", ["서 있음", "쓰러짐"])
    if t > fa[1] + 0.2:
        center = lambda x, s: ui.ktext(d, (x - FB11.getlength(s) / 2, 312), s, CREAM, FB11)
        center(lx, res[0]); center(rx, res[1])
    return im

# ======================= 표적지 탄착군 =======================
def target(t, a):
    """표적지 1~2장에 탄착점이 하나씩. 다 찍히면 탄착군 원.
    args: sheets=[{label, spread(px), color, seed}], n=8, start=0.4, gap=0.18, group_text="탄착군" """
    im = ui.grad((40, 44, 46), (62, 70, 40)); d = ImageDraw.Draw(im)
    sh = a.get("sheets", [{"label": "", "spread": 10}]); m = len(sh); n = a.get("n", 8)
    w = 112 if m == 2 else 170; hgt = 170 if m == 2 else 200
    for i, s in enumerate(sh):
        cx = (70 + i * 130) if m == 2 else 135; cy = 230
        d.rectangle([cx - w / 2 + 3, cy - hgt / 2 + 4, cx + w / 2 + 3, cy + hgt / 2 + 4], fill=(30, 34, 22))
        d.rectangle([cx - w / 2, cy - hgt / 2, cx + w / 2, cy + hgt / 2], fill=CREAM)
        R = w * 0.44
        for k in range(5, 0, -1):
            rr = R * k / 5; d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=INK if k <= 2 else CREAM, outline=INK)
        d.line([cx - R, cy, cx + R, cy], fill=(110, 116, 120)); d.line([cx, cy - R, cx, cy + R], fill=(110, 116, 120))
        rnd = random.Random(s.get("seed", 3 + i)); c = col(s.get("color", "red")); sp = s.get("spread", 10)
        off = s.get("offset", [0, 0]); hits = []
        for k in range(n):
            hx = cx + off[0] + clamp(rnd.gauss(0, sp), -R, R); hy = cy + off[1] + clamp(rnd.gauss(0, sp), -R, R); hits.append((hx, hy))
            ta = a.get("start", 0.4) + k * a.get("gap", 0.18)
            if t >= ta:
                if t - ta < 0.12: d.ellipse([hx - 6, hy - 6, hx + 6, hy + 6], fill=GOLD)
                d.ellipse([hx - 2.5, hy - 2.5, hx + 2.5, hy + 2.5], fill=c, outline=INK)
        if s.get("label"): ui.chip(d, (cx - w / 2, cy - hgt / 2 - 22), s["label"], c)
        tg = a.get("start", 0.4) + n * a.get("gap", 0.18) + 0.2
        if t > tg and a.get("group", True):
            mx = sum(h[0] for h in hits) / n; my = sum(h[1] for h in hits) / n
            rr = max(math.hypot(h[0] - mx, h[1] - my) for h in hits) + 4
            rr *= eout((t - tg) / 0.4)
            for k in range(24):
                if k % 2 == 0: d.arc([mx - rr, my - rr, mx + rr, my + rr], k * 15, k * 15 + 12, fill=GOLD, width=2)
            if t > tg + 0.4 and s.get("size"): ui.ktext(d, (cx - FB11.getlength(s["size"]) / 2, cy + hgt / 2 + 6), s["size"], c, FB11)
    return im

KIT = {
    "cockpit": (cockpit, [], set(), "조종사 시점 조종석: 기울어진 하늘·계기판·경고등·사출 손잡이. args: alarm, roll[[초,각]], smoke, grab[t0,t1], pull_t(섬광), glow, hand"),
    "eject": (eject, [], set(), "사출 단계 측면 단면(앞=왼쪽). args: s[[초,단계 0~5]](1몸고정 2캐노피 3사출 4로켓 5드로그), steps, callout, ground(제로-제로), names"),
    "alt_split": (alt_split, [], set(), "분할: 고공(좌석째 드로그→기준선에서 낙하산) / 저공(바로 낙하산). args: left{chip,note,line,sub}, right{chip,note}, drop"),
    "chute": (chute, [], set(), "아침 하늘, 낙하산 조종사 + 떨어지는 빈 좌석. args: seat, ground, top"),
    "muzzle": (muzzle, [], set(), "총구 정면 줌 인, 안쪽 나선 홈 터널. args: zoom[t0,t1], grooves, spin, q"),
    "barrel": (barrel, [], set(), "총열 세로 단면(홈/산 나선) + 총알 통과·회전. args: rows[{twist,label,color,gold,ruler_text}], twist, travel[t0,t1], loop, tags, groove_text, land_text, ruler, grooves, gas"),
    "bullet": (bullet, [], set(), "총알 회전 클로즈업(강선 자국). args: spin, marks, blink, bg=dark|sky"),
    "flight": (flight, [], set(), "분할: 회전 없는 총알 뒤집힘 vs 회전 총알 직진 → 표적 구멍. args: top, bottom, fly[t0,t1]"),
    "tops": (tops, [], set(), "도는 팽이 vs 멈춘 팽이(쓰러짐). args: left, right, fall[t0,t1], result[2]"),
    "target": (target, [], set(), "표적지 1~2장 탄착점 + 탄착군 원. args: sheets[{label,spread,color,seed,offset,size}], n, start, gap, group"),
}
