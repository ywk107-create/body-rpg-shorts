"""3편(플레어)·4편(공습경보) 전용 장면. kit.py와 같은 규칙: f(t, a) → 270x480 RGB
3편: dogfight(측면 공중전: 추격·플레어·회피·꼬리) / seeker(미사일 열화상 시점) / flare_cut(플레어 단면·온도 비교)
4편: siren(거리+사이렌 탑) / wave(사이렌 파형 그래프) / alert_split(경계 vs 공습) / shelter(건물·지하철 단면 대피)
     road(도로 탑뷰 우측 정차) / phone(픽셀 폰: 앱→대피소→지도)"""
import math, random
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, HUD, CYAN, F11, FB11, FB22
from kit import clamp, eout, ease, center_text
from kit_record import keyed
from kit_science import shade, tf, poly, clouds, STEEL, ORANGE, FLAME

def mix(a, b, k): k = clamp(k); return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))
def lerp2(p, q, k): return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)
SMOKE = (196, 196, 190); JS = 1.6

# ======================= 3편: 전투기·미사일·플레어 =======================
JET = [(42, 0), (30, -4), (14, -6), (-30, -5), (-38, -4), (-38, 4), (-30, 5), (20, 5), (34, 3)]
def draw_jet(d, x, y, ang=0, sc=1.0, burner=0.0, t=0.0):
    """측면 전투기(오른쪽이 앞). (x,y)=중심. 반환: 배기구 화면 좌표"""
    o = (x, y, ang, sc)
    if burner > 0:
        L = 8 + 6 * burner + math.sin(t * 50) * 2
        poly(d, [(-42, -3), (-42 - L, 0), (-42, 3)], o, ORANGE)
        poly(d, [(-42, -2), (-42 - L * 0.55, 0), (-42, 2)], o, FLAME)
    poly(d, [(-22, -5), (-34, -21), (-40, -21), (-38, -5)], o, STEEL[2])        # 수직 꼬리
    poly(d, JET, o, (126, 132, 136))
    poly(d, [(42, 0), (30, -4), (14, -6), (-30, -5), (-30, -2), (30, -1)], o, (160, 166, 168))  # 윗면 빛
    poly(d, [(-30, 5), (20, 5), (34, 3), (20, 3)], o, STEEL[2])                 # 아랫면 그늘
    poly(d, [(26, -4), (18, -10), (8, -10), (4, -5)], o, (60, 110, 150))         # 캐노피
    poly(d, [(18, -9), (12, -9), (10, -6)], o, (170, 210, 230))
    poly(d, [(10, 2), (-22, 10), (-31, 10), (-18, 1)], o, STEEL[2])              # 날개
    poly(d, [(-28, 2), (-41, 7), (-45, 7), (-38, 1)], o, STEEL[2])               # 수평 꼬리
    poly(d, [(6, 0), (0, 4), (-6, 4), (-4, 0)], o, STEEL[0])                     # 흡입구
    poly(d, [(-42, -3), (-38, -4), (-38, 4), (-42, 3)], o, (40, 42, 46))         # 배기구
    return tf([(-43, 0)], *o)[0]

def draw_missile(d, x, y, ang, sc=1.0, t=0.0):
    o = (x, y, ang, sc)
    L = 5 + math.sin(t * 60) * 1.5
    poly(d, [(-8, -1.5), (-8 - L, 0), (-8, 1.5)], o, FLAME)
    poly(d, [(-8, -2), (8, -2), (11, 0), (8, 2), (-8, 2)], o, (214, 214, 206))
    poly(d, [(8, -2), (11, 0), (8, 2)], o, (110, 116, 120))
    poly(d, [(-8, -2), (-4, -2), (-7, -5), (-9, -5)], o, (160, 166, 168))
    poly(d, [(-8, 2), (-4, 2), (-7, 5), (-9, 5)], o, (160, 166, 168))

def draw_flare(d, x, y, life, t, big=1.0):
    """타는 플레어: 흰 심 + 주황 테 (life 0~1, 1이 막 점화)"""
    if life <= 0: return
    r = (2.5 + 2.5 * life) * big + math.sin(t * 40 + x) * 0.6
    d.ellipse([x - r * 2, y - r * 2, x + r * 2, y + r * 2], fill=mix(ORANGE, (250, 200, 120), 0.3))
    d.ellipse([x - r * 1.3, y - r * 1.3, x + r * 1.3, y + r * 1.3], fill=FLAME)
    d.ellipse([x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7], fill=(255, 255, 245))

def dogfight(t, a):
    """측면 공중전. 카메라가 전투기를 따라감(구름이 뒤로 흐름).
    args: time=day|dusk, jet=true, burner, warn=true(붉은 테두리+경보칩), warn_text,
          missile={t0, t1(도달), start[x,y], to=jet|flare, switch(플레어로 눈 돌리는 시각), boom=true},
          flares={t, n, gap}, turn=[t0,t1](급상승 선회), trails={n, t0, t1}(하늘에 남은 플레어 꼬리, 전투기 없이)"""
    dusk = a.get("time") == "dusk"
    im = ui.grad((44, 40, 84), (236, 150, 96)) if dusk else ui.grad((50, 84, 150), (176, 196, 212))
    d = ImageDraw.Draw(im)
    if dusk: d.ellipse([186, 300, 236, 350], fill=(250, 200, 120))
    ui.mountains(d, 405, (62, 58, 90) if dusk else (110, 130, 150), 3, 20)
    ui.mountains(d, 430, (40, 40, 60) if dusk else (80, 96, 70), 7, 26)
    d.rectangle([0, 440, W, H], fill=(40, 40, 60) if dusk else (80, 96, 70))
    speed = 0 if a.get("trails") else -120
    clouds(d, t, 21, 6, 0, speed, 110, 330, (230, 200, 190) if dusk else (220, 224, 226))

    tr = a.get("trails")
    if tr:  # 하늘에 남은 플레어 꼬리 (천사 날개 모양으로 휘어 떨어짐)
        n = tr.get("n", 8); t0, t1 = tr.get("t0", 0.0), tr.get("t1", 2.6); cx, cy = 135, 120
        for i in range(n):
            side = -1 if i % 2 else 1; k = i // 2
            vx = side * (40 + k * 22); vy = -30 + k * 8
            def fp(s): return (cx + vx * s * (1 - 0.25 * s), cy + vy * s + 46 * s * s)
            p = clamp((t - t0 - i * 0.06) / (t1 - t0)); s_end = 2.2 * eout(p)
            prev = None
            for j in range(31):
                q = fp(s_end * j / 30)
                if prev: d.line([prev, q], fill=mix((250, 236, 220), (220, 170, 150), j / 30) if dusk else (236, 236, 230), width=3 if j > 20 else 2)
                prev = q
            if p < 1: draw_flare(d, *prev, 1 - p * 0.5, t)
        return im

    turn = a.get("turn"); ang = 0.0; jx, jy = 168, 214
    if turn:
        k = ease((t - turn[0]) / max(0.01, turn[1] - turn[0])); ang = 38 * k; jy -= 70 * k; jx -= 8 * k
    jy += math.sin(t * 2.3) * 2

    def jet_at(s):
        kk = ease((s - turn[0]) / max(0.01, turn[1] - turn[0])) if turn else 0
        an = 38 * kk; x = 168 - 8 * kk; y = 214 - 70 * kk + math.sin(s * 2.3) * 2
        return tf([(-43, 0)], x, y, an, JS)[0]

    fl = a.get("flares") or {}
    def flare_pos(i, s):
        ti = fl.get("t", 1.0) + i * fl.get("gap", 0.14); q = s - ti
        if q < 0: return None
        x0, y0 = jet_at(ti); side = 1 if i % 2 else -1
        return (x0 - 70 * q - 18 * q * q, y0 + side * 10 * q + 14 * q + 30 * q * q)

    # 플레어 (전투기보다 뒤에 그림)
    for i in range(fl.get("n", 0)):
        p = flare_pos(i, t)
        if not p: continue
        ti = fl.get("t", 1.0) + i * fl.get("gap", 0.14)
        for j in range(1, 12):  # 연기 꼬리
            q = flare_pos(i, t - j * 0.07)
            if q: r = 1.5 + j * 0.5; d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=mix(SMOKE, (150, 170, 190), j / 14))
        draw_flare(d, *p, clamp(1 - (t - ti) / 4), t, 1.3)

    # 미사일
    m = a.get("missile"); boom_xy = None
    if m:
        t0, t1 = m.get("t0", 0.0), m.get("t1", 5.0); st = m.get("start", [-30, 280])
        def mpos(s):
            p = clamp((s - t0) / max(0.01, t1 - t0)) ** 1.25
            tgt = jet_at(s)
            if m.get("to") == "flare" and flare_pos(0, s):
                w = ease((s - m.get("switch", 1.5)) / 0.5); fp0 = flare_pos(0, s); tgt = lerp2(tgt, fp0, w)
            return lerp2(st, tgt, p)
        if t >= t0:
            done = m.get("to") == "flare" and m.get("boom", True) and t >= t1
            for j in range(1, 22):  # 연기 꼬리
                s = t - j * 0.08
                if s < t0: break
                q = mpos(s); r = 1.5 + j * 0.35; d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=mix((236, 236, 230), (176, 186, 200), j / 22))
            if not done:
                p0, p1 = mpos(t - 0.04), mpos(t)
                an = math.degrees(math.atan2(-(p1[1] - p0[1]), p1[0] - p0[0] + 1e-6))
                draw_missile(d, *p1, an, 1.5, t)
            else: boom_xy = mpos(t1)

    if a.get("jet", True): draw_jet(d, jx, jy, ang, JS, a.get("burner", 0.6 if turn else 0.3), t)
    if boom_xy: im = ui.flash(im, boom_xy, 12, t - (m.get("t1", 5.0))); d = ImageDraw.Draw(im)
    if a.get("warn"):
        on = int(t * 4) % 2
        if on:
            for k in range(3): d.rectangle([k, 92 + k, W - 1 - k, 349 - k], outline=RED)
        ui.chip(d, (8, 102), a.get("warn_text", "미사일 경보"), RED if on else (110, 36, 28))
    return im

# ----------------------- 미사일 열화상 시점 -----------------------
def seeker(t, a):
    """열추적 미사일의 눈(흰색=뜨거움). 뒤에서 본 전투기, 배기구가 하얗게 빛남. 조준 사각형.
    args: lock_t=0.8(LOCK 표시), flares={t,n,gap}, shift=t(사각형이 플레어로 옮겨감), reject=t(최신 탐색기: 플레어 무시하고 전투기 유지),
          legend=true(온도 막대), lock_text="LOCK", fake_text="가짜" """
    rnd = random.Random(int(t * 12))
    im = ui.grad((22, 22, 26), (64, 64, 68)); d = ImageDraw.Draw(im)
    for _ in range(140): d.point((rnd.uniform(0, W), rnd.uniform(90, 350)), fill=(80, 80, 84))
    for y in (250, 262): d.line([0, y + math.sin(t) * 2, W, y + math.sin(t) * 2 - 6], fill=(46, 46, 50))  # 지평선 흔적
    jx = 135 + math.sin(t * 1.3) * 10; jy = 200 + math.sin(t * 1.7) * 6; sc = 1.0 + 0.06 * t
    body = (112, 112, 116); warm = (150, 150, 152)
    def S(pts): return [(jx + x * sc, jy + y * sc) for x, y in pts]
    d.polygon(S([(-78, 6), (-14, -2), (14, -2), (78, 6), (78, 10), (14, 8), (-14, 8), (-78, 10)]), fill=body)       # 날개
    d.polygon(S([(-34, 18), (-8, 10), (8, 10), (34, 18), (34, 21), (-34, 21)]), fill=body)                           # 수평 꼬리
    d.polygon(S([(-3, -6), (-2, -44), (2, -44), (3, -6)]), fill=body)                                                 # 수직 꼬리
    d.ellipse(S([(-16, -14), (16, 18)])[0] + S([(-16, -14), (16, 18)])[1], fill=warm)                                 # 동체 단면
    d.ellipse(S([(-12, -10), (12, 14)])[0] + S([(-12, -10), (12, 14)])[1], fill=(190, 190, 190))
    nx, ny = jx, jy + 2 * sc
    for r, c in ((14, (210, 210, 206)), (9, (240, 240, 236)), (5, (255, 255, 255))):
        rr = r * sc + math.sin(t * 30) * 0.6; d.ellipse([nx - rr, ny - rr, nx + rr, ny + rr], fill=c)

    fl = a.get("flares") or {}; fps = []
    for i in range(fl.get("n", 0)):
        ti = fl.get("t", 1.0) + i * fl.get("gap", 0.15); q = t - ti
        if q < 0: fps.append(None); continue
        side = -1 if i % 2 == 0 else 1
        x = nx + side * (26 + i * 10) * q * 1.4; y = ny + 22 * q + 26 * q * q
        life = clamp(1 - q / 3.5); fps.append((x, y))
        for j in range(1, 10):
            qq = q - j * 0.06
            if qq < 0: break
            px = nx + side * (26 + i * 10) * qq * 1.4; py = ny + 22 * qq + 26 * qq * qq; r = 2 + j * 0.6
            d.ellipse([px - r, py - r, px + r, py + r], fill=(150, 150, 150))
        for r, c in ((16, (230, 230, 226)), (10, (250, 250, 246)), (6, (255, 255, 255))):
            rr = r * (0.5 + 0.5 * life); d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=c)
    im = ui.bloom(im, 220, 6, 1.1); d = ImageDraw.Draw(im)

    # 조준 사각형
    box = (nx, ny); sh = a.get("shift"); rj = a.get("reject")
    if sh is not None and fps and fps[0]:
        box = lerp2((nx, ny), fps[0], ease((t - sh) / 0.5))
    rr = 22; c = HUD
    if rj is not None and t > rj:
        for p in fps:
            if p:
                d.line([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], fill=RED, width=2); d.line([p[0] + 7, p[1] - 7, p[0] - 7, p[1] + 7], fill=RED, width=2)
        if fps and fps[0] and int(t * 3) % 2: ui.ktext(d, (fps[0][0] - 12, fps[0][1] + 12), a.get("fake_text", "가짜"), RED, FB11)
    bx, by = box
    for sx in (-1, 1):
        for sy in (-1, 1):
            d.line([bx + sx * rr, by + sy * rr, bx + sx * (rr - 8), by + sy * rr], fill=c, width=2)
            d.line([bx + sx * rr, by + sy * rr, bx + sx * rr, by + sy * (rr - 8)], fill=c, width=2)
    d.line([bx, 96, bx, by - rr - 4], fill=(70, 120, 60)); d.line([bx, by + rr + 4, bx, 346], fill=(70, 120, 60))
    d.line([0, by, bx - rr - 4, by], fill=(70, 120, 60)); d.line([bx + rr + 4, by, W, by], fill=(70, 120, 60))
    lt = a.get("lock_t")
    if lt is not None and t > lt and (t - lt > 0.6 or int(t * 8) % 2):
        ui.chip(d, (bx - 22, by + rr + 6), a.get("lock_text", "LOCK"), HUD)
    # 원형 시야 테두리 + 눈금
    d.ellipse([-40, 60, W + 40, 360], outline=(90, 90, 94), width=2)
    if a.get("legend", False):
        for i in range(60):
            c2 = int(40 + i * 3.5); d.line([252, 300 - i * 2, 262, 300 - i * 2], fill=(c2, c2, c2)); d.line([252, 299 - i * 2, 262, 299 - i * 2], fill=(c2, c2, c2))
        ui.ktext(d, (226, 174), "뜨거움", CREAM, F11); ui.ktext(d, (226, 304), "차가움", CREAM, F11)
    ui.ktext(d, (8, 104), "IR", HUD, FB11)
    return im

# ----------------------- 플레어 단면 / 온도 비교 -----------------------
def flare_cut(t, a):
    """mode=cut: 플레어 통 단면(점화약·화약 덩어리·덮개) 번호 콜아웃 → fire 시각에 화약이 튀어나가 탐
       args: parts=["점화약","마그네슘 계열 화약","덮개"], fire=2.6, part_t=0.4(첫 콜아웃), gap=0.5
       mode=temp: 엔진 배기 vs 플레어 온도계 + 빛 크기. args: left, right, fill=[0.55, 0.95], t0=0.3"""
    im = ui.grad((26, 30, 22), (46, 52, 34)); d = ImageDraw.Draw(im)
    for x in range(0, W, 27): d.line([x, 90, x, 350], fill=(36, 42, 28))
    for y in range(90, 350, 27): d.line([0, y, W, y], fill=(36, 42, 28))
    if a.get("mode", "cut") == "temp":
        L, R = a.get("left", "엔진 배기"), a.get("right", "플레어"); fv = a.get("fill", [0.55, 0.95]); t0 = a.get("t0", 0.3)
        for i, (x, name, v, c) in enumerate(((78, L, fv[0], (230, 150, 70)), (192, R, fv[1], (255, 250, 230)))):
            p = eout((t - t0 - i * 0.25) / 1.6) * v
            # 빛 (적외선 밝기)
            gy = 140; rr = 8 + 26 * p
            for k, cc in ((1.0, mix(INK, c, 0.35)), (0.7, mix(INK, c, 0.7)), (0.4, c)):
                d.ellipse([x - rr * k, gy - rr * k, x + rr * k, gy + rr * k], fill=cc)
            # 온도계
            d.rounded_rectangle([x - 9, 186, x + 9, 318], 8, fill=INK, outline=STEEL[3])
            d.ellipse([x - 14, 304, x + 14, 332], fill=INK, outline=STEEL[3])
            h = 118 * p; d.rectangle([x - 4, 312 - h, x + 4, 314], fill=RED); d.ellipse([x - 10, 308, x + 10, 328], fill=RED)
            for k in range(6): d.line([x + 10, 200 + k * 20, x + 16, 200 + k * 20], fill=STEEL[3])
            center = x - FB11.getlength(name) / 2
            ui.ktext(d, (center, 334), name, GOLD if i else CREAM, FB11)
        if t > t0 + 2.0:
            ui.ktext(d, (124, 230), ">", GOLD, FB22)
        return im
    parts = a.get("parts", ["점화약", "마그네슘 계열 화약", "덮개"]); fire = a.get("fire", 2.6)
    pt0, gap = a.get("part_t", 0.4), a.get("gap", 0.5)
    x0, x1, y0, y1 = 30, 220, 176, 236
    d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=INK)
    d.rectangle([x0, y0, x1, y1], fill=STEEL[3])                       # 알루미늄 통
    d.rectangle([x0, y0, x1, y0 + 6], fill=STEEL[4]); d.rectangle([x0, y1 - 6, x1, y1], fill=STEEL[2])
    d.rectangle([x0 + 6, y0 + 8, x1, y1 - 8], fill=(40, 42, 46))        # 잘린 안쪽
    d.rectangle([x0 + 8, y0 + 12, x0 + 30, y1 - 12], fill=(170, 60, 44))  # 점화약(임펄스 카트리지)
    d.rectangle([x0 + 30, y0 + 12, x0 + 36, y1 - 12], fill=STEEL[1])    # 피스톤
    k = eout((t - fire) / 0.5) if t > fire else 0
    px = x0 + 38 + k * 120
    if k < 1 or t < fire + 0.5:
        rnd = random.Random(3)
        d.rectangle([px, y0 + 10, px + 140, y1 - 10], fill=(196, 196, 186))   # 화약 덩어리
        for _ in range(60): d.point((px + rnd.uniform(2, 138), rnd.uniform(y0 + 12, y1 - 12)), fill=(236, 236, 228) if rnd.random() < 0.5 else (150, 150, 144))
    if t < fire: d.rectangle([x1 - 4, y0 + 6, x1 + 4, y1 - 6], fill=STEEL[1])  # 덮개
    else:
        q = t - fire; cx, cy = min(x1 - 10 + q * 40, 200), min(y0 + 40 + q * q * 50, 290)
        d.rectangle([x1 + 8 + q * 60, y0 - 10 + q * 80, x1 + 14 + q * 60, y0 + 40 + q * 80], fill=STEEL[1])  # 날아가는 덮개
        if q > 0.3:
            im = ui.bloom(im, 230, 6, 1.0); d = ImageDraw.Draw(im)
            draw_flare(d, cx, cy, 1.0, t, 2.6)
            rnd = random.Random(int(t * 20))
            for _ in range(14):
                ang = rnd.uniform(0, 6.28); r = rnd.uniform(10, 30)
                d.point((cx + math.cos(ang) * r, cy + math.sin(ang) * r), fill=GOLD)
    anchors = [(x0 + 19, y1 - 14), (x0 + 110, y0 + 14), (x1, y0 + 10)]
    spots = [(20, 270), (110, 128), (176, 270)]
    for i, s in enumerate(parts[:3]):
        if t > pt0 + i * gap and (t < fire or i == 1):
            anc = anchors[i] if i != 1 else ((px + 70, y0 + 14) if t < fire + 0.3 else (min(x1 - 10 + (t - fire) * 40, 200), min(y0 + 40 + (t - fire) ** 2 * 50, 290)))
            ui.callout(d, anc, spots[i], s, GOLD if i == 1 else CREAM, i + 1)
    return im

# ======================= 4편: 공습경보 =======================
def person(d, x, y, t=0.0, walk=0.0, c=(100, 112, 62), sc=1.0, up=False, ph=0.0):
    """작은 사람: (x,y)=발. walk=걷는 속도(다리 흔들림), up=고개 듦"""
    s = math.sin(t * 10 * walk + ph) * 3 * sc if walk else 0
    d.line([x, y - 7 * sc, x - 2 * sc + s, y], fill=(40, 42, 46), width=max(1, int(2 * sc)))
    d.line([x, y - 7 * sc, x + 2 * sc - s, y], fill=(40, 42, 46), width=max(1, int(2 * sc)))
    d.rectangle([x - 3 * sc, y - 15 * sc, x + 3 * sc, y - 7 * sc], fill=c)
    hy = y - 19 * sc - (1 if up else 0)
    d.ellipse([x - 3 * sc, hy - 3 * sc, x + 3 * sc, hy + 3 * sc], fill=(220, 184, 150))
    d.rectangle([x - 3 * sc, hy - 3 * sc, x + 3 * sc, hy - 1 * sc], fill=(40, 34, 30))

COATS = [(100, 112, 62), (110, 200, 230), (226, 64, 48), (240, 232, 206), (250, 204, 72), (120, 100, 160)]

def siren_horn(d, x, y, sc=1.0):
    """사이렌 탑 꼭대기: 나팔 여러 개"""
    d.rectangle([x - 3, y, x + 3, y + 200], fill=STEEL[1]); d.rectangle([x - 1, y, x + 1, y + 200], fill=STEEL[3])
    d.rectangle([x - 10, y - 6, x + 10, y + 6], fill=STEEL[2])
    for s in (-1, 1):
        d.polygon([(x + s * 8, y - 4), (x + s * 26, y - 14), (x + s * 26, y + 14), (x + s * 8, y + 4)], fill=STEEL[4])
        d.polygon([(x + s * 22, y - 12), (x + s * 26, y - 14), (x + s * 26, y + 14), (x + s * 22, y + 12)], fill=STEEL[2])
    d.polygon([(x - 6, y - 6), (x - 10, y - 26), (x + 10, y - 26), (x + 6, y - 6)], fill=STEEL[3])

def rings(d, x, y, t, bg, n=4, span=110, col=GOLD, sides=(-1, 1)):
    for k in range(n):
        r = (t * 55 + k * span / n) % span + 14; fade = r / (span + 14)
        c = mix(col, bg, fade)
        for s in sides:
            box = [x - r, y - r, x + r, y + r]
            d.arc(box, 150 if s < 0 else -30, 210 if s < 0 else 30, fill=c, width=2)

def street(im, t, bright=1.0):
    d = ImageDraw.Draw(im)
    rnd = random.Random(8)
    x = -10
    while x < W:
        w = rnd.randint(34, 58); h = rnd.randint(90, 170); c = mix((70, 76, 90), (150, 156, 160), bright * 0.4 + rnd.random() * 0.2)
        d.rectangle([x, 300 - h, x + w, 300], fill=c)
        for yy in range(300 - h + 8, 292, 12):
            for xx in range(x + 5, x + w - 5, 9):
                d.rectangle([xx, yy, xx + 4, yy + 5], fill=mix((60, 70, 90), (250, 220, 150), 0.3 if rnd.random() < 0.7 else 0.9))
        x += w + rnd.randint(2, 8)
    d.rectangle([0, 300, W, 316], fill=(150, 146, 136)); d.line([0, 300, W, 300], fill=(190, 186, 176))
    d.rectangle([0, 316, W, H], fill=(56, 58, 62))
    for xx in range(0, W, 30): d.rectangle([xx + 4, 396, xx + 18, 399], fill=(220, 220, 210))
    return d

def siren(t, a):
    """아침 거리 + 사이렌 탑. args: ring=true(음파 링), people=6, stop_t(사람들 멈추고 올려다봄), time=dawn|day,
       clear=true(해제: 밝아지고 사람들이 건물에서 나옴), bubble="경보 해제"(확성기 말풍선), bubble_t"""
    day = a.get("time", "dawn") != "dawn" or a.get("clear")
    top, bot = ((90, 140, 200), (210, 220, 220)) if day else ((70, 80, 130), (240, 190, 150))
    im = ui.grad(top, bot); d = ImageDraw.Draw(im)
    if not day: d.ellipse([30, 200, 70, 240], fill=(250, 214, 150))
    clouds(d, t, 31, 3, 0, -6, 110, 170, (236, 236, 232))
    d = street(im, t, 1.0 if day else 0.5)
    hx, hy = 206, 128
    siren_horn(d, hx, hy)
    if a.get("ring", True): rings(d, hx, hy, t, bot)
    n = a.get("people", 6); st = a.get("stop_t")
    for i in range(n):
        rnd = random.Random(i * 7 + 1); x0 = rnd.uniform(-20, W); v = rnd.choice([-1, 1]) * rnd.uniform(12, 22)
        tt = t if st is None else min(t, st)
        if a.get("clear"):  # 건물 문에서 나와 흩어짐
            k = eout((t - 0.3 - i * 0.25) / 1.6); x = 40 + i * 30 + v * 1.2 * k
            if t < 0.3 + i * 0.25: continue
            person(d, x, 312, t, 1 if k < 1 else 0, COATS[i % 6], 1.8, ph=i)
        else:
            x = (x0 + v * tt) % (W + 40) - 20
            moving = st is None or t < st
            person(d, x, 312, t, 1 if moving else 0, COATS[i % 6], 1.8, up=not moving, ph=i)
            if not moving and t > st + 0.3 and i % 2 == 0: ui.ktext(d, (x - 3, 262), "!", GOLD, FB22)
    if a.get("clear"):
        d.rectangle([28, 276, 46, 300], fill=(40, 34, 30)); d.rectangle([30, 278, 44, 300], fill=(250, 220, 150))
    if a.get("bubble") and t > a.get("bubble_t", 0.5):
        s = a["bubble"]; w = FB11.getlength(s) + 14; bx = hx - w + 20; by = hy + 34
        d.rectangle([bx, by, bx + w, by + 18], fill=CREAM, outline=INK); d.polygon([(hx - 6, by), (hx, by - 8), (hx + 2, by)], fill=CREAM)
        d.text((bx + 7, by + 3), s, font=FB11, fill=INK, fontmode="1")
    return im

def wave(t, a):
    """사이렌 소리 모양 그래프: 가로=시간, 세로=음 높이. 5초 오르고 3초 내림 반복.
    args: cycles=2, up=5, down=3, draw=[t0,t1], marks=true(5초↑ 3초↓ 표시), count=true(×N), total="= 약 1분", total_t"""
    im = ui.grad((20, 24, 18), (34, 40, 26)); d = ImageDraw.Draw(im)
    gx0, gx1, gy0, gy1 = 30, 252, 140, 300
    for x in range(gx0, gx1 + 1, 18): d.line([x, gy0, x, gy1], fill=(40, 48, 30))
    for y in range(gy0, gy1 + 1, 20): d.line([gx0, y, gx1, y], fill=(40, 48, 30))
    d.line([gx0, gy0 - 6, gx0, gy1], fill=CREAM); d.line([gx0, gy1, gx1 + 6, gy1], fill=CREAM)
    ui.ktext(d, (6, 112), "높은 음", CREAM, F11); ui.ktext(d, (6, 306), "낮은 음", CREAM, F11); ui.ktext(d, (226, 306), "시간", CREAM, F11)
    n = a.get("cycles", 2); up, dn = a.get("up", 5), a.get("down", 3); per = up + dn; T = n * per
    dr = a.get("draw", [0.3, 3.0]); p = clamp((t - dr[0]) / max(0.01, dr[1] - dr[0]))
    def val(s):
        r = s % per; return r / up if r < up else 1 - (r - up) / dn
    def xy(s): return (gx0 + (gx1 - gx0) * s / T, gy1 - 12 - (gy1 - gy0 - 30) * val(s))
    steps = max(2, int(220 * p)); pts = [xy(T * p * i / steps) for i in range(steps + 1)]
    if len(pts) > 1:
        d.line(pts, fill=(40, 90, 40), width=5); d.line(pts, fill=HUD, width=2)
        ex, ey = pts[-1]; d.ellipse([ex - 3, ey - 3, ex + 3, ey + 3], fill=GOLD)
    if a.get("marks", True) and p > up / T + 0.02:
        a0, a1 = xy(0), xy(up - 0.01)
        ui.ktext(d, ((a0[0] + a1[0]) / 2 - 6, a1[1] + 6 if n <= 2 else gy0 - 18), f"{up}초↑", GOLD, FB11)
    if a.get("marks", True) and p > per / T + 0.01:
        b0 = xy(up); b1 = xy(per - 0.01)
        ui.ktext(d, ((b0[0] + b1[0]) / 2 - 4, b0[1] - 16 if n <= 2 else gy0 - 18), f"{dn}초↓", CYAN, FB11)
    if a.get("count", False):
        k = min(n, int(T * p / per + 1e-6)); ui.ktext(d, (196, 112), f"×{k}", GOLD, FB22)
    if a.get("total") and t > a.get("total_t", dr[1] + 0.3):
        center_text(d, 318, a["total"], GOLD, FB22)
    # 스피커 아이콘 (그리는 동안 떨림)
    sx, sy = 236 + (math.sin(t * 30) if 0 < p < 1 else 0), 114
    d.polygon([(sx, sy + 4), (sx + 5, sy + 4), (sx + 11, sy - 1), (sx + 11, sy + 15), (sx + 5, sy + 10), (sx, sy + 10)], fill=CREAM) if not a.get("count") else None
    return im

def icon_speaker(d, x, y, t, c=CREAM, waves=True):
    d.rectangle([x - 14, y - 8, x - 4, y + 8], fill=c); d.polygon([(x - 4, y - 8), (x + 10, y - 20), (x + 10, y + 20), (x - 4, y + 8)], fill=c)
    if waves:
        for k in range(3):
            if int(t * 4 + k) % 3 != 0: d.arc([x + 6 - k * 0, y - 12 - k * 8, x + 20 + k * 10, y + 12 + k * 8], -50, 50, fill=c, width=2)

def alert_split(t, a):
    """분할: 왼쪽 경계경보(음성 방송) / 오른쪽 공습경보(사이렌 파상음 + 방송).
    args: left={chip, note, sub}, right={chip, note, sub}"""
    L, R = a.get("left", {}), a.get("right", {})
    im = Image.new("RGB", (W, H), INK)
    im.paste(ui.grad((30, 40, 50), (60, 76, 90), w=134), (0, 0)); im.paste(ui.grad((60, 24, 20), (110, 46, 34), w=134), (136, 0))
    d = ImageDraw.Draw(im); d.rectangle([134, 92, 136, 350], fill=INK)
    ui.chip(d, (8, 104), L.get("chip", "경계경보"), CYAN); ui.chip(d, (144, 104), R.get("chip", "공습경보"), RED)
    icon_speaker(d, 54, 180, t, CREAM)
    s = L.get("sub", "음성 방송"); ui.ktext(d, (67 - FB11.getlength(s) / 2, 222), s, CREAM, FB11)
    siren_horn(d, 203, 170); rings(d, 203, 170, t, (90, 40, 30), 3, 60, GOLD)
    # 작은 파형
    pts = []
    for i in range(61):
        s_ = i / 60 * 16; r = s_ % 8; v = r / 5 if r < 5 else 1 - (r - 5) / 3
        pts.append((150 + i * 1.7, 262 - 22 * v))
    d.line(pts[:max(2, int(61 * clamp(t / 1.5)))], fill=GOLD, width=2)
    s = R.get("sub", "사이렌 + 방송"); ui.ktext(d, (203 - FB11.getlength(s) / 2, 222), s, GOLD, FB11)
    if L.get("note") and t > 0.6: ui.ktext(d, (67 - F11.getlength(L["note"]) / 2, 300), L["note"], CREAM, F11)
    if R.get("note") and t > 1.0: ui.ktext(d, (203 - F11.getlength(R["note"]) / 2, 300), R["note"], CREAM, F11)
    return im

def stairs(d, x, y0, y1, w=30, c=(120, 116, 106)):
    n = int((y1 - y0) / 6)
    for i in range(n): d.rectangle([x + i * w / n, y0 + i * 6, x + w, y0 + i * 6 + 6], fill=c)

def shelter(t, a):
    """건물 세로 단면: 지상 3층 + 지하 2층, 계단을 따라 사람들이 지하로 내려감.
    args: kind=building|subway, start=0.4, arrow=true("지하 ↓"), label="대피", people=5"""
    sky = ui.grad((70, 90, 130), (170, 180, 190)); im = sky; d = ImageDraw.Draw(im)
    gy = 228
    d.rectangle([0, gy, W, H], fill=(84, 70, 54))
    rnd = random.Random(2)
    for _ in range(80): d.point((rnd.uniform(0, W), rnd.uniform(gy + 4, H)), fill=(104, 90, 68))
    kind = a.get("kind", "building"); n = a.get("people", 5); st = a.get("start", 0.4)
    if kind == "subway":
        st_im = ui.grad((70, 90, 130), (170, 180, 190)); street(st_im, t, 0.8); im.paste(st_im, (0, -70)); d = ImageDraw.Draw(im)
        d.rectangle([0, 246, W, H], fill=(84, 70, 54))
        for _ in range(60): d.point((rnd.uniform(0, W), rnd.uniform(250, H)), fill=(104, 90, 68))
        # 지하 승강장 (자막 위에 오도록 262~330)
        d.rectangle([0, 262, W, 336], fill=(60, 64, 70)); d.rectangle([0, 318, W, 326], fill=(150, 146, 136))
        d.rectangle([0, 326, W, 336], fill=(40, 42, 46))
        for xx in range(80, W, 40): d.rectangle([xx + 6, 268, xx + 30, 276], fill=(240, 232, 206))
        d.rounded_rectangle([150, 282, 300, 318], 6, fill=(110, 200, 230))
        for xx in range(160, 270, 22): d.rectangle([xx, 290, xx + 14, 302], fill=(40, 60, 80))
        d.rectangle([40, 246, 74, 318], fill=(60, 64, 70)); stairs(d, 40, 246, 316, 34)
        d.rectangle([34, 200, 80, 228], outline=(110, 200, 230), width=2); ui.ktext(d, (41, 207), "지하철", CYAN, F11)
        path = [(8, 244), (40, 244), (74, 316), (130, 316)]
    else:
        bx0, bx1 = 40, 230
        d.rectangle([bx0, 108, bx1, gy], fill=(150, 146, 136))
        d.rectangle([bx0, gy, bx1, 340], fill=(110, 106, 98))
        for fy in (108, 148, 188, gy, 284, 340): d.rectangle([bx0, fy - 3, bx1, fy], fill=(70, 66, 60))
        for fy in (114, 154, 194):
            for xx in range(bx0 + 10, bx1 - 50, 26): d.rectangle([xx, fy + 6, xx + 14, fy + 22], fill=(110, 170, 200))
        d.rectangle([bx0, 104, bx1, 108], fill=(90, 86, 80))
        sx = bx1 - 44
        for fy0, fy1 in ((148, 188), (188, gy), (gy, 284), (284, 340)):
            stairs(d, sx, fy0, fy1 - 3, 36)
        if t > st:  # 지하 대피 공간 강조
            k = 0.35 + 0.15 * math.sin(t * 5)
            d.rectangle([bx0 + 3, 287, bx1 - 48, 337], fill=mix((110, 106, 98), (90, 160, 80), k))
        path = [(bx0 + 20, 225), (sx, 225), (sx + 36, 281), (sx, 281), (sx - 10, 281), (sx + 36, 281), (sx + 36, 337), (bx0 + 30, 337)]
        path = [(bx0 + 20, 225), (sx, 225), (sx + 36, 281), (sx + 36, 337), (bx0 + 30, 337)]
        d.rectangle([bx0 - 4, gy - 30, bx0, gy], fill=(40, 34, 30))
    # 경로 길이
    segs = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]; tot = sum(segs)
    def at(s):
        s = clamp(s) * tot
        for i, L in enumerate(segs):
            if s <= L: return lerp2(path[i], path[i + 1], s / L)
            s -= L
        return path[-1]
    for i in range(n):
        p = (t - st - i * 0.35) / 2.4
        x, y = at(p) if p > 0 else path[0]
        if p > 0 or i == 0: person(d, x - (i * 6 if p >= 1 else 0), y, t, 1 if 0 < p < 1 else 0, COATS[i % 6], 1.3, ph=i)
    if a.get("arrow", True) and t > st:
        on = int(t * 3) % 2; ax = 252 if kind == "building" else 120
        d.polygon([(ax - 6, 250), (ax + 6, 250), (ax + 6, 280), (ax + 12, 280), (ax, 294), (ax - 12, 280), (ax - 6, 280)], fill=GOLD if on else (160, 130, 40))
    if a.get("label") and t > st + 1.6:
        ui.chip(d, (50, 290) if kind == "building" else (150, 248), a["label"], HUD)
    gl = gy if kind == "building" else 236; ui.ktext(d, (6, gl + 4), "지상", CREAM, F11); ui.ktext(d, (6, gl + 18), "지하", GOLD, FB11)
    return im

def car(d, x, y, c, ang=0.0):
    pts = tf([(-7, -12), (7, -12), (7, 12), (-7, 12)], x, y, ang, 1.0); d.polygon(pts, fill=INK)
    pts = tf([(-6, -11), (6, -11), (6, 11), (-6, 11)], x, y, ang, 1.0); d.polygon(pts, fill=c)
    d.polygon(tf([(-5, -6), (5, -6), (5, -1), (-5, -1)], x, y, ang, 1.0), fill=(60, 90, 120))
    d.polygon(tf([(-5, 5), (5, 5), (5, 8), (-5, 8)], x, y, ang, 1.0), fill=(60, 90, 120))

def road(t, a):
    """도로 탑뷰(위쪽으로 진행 3차로). stop_t부터 차들이 오른쪽 가장자리로 붙어 서고 사람이 내려 인도→건물로.
    args: stop_t=0.8, out_t=2.0, cars=6, label="우측 정차", door="대피소" """
    im = Image.new("RGB", (W, H), (56, 58, 62)); d = ImageDraw.Draw(im)
    rx0, rx1 = 40, 196
    d.rectangle([0, 0, rx0, H], fill=(90, 110, 70)); d.rectangle([rx1, 0, rx1 + 22, H], fill=(150, 146, 136))
    d.rectangle([rx1 + 22, 0, W, H], fill=(120, 116, 106))
    for yy in range(0, H, 56): d.rectangle([rx1 + 28, yy + 4, W - 4, yy + 50], fill=(150, 146, 136)); d.rectangle([rx1 + 30, yy + 6, W - 6, yy + 48], fill=(100, 96, 88))
    d.rectangle([rx0, 0, rx0 + 2, H], fill=GOLD); d.rectangle([rx1 - 2, 0, rx1, H], fill=CREAM)
    lw = (rx1 - rx0) / 3; st = a.get("stop_t", 0.8); out = a.get("out_t", 2.0)
    scroll = (min(t, st) * 120 + max(0, t - st) * 120 * max(0, 1 - (t - st) / 0.8) * 0.5)
    for k in (1, 2):
        x = rx0 + k * lw
        for yy in range(-40, H + 40, 28): y = (yy + scroll) % (H + 40) - 20; d.rectangle([x - 1, y, x + 1, y + 14], fill=CREAM)
    door_y = 236; d.rectangle([W - 8, door_y - 14, W, door_y + 14], fill=(250, 220, 150))
    if a.get("door"): ui.chip(d, (W - FB11.getlength(a["door"]) - 22, door_y - 40), a["door"], HUD)
    n = a.get("cars", 6)
    for i in range(n):
        lane = i % 3; y0 = 120 + (i // 3) * 92 + lane * 26 - (lane == 1) * 40
        x0 = rx0 + lw * (lane + 0.5)
        k = ease((t - st - lane * 0.15) / 1.0)
        xs = rx1 - 12; ys = 110 + i * 42
        x = x0 + (xs - x0) * k; y = y0 + (ys - y0) * k
        ang = -math.sin(k * math.pi) * 25
        car(d, x, y, COATS[(i + 2) % 6], ang)
        if t > out + i * 0.15:  # 내려서 인도 → 건물 문
            q = clamp((t - out - i * 0.15) / 2.2)
            px = lerp2((xs + 10, ys), (rx1 + 12, ys), clamp(q * 3)); px = lerp2(px, (W - 12, door_y), clamp(q * 1.5 - 0.5))
            d.ellipse([px[0] - 3, px[1] - 3, px[0] + 3, px[1] + 3], fill=COATS[i % 6]); d.ellipse([px[0] - 2, px[1] - 2, px[0] + 2, px[1] + 2], fill=(220, 184, 150))
    if t > st and a.get("label", "우측 정차"):
        on = int(t * 3) % 2
        d.polygon([(110, 300), (150, 300), (150, 292), (166, 306), (150, 320), (150, 312), (110, 312)], fill=GOLD if on else (160, 130, 40))
        ui.chip(d, (80, 326), a.get("label", "우측 정차"), GOLD)
    return im

def phone(t, a):
    """픽셀 휴대폰 UI. 0단계 홈(앱 아이콘) → 1단계 메뉴 → 2단계 지도(내 위치·대피소 핀).
    args: app="안전디딤돌", menu=["대피소","행동요령","재난문자"], steps=[t1,t2](단계 넘어가는 시각), start=0(시작 단계),
          dist="가까운 대피소", q=false(지도 핀에 ? 표시)"""
    im = ui.grad((30, 34, 22), (50, 58, 36)); d = ImageDraw.Draw(im)
    for x in range(0, W, 27): d.line([x, 90, x, 350], fill=(40, 46, 30))
    px0, py0, px1, py1 = 70, 96, 200, 346
    d.rounded_rectangle([px0 - 3, py0 - 3, px1 + 3, py1 + 3], 14, fill=INK)
    d.rounded_rectangle([px0, py0, px1, py1], 12, fill=(40, 42, 46))
    sx0, sy0, sx1, sy1 = px0 + 7, py0 + 18, px1 - 7, py1 - 14
    d.rectangle([sx0, sy0, sx1, sy1], fill=(236, 236, 228)); d.rounded_rectangle([118, py0 + 6, 152, py0 + 11], 3, fill=INK)
    steps = a.get("steps", [1.4, 2.8]); stage = a.get("start", 0) + sum(t > s for s in steps)
    tap = None
    if stage == 0:
        d.rectangle([sx0, sy0, sx1, sy1], fill=(70, 110, 150))
        for i in range(12):
            x = sx0 + 10 + (i % 3) * 38; y = sy0 + 14 + (i // 3) * 44
            hi = i == 4
            d.rounded_rectangle([x, y, x + 26, y + 26], 6, fill=(250, 140, 40) if hi else mix((150, 170, 190), (236, 236, 228), (i * 37 % 10) / 10))
            if hi:
                d.polygon([(x + 13, y + 5), (x + 22, y + 21), (x + 4, y + 21)], fill=CREAM)
                name = a.get("app", "안전디딤돌"); d.text((x + 13 - F11.getlength(name) / 2, y + 28), name, font=F11, fill=CREAM, fontmode="1")
                tap = (x + 13, y + 13)
    elif stage == 1:
        d.rectangle([sx0, sy0, sx1, sy0 + 22], fill=(250, 140, 40)); d.text((sx0 + 6, sy0 + 4), a.get("app", "안전디딤돌"), font=FB11, fill=INK, fontmode="1")
        for i, s in enumerate(a.get("menu", ["대피소", "행동요령", "재난문자"])):
            y = sy0 + 32 + i * 34; hi = i == 0
            d.rectangle([sx0 + 6, y, sx1 - 6, y + 26], fill=(250, 220, 170) if hi else (210, 210, 200), outline=(150, 146, 136))
            d.text((sx0 + 14, y + 6), s, font=FB11 if hi else F11, fill=INK, fontmode="1")
            if hi: tap = (sx1 - 26, y + 13)
    else:
        d.rectangle([sx0, sy0, sx1, sy1], fill=(220, 224, 210))
        for x in range(sx0 + 14, sx1, 30): d.rectangle([x, sy0, x + 6, sy1], fill=(250, 250, 244))
        for y in range(sy0 + 20, sy1, 40): d.rectangle([sx0, y, sx1, y + 6], fill=(250, 250, 244))
        d.rectangle([sx0 + 60, sy0 + 70, sx0 + 90, sy0 + 100], fill=(170, 200, 150))
        me = (sx0 + 52, sy0 + 150)
        k = 0.5 + 0.5 * math.sin(t * 6); r = 6 + 4 * k
        d.ellipse([me[0] - r, me[1] - r, me[0] + r, me[1] + r], fill=mix((110, 200, 230), (220, 224, 210), 0.5))
        d.ellipse([me[0] - 4, me[1] - 4, me[0] + 4, me[1] + 4], fill=(40, 110, 200), outline=CREAM)
        pins = [(sx0 + 88, sy0 + 112), (sx0 + 22, sy0 + 58), (sx0 + 96, sy0 + 196)]
        for i, (x, y) in enumerate(pins):
            if t - (steps[-1] if a.get("start", 0) < 2 else 0) < 0.2 + i * 0.25: continue
            c = (60, 160, 70) if i else (40, 140, 60)
            d.polygon([(x - 7, y - 16), (x + 7, y - 16), (x, y)], fill=c); d.ellipse([x - 8, y - 24, x + 8, y - 8], fill=c)
            d.text((x - 3, y - 22), "?" if a.get("q") else "+", font=FB11, fill=CREAM, fontmode="1")
        near = pins[0]
        if not a.get("q") and t > (steps[-1] if a.get("start", 0) < 2 else 0) + 1.0:
            dashes = 10
            for j in range(dashes):
                if j % 2 == 0: d.line([lerp2(me, near, j / dashes), lerp2(me, near, (j + 1) / dashes)], fill=(226, 64, 48), width=2)
            if a.get("dist"): ui.chip(d, (sx0 + 6, sy1 - 24), a["dist"], (40, 140, 60))
        d.rectangle([sx0, sy0, sx1, sy0 + 18], fill=(250, 140, 40)); d.text((sx0 + 6, sy0 + 3), "대피소", font=FB11, fill=INK, fontmode="1")
    if tap:  # 손가락 탭
        st_t = steps[stage] if stage < len(steps) else 99
        k = clamp((t - (st_t - 0.7)) / 0.5)
        if k > 0:
            fx, fy = lerp2((tap[0] + 60, tap[1] + 140), tap, ease(k))
            d.ellipse([fx - 7, fy - 7, fx + 7, fy + 7], fill=(220, 184, 150), outline=INK)
            d.rectangle([fx - 6, fy + 4, fx + 6, fy + 60], fill=(220, 184, 150))
            if k >= 1 and int(t * 10) % 2: d.ellipse([tap[0] - 12, tap[1] - 12, tap[0] + 12, tap[1] + 12], outline=GOLD, width=2)
    return im

KIT = {
    "dogfight": (dogfight, [], set(), "측면 공중전(카메라가 전투기 따라감). args: time=day|dusk, warn, missile{t0,t1,start,to=jet|flare,switch,boom}, flares{t,n,gap}, turn[t0,t1], burner, jet, trails{n,t0,t1}(하늘에 남은 플레어 꼬리)"),
    "seeker": (seeker, [], set(), "미사일 열화상 시점(흰색=뜨거움), 뒤에서 본 전투기 + 조준 사각형. args: lock_t, lock_text, flares{t,n,gap}, shift(플레어로 이동), reject(가짜 구분 X표), fake_text, legend"),
    "flare_cut": (flare_cut, [], set(), "mode=cut 플레어 단면 번호 콜아웃(parts, part_t, gap) → fire에 화약 튀어나가 탐 / mode=temp 온도계 비교(left, right, fill[2], t0)"),
    "siren": (siren, [], set(), "아침 거리 + 사이렌 탑 음파 링. args: ring, people, stop_t(멈춰 올려다봄), time=dawn|day, clear(해제: 건물에서 나옴), bubble(확성기 말풍선), bubble_t"),
    "wave": (wave, [], set(), "사이렌 파형 그래프(가로 시간·세로 음 높이). args: cycles, up=5, down=3, draw[t0,t1], marks, count(×N), total, total_t"),
    "alert_split": (alert_split, [], set(), "분할: 경계경보(음성 방송) / 공습경보(사이렌+방송). args: left{chip,sub,note}, right{chip,sub,note}"),
    "shelter": (shelter, [], set(), "건물 단면(지상3·지하2) 또는 지하철역, 사람들이 계단으로 지하로. args: kind=building|subway, start, arrow, label, people"),
    "road": (road, [], set(), "도로 탑뷰: 차들이 오른쪽에 붙어 정차 → 사람들 인도·건물로. args: stop_t, out_t, cars, label, door"),
    "phone": (phone, [], set(), "픽셀 폰: 앱 → 메뉴 → 지도(내 위치·대피소 핀). args: app, menu[], steps[t1,t2], start(0~2), dist, q"),
}
