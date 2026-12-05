"""범용 장면 — 대본 beat의 "args"로 내용을 바꿔 여러 편에서 재사용한다.
모든 함수: f(t, a) → 270x480 RGB.  a = beat["args"] (dict)
화면 배치: 위 0~90 시리즈 태그·챕터 제목 / 본문 95~345 / 자막 356~385 / 그 아래는 플랫폼 UI에 가려짐."""
import math, random
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, HUD, CYAN, OLV, F11, FB11, FB22

COL = {"gold": GOLD, "red": RED, "cyan": CYAN, "hud": HUD, "cream": CREAM, "olive": (124, 136, 78), "gray": (110, 116, 120)}
DIM = (62, 70, 40)
def clamp(x, a=0, b=1): return max(a, min(b, x))
def eout(p): p = clamp(p); return 1 - (1 - p) ** 3
def ease(p): p = clamp(p); return p * p * (3 - 2 * p)
def col(name, default=GOLD): return COL.get(name, default) if isinstance(name, str) else tuple(name or default)

def center_text(d, y, s, fill=CREAM, font=FB11):
    ui.ktext(d, ((W - font.getlength(s)) / 2, y), s, fill, font)

def fmt(v):
    return f"{v:.0f}" if abs(v - round(v)) < 1e-6 else f"{v:.1f}"

# ---------------- 가로 막대 그래프 ----------------
def bars(t, a):
    """args: items=[{label, value, color?, hi?, dim?, note?(막대 아래 작은 글씨)}], unit="개월", max=값(생략 시 최대값×1.15),
             sort=true(시작 순서 → 큰 순으로 재정렬), sort_at=1.4, stagger=0.25, footnote="2026.12 기준", bg="grid|dark"
    hi: 깜빡이는 테두리 + ◀ 표시 / dim: 어둡게(비교 기준값)"""
    im = ui.bg_grid() if a.get("bg", "grid") == "grid" else ui.grad((14, 16, 30), (30, 34, 22)); d = ImageDraw.Draw(im)
    items = a["items"]; n = len(items); unit = a.get("unit", "")
    vmax = a.get("max") or max(i["value"] for i in items) * 1.15
    row = min(52, 226 / n); top = 104 + (226 - n * row) / 2; bh = max(10, min(18, int(row * 0.45)))  # 본문 영역 세로 가운데
    x0, x1 = 96, 226
    order = list(range(n))
    if a.get("sort"):
        srt = sorted(range(n), key=lambda k: -items[k]["value"]); p = ease((t - a.get("sort_at", 1.4)) / 0.8)
        pos = {k: order.index(k) * (1 - p) + srt.index(k) * p for k in range(n)}
    else: pos = {k: k for k in range(n)}
    st = a.get("stagger", 0.25)
    for k, it in enumerate(items):
        y = top + pos[k] * row + (row - bh) / 2
        g = eout((t - 0.15 - k * st) / 0.7)
        c = DIM if it.get("dim") else col(it.get("color"), GOLD)
        lc = (110, 116, 120) if it.get("dim") else CREAM
        lab = it["label"]; font = FB11
        ui.ktext(d, (x0 - 6 - font.getlength(lab), y + bh / 2 - 6), lab, lc, font)
        w = (x1 - x0) * it["value"] / vmax * g
        d.rectangle([x0, y, x0 + w, y + bh], fill=c)
        for s in range(int(x0) + 6, int(x0 + w), 6): d.line([s, y + 1, s, y + bh - 1], fill=tuple(max(0, v - 28) for v in c))  # 눈금 질감
        d.line([x0, y, x0 + w, y], fill=tuple(min(255, v + 40) for v in c))
        if g > 0.05:
            ui.ktext(d, (x0 + w + 5, y + bh / 2 - 6), fmt(it["value"] * g) + unit, lc if it.get("dim") else c, FB11)
        if it.get("note") and g >= 1:  # 막대 아래 작은 보충 설명
            ui.ktext(d, (x0, y + bh + 3), it["note"], c, F11)
        if it.get("hi") and g >= 1 and int(t * 4) % 2:
            d.rectangle([x0 - 2, y - 2, x0 + w + 2, y + bh + 2], outline=CREAM)
            tx = min(W - 10, x0 + w + 8 + FB11.getlength(fmt(it["value"]) + unit) + 4)
            d.polygon([(tx, y + bh / 2), (tx + 6, y + bh / 2 - 4), (tx + 6, y + bh / 2 + 4)], fill=CREAM)
    d.line([x0, top - 4, x0, top + n * row], fill=(110, 116, 120))
    if a.get("footnote"): ui.ktext(d, (W - 10 - F11.getlength(a["footnote"]), 336), a["footnote"], (152, 162, 100), F11)
    return im

# ---------------- 벽 달력 ----------------
def calendar(t, a):
    """args: flips=3(넘어가는 장 수), day=18(동그라미 칠 날), note="전역", month="11월"
       또는 seq=[{month:"1950.9", day:15, first:5(1일 요일, 일=0), days:30, note:"9.15"}...], page_t=1.4 → 장마다 날짜 표시 후 넘김"""
    if a.get("seq"): return calendar_seq(t, a)
    im = ui.grad((74, 64, 50), (48, 42, 34)); d = ImageDraw.Draw(im)
    for y in range(100, 350, 18): d.line([0, y, W, y], fill=(62, 54, 42))  # 막사 벽 판자
    cx0, cy0, cx1, cy1 = 45, 112, 225, 318
    d.rectangle([cx0 + 3, cy0 + 4, cx1 + 3, cy1 + 4], fill=(30, 26, 20))
    flips = a.get("flips", 3); fl_t = 0.35; done = min(flips, int(t / fl_t)); fp = (t % fl_t) / fl_t if done < flips else 1
    months = a.get("months") or [f"{m}월" for m in range(1, 13)]
    mi = (a.get("month_index", 10) - flips + done) % len(months)

    def page(dd, label):
        dd.rectangle([cx0, cy0, cx1, cy1], fill=CREAM); dd.rectangle([cx0, cy0, cx1, cy0 + 28], fill=RED)
        ui.ktext(dd, ((cx0 + cx1) / 2 - FB22.getlength(label) / 2, cy0 + 3), label, CREAM, FB22)
        for r in range(5):
            for c in range(7):
                n = r * 7 + c + 1
                if n > 30: continue
                x = cx0 + 10 + c * 24; y = cy0 + 40 + r * 32
                ui.ktext(dd, (x, y), str(n), RED if c == 0 else INK, F11, None)
    page(d, months[mi])
    if done < flips:  # 위로 넘어가는 장
        h = int((cy1 - cy0) * (1 - ease(fp)))
        if h > 2:
            d.rectangle([cx0, cy0, cx1, cy0 + h], fill=(220, 212, 186)); d.line([cx0, cy0 + h, cx1, cy0 + h], fill=(176, 160, 122), width=2)
    for x in (cx0 + 30, cx1 - 30): d.ellipse([x - 4, cy0 - 6, x + 4, cy0 + 2], fill=(110, 116, 120))  # 고리
    day = a.get("day")
    if day and t > flips * fl_t + 0.2:
        r_, c_ = divmod(day - 1, 7); x = cx0 + 10 + c_ * 24 + 5; y = cy0 + 40 + r_ * 32 + 5
        p = eout((t - flips * fl_t - 0.2) / 0.5); pts = []
        for k in range(int(28 * p) + 1):
            ang = -math.pi / 2 + k / 28 * math.pi * 2.15; pts.append((x + math.cos(ang) * 12, y + math.sin(ang) * 10))
        if len(pts) > 1: d.line(pts, fill=RED, width=2)
        if p >= 1 and a.get("note"): ui.callout(d, (x + 12, y), (W - 6, cy0 - 26), a["note"], RED)
    return im

def calendar_seq(t, a):
    """여러 달을 차례로: 각 장에서 날짜에 동그라미 → 위쪽 띠에 날짜 칩이 쌓임 → 다음 장으로 넘김"""
    im = ui.grad((74, 64, 50), (48, 42, 34)); d = ImageDraw.Draw(im)
    for y in range(100, 350, 18): d.line([0, y, W, y], fill=(62, 54, 42))
    cx0, cy0, cx1, cy1 = 45, 130, 225, 330
    seq = a["seq"]; pt = a.get("page_t", 1.4); i = min(len(seq) - 1, int(max(0, t - 0.2) / pt)); lt = max(0, t - 0.2) - i * pt
    d.rectangle([cx0 + 3, cy0 + 4, cx1 + 3, cy1 + 4], fill=(30, 26, 20))
    pg = seq[i]; first = pg.get("first", 0); nd = pg.get("days", 30); rows = (first + nd + 6) // 7; rh = 160 / rows
    d.rectangle([cx0, cy0, cx1, cy1], fill=CREAM); d.rectangle([cx0, cy0, cx1, cy0 + 28], fill=RED)
    ui.ktext(d, ((cx0 + cx1) / 2 - FB22.getlength(pg["month"]) / 2, cy0 + 3), pg["month"], CREAM, FB22)
    for k, wd in enumerate("일월화수목금토"): ui.ktext(d, (cx0 + 10 + k * 24, cy0 + 30), wd, RED if k == 0 else (110, 116, 120), F11, None)
    for n in range(1, nd + 1):
        r_, c_ = divmod(first + n - 1, 7)
        ui.ktext(d, (cx0 + 10 + c_ * 24, cy0 + 44 + r_ * rh), str(n), RED if c_ == 0 else INK, F11, None)
    for x in (cx0 + 30, cx1 - 30): d.ellipse([x - 4, cy0 - 6, x + 4, cy0 + 2], fill=(110, 116, 120))
    def mark(j, p):
        r_, c_ = divmod(seq[j].get("first", 0) + seq[j]["day"] - 1, 7); x = cx0 + 10 + c_ * 24 + 5; y = cy0 + 44 + r_ * rh + 5
        pts = [(x + math.cos(-math.pi / 2 + k / 28 * math.pi * 2.15) * 12, y + math.sin(-math.pi / 2 + k / 28 * math.pi * 2.15) * 10) for k in range(int(28 * p) + 1)]
        if len(pts) > 1: d.line(pts, fill=RED, width=2)
    mark(i, eout((lt - 0.15) / 0.5))
    nxt = lt > pt - 0.35 and i < len(seq) - 1  # 넘어가는 장
    if nxt:
        h = int((cy1 - cy0) * ease((lt - (pt - 0.35)) / 0.35))
        d.rectangle([cx0, cy0, cx1, cy0 + h], fill=(220, 212, 186)); d.line([cx0, cy0 + h, cx1, cy0 + h], fill=(176, 160, 122), width=2)
    chips = [s for j, s in enumerate(seq) if j < i or (j == i and lt > 0.65)]  # 위쪽 띠
    ws = [FB11.getlength(s.get("note", "")) + 16 for s in chips]; x = (W - sum(ws)) / 2
    for s, w_ in zip(chips, ws): ui.chip(d, (x, 104), s.get("note", ""), GOLD); x += w_
    return im

# ---------------- 도장 쾅 ----------------
def stamp(t, a):
    """args: doc="전역증"(문서 제목), lines=["성명 ○○○", ...], stamp="전역", at=0.8(찍히는 시각), color="red" """
    im = ui.grad((46, 52, 32), (30, 34, 22)); d = ImageDraw.Draw(im)
    px0, py0, px1, py1 = 40, 108, 230, 332
    d.rectangle([px0 + 4, py0 + 5, px1 + 4, py1 + 5], fill=INK); d.rectangle([px0, py0, px1, py1], fill=(232, 224, 196))
    d.rectangle([px0 + 6, py0 + 6, px1 - 6, py1 - 6], outline=(176, 160, 122))
    doc = a.get("doc", "")
    if doc: ui.ktext(d, ((px0 + px1) / 2 - FB22.getlength(doc) / 2, py0 + 16), doc, INK, FB22, None)
    for i, s in enumerate(a.get("lines", [])):
        ui.ktext(d, (px0 + 18, py0 + 60 + i * 20), s, (74, 64, 50), F11, None)
        d.line([px0 + 18, py0 + 74 + i * 20, px1 - 18, py0 + 74 + i * 20], fill=(210, 200, 170))
    at = a.get("at", 0.8); c = col(a.get("color", "red"), RED); s = a.get("stamp", "")
    if t >= at - 0.25:
        p = clamp((t - (at - 0.25)) / 0.25)  # 위에서 내려옴 → 찍힘
        sz = int(96 * (1.6 - 0.6 * ease(p)))
        st = Image.new("RGBA", (96, 96), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.ellipse([4, 4, 91, 91], outline=c, width=4); sd.ellipse([12, 12, 83, 83], outline=c, width=1)
        sd.text((48 - FB22.getlength(s) / 2, 36), s, font=FB22, fill=c, fontmode="1")
        st = st.rotate(-14, Image.NEAREST).resize((sz, sz), Image.NEAREST)
        if p < 1:
            a_ = st.split()[3].point(lambda v: v * (0.35 + 0.4 * p)); st.putalpha(a_)
        cx, cy = 150, 250
        im.paste(st, (int(cx - sz / 2), int(cy - sz / 2)), st)
    return im

# ---------------- 실제 해안선 지도 ----------------
import json, os
_LAND = None
def land():
    global _LAND
    if _LAND is None:
        d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "korea_land.json")))
        _LAND = [(p, (min(x for x, _ in p), min(y for _, y in p), max(x for x, _ in p), max(y for _, y in p))) for p in d["polys"]]
    return _LAND

SEA_TOP, SEA_BOT = (16, 24, 40), (26, 42, 62)
LAND_C, COAST_C, GRID_C = (62, 70, 40), (124, 136, 78), (30, 44, 66)

def projector(view):
    """view=[서경, 남위, 동경, 북위] → 본문 영역(가로 270, 세로 95~345)에 맞춤. 등장방형 + cos(위도) 보정"""
    x0, y0, x1, y1 = view; k = math.cos(math.radians((y0 + y1) / 2))
    s = min(250 / ((x1 - x0) * k), 230 / (y1 - y0)); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return (lambda lon, lat: (135 + (lon - cx) * k * s, 220 - (lat - cy) * s)), s * k / 111.32  # px/km

def lerp_view(a, b, p):
    """줌 보간: 크기는 로그 공간에서 (일정한 속도감)"""
    ca = ((a[0] + a[2]) / 2, (a[1] + a[3]) / 2); cb = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
    wa, wb = a[2] - a[0], b[2] - b[0]; ha, hb = a[3] - a[1], b[3] - b[1]
    w = wa * (wb / wa) ** p; h = ha * (hb / ha) ** p; c = (ca[0] + (cb[0] - ca[0]) * p, ca[1] + (cb[1] - ca[1]) * p)
    return [c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2]

def path_pts(pr, pts, prog):
    """경위도 점 목록 → 화면 좌표, prog(0~1)만큼 잘라냄"""
    xy = [pr(*p) for p in pts]; seg = [math.dist(xy[i], xy[i + 1]) for i in range(len(xy) - 1)]
    L = sum(seg) * clamp(prog); out = [xy[0]]
    for i, sl in enumerate(seg):
        if L <= 0: break
        u = min(1, L / sl) if sl else 1; a, b = xy[i], xy[i + 1]
        out.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)); L -= sl
    return out

def dashed(d, pts, col, on=4, off=3, width=1):
    acc = 0
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.dist(a, b)))
        for i in range(n):
            if (acc + i) % (on + off) < on:
                x = round(a[0] + (b[0] - a[0]) * i / n); y = round(a[1] + (b[1] - a[1]) * i / n)
                d.rectangle([x, y, x + width - 1, y + width - 1], fill=col)
        acc += n

def ship(d, x, y, c=CREAM):
    d.polygon([(x - 6, y), (x + 6, y), (x + 4, y + 3), (x - 4, y + 3)], fill=c); d.rectangle([x - 2, y - 3, x + 2, y], fill=c)

def geomap(t, a):
    """args: view=[서,남,동,북], from=[...](줌 시작 화면), zoom=[t0,t1],
       pins=[{at:[경,위], text, color, t}], places=[{at, text}](작은 지명),
       routes=[{pts:[[경,위]...], t0, t1, color, ship:true, text}], rulers=[{a, b, text, t0, t1, color}],
       lines=[{pts, text, at(라벨 위치), color, t0, t1}](점선 경계선 등), footnote,
       areas=[{pts, color, alpha, t0, t1, text, at}](영역 칠하기), scatter=[{at, n, r_km, dir:[도,도](동=0·북=90), t0, t1, color, text, label_at}](점 퍼짐)"""
    view = a["view"]
    if a.get("from"):
        z0, z1 = a.get("zoom", [0.2, 1.6]); view = lerp_view(a["from"], view, ease((t - z0) / (z1 - z0)))
    pr, pxkm = projector(view)
    im = ui.grad(SEA_TOP, SEA_BOT); d = ImageDraw.Draw(im)
    g = 0.5 if view[2] - view[0] > 2 else 0.1  # 경위도 격자
    lon = math.floor(view[0] / g) * g
    while lon < view[2] + 2:
        x = pr(lon, 0)[0]; d.line([x, 0, x, H], fill=GRID_C); lon += g
    lat = math.floor(view[1] / g) * g
    while lat < view[3] + 2:
        y = pr(0, lat)[1]; d.line([0, y, W, y], fill=GRID_C); lat += g
    vx0, vy0 = view[0] - (view[2] - view[0]), view[1] - (view[3] - view[1]); vx1, vy1 = view[2] + (view[2] - view[0]), view[3] + (view[3] - view[1])
    for poly, (bx0, by0, bx1, by1) in land():
        if bx1 < vx0 or bx0 > vx1 or by1 < vy0 or by0 > vy1: continue
        xy = [pr(x, y) for x, y in poly]
        if len(xy) > 2: d.polygon(xy, fill=LAND_C, outline=COAST_C)
    for ar in a.get("areas", []):  # 영역 칠하기(디더 반투명) + 테두리 점선
        p = clamp((t - ar.get("t0", 0)) / max(0.01, ar.get("t1", 0.8) - ar.get("t0", 0)))
        if p <= 0: continue
        import numpy as np, fx as FX
        c = col(ar.get("color", "gold")); m = Image.new("L", (W, H), 0); xy = [pr(*q) for q in ar["pts"]]
        ImageDraw.Draw(m).polygon(xy, fill=255)
        im = FX.dither_blend(im, Image.new("RGB", (W, H), c), np.asarray(m) / 255.0 * ar.get("alpha", 0.45) * p); d = ImageDraw.Draw(im)
        dashed(d, xy + [xy[0]], c, 3, 2, 1)
        if p >= 1 and ar.get("text"):
            x, y = pr(*ar.get("at", ar["pts"][0])); ui.chip(d, (x, y), ar["text"], c)
    for sc in a.get("scatter", []):  # 한 점에서 여러 점이 흩어짐
        p = eout((t - sc.get("t0", 0.3)) / max(0.01, sc.get("t1", 2.4) - sc.get("t0", 0.3)))
        if p <= 0: continue
        rnd = random.Random(sc.get("seed", 5)); lon0, lat0 = sc["at"]; c = col(sc.get("color", "red"))
        a0, a1 = sc.get("dir", [0, 360]); rk = sc.get("r_km", 10); kx = 111.32 * math.cos(math.radians(lat0))
        for i in range(sc.get("n", 10)):
            ang = math.radians(rnd.uniform(a0, a1)); dist = rk * (0.25 + 0.75 * math.sqrt(rnd.random())) * p
            x, y = pr(lon0 + math.cos(ang) * dist / kx, lat0 + math.sin(ang) * dist / 111.32)
            d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=INK); d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=c)
        if p >= 1 and sc.get("text"):
            x, y = pr(*sc.get("label_at", sc["at"])); ui.chip(d, (x, y), sc["text"], c)
    for pl in a.get("places", []):
        x, y = pr(*pl["at"]); ui.ktext(d, (x - F11.getlength(pl["text"]) / 2, y - 6), pl["text"], (152, 162, 100), F11)
    for ln in a.get("lines", []):
        p = clamp((t - ln.get("t0", 0)) / max(0.01, ln.get("t1", 0.01) - ln.get("t0", 0)))
        if p <= 0: continue
        c = col(ln.get("color", "red")); dashed(d, path_pts(pr, ln["pts"], p), c, 5, 3, 2)
        if p >= 1 and ln.get("text"):
            x, y = pr(*ln.get("at", ln["pts"][0])); ui.chip(d, (x, y), ln["text"], c)
    for rt in a.get("routes", []):
        p = ease((t - rt.get("t0", 0.3)) / max(0.01, rt.get("t1", 2.0) - rt.get("t0", 0.3)))
        if p <= 0: continue
        pts = path_pts(pr, rt["pts"], p); c = col(rt.get("color", "gold"))
        dashed(d, pts, c, 2, 3, 2)
        if rt.get("ship"): ship(d, *pts[-1], c)
        if p >= 1 and rt.get("text"):
            x, y = pr(*rt.get("at", rt["pts"][len(rt["pts"]) // 2])); ui.chip(d, (x, y), rt["text"], c)
    for ru in a.get("rulers", []):
        p = eout((t - ru.get("t0", 0.5)) / max(0.01, ru.get("t1", 1.5) - ru.get("t0", 0.5)))
        if p <= 0: continue
        (ax, ay), (bx, by) = pr(*ru["a"]), pr(*ru["b"]); ex, ey = ax + (bx - ax) * p, ay + (by - ay) * p
        c = col(ru.get("color", "cyan")); nx, ny = -(by - ay), bx - ax; nl = math.hypot(nx, ny) or 1; nx, ny = nx / nl * 4, ny / nl * 4
        d.line([ax, ay, ex, ey], fill=INK, width=4); d.line([ax, ay, ex, ey], fill=c, width=2)
        for (px, py) in ((ax, ay), (ex, ey)): d.line([px - nx, py - ny, px + nx, py + ny], fill=c, width=2)
        if p >= 1 and ru.get("text"):
            off = ru.get("label_dx", 8); ui.chip(d, ((ax + bx) / 2 + off, (ay + by) / 2 - 8), ru["text"], c)
    for pn in a.get("pins", []):
        if t < pn.get("t", 0): continue
        x, y = pr(*pn["at"]); c = col(pn.get("color", "red")); age = t - pn.get("t", 0)
        r = 4 + (age * 10) % 8
        if age < 2.5: d.ellipse([x - r, y - r, x + r, y + r], outline=c)
        d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=c); d.point((x, y), fill=CREAM)
        if pn.get("text"):
            dx = pn.get("dx", 8); ui.chip(d, (x + dx if dx >= 0 else x + dx - FB11.getlength(pn["text"]) - 12, y - 8), pn["text"], c)
    if a.get("scale_km"):  # 축척 막대
        L = a["scale_km"] * pxkm; d.line([14, 338, 14 + L, 338], fill=CREAM, width=2)
        for x in (14, 14 + L): d.line([x, 334, x, 341], fill=CREAM)
        ui.ktext(d, (18 + L, 332), f"{a['scale_km']}km", CREAM, F11)
    if a.get("footnote"): ui.ktext(d, (W - 10 - F11.getlength(a["footnote"]), 336), a["footnote"], (152, 162, 100), F11)
    return im

# ---------------- 바다 풍경 ----------------
def seascape(t, a):
    """args: kind="horizon|cliffs|beach", fog=true(안개 걷힘), text(먼 산 라벨), time="day|dusk" """
    kind = a.get("kind", "horizon"); dusk = a.get("time") == "dusk"
    im = ui.grad((70, 66, 112), (210, 140, 110)) if dusk else ui.grad((40, 90, 150), (150, 196, 220)); d = ImageDraw.Draw(im)
    hz = 250
    if kind == "horizon":  # 수평선 너머 먼 능선
        rnd = random.Random(7); pts = [(0, hz)]
        for x in range(0, W + 6, 6): pts.append((x, hz - 10 - abs(math.sin(x / 33 + 1.3)) * 18 - rnd.randint(0, 4)))
        pts.append((W, hz)); d.polygon(pts, fill=(96, 110, 128) if not dusk else (90, 80, 120))
    d.rectangle([0, hz, W, H], fill=(28, 70, 110) if not dusk else (40, 44, 78))
    for k in range(40):  # 물결 반짝임
        r = random.Random(k); x = (r.uniform(0, W) + t * r.uniform(4, 10)) % W; y = r.uniform(hz + 4, 345)
        if (k + int(t * 3)) % 3: d.line([x, y, x + r.randint(3, 8), y], fill=(110, 160, 200) if not dusk else (120, 96, 140))
    if kind == "cliffs":  # 해식 기둥(두무진 같은 바위 절벽)
        shade = [(196, 180, 140), (176, 160, 122), (138, 122, 92), (104, 90, 68), (74, 64, 50)]
        for i, (cx, w, h) in enumerate(((-4, 70, 175), (58, 26, 120), (92, 38, 150), (134, 20, 85), (178, 46, 135), (236, 50, 165))):
            r = random.Random(30 + i); top = hz + 40 - h; base = hz + 52
            for y in range(int(top), base):  # 가로줄 단위로 쌓아 울퉁불퉁한 바위 기둥
                u = (y - top) / h; ww = w * (0.55 + 0.45 * min(1, u * 1.6)) * (0.9 + 0.1 * math.sin(y / 5 + i))
                jl = r.randint(-1, 1); x0 = cx + (w - ww) / 2 + jl; x1 = x0 + ww
                if (y // 3 + i) % 4 == 0: x0 += 2; x1 -= 2  # 지층 홈
                for x in range(int(x0), int(x1) + 1):
                    v = (x - x0) / max(1, ww); k = 0 if v < 0.15 else 1 if v < 0.4 else 2 if v < 0.75 else 3
                    if (y // 3) % 4 == 0: k = min(4, k + 1)
                    d.point((x, y), fill=shade[k])
            for k in range(int(w * 0.5)):  # 꼭대기 풀
                gx = cx + w * 0.25 + r.uniform(0, w * 0.5); d.rectangle([gx, top - 1, gx + 1, top + r.randint(0, 2)], fill=(80, 90, 50))
            d.line([cx - 2, base, cx + w + 2, base], fill=(232, 224, 196))  # 파도 거품
    if kind == "beach":  # 넓고 단단한 모래 해변
        d.polygon([(150, hz), (W, hz - 26), (W, hz)], fill=(62, 70, 40))  # 먼 곶
        d.polygon([(0, 300), (W, 270), (W, H), (0, H)], fill=(200, 176, 120))
        for k in range(0, W, 2):  # 밀려드는 거품
            y = 300 - k * 30 / W + 3 * math.sin(k / 9 + t * 2.4)
            if (k // 2 + int(t * 6)) % 5: d.point((k, y), fill=(232, 224, 196))
        for k in range(30):
            r = random.Random(100 + k); d.point((r.uniform(0, W), r.uniform(300, 345)), fill=(176, 160, 122))
    if kind == "fleet":  # 새벽 바다의 함대 실루엣 + 왼쪽 섬
        pts = [(0, hz + 4)] + [(x, hz - 34 * math.sin(math.pi * x / 110) ** 0.6 - (3 if x % 12 < 6 else 0)) for x in range(0, 111, 4)] + [(110, hz + 4)]
        d.polygon(pts, fill=(46, 52, 32) if not dusk else (40, 44, 46))
        rnd = random.Random(11); n = a.get("n", 18)
        for k in range(n):
            depth = rnd.random(); y = hz + 3 + depth * 70; s = 0.6 + depth * 1.6
            x = (rnd.uniform(90, 330) - t * (3 + depth * 6)) % 300 - 15
            L = 26 * s; hh = 4 * s; c = (40, 42, 46) if depth > 0.4 else (70, 74, 80)
            d.polygon([(x, y), (x + L, y), (x + L - 3 * s, y + hh), (x + 3 * s, y + hh)], fill=c)
            d.rectangle([x + L * 0.35, y - 4 * s, x + L * 0.6, y], fill=c); d.rectangle([x + L * 0.45, y - 8 * s, x + L * 0.5, y - 4 * s], fill=c)
        if a.get("island_text") and t > 0.8: ui.callout(d, (55, hz - 28), (20, 140), a["island_text"], GOLD)
    if a.get("fog", kind == "horizon"):  # 안개가 걷히며 드러남
        import numpy as np, fx as FX
        y = np.arange(H)[:, None]; alpha = np.clip(1 - (t - 0.3) / 1.6, 0, 1) * np.clip(1 - abs(y - hz + 20) / 120, 0, 1) * np.ones((1, W))
        im = FX.dither_blend(im, Image.new("RGB", (W, H), (200, 206, 210)), alpha); d = ImageDraw.Draw(im)
    if a.get("text") and t > 1.9: ui.callout(d, (150, hz - 22), (180, 150), a["text"], GOLD)
    return im

# ---------------- 큰 숫자 카운터 ----------------
def bignum(t, a):
    """args: value=548, start=0, unit="일", prefix="약 ", top="육군 18개월", sub="", color="gold", count=1.4(초), bg="grid|dark|sky" """
    bg = a.get("bg", "grid")
    im = ui.bg_grid() if bg == "grid" else ui.grad((24, 26, 46), (70, 66, 112)) if bg == "sky" else ui.grad((14, 16, 30), (30, 34, 22))
    d = ImageDraw.Draw(im); c = col(a.get("color", "gold"))
    v0, v1 = a.get("start", 0), a["value"]; p = eout((t - 0.2) / a.get("count", 1.4))
    v = v0 + (v1 - v0) * p
    if a.get("top"): center_text(d, 150, a["top"], CREAM, FB11)
    s = f"{a.get('prefix', '')}{v:,.0f}{a.get('unit', '')}"
    big = Image.new("RGBA", (int(FB22.getlength(s)) + 4, 30), (0, 0, 0, 0)); bd = ImageDraw.Draw(big)
    bd.text((2, 2), s, font=FB22, fill=INK, fontmode="1"); bd.text((0, 0), s, font=FB22, fill=c, fontmode="1")
    big = big.resize((big.width * 2, big.height * 2), Image.NEAREST)  # 44px 픽셀 숫자
    im.paste(big, ((W - big.width) // 2, 190), big)
    if p >= 1:
        if int(t * 4) % 2: d.rectangle([(W - big.width) // 2 - 6, 186, (W + big.width) // 2 + 6, 190 + big.height], outline=c)
        if a.get("sub"): center_text(d, 262, a["sub"], (152, 162, 100), F11)
    return im

KIT = {
    "geomap": (geomap, [], set(), "실제 해안선 지도(Natural Earth). args: view, from+zoom(줌인), pins, places, routes(ship), rulers, lines(점선 경계), areas(영역 칠하기), scatter(점 퍼짐), scale_km, footnote"),
    "seascape": (seascape, [], set(), "바다 풍경. args: kind=horizon(먼 능선+안개 걷힘)|cliffs(바위 절벽)|beach(모래 해변)|fleet(함대 실루엣+섬, n, island_text), text, time=day|dusk"),
    "bignum": (bignum, [], set(), "큰 숫자 카운트업. args: value, start, unit, prefix, top, sub, color, count, bg"),
    "bars": (bars, [], set(), "가로 막대그래프. args: items[{label,value,color,hi,dim}], unit, max, sort, footnote"),
    "calendar": (calendar, [], set(), "막사 벽 달력 넘김 + 날짜 동그라미. args: flips, day, note, month_index | seq[{month,day,first,days,note}], page_t(여러 달 차례로)"),
    "stamp": (stamp, [], set(), "문서에 도장 쾅. args: doc, lines[], stamp, at, color"),
}
