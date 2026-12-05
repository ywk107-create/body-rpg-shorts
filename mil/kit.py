"""범용 장면 — 명세서 beat의 "args"로 내용을 바꿔 여러 편에서 재사용한다.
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
    """args: flips=3(넘어가는 장 수), day=18(동그라미 칠 날), note="전역", month="11월" """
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
    "bignum": (bignum, [], set(), "큰 숫자 카운트업. args: value, start, unit, prefix, top, sub, color, count, bg"),
    "bars": (bars, [], set(), "가로 막대그래프. args: items[{label,value,color,hi,dim}], unit, max, sort, footnote"),
    "calendar": (calendar, [], set(), "막사 벽 달력 넘김 + 날짜 동그라미. args: flips, day, note, month_index"),
    "stamp": (stamp, [], set(), "문서에 도장 쾅. args: doc, lines[], stamp, at, color"),
}
