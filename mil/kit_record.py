"""'그날의 기록'용 범용 장면 (추모 톤: 점수·게임 연출 없음). kit.py와 같은 규칙: f(t, a) → 270x480 RGB"""
import math, random, datetime
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, F11, FB11, FB22
from kit import clamp, eout, ease, col, center_text

def keyed(keys, t, default=1.0):
    """[[초, 값], ...] 선형 보간"""
    if not keys: return default
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1: return v0 + (v1 - v0) * ease((t - t0) / max(0.01, t1 - t0))
    return keys[-1][1]

# ---------------- 조수 단면 ----------------
def tide(t, a):
    """바다 단면: 깊은 수로(왼쪽) → 넓은 갯벌 → 해안(오른쪽). 물높이가 오르내림.
    args: levels=[[초, 0~1(1=만조)],...], ship=true(배: 물 위에 뜨거나 갯벌에 걸림), ship_x=150,
          range_text="조차 최대 약 9m", flat_text="갯벌", tag=true(만조/간조 표시)"""
    im = ui.grad((40, 44, 78), (110, 116, 120)); d = ImageDraw.Draw(im)
    lv = keyed(a.get("levels"), t, 1.0)
    hi_y, lo_y = 200, 292; wy = lo_y + (hi_y - lo_y) * lv
    def bed(x):  # 바닥 높이(y): 수로 → 갯벌 경사 → 평탄 갯벌 → 해안
        if x < 70: return 322
        if x < 105: return 322 - (x - 70) / 35 * 42
        if x < 222: return 280 - (x - 105) / 117 * 8
        return 272 - (x - 222) * 2.4
    # 물
    d.rectangle([0, wy, W, 345], fill=(28, 70, 110))
    for k in range(30):
        r = random.Random(k); x = (r.uniform(0, W) + t * r.uniform(5, 12)) % W; y = wy + 3 + r.uniform(0, 60)
        if y < 345 and (k + int(t * 3)) % 3: d.line([x, y, x + r.randint(3, 7), y], fill=(70, 120, 170))
    d.line([0, wy, W, wy], fill=(150, 196, 220))
    # 바닥(갯벌·땅)
    pts = [(0, 345)] + [(x, bed(x)) for x in range(0, W + 1, 3)] + [(W, 345)]
    d.polygon(pts, fill=(74, 64, 50))
    rnd = random.Random(3)
    for k in range(160):  # 갯벌 질감
        x = rnd.uniform(0, W); y = rnd.uniform(bed(x) + 2, 345)
        d.point((x, y), fill=(104, 90, 68) if k % 3 else (48, 42, 34))
    exposed = [x for x in range(105, 222, 3) if bed(x) < wy]
    for x in exposed:  # 물 빠진 갯벌: 젖은 반짝임
        if (x // 3 + int(t * 2)) % 7 == 0: d.point((x, bed(x) - 1), fill=(138, 122, 92))
    d.polygon([(222, 272), (W, 140), (W, 345), (222, 345)], fill=(62, 70, 40))  # 해안 땅
    d.rectangle([236, 150, 270, 160], fill=(46, 52, 32))
    for i, (x, h) in enumerate(((240, 22), (252, 30), (262, 18))): d.rectangle([x, 150 - h, x + 8, 150], fill=(40, 42, 46))  # 도시 실루엣
    # 배
    if a.get("ship", True):
        sx = a.get("ship_x", 150); float_y = wy - 3; ground_y = bed(sx) - 8
        y = min(float_y, ground_y); stuck = float_y > ground_y
        ang = -6 if stuck else math.sin(t * 2) * 1.5; L = 44
        hull = Image.new("RGBA", (60, 34), (0, 0, 0, 0)); hd = ImageDraw.Draw(hull)
        hd.polygon([(8, 20), (52, 20), (47, 30), (13, 30)], fill=(110, 116, 120)); hd.rectangle([22, 10, 38, 20], fill=(160, 166, 168))
        hd.rectangle([28, 3, 31, 10], fill=(160, 166, 168)); hd.line([8, 20, 52, 20], fill=(210, 212, 206))
        hull = hull.rotate(ang, Image.NEAREST)
        im.paste(hull, (int(sx - 30), int(y - 24)), hull); d = ImageDraw.Draw(im)
        if stuck and int(t * 3) % 2: ui.chip(d, (sx - 24, y - 46), "좌초 위험", RED)
    # 조차 자(오른쪽)
    rx = 214
    d.line([rx, hi_y, rx, lo_y], fill=CREAM)
    for yy, s in ((hi_y, "만조"), (lo_y, "간조")):
        d.line([rx - 4, yy, rx + 4, yy], fill=CREAM); ui.ktext(d, (rx - 6 - F11.getlength(s), yy - 6), s, CREAM, F11)
    d.polygon([(rx + 5, wy), (rx + 11, wy - 4), (rx + 11, wy + 4)], fill=GOLD)
    if a.get("range_text") and t > 0.6: ui.chip(d, (14, 108), a["range_text"], GOLD)
    if a.get("flat_text") and len(exposed) > 20: ui.chip(d, (120, 296), a["flat_text"], (176, 160, 122))
    if a.get("tag", True):
        s = "만조" if lv > 0.8 else "간조" if lv < 0.2 else ("물 빠지는 중" if keyed(a.get("levels"), t + 0.05, 1) < lv else "물 차는 중")
        ui.chip(d, (W - 14 - FB11.getlength(s) - 12, 108), s, CYAN)
    return im

# ---------------- 시계 + 물높이 그래프 ----------------
def hm(s): h, m = map(int, s.split(":")); return h * 60 + m

def clock(t, a):
    """args: from="06:30", to="17:30", count=2.4(초), top, sub, graph=true(아래 물높이 곡선: 만조→간조→만조)"""
    im = ui.grad((24, 26, 46), (46, 52, 32)); d = ImageDraw.Draw(im)
    m0, m1 = hm(a.get("from", "06:30")), hm(a.get("to", "17:30")); p = ease((t - 0.3) / a.get("count", 2.4)); m = m0 + (m1 - m0) * p
    cx, cy, r = 135, 182, 50
    if a.get("top"): center_text(d, 104, a["top"], CREAM, FB11)
    d.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], fill=INK); d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(232, 224, 196))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(104, 90, 68), width=2)
    for k in range(12):
        ang = math.radians(k * 30 - 90); r0 = r - (8 if k % 3 == 0 else 5)
        d.line([cx + math.cos(ang) * r0, cy + math.sin(ang) * r0, cx + math.cos(ang) * (r - 2), cy + math.sin(ang) * (r - 2)], fill=INK, width=2 if k % 3 == 0 else 1)
    # 지나간 시간 부채꼴
    a0 = (m0 / 60 % 12) * 30 - 90; a1 = a0 + (m - m0) / 60 * 30
    if a1 - a0 > 1: d.pieslice([cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10], a0, min(a1, a0 + 359), fill=(240, 196, 150))
    ha = math.radians((m / 60 % 12) * 30 - 90); ma = math.radians((m % 60) * 6 - 90)
    d.line([cx, cy, cx + math.cos(ha) * 26, cy + math.sin(ha) * 26], fill=INK, width=3)
    d.line([cx, cy, cx + math.cos(ma) * 40, cy + math.sin(ma) * 40], fill=INK, width=2)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
    s = f"{int(m // 60):02d}:{int(m % 60):02d}"; ui.chip(d, (cx - FB11.getlength(s) / 2 - 6, cy + r + 8), s, GOLD)
    if a.get("graph", True):  # 물높이 곡선(코사인 근사)
        gx0, gx1, gy0, gy1 = 30, 240, 272, 304
        d.rectangle([gx0 - 4, gy0 - 8, gx1 + 4, gy1 + 6], fill=(30, 34, 22)); d.rectangle([gx0 - 4, gy0 - 8, gx1 + 4, gy1 + 6], outline=(62, 70, 40))
        curve = [(gx0 + (gx1 - gx0) * u, gy0 + (gy1 - gy0) * (0.5 - 0.5 * math.cos(2 * math.pi * u))) for u in [i / 60 for i in range(61)]]
        for (x, y) in curve[::2]: d.point((x, y), fill=(62, 70, 40))
        k = int(60 * p); seg = curve[:k + 1]
        if len(seg) > 1: d.line(seg, fill=CYAN, width=2)
        x, y = curve[k]; d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=CREAM)
        ui.ktext(d, (gx0 - 2, gy0 - 20), "밀물", CYAN, F11); ui.ktext(d, (gx1 - 22, gy0 - 20), "밀물", CYAN, F11)
        ui.ktext(d, ((gx0 + gx1) / 2 - 10, gy1 + 8), "썰물", (152, 162, 100), F11)
    if a.get("sub") and p >= 1: center_text(d, 334, a["sub"], GOLD, FB11)
    return im

# ---------------- 밤 해안 도로 ----------------
def nightcoast(t, a):
    """밤바다 옆 해안 도로를 달리는 택시(전조등). args: car=[x0, x1], stop_t(멈추는 시각, 없으면 계속 달림), sub=true(바위에 걸린 잠수함 실루엣), sub_t(드러나는 시각), mark=true(잠수함 테두리 깜빡임)"""
    im = ui.grad((24, 26, 46), (46, 50, 80)); d = ImageDraw.Draw(im); rnd = random.Random(5)
    for k in range(30):
        x, y = rnd.randint(0, W), rnd.randint(96, 200)
        if (k + int(t * 3)) % 7: d.point((x, y), fill=(110, 116, 120))
    hz = 214
    d.rectangle([0, hz, W, 290], fill=(34, 50, 80))
    d.line([0, hz, W, hz], fill=(90, 110, 150))
    for k in range(24):
        r = random.Random(k); x = (r.uniform(0, W) + t * r.uniform(3, 8)) % W; y = r.uniform(hz + 3, 282)
        if (k + int(t * 2)) % 3: d.line([x, y, x + r.randint(2, 6), y], fill=(90, 110, 150))
    # 잠수함(바위 위)
    sx, sy = 92, 262
    if a.get("sub"):
        v = clamp((t - a.get("sub_t", 0)) / 0.8)
        if v > 0:
            c = tuple(int(x + (y - x) * v) for x, y in zip((34, 50, 80), (12, 12, 14)))  # 바다색 → 검은 실루엣
            d.polygon([(sx - 52, sy + 4), (sx - 44, sy - 6), (sx + 40, sy - 8), (sx + 54, sy), (sx + 44, sy + 6), (sx - 40, sy + 8)], fill=c)
            d.rectangle([sx - 6, sy - 22, sx + 12, sy - 6], fill=c); d.rectangle([sx + 2, sy - 30, sx + 4, sy - 22], fill=c)
            if a.get("mark") and v >= 1 and int(t * 3) % 2: d.rectangle([sx - 58, sy - 34, sx + 60, sy + 12], outline=GOLD)
    for k in range(14):  # 해안 바위
        r = random.Random(40 + k); x = r.uniform(0, W); w = r.uniform(10, 26)
        d.ellipse([x - w, 268 + r.uniform(0, 10), x + w, 296], fill=(62, 64, 52))
    # 해안 도로 + 가드레일
    d.rectangle([0, 292, W, 345], fill=(40, 42, 46)); d.rectangle([0, 292, W, 296], fill=(70, 74, 80))
    for x in range(0, W, 14): d.rectangle([x, 286, x + 2, 296], fill=(110, 116, 120))
    d.line([0, 288, W, 288], fill=(110, 116, 120))
    for x in range(-20, W + 20, 30): d.rectangle([x, 320, x + 14, 321], fill=(200, 160, 70))
    # 택시
    x0, x1 = a.get("car", [-40, 200]); st = a.get("stop_t")
    if st is None: cxp = x0 + (x1 - x0) * clamp(t / 4.0)
    else: cxp = x0 + (x1 - x0) * eout(t / max(0.1, st))
    cy = 314; c = (200, 160, 70)
    cone = Image.new("L", (W, H), 0); ImageDraw.Draw(cone).polygon([(cxp + 34, cy - 2), (cxp + 150, cy - 14), (cxp + 150, cy + 14), (cxp + 34, cy + 4)], fill=255)
    import numpy as np, fx as FX
    im = FX.dither_blend(im, Image.new("RGB", (W, H), (176, 160, 122)), np.asarray(cone) / 255.0 * 0.35); d = ImageDraw.Draw(im)
    d.rectangle([cxp, cy - 8, cxp + 36, cy + 4], fill=c); d.polygon([(cxp + 7, cy - 8), (cxp + 11, cy - 16), (cxp + 25, cy - 16), (cxp + 30, cy - 8)], fill=c)
    d.rectangle([cxp + 13, cy - 14, cxp + 18, cy - 9], fill=(40, 44, 78)); d.rectangle([cxp + 20, cy - 14, cxp + 26, cy - 9], fill=(40, 44, 78))
    d.rectangle([cxp + 15, cy - 19, cxp + 22, cy - 16], fill=CREAM)  # 지붕 표시등
    for wx in (cxp + 7, cxp + 28): d.ellipse([wx - 4, cy + 1, wx + 4, cy + 9], fill=INK)
    d.rectangle([cxp + 34, cy - 5, cxp + 36, cy - 2], fill=(250, 230, 150)); d.rectangle([cxp, cy - 5, cxp + 1, cy - 2], fill=RED)
    return im

# ---------------- 산 능선 (계절 변화 + D+ 카운터) ----------------
def ridges(t, a):
    """args: d0=1, d1=49, count=3.0(초), date0="1996-09-18", top="수색", season=true(가을→초겨울)"""
    p = ease((t - 0.3) / a.get("count", 3.0)); s = p if a.get("season", True) else 0
    def mix(c0, c1): return tuple(int(x + (y - x) * s) for x, y in zip(c0, c1))
    im = ui.grad(mix((40, 44, 78), (70, 74, 80)), mix((210, 140, 110), (160, 166, 168))); d = ImageDraw.Draw(im)
    layers = [((130, 30, 26), (110, 116, 120), 210, 34, 3), ((200, 160, 70), (138, 122, 92), 250, 30, 6), ((240, 130, 40), (104, 90, 68), 290, 26, 9), ((80, 90, 50), (48, 42, 34), 325, 20, 12)]
    for c0, c1, by, amp, seed in layers:
        rnd = random.Random(seed); pts = [(0, H)]; tops = []
        for x in range(0, W + 6, 6):
            y = by - abs(math.sin(x / 37 + seed) * amp) - rnd.randint(0, amp // 3); pts.append((x, y)); tops.append((x, y))
        pts.append((W, H)); cc = mix(c0, c1); d.polygon(pts, fill=cc)
        for x, y in tops:  # 나무 점
            if (x // 6 + seed) % 2: d.rectangle([x, y - 3, x + 2, y], fill=tuple(max(0, v - 30) for v in cc))
            if s > 0.75 and (x // 6) % 3 == 0: d.rectangle([x, y - 1, x + 3, y], fill=(232, 224, 196))  # 첫눈
    n = int(round(a.get("d0", 1) + (a.get("d1", 49) - a.get("d0", 1)) * p))
    dt = datetime.date.fromisoformat(a.get("date0", "1996-09-18")) + datetime.timedelta(days=n - a.get("d0", 1))
    lab = f"D+{n}"
    big = Image.new("RGBA", (int(FB22.getlength(lab)) + 4, 30), (0, 0, 0, 0)); bd = ImageDraw.Draw(big)
    bd.text((2, 2), lab, font=FB22, fill=INK, fontmode="1"); bd.text((0, 0), lab, font=FB22, fill=CREAM, fontmode="1")
    big = big.resize((big.width * 2, big.height * 2), Image.NEAREST); im.paste(big, ((W - big.width) // 2, 112), big); d = ImageDraw.Draw(im)
    ds = f"{dt.year}.{dt.month}.{dt.day}"; center_text(d, 176, ds, GOLD, FB11)
    if a.get("top"): center_text(d, 98, a["top"], CREAM, FB11)
    return im

# ---------------- 국화 + 조용한 글 ----------------
def chrysanthemum(d, cx, cy, r):
    for layer, (rr, c) in enumerate(((r, (210, 212, 206)), (r * 0.72, (232, 224, 196)), (r * 0.45, (240, 232, 206)))):
        n = 22 - layer * 5
        for k in range(n):
            ang = 2 * math.pi * k / n + layer * 0.3
            ex, ey = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr * 0.8
            d.line([cx, cy, ex, ey], fill=(160, 166, 168), width=4); d.line([cx, cy, ex, ey], fill=c, width=2)
    d.ellipse([cx - r * 0.18, cy - r * 0.15, cx + r * 0.18, cy + r * 0.15], fill=(200, 160, 70))

def memorial(t, a):
    """흰 국화 한 송이 + 글줄이 차례로 조용히. args: lines=["군인 11명", ...], top="", foot(맨 아래 작은 글), gap=0.5(줄 간격 초), flower=true"""
    im = ui.grad((16, 18, 12), (30, 34, 22)); d = ImageDraw.Draw(im)
    if a.get("top"): center_text(d, 100, a["top"], (160, 166, 168), FB11)
    fy = 150 if a.get("lines") else 200
    if a.get("flower", True):
        L = 52 if a.get("lines") else 120  # 글줄이 있으면 줄기를 짧게
        d.line([135, fy + 20, 132, fy + L], fill=(62, 70, 40), width=3)
        d.polygon([(133, fy + L * 0.55), (113, fy + L * 0.45), (119, fy + L * 0.6)], fill=(62, 70, 40))
        d.polygon([(133, fy + L * 0.8), (155, fy + L * 0.7), (149, fy + L * 0.85)], fill=(62, 70, 40))
        chrysanthemum(d, 135, fy, 30)
    import numpy as np, fx as FX
    for i, s in enumerate(a.get("lines", [])):
        v = clamp((t - 0.6 - i * a.get("gap", 0.5)) / 0.6)
        if v <= 0: continue
        lay = Image.new("RGB", (W, H), INK); ld = ImageDraw.Draw(lay); y = 232 + i * 22
        ui.ktext(ld, ((W - FB11.getlength(s)) / 2, y), s, CREAM, FB11, None)
        m = np.zeros((H, W)); m[y - 2:y + 16, :] = v
        txt = np.asarray(lay).sum(2) > 60
        im = FX.dither_blend(im, lay, m * txt); d = ImageDraw.Draw(im)
    if a.get("foot") and t > 0.6 + len(a.get("lines", [])) * a.get("gap", 0.5): center_text(d, 334, a["foot"], (110, 116, 120), ui.F11)
    return im

KIT = {
    "tide": (tide, [], set(), "바다 단면 물높이 애니(수로·갯벌·해안). args: levels[[초,0~1]], ship, ship_x, range_text, flat_text, tag"),
    "clock": (clock, [], set(), "아날로그 시계 시간 흐름 + 물높이 곡선. args: from, to, count, top, sub, graph"),
    "nightcoast": (nightcoast, [], set(), "밤 해안 도로 택시(전조등). args: car[x0,x1], stop_t, sub(좌초 잠수함 실루엣), sub_t, mark"),
    "ridges": (ridges, [], set(), "산 능선 가을→초겨울 + D+ 카운터·날짜. args: d0, d1, count, date0, top, season"),
    "memorial": (memorial, [], set(), "흰 국화 + 글줄이 조용히 나타남(추모). args: lines[], top, foot, gap, flower"),
}
