"""81편 군견의 후각(sniff·nosecut·nosefront·pies), 82편 KT-1 웅비(turboprop·tandem).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
모두 이해를 돕는 개략 그림(실제 개 코 속 구조·엔진 내부·조종석 배치와 다름). 글자는 270x480 프레임에 F11/FB11/FB22로 직접 찍음."""
import math, random
from PIL import ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, F11, FB11, FB22
from kit import clamp, ease, eout, col
from kit_43_44 import frame, arrow
from kit_73_74 import label, sky

GREEN = (120, 220, 130)
FUR, FUR_D, FUR_L = (188, 138, 84), (142, 100, 58), (214, 172, 120)
SADDLE = (58, 50, 44)
NOSE = (34, 30, 30)
PINK, PINK_D = (214, 140, 138), (170, 100, 100)
FLOOR0, FLOOR1 = (150, 152, 150), (118, 120, 120)
WALLC = (176, 178, 176)
BAG, BAG_D = (96, 108, 84), (70, 80, 60)
GRASS, GRASS_D = (104, 150, 84), (80, 120, 64)

def ctext(d, y, s, c=CREAM, font=FB11):
    ui.ktext(d, ((W - font.getlength(s)) / 2, y), s, c, font)

# ── 81편 군견 ──
def dog(d, x, y, t, s=1.0, head=0.0, sit=0.0, walk=False, sniff=False):
    """옆모습 개(오른쪽을 봄, 셰퍼드 계열 개략). 발 위치 (x=몸 가운데, y=바닥). head 0(들고)~1(코를 땅에), sit 0~1"""
    k = lambda v: v * s
    ph = t * 9 if walk else 0
    by = y - k(40) + k(10) * sit          # 몸통 아래선
    # 꼬리
    tw = math.sin(t * 6) * k(3)
    d.line([x - k(32), by - k(14), x - k(48), by - k(4) + tw, x - k(54), by + k(8) + tw], fill=FUR_D, width=max(2, int(k(5))))
    # 뒷다리(앉으면 접힘)
    for i, off in enumerate((-k(26), -k(18))):
        sw = math.sin(ph + i * math.pi) * k(4)
        if sit > 0.5:
            d.ellipse([x - k(40), by - k(6), x - k(14), by + k(14)], fill=FUR_D, outline=INK)
            d.rectangle([x - k(30), by + k(10), x - k(14), y], fill=FUR_D, outline=INK)
            break
        d.rectangle([x + off - k(4) + sw, by - k(2), x + off + k(4) + sw, y], fill=FUR_D if i else FUR, outline=INK)
    # 앞다리
    for i, off in enumerate((k(20), k(28))):
        sw = math.sin(ph + i * math.pi + 1) * k(4)
        d.rectangle([x + off - k(4) + sw, by - k(4), x + off + k(4) + sw, y], fill=FUR if i else FUR_D, outline=INK)
    # 몸통(앉으면 기울어짐)
    tilt = sit * k(14)
    d.polygon([(x - k(36), by - k(26) + tilt), (x + k(34), by - k(30)), (x + k(38), by - k(4)), (x - k(36), by + tilt * 0.4)], fill=FUR, outline=INK)
    d.polygon([(x - k(30), by - k(26) + tilt), (x + k(18), by - k(30)), (x + k(12), by - k(18)), (x - k(28), by - k(14) + tilt)], fill=SADDLE)
    # 목+머리: head 0→1 이면 앞·아래로
    hx = x + k(40) + k(12) * head; hy = by - k(40) + k(42) * head
    d.polygon([(x + k(26), by - k(30)), (hx - k(4), hy - k(6)), (hx + k(8), hy + k(8)), (x + k(38), by - k(6))], fill=FUR, outline=INK)
    d.ellipse([hx - k(10), hy - k(12), hx + k(12), hy + k(10)], fill=FUR, outline=INK)
    # 주둥이(아래로 숙이면 각도)
    an = 0.15 + head * 0.9
    cx, cy = hx + k(6), hy + k(2)
    tip = (cx + math.cos(an) * k(24), cy + math.sin(an) * k(24))
    nrm = (-math.sin(an), math.cos(an))
    d.polygon([(cx + nrm[0] * -k(7), cy + nrm[1] * -k(7)), (tip[0] + nrm[0] * -k(3), tip[1] + nrm[1] * -k(3)),
               (tip[0] + nrm[0] * k(4), tip[1] + nrm[1] * k(4)), (cx + nrm[0] * k(8), cy + nrm[1] * k(8))], fill=FUR_L, outline=INK)
    d.ellipse([tip[0] - k(4), tip[1] - k(4), tip[0] + k(3), tip[1] + k(3)], fill=NOSE)
    # 귀(쫑긋)
    d.polygon([(hx - k(6), hy - k(8)), (hx - k(2), hy - k(26)), (hx + k(5), hy - k(9))], fill=FUR_D, outline=INK)
    # 눈
    d.rectangle([hx + k(2), hy - k(4), hx + k(4), hy - k(2)], fill=INK)
    if sniff:  # 킁킁 표시
        if int(t * 8) % 2 == 0:
            for i in range(2):
                d.line([tip[0] + k(6) + i * k(4), tip[1] - k(8) - i * k(2), tip[0] + k(9) + i * k(4), tip[1] - k(12) - i * k(2)], fill=CREAM)
    return tip

def scent(d, x, y, t, n=6, c=GOLD, seed=0, spread=14, rise=26):
    rnd = random.Random(seed)
    for i in range(n):
        p = (t * 0.5 + rnd.random()) % 1.0
        px = x + math.sin(t * 2 + i) * spread * 0.4 + rnd.uniform(-spread, spread) * 0.5
        py = y - p * rise
        r = 1 if p > 0.6 else 2
        d.ellipse([px - r, py - r, px + r, py + r], fill=c)

def sniff(t, a):
    """군견 옆모습. mode=search(실내 가방 줄 따라 걷다가 pick 앞에 앉음: find_t)|trail(풀밭 냄새 자국 따라감)|burst(머리 크게, 킁킁 횟수 n: count_text '{n}번')
    args: t0, find_t, pick(0~4), n, chip, chip_t, top, foot"""
    mode = a.get("mode", "search")
    if mode == "search":
        im = ui.grad((196, 198, 196), (160, 162, 160)); d = ImageDraw.Draw(im)
        d.rectangle([0, 120, W, 268], fill=WALLC); d.line([0, 268, W, 268], fill=(120, 122, 120), width=2)
        d.rectangle([0, 270, W, 345], fill=FLOOR0)
        for i in range(0, W, 30): d.line([i, 270, i - 20, 345], fill=FLOOR1)
        pick = a.get("pick", 3); xs = [30 + i * 52 for i in range(5)]
        ft = a.get("find_t", 3.0)
        for i, bx in enumerate(xs):
            d.rounded_rectangle([bx - 13, 262, bx + 13, 282], radius=3, fill=BAG, outline=INK)
            d.rectangle([bx - 5, 257, bx + 5, 262], outline=INK)
            if i == pick: scent(d, bx, 258, t, 5, GOLD, i, 12, 22)
        # 개: 왼쪽에서 걸어와 pick 가방 앞(오른쪽 위치)에서 멈춤
        t0 = a.get("t0", 0.0)
        x_end = xs[pick] - 40
        p = clamp((t - t0) / max(0.1, ft - t0))
        dx = -60 + (x_end + 60) * p
        sitk = clamp((t - ft) / 0.4)
        dog(d, dx, 338, t, 1.05, head=0.8 * (1 - sitk) + 0.1, sit=sitk, walk=p < 1, sniff=p < 1)
        if t >= ft + 0.3:
            k = eout((t - ft - 0.3) / 0.4)
            d.ellipse([xs[pick] - 20 * k, 270 - 17 * k, xs[pick] + 20 * k, 270 + 17 * k], outline=GOLD, width=2)
    elif mode == "trail":
        im = sky(t * 0.2); d = ImageDraw.Draw(im)
        ui.mountains(d, 230, (120, 150, 120), 3, 18)
        d.rectangle([0, 250, W, 345], fill=GRASS)
        rnd = random.Random(2)
        for i in range(40):
            gx = rnd.uniform(0, W); gy = rnd.uniform(256, 342); d.line([gx, gy, gx + 1, gy - 4], fill=GRASS_D)
        # 냄새 자국(점선 발자국) → 오른쪽으로
        for i in range(12):
            px = 20 + i * 22; py = 316 + math.sin(i * 0.9) * 8
            dd = clamp((t - a.get("t0", 0) - i * 0.12) / 0.3)
            d.ellipse([px - 2, py - 1, px + 2, py + 1], fill=tuple(int(v * (0.5 + 0.5 * dd)) for v in GOLD))
            if i % 3 == 0: scent(d, px, py - 2, t, 2, GOLD, i, 6, 14)
        x = 50 + (t * 22) % 40
        dog(d, x + 30, 324, t, 1.0, head=0.9, walk=True, sniff=True)
    else:  # burst: 머리 크게
        im = ui.grad((60, 70, 84), (34, 40, 50)); d = ImageDraw.Draw(im)
        t0 = a.get("t0", 0.4); n = a.get("n", 5)
        gap = 0.32; burst = int(clamp((t - t0) / (gap * n)) * n) if t >= t0 else 0
        on = t >= t0 and (t - t0) % gap < gap * 0.5 and burst < n
        tip = dog(d, 70, 360, t, 2.6, head=0.25, sniff=False)
        # 냄새 알갱이가 코로 빨려 들어감
        for i in range(10):
            p = ((t * 1.4 + i * 0.1) % 1.0)
            sx = tip[0] + 70 - p * 66 + math.sin(i * 3) * 6; sy = tip[1] - 30 + i * 6 - p * (i * 6 - 30)
            if on or p > 0.4: d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=GOLD)
        if on:
            for i in range(3):
                d.line([tip[0] + 8 + i * 6, tip[1] - 12 - i * 3, tip[0] + 14 + i * 6, tip[1] - 18 - i * 3], fill=CREAM, width=2)
        ct = a.get("count_text", "킁킁 {n}번")
        if t >= t0:
            s = ct.replace("{n}", str(max(1, min(n, burst + (1 if on else 0)))))
            ui.ktext(d, (W - FB22.getlength(s) - 14, 130), s, GOLD, FB22)
    if a.get("chip") and t >= a.get("chip_t", 0.4): label(d, 135, 122 if mode != "burst" else 166, a["chip"], col(a.get("chip_color"), GOLD))
    frame(d, a)
    return im

# 머리 단면 좌표(오른쪽을 봄)
UP_PATH = [(226, 230), (196, 218), (166, 206), (140, 196)]
LOW_PATH = [(226, 238), (190, 246), (150, 252), (112, 262), (88, 290), (80, 336)]

def along(pts, p):
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; L = sum(seg) * clamp(p)
    for (a, b), s in zip(zip(pts, pts[1:]), seg):
        if L <= s: q = L / max(1e-6, s); return (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
        L -= s
    return pts[-1]

def nosecut(t, a):
    """개 머리 옆 단면(개략, 오른쪽=코끝): 들이쉰 공기가 위 길(냄새 세포)·아래 길(폐)로 나뉨.
    mode=in(둘 다 흐름)|low(아래 길 강조)|up(위 길 강조)|exhale(아래 길로 내쉼, 위쪽 냄새 알갱이가 쌓임: pile_t)
    args: t0, up_text, low_text, cell_text, out_text, top, foot"""
    im = ui.grad((54, 62, 76), (30, 34, 44)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "in"); t0 = a.get("t0", 0.3)
    # 목·머리 실루엣
    d.polygon([(30, 345), (40, 250), (80, 220), (110, 300), (120, 345)], fill=FUR_D, outline=INK)
    d.ellipse([40, 140, 160, 262], fill=FUR, outline=INK)
    d.polygon([(64, 156), (70, 96), (112, 146)], fill=FUR_D, outline=INK)
    d.line([(150, 256), (196, 252), (222, 250)], fill=INK)  # 입선
    d.polygon([(130, 176), (226, 212), (238, 226), (236, 248), (214, 258), (120, 266)], fill=FUR_L, outline=INK)
    d.ellipse([224, 222, 242, 244], fill=NOSE)
    d.rectangle([118, 176, 122, 180], fill=INK)  # 눈
    # 단면 속 통로
    for pts, c in ((LOW_PATH, PINK_D), (UP_PATH, PINK_D)):
        d.line(pts, fill=c, width=9, joint="curve")
    for pts in (LOW_PATH, UP_PATH): d.line(pts, fill=PINK, width=5, joint="curve")
    # 냄새 세포 자리(위 길 끝, 주름진 띠)
    hl_up = mode in ("up", "exhale"); hl_low = mode in ("low", "exhale")
    zc = GOLD if hl_up or mode == "in" else (150, 130, 70)
    for i in range(5):
        yy = 184 + i * 5; d.arc([104, yy - 6, 150, yy + 6], 180, 360, fill=zc, width=2)
    if hl_up and t >= t0: d.rectangle([100, 174, 154, 212], outline=GOLD)
    # 흐름 알갱이
    n = 9
    for i in range(n):
        ph = ((t - t0) * 0.45 + i / n) % 1.0
        if t < t0: break
        if mode == "exhale":
            q = along(LOW_PATH[::-1], ph); c = CYAN
            d.ellipse([q[0] - 2, q[1] - 2, q[0] + 2, q[1] + 2], fill=c)
        else:
            if i % 3 == 0:
                q = along(UP_PATH, ph); c = GOLD if mode != "low" else (110, 96, 60)
            else:
                q = along(LOW_PATH, ph); c = CYAN if mode != "up" else (70, 100, 120)
            d.ellipse([q[0] - 2, q[1] - 2, q[0] + 2, q[1] + 2], fill=c)
    if mode != "exhale" and t >= t0:  # 콧구멍 앞 들어오는 화살표
        arrow(d, 262, 234, 244, 234, CREAM, 2, 4)
    if mode == "exhale":
        pt = a.get("pile_t", t0); k = clamp((t - pt) / 2.5)
        rnd = random.Random(9)
        for i in range(int(4 + 22 * k)):
            px = rnd.uniform(108, 148); py = rnd.uniform(180, 206)
            d.rectangle([px, py, px + 1, py + 1], fill=GOLD)
        if t >= t0: arrow(d, 236, 252, 258, 262, CYAN, 2, 4)
    if hl_low and mode != "exhale" and t >= t0:
        arrow(d, 80, 300, 80, 336, CYAN, 2, 5)
    # 글
    if a.get("cell_text") and (hl_up or mode == "in") and t >= t0 + 0.4: label(d, 128, 130, a["cell_text"], GOLD)
    if a.get("up_text") and t >= t0 + 0.4: label(d, 200, 186, a["up_text"], GOLD if mode != "low" else (150, 130, 70))
    if a.get("low_text") and t >= t0 + 0.4: label(d, 180, 278, a["low_text"], CYAN if mode != "up" else (70, 100, 120))
    if a.get("out_text") and mode == "exhale" and t >= t0 + 0.4: label(d, 214, 290, a["out_text"], CYAN)
    frame(d, a)
    return im

def nosefront(t, a):
    """개 코 정면 확대(개략). mode=order(오른쪽 콧구멍(화면 왼쪽)이 r_t에, 왼쪽이 l_t에 켜짐)|dir(dir_t: 냄새가 화면 오른쪽에서 옴, 콧구멍이 그쪽으로 움직임)
    args: r_text, l_text, dir_text, top, foot"""
    im = ui.grad((60, 70, 84), (34, 40, 50)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "order")
    # 주둥이·코
    for sx in (1, -1):  # 귀
        d.polygon([(135 + sx * 70, 176), (135 + sx * 118, 112), (135 + sx * 104, 214)], fill=FUR_D, outline=INK)
    d.ellipse([20, 150, 250, 360], fill=FUR_L, outline=INK)
    for ex in (66, 204): d.ellipse([ex - 7, 172, ex + 7, 186], fill=INK); d.rectangle([ex - 3, 175, ex - 1, 177], fill=CREAM)
    d.line([135, 268, 135, 320], fill=FUR_D, width=2)
    d.arc([92, 296, 135, 334], 0, 150, fill=FUR_D, width=2); d.arc([135, 296, 178, 334], 30, 180, fill=FUR_D, width=2)
    wig = 0.0
    if mode == "dir":
        dt = a.get("dir_t", 0.6)
        if t >= dt: wig = math.sin((t - dt) * 14) * 2.5 + 3
    d.rounded_rectangle([70, 188, 200, 272], radius=30, fill=NOSE)
    for (cx, sgn, key) in ((102, -1, "r"), (168, 1, "l")):
        on = False
        if mode == "order":
            tt = a.get(f"{key}_t"); on = tt is not None and t >= tt
        else:
            on = sgn > 0 and wig > 0
        ox = wig if sgn > 0 else wig * 0.4
        c = GOLD if on else (14, 12, 12)
        d.ellipse([cx - 14 + ox, 222, cx + 14 + ox, 246], fill=c if on else (12, 10, 10), outline=GOLD if on else (70, 64, 64))
        # 옆으로 트인 틈
        d.line([cx + sgn * 12 + ox, 240, cx + sgn * 26 + ox, 254], fill=GOLD if on else (70, 64, 64), width=2)
        if on and mode == "order":
            for i in range(5):
                p = (t * 1.2 + i / 5) % 1
                py = 130 + p * 92; px = cx + math.sin(i * 2 + t) * 8
                d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=GOLD)
    if mode == "order":
        if a.get("r_text") and a.get("r_t") is not None and t >= a["r_t"]: label(d, 80, 286, a["r_text"], GOLD)
        if a.get("l_text") and a.get("l_t") is not None and t >= a["l_t"]: label(d, 196, 286, a["l_text"], GOLD)
    else:
        dt = a.get("dir_t", 0.6)
        scent(d, 236, 230, t, 10, GOLD, 4, 30, 50)
        if t >= dt:
            arrow(d, 250, 160, 214, 200, GOLD, 2, 5)
            if a.get("dir_text"): label(d, 190, 132, a["dir_text"], GOLD)
    frame(d, a)
    return im

def pies(t, a):
    """원 두 개 비율(개념도): left{label,pct,color}, right{label,pct,color}, t0, mid(가운데 아래 글), top, foot"""
    im = ui.grad((44, 50, 62), (24, 28, 36)); d = ImageDraw.Draw(im)
    t0 = a.get("t0", 0.3)
    for i, side in enumerate(("left", "right")):
        s = a.get(side, {}); cx = 72 + i * 126; cy = 222; r = 50
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(84, 90, 104), outline=CREAM)
        pct = s.get("pct", 0); k = eout((t - t0 - i * 0.6) / 1.0) if t >= t0 + i * 0.6 else 0
        c = col(s.get("color"), GOLD)
        if k > 0: d.pieslice([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * pct / 100 * k, fill=c, outline=INK)
        ui.ktext(d, (cx - FB11.getlength(s.get("label", "")) / 2, cy - r - 22), s.get("label", ""), CREAM, FB11)
        if k > 0:
            v = f"{round(pct * k)}%"
            ui.ktext(d, (cx - FB22.getlength(v) / 2, cy + r + 10), v, c, FB22)
    if a.get("mid") and t >= t0 + 1.6: ctext(d, 318, a["mid"], CREAM, F11)
    frame(d, a)
    return im

# ── 82편 KT-1 ──
PLANE, PLANE_D, PLANE_L = (176, 180, 182), (126, 130, 134), (206, 210, 212)
CANOPY = (60, 90, 110)

def prop(d, cx, cy, t, r=34, spin=True):
    """옆에서 본 프로펠러(날개 4장이 도는 흐림)"""
    d.ellipse([cx - 4, cy - r, cx + 4, cy + r], outline=(200, 204, 206))
    for i in range(4):
        an = t * 30 * spin + i * math.pi / 2
        yy = math.sin(an) * r
        d.line([cx, cy, cx + math.cos(an) * 3, cy + yy], fill=(70, 72, 76), width=3)
    d.polygon([(cx, cy - 9), (cx + 14, cy), (cx, cy + 9)], fill=PLANE_L, outline=INK)

ENG_PARTS = {"intake": (186, 234, "공기 흡입"), "comp": (150, 214, "압축기"), "burner": (112, 214, "연소실"),
             "turbine": (80, 214, "터빈"), "exhaust": (44, 230, "배기"), "gear": (218, 214, "감속 기어"), "prop": (250, 170, "프로펠러")}

def turboprop(t, a):
    """터보프롭 엔진 옆 단면(개략, 오른쪽=앞): 공기→압축→연소→터빈이 축으로 감속 기어·프로펠러를 돌림.
    args: hl=part, tags[{part:intake|comp|burner|turbine|exhaust|gear|prop,text,t,color}], shaft_t(축 회전 강조),
    split_t(추력 화살표: prop_text 큰 화살표·jet_text 작은 화살표), top, foot"""
    im = ui.grad((48, 54, 66), (26, 30, 38)); d = ImageDraw.Draw(im)
    cy = 230
    # 엔진 케이스
    d.rounded_rectangle([30, 196, 230, 264], radius=14, fill=(86, 92, 100), outline=CREAM)
    # 압축기 날개들
    hl = a.get("hl")
    def zone(part, x0, x1, base):
        c = base
        if hl == part: c = tuple(min(255, int(v * 1.35) + 20) for v in base)
        d.rectangle([x0, 204, x1, 256], fill=c)
    zone("comp", 134, 172, (110, 130, 150)); zone("burner", 98, 132, (150, 90, 60)); zone("turbine", 66, 96, (130, 120, 110))
    zone("gear", 202, 228, (120, 120, 96))
    for x in range(138, 170, 6): d.line([x, 206, x, 254], fill=(170, 190, 210))
    for x in range(70, 94, 6): d.line([x, 206, x, 254], fill=(190, 176, 160))
    # 불꽃
    if True:
        for i in range(4):
            fy = 214 + i * 10 + math.sin(t * 20 + i) * 2
            d.ellipse([104, fy, 126, fy + 6], fill=(250, 170, 60))
    # 축
    st = a.get("shaft_t")
    shc = GOLD if st is not None and t >= st and int((t - st) * 4) % 2 == 0 else (200, 200, 190)
    d.line([70, cy, 240, cy], fill=shc, width=3)
    for x in range(76, 236, 12):
        o = (t * 40) % 12
        d.line([x + o - 2, cy - 2, x + o + 2, cy + 2], fill=INK)
    # 감속 기어(큰 톱니·작은 톱니)
    for (gx, gy, gr) in ((214, cy - 10, 9), (214, cy + 8, 5)):
        d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], outline=GOLD if hl == "gear" else CREAM)
    prop(d, 246, cy, t, 44)
    # 공기 흐름(앞에서 들어와 뒤로)
    for i in range(8):
        p = (t * 0.6 + i / 8) % 1
        x = 230 - p * 200; y = cy + 30 if p < 0.15 else cy + 16 * math.sin(i)
        d.rectangle([x, y, x + 3, y + 1], fill=CYAN)
    # 배기
    for i in range(5):
        p = (t * 1.2 + i / 5) % 1
        d.ellipse([28 - p * 24, cy - 6 + i * 3 - p * 4, 34 - p * 24, cy - 2 + i * 3 - p * 4], fill=(170, 170, 176))
    for tg in a.get("tags", []):
        if t >= tg.get("t", 0):
            x, y, _ = ENG_PARTS.get(tg.get("part"), (135, 180, ""))
            up = tg.get("up", y < cy)
            ly = 150 if up else 290
            c = col(tg.get("color"), GOLD)
            d.line([x, y if up else 256, x, ly + (12 if up else 0)], fill=c)
            label(d, x, ly, tg.get("text") or ENG_PARTS[tg["part"]][2], c)
    sp = a.get("split_t")
    if sp is not None and t >= sp:
        k = eout((t - sp) / 0.6)
        arrow(d, 100, 300, 100 + 150 * k, 300, GOLD, 4, 7)
        if a.get("prop_text"): label(d, 176, 308, a["prop_text"], GOLD)
        if t >= sp + 0.8:
            k2 = eout((t - sp - 0.8) / 0.5)
            arrow(d, 20, 284, 20 + 30 * k2, 284, CYAN, 2, 4)
            if a.get("jet_text"): label(d, 50, 270, a["jet_text"], CYAN)
    frame(d, a)
    return im

def tandem(t, a):
    """하늘을 나는 프로펠러 훈련기 옆모습(개략, 오른쪽=앞), 앞뒤로 앉은 두 사람.
    args: front_t+front_text(앞좌석), back_t+back_text(뒷좌석), hl=front|back, chip, chip_t, top, foot"""
    im = sky(t); d = ImageDraw.Draw(im)
    by = 236 + math.sin(t * 1.4) * 2
    # 동체
    d.polygon([(14, by - 22), (60, by - 12), (210, by - 16), (236, by - 6), (240, by + 8), (212, by + 18), (60, by + 12), (20, by + 2)], fill=PLANE, outline=INK)
    d.polygon([(10, by - 56), (30, by - 56), (52, by - 12), (24, by - 10)], fill=PLANE_D, outline=INK)   # 수직 꼬리
    d.polygon([(110, by + 6), (170, by + 6), (150, by + 30), (96, by + 30)], fill=PLANE_D, outline=INK)  # 날개(옆에서)
    d.rectangle([60, by - 2, 210, by + 1], fill=PLANE_L)
    # 캐노피(길게, 앞이 낮고 뒤가 높음)
    d.chord([102, by - 54, 200, by - 2], 180, 360, fill=CANOPY, outline=INK)
    d.line([150, by - 52, 150, by - 14], fill=INK)
    def pilot(x, y, c, hlk):
        d.ellipse([x - 7, y - 16, x + 7, y - 2], fill=c, outline=INK)   # 헬멧
        d.rectangle([x - 4, y - 8, x + 6, y - 5], fill=(40, 40, 46))      # 바이저
        d.rectangle([x - 8, y - 2, x + 8, y + 12], fill=(90, 104, 72), outline=INK)
        if hlk: d.rectangle([x - 11, y - 19, x + 11, y + 14], outline=GOLD)
    hl = a.get("hl")
    pilot(172, by - 20, (236, 236, 230), hl == "front")   # 앞(학생)
    pilot(128, by - 26, (236, 236, 230), hl == "back")    # 뒤(교관), 조금 높게
    prop(d, 244, by + 1, t, 30)
    if a.get("front_text") and t >= a.get("front_t", 0.4): d.line([176, by - 38, 200, 160], fill=GOLD); label(d, 204, 148, a["front_text"], GOLD)
    if a.get("back_text") and t >= a.get("back_t", 1.2): d.line([126, by - 44, 90, 160], fill=CYAN); label(d, 80, 148, a["back_text"], CYAN)
    if a.get("chip") and t >= a.get("chip_t", 0.4): label(d, 135, 300, a["chip"], col(a.get("chip_color"), CREAM))
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "sniff":     _k(sniff, "군견 옆모습(개략). mode=search(실내 가방 5개 따라 걷다 pick 앞에 앉음: t0, find_t, pick)|trail(풀밭 냄새 자국 따라감)|burst(머리 크게, 킁킁 n번: t0, n, count_text '{n}번'). args: chip, chip_t, top, foot"),
    "nosecut":   _k(nosecut, "개 머리 옆 단면(개략, 오른쪽=코끝): 위 길(냄새 세포)·아래 길(폐). mode=in|low|up|exhale(pile_t 냄새 알갱이 쌓임). args: t0, up_text, low_text, cell_text, out_text, top, foot"),
    "nosefront": _k(nosefront, "개 코 정면 확대(개략). mode=order(r_t 오른쪽 콧구멍=화면 왼쪽, l_t 왼쪽, r_text, l_text)|dir(dir_t 냄새 오는 쪽 콧구멍 움직임, dir_text). args: top, foot"),
    "pies":      _k(pies, "원 두 개 비율(개념도): left{label,pct,color}, right{label,pct,color}, t0, mid(아래 글), top, foot"),
    "turboprop": _k(turboprop, "터보프롭 엔진 옆 단면(개략, 오른쪽=앞). hl=part, tags[{part:intake|comp|burner|turbine|exhaust|gear|prop,text,t,color,up}], shaft_t(축 깜빡), split_t+prop_text+jet_text(추력 화살표), top, foot"),
    "tandem":    _k(tandem, "하늘 나는 프로펠러 훈련기 옆모습(개략), 앞뒤 두 좌석. args: front_t+front_text, back_t+back_text, hl=front|back, chip, chip_t, top, foot"),
}
