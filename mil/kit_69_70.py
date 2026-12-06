"""69편 근접신관(vtsky·vtcut·vtsignal), 70편 현충일(graves·halfmast·memline).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
원리 설명용 개략 그림(실제 신관 구조·치수와 다름)."""
import math, random
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, F11, FB11, FB22
from kit import clamp, ease, eout, col
from kit_43_44 import frame, arrow

def label(d, x, y, s, c=CREAM, anchor="c"):
    w = F11.getlength(s)
    x0 = x - w / 2 if anchor == "c" else x
    x0 = max(4, min(W - w - 6, x0))
    d.rectangle([x0 - 2, y - 1, x0 + w + 2, y + 12], fill=(16, 18, 24))
    ui.ktext(d, (x0, y), s, c, F11)

def mix(c1, c2, p): return tuple(int(c1[i] + (c2[i] - c1[i]) * p) for i in range(3))

# ───────────────────────── 69편: 근접신관 ─────────────────────────
PLANE = (92, 98, 104)

def prop_plane(d, x, y, s=1.0, t=0.0, smoke=0.0, tilt=0.0):
    """옛 프로펠러 비행기 옆모습(왼쪽이 앞). tilt: 기수 숙임(라디안)"""
    c, sn = math.cos(tilt), math.sin(tilt)
    def P(pts): return [(x + (px * c - py * sn) * s, y + (px * sn + py * c) * s) for px, py in pts]
    d.polygon(P([(-24, -2), (-18, -6), (18, -4), (26, -12), (30, -12), (28, -2), (20, 3), (-18, 4)]), fill=PLANE, outline=INK)
    d.polygon(P([(-6, 0), (8, 0), (12, 8), (-2, 8)]), fill=(70, 76, 82), outline=INK)  # 날개
    d.polygon(P([(-12, -6), (-4, -7), (-2, -4), (-12, -4)]), fill=(120, 170, 200))       # 조종석 창
    d.polygon(P([(20, 0), (30, -1), (32, 3), (22, 3)]), fill=(70, 76, 82))               # 꼬리날개
    pr = abs(math.sin(t * 40)) * 9 + 2
    d.line(P([(-26, -pr), (-26, pr)]), fill=(200, 200, 200), width=1)
    if smoke > 0:
        for i in range(10):
            u = i / 10.0
            sx, sy = P([(10 + u * 70 * smoke, -2 - u * 10 * smoke + math.sin(t * 3 + i) * 2)])[0]
            r = 2 + u * 6
            g = 60 + int(u * 80)
            d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(g, g, g + 4))

def shell(d, x, y, ang, s=1.0):
    """포탄(앞이 ang 방향)"""
    c, sn = math.cos(ang), math.sin(ang)
    def P(pts): return [(x + (px * c - py * sn) * s, y + (px * sn + py * c) * s) for px, py in pts]
    d.polygon(P([(-6, -2), (3, -2), (7, 0), (3, 2), (-6, 2)]), fill=(200, 170, 90), outline=INK)
    d.polygon(P([(3, -2), (7, 0), (3, 2)]), fill=(150, 160, 170))

def ring(d, x, y, r, c, w=1, a0=0, a1=360):
    d.arc([x - r, y - r, x + r, y + r], a0, a1, fill=c, width=w)

def burst(d, x, y, age, seed=3, big=1.0, frag=True):
    """공중 폭발: 섬광 → 연기 덩어리 + 파편 점"""
    if age < 0: return
    if age < 0.18:
        r = (10 + 60 * age) * big
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 190))
    k = eout(age / 1.2)
    r = (8 + 10 * k) * big
    g = int(90 - 40 * k)
    d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=(g + 30, g + 26, g + 20))
    d.ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.5, y + r * 0.4], fill=(g + 50, g + 44, g + 34))
    if frag and age < 1.6:
        rnd = random.Random(seed)
        for i in range(36):
            an = rnd.uniform(0, 2 * math.pi); sp = rnd.uniform(30, 70) * big
            px, py = x + math.cos(an) * sp * k * 1.3, y + math.sin(an) * sp * k * 1.3
            d.rectangle([px, py, px + 1, py + 1], fill=(250, 210, 120) if age < 0.6 else (150, 140, 120))

def sky_bg(dusk=False):
    im = ui.grad((40, 64, 110) if not dusk else (40, 44, 80), (170, 196, 214) if not dusk else (200, 140, 110))
    d = ImageDraw.Draw(im)
    r = random.Random(9)
    for i in range(5):
        x = r.uniform(0, W); y = r.uniform(110, 280); s = r.uniform(0.7, 1.3)
        for k in range(3): d.ellipse([x + k * 12 * s, y - 5 * s, x + k * 12 * s + 24 * s, y + 7 * s], fill=(214, 218, 226))
    return im, d

def gun(d, x, y, ang):
    """해상 대공포(개략): 바다 위 포탑"""
    d.rectangle([0, y + 10, W, H], fill=(40, 70, 104))
    for i in range(8):
        d.line([i * 36, y + 16, i * 36 + 14, y + 16], fill=(80, 116, 150))
    d.polygon([(x - 30, y + 10), (x + 30, y + 10), (x + 22, y - 6), (x - 22, y - 6)], fill=(110, 116, 122), outline=INK)
    ex, ey = x + math.cos(ang) * 34, y - 6 + math.sin(ang) * 34
    d.line([x, y - 6, ex, ey], fill=(80, 86, 92), width=4)
    return ex, ey

def vtsky(t, a):
    """하늘 옆모습: 포탄이 옛 비행기 쪽으로. mode=contact(맞히지 못하면 그냥 스쳐 지나감)|timed(정해 둔 시간에 터짐: 너무 일찍)|vt(전파 고리→되돌아온 전파→가까이서 폭발, smoke_t에 비행기 연기)|ground(땅 위 공중에서 터짐, 나무 위로 파편).
    args: t0(발사), t1(도착 예정), burst_t, rings(전파 표시), echo_t(되돌아오는 전파 시작), smoke_t, shell_text, plane_text, burst_text, timer(timed 모드 남은 초 표시), dusk, top, foot"""
    mode = a.get("mode", "vt")
    im, d = sky_bg(a.get("dusk", False))
    t0, t1 = a.get("t0", 0.3), a.get("t1", 2.6)
    bt = a.get("burst_t")
    if mode == "ground":
        d.rectangle([0, 290, W, H], fill=(70, 96, 52))
        rr = random.Random(4)
        for i in range(14):
            x = 10 + i * 19 + rr.uniform(-4, 4); h = rr.uniform(14, 24)
            d.rectangle([x - 1, 290 - h * 0.4, x + 1, 290], fill=(70, 50, 34))
            d.ellipse([x - 7, 290 - h, x + 7, 290 - h * 0.3], fill=(46, 80, 44), outline=INK)
        sx0, sy0, sx1, sy1 = -10, 130, 150, 246
        bt = bt if bt is not None else t1 - 0.2
        p = clamp((t - t0) / (t1 - t0)); pb = clamp((bt - t0) / (t1 - t0))
        if t < bt:
            x = sx0 + (sx1 - sx0) * p; y = sy0 + (sy1 - sy0) * p - 30 * math.sin(p * math.pi * 0.9)
            if t >= t0:
                shell(d, x, y, math.atan2(30, 80), 1.6)
                if a.get("rings") and t > t0 + 0.2:
                    for k in range(3):
                        rk = ((t * 40 + k * 12) % 36)
                        ring(d, x, y, rk, CYAN, 1, 20, 160)
        else:
            x = sx0 + (sx1 - sx0) * pb; y = sy0 + (sy1 - sy0) * pb - 30 * math.sin(pb * math.pi * 0.9)
            burst(d, x, y, t - bt, 5, 1.2)
            if t - bt > 0.3:
                d.line([x + 40, y, x + 40, 290], fill=GOLD)
                label(d, x + 40, (y + 290) / 2 - 6, a.get("height_text", "땅에 닿기 전"), GOLD)
        if a.get("burst_text") and t >= bt + 0.4: label(d, 135, 120, a["burst_text"], GOLD)
        frame(d, a); return im
    # 바다 위 포 + 비행기
    gx, gy = 40, 300
    ang = -0.72
    mx, my = gun(d, gx, gy, ang)
    # 비행기: 오른쪽에서 왼쪽으로 천천히
    smoke_t = a.get("smoke_t")
    sm = clamp((t - smoke_t) / 1.5) if smoke_t is not None and t >= smoke_t else 0.0
    px = 250 - 26 * t; py = 150 + 40 * sm * sm
    hit_x, hit_y = 250 - 26 * t1, 150
    miss = a.get("miss", 0 if mode != "contact" else -16)
    tx, ty = hit_x + 4, hit_y + miss
    if mode == "contact":  # 조금 빗나가 지나침
        ex, ey = tx + (tx - mx) * 0.6, ty + (ty - my) * 0.6
    else:
        ex, ey = tx, ty
    def spos(tt):
        p = clamp((tt - t0) / (t1 - t0))
        if mode == "contact" and tt > t1:
            p2 = clamp((tt - t1) / 0.9)
            return tx + (ex - tx) * p2, ty + (ey - ty) * p2
        return mx + (tx - mx) * p, my + (ty - my) * p
    sang = math.atan2(ty - my, tx - mx)
    if mode == "timed" and bt is None: bt = t0 + (t1 - t0) * 0.6
    if mode == "vt" and bt is None: bt = t1 - 0.25
    burst_on = mode in ("timed", "vt") and t >= bt
    prop_plane(d, px, py, 1.5, t, sm, tilt=-0.25 * sm)
    if a.get("plane_text") and t < (bt or 99): label(d, px, py - 30, a["plane_text"], CREAM)
    if t >= t0 and not burst_on:
        sx, sy = spos(t)
        if -10 < sx < W + 10:
            shell(d, sx, sy, sang, 1.6)
            for k in range(4):  # 꼬리 흔적
                qx, qy = spos(t - 0.04 * (k + 1))
                d.rectangle([qx, qy, qx + 1, qy + 1], fill=(250, 230, 170))
            if a.get("shell_text"): label(d, sx - 20, sy + 12, a["shell_text"], GOLD)
            if mode == "vt" and a.get("rings", True):
                for k in range(3):
                    rk = ((t * 50 + k * 14) % 42) + 4
                    ring(d, sx, sy, rk, CYAN, 1)
                et = a.get("echo_t", t1 - 0.9)
                if t >= et:  # 비행기에서 되돌아오는 전파
                    for k in range(2):
                        rk = ((t * 50 + k * 20) % 40) + 4
                        ring(d, px - 6, py, rk, GOLD, 1, 100, 250)
            if mode == "timed" and a.get("timer", True):
                left = max(0.0, bt - t)
                label(d, sx + 22, sy - 20, f"{left:.1f}초", RED)
    if burst_on:
        p = clamp((bt - t0) / (t1 - t0)); bx, by = mx + (tx - mx) * p, my + (ty - my) * p
        burst(d, bx, by, t - bt, 7, 1.0 if mode == "vt" else 0.9, frag=True)
        if a.get("burst_text") and t >= bt + 0.3: label(d, bx, by + 30, a["burst_text"], GOLD)
    if mode == "contact" and t > t1 + 0.2 and a.get("burst_text"):
        label(d, 135, 260, a["burst_text"], (200, 200, 200))
    frame(d, a)
    return im

# 신관 단면
CY = 214
PARTS = {  # 이름, 중심 x, 기본 글
    "antenna": (218, "안테나"), "osc": (188, "송수신 진공관"), "amp": (164, "증폭 진공관"),
    "trig": (142, "방아쇠 관"), "battery": (120, "전지"), "det": (100, "기폭관"), "fill": (62, "폭약"),
}

def vtcut(t, a):
    """포탄 앞부분 신관 옆 단면(앞=오른쪽, 개략). tags[{part:antenna|osc|amp|trig|battery|det|fill,text,t,color,up}], hl, g_t(뒤로 미는 큰 힘 화살표+g_text), spin_t(회전 화살표+spin_text), top, foot"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im)
    spin_t = a.get("spin_t"); spin = spin_t is not None and t >= spin_t
    g_t = a.get("g_t"); gk = ease(clamp((t - g_t) / 0.5)) if g_t is not None and t >= g_t else 0.0
    shake = math.sin(t * 60) * 1.5 * gk
    ox = shake
    hl = a.get("hl")
    # 몸통(폭약 칸)
    d.rectangle([24 + ox, CY - 30, 110 + ox, CY + 30], fill=(110, 116, 106), outline=INK)
    d.rectangle([30 + ox, CY - 24, 104 + ox, CY + 24], fill=(200, 176, 96) if hl != "fill" else (240, 210, 120), outline=INK)
    for i in range(10):
        x = 36 + (i * 17) % 64 + ox; y = CY - 18 + (i * 11) % 36
        d.rectangle([x, y, x + 2, y + 2], fill=(170, 146, 70))
    # 띠(구리 띠)
    d.rectangle([40 + ox, CY - 32, 50 + ox, CY + 32], fill=(190, 110, 60), outline=INK)
    # 신관 뾰족 머리(110~238)
    nose = [(110 + ox, CY - 30), (230 + ox, CY - 6), (238 + ox, CY), (230 + ox, CY + 6), (110 + ox, CY + 30)]
    d.polygon(nose, fill=(70, 76, 86), outline=INK)
    inner = [(114 + ox, CY - 25), (226 + ox, CY - 4), (226 + ox, CY + 4), (114 + ox, CY + 25)]
    d.polygon(inner, fill=(36, 40, 50))
    # 부품
    def tube(x, h, c):
        d.rectangle([x - 6 + ox, CY - h, x + 6 + ox, CY + h], fill=c, outline=INK)
        d.rectangle([x - 4 + ox, CY - h + 2, x + 4 + ox, CY - h + 5], fill=(240, 200, 120))
    tube(188, 9, (150, 170, 190) if hl != "osc" else (200, 230, 250))
    tube(164, 13, (150, 170, 190) if hl != "amp" else (200, 230, 250))
    tube(142, 15, (190, 150, 170) if hl != "trig" else (240, 190, 220))
    d.rectangle([114 + ox, CY - 17, 128 + ox, CY + 17], fill=(110, 130, 90) if hl != "battery" else (160, 200, 120), outline=INK)
    d.rectangle([94 + ox, CY - 8, 108 + ox, CY + 8], fill=(200, 80, 60) if hl != "det" else (255, 120, 90), outline=INK)
    d.line([204 + ox, CY, 232 + ox, CY], fill=(220, 200, 120) if hl != "antenna" else GOLD, width=2)
    # 배선
    for xa, xb in ((128, 136), (148, 158), (170, 182), (194, 204)):
        d.line([xa + ox, CY + 2, xb + ox, CY + 2], fill=(200, 160, 90))
    d.line([108 + ox, CY, 114 + ox, CY], fill=(200, 160, 90))
    # 큰 힘 화살표
    if gk > 0:
        for yy in (-48, 0, 48):
            xs = 250 - 20 * gk
            arrow(d, xs, CY + yy if yy else CY + 52, xs - 70 * gk, CY + yy if yy else CY + 52, RED, 3, 6) if yy else None
        arrow(d, 250, CY - 48, 250 - 80 * gk, CY - 48, RED, 3, 6)
        arrow(d, 250, CY + 48, 250 - 80 * gk, CY + 48, RED, 3, 6)
        if gk > 0.8 and a.get("g_text"): label(d, 190, CY - 72, a["g_text"], RED)
    if spin:
        k = (t - spin_t)
        for i in range(3):
            ph = (k * 6 + i * 2.1) % (2 * math.pi)
            yy = CY + math.cos(ph) * 40; vis = math.sin(ph) > 0
            x = 70 + i * 50
            if vis:
                d.ellipse([x - 3, yy - 3, x + 3, yy + 3], fill=GOLD)
        d.arc([20, CY - 44, 60, CY + 44], 90, 270, fill=GOLD, width=2)
        arrow(d, 40, CY + 44, 46, CY + 44, GOLD, 2, 4)
        if a.get("spin_text"): label(d, 80, CY + 54, a["spin_text"], GOLD)
    # 이름표
    for i, tg in enumerate(a.get("tags", [])):
        if t < tg.get("t", 0): continue
        cx, nm = PARTS[tg["part"]]
        up = tg.get("up", i % 2 == 0)
        c = col(tg.get("color"), CYAN)
        yy = CY - 64 - (14 if (i // 2) % 2 else 0) if up else CY + 44 + (14 if (i // 2) % 2 else 0)
        d.line([cx + ox, yy + (13 if up else 0), cx + ox, CY + (-12 if up else 12)], fill=c)
        label(d, cx, yy, tg.get("text", nm), c)
    ui.ktext(d, (6, 318), "개략도(실제 구조·크기와 다름)", (150, 156, 150), F11)
    frame(d, a)
    return im

def vtsignal(t, a):
    """위: 포탄과 비행기 사이 거리가 줄어듦 / 아래: 되돌아온 신호 파형이 커짐 → 문턱선을 넘는 순간 폭발.
    args: draw[t0,t1], thr(0~1, 문턱 높이), cross(0~1, 넘는 지점), th_text, wave_text, dist_text, burst_text, top, foot"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im)
    t0, t1 = a.get("draw", [0.3, 3.0])
    p = clamp((t - t0) / (t1 - t0))
    cross = a.get("cross", 0.82)
    thr = a.get("thr", 0.7)
    # 위: 거리 막대
    y = 138
    d.line([24, y, 246, y], fill=(80, 86, 96), width=2)
    pp = min(p, cross)
    sx = 30 + 170 * pp
    shell(d, sx, y, 0, 1.8)
    prop_plane(d, 226, y, 1.2, t, 0)
    if sx < 200:
        d.line([sx + 12, y + 14, 210, y + 14], fill=CYAN)
        label(d, (sx + 212) / 2, y + 18, a.get("dist_text", "거리"), CYAN)
    # 아래: 파형
    gx0, gx1, gy = 24, 246, 256
    A = 46
    d.rectangle([gx0 - 2, gy - A - 8, gx1 + 2, gy + A + 8], fill=(18, 22, 18), outline=(60, 70, 50))
    yt = gy - A * thr
    for x in range(gx0, gx1, 6):
        d.line([x, yt, x + 3, yt], fill=RED)
        d.line([x, gy + A * thr, x + 3, gy + A * thr], fill=RED)
    label(d, gx1 - 40, yt - 15, a.get("th_text", "문턱"), RED)
    pts = []
    xe = gx0 + (gx1 - gx0) * p
    xc = gx0 + (gx1 - gx0) * cross
    for x in range(gx0, int(xe) + 1):
        u = (x - gx0) / (gx1 - gx0)
        amp = 0.08 + 0.9 * (u / cross) ** 2.2 if u <= cross else 0.98
        pts.append((x, gy - A * amp * math.sin(x * 0.55)))
    if len(pts) > 1: d.line(pts, fill=(140, 230, 120), width=1)
    label(d, gx0 + 50, gy + A + 12, a.get("wave_text", "되돌아온 신호"), (140, 230, 120))
    if p >= cross:
        age = (t - (t0 + (t1 - t0) * cross))
        d.line([xc, gy - A - 6, xc, gy + A + 6], fill=GOLD, width=2)
        burst(d, 200, y, age, 11, 0.9)
        if age > 0.3 and a.get("burst_text"): label(d, 150, y + 34, a["burst_text"], GOLD)
    frame(d, a)
    return im

# ───────────────────────── 70편: 현충일 ─────────────────────────
def calm_sky(light=0.6):
    top = mix((40, 48, 70), (120, 150, 190), light); bot = mix((120, 110, 120), (226, 220, 206), light)
    return ui.grad(top, bot)

def mourner(d, x, y, bow=0.0, c=(40, 42, 48), s=1.0):
    """서 있는/고개 숙인 사람 실루엣"""
    hx = x + 3 * bow * s; hy = y - 26 * s + 3 * bow * s
    d.rectangle([x - 4 * s, y - 20 * s, x + 4 * s, y], fill=c)
    d.ellipse([hx - 3.5 * s, hy - 3.5 * s, hx + 3.5 * s, hy + 3.5 * s], fill=c)
    d.rectangle([x - 3 * s, y, x - 1 * s, y + 8 * s], fill=c); d.rectangle([x + 1 * s, y, x + 3 * s, y + 8 * s], fill=c)

def graves(t, a):
    """언덕의 묘역(개략): 줄지어 선 작은 비석, 조용한 빛. args: light(0~1), people(앞줄 사람 수), bow_t(고개 숙임), flowers_t(흰 꽃), text, text_t, top, foot"""
    im = calm_sky(a.get("light", 0.6)); d = ImageDraw.Draw(im)
    # 먼 산
    ui.mountains(d, 214, (96, 110, 108), 3, 22)
    # 언덕
    d.polygon([(0, 236), (80, 222), (180, 226), (W, 214), (W, H), (0, H)], fill=(84, 116, 70))
    # 비석 줄
    for row in range(6):
        y = 238 + row * 15; s = 0.7 + row * 0.12
        n = 11 - row
        for i in range(n + 1):
            x = (i + 0.5 * (row % 2)) * (W / n) - 4
            w, h = 5 * s, 9 * s
            d.rectangle([x - w / 2, y - h, x + w / 2, y], fill=(214, 212, 204), outline=(120, 124, 112))
            if a.get("flowers_t") is not None and t >= a["flowers_t"] + row * 0.15 and i % 2 == 0:
                d.rectangle([x - 1, y - 2, x + 1, y], fill=(250, 250, 244))
    n = a.get("people", 0); bt = a.get("bow_t")
    for i in range(n):
        bow = ease(clamp((t - bt) / 0.8)) if bt is not None and t >= bt else 0.0
        mourner(d, 70 + i * 32, 330, bow, (34, 36, 42), 1.2)
    if a.get("text") and t >= a.get("text_t", 0.6):
        label(d, 135, 132, a["text"], CREAM)
    frame(d, a)
    return im

def taegukgi(d, x0, y0, w, wave=0.0, t=0.0):
    """태극기(가로:세로=3:2). (x0,y0) 왼쪽 위(깃대 쪽)"""
    h = w * 2 / 3
    # 바탕(약간의 펄럭임: 세로 띠별 오프셋)
    cols = 12
    for i in range(cols):
        xa = x0 + w * i / cols; xb = x0 + w * (i + 1) / cols
        dy = math.sin(t * 3 + i * 0.6) * wave * (i / cols)
        d.rectangle([xa, y0 + dy, xb, y0 + h + dy], fill=(246, 246, 242))
    cx, cy = x0 + w / 2, y0 + h / 2
    R = h / 4  # 태극 지름 = 세로의 1/2
    ang = math.atan2(2, 3)  # 대각선 기울기(왼쪽 위→오른쪽 아래)
    # 태극: 위 빨강, 아래 파랑, 대각선 방향으로 기울어짐
    ca, sa = math.cos(ang), math.sin(ang)
    def rot(px, py): return (cx + px * ca - py * sa, cy + px * sa + py * ca)
    steps = 48
    red = [rot(R * math.cos(math.pi + math.pi * k / steps), R * math.sin(math.pi + math.pi * k / steps)) for k in range(steps + 1)]
    d.polygon(red + [rot(R, 0)], fill=(205, 46, 58))
    blue = [rot(R * math.cos(math.pi * k / steps), R * math.sin(math.pi * k / steps)) for k in range(steps + 1)]
    d.polygon(blue, fill=(0, 71, 160))
    r2 = R / 2
    lx, ly = rot(-r2, 0); rx, ry = rot(r2, 0)
    # 공식 도안: 빨강 머리는 왼쪽(깃대 쪽), 파랑 머리는 오른쪽
    d.ellipse([lx - r2, ly - r2, lx + r2, ly + r2], fill=(205, 46, 58))
    d.ellipse([rx - r2, ry - r2, rx + r2, ry + r2], fill=(0, 71, 160))
    # 4괘(세로 96 기준 단위: 중심에서 38·44·50, 길이 24, 굵기 4, 끊김 2)
    u = h / 96.0; th = max(1, int(round(4 * u)))
    def trigram(axis_ang, sign, bars):
        ca2, sa2 = math.cos(axis_ang), math.sin(axis_ang)
        for k, solid in enumerate(bars):
            dist = (38 + 6 * k) * u * sign
            ox, oy = cx + ca2 * dist, cy + sa2 * dist
            px, py = -sa2, ca2
            segs = [(-12, 12)] if solid else [(-12, -1), (1, 12)]
            for s0, s1 in segs:
                d.line([(ox + px * s0 * u, oy + py * s0 * u), (ox + px * s1 * u, oy + py * s1 * u)], fill=(0, 0, 0), width=th)
    trigram(ang, -1, (1, 1, 1))    # 건(왼쪽 위)
    trigram(ang, 1, (0, 0, 0))     # 곤(오른쪽 아래)
    trigram(-ang, -1, (1, 0, 1))   # 리(왼쪽 아래)
    trigram(-ang, 1, (0, 1, 0))    # 감(오른쪽 위)
    return h

def halfmast(t, a):
    """국기 게양대(개략): 평소 위치(점선 자리) → low_t에 깃면 세로 너비만큼 내려 담(조기). args: low_t, bracket_t, text, ghost(평소 자리 점선), top, foot"""
    im = calm_sky(a.get("light", 0.75)); d = ImageDraw.Draw(im)
    d.rectangle([0, 300, W, H], fill=(120, 126, 110))
    px = 96; ptop = 120
    d.rectangle([px - 2, ptop, px + 2, 300], fill=(200, 200, 196), outline=INK)
    d.ellipse([px - 5, ptop - 8, px + 5, ptop + 2], fill=GOLD, outline=INK)
    fw = 96; fh = fw * 2 / 3
    lt = a.get("low_t")
    k = ease(clamp((t - lt) / 1.6)) if lt is not None and t >= lt else 0.0
    y = ptop + 4 + fh * k
    if a.get("ghost", True) and k > 0:
        for xx in range(px + 3, px + 3 + fw, 6):
            d.line([xx, ptop + 4, xx + 3, ptop + 4], fill=(240, 240, 240)); d.line([xx, ptop + 4 + fh, xx + 3, ptop + 4 + fh], fill=(240, 240, 240))
        d.line([px + 3 + fw, ptop + 4, px + 3 + fw, ptop + 4 + fh], fill=(240, 240, 240))
    taegukgi(d, px + 3, y, fw, 1.5, t)
    bk = a.get("bracket_t")
    if bk is not None and t >= bk:
        x = px - 14
        d.line([x + 6, ptop + 4, x, ptop + 4, x, ptop + 4 + fh, x + 6, ptop + 4 + fh], fill=GOLD, width=2)
        label(d, 48, ptop + 4 + fh / 2 - 6, a.get("text", "깃면 너비만큼"), GOLD, "c")
    frame(d, a)
    return im

def memline(t, a):
    """조용한 연표(위→아래). items[{year,text,t}], 최신 항목만 밝게. 추모 톤(장식 없음). args: y0, y1, top, foot"""
    im = ui.grad((26, 30, 40), (52, 56, 66)); d = ImageDraw.Draw(im)
    items = a.get("items", []); n = max(1, len(items))
    y0, y1 = a.get("y0", 132), a.get("y1", 312); lx = 52
    gap = (y1 - y0) / max(1, n - 1)
    shown = [i for i, it in enumerate(items) if t >= it.get("t", 0)]
    last = shown[-1] if shown else -1
    d.line([lx, y0, lx, y1], fill=(70, 74, 86), width=2)
    for i, it in enumerate(items):
        yy = y0 + i * gap; on = i in shown
        d.ellipse([lx - 4, yy - 4, lx + 4, yy + 4], fill=(236, 236, 226) if on else (70, 74, 86))
        if not on: continue
        p = eout((t - it.get("t", 0)) / 0.5)
        c = CREAM if i == last else (168, 168, 160)
        ui.ktext(d, (lx + 14 + int(8 * (1 - p)), yy - 12), str(it.get("year", "")), GOLD if i == last else (190, 176, 130), FB11)
        ui.ktext(d, (lx + 14 + int(8 * (1 - p)), yy + 1), it.get("text", ""), c, F11)
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "vtsky":    _k(vtsky, "하늘 옆모습: 바다 위 대공포→옛 프로펠러 비행기. mode=contact(못 맞히면 스쳐 지나감)|timed(정한 시간에 터짐, 남은 초 표시)|vt(전파 고리·되돌아온 전파·가까이서 폭발, smoke_t 비행기 연기)|ground(땅 위 공중 폭발+height_text). args: t0, t1, burst_t, miss, rings, echo_t, smoke_t, shell_text, plane_text, burst_text, dusk, top, foot"),
    "vtcut":    _k(vtcut, "포탄 신관 옆 단면(앞=오른쪽, 개략). tags[{part:antenna|osc|amp|trig|battery|det|fill,text,t,color,up}], hl, g_t+g_text(뒤로 미는 힘 화살표·떨림), spin_t+spin_text(회전), top, foot"),
    "vtsignal": _k(vtsignal, "위: 포탄-비행기 거리 줄어듦 / 아래: 되돌아온 신호 파형이 커져 문턱선(thr)을 넘는 순간(cross) 폭발. args: draw[t0,t1], thr, cross, th_text, wave_text, dist_text, burst_text, top, foot"),
    "graves":   _k(graves, "언덕 묘역(개략, 추모): 줄지은 작은 비석. args: light, people, bow_t(고개 숙임), flowers_t(흰 꽃), text+text_t, top, foot"),
    "halfmast": _k(halfmast, "국기 게양대(개략): low_t에 태극기를 깃면 세로 너비만큼 내림(조기), ghost(평소 자리 점선), bracket_t+text(너비 괄호), light, top, foot"),
    "memline":  _k(memline, "조용한 연표(추모 톤, 장식 없음): items[{year,text,t}] 위→아래, 최신 항목만 밝게. y0, y1, top, foot"),
}
