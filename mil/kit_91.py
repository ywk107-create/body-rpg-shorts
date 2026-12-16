"""91편 포 안정장치(stab·hen).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
모두 원리 설명용 개략 그림(실제 전차 모양·흔들림 크기·장치 위치와 다름). 글자는 270x480 프레임에 F11로 직접 찍음."""
import math, random
from PIL import ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, F11, FB11
from kit import clamp, ease, eout, col
from kit_43_44 import frame, arrow, rot
from kit_73_74 import label, sky

HULL, HULL_D, HULL_L = (92, 104, 70), (64, 74, 50), (128, 140, 98)
TRACK, WHEEL = (44, 46, 44), (84, 88, 82)
DIRT, DIRT_D, DIRT_L = (138, 112, 78), (104, 84, 58), (170, 144, 106)
GREEN = (120, 220, 130)

def keyval(keys, t, default=0.0):
    if not keys: return default
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1: return v0 + (v1 - v0) * ease((t - t0) / max(1e-6, t1 - t0))
    return keys[-1][1]

def dashed(d, x0, y0, x1, y1, c, step=5, w=1):
    L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / step))
    for i in range(0, n, 2):
        p0, p1 = i / n, min(1, (i + 1) / n)
        d.line([x0 + (x1 - x0) * p0, y0 + (y1 - y0) * p0, x0 + (x1 - x0) * p1, y0 + (y1 - y0) * p1], fill=c, width=w)

# ── 땅·차체 자세 ──
def ground_y(x, t, G, amp, speed):
    u = x + t * speed
    return G - amp * (math.sin(u * 0.045) * 0.75 + math.sin(u * 0.11 + 1.3) * 0.25)

def pose_at(t, a, cx, G, s):
    """(차체 중심 y, 차체 기울기° (+앞 들림))"""
    if a.get("pose") is not None:
        p = keyval(a["pose"], t, 0.0); return G - 20 * s, p
    amp, sp = a.get("amp", 11), a.get("speed", 70)
    yb = ground_y(cx - 40 * s, t, G, amp, sp); yf = ground_y(cx + 40 * s, t, G, amp, sp)
    return (yb + yf) / 2 - 20 * s, math.degrees(math.atan2(yb - yf, 80 * s))

def gun_rel(t, a, pitch):
    """포의 차체 기준 각도. 안정장치가 켜지면 차체 기울기를 지움(+aim°)"""
    st = a.get("stab_t")
    k = 0.0 if st is None else ease((t - st) / 0.5)
    return -pitch * k + a.get("aim", 0)

def draw_ground(d, t, a, G, s):
    if a.get("pose") is not None:
        d.rectangle([0, G, W, H], fill=DIRT); d.line([0, G, W, G], fill=DIRT_D, width=2)
        off = (t * a.get("speed", 0)) % 24
        for i in range(13): x = i * 24 - off; d.rectangle([x, G + 8, x + 6, G + 9], fill=DIRT_D)
        return
    amp, sp = a.get("amp", 11), a.get("speed", 70)
    pts = [(x, ground_y(x, t, G, amp, sp)) for x in range(-4, W + 6, 4)]
    d.polygon(pts + [(W + 6, H), (-4, H)], fill=DIRT)
    d.line(pts, fill=DIRT_D, width=2)
    rnd = random.Random(4); off = t * sp
    for i in range(26):
        x = (rnd.uniform(0, 400) - off) % 300 - 15; y = ground_y(x, t, G, amp, sp) + rnd.uniform(8, 40)
        if y < 343: d.rectangle([x, y, x + 2, y + 1], fill=DIRT_D)

def tank(d, cx, cy, pitch, grel, s=1.0, t=0.0, hl=None):
    """옆모습 전차(앞=오른쪽, 개략). 반환: 포 회전축, 포구, 포 각(라디안, 화면 기준), 차체 각"""
    an = -math.radians(pitch)
    P = lambda pts: rot([(x * s, y * s) for x, y in pts], cx, cy, an)
    d.polygon(P([(-50, 4), (48, 4), (52, 12), (46, 20), (-46, 20), (-52, 12)]), fill=TRACK, outline=INK)
    for i in range(7):
        (wx, wy), = P([(-36 + i * 12, 13)]); r = 5 * s
        d.ellipse([wx - r, wy - r, wx + r, wy + r], fill=WHEEL, outline=INK)
        sp = t * 6 + i
        d.line([wx, wy, wx + r * 0.7 * math.cos(sp), wy + r * 0.7 * math.sin(sp)], fill=INK)
    d.polygon(P([(-48, -6), (38, -6), (52, 2), (48, 6), (-50, 6), (-52, -2)]), fill=HULL, outline=INK)
    d.line(P([(-46, -5), (38, -5)]), fill=HULL_L)
    d.polygon(P([(-26, -6), (-22, -20), (10, -22), (22, -15), (24, -6)]), fill=HULL_D, outline=INK)
    d.line(P([(-20, -19), (9, -21)]), fill=HULL)
    (px, py), = P([(20, -14)])
    ga = an - math.radians(grel); L = 66 * s
    c, sn = math.cos(ga), math.sin(ga)
    mx, my = px + c * L, py + sn * L
    gw = max(3, int(4 * s))
    d.line([px - c * 8 * s, py - sn * 8 * s, mx, my], fill=INK, width=gw + 2)
    d.line([px - c * 8 * s, py - sn * 8 * s, mx, my], fill=HULL_D, width=gw)
    bx0, by0 = px + c * (L - 7 * s), py + sn * (L - 7 * s)
    d.line([bx0, by0, mx, my], fill=INK, width=gw + 3)
    d.ellipse([px - 4 * s, py - 4 * s, px + 4 * s, py + 4 * s], fill=HULL if hl != "pivot" else GOLD, outline=INK)
    return (px, py), (mx, my), ga, an

def aim_line(d, mx, my, ga, x_end, c):
    if abs(math.cos(ga)) < 1e-3: return None
    y_end = my + math.tan(ga) * (x_end - mx)
    dashed(d, mx + 2, my, x_end, y_end, c)
    return y_end

def target_board(d, x, y):
    d.line([x, y + 14, x, 345], fill=(70, 60, 44), width=3)
    for r, cc in ((16, CREAM), (11, (60, 60, 60)), (6, CREAM), (2, RED)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=cc, outline=INK)

def _dot_y(tt, a, cx, G, s, mxk=False):
    cy, p = pose_at(tt, a, cx, G, s)
    an = -math.radians(p); ga = an - math.radians(gun_rel(tt, a, p))
    (px, py), = rot([(20 * s, -14 * s)], cx, cy, an)
    mx, my = px + math.cos(ga) * 66 * s, py + math.sin(ga) * 66 * s
    return my + math.tan(ga) * (a.get("tx", 236) - mx)

def ride(t, a):
    """mode=ride: 울퉁불퉁 땅을 달리는 전차 + 포 방향 점선이 표적판에 찍히는 점(꼬리 포함)."""
    im = sky(t, drift=False); d = ImageDraw.Draw(im)
    ui.mountains(d, 214, (150, 166, 170), 5, 22)
    G = a.get("ground", 290); s = a.get("scale", 1.25); cx = a.get("cx", 86)
    draw_ground(d, t, a, G, s)
    cy, p = pose_at(t, a, cx, G, s)
    tx = a.get("tx", 236); ty = a.get("ty", G - 44 * s)
    target_board(d, tx, ty)
    (px, py), (mx, my), ga, an = tank(d, cx, cy, p, gun_rel(t, a, p), s, t)
    stab = a.get("stab_t") is not None and t >= a["stab_t"]
    cl = GREEN if stab else RED
    ye = aim_line(d, mx, my, ga, tx, cl)
    # 표적판에 찍히는 점의 꼬리(최근 0.8초)
    pts = []
    for k in range(16):
        tt = t - k * 0.05
        if tt < 0: break
        yy = _dot_y(tt, a, cx, G, s)
        pts.append((tx, clamp(yy, 100, 340)))
    for i, (x, y) in enumerate(reversed(pts)):
        r = 1 + i * 0.15
        d.ellipse([x - r, y - r, x + r, y + r], fill=cl)
    if ye is not None:
        y = clamp(ye, 100, 340); d.ellipse([tx - 3, y - 3, tx + 3, y + 3], fill=cl, outline=INK)
    if a.get("chip") and t >= a.get("chip_t", 0):
        lab = a["chip"] if not isinstance(a["chip"], list) else a["chip"][1 if stab else 0]
        label(d, W / 2, a.get("chip_y", 122), lab, col(a.get("chip_color"), cl))
    for g in a.get("tags", []):
        if g.get("t", 0) <= t < g.get("until", 99): label(d, g["at"][0], g["at"][1], g["text"], col(g.get("color"), CREAM))
    frame(d, a)
    return im

def close(t, a):
    """mode=gyro|drive: 크게 본 전차 포탑. gyro=포 아래 센서 상자 강조+기울기 숫자+흔들림 그래프, drive=회전축 구동장치 강조+반대 방향 화살표."""
    mode = a.get("mode")
    im = sky(t, drift=False); d = ImageDraw.Draw(im)
    s = a.get("scale", 1.7); G = a.get("ground", 318); cx = a.get("cx", 104)
    draw_ground(d, t, a, G, s)
    cy, p = pose_at(t, a, cx, G, s)
    (px, py), (mx, my), ga, an = tank(d, cx, cy, p, gun_rel(t, a, p), s, t, hl="pivot" if mode == "drive" else None)
    lt = a.get("label_t", 0.3)
    if mode == "gyro":
        (sx, sy), = rot([(6 * s, -16 * s)], cx, cy, an)
        on = int(t * 4) % 2 == 0
        d.rectangle([sx - 7, sy - 5, sx + 7, sy + 5], fill=GOLD if on else (200, 170, 60), outline=INK)
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], outline=INK)
        if t >= lt:
            label(d, 66, 136, a.get("sensor_text", "자이로 센서"), GOLD)
            d.line([66, 149, sx, sy - 6], fill=GOLD)
            v = round(p); sign = "+" if v > 0 else ("-" if v < 0 else "")
            label(d, 204, 136, a.get("read_text", "차체 {v}°").replace("{v}", f"{sign}{abs(v)}"), CYAN)
            # 흔들림 그래프(최근 2초)
            gx0, gy0, gw, gh = 150, 156, 104, 34
            d.rectangle([gx0, gy0, gx0 + gw, gy0 + gh], fill=(16, 18, 24), outline=CYAN)
            d.line([gx0, gy0 + gh / 2, gx0 + gw, gy0 + gh / 2], fill=(50, 60, 70))
            pts = []
            for k in range(0, gw + 1, 2):
                tt = t - (gw - k) / gw * 2.0
                if tt < 0: continue
                _, pp = pose_at(tt, a, cx, G, s)
                pts.append((gx0 + k, gy0 + gh / 2 - clamp(pp / 12, -1, 1) * (gh / 2 - 2)))
            if len(pts) > 1: d.line(pts, fill=CYAN, width=1)
    elif mode == "drive":
        if t >= lt:
            label(d, a.get("drive_at", [60, 128])[0], a.get("drive_at", [60, 128])[1], a.get("drive_text", "구동장치"), GOLD)
            d.line([a.get("drive_at", [60, 128])[0], a.get("drive_at", [60, 128])[1] + 13, px, py - 5 * s], fill=GOLD)
            # 차체가 움직이는 방향(시안) vs 포를 돌리는 방향(금색)
            _, p0 = pose_at(max(0, t - 1.6), a, cx, G, s); _, p2 = pose_at(t + 0.08, a, cx, G, s)
            if abs(p2 - p0) > 1.5:
                up = p2 > p0
                (nx, ny), = rot([(48 * s, -8 * s)], cx, cy, an)
                arrow(d, nx + 6, ny + (8 if up else -8), nx + 6, ny + (-10 if up else 10), CYAN, 2, 5)
                bx, by = px + math.cos(ga) * 40 * s, py + math.sin(ga) * 40 * s
                arrow(d, bx, by + (-10 if up else 10), bx, by + (12 if up else -12), GOLD, 3, 6)
                ht = a.get("hull_text"); gt = a.get("gun_text")
                if ht: label(d, 214, 296, (ht[0] if up else ht[1]), CYAN)
                if gt: label(d, 212, 134, (gt[0] if up else gt[1]), GOLD)
    for g in a.get("tags", []):
        if g.get("t", 0) <= t < g.get("until", 99): label(d, g["at"][0], g["at"][1], g["text"], col(g.get("color"), CREAM))
    frame(d, a)
    return im

def loop(t, a):
    """mode=loop: 달리는 전차(안정) + 아래 3단계 칸(잰다→계산→반대로 돌린다)이 빠르게 돌며 켜짐."""
    a2 = dict(a); a2.setdefault("ground", 246); a2.setdefault("ty", 204); a2.setdefault("stab_t", 0)
    a2.pop("foot", None)
    im = ride(t, a2); d = ImageDraw.Draw(im)
    steps = a.get("steps", ["① 잰다", "② 계산", "③ 반대로"])
    per = a.get("period", 0.6); k = int(max(0, t - a.get("t0", 0.5)) / (per / len(steps)))
    y = 300; ws = [F11.getlength(s) + 14 for s in steps]; gap = 14
    x = (W - sum(ws) - gap * (len(ws) - 1)) / 2
    d.rectangle([0, 286, W, 345], fill=(22, 24, 30))
    xs = []
    for i, s in enumerate(steps):
        lit = t >= a.get("t0", 0.5) and k % len(steps) == i
        c = GOLD if lit else (96, 100, 110)
        d.rectangle([x, y - 4, x + ws[i], y + 14], fill=(40, 34, 18) if lit else (30, 32, 40), outline=c)
        ui.ktext(d, (x + 7, y - 1), s, c, F11)
        xs.append((x, x + ws[i])); x += ws[i] + gap
    for i in range(len(xs) - 1): arrow(d, xs[i][1] + 2, y + 5, xs[i + 1][0] - 2, y + 5, CREAM, 1, 3)
    d.line([xs[-1][1] - 6, y + 15, xs[-1][1] - 6, y + 24, xs[0][0] + 6, y + 24], fill=CREAM)
    arrow(d, xs[0][0] + 6, y + 24, xs[0][0] + 6, y + 16, CREAM, 1, 3)
    if a.get("loop_text"):
        ui.ktext(d, (W / 2 - F11.getlength(a["loop_text"]) / 2, y + 27), a["loop_text"], CYAN, F11)
    return im

def top(t, a):
    """mode=top: 위에서 본 전차가 좌우로 꺾으며 달림. stab_t 전엔 포가 차체를 따라 돌고, 뒤엔 포탑이 반대로 돌아 표적을 계속 겨눔."""
    im = ui.grad((150, 128, 92), (128, 108, 76)); d = ImageDraw.Draw(im)
    off = t * a.get("speed", 40)
    rnd = random.Random(9)
    for i in range(40):
        x = (rnd.uniform(0, 320) - off) % 300 - 15; y = rnd.uniform(110, 340)
        d.rectangle([x, y, x + 3, y + 2], fill=(112, 94, 66))
    for i in range(16):  # 바퀴 자국
        x = (i * 22 - off) % 330 - 30
        for yy in (196, 248): d.rectangle([x, yy, x + 10, yy + 2], fill=(104, 86, 60))
    cx, cy = a.get("cx", 100), 222
    yaw = math.radians(a.get("yaw", 16)) * math.sin(t * a.get("yaw_speed", 1.9))
    tx, ty = a.get("tx", 238), cy
    target_board(d, tx, ty)
    P = lambda pts: rot(pts, cx, cy, yaw)
    d.polygon(P([(-46, -24), (44, -24), (50, -18), (50, 18), (44, 24), (-46, 24)]), fill=TRACK, outline=INK)
    d.polygon(P([(-44, -17), (44, -17), (50, -10), (50, 10), (44, 17), (-44, 17)]), fill=HULL, outline=INK)
    d.line(P([(-40, -15), (42, -15)]), fill=HULL_L)
    st = a.get("stab_t"); k = 0.0 if st is None else ease((t - st) / 0.5)
    ga = yaw * (1 - k)
    (tcx, tcy), = P([(-4, 0)])
    T = lambda pts: rot(pts, tcx, tcy, ga)
    d.line(T([(14, 0), (82, 0)]), fill=INK, width=6); d.line(T([(14, 0), (82, 0)]), fill=HULL_D, width=4)
    d.ellipse([tcx - 20, tcy - 20, tcx + 20, tcy + 20], fill=HULL_D, outline=INK)
    d.ellipse([tcx - 7, tcy - 9, tcx + 3, tcy - 1], fill=HULL, outline=INK)
    (mx, my), = T([(82, 0)])
    stab = st is not None and t >= st
    cl = GREEN if stab else RED
    ye = aim_line(d, mx, my, ga, tx, cl)
    if ye is not None: y = clamp(ye, 100, 340); d.ellipse([tx - 3, y - 3, tx + 3, y + 3], fill=cl, outline=INK)
    if a.get("arc") and stab:  # 포탑이 도는 방향 표시
        r = 30; s0 = math.degrees(yaw)
        d.arc([tcx - r, tcy - r, tcx + r, tcy + r], -40, 40, fill=GOLD, width=2)
    if a.get("chip") and t >= a.get("chip_t", 0):
        lab = a["chip"] if not isinstance(a["chip"], list) else a["chip"][1 if stab else 0]
        label(d, W / 2, a.get("chip_y", 122), lab, cl)
    for g in a.get("tags", []):
        if g.get("t", 0) <= t < g.get("until", 99): label(d, g["at"][0], g["at"][1], g["text"], col(g.get("color"), CREAM))
    frame(d, a)
    return im

def stab(t, a):
    m = a.get("mode", "ride")
    if m in ("gyro", "drive"): return close(t, a)
    if m == "loop": return loop(t, a)
    if m == "top": return top(t, a)
    return ride(t, a)

# ── 닭 머리 ──
def hen(t, a):
    """닭 옆모습(개략, 앞=오른쪽): 몸통이 위아래·앞뒤로 흔들리고 기울어도 머리는 제자리. args: move(흔들림 크기 0~1, 기본 1), box_t(머리 둘레 점선 상자+box_text), gaze(눈앞 점선), tags, top, foot"""
    im = sky(t, drift=False); d = ImageDraw.Draw(im)
    ui.mountains(d, 250, (130, 160, 110), 3, 18)
    d.rectangle([0, 300, W, H], fill=(108, 150, 84)); d.line([0, 300, W, 300], fill=(84, 120, 64), width=2)
    rnd = random.Random(3)
    for i in range(30):
        x = rnd.uniform(0, W); y = rnd.uniform(304, 342); d.line([x, y, x + 1, y - 3], fill=(84, 120, 64))
    m = a.get("move", 1.0)
    hx, hy = a.get("head", [166, 186])
    bx = 108 + m * (12 * math.sin(t * 1.4 + 0.6)); by = 240 + m * (14 * math.sin(t * 2.1))
    tilt = m * math.radians(12) * math.sin(t * 1.7 + 1.0)
    B = lambda pts: rot(pts, bx, by, tilt)
    # 다리(발은 땅에 고정, 무릎이 굽힘)
    for fx, ph in ((104, 0), (124, 1.5)):
        (hipx, hipy), = B([(fx - 112, 20)]); footy = 298
        kx = (hipx + fx) / 2 - 6; ky = (hipy + footy) / 2
        d.line([hipx, hipy, kx, ky, fx, footy], fill=(220, 170, 60), width=3)
        d.line([fx - 6, footy, fx + 8, footy], fill=(220, 170, 60), width=2)
    # 꼬리
    d.polygon(B([(-36, -6), (-56, -34), (-48, -2), (-58, -18), (-34, 8)]), fill=(150, 80, 50), outline=INK)
    # 몸통
    pts = [(math.cos(u) * 40, math.sin(u) * 26) for u in [i * math.pi / 14 for i in range(28)]]
    d.polygon(B(pts), fill=(196, 120, 70), outline=INK)
    wing = [(math.cos(u) * 24 - 6, math.sin(u) * 12 + 2) for u in [i * math.pi / 10 for i in range(20)]]
    d.polygon(B(wing), fill=(160, 90, 54), outline=INK)
    # 목(몸통 앞 위 → 머리)
    (nx, ny), = B([(30, -14)])
    d.line([nx, ny, hx - 4, hy + 6], fill=INK, width=14); d.line([nx, ny, hx - 4, hy + 6], fill=(206, 132, 78), width=11)
    # 머리
    d.polygon([(hx + 9, hy - 2), (hx + 20, hy + 1), (hx + 9, hy + 5)], fill=(240, 190, 60), outline=INK)
    d.ellipse([hx - 11, hy - 11, hx + 11, hy + 11], fill=(214, 140, 84), outline=INK)
    for i, (cx2, r) in enumerate(((-6, 4), (-1, 5), (4, 4))):
        d.ellipse([hx + cx2 - r, hy - 13 - r, hx + cx2 + r, hy - 13 + r], fill=(206, 50, 46), outline=INK)
    d.ellipse([hx + 4, hy + 6, hx + 12, hy + 16], fill=(206, 50, 46), outline=INK)
    d.ellipse([hx + 2, hy - 5, hx + 7, hy], fill=INK); d.point([hx + 5, hy - 4], fill=CREAM)
    if a.get("gaze"):
        dashed(d, hx + 8, hy - 2, W - 8, hy - 2, CREAM)
    bt = a.get("box_t")
    if bt is not None and t >= bt:
        dashed(d, hx - 18, hy - 22, hx + 24, hy - 22, GOLD); dashed(d, hx - 18, hy + 20, hx + 24, hy + 20, GOLD)
        dashed(d, hx - 18, hy - 22, hx - 18, hy + 20, GOLD); dashed(d, hx + 24, hy - 22, hx + 24, hy + 20, GOLD)
        if a.get("box_text"): label(d, hx + 3, hy - 40, a["box_text"], GOLD)
    for g in a.get("tags", []):
        if g.get("t", 0) <= t < g.get("until", 99): label(d, g["at"][0], g["at"][1], g["text"], col(g.get("color"), CREAM))
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "stab": _k(stab, "포 안정장치(개략, 앞=오른쪽). mode=ride(울퉁불퉁 땅을 달리며 포 방향 점선이 표적판에 찍힘, 꼬리점)|gyro(크게: 센서 상자+기울기 숫자+흔들림 그래프, sensor_text, read_text '{v}')|drive(크게: 회전축 구동장치+차체 시안 화살표 vs 포 금색 화살표, drive_text, drive_at, hull_text[들림,내려감], gun_text[내림,올림])|loop(달리는 전차+아래 ①②③ 칸이 돌며 켜짐: steps, period, t0, loop_text)|top(위에서 본 전차가 좌우로 꺾임, 포탑이 반대로 돌아 표적 유지). args: stab_t(이 시각부터 안정, 없으면 포가 차체에 고정), pose[[t,기울기°]](주면 평지+그 자세), amp, speed, aim°, chip(문자열 또는 [꺼짐,켜짐]), chip_t, chip_y, tags[{text,at,t,until,color}], top, foot"),
    "hen":  _k(hen, "닭 옆모습(개략): 몸통이 흔들리고 기울어도 머리는 제자리. args: move(0~1), box_t+box_text(머리 둘레 점선 상자), gaze(눈앞 점선), tags[{text,at,t,until,color}], top, foot"),
}
