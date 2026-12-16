"""87편 새벽 전화벨(bunk·reflexpath·flinch·bodytime·fogmind·hypno), 88편 휴가와 전역(leavesplit·twoclock·felt·gate·xcal·routine·memdots).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
모두 이해를 돕는 개략 그림(특정 부대·시설과 무관, 상징 없음). 글자는 270x480 프레임에 F11/FB11/FB22로 직접 찍음."""
import math, random
from PIL import ImageDraw
import ui
from ui import W, INK, CREAM, GOLD, RED, CYAN, F11, FB11, FB22
from kit import clamp, ease, eout, col
from kit_43_44 import frame, arrow
from kit_77_78 import keyval, dashed
from kit_85_86 import ctext, chips, person, SHIRT, PANTS, SKIN, HAIR

GREEN = (120, 220, 130)
GREY = (150, 150, 160)
BLANKET = (96, 112, 84)
FRAMEC = (110, 104, 96)

def _tx(d, x, y, s, c=CREAM, font=FB11):
    ui.ktext(d, (clamp(x, 4, W - font.getlength(s) - 4), y), s, c, font)

def ring_arcs(d, x, y, t, c=GOLD, n=3):
    for i in range(n):
        r = 8 + ((t * 30 + i * 8) % 24)
        d.arc([x - r, y - r, x + r, y + r], 200, 340, fill=c, width=2)
        d.arc([x - r, y - r, x + r, y + r], 20, 160, fill=c, width=2)

# ── 87편 새벽 전화벨 ──
def bunk(t, a):
    """어두운 생활 공간(개략, 침대 3개). mode=sleep|ring(ring_t 벨, jump_t 전원 벌떡)|groggy(앉아서 멍함)|fumble(가운데 사람 서서 두리번)|light(light_t 불 켜짐)
    args: clock(벽시계 글), ring_t, ring_end, jump_t, light_t, bell_text, chips, top, foot"""
    mode = a.get("mode", "ring")
    lt = a.get("light_t")
    lit = 0.0 if lt is None else eout((t - lt) / 0.3)
    c0 = tuple(int(v0 + (v1 - v0) * lit) for v0, v1 in zip((22, 26, 40), (176, 172, 160)))
    c1 = tuple(int(v0 + (v1 - v0) * lit) for v0, v1 in zip((34, 38, 54), (150, 146, 136)))
    im = ui.grad(c0, c1); d = ImageDraw.Draw(im)
    FY = 300
    d.rectangle([0, FY, W, 345], fill=(52, 48, 46) if lit < 0.5 else (120, 104, 86))
    # 창(달빛)
    d.rectangle([110, 122, 160, 160], fill=(40, 52, 84) if lit < 0.5 else (150, 186, 214), outline=INK)
    d.line([135, 122, 135, 160], fill=INK)
    if lit < 0.5:
        d.ellipse([144, 128, 154, 138], fill=(230, 226, 190))
    # 벽시계(디지털)
    if a.get("clock"):
        d.rectangle([14, 120, 80, 146], fill=(14, 14, 18), outline=(80, 80, 90))
        ui.ktext(d, (20, 123), a["clock"], (240, 90, 80), FB22)
    # 전화기(벽 선반)
    ring = a.get("ring_t")
    ringing = ring is not None and ring <= t < a.get("ring_end", ring + 2.2)
    px, py = 228, 186
    sh = math.sin(t * 60) * 2 if ringing else 0
    d.rectangle([206, 200, 254, 204], fill=FRAMEC)
    d.rounded_rectangle([px - 16 + sh, py - 4, px + 16 + sh, py + 14], radius=3, fill=(60, 64, 70), outline=INK)
    d.rounded_rectangle([px - 18 + sh, py - 12, px + 18 + sh, py - 4], radius=3, fill=(80, 84, 92), outline=INK)
    if ringing:
        ring_arcs(d, px, py, t)
        if int(t * 6) % 2 == 0: _tx(d, px - 34, py - 36, a.get("bell_text", "따르릉!"), GOLD)
    # 침대 3개
    jt = a.get("jump_t")
    beds = [(10, 80), (96, 166), (182, 252)]
    for i, (x0, x1) in enumerate(beds):
        by = 274
        d.rectangle([x0, by, x1, by + 8], fill=(150, 150, 150) if lit > 0.5 else (90, 92, 100), outline=INK)
        d.rectangle([x0, by + 8, x0 + 4, FY], fill=FRAMEC); d.rectangle([x1 - 4, by + 8, x1, FY], fill=FRAMEC)
        d.rectangle([x0, by - 14, x0 + 4, by], fill=FRAMEC)
        up = 0.0
        if mode in ("groggy", "fumble", "light"): up = 1.0
        elif jt is not None: up = eout((t - jt - i * 0.06) / 0.22)
        standing = mode == "fumble" and i == 1
        hx = x0 + 14
        if standing:
            face = 1 if int(t * 1.6) % 2 == 0 else -1
            person(d, (x0 + x1) / 2 + 6, FY, 1.5, 0, face)
            _tx(d, (x0 + x1) / 2 - 2, 186 + 2 * math.sin(t * 5), "?", GOLD, FB22)
            d.rectangle([x0 + 6, by - 6, x1 - 4, by], fill=BLANKET, outline=INK)
            continue
        # 이불
        d.rectangle([x0 + 22 if up > 0.5 else x0 + 20, by - 8, x1 - 4, by], fill=BLANKET, outline=INK)
        d.rectangle([x0 + 6, by - 6, x0 + 20, by], fill=(210, 210, 200), outline=INK)  # 베개
        if up < 0.05:
            d.ellipse([hx - 9, by - 20, hx + 9, by - 2], fill=SKIN, outline=INK)
            d.chord([hx - 10, by - 20, hx + 1, by - 2], 90, 270, fill=HAIR)
            if mode == "sleep" or (jt is None):
                z = (t * 0.8 + i * 0.3) % 1
                _tx(d, hx + 6 + z * 10, by - 22 - z * 16, "z", (170, 180, 210), F11)
            continue
        # 앉은 자세(up만큼 일어남)
        top = by - 6 - 40 * up
        bx = hx + 8
        d.rounded_rectangle([bx - 11, top, bx + 11, by - 4], radius=4, fill=SHIRT, outline=INK)
        sway = math.sin(t * 2 + i) * 2 if mode == "groggy" else 0
        cx, cy = bx + sway, top - 11
        d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=SKIN, outline=INK)
        d.chord([cx - 11, cy - 12, cx + 11, cy + 1], 180, 360, fill=HAIR)
        if mode == "ring" and up > 0.6:
            for ex in (cx - 5, cx + 5):
                d.ellipse([ex - 3, cy - 2, ex + 3, cy + 4], fill=(250, 250, 250), outline=INK); d.point([(ex, cy + 1)], fill=INK)
            if t - jt < 1.6: _tx(d, cx - 4, cy - 40, "!", RED, FB22)
        else:
            d.line([cx - 7, cy + 2, cx - 3, cy + 2], fill=INK, width=2); d.line([cx + 3, cy + 2, cx + 7, cy + 2], fill=INK, width=2)
            if mode in ("groggy", "fumble"):
                z = (t * 0.7 + i * 0.37) % 1
                _tx(d, cx + 6 + z * 6, cy - 28 - z * 10, "?" if i % 2 else "…", (190, 196, 220), FB11)
    if lit > 0.3:  # 천장 등
        d.rectangle([110, 100, 160, 106], fill=(250, 244, 210))
    chips(d, t, a)
    frame(d, a)
    return im

def reflexpath(t, a):
    """머리 옆 단면(개략): 귀→뇌줄기→몸으로 빠른 길(빨강), 생각하는 뇌로 가는 느린 길(회색).
    args: t0(소리 시작), fast_text, slow_text, slow_t, body_text, chips, top, foot"""
    im = ui.grad((24, 28, 40), (40, 46, 62)); d = ImageDraw.Draw(im)
    cx, cy, R = 128, 176, 56
    d.rectangle([cx - 20, cy + 40, cx + 14, 300], fill=SKIN, outline=INK)                 # 목
    d.rounded_rectangle([cx - 80, 270, cx + 74, 345], radius=18, fill=SHIRT, outline=INK)  # 어깨
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=SKIN, outline=INK)
    d.ellipse([cx + R - 10, cy - 6, cx + R + 6, cy + 12], fill=SKIN, outline=INK)          # 코 쪽(오른쪽)
    d.ellipse([cx - 40, cy - 46, cx + 38, cy + 8], fill=(236, 170, 176), outline=(170, 100, 110))  # 대뇌
    d.rounded_rectangle([cx - 12, cy + 4, cx + 2, cy + 48], radius=5, fill=(206, 120, 130), outline=(150, 80, 90))  # 뇌줄기
    ex, ey = cx - 24, cy + 14   # 귀
    d.ellipse([ex - 8, ey - 10, ex + 6, ey + 10], fill=(214, 160, 130), outline=INK)
    t0 = a.get("t0", 0.4)
    # 소리
    if t > t0 - 0.4:
        for i in range(3):
            r = ((t - t0 + 0.4) * 40 + i * 9) % 30
            d.arc([ex - 30 - r, ey - r, ex - 30 + r, ey + r], 130, 230, fill=GOLD, width=2)
    fast = [(ex, ey), (cx - 6, cy + 20), (cx - 4, cy + 60), (cx - 4, 300)]
    def poly(pts, p, c, w):
        L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(L); s = tot * clamp(p)
        for (x0, y0), (x1, y1), l in zip(pts, pts[1:], L):
            if s <= 0: break
            q = min(1, s / l); d.line([x0, y0, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q], fill=c, width=w); s -= l
    pf = clamp((t - t0) / 0.35)
    if pf > 0:
        poly(fast, pf, RED, 3)
        if pf >= 1:  # 온몸으로
            for dx in (-60, -30, 30, 60):
                arrow(d, cx - 4, 300, cx - 4 + dx, 334, RED, 2, 4)
            if a.get("body_text"): _tx(d, cx + 30, 316, a["body_text"], RED, FB11)
    st = a.get("slow_t", t0 + 1.2)
    ps = clamp((t - st) / 1.2)
    if ps > 0:
        slow = [(ex, ey), (cx - 30, cy - 10), (cx - 4, cy - 34), (cx + 22, cy - 22)]
        poly(slow, ps, (200, 200, 210), 2)
        if ps >= 1: _tx(d, 186, 128, a.get("slow_text", "생각: 뭐지?"), (210, 210, 220), FB11)
    if pf > 0.6 and a.get("fast_text"):
        _tx(d, cx + 14, cy + 34, a["fast_text"], RED, FB11)
    chips(d, t, a)
    frame(d, a)
    return im

def flinch(t, a):
    """정면 상반신(개략): t0에 깜짝 → 눈 질끈·어깨 움츠림·고개 숙임. args: t0, eye_text, neck_text, chips, top, foot"""
    im = ui.grad((26, 30, 44), (46, 50, 66)); d = ImageDraw.Draw(im)
    t0 = a.get("t0", 0.6)
    p = eout((t - t0) / 0.18) if t > t0 else 0.0
    cx = 135
    sy = 254 - 18 * p          # 어깨
    hy = 186 + 10 * p          # 머리 중심
    d.polygon([(cx - 78, 345), (cx - 70, sy + 6), (cx - 30, sy - 4), (cx + 30, sy - 4), (cx + 70, sy + 6), (cx + 78, 345)], fill=SHIRT, outline=INK)
    d.rectangle([cx - 12, hy + 24, cx + 12, sy], fill=SKIN)
    # 팔(움츠리며 안쪽 위로)
    for s in (-1, 1):
        ax0, ay0 = cx + s * 66, sy + 10
        ax1, ay1 = cx + s * (72 - 34 * p), 330 - 50 * p
        d.line([ax0, ay0, ax1, ay1], fill=SHIRT, width=14)
        d.ellipse([ax1 - 8, ay1 - 8, ax1 + 8, ay1 + 8], fill=SKIN, outline=INK)
    d.ellipse([cx - 32, hy - 36, cx + 32, hy + 36], fill=SKIN, outline=INK)
    d.chord([cx - 33, hy - 38, cx + 33, hy + 4], 180, 360, fill=HAIR)
    for s in (-1, 1):
        ex = cx + s * 12
        if p > 0.4:
            d.line([ex - 6, hy + 6, ex, hy + 9, ex + 6, hy + 6], fill=INK, width=2)
        else:
            d.ellipse([ex - 5, hy + 2, ex + 5, hy + 10], fill=(250, 250, 250), outline=INK); d.ellipse([ex - 2, hy + 4, ex + 2, hy + 8], fill=INK)
    d.line([cx - 8, hy + 24, cx + 8, hy + 24] if p < 0.4 else [cx - 7, hy + 22, cx, hy + 26, cx + 7, hy + 22], fill=INK, width=2)
    if p > 0.4:
        for i in range(4):
            an = -math.pi / 2 + (i - 1.5) * 0.5
            d.line([cx + 46 * math.cos(an), hy - 30 + 20 * math.sin(an), cx + 58 * math.cos(an), hy - 40 + 26 * math.sin(an)], fill=GOLD, width=2)
    if p > 0.6:
        if a.get("eye_text"):
            arrow(d, 44, 150, cx - 20, hy + 4, GOLD); _tx(d, 10, 134, a["eye_text"], GOLD)
        if a.get("neck_text"):
            arrow(d, 226, 196, cx + 18, sy - 6, GOLD); _tx(d, 176, 180, a["neck_text"], GOLD)
    chips(d, t, a)
    frame(d, a)
    return im

def bodytime(t, a):
    """서 있는 사람 정면(개략) + 몸 부위별 반응 시작 시간 줄이 위→아래로 켜짐.
    args: rows[{part:eye|neck|arm|leg, text, t}], foot2(아래 작은 글), chips, top, foot"""
    im = ui.grad((24, 28, 40), (40, 46, 62)); d = ImageDraw.Draw(im)
    bx = 62
    d.ellipse([bx - 14, 112, bx + 14, 140], fill=SKIN, outline=INK)
    d.rectangle([bx - 5, 140, bx + 5, 148], fill=SKIN)
    d.rounded_rectangle([bx - 22, 148, bx + 22, 232], radius=6, fill=SHIRT, outline=INK)
    for s in (-1, 1):
        d.line([bx + s * 22, 154, bx + s * 34, 228], fill=SHIRT, width=9)
        d.line([bx + s * 10, 232, bx + s * 12, 318], fill=PANTS, width=12)
    spots = {"eye": (bx + 6, 124), "neck": (bx, 146), "arm": (bx + 32, 210), "leg": (bx + 12, 290)}
    rows = a.get("rows", [])
    for i, r in enumerate(rows):
        if t < r.get("t", 0): continue
        p = eout((t - r["t"]) / 0.3)
        sx, sy = spots.get(r.get("part"), (bx, 140 + i * 40))
        ry = 120 + i * 50
        c = col(r.get("color"), GOLD)
        d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], outline=c, width=2)
        d.line([sx + 6, sy, 112, ry + 8], fill=c)
        d.rectangle([112, ry, 112 + 148 * p, ry + 18], fill=(16, 18, 24), outline=c)
        if p > 0.6: ui.ktext(d, (118, ry + 3), r["text"], c, FB11)
    if a.get("foot2"): _tx(d, 112, 322, a["foot2"], (190, 190, 180), F11)
    chips(d, t, a)
    frame(d, a)
    return im

def fogmind(t, a):
    """안개 낀 머리(개략) + 오른쪽에 떨어지는 항목들. args: items[{text,t}], fog(0~1 짙기), chips, top, foot"""
    im = ui.grad((30, 34, 48), (52, 56, 72)); d = ImageDraw.Draw(im)
    cx, cy = 74, 210
    d.rounded_rectangle([cx - 46, 270, cx + 46, 345], radius=14, fill=SHIRT, outline=INK)
    d.ellipse([cx - 42, cy - 50, cx + 42, cy + 50], fill=SKIN, outline=INK)
    d.chord([cx - 43, cy - 52, cx + 43, cy - 4], 180, 360, fill=HAIR)
    for s in (-1, 1):
        d.line([cx + s * 15 - 5, cy + 6, cx + s * 15 + 5, cy + 6], fill=INK, width=2)
    d.line([cx - 6, cy + 28, cx + 6, cy + 28], fill=INK, width=2)
    rnd = random.Random(5); fog = a.get("fog", 1.0)
    for i in range(int(12 * fog)):
        x = cx - 50 + ((rnd.uniform(0, 100) + t * (10 + i)) % 110); y = cy - 70 + rnd.uniform(0, 50)
        r = rnd.uniform(10, 18)
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(196, 200, 212))
    for i, it in enumerate(a.get("items", [])):
        if t < it.get("t", 0): continue
        p = eout((t - it["t"]) / 0.3); y = 140 + i * 56
        d.rectangle([140, y, 262, y + 40], fill=(16, 18, 24), outline=GREY)
        ui.ktext(d, (148, y + 4), it["text"], CREAM, FB11)
        # 떨어지는 게이지
        g = 1 - 0.55 * p
        d.rectangle([148, y + 24, 148 + 80 * g, y + 32], fill=GOLD if g > 0.6 else RED)
        arrow(d, 246, y + 12, 246, y + 12 + 18 * p, RED, 2, 4)
    chips(d, t, a)
    frame(d, a)
    return im

def hypno(t, a):
    """밤잠 단계 그래프(개념도): 가로 밤→아침, 세로 깸·얕은 잠·깊은 잠. draw[t0,t1] 선이 그려짐, ring_t+ring_x(0~1)에 벨→깸으로 수직 상승.
    args: x0_text, x1_text, deep_text, light_text, wake_text, chips, top, foot"""
    im = ui.grad((20, 24, 40), (34, 38, 58)); d = ImageDraw.Draw(im)
    L, R_, Y0 = 46, 256, 120
    lv = {"wake": 136, "light": 192, "deep": 268}
    for k, y in lv.items():
        dashed(d, L, y, R_, y, (70, 76, 100))
    _tx(d, 4, lv["wake"] - 6, a.get("wake_text", "깸"), CREAM, F11)
    _tx(d, 4, lv["light"] - 6, a.get("light_text", "얕은"), CREAM, F11)
    _tx(d, 4, lv["deep"] - 6, a.get("deep_text", "깊은"), CYAN, F11)
    d.line([L, 300, R_, 300], fill=CREAM)
    _tx(d, L - 6, 304, a.get("x0_text", "밤"), CREAM, F11); _tx(d, R_ - 20, 304, a.get("x1_text", "아침"), CREAM, F11)
    pat = [(0, "wake"), (0.05, "light"), (0.12, "deep"), (0.26, "deep"), (0.32, "light"), (0.42, "light"), (0.48, "deep"), (0.56, "deep"),
           (0.62, "light"), (0.78, "light"), (0.84, "deep"), (0.88, "light"), (1.0, "light")]
    dr = a.get("draw", [0, 2.0]); pd = clamp((t - dr[0]) / max(0.01, dr[1] - dr[0]))
    rt, rx = a.get("ring_t"), a.get("ring_x", 0.5)
    lim = pd if rt is None or t < rt else min(pd, rx)
    pts = [(L + (R_ - L) * x, lv[s]) for x, s in pat]
    def yat(x):
        for (x0, s0), (x1, s1) in zip(pat, pat[1:]):
            if x <= x1: return lv[s0] + (lv[s1] - lv[s0]) * ((x - x0) / max(1e-6, x1 - x0))
        return lv[pat[-1][1]]
    prev = None
    n = 120
    for i in range(int(n * lim) + 1):
        x = i / n; p = (L + (R_ - L) * x, yat(x))
        if prev: d.line([prev, p], fill=CYAN if p[1] > 230 else (170, 180, 220), width=2)
        prev = p
    if rt is not None and t >= rt:
        x = L + (R_ - L) * rx; y0 = yat(rx)
        q = eout((t - rt) / 0.2)
        d.line([x, y0, x, y0 + (lv["wake"] - y0) * q], fill=RED, width=3)
        ring_arcs(d, x + 22, lv["wake"] + 8, t, RED, 2)
    chips(d, t, a)
    frame(d, a)
    return im

# ── 88편 휴가와 전역 ──
def clockface(d, x, y, r, ang_m, ang_h=None, bg=CREAM, c=INK):
    d.ellipse([x - r, y - r, x + r, y + r], fill=bg, outline=INK, width=2)
    for i in range(12):
        an = i * math.pi / 6
        d.line([x + (r - 5) * math.cos(an), y + (r - 5) * math.sin(an), x + (r - 1) * math.cos(an), y + (r - 1) * math.sin(an)], fill=c)
    if ang_h is None: ang_h = ang_m / 12
    d.line([x, y, x + r * 0.55 * math.cos(ang_h - math.pi / 2), y + r * 0.55 * math.sin(ang_h - math.pi / 2)], fill=c, width=3)
    d.line([x, y, x + r * 0.85 * math.cos(ang_m - math.pi / 2), y + r * 0.85 * math.sin(ang_m - math.pi / 2)], fill=RED, width=2)

def minical(d, x, y, w, h, n_x, title="", cols=7, rows=5):
    d.rectangle([x, y, x + w, y + h], fill=(236, 234, 226), outline=INK)
    d.rectangle([x, y, x + w, y + 16], fill=(190, 70, 60))
    if title: ui.ktext(d, (x + 5, y + 2), title, CREAM, FB11)
    cw, ch = w / cols, (h - 18) / rows
    for k in range(cols * rows):
        cx, cy = x + (k % cols) * cw, y + 18 + (k // cols) * ch
        d.rectangle([cx, cy, cx + cw, cy + ch], outline=(190, 186, 176))
        if k < n_x:
            d.line([cx + 2, cy + 2, cx + cw - 2, cy + ch - 2], fill=RED, width=2); d.line([cx + 2, cy + ch - 2, cx + cw - 2, cy + 2], fill=RED, width=2)

def leavesplit(t, a):
    """반반 화면: 왼 휴가(시곗바늘이 휙휙) / 오른 전역 대기(달력에 X가 천천히). args: left_text, right_text, x_rate(초당 X), chips, top, foot"""
    im = ui.grad((236, 170, 100), (220, 120, 90)); d = ImageDraw.Draw(im)
    d.rectangle([W // 2, 95, W, 345], fill=(70, 76, 96))
    for y in range(100, 345, 8):  # 오른쪽 어두운 줄무늬
        d.line([W // 2, y, W, y], fill=(64, 70, 90))
    d.line([W // 2, 95, W // 2, 345], fill=INK, width=2)
    ang = t * 14
    clockface(d, 68, 214, 42, ang, ang / 6)
    for i in range(3):  # 휙휙 선
        r = 50 + i * 6; a0 = math.degrees(ang) % 360 - 90
        d.arc([68 - r, 214 - r, 68 + r, 214 + r], a0 - 60, a0 - 10, fill=CREAM, width=2)
    n = int(t * a.get("x_rate", 0.8)) + a.get("x0", 6)
    minical(d, 150, 142, 108, 110, n, a.get("cal_title", "D-100"))
    clockface(d, 204, 296, 24, 0.4 + t * 0.03, 2.0)
    _tx(d, 20, 284, a.get("left_text", "휴가"), INK, FB22)
    _tx(d, 146, 122, a.get("right_text", "전역 대기"), CREAM, FB11)
    chips(d, t, a)
    frame(d, a)
    return im

def twoclock(t, a):
    """시계 둘(개념도): 왼 '지금 느끼는 시간' / 오른 '돌아볼 때'. args: left_text, right_text, left_sub, right_sub, sub_t, hl(left|right)+hl_t,
    spin[왼 속도, 오른 속도], chips, top, foot"""
    im = ui.grad((26, 32, 48), (44, 50, 70)); d = ImageDraw.Draw(im)
    sp = a.get("spin", [1.0, 0.2])
    hl, hlt = a.get("hl"), a.get("hl_t", 0)
    for i, (x, key) in enumerate(((70, "left"), (200, "right"))):
        on = hl == key and t >= hlt
        if on: d.rounded_rectangle([x - 58, 126, x + 58, 316], radius=8, outline=GOLD, width=3)
        clockface(d, x, 216, 44, t * sp[i] * 3, None, CREAM if (hl is None or on or t < hlt) else (150, 150, 146))
        s = a.get(key + "_text", ""); _tx(d, x - FB11.getlength(s) / 2, 138, s, GOLD if on else CREAM)
        sub = a.get(key + "_sub")
        if sub and t >= a.get("sub_t", 0): _tx(d, x - F11.getlength(sub) / 2, 276, sub, CREAM, F11)
    chips(d, t, a)
    frame(d, a)
    return im

def felt(t, a):
    """같은 실제 시간, 다른 느낌(개념도). rows[{label,felt(배수),color,t}]: 위 회색=실제 길이, 아래 색=느낀 길이.
    args: real_text, felt_text, unit_text, chips, top, foot"""
    im = ui.grad((26, 32, 48), (44, 50, 70)); d = ImageDraw.Draw(im)
    base = 110
    for i, r in enumerate(a.get("rows", [])):
        y = 130 + i * 96
        if t < r.get("t", 0): continue
        c = col(r.get("color"), GOLD)
        ui.ktext(d, (14, y), r["label"], c, FB11)
        _tx(d, 14, y + 22, a.get("real_text", "실제"), GREY, F11)
        d.rectangle([60, y + 22, 60 + base, y + 34], fill=GREY)
        if a.get("unit_text"): _tx(d, 66 + base, y + 22, a["unit_text"], GREY, F11)
        p = eout((t - r.get("t", 0) - 0.4) / 1.2)
        _tx(d, 14, y + 44, a.get("felt_text", "느낌"), c, F11)
        d.rectangle([60, y + 44, 60 + base * (1 + (r.get("felt", 1) - 1) * p), y + 56], fill=c)
    chips(d, t, a)
    frame(d, a)
    return im

def gate(t, a):
    """주의의 문(개념도, 주의 관문 모형): 왼쪽 박자 상자가 점을 내보내고, 문이 넓을수록 많이 통과해 오른쪽 계수기에 쌓임.
    args: gate[[t,반폭 px]], pace_text, gate_text, count_text, chips, top, foot"""
    im = ui.grad((26, 32, 48), (44, 50, 70)); d = ImageDraw.Draw(im)
    cy = 214
    d.rounded_rectangle([12, cy - 30, 70, cy + 30], radius=6, fill=(60, 66, 90), outline=CYAN, width=2)
    beat = (t * 8) % 1 < 0.3
    d.ellipse([33, cy - 8, 49, cy + 8], fill=GOLD if beat else (120, 110, 70))
    _tx(d, 12, cy + 36, a.get("pace_text", "뇌 속 박자"), CYAN, F11)
    gw = keyval(a.get("gate", [[0, 6]]), t, 6)
    gx = 138
    d.rectangle([gx - 4, 140, gx + 4, cy - gw], fill=(150, 120, 90), outline=INK)
    d.rectangle([gx - 4, cy + gw, gx + 4, 300], fill=(150, 120, 90), outline=INK)
    _tx(d, gx + 10, 140, a.get("gate_text", "주의의 문"), GOLD, FB11)
    rnd = random.Random(11); passed = 0; dt = 0.12; speed = 150
    k = 0
    while k * dt <= t:
        e = k * dt; dy = rnd.uniform(-26, 26); k += 1
        x = 70 + (t - e) * speed
        ok = abs(dy) < keyval(a.get("gate", [[0, 6]]), e + (gx - 70) / speed, 6)
        if x < gx:
            d.ellipse([x - 3, cy + dy - 3, x + 3, cy + dy + 3], fill=GOLD)
        elif ok:
            if x < 200: d.ellipse([x - 3, cy + dy * (1 - (x - gx) / 62) - 3, x + 3, cy + dy * (1 - (x - gx) / 62) + 3], fill=GOLD)
            else: passed += 1
        else:
            fx = gx - 6 - (x - gx) * 0.3
            if fx > gx - 30: d.ellipse([fx - 2, cy + dy - 2, fx + 2, cy + dy + 2], fill=(110, 100, 80))
    d.rounded_rectangle([200, cy - 30, 262, cy + 30], radius=6, fill=(16, 18, 24), outline=GOLD, width=2)
    s = str(passed); ui.ktext(d, (231 - FB22.getlength(s) / 2, cy - 12), s, GOLD, FB22)
    _tx(d, 196, cy + 36, a.get("count_text", "센 박자"), GOLD, F11)
    chips(d, t, a)
    frame(d, a)
    return im

def xcal(t, a):
    """D-100 칸(10×10)에 X가 차오름. args: fill[[t,n]], dday(위 큰 글 'D-{n}' 남은 날), hl_last, chips, top, foot"""
    im = ui.grad((40, 44, 56), (58, 62, 76)); d = ImageDraw.Draw(im)
    n = int(keyval(a.get("fill", [[0, 0]]), t, 0))
    x0, y0, c = 35, 140, 20
    d.rectangle([x0 - 6, y0 - 6, x0 + c * 10 + 6, y0 + c * 10 + 6], fill=(236, 234, 226), outline=INK)
    for k in range(100):
        x, y = x0 + (k % 10) * c, y0 + (k // 10) * c
        d.rectangle([x, y, x + c, y + c], outline=(190, 186, 176))
        if k < n:
            cc = RED if not (a.get("hl_last") and k == n - 1) else GOLD
            d.line([x + 3, y + 3, x + c - 3, y + c - 3], fill=cc, width=2); d.line([x + 3, y + c - 3, x + c - 3, y + 3], fill=cc, width=2)
    if a.get("dday", True):
        s = f"D-{100 - n}"; ui.ktext(d, (W - FB22.getlength(s) - 12, 112), s, GOLD, FB22)
    chips(d, t, a)
    frame(d, a)
    return im

def routine(t, a):
    """똑같은 하루 카드가 복사돼 겹겹이 쌓임. args: lines[](카드 안 일과), n, t0, gap, same_text+same_t, chips, top, foot"""
    im = ui.grad((40, 44, 56), (58, 62, 76)); d = ImageDraw.Draw(im)
    lines = a.get("lines", ["기상", "식사", "일과", "식사", "일과", "취침"])
    n = a.get("n", 6); t0, gap = a.get("t0", 0.2), a.get("gap", 0.35)
    k = sum(1 for i in range(n) if t >= t0 + i * gap)
    for i in range(k):
        x, y = 40 + i * 14, 122 + i * 6
        d.rectangle([x, y, x + 120, y + 150], fill=(236, 234, 226) if i == k - 1 else (200, 198, 190), outline=INK)
        if i == k - 1:
            ui.ktext(d, (x + 8, y + 6), a.get("card_title", "오늘"), RED, FB11)
            for j, s in enumerate(lines): ui.ktext(d, (x + 12, y + 26 + j * 19), s, INK, F11)
    if a.get("same_text") and t >= a.get("same_t", 99):
        _tx(d, 135 - FB11.getlength(a["same_text"]) / 2, 318, a["same_text"], GOLD)
    chips(d, t, a)
    frame(d, a)
    return im

def memdots(t, a):
    """기억 점(개념도): 위 줄=새 경험 많은 기간(색 점 촘촘), 아래 줄=같은 날 반복(회색 점 드문드문). len_t에 기억 속 길이 막대가 늘어남.
    args: top_label, bottom_label, n1, n2, t0, len_t, len_text, chips, top, foot"""
    im = ui.grad((26, 32, 48), (44, 50, 70)); d = ImageDraw.Draw(im)
    t0 = a.get("t0", 0.2); lt = a.get("len_t", 99)
    rows = [(a.get("top_label", "휴가"), a.get("n1", 18), True, 150), (a.get("bottom_label", "같은 날 반복"), a.get("n2", 3), False, 248)]
    palette = [(240, 170, 90), (120, 200, 230), (230, 110, 120), (150, 220, 130), (230, 210, 110), (190, 150, 230)]
    for label, n, colorful, y in rows:
        ui.ktext(d, (14, y - 30), label, GOLD if colorful else GREY, FB11)
        d.rectangle([14, y - 12, 140, y + 12], outline=(90, 96, 120))
        rnd = random.Random(n)
        for i in range(n):
            if t < t0 + i * (1.2 / max(n, 1)): break
            x = 20 + rnd.uniform(0, 114) if colorful else 30 + i * 40; yy = y + rnd.uniform(-7, 7)
            c = palette[i % len(palette)] if colorful else GREY
            d.ellipse([x - 4, yy - 4, x + 4, yy + 4], fill=c)
        if t >= lt:
            p = eout((t - lt) / 0.8)
            L = (110 if colorful else 30) * p
            d.rectangle([150, y - 6, 150 + L, y + 6], fill=GOLD if colorful else GREY)
    if t >= lt and a.get("len_text"):
        _tx(d, 150, 132, a["len_text"], CREAM, F11)
    chips(d, t, a)
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "bunk":       _k(bunk, "어두운 생활 공간(개략, 침대 3개). mode=sleep|ring(ring_t 벨·ring_end, jump_t 전원 벌떡)|groggy(앉아 멍함)|fumble(가운데 사람 서서 두리번)|light(light_t 불 켜짐). args: clock(벽시계 글), bell_text, chips, top, foot"),
    "reflexpath": _k(reflexpath, "머리 옆 단면(개략): t0 소리 → 귀→뇌줄기→몸 빠른 길(빨강, fast_text, body_text), slow_t에 생각하는 뇌로 느린 길(slow_text). args: chips, top, foot"),
    "flinch":     _k(flinch, "정면 상반신(개략): t0에 깜짝 → 눈 질끈·어깨 움츠림. args: eye_text, neck_text(화살표 칩), chips, top, foot"),
    "bodytime":   _k(bodytime, "서 있는 사람 + 부위별 반응 시작 시간 줄. args: rows[{part:eye|neck|arm|leg,text,t,color}], foot2, chips, top, foot"),
    "fogmind":    _k(fogmind, "안개 낀 머리(개략) + 떨어지는 항목 게이지. args: items[{text,t}], fog, chips, top, foot"),
    "hypno":      _k(hypno, "밤잠 단계 그래프(개념도): draw[t0,t1], ring_t+ring_x(0~1) 벨에 깸. args: x0_text, x1_text, wake_text, light_text, deep_text, chips, top, foot"),
    "leavesplit": _k(leavesplit, "반반: 왼 휴가 시계 휙휙 / 오른 달력 X 천천히. args: left_text, right_text, cal_title, x0, x_rate, chips, top, foot"),
    "twoclock":   _k(twoclock, "시계 둘(지금 vs 돌아볼 때). args: left_text, right_text, left_sub, right_sub, sub_t, hl(left|right)+hl_t, spin[2], chips, top, foot"),
    "felt":       _k(felt, "같은 실제 시간, 다른 느낌 막대. args: rows[{label,felt,color,t}], real_text, felt_text, unit_text, chips, top, foot"),
    "gate":       _k(gate, "주의의 문(개념도): 박자 점이 문을 통과해 계수기. args: gate[[t,반폭]], pace_text, gate_text, count_text, chips, top, foot"),
    "xcal":       _k(xcal, "D-100 10×10 칸에 X. args: fill[[t,n]], dday, hl_last, chips, top, foot"),
    "routine":    _k(routine, "똑같은 하루 카드 복사·쌓임. args: lines[], n, t0, gap, card_title, same_text+same_t, chips, top, foot"),
    "memdots":    _k(memdots, "기억 점(개념도): 위 새 경험 촘촘 / 아래 반복 드문. args: top_label, bottom_label, n1, n2, t0, len_t+len_text(기억 속 길이 막대), chips, top, foot"),
}
