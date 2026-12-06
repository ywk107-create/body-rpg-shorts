"""39편(천무 다연장로켓)·40편(조종사와 G-포스) 그림. 개념도(실제 비율·제원 아님). 라벨은 args → 재사용 가능.
f(t, a) → 270x480 RGB"""
import math
import numpy as np
from PIL import Image, ImageDraw
import ui, episodes as EP
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD, F11, FB11, FB22
from kit import clamp, ease, eout, col
import kit_arms

GRAY = (110, 116, 120); OLIVE = (96, 108, 62); OLIVE_D = (64, 74, 40); STEEL = (70, 76, 70)
SKY0, SKY1 = (70, 112, 168), (176, 200, 210)

def chip_c(d, x, y, s, c):
    if not s: return
    w = FB11.getlength(s) + 12; ui.chip(d, (clamp(x - w / 2, 4, W - w - 4), y), s, c)

def top(d, s, y=104):
    if s: ui.ktext(d, ((W - FB11.getlength(s)) / 2, y), s, CREAM, FB11)

def foot(d, s):
    if s: ui.ktext(d, (W - 8 - F11.getlength(s), 336), s, (150, 156, 160), F11)

def keyval(keys, t, default=0.0):
    """[[t, v], ...] → 부드럽게 보간한 값"""
    if not keys: return default
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1: return v0 + (v1 - v0) * ease((t - t0) / max(1e-6, t1 - t0))
    return keys[-1][1]

def field_bg():
    im = ui.grad((54, 70, 96), (150, 160, 150)); d = ImageDraw.Draw(im)
    ui.mountains(d, 250, (90, 100, 92), 5, 26); d.rectangle([0, 286, W, H], fill=(58, 64, 44))
    d.line([0, 286, W, 286], fill=(90, 98, 66), width=2)
    return im

# ================= 39편: 천무 =================
def mlrs(t, a):
    """3D 천무 샷(arms와 같은 args) + 로켓 꼬리 불꽃·연기(anchors의 tailN·ignN)."""
    im = kit_arms.arms(t, a)
    sh = kit_arms.shot(a["shot"]); st = a.get("t0", 0) + t * a.get("speed", 1.0)
    if "hold" in a: st = min(st, a["hold"])
    _, an = sh.at(max(0, st))
    dx, dy = a.get("dx", 0), a.get("dy", -60)
    d = ImageDraw.Draw(im)
    for n in range(6):
        if not an.get(f"ign{n}") or f"tail{n}" not in an: continue
        x, y = an[f"tail{n}"][0] + dx, an[f"tail{n}"][1] + dy
        if not (-20 < x < W + 20 and -20 < y < H): continue
        ui.smoke(d, (x + 6, y + 4), (t * 1.7 + n * 0.3) % 1.4, n + 3, 7, (190, 182, 160), up=-0.2)
        r = 5 + 2 * math.sin(t * 40 + n)
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(255, 210, 120)); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(255, 250, 220))
    return im

TUBES = {"k131": (5, 4, 6), "g239": (3, 2, 11), "m600": (1, 1, 30)}  # 가로, 세로, 구멍 반지름(그림용)

def pod_face(d, cx, cy, kind, prog, c=OLIVE, lit=GOLD):
    """뒤에서 본 포드 한 개. prog 0~1: 구멍이 차례로 채워짐"""
    s = 42; d.rectangle([cx - s, cy - s, cx + s, cy + s], fill=c, outline=INK, width=2)
    d.rectangle([cx - s + 4, cy - s + 4, cx + s - 4, cy + s - 4], outline=OLIVE_D)
    nx, ny, r = TUBES.get(kind, TUBES["g239"]); n = nx * ny; k = 0
    for j in range(ny):
        for i in range(nx):
            x = cx - s + (i + 0.5) * (2 * s / nx); y = cy - s + (j + 0.5) * (2 * s / ny)
            k += 1; on = prog * n >= k - 0.01
            d.ellipse([x - r, y - r, x + r, y + r], fill=(26, 30, 22), outline=INK)
            if on:
                rr = max(2, r * 0.55); d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=lit)
    return n

def pods(t, a):
    """뒤에서 본 발사대의 포드 2개. args: left/right{kind:k131|g239|m600, label, t(채우기 시작)}, fill(초, 채우는 시간),
    total{text, t, color}, top, foot"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im); top(d, a.get("top"))
    fill = a.get("fill", 1.0)
    for side, cx in (("left", 74), ("right", 196)):
        p = a.get(side) or {}
        pr = clamp((t - p.get("t", 0.3)) / fill)
        pod_face(d, cx, 196, p.get("kind", "g239"), pr)
        if p.get("label"): chip_c(d, cx, 252, p["label"], col(p.get("color", "cream")))
    d.rectangle([20, 280, 250, 292], fill=STEEL, outline=INK)  # 받침
    tot = a.get("total")
    if tot and t >= tot.get("t", 1.6): chip_c(d, 135, 304, tot["text"], col(tot.get("color", "gold")))
    foot(d, a.get("foot"))
    return im

def truck(d, x, y, c=OLIVE, wheels=4, cab_left=True, length=150, spin=0.0):
    """옆에서 본 8x8 트럭(단순화). (x,y)=차체 왼쪽 아래. 반환: 적재함 [x0, x1, 바닥 y]"""
    L = length
    d.rectangle([x, y - 12, x + L, y], fill=OLIVE_D, outline=INK)  # 차대
    if cab_left:
        d.polygon([(x, y - 12), (x, y - 40), (x + 8, y - 46), (x + 34, y - 46), (x + 34, y - 12)], fill=c, outline=INK)
        d.rectangle([x + 6, y - 40, x + 24, y - 30], fill=(60, 90, 110), outline=INK); bed = (x + 36, x + L)
    else:
        d.polygon([(x + L, y - 12), (x + L, y - 40), (x + L - 8, y - 46), (x + L - 34, y - 46), (x + L - 34, y - 12)], fill=c, outline=INK)
        d.rectangle([x + L - 24, y - 40, x + L - 6, y - 30], fill=(60, 90, 110), outline=INK); bed = (x, x + L - 36)
    for i in range(wheels):
        wx = x + 18 + i * (L - 36) / max(1, wheels - 1); r = 9
        d.ellipse([wx - r, y - 4 - r + 6, wx + r, y - 4 + r + 6], fill=(30, 32, 28), outline=INK)
        ang = spin + i; d.line([wx, y + 2, wx + 6 * math.cos(ang), y + 2 + 6 * math.sin(ang)], fill=(90, 90, 84))
    return bed[0], bed[1], y - 12

def pod_side(d, x0, x1, ybot, h=26, c=OLIVE, txt=None, lit=False):
    d.rectangle([x0, ybot - h, x1, ybot], fill=c, outline=INK, width=2)
    for k in range(1, 3):
        xx = x0 + (x1 - x0) * k / 3; d.line([xx, ybot - h + 2, xx, ybot - 2], fill=OLIVE_D)
    d.rectangle([x0 - 3, ybot - h + 4, x0, ybot - 4], fill=(30, 34, 26))
    if lit: d.rectangle([x0 + 2, ybot - h + 2, x1 - 2, ybot - 2], outline=GOLD)

def podswap(t, a):
    """옆에서 본 발사대(왼쪽)와 탄약운반차(오른쪽). 크레인으로 빈 포드를 빼고 새 포드를 넣음.
    args: t0, t1(교체 전체 시간), old_text, new_text, crane_text, launcher_text, carrier_text, top, foot"""
    im = field_bg(); d = ImageDraw.Draw(im); top(d, a.get("top"), 100)
    GY = 300
    b0, b1, by = truck(d, 4, GY - 6, length=140, cab_left=True)
    c0, c1, cy = truck(d, 150, GY - 6, length=116, cab_left=False, c=(104, 112, 70))
    ui.ktext(d, (14, GY + 10), a.get("launcher_text", "발사대"), CREAM, FB11)
    ui.ktext(d, (176, GY + 10), a.get("carrier_text", "탄약운반차"), CREAM, FB11)
    t0, t1 = a.get("t0", 0.4), a.get("t1", 4.6); p = clamp((t - t0) / max(1e-6, t1 - t0))
    # 크레인 기둥(발사대 위, 운전석 뒤)
    mx = b0 + 4; d.rectangle([mx - 3, by - 70, mx + 3, by], fill=(200, 170, 60), outline=INK)
    hx_l, hx_r = (b0 + b1) / 2 + 6, (c0 + c1) / 2 - 6
    podw = 46
    # 운반차 위 포드 더미(새 것)
    def path(q, from_l):  # 0~1 → 포드 중심 (x, y바닥)
        up, top_y = 0.3, cy - 54
        if from_l:
            if q < up: return hx_l, by - (by - top_y) * ease(q / up)
            if q < 1 - up: return hx_l + (hx_r - hx_l) * ease((q - up) / (1 - 2 * up)), top_y
            return hx_r, top_y + (cy - top_y) * ease((q - 1 + up) / up)
        x, y = path(1 - q, True); return x, (y if q < 1 - up else top_y + (by - top_y) * ease((q - 1 + up) / up))
    if p < 0.5:
        ox, oy = path(p * 2, True); nx, ny = hx_r, cy
        pod_side(d, nx - podw / 2, nx + podw / 2, ny, c=(120, 132, 76), lit=True)
        pod_side(d, ox - podw / 2, ox + podw / 2, oy, c=(84, 90, 64))
        hook = (ox, oy - 26)
        if a.get("old_text") and p > 0.05: chip_c(d, ox, oy - 46, a["old_text"], CREAM)
    else:
        q = (p - 0.5) * 2
        pod_side(d, hx_r - podw / 2 + 2, hx_r + podw / 2 + 2, cy, c=(84, 90, 64))
        if q < 0.3: nx, ny = hx_r, cy - (cy - (cy - 54)) * ease(q / 0.3)
        elif q < 0.7: nx, ny = hx_r + (hx_l - hx_r) * ease((q - 0.3) / 0.4), cy - 54
        else: nx, ny = hx_l, (cy - 54) + (by - (cy - 54)) * ease((q - 0.7) / 0.3)
        pod_side(d, nx - podw / 2, nx + podw / 2, ny, c=(120, 132, 76), lit=True)
        hook = (nx, ny - 26)
        if a.get("new_text"): chip_c(d, nx, ny - 46, a["new_text"], GOLD)
    if t >= t0 and p < 1:
        d.line([mx, by - 70, hook[0], by - 70], fill=(200, 170, 60), width=3)
        d.line([hook[0], by - 70, hook[0], hook[1]], fill=(40, 40, 36), width=1)
    else:
        d.line([mx, by - 70, mx + 30, by - 70], fill=(200, 170, 60), width=3)
    if a.get("crane_text") and t >= t0: chip_c(d, mx + 30, 132, a["crane_text"], CYAN)
    foot(d, a.get("foot"))
    return im

def scoot(t, a):
    """옆에서 본 발사대: 쏜 자리 연기 → 다른 곳으로 이동. args: go_t, speed(px/초), spot_text, move_text, top, foot"""
    im = field_bg(); d = ImageDraw.Draw(im); top(d, a.get("top"), 100)
    GY = 300; go = a.get("go_t", 0.8); sp = a.get("speed", 70)
    x = 66 - max(0, t - go) ** 1.4 * sp * 0.6
    # 쏜 자리 연기
    ui.smoke(d, (150, GY - 30), 0.6 + t * 0.5, 4, 10, (180, 174, 156), up=-0.5)
    if a.get("spot_text"): chip_c(d, 200, 150, a["spot_text"], CREAM)
    if t > go:
        for i in range(5): ui.smoke(d, (x + 150 + i * 6, GY - 4), (t * 2 + i * 0.3) % 1.0, 20 + i, 3, (140, 124, 92), up=-0.2)
    b0, b1, by = truck(d, x, GY - 6, length=140, spin=-max(0, t - go) * 9)
    pod_side(d, b0 + 6, b1 - 6, by)
    if a.get("move_text") and t > go: chip_c(d, 80, 140, a["move_text"], GOLD)
    foot(d, a.get("foot"))
    return im

def sat(d, x, y):
    d.rectangle([x - 4, y - 4, x + 4, y + 4], fill=(200, 200, 190), outline=INK)
    d.rectangle([x - 16, y - 2, x - 6, y + 2], fill=(60, 90, 160), outline=INK); d.rectangle([x + 6, y - 2, x + 16, y + 2], fill=(60, 90, 160), outline=INK)

def gps(t, a):
    """옆에서 본 유도 로켓 비행: 위성 신호로 경로 보정. args: t0, t1(비행), drift(관성만일 때 빗나간 경로 표시),
    gps_text, ins_text, target_text, sats(true), top, foot"""
    im = ui.grad((20, 28, 52), (70, 90, 120)); d = ImageDraw.Draw(im); top(d, a.get("top"), 100)
    GY = 300; d.rectangle([0, GY, W, H], fill=(46, 52, 38)); d.line([0, GY, W, GY], fill=(80, 90, 64), width=2)
    x0, x1, peak = 26, 236, 150
    def arc(p, off=0.0):
        x = x0 + (x1 - x0) * p; y = GY - 8 - 4 * (GY - 8 - peak) * p * (1 - p) + off * p * p * 0
        return x + off * p ** 3, y
    d.rectangle([x1 - 8, GY - 12, x1 + 8, GY], fill=(120, 110, 90), outline=INK)
    if a.get("target_text"): chip_c(d, x1 - 10, GY + 8, a["target_text"], RED)
    t0, t1 = a.get("t0", 0.4), a.get("t1", 3.4); p = clamp((t - t0) / (t1 - t0))
    if a.get("drift"):
        pts = [arc(q, 40) for q in np.linspace(0, 1, 40)]
        for i in range(0, len(pts) - 1, 2): d.line([pts[i], pts[i + 1]], fill=(150, 150, 150))
        if a.get("ins_text"): chip_c(d, 214, 230, a["ins_text"], CREAM)
    pts = [arc(q) for q in np.linspace(0, p, max(2, int(40 * p)))]
    if p > 0: d.line(pts, fill=GOLD, width=2)
    rx, ry = arc(p)
    if 0 < p < 1:
        d.ellipse([rx - 3, ry - 3, rx + 3, ry + 3], fill=CREAM, outline=INK)
    if a.get("sats", True):
        for i, (sx, sy) in enumerate(((60, 128), (150, 116), (236, 132))):
            sat(d, sx, sy)
            if 0 < p < 1 and int(t * 5 + i) % 3 != 0:
                for k in range(0, 10, 2):
                    q0, q1 = k / 10, (k + 1) / 10
                    d.line([(sx + (rx - sx) * q0, sy + (ry - sy) * q0), (sx + (rx - sx) * q1, sy + (ry - sy) * q1)], fill=HUD)
        if a.get("gps_text"): chip_c(d, 150, 140, a["gps_text"], HUD)
    if p >= 1: im = ui.flash(im, (x1, GY - 10), 14, t - t1)
    foot(d, a.get("foot"))
    return im

# ================= 40편: G-포스 =================
def jet_pts(cx, cy, ang, s=1.0):
    pts = [(-26, 0), (-14, -4), (18, -4), (26, -14), (30, -14), (28, -2), (30, 3), (-14, 4)]
    k, n = math.cos(ang), math.sin(ang)
    return [(cx + (x * k - y * n) * s, cy + (x * n + y * k) * s) for x, y in pts]

def gturn(t, a):
    """하늘에서 전투기가 급하게 기수를 올리며 도는 모습 + G 수치. args: g_keys[[t,g]], arrow_text, top, foot, time=day|dusk"""
    im = ui.grad((60, 100, 160), (190, 206, 214)) if a.get("time", "day") == "day" else ui.grad((40, 40, 80), (220, 140, 100))
    d = ImageDraw.Draw(im); top(d, a.get("top"), 100)
    for i in range(6):
        cx = (i * 71 + t * 30) % (W + 60) - 30; cy = 150 + (i * 53) % 150
        d.ellipse([cx - 18, cy - 6, cx + 18, cy + 6], fill=(230, 234, 236))
    cx, cy, R = 135, 230, 70; ang = -math.pi / 2 + t * 1.2  # 원 궤도(시계 반대)
    trail = [(cx + R * math.cos(ang - k * 0.08), cy + R * math.sin(ang - k * 0.08)) for k in range(18)]
    for i in range(len(trail) - 1): d.line([trail[i], trail[i + 1]], fill=(250, 250, 250), width=2)
    px, py = cx + R * math.cos(ang), cy + R * math.sin(ang)
    heading = ang + math.pi / 2  # 진행 방향
    d.polygon(jet_pts(px, py, heading + math.pi, 0.9), fill=(150, 156, 162), outline=INK)
    g = keyval(a.get("g_keys"), t, 1.0)
    ui.ktext(d, (14, 120), f"{g:.1f}G", GOLD if g < 6 else RED, FB22)
    # 몸에 걸리는 힘 방향(원 바깥쪽 = 머리→발)
    ox, oy = math.cos(ang), math.sin(ang)
    d.line([px + ox * 12, py + oy * 12, px + ox * 30, py + oy * 30], fill=RED, width=3)
    d.polygon([(px + ox * 36, py + oy * 36), (px + ox * 28 - oy * 5, py + oy * 28 + ox * 5), (px + ox * 28 + oy * 5, py + oy * 28 - ox * 5)], fill=RED)
    if a.get("arrow_text"): chip_c(d, 135, 316, a["arrow_text"], RED)
    foot(d, a.get("foot"))
    return im

def gbody(t, a):
    """옆에서 본 앉은 조종사 + 혈관(피 쏠림). args: g_keys[[t,g]], show_g(true), suit_t(G슈트 부풀기), strain_t(하체·복부 힘주기),
    breath(말풍선 글), heart(true=심장 박동), labels{head, legs, heart}, chip, chip_t, top, foot"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im); top(d, a.get("top"), 100)
    g = keyval(a.get("g_keys"), t, 1.0); k = clamp((g - 1) / 8)  # 0(1G) ~ 1(9G)
    # 좌석
    d.rectangle([176, 150, 190, 286], fill=(60, 64, 60), outline=INK); d.rectangle([110, 272, 190, 286], fill=(60, 64, 60), outline=INK)
    # 몸(비행복)
    suit = (98, 110, 70)
    d.ellipse([146, 132, 178, 164], fill=(220, 184, 150), outline=INK)  # 머리(왼쪽 봄)
    d.rectangle([150, 128, 178, 142], fill=(80, 84, 80), outline=INK)   # 헬멧
    d.polygon([(154, 164), (176, 164), (180, 270), (150, 270)], fill=suit, outline=INK)  # 몸통
    d.polygon([(150, 250), (180, 252), (180, 272), (96, 272), (96, 252)], fill=suit, outline=INK)  # 허벅지
    d.polygon([(96, 252), (112, 252), (108, 326), (92, 326)], fill=suit, outline=INK)  # 정강이
    d.rectangle([80, 322, 110, 332], fill=(40, 40, 36), outline=INK)  # 발
    # G슈트 공기주머니
    st = a.get("suit_t")
    if st is not None:
        inf = clamp((t - st) / 0.6); c = (90, 170, 200) if inf > 0 else (70, 110, 120)
        e = 2 * inf
        for box in ([152 - e, 214 - e, 178 + e, 244 + e], [104, 254 - e, 150, 270 + e], [93 - e, 274, 111 + e, 316]):
            d.rounded_rectangle(box, 4, fill=c, outline=INK)
        if inf > 0.3:
            for (x, y, dx) in ((150, 228, 1), (180, 228, -1), (100, 296, 1), (114, 296, -1)):
                d.line([x - dx * 8, y, x - dx * 2, y], fill=CYAN, width=2)
    # 힘주기(근육 강조)
    stn = a.get("strain_t")
    if stn is not None and t >= stn:
        pulse = 0.5 + 0.5 * math.sin((t - stn) * 6)
        cc = tuple(int(GOLD[i] * pulse + suit[i] * (1 - pulse)) for i in range(3))
        d.polygon([(150, 252), (180, 254), (180, 270), (98, 270), (98, 254)], outline=cc, width=2)
        d.polygon([(98, 254), (110, 254), (106, 322), (94, 322)], outline=cc, width=2)
        d.rectangle([154, 216, 178, 248], outline=cc, width=2)
    if a.get("breath") and stn is not None and t >= stn:
        bx, by = 92, 140; w = FB11.getlength(a["breath"]) + 12
        d.rounded_rectangle([bx - w / 2, by - 10, bx + w / 2, by + 8], 5, fill=CREAM, outline=INK)
        d.polygon([(bx + 10, by + 8), (bx + 22, by + 8), (146, 150)], fill=CREAM, outline=INK)
        ui.ktext(d, (bx - w / 2 + 6, by - 7), a["breath"], INK, FB11, shadow=None)
    # 혈관: 심장 → 머리 / 다리
    hx, hy = 164, 196
    up_w = max(1, int(round(4 * (1 - k)))); low_w = 3 + int(round(4 * k))
    d.line([hx, hy, 162, 150], fill=(200, 50, 44), width=up_w)
    d.line([hx, hy, 168, 258, 104, 262, 100, 318], fill=(200, 50, 44), width=low_w, joint="curve")
    # 피 알갱이 흐름(G가 클수록 아래로)
    for i in range(14):
        ph = ((t * (0.6 + k) + i / 14) % 1.0)
        if i % 3 == 0 and k < 0.6:  # 위로 가는 피(점점 줄어듦)
            y = hy - ph * (hy - 152); d.rectangle([162, y, 164, y + 2], fill=(255, 120, 110))
        else:
            if ph < 0.3: x, y = hx + (168 - hx) * ph / 0.3, hy + (258 - hy) * ph / 0.3
            elif ph < 0.65: q = (ph - 0.3) / 0.35; x, y = 168 + (104 - 168) * q, 258 + 4 * q
            else: q = (ph - 0.65) / 0.35; x, y = 104 - 4 * q, 262 + 56 * q
            d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=(255, 120, 110))
    # 심장
    if a.get("heart", True):
        bt = 1 + 0.25 * max(0, math.sin(t * (7 + 6 * k)))
        r = 6 * bt; d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=(220, 50, 50), outline=INK)
    # 머리 쪽 피 부족 → 얼굴 창백
    if k > 0.3:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.ellipse([146, 132, 178, 164], fill=(200, 210, 220, int(160 * (k - 0.3) / 0.7)))
        im.paste(ov, (0, 0), ov); d = ImageDraw.Draw(im)
    # 아래로 미는 힘 화살표
    for i in range(3):
        x = 222 + i * 14; y0 = 150 + ((t * 60 * (0.3 + k) + i * 20) % 60)
        if k > 0.05:
            d.line([x, y0, x, y0 + 26], fill=RED, width=2); d.polygon([(x - 4, y0 + 24), (x + 4, y0 + 24), (x, y0 + 31)], fill=RED)
    if a.get("show_g", True): ui.ktext(d, (14, 120), f"{g:.0f}G" if abs(g - round(g)) < 0.05 else f"{g:.1f}G", GOLD if g < 6 else RED, FB22)
    lb = a.get("labels") or {}
    if lb.get("head"): ui.callout(d, (150, 146), (14, 166), lb["head"], CYAN)
    if lb.get("heart"): ui.callout(d, (hx - 6, hy), (14, 206), lb["heart"], RED)
    if lb.get("legs"): ui.callout(d, (98, 300), (14, 304), lb["legs"], GOLD)
    if a.get("chip") and t >= a.get("chip_t", 1.0): chip_c(d, 200, 300, a["chip"], col(a.get("chip_color", "gold")))
    foot(d, a.get("foot"))
    return im

_VIEW = {}
def cockpit_view():
    if "v" not in _VIEW:
        im = ui.grad((60, 110, 180), (200, 214, 220)); d = ImageDraw.Draw(im)
        d.polygon([(0, 250), (W, 214), (W, H), (0, H)], fill=(70, 96, 60))
        for i in range(10):
            x = (i * 53) % W; y = 150 + (i * 37) % 60; d.ellipse([x - 20, y - 6, x + 20, y + 6], fill=(236, 240, 240))
        d.line([0, 250, W, 214], fill=(120, 140, 100), width=2)
        # HUD
        d.ellipse([125, 222, 145, 242], outline=HUD); d.line([135, 214, 135, 220], fill=HUD); d.line([135, 244, 135, 250], fill=HUD)
        for k in (-1, 1): d.line([135 + k * 24, 232, 135 + k * 50, 232], fill=HUD)
        # 캐노피 틀·계기판
        d.polygon([(0, 96), (40, 96), (0, 200)], fill=(30, 34, 36)); d.polygon([(W, 96), (W - 40, 96), (W, 200)], fill=(30, 34, 36))
        d.rectangle([0, 300, W, H], fill=(36, 40, 42)); d.rectangle([60, 308, 210, 340], fill=(24, 28, 30), outline=INK)
        for i in range(4): d.ellipse([70 + i * 36, 312, 94 + i * 36, 336], fill=(16, 18, 20), outline=(90, 100, 96))
        _VIEW["v"] = np.asarray(im).astype(np.float32)
        yy, xx = np.mgrid[0:H, 0:W]; _VIEW["r"] = np.hypot((xx - 135) / 150.0, (yy - 232) / 150.0)
    return _VIEW["v"], _VIEW["r"]

def vision(t, a):
    """조종사 눈에 보이는 화면이 단계별로 변함. args: s_keys[[t, s]] (0 정상, 1 시야 좁아짐, 2 회색, 3 깜깜, 4 의식 잃음),
    chips[{t, text, color}], show_g(g_keys[[t,g]]), top, foot"""
    v, r = cockpit_view(); s = keyval(a.get("s_keys"), t, 0.0)
    img = v.copy()
    rad = 1.4 - 0.95 * clamp(s)                    # 0→1: 바깥부터 어두워짐
    mask = np.clip((r - rad) / 0.25, 0, 1)[..., None]
    gray = clamp(s - 1)                            # 1→2: 색이 빠짐
    if gray > 0:
        lum = img.mean(axis=2, keepdims=True); img = img * (1 - gray) + lum * gray * 0.85
    img = img * (1 - mask)
    dark = clamp(s - 2)                            # 2→3: 깜깜
    img = img * (1 - dark)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    if s > 3.2:
        dots = int(t * 2) % 4; ui.ktext(d, (124, 230), "." * dots, (90, 90, 90), FB22)
    if a.get("g_keys"):
        g = keyval(a["g_keys"], t, 1.0); ui.ktext(d, (14, 116), f"{g:.0f}G" if abs(g - round(g)) < 0.05 else f"{g:.1f}G", GOLD if g < 6 else RED, FB22)
    for c in a.get("chips", []):
        if t >= c.get("t", 0) and t < c.get("until", 99): chip_c(d, 135, c.get("y", 286), c["text"], col(c.get("color", "cream")))
    top(d, a.get("top"), 100); foot(d, a.get("foot"))
    return im

def centrifuge(t, a):
    """위에서 본 원심분리기 훈련장치: 팔이 돌고 끝 칸에 사람. args: g_keys[[t,g]], timer{t0, max, label}, chip, chip_t, top, foot"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im); top(d, a.get("top"), 100)
    cx, cy, R = 135, 222, 86
    d.ellipse([cx - R - 14, cy - R - 14, cx + R + 14, cy + R + 14], outline=(70, 80, 60), width=2)
    g = keyval(a.get("g_keys"), t, 1.0)
    # 각도 = 속도 적분 근사(속도 ∝ sqrt(g))
    ang, steps = 0.0, 40
    for i in range(steps):
        tt = t * i / steps; ang += math.sqrt(max(1.0, keyval(a.get("g_keys"), tt, 1.0))) * 1.4 * t / steps
    ex, ey = cx + R * math.cos(ang), cy + R * math.sin(ang)
    for k in range(1, 6):  # 잔상
        aa = ang - k * 0.06 * math.sqrt(g); d.line([cx, cy, cx + R * math.cos(aa), cy + R * math.sin(aa)], fill=(50, 56, 44), width=2)
    d.line([cx, cy, ex, ey], fill=(170, 176, 160), width=6)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(90, 96, 84), outline=INK)
    gw = 18; d.ellipse([ex - gw, ey - gw, ex + gw, ey + gw], fill=(200, 200, 186), outline=INK, width=2)
    d.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], fill=(220, 184, 150), outline=INK)
    ui.ktext(d, (14, 120), f"{g:.0f}G" if abs(g - round(g)) < 0.05 else f"{g:.1f}G", GOLD if g < 6 else RED, FB22)
    tm = a.get("timer")
    if tm and t >= tm.get("t0", 0):
        s = min(tm.get("max", 15), (t - tm.get("t0", 0)) * tm.get("scale", 1.0))
        ui.gauge(d, 228, 132, 22, clamp(s / tm.get("max", 15)), f"{s:.0f}초", tm.get("label", "버티기"), GOLD)
    if a.get("chip") and t >= a.get("chip_t", 1.0): chip_c(d, 135, 322, a["chip"], col(a.get("chip_color", "gold")))
    foot(d, a.get("foot"))
    return im

def onset(t, a):
    """G가 오르는 속도 비교 그래프(시간→G). args: lines[{label, rate(G/초), color, t, note, note_t}], gmax, tmax, top, foot"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im); top(d, a.get("top"), 100)
    x0, x1, y0, y1 = 40, 250, 300, 140
    gmax, tmax = a.get("gmax", 9), a.get("tmax", 10)
    d.line([x0, y0, x1, y0], fill=CREAM); d.line([x0, y0, x0, y1], fill=CREAM)
    for gv in range(1, int(gmax) + 1, 2):
        y = y0 - (gv - 1) / (gmax - 1) * (y0 - y1); d.line([x0 - 3, y, x0, y], fill=CREAM); ui.ktext(d, (x0 - 22, y - 6), f"{gv}G", CREAM, F11)
    ui.ktext(d, (x1 - 24, y0 + 4), a.get("x_text", "시간"), CREAM, F11)
    for ln in a.get("lines", []):
        lt = t - ln.get("t", 0.3)
        if lt <= 0: continue
        rate = ln.get("rate", 1.0); c = col(ln.get("color", "gold"))
        tt = min(tmax, lt * a.get("speed", 1.0), (gmax - 1) / rate)
        gnow = 1 + rate * tt
        px = x0 + tt / tmax * (x1 - x0); py = y0 - (gnow - 1) / (gmax - 1) * (y0 - y1)
        d.line([x0, y0, px, py], fill=c, width=3)
        if ln.get("label"):
            lw = FB11.getlength(ln["label"]); lx = px + 4 if px + 4 + lw < W - 4 else px - lw - 6
            ui.ktext(d, (lx, py - 6 if lx > px else py + 4), ln["label"], c, FB11)
        if ln.get("note") and t >= ln.get("note_t", 2.0): chip_c(d, ln.get("note_x", 160), ln.get("note_y", 318), ln["note"], c)
    foot(d, a.get("foot"))
    return im

KIT = {
    "mlrs":       (mlrs, [], set(), "3D 천무 샷(arms와 같은 args) + 로켓 꼬리 불꽃·연기(chunmoo_fire). args: shot, bg, dx, dy, zoom, callouts, chip 등"),
    "pods":       (pods, [], set(), "뒤에서 본 포드 2개(구멍 수 채워짐). args: left/right{kind:k131|g239|m600,label,t,color}, fill, total{text,t,color}, top, foot"),
    "podswap":    (podswap, [], set(), "발사대(크레인 달림)+탄약운반차 옆모습, 크레인으로 빈 포드 빼고 새 포드 넣기. args: t0, t1, old_text, new_text, crane_text, launcher_text, carrier_text, top, foot"),
    "scoot":      (scoot, [], set(), "쏜 자리 연기 두고 발사대가 떠남. args: go_t, speed, spot_text, move_text, top, foot"),
    "gps":        (gps, [], set(), "유도 로켓 포물선 + 위성 신호 보정, drift(관성만 빗나간 경로). args: t0, t1, drift, gps_text, ins_text, target_text, sats, top, foot"),
    "gturn":      (gturn, [], set(), "급선회 전투기 + G 수치 + 머리→발 힘 화살표. args: g_keys[[t,g]], arrow_text, time=day|dusk, top, foot"),
    "gbody":      (gbody, [], set(), "앉은 조종사 옆 단면: 혈관·피 쏠림·심장. args: g_keys, show_g, suit_t(G슈트), strain_t(힘주기), breath, heart, labels{head,heart,legs}, chip, chip_t, top, foot"),
    "vision":     (vision, [], set(), "조종사 시야 변화: s_keys[[t,s]] 0정상 1좁아짐 2회색 3깜깜 4의식잃음, chips[{t,text,color,until,y}], g_keys, top, foot"),
    "centrifuge": (centrifuge, [], set(), "위에서 본 원심분리기 훈련: g_keys, timer{t0,max,label,scale}, chip, chip_t, top, foot"),
    "onset":      (onset, [], set(), "G 상승 속도 비교 그래프. args: lines[{label,rate,color,t,note,note_t,note_x,note_y}], gmax, tmax, speed, x_text, top, foot"),
}
