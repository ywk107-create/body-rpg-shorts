"""41편 땅굴(tunnel·tunnelsize·depths)·42편 계급장(insignia). f(t, a) → 270x480 RGB
화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
땅굴: 개략 단면도(실제 축척·위치 아님), 사람·전투 묘사 없음.
계급장: 군인복제령 별도4 도형을 단순화한 픽셀 도형(실물 재현·군 상징 아님)"""
import math
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD, F11, FB11
from kit import clamp, ease, eout, col, center_text
from kit_23_24 import big, note

SKY0, SKY1 = (70, 98, 120), (128, 150, 160)
DIRT = [(120, 92, 62), (104, 78, 54), (88, 66, 46), (74, 56, 40), (60, 46, 34)]
SILVER, SILVER_D = (214, 220, 226), (130, 138, 148)
GOLD_D = (170, 126, 30)
LEAF = (196, 156, 48)

def chip_c(d, y, s, c=CYAN):
    w = FB11.getlength(s) + 12; ui.chip(d, ((W - w) / 2, y), s, c)

def dashed_v(d, x, y0, y1, c, w=2, on=6, off=4):
    y = y0
    while y < y1:
        d.line([x, y, x, min(y1, y + on)], fill=c, width=w); y += on + off

def ground(d, gy=150, y1=345):
    """하늘 아래 흙 지층"""
    n = len(DIRT); h = (y1 - gy) / n
    for i, c in enumerate(DIRT):
        d.rectangle([0, int(gy + i * h), W, int(gy + (i + 1) * h) + 1], fill=c)
        for k in range(14):  # 자갈 점
            x = (k * 47 + i * 29) % W; y = int(gy + i * h + 6 + (k * 13 % max(1, int(h) - 8)))
            d.rectangle([x, y, x + 2, y + 1], fill=tuple(max(0, v - 18) for v in c))
    d.rectangle([0, gy - 3, W, gy], fill=(74, 104, 58))

def hills(d, gy=150):
    d.polygon([(0, gy), (0, gy - 26), (40, gy - 40), (84, gy - 20), (130, gy - 34), (180, gy - 14), (230, gy - 30), (W, gy - 18), (W, gy)],
              fill=(66, 92, 70))

def man(d, x, y, c=CREAM, s=1.0, stoop=0.0):
    """발 위치 (x,y) 사람(축척 비교용). stoop>0이면 숙인 자세"""
    k = lambda v: int(round(v * s))
    hx = x + k(6) * stoop
    d.ellipse([hx - k(4), y - k(34) + k(8) * stoop, hx + k(4), y - k(26) + k(8) * stoop], fill=c, outline=INK)
    d.line([hx, y - k(26) + k(8) * stoop, x, y - k(12)], fill=c, width=max(2, k(5)))
    d.line([x, y - k(12), x - k(3), y], fill=c, width=max(2, k(3))); d.line([x, y - k(12), x + k(3), y], fill=c, width=max(2, k(3)))

# ---------------- 41편 땅굴 ----------------
def tunnel(t, a):
    """땅속 옆 단면(왼쪽=북, 오른쪽=남). args: mode=cut|steam, dig[t0,t1](왼쪽에서 굴이 뻗음), end(굴 끝 x),
    depth(굴 높이 y, 기본 270), depth_text(자 옆 글), mdl(분계선 x)+mdl_text, cross_text(분계선 넘은 구간 글), cross_t,
    steam_t(지면 수증기), steam_x, north, south, top, foot"""
    mode = a.get("mode", "cut")
    im = ui.grad(SKY0, SKY1); d = ImageDraw.Draw(im)
    gy = 150; hills(d, gy); ground(d, gy)
    ty = a.get("depth", 270); end = a.get("end", 220); mdl = a.get("mdl")
    t0, t1 = a.get("dig", [0, 0])
    p = 1 if t1 <= t0 else eout((t - t0) / (t1 - t0))
    x1 = int(-4 + (end + 4) * p)
    if mode in ("cut", "steam") and x1 > 0:
        d.rectangle([-4, ty - 9, x1, ty + 9], fill=INK)
        d.rectangle([-4, ty - 7, x1 - 2, ty + 7], fill=(36, 30, 26))
        for x in range(4, x1 - 4, 18):  # 버팀목
            d.line([x, ty - 7, x, ty + 7], fill=(120, 84, 48), width=2)
        d.line([-4, ty + 7, x1 - 2, ty + 7], fill=(90, 72, 52), width=1)
    if mdl is not None:
        dashed_v(d, mdl, 120, 340, RED, 2)
        if a.get("mdl_text"): note(d, min(mdl + 5, W - 80), 122, a["mdl_text"], RED)
        ct = a.get("cross_t")
        if ct is not None and t >= ct and x1 > mdl:
            al = ease((t - ct) / 0.5)
            yb = ty + 16
            d.line([mdl, yb, x1, yb], fill=GOLD, width=2)
            d.line([mdl, yb - 4, mdl, yb + 4], fill=GOLD, width=2); d.line([x1, yb - 4, x1, yb + 4], fill=GOLD, width=2)
            if a.get("cross_text") and al > 0.5:
                s = a["cross_text"]; w = FB11.getlength(s) + 12
                ui.chip(d, (max(4, min(W - w - 6, (mdl + x1) / 2 - w / 2)), yb + 8), s, GOLD)
    if a.get("depth_text"):  # 왼쪽 깊이 자
        rx = a.get("ruler_x", 26)
        d.line([rx, gy, rx, ty - 10], fill=CREAM, width=2)
        d.line([rx - 4, gy, rx + 4, gy], fill=CREAM, width=2); d.line([rx - 4, ty - 10, rx + 4, ty - 10], fill=CREAM, width=2)
        note(d, rx + 6, (gy + ty) // 2 - 12, a["depth_text"], CREAM)
    if mode == "steam":
        st = a.get("steam_t", 0.5); sx = a.get("steam_x", 150)
        if t >= st:
            for i in range(6):
                ph = ((t - st) * 0.6 + i / 6) % 1
                y = gy - 4 - ph * 60; x = sx + 8 * math.sin(ph * 6 + i) + (i % 3 - 1) * 6
                r = 3 + ph * 9; c = tuple(int(v) for v in (232 - ph * 40, 232 - ph * 40, 228 - ph * 40))
                if (t - st) * 0.6 + i / 6 > ph:
                    d.ellipse([x - r, y - r, x + r, y + r], fill=c)
            d.rectangle([sx - 6, gy - 3, sx + 6, gy], fill=(52, 42, 32))
    for k, xx, s in (("north", 6, a.get("north", "북")), ("south", W - 6, a.get("south", "남"))):
        if s:
            w = F11.getlength(s); note(d, xx if k == "north" else xx - w - 6, 330, s, CREAM)
    if a.get("top"): chip_c(d, 98, a["top"], a.get("top_color") and col(a["top_color"]) or CYAN)
    if a.get("foot"): note(d, 6, 312 if mdl is None else 296, a["foot"], (190, 190, 176))
    return im

def arch(d, cx, by, wpx, hpx, c=(36, 30, 26)):
    """아치형 굴 단면(아래 가운데 cx,by)"""
    r = wpx / 2
    d.rectangle([cx - r - 3, by - hpx - 3, cx + r + 3, by + 3], fill=INK)
    if hpx < wpx:
        d.rectangle([cx - r, by - hpx, cx + r, by], fill=c); return
    d.rectangle([cx - r, by - hpx + r, cx + r, by], fill=c)
    d.ellipse([cx - r, by - hpx, cx + r, by - hpx + 2 * r], fill=c)

def tunnelsize(t, a):
    """굴 정면 단면 + 사람(키 약 1.7m)으로 크기 비교. args: items[{w,h(m),label,t,color}], top, foot, px(1m당 픽셀)"""
    im = ui.grad((48, 40, 32), (88, 68, 48)); d = ImageDraw.Draw(im)
    for k in range(40):
        x = (k * 53) % W; y = 110 + (k * 37) % 220
        d.rectangle([x, y, x + 2, y + 1], fill=(104, 82, 58))
    items = a.get("items", []); n = max(1, len(items)); px = a.get("px", 52)
    by = 300
    for i, it in enumerate(items):
        st = it.get("t", 0)
        if t < st: continue
        al = eout((t - st) / 0.5)
        cx = W * (i + 1) / (n + 1)
        wpx, hpx = it["w"] * px, it["h"] * px * al
        arch(d, cx, by, wpx, max(4, hpx))
        if al > 0.8:
            stoop = 1.0 if it["h"] < 1.7 else 0.0
            man(d, cx - wpx * 0.15, by, CREAM, s=px * 1.7 / 34 * (0.75 if stoop else 1.0), stoop=stoop)
            # 높이 자
            rx = cx + wpx / 2 + 6
            d.line([rx, by, rx, by - hpx], fill=GOLD, width=2)
            d.line([rx - 3, by - hpx, rx + 3, by - hpx], fill=GOLD, width=2); d.line([rx - 3, by, rx + 3, by], fill=GOLD, width=2)
            s = it.get("label", ""); cc = col(it.get("color"), GOLD)
            w = FB11.getlength(s) + 12; ui.chip(d, (cx - w / 2, by + 10), s, cc)
    d.rectangle([0, by, W, by + 2], fill=(70, 54, 38))
    if a.get("top"): chip_c(d, 98, a["top"])
    if a.get("foot"): note(d, 6, 330, a["foot"], (190, 190, 176))
    return im

def depths(t, a):
    """지면에서 아래로 내려가는 깊이 막대 비교. args: items[{label,depth,text,t,color}], max(m), top, foot"""
    im = ui.grad(SKY0, SKY1); d = ImageDraw.Draw(im)
    gy = 132; ground(d, gy)
    items = a.get("items", []); n = max(1, len(items)); mx = a.get("max", 160)
    y1 = 318; sc = (y1 - gy - 8) / mx
    for i, it in enumerate(items):
        st = it.get("t", 0)
        cx = W * (i + 1) / (n + 1)
        ui.ktext(d, (cx - F11.getlength(it["label"]) / 2, gy - 18), it["label"], CREAM, F11)
        if t < st: continue
        p = eout((t - st) / 0.8)
        dep = it["depth"] * sc * p
        cc = col(it.get("color"), GOLD)
        dashed_v(d, int(cx), gy + 2, int(gy + dep), cc, 2, 4, 3)
        if p > 0.95:
            arch(d, cx, int(gy + dep) + 7, 18, 16)
            s = it.get("text", f"{it['depth']}m"); w = FB11.getlength(s) + 12
            ui.chip(d, (max(3, min(W - w - 4, cx - w / 2)), int(gy + dep) + 12), s, cc)
    if a.get("top"): chip_c(d, 98, a["top"])
    if a.get("foot"): note(d, 6, 330, a["foot"], (190, 190, 176))
    return im

# ---------------- 42편 계급장 ----------------
def wreath(d, cx, by, s, leaf=LEAF):
    """아래 받침(무궁화 표지)을 단순화한 잎 고리"""
    for side in (-1, 1):
        for k in range(3):
            x = cx + side * (4 + k * 3) * s; y = by - (2 + k * 4) * s
            d.ellipse([x - 2 * s, y - 3 * s, x + 2 * s, y + 3 * s], fill=leaf, outline=INK)
    d.ellipse([cx - 3 * s, by - 6 * s, cx + 3 * s, by], fill=SILVER, outline=INK)

def star(d, cx, cy, r, c=SILVER):
    pts = []
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5; rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=c, outline=INK)

def diamond(d, cx, cy, r, c=SILVER):
    d.polygon([(cx, cy - r), (cx + r * 0.62, cy), (cx, cy + r), (cx - r * 0.62, cy)], fill=c, outline=INK)
    d.line([cx - r * 0.62, cy, cx + r * 0.62, cy], fill=INK, width=1)

def leafmark(d, cx, cy, r, c=SILVER):
    """영관 표지를 단순화한 8갈래 잎"""
    for k in range(8):
        ang = k * math.pi / 4
        x, y = cx + r * 0.6 * math.cos(ang), cy + r * 0.6 * math.sin(ang)
        d.ellipse([x - r * 0.32, y - r * 0.32, x + r * 0.32, y + r * 0.32], fill=c, outline=INK)
    d.ellipse([cx - r * 0.3, cy - r * 0.3, cx + r * 0.3, cy + r * 0.3], fill=CREAM, outline=INK)

def chevron(d, cx, cy, w, th, c=GOLD):
    h = w * 0.36
    pts = [(cx - w / 2, cy - h), (cx, cy), (cx + w / 2, cy - h), (cx + w / 2, cy - h + th), (cx, cy + th), (cx - w / 2, cy - h + th)]
    d.polygon(pts, fill=c, outline=INK)

def badge(d, k, cx, cy, s=1.0):
    """계급장 하나(가운데 cx,cy). k: bar1~4 | chev1~3 | chev3s | dia1~3 | wo | leaf1~3 | star1~4 | star5"""
    s2 = max(1, round(s))
    if k.startswith("bar"):
        n = int(k[3]); bw, bh, g = 34 * s, 6 * s, 3 * s
        tot = n * bh + (n - 1) * g; y = cy + tot / 2
        d.rectangle([cx - bw / 2 - 3 * s, cy - (4 * bh + 3 * g) / 2 - 3 * s, cx + bw / 2 + 3 * s, cy + (4 * bh + 3 * g) / 2 + 3 * s],
                    fill=(70, 84, 56), outline=INK)
        for i in range(n):
            yy = y - (i + 1) * bh - i * g
            d.rectangle([cx - bw / 2, yy, cx + bw / 2, yy + bh], fill=(196, 52, 44), outline=INK)
        return
    if k.startswith("chev"):
        n = 3 if k == "chev3s" else int(k[4]); w, th, g = 30 * s, 5 * s, 3 * s
        base = cy + 8 * s
        wreath(d, cx, base + 10 * s, s2)
        for i in range(n):
            chevron(d, cx, base - i * (th + g) - 2 * s, w, th)
        if k == "chev3s":
            star(d, cx, base - n * (th + g) - 10 * s, 5 * s, GOLD)
        return
    n = int(k[-1]) if k[-1].isdigit() else 1
    if k.startswith("star") and n == 5:
        for i in range(5):
            ang = -math.pi / 2 + i * 2 * math.pi / 5
            star(d, cx + 12 * s * math.cos(ang), cy - 2 * s + 12 * s * math.sin(ang), 6 * s)
        wreath(d, cx, cy + 26 * s, s2)
        return
    if k.startswith("star"):
        g = 13 * s; x0 = cx - (n - 1) * g / 2
        for i in range(n): star(d, x0 - 5 * s + i * g, cy, 6.5 * s)
        wreath(d, x0 - 5 * s + (n - 1) * g + 12 * s, cy + 7 * s, s2)
        return
    gold = k == "wo"
    c = GOLD if gold else SILVER
    g = 13 * s
    base = cy + 16 * s
    wreath(d, cx, base + 4 * s, s2, GOLD if gold else LEAF)
    for i in range(n):
        y = base - 8 * s - i * g
        if k.startswith("dia") or gold: diamond(d, cx, y, 7 * s, c)
        else: leafmark(d, cx, y, 7 * s, c)

def insignia(t, a):
    """계급장 격자. args: items[{k,label,t,hi,dim,color}], cols, s(크기), cell_h, y0, top, foot, bg=dark|green.
    k: bar1~4(병) chev1~3·chev3s(부사관, 원사=꺾쇠3+별) wo(준위=금색 다이아1) dia1~3(위관) leaf1~3(영관) star1~4(장성) star5(원수)"""
    im = ui.grad((24, 30, 26), (44, 54, 44)) if a.get("bg", "dark") == "dark" else ui.grad((40, 60, 40), (70, 90, 60))
    d = ImageDraw.Draw(im)
    items = a.get("items", []); cols = a.get("cols", min(4, max(1, len(items)))); s = a.get("s", 1.5)
    rows = math.ceil(len(items) / cols); ch = a.get("cell_h", min(110, 230 // max(1, rows)))
    y0 = a.get("y0", 124 + (230 - rows * ch) // 2)
    for i, it in enumerate(items):
        st = it.get("t", 0)
        if t < st: continue
        al = eout((t - st) / 0.35)
        r, c = divmod(i, cols)
        nrow = min(cols, len(items) - r * cols)
        cx = W * (c + 1) / (nrow + 1); cy = y0 + r * ch + ch * 0.42
        if it.get("hi"):
            d.rectangle([cx - W / (nrow + 1) / 2 + 3, cy - ch * 0.42 + 2, cx + W / (nrow + 1) / 2 - 3, cy + ch * 0.58 - 4],
                        outline=GOLD, width=2)
        sc = s * (0.6 + 0.4 * al)
        badge(d, it["k"], cx, cy - 4 * s, sc)
        if it.get("dim"):
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            od.rectangle([cx - 30 * s, cy - 34 * s, cx + 30 * s, cy + 30 * s], fill=(20, 24, 20, 170))
            im.paste(Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")); d = ImageDraw.Draw(im)
            if it.get("q"): big(im, cx, cy - 18 * s, "?", RED, 2); d = ImageDraw.Draw(im)
        lb = it.get("label")
        if lb and al > 0.6:
            f = FB11 if it.get("hi") else F11; cc = col(it.get("color"), GOLD if it.get("hi") else CREAM)
            ui.ktext(d, (cx - f.getlength(lb) / 2, cy + ch * 0.58 - 18), lb, cc, f)
    if a.get("top"): chip_c(d, 98, a["top"], col(a.get("top_color"), CYAN))
    if a.get("foot"): note(d, 6, 330, a["foot"], (190, 190, 176))
    return im

KIT = {
    "tunnel":     (tunnel, [], set(), "땅속 옆 단면(왼쪽 북·오른쪽 남) 굴이 뻗음. args: mode=cut|steam(steam_t,steam_x), dig[t0,t1], end, depth(y), depth_text, mdl(x)+mdl_text, cross_text+cross_t, north, south, top, foot"),
    "tunnelsize": (tunnelsize, [], set(), "굴 정면 아치 + 사람으로 크기 비교. args: items[{w,h(m),label,t,color}], px, top, foot"),
    "depths":     (depths, [], set(), "지면 아래 깊이 비교 점선+아치. args: items[{label,depth,text,t,color}], max, top, foot"),
    "insignia":   (insignia, [], set(), "계급장 단순 픽셀 도형 격자. args: items[{k:bar1~4|chev1~3|chev3s|wo|dia1~3|leaf1~3|star1~5,label,t,hi,dim,q,color}], cols, s, cell_h, y0, bg, top, foot"),
}
