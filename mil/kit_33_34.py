"""33편(레이더 원리)·34편(스텔스 원리) 그림. 교과서 수준 개념도(실제 비율·성능 아님, 특정 장비 아님).
라벨·문구는 args로 받음 → 다른 편에서도 재사용. f(t, a) → 270x480 RGB"""
import math
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD, F11, FB11
from kit import clamp, ease, eout, col
from kit_21_22 import jet as jet_top

GRAY = (110, 116, 120); SKY0, SKY1 = (12, 18, 34), (34, 46, 78)
SCOPE_BG, SCOPE_LN, SCOPE_HI = (8, 22, 18), (30, 74, 56), (80, 190, 120)
ORANGE = (255, 150, 60)

def sky():
    return ui.grad(SKY0, SKY1)

def chip_c(d, x, y, s, c):
    w = FB11.getlength(s) + 12; ui.chip(d, (clamp(x - w / 2, 4, W - w - 4), y), s, c)

def foot(d, s):
    if s: ui.ktext(d, (W - 8 - F11.getlength(s), 336), s, GRAY, F11)

def top(d, s, y=112):
    if s: ui.ktext(d, ((W - FB11.getlength(s)) / 2, y), s, CREAM, FB11)

def radar_icon(d, x, y, c=(170, 176, 184)):
    """땅 위 접시 안테나(오른쪽을 봄). (x,y)=받침 바닥"""
    d.rectangle([x - 3, y - 18, x + 3, y], fill=(90, 96, 104), outline=INK)
    d.rectangle([x - 10, y - 3, x + 10, y + 2], fill=(70, 74, 80), outline=INK)
    d.pieslice([x - 12, y - 40, x + 12, y - 12], 270, 90, fill=c, outline=INK)
    d.line([x, y - 26, x + 10, y - 26], fill=INK, width=2)
    return x + 8, y - 26  # 전파 나가는 점

def jet_side(d, x, y, s=1.0, c=(150, 156, 162)):
    """옆에서 본 전투기(기수 왼쪽)"""
    P = lambda pts: [(x + px * s, y + py * s) for px, py in pts]
    d.polygon(P([(-26, 0), (-14, -4), (18, -4), (26, -14), (30, -14), (28, -2), (30, 3), (-14, 4)]), fill=c, outline=INK)
    d.polygon(P([(-4, 1), (12, 1), (18, 7), (4, 7)]), fill=(100, 106, 114), outline=INK)
    d.polygon(P([(-18, -3), (-10, -8), (-4, -4)]), fill=(40, 70, 96), outline=INK)

def wave_arc(d, cx, cy, r, ang, spread, c, n=3, gap=4, width=2):
    """(cx,cy)에서 ang 방향으로 퍼지는 전파 조각(호 n겹)"""
    for i in range(n):
        rr = r - i * gap
        if rr <= 2: continue
        a0, a1 = math.degrees(ang) - spread, math.degrees(ang) + spread
        d.arc([cx - rr, cy - rr, cx + rr, cy + rr], a0, a1, fill=c, width=width)

# ---------------- 펄스 왕복(거리 재기) ----------------
def pulse(t, a):
    """옆에서 본 레이더 → 표적 → 반사파 왕복. args: t0, go(편도 초), loop(반복 주기, 0=한 번), echo(true), weak(true=반사파 흐림),
    target=jet|ship|none, tx(표적 x), ty, timer{total, unit, label}(왕복 동안 표시 시간이 0→total), dist_text, dist_t,
    tx_text(송신 칩), rx_text(수신 칩), hit_text, top, foot"""
    im = sky(); d = ImageDraw.Draw(im); G = 300
    for i in range(30): d.point(((i * 67) % W, 120 + (i * 37) % 150), fill=(120, 130, 160))
    d.rectangle([0, G, W, H], fill=(38, 44, 36)); d.line([0, G, W, G], fill=(80, 90, 70), width=2)
    sx, sy = radar_icon(d, 26, G)
    tx, ty = a.get("tx", 228), a.get("ty", 176); kind = a.get("target", "jet")
    if kind == "jet": jet_side(d, tx, ty, 1.0)
    elif kind == "ship":
        ty = G - 8; d.polygon([(tx - 30, ty - 6), (tx + 30, ty - 6), (tx + 24, ty + 4), (tx - 24, ty + 4)], fill=(120, 126, 132), outline=INK)
        d.rectangle([tx - 8, ty - 16, tx + 8, ty - 6], fill=(140, 146, 152), outline=INK)
    dist = math.hypot(tx - 22 - sx, ty - sy); ang = math.atan2(ty - sy, tx - 22 - sx)
    t0, go, loop = a.get("t0", 0.3), a.get("go", 1.2), a.get("loop", 0)
    lt = t - t0
    if loop and lt > 0: lt = lt % loop
    p_out, p_back = clamp(lt / go), clamp((lt - go) / go)
    if 0 < lt < go: wave_arc(d, sx, sy, dist * p_out + 4, ang, 14, CREAM, 3, 4, 2)
    hit = go <= lt < go + 0.35
    if hit:
        r = 6 + (lt - go) * 40; d.ellipse([tx - 22 - r, ty - r, tx - 22 + r, ty + r], outline=GOLD)
        if a.get("hit_text"): chip_c(d, tx - 10, ty + 18, a["hit_text"], GOLD)
    if a.get("echo", True) and go < lt < 2 * go:
        weak = a.get("weak", True); c = (170, 140, 60) if weak else GOLD
        wave_arc(d, tx - 22, ty, dist * p_back + 4, ang + math.pi, 10 if weak else 14, c, 2 if weak else 3, 4, 1 if weak else 2)
    if a.get("echo", True) and lt >= 2 * go and (not loop or lt < 2 * go + 0.5):
        if int(lt * 6) % 2 == 0: d.ellipse([sx - 16, sy - 16, sx + 16, sy + 16], outline=HUD, width=2)
    if a.get("tx_text") and 0 < lt < go: chip_c(d, 44, sy - 40, a["tx_text"], CREAM)
    if a.get("rx_text") and lt >= 2 * go - 0.2: chip_c(d, 52, sy - 40, a["rx_text"], HUD)
    tm = a.get("timer")
    if tm:
        k = clamp(lt / (2 * go)) if lt > 0 else 0; v = tm.get("total", 0.001) * k
        dec = tm.get("dec", 4); s = f"{tm.get('label', '왕복')} {v:.{dec}f}{tm.get('unit', '초')}"
        chip_c(d, 135, 140, s, RED if k < 1 else HUD)
    dt = a.get("dist_t")
    if a.get("dist_text") and dt is not None and t >= dt:
        y = ty + 40; k = ease((t - dt) / 0.6); x1 = sx + (tx - sx) * k
        d.line([sx, y, x1, y], fill=GOLD, width=2); d.line([sx, y - 4, sx, y + 4], fill=GOLD, width=2)
        if k >= 1:
            d.line([tx, y - 4, tx, y + 4], fill=GOLD, width=2); chip_c(d, (sx + tx) / 2, y + 8, a["dist_text"], GOLD)
    top(d, a.get("top")); foot(d, a.get("foot", "개념도 · 실제 비율 아님"))
    return im

# ---------------- 레이더 화면(방향·360도) ----------------
def ppi(t, a):
    """위에서 본 둥근 레이더 화면. args: speed(도/초, 0=정지), start(시작 각, 0=위), blips[{ang(위=0 시계방향), r(0~1), label, color}],
    rings[](바깥쪽 고리 글), beam(true=좁은 빔 부채꼴), bearing{i, t, text}(한 점에 방향선), top, foot"""
    im = Image.new("RGB", (W, H), SCOPE_BG); d = ImageDraw.Draw(im); cx, cy, R = 135, 232, 100
    d.ellipse([cx - R - 4, cy - R - 4, cx + R + 4, cy + R + 4], fill=(4, 12, 10), outline=(60, 90, 70), width=2)
    for k in (1 / 3, 2 / 3, 1):
        r = R * k; d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=SCOPE_LN)
    for g in range(0, 360, 30):
        rad = math.radians(g - 90); d.line([cx, cy, cx + R * math.cos(rad), cy + R * math.sin(rad)], fill=(18, 44, 34))
    ui.ktext(d, (cx - 3, cy - R - 18), "N", HUD, FB11)
    for i, s in enumerate(a.get("rings", [])):
        r = R * (i + 1) / max(1, len(a["rings"])); ui.ktext(d, (cx + 3, cy - r + 1), s, (90, 150, 110), F11)
    sp = a.get("speed", 90); sw = (a.get("start", 0) + t * sp) % 360
    if a.get("beam"):
        d.pieslice([cx - R, cy - R, cx + R, cy + R], sw - 90 - 6, sw - 90 + 6, fill=(30, 90, 60))
    for k in range(12):  # 잔광 꼬리
        g = sw - k * 2.5; rad = math.radians(g - 90); c = tuple(int(v * (1 - k / 12)) for v in SCOPE_HI)
        d.line([cx, cy, cx + R * math.cos(rad), cy + R * math.sin(rad)], fill=c)
    for b in a.get("blips", []):
        since = (sw - b["ang"]) % 360 if sp else 0
        if sp and t * sp + a.get("start", 0) < b["ang"]: continue  # 아직 안 훑음
        glow = 1 - since / 360 if sp else 1
        rad = math.radians(b["ang"] - 90); bx, by = cx + R * b["r"] * math.cos(rad), cy + R * b["r"] * math.sin(rad)
        c0 = col(b.get("color", "hud"), HUD); c = tuple(int(v * (0.25 + 0.75 * glow)) for v in c0)
        d.rectangle([bx - 3, by - 3, bx + 3, by + 3], fill=c)
        if b.get("label") and glow > 0.3: ui.ktext(d, (bx + 6, by - 6), b["label"], c, F11)
    bg = a.get("bearing")
    if bg and t >= bg.get("t", 0.5):
        b = a["blips"][bg.get("i", 0)]; k = ease((t - bg.get("t", 0.5)) / 0.6)
        rad = math.radians(b["ang"] - 90); bx, by = cx + R * b["r"] * math.cos(rad), cy + R * b["r"] * math.sin(rad)
        d.line([cx, cy, cx + (bx - cx) * k, cy + (by - cy) * k], fill=GOLD, width=2)
        d.arc([cx - 30, cy - 30, cx + 30, cy + 30], -90, -90 + b["ang"] * k, fill=GOLD, width=2)
        if k >= 1 and bg.get("text"): chip_c(d, 46, 124, bg["text"], GOLD)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=CREAM)
    top(d, a.get("top"), 106); foot(d, a.get("foot", "개념도 · 실제 화면 아님"))
    return im

# ---------------- 도플러(다가옴·멀어짐) ----------------
def doppler(t, a):
    """args: mode=approach|recede|both, out_text(쏜 전파), hi_text, lo_text, show_t(결과 칩), top, foot"""
    im = sky(); d = ImageDraw.Draw(im); mode = a.get("mode", "both")
    rows = {"approach": [("approach", 172)], "recede": [("recede", 228)], "both": [("approach", 160), ("recede", 280)]}[mode]
    for kind, y in rows:
        d.line([8, y + 34, W - 8, y + 34], fill=(40, 52, 80))
        sx, sy = radar_icon(d, 22, y + 34)
        dirn = -1 if kind == "approach" else 1
        jx = 190 + dirn * ((t * 14) % 40) - dirn * 20
        jet_side(d, jx, sy, 0.8)
        for i in range(6):  # 쏜 전파: 일정 간격
            x = sx + ((t * 50 + i * 20) % max(10, jx - 22 - sx))
            d.arc([x - 10, sy - 10, x + 10, sy + 10], -40, 40, fill=CREAM, width=1)
        sp = 12 if kind == "approach" else 30; c = GOLD if kind == "approach" else CYAN
        span = max(10, jx - 22 - sx)
        for i in range(int(span / sp) + 1):  # 반사파: 다가오면 촘촘, 멀어지면 성김
            x = jx - 22 - ((t * 50 + i * sp) % span)
            d.arc([x - 10, sy - 10, x + 10, sy + 10], 140, 220, fill=c, width=2)
        ax = jx + (-40 if kind == "approach" else 40)
        d.line([jx + dirn * 34, sy - 16, ax + dirn * 34, sy - 16], fill=c, width=2)
        hx = ax + dirn * 34; d.polygon([(hx, sy - 20), (hx, sy - 12), (hx + dirn * 6, sy - 16)], fill=c)
        st = a.get("show_t", 0.8)
        if t >= st:
            s = a.get("hi_text", "다가옴 → 촘촘(주파수↑)") if kind == "approach" else a.get("lo_text", "멀어짐 → 성김(주파수↓)")
            chip_c(d, 135, sy + 18, s, c)
    if a.get("out_text"): chip_c(d, 135, 128 if mode == "both" else 140, a["out_text"], CREAM)
    top(d, a.get("top")); foot(d, a.get("foot", "개념도 · 간격은 과장해서 그림"))
    return im

# ---------------- 레이더에 보이는 크기(RCS 넓이 비교) ----------------
def sizes(t, a):
    """넓이에 비례하는 사각형. args: items[{label, area(㎡), text(값 글), color, t}], max_side(px), top, foot"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im); its = a.get("items", [])
    amax = max(i["area"] for i in its) if its else 1; ms = a.get("max_side", 110); base = 290
    x = 18
    for i, it in enumerate(its):
        side = max(2, ms * math.sqrt(it["area"] / amax)); c = col(it.get("color", "gold"))
        cell = max(side, 56); t0 = it.get("t", 0.3 + i * 0.8); k = eout((t - t0) / 0.5)
        if k > 0:
            s = side * k; x0 = x + (cell - s) / 2
            d.rectangle([x0, base - s, x0 + s, base], fill=c, outline=INK if side > 4 else None)
            if side < 10 and k >= 1:
                r = 9 + 3 * math.sin(t * 6); mx = x + cell / 2
                d.ellipse([mx - r, base - side / 2 - r, mx + r, base - side / 2 + r], outline=c)
            if k >= 1:
                lx = x + cell / 2
                ui.ktext(d, (lx - FB11.getlength(it["label"]) / 2, base + 8), it["label"], CREAM, FB11)
                tx = it.get("text", "")
                if tx: ui.ktext(d, (lx - F11.getlength(tx) / 2, base + 24), tx, c, F11)
        x += cell + 14
    top(d, a.get("top")); foot(d, a.get("foot", "넓이 비례 개념도"))
    return im

# ---------------- 모양으로 전파 튕기기(반사 추적) ----------------
def _reflect(o, v, segs):
    """o에서 v 방향 반직선이 처음 맞는 선분과 교점·반사방향"""
    best = None
    for (x1, y1), (x2, y2) in segs:
        ex, ey = x2 - x1, y2 - y1; den = v[0] * ey - v[1] * ex
        if abs(den) < 1e-9: continue
        s = ((x1 - o[0]) * ey - (y1 - o[1]) * ex) / den; u = ((x1 - o[0]) * v[1] - (y1 - o[1]) * v[0]) / den
        if s > 1e-6 and 0 <= u <= 1 and (best is None or s < best[0]):
            L = math.hypot(ex, ey); nx, ny = -ey / L, ex / L; dot = v[0] * nx + v[1] * ny
            best = (s, (o[0] + v[0] * s, o[1] + v[1] * s), (v[0] - 2 * dot * nx, v[1] - 2 * dot * ny))
    return best

def trace(o, v, segs, bounces=3, far=400):
    pts = [o]
    for _ in range(bounces):
        hit = _reflect(o, v, segs)
        if not hit: break
        _, o, v = hit; pts.append(o)
    pts.append((o[0] + v[0] * far, o[1] + v[1] * far)); return pts

def draw_path(d, pts, length, c, width=2):
    for a_, b_ in zip(pts, pts[1:]):
        L = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
        if length <= 0: return
        k = min(1, length / L); d.line([a_, (a_[0] + (b_[0] - a_[0]) * k, a_[1] + (b_[1] - a_[1]) * k)], fill=c, width=width)
        length -= L

SHAPES = {
    "round": None,  # 타원 다각형(코드에서 생성)
    "facet": [[(118, 220), (168, 194)], [(168, 194), (226, 212)], [(226, 212), (226, 228)], [(226, 228), (168, 246)], [(168, 246), (118, 220)]],
}

def shape(t, a):
    """args: mode=round(둥근 몸체)|facet(각진 면)|corner(직각 모서리)|cant(비스듬한 꼬리), t0, speed(px/초),
    back_text(되돌아옴 칩), away_text(빗나감 칩), result_t, part_text(모양 라벨), top, foot"""
    im = sky(); d = ImageDraw.Draw(im); mode = a.get("mode", "round")
    ray = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ray)
    t0, sp = a.get("t0", 0.3), a.get("speed", 220); L = (t - t0) * sp
    if mode in ("round", "facet"):
        rx, ry = 22, 220
        d.rectangle([rx - 3, ry, rx + 3, ry + 70], fill=(90, 96, 104)); d.pieslice([rx - 12, ry - 14, rx + 12, ry + 14], 270, 90, fill=(170, 176, 184), outline=INK)
        if mode == "round":
            n = 28; segs = []
            P = [(170 + 52 * math.cos(2 * math.pi * i / n), 220 + 26 * math.sin(2 * math.pi * i / n)) for i in range(n)]
            segs = [[P[i], P[(i + 1) % n]] for i in range(n)]
            d.ellipse([118, 194, 222, 246], fill=(150, 156, 162), outline=INK)
            ys = [205, 213, 221, 229, 236]
        else:
            segs = SHAPES["facet"]; d.polygon([s[0] for s in segs], fill=(70, 74, 82), outline=INK)
            for s in segs: d.line(s, fill=(120, 126, 134))
            ys = [200, 208, 230, 238, 214]
        back = False
        for i, y in enumerate(ys):
            pts = trace((rx + 12, y), (1, 0), segs, 2)
            vx, vy = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]; to_radar = vx < -0.9 * math.hypot(vx, vy)
            if to_radar: back = True
            draw_path(dr, pts[:2], L - i * 6, CREAM, 1)
            draw_path(dr, pts[1:], L - i * 6 - (pts[1][0] - pts[0][0]), GOLD if to_radar else CYAN, 2)
        rad_at = (rx + 12, ry)
    else:
        fl = [(60, 286), (196, 286)]; wall = [(196, 286), (196, 150)] if mode == "corner" else [(196, 286), (252, 160)]
        segs = [fl, wall]; d.line(fl, fill=(150, 156, 162), width=5); d.line(wall, fill=(150, 156, 162), width=5)
        d.ellipse([186, 278, 206, 294], fill=(120, 126, 134), outline=INK)
        rx, ry = 26, 132
        d.pieslice([rx - 12, ry - 12, rx + 12, ry + 12], -45, 135, fill=(170, 176, 184), outline=INK)
        v = (1, 1.15); n = math.hypot(*v); v = (v[0] / n, v[1] / n); back = mode == "corner"
        for i, off in enumerate((-10, 0, 10)):
            o = (rx + 8 + off, ry + 8 - off * 0.9)
            pts = trace(o, v, segs, 3)
            draw_path(dr, pts[:2], L - i * 8, CREAM, 1)
            seg0 = math.hypot(pts[1][0] - o[0], pts[1][1] - o[1])
            draw_path(dr, pts[1:], L - i * 8 - seg0, GOLD if back else CYAN, 2)
        if a.get("part_text"): chip_c(d, 196, 300, a["part_text"], CREAM)
        rad_at = (rx, ry)
    box = (0, 118, W, 332); im.paste(ray.crop(box), box[:2], ray.crop(box))
    rt = a.get("result_t", 2.2)
    if t >= rt:
        if back:
            if int((t - rt) * 6) % 2 == 0: d.ellipse([rad_at[0] - 16, rad_at[1] - 16, rad_at[0] + 16, rad_at[1] + 16], outline=RED, width=2)
            chip_c(d, 70, rad_at[1] - 44 if mode in ("round", "facet") else rad_at[1] + 26, a.get("back_text", "레이더로 되돌아옴"), RED)
        else:
            chip_c(d, 70, rad_at[1] - 44 if mode in ("round", "facet") else rad_at[1] + 26, a.get("away_text", "다른 쪽으로 빗나감"), CYAN)
    if a.get("part_text") and mode in ("round", "facet"): chip_c(d, 172, 262, a["part_text"], CREAM)
    top(d, a.get("top")); foot(d, a.get("foot", "개념도 · 실제 반사는 더 복잡함"))
    return im

# ---------------- 전파흡수재 단면 ----------------
def ram(t, a):
    """args: mode=metal|ram, t0, in_text, out_text, layer_text, plate_text, heat_t, heat_text, top, foot"""
    im = sky(); d = ImageDraw.Draw(im); mode = a.get("mode", "ram")
    px0, px1 = 214, 236; lx0 = 178 if mode == "ram" else px0
    d.rectangle([px0, 140, px1, 320], fill=(132, 138, 146), outline=INK)
    for y in range(146, 320, 10): d.line([px0 + 3, y, px1 - 3, y], fill=(150, 156, 164))
    if mode == "ram":
        d.rectangle([lx0, 140, px0, 320], fill=(40, 36, 46), outline=INK)
        for i in range(40): d.point((lx0 + 3 + (i * 7) % 32, 144 + (i * 29) % 172), fill=(90, 80, 100))
    t0 = a.get("t0", 0.2); front = clamp((t - t0) * 160, 0, 400)
    def sine(y0, xa, xb, amp_fn, c, phase, dirn):
        prev = None
        for x in range(int(xa), int(xb)):
            yy = y0 + amp_fn(x) * math.sin(x / 7.0 - dirn * phase)
            if prev: d.line([prev, (x, yy)], fill=c, width=2)
            prev = (x, yy)
    ph = t * 8
    def amp_in(x):
        if mode == "ram" and x > lx0: return 14 * max(0.15, 1 - (x - lx0) / (px0 - lx0) * 0.85)
        return 14
    sine(186, 10, min(px0, 10 + front), amp_in, CREAM, ph, 1)
    back = front - (px0 - 10)
    if back > 0:
        amp_out = 14 if mode == "metal" else 3
        sine(272, max(10, px0 - back), lx0, lambda x: amp_out, GOLD if mode == "metal" else (170, 140, 60), ph, -1)
        if mode == "ram":
            for y in (186, 272): sine(y, lx0, px0, lambda x: 4 + 10 * (px0 - x) / (px0 - lx0) * (y == 186), (120, 100, 90), ph, 1 if y == 186 else -1)
    d.polygon([(40, 160), (52, 166), (40, 172)], fill=CREAM)
    d.polygon([(52, 266), (40, 272), (52, 278)], fill=GOLD if mode == "metal" else (170, 140, 60))
    ui.ktext(d, (14, 150), a.get("in_text", "들어오는 전파"), CREAM, F11)
    ui.ktext(d, (14, 292), a.get("out_text", "돌아가는 전파"), GOLD if mode == "metal" else (170, 140, 60), F11)
    ui.ktext(d, (px0 - 4 - F11.getlength(a.get("plate_text", "금속")) / 2 + 15, 124), a.get("plate_text", "금속"), CREAM, F11)
    if mode == "ram":
        ui.ktext(d, (lx0 - 10, 124), a.get("layer_text", "흡수재"), (190, 170, 210), F11)
        ht = a.get("heat_t", 1.6)
        if t >= ht:
            for i in range(10):
                yy = 310 - ((t - ht) * 40 + i * 19) % 170; xx = lx0 + 5 + (i * 11) % 28
                d.rectangle([xx, yy, xx + 2, yy + 2], fill=ORANGE if i % 2 else RED)
            chip_c(d, 150, 226, a.get("heat_text", "에너지 → 열"), ORANGE)
    top(d, a.get("top")); foot(d, a.get("foot", "개념도 · 실제 두께·비율 아님"))
    return im

# ---------------- 무장 바깥 vs 안 ----------------
def bay(t, a):
    """아래에서 본 전투기. args: mode=external(날개 밑 무장 + 반사 고리)|internal(배 속 무장창 문 열림→닫힘),
    open_t, close_t, ext_text, int_text, top, foot"""
    im = sky(); d = ImageDraw.Draw(im); mode = a.get("mode", "external"); cx, cy = 135, 226
    jet_top(d, cx, cy, 0, (120, 126, 134), 7.0)
    if mode == "external":
        for x in (cx - 48, cx - 30, cx + 30, cx + 48):
            d.rectangle([x - 3, cy + 6, x + 3, cy + 40], fill=CREAM, outline=INK)
            d.polygon([(x - 3, cy + 6), (x + 3, cy + 6), (x, cy)], fill=RED)
            r = 8 + ((t * 18 + x) % 14)
            if t > 0.5: d.ellipse([x - r, cy + 22 - r, x + r, cy + 22 + r], outline=GOLD)
        if t > 0.8: chip_c(d, cx, 116, a.get("ext_text", "밖에 단 무장 = 반사 ↑"), GOLD)
    else:
        ot, ct = a.get("open_t", 0.6), a.get("close_t", 2.6)
        k = ease((t - ot) / 0.5) if t < ct else 1 - ease((t - ct) / 0.5)
        bx0, bx1, by0, by1 = cx - 12, cx + 12, cy - 22, cy + 38
        d.rectangle([bx0, by0, bx1, by1], fill=(20, 22, 28) if k > 0 else (110, 116, 124), outline=INK)
        if k > 0:
            for x in (cx - 6, cx + 6): d.rectangle([x - 2, by0 + 6, x + 2, by1 - 6], fill=CREAM)
            w = 12 * (1 - k)
            d.rectangle([bx0, by0, bx0 + w, by1], fill=(110, 116, 124), outline=INK); d.rectangle([bx1 - w, by0, bx1, by1], fill=(110, 116, 124), outline=INK)
            d.line([bx0, by0, bx0 - 10 * k, by0 + 4], fill=(150, 156, 162), width=2); d.line([bx1, by0, bx1 + 10 * k, by0 + 4], fill=(150, 156, 162), width=2)
        if t >= ct + 0.5: chip_c(d, cx, 116, a.get("int_text", "무장창 닫힘 = 매끈"), CYAN)
        elif k > 0.5: chip_c(d, cx, 116, a.get("open_text", "무장창"), CREAM)
    top(d, a.get("top"), 300); foot(d, a.get("foot", "개념도 · 특정 기체 아님"))
    return im

# ---------------- 탐지 거리 고리 ----------------
def detect(t, a):
    """레이더(아래 가운데)와 탐지 거리 반원. args: items[{r(0~1), label, color, t}], planes(true=두 기체 접근), fly[t0,t1], top, foot"""
    im = Image.new("RGB", (W, H), SCOPE_BG); d = ImageDraw.Draw(im); cx, cy, R = 135, 322, 200
    for g in range(0, 181, 30):
        rad = math.radians(180 + g); d.line([cx, cy, cx + R * math.cos(rad), cy + R * math.sin(rad)], fill=(18, 44, 34))
    its = a.get("items", [])
    for i, it in enumerate(its):
        t0 = it.get("t", 0.3 + i * 1.0); k = eout((t - t0) / 0.7)
        if k <= 0: continue
        r = R * it["r"] * k; c = col(it.get("color", "gold"))
        d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=c, width=2)
        if k >= 1: chip_c(d, cx + (60 if i % 2 else -60) * (1 if it["r"] > 0.3 else 0), cy - r - 18 if it["r"] > 0.3 else cy - r - 34, it["label"], c)
    d.pieslice([cx - 8, cy - 8, cx + 8, cy + 8], 180, 360, fill=CREAM, outline=INK)
    fl = a.get("fly")
    if fl and len(its) >= 2:
        k = clamp((t - fl[0]) / (fl[1] - fl[0]))
        for j, (x, it) in enumerate(zip((80, 190), its)):
            y = 120 + (cy - 30 - 120) * k; dist = math.hypot(x - cx, y - cy)
            seen = dist <= R * it["r"]; c = RED if seen else (120, 130, 130)
            jet_top(d, x, y, math.pi, c, 0.8)
    top(d, a.get("top"), 106); foot(d, a.get("foot", "개념도 · 실제 거리 아님"))
    return im

KIT = {
    "pulse":   (pulse, [], set(), "레이더 펄스 왕복(옆 모습): 쏨→맞음→반사파→수신 + 왕복 타이머·거리 자. args: t0, go, loop, echo, weak, target=jet|ship|none, tx, ty, timer{total,unit,label,dec}, dist_text, dist_t, tx_text, rx_text, hit_text, top, foot"),
    "ppi":     (ppi, [], set(), "둥근 레이더 화면(위에서): 회전 스윕·잔광 점·방향선. args: speed, start, blips[{ang,r,label,color}], rings[], beam, bearing{i,t,text}, top, foot"),
    "doppler": (doppler, [], set(), "도플러: 다가오면 반사파 촘촘·멀어지면 성김. args: mode=approach|recede|both, out_text, hi_text, lo_text, show_t, top, foot"),
    "sizes":   (sizes, [], set(), "넓이 비례 사각형 비교(레이더 반사 면적 등). args: items[{label,area,text,color,t}], max_side, top, foot"),
    "shape":   (shape, [], set(), "모양에 따른 전파 반사 추적. args: mode=round|facet|corner|cant, t0, speed, back_text, away_text, result_t, part_text, top, foot"),
    "ram":     (ram, [], set(), "전파흡수재 단면: metal(그대로 반사)|ram(약해지고 열로). args: mode, t0, in_text, out_text, layer_text, plate_text, heat_t, heat_text, top, foot"),
    "bay":     (bay, [], set(), "아래에서 본 전투기: external(날개 밑 무장 반사)|internal(무장창 열림→닫힘). args: mode, open_t, close_t, ext_text, int_text, open_text, top, foot"),
    "detect":  (detect, [], set(), "탐지 거리 반원 비교 + 두 기체 접근. args: items[{r,label,color,t}], fly[t0,t1], top, foot"),
}
