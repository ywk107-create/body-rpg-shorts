"""17편(K21 수상도하)·18편(잠수함 부상·잠항) 원리 그림. 모두 개략도(실물 구조·치수 아님). f(t, a) → 270x480 RGB, 본문 95~345
swim    : K21 측면 + 수면. 부양장치가 부풀고, 무게·부력 화살표, 밀어낸 물 강조, 궤도 추진
ballast : 잠수함 측면 단면. 앞뒤 밸러스트탱크 물 높이, 벤트(공기 배출), 고압공기 불어내기, 수평타"""
import math
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, F11, FB11
from kit import clamp, ease, center_text
from kit_arms import keyval

OL = [(34, 40, 22), (52, 60, 32), (78, 88, 48), (104, 116, 64), (140, 150, 90)]
WATER, DEEP, FOAM = (36, 96, 132), (16, 52, 82), (170, 214, 224)
STEEL, STEEL_L, STEEL_D = (96, 104, 112), (140, 148, 156), (54, 60, 68)
BAG, BAG_L = (176, 128, 64), (222, 178, 104)

def span(a, key, t):
    """args[key]=[t0,t1] → 진행률 0~1. 없으면 0, 숫자 1이면 처음부터 완료"""
    v = a.get(key)
    if v is None: return 0.0
    if not isinstance(v, list): return float(v)
    return ease((t - v[0]) / max(1e-6, v[1] - v[0]))

def sky_sea(surf, t):
    im = ui.grad((88, 132, 178), (178, 200, 204)); d = ImageDraw.Draw(im)
    for y in range(int(surf), H, 6):
        p = clamp((y - surf) / 180)
        d.rectangle([0, y, W, y + 5], fill=tuple(int(WATER[i] + (DEEP[i] - WATER[i]) * p) for i in range(3)))
    return im

def waves(d, surf, t):
    for x in range(0, W, 6):
        y = surf + round(math.sin(x / 17 + t * 2.4) * 1.5)
        d.rectangle([x, y, x + 4, y + 1], fill=FOAM)

def arrow(d, x, y0, y1, c, width=8):
    s = 1 if y1 > y0 else -1; yh = y1 - 12 * s
    d.polygon([(x - width / 2, y0), (x + width / 2, y0), (x + width / 2, yh), (x + width, yh), (x, y1), (x - width, yh), (x - width / 2, yh)], fill=c, outline=INK)

def forces(d, cx, cy, a, t, top, bot):
    """arrows{t, w(무게 길이), b(부력 길이)[고정값 또는 [시작,끝,t0,t1]], x}"""
    f = a.get("arrows")
    if not f or t < f.get("t", 0): return
    def L(v):
        if not isinstance(v, list): return v
        return v[0] + (v[1] - v[0]) * ease((t - v[2]) / max(1e-6, v[3] - v[2]))
    g = ease((t - f.get("t", 0)) / 0.4); lw, lb = L(f.get("w", 50)) * g, L(f.get("b", 50)) * g
    x = f.get("x", cx)
    if lw > 13:
        arrow(d, x - 24, top - lw, top, RED); ui.ktext(d, (x - 36 - FB11.getlength("무게"), top - lw / 2 - 7), "무게", RED, FB11)
    if lb > 13:
        arrow(d, x + 24, bot + lb, bot, CYAN); ui.ktext(d, (x + 36, bot + lb / 2 - 7), "부력", CYAN, FB11)

# ---------------- K21 수상도하 ----------------
def swim(t, a):
    """args: pose[[t, sink]] (sink=차체 바닥이 수면 아래로 잠긴 px, 클수록 가라앉음. 기본 40), bags(부양장치 부풀기 [t0,t1] 또는 1),
       vane(파도막이 세우기 [t0,t1] 또는 1), arrows{t,w,b,x}, disp(밀어낸 물 강조 시각)+disp_text, move(궤도 추진 시작 시각), pump(배수 시작 시각), top"""
    surf = 232; sink = keyval(a.get("pose", [[0, 40]]), t, 1)[0]
    bob = math.sin(t * 2.2) * 1.5; base = surf + sink + bob  # 차체 바닥(궤도 아래) y
    mv = a.get("move"); moving = mv is not None and t >= mv
    cx = 128 + (ease((t - mv) / 5) * 14 if moving else 0)
    im = sky_sea(surf, t); d = ImageDraw.Draw(im)
    x0, x1 = cx - 82, cx + 82
    # 궤도·바퀴
    d.rounded_rectangle([x0 + 2, base - 22, x1 - 10, base], 11, fill=(58, 54, 46), outline=INK)
    spin = (t - mv) * 7 if moving else 0
    for i in range(6):
        wx, wy = x0 + 15 + i * 26, base - 11
        d.ellipse([wx - 9, wy - 9, wx + 9, wy + 9], fill=OL[2], outline=INK)
        d.line([wx, wy, wx + 6 * math.cos(spin + i), wy + 6 * math.sin(spin + i)], fill=OL[4], width=2)
    # 차체·포탑
    d.polygon([(x0, base - 20), (x0, base - 52), (x1 - 40, base - 52), (x1 + 8, base - 32), (x1 - 6, base - 20)], fill=OL[3], outline=INK)
    d.line([x0 + 1, base - 51, x1 - 40, base - 51], fill=OL[4])
    d.polygon([(cx - 36, base - 52), (cx - 28, base - 70), (cx + 22, base - 70), (cx + 34, base - 52)], fill=OL[2], outline=INK)
    d.line([cx + 24, base - 63, cx + 90, base - 63], fill=INK, width=5); d.line([cx + 24, base - 63, cx + 90, base - 63], fill=OL[4], width=2)
    d.line([cx - 22, base - 70, cx - 24, base - 96], fill=INK)
    vn = span(a, "vane", t)
    if vn > 0:  # 차체 앞 파도막이: 눕혀 있다가 선다
        ang = math.radians(10 + 65 * vn); hx, hy = x1 - 8, base - 40
        d.line([hx, hy, hx + 28 * math.cos(ang), hy - 28 * math.sin(ang)], fill=INK, width=6)
        d.line([hx, hy, hx + 28 * math.cos(ang), hy - 28 * math.sin(ang)], fill=GOLD, width=3)
    bg_ = span(a, "bags", t)
    if bg_ > 0:  # 차체 옆 부양장치(공기주머니)
        h = 4 + 20 * bg_; by = base - 30
        for i in range(5):
            bx = x0 + 3 + i * 31
            d.rounded_rectangle([bx, by - h / 2, bx + 29, by + h / 2], min(9, h / 2), fill=BAG, outline=INK)
            d.line([bx + 6, by - h / 2 + 3, bx + 22, by - h / 2 + 3], fill=BAG_L)
    pm = a.get("pump")
    if pm is not None and t >= pm:
        for k in range(14):
            p = ((t - pm) * 1.8 + k / 14) % 1
            px, py = x0 - 2 - p * 30, base - 44 - math.sin(p * math.pi * 0.75) * 20 + p * 20
            d.rectangle([px, py, px + 2, py + 2], fill=FOAM)
    # 물: 잠긴 부분을 반투명하게 덮음
    over = im.copy(); od = ImageDraw.Draw(over); od.rectangle([0, surf, W, H], fill=WATER)
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).rectangle([0, surf, W, H], fill=105)
    im.paste(over, (0, 0), mask); d = ImageDraw.Draw(im)
    dp = a.get("disp")
    if dp is not None and t >= dp:  # 밀어낸 물 = 수면 아래 차체 부피
        top_, bot_ = surf + 2, base
        if bot_ - top_ > 6:
            d.rectangle([x0 - 2, top_, x1 + 2, bot_ + 2], outline=CYAN if int(t * 4) % 2 else CREAM, width=2)
            for k in range(int(x0) + 4, int(x1) - 8, 12): d.line([k, bot_ - 2, k + 8, top_ + 4], fill=CYAN)
            center_text(d, base + 64 if a.get("arrows") else base + 10, a.get("disp_text", "밀어낸 물"), CYAN, FB11)
    waves(d, surf, t)
    if moving:
        for k in range(22):
            p = ((t - mv) * 0.9 + k / 22) % 1; px = x0 - p * 60
            d.rectangle([px, surf - 2 + (k % 3) * 3, px + 6 - p * 4, surf - 1 + (k % 3) * 3], fill=FOAM)
        for k in range(6):
            px = x0 + 10 - ((t - mv) * 46 + k * 21) % 90
            d.line([px, base - 4 + (k % 2) * 7, px - 10, base - 4 + (k % 2) * 7], fill=FOAM)
    forces(d, cx, base, a, t, base - 100, base + 4)
    if a.get("top"): center_text(d, 96, a["top"], INK, FB11)
    return im

# ---------------- 잠수함 밸러스트탱크 ----------------
def ballast(t, a):
    """args: pose[[t, y(선체 중심, 수면=170), fill(탱크 물 0~1), pitch°(+=함수 숙임)]], vent[t0,t1](위 밸브 열림·공기 배출·아래로 물 유입),
       blow[t0,t1](고압공기 → 탱크, 물이 아래로 빠짐), arrows{t,w,b}, planes(수평타 강조·움직임 시작 시각), labels{tank,hull,air}(표시 시각), top"""
    surf = 170
    y, fill, pitch = keyval(a.get("pose", [[0, 178, 0, 0]]), t, 3)
    bob = math.sin(t * 2) * 1.2
    im = sky_sea(surf, t); d = ImageDraw.Draw(im); waves(d, surf, t)
    lay = Image.new("RGBA", (230, 100), (0, 0, 0, 0)); s = ImageDraw.Draw(lay); cx, cy = 115, 58
    X = lambda v: cx + v; Y = lambda v: cy + v
    # 함교(세일)·마스트
    s.polygon([(X(-4), Y(-24)), (X(0), Y(-46)), (X(28), Y(-46)), (X(32), Y(-24))], fill=STEEL, outline=INK)
    s.line([X(10), Y(-46), X(10), Y(-55)], fill=INK, width=2)
    # 꼬리날개·추진기
    s.polygon([(X(-96), Y(-6)), (X(-106), Y(-28)), (X(-92), Y(-28)), (X(-78), Y(-10))], fill=STEEL_D, outline=INK)
    s.line([X(-108), Y(-12), X(-108), Y(12)], fill=INK, width=3)
    s.ellipse([X(-106), Y(-27), X(106), Y(27)], fill=STEEL, outline=INK, width=2)
    s.arc([X(-102), Y(-24), X(102), Y(24)], 200, 340, fill=STEEL_L, width=2)
    # 가운데 내압선체(사람이 타는 곳)
    s.rounded_rectangle([X(-44), Y(-17), X(44), Y(17)], 12, fill=(58, 64, 52), outline=INK)
    for k in range(-30, 31, 15): s.rectangle([X(k), Y(-4), X(k) + 5, Y(1)], fill=GOLD)
    vt, bl = a.get("vent"), a.get("blow")
    venting = vt is not None and vt[0] <= t < vt[1]; blowing = bl is not None and bl[0] <= t < bl[1]
    boxes = [(X(-84), X(-49)), (X(49), X(88))]
    for bx0, bx1 in boxes:  # 밸러스트탱크
        top_, bot_ = Y(-15), Y(15)
        s.rectangle([bx0, top_, bx1, bot_], fill=(196, 214, 220), outline=INK)
        lv = bot_ - (bot_ - top_ - 1) * clamp(fill)
        if fill > 0.05: s.rectangle([bx0 + 1, lv, bx1 - 1, bot_ - 1], fill=(40, 120, 170))
        mx = (bx0 + bx1) / 2
        vo = vt is not None and t >= vt[0] and t < vt[1]
        s.rectangle([mx - 5, Y(-25 if vo else -22), mx + 5, Y(-20 if vo else -18)], fill=GOLD if vo else STEEL_D, outline=INK)
        s.rectangle([mx - 6, bot_ + 5, mx + 6, bot_ + 10], fill=INK)  # 아래 구멍(해수 통로)
    if bl is not None:  # 고압공기통·배관
        on = t >= bl[0]
        for k in range(3): s.rounded_rectangle([X(-20) + k * 14, Y(5), X(-10) + k * 14, Y(15)], 4, fill=CYAN if on else STEEL_L, outline=INK)
        if on:
            for x_ in range(int(X(-49)), int(X(49)), 6):
                if not (X(-20) <= x_ <= X(18)): s.rectangle([x_, Y(10), x_ + 3, Y(11)], fill=CYAN)
    pl = a.get("planes"); pang = math.sin((t - pl) * 2.2) * 0.45 if pl is not None and t >= pl else 0
    for px_, py_ in ((X(-90), Y(8)), (X(66), Y(20))):
        dx_, dy_ = 15 * math.cos(pang), 15 * math.sin(pang)
        s.line([px_ - dx_, py_ - dy_, px_ + dx_, py_ + dy_], fill=INK, width=7)
        s.line([px_ - dx_, py_ - dy_, px_ + dx_, py_ + dy_], fill=GOLD if pl is not None and t >= pl else STEEL_L, width=3)
    r = lay.rotate(-pitch, resample=Image.NEAREST, center=(cx, cy))
    ox, oy = 135 - cx, int(y + bob) - cy
    im.paste(r, (ox, oy), r); d = ImageDraw.Draw(im)
    mids = [135 - 66, 135 + 68]
    for mx in mids:
        if venting:
            for k in range(9):  # 위로 빠지는 공기, 아래로 들어오는 물
                p = ((t - vt[0]) * 1.5 + k / 9) % 1
                bx, by = mx + math.sin(k * 2 + t * 6) * 5, y - 24 - p * 40
                d.ellipse([bx - 2, by - 2, bx + 2 + k % 2, by + 2 + k % 2], outline=CREAM)
            q = ((t - vt[0]) * 2) % 1
            arrow(d, mx, y + 58 - q * 8, y + 32 - q * 4, (90, 180, 220), 6)
        if blowing:
            q = ((t - bl[0]) * 2) % 1
            arrow(d, mx, y + 28 + q * 6, y + 54 + q * 8, (90, 180, 220), 6)
            for k in range(8):
                p = ((t - bl[0]) * 1.4 + k / 8) % 1
                d.rectangle([mx - 10 + (k * 7) % 20, y + 30 + p * 34, mx - 8 + (k * 7) % 20, y + 32 + p * 34], fill=FOAM)
    lb = a.get("labels", {})
    if "tank" in lb and t >= lb["tank"]:
        ui.callout(d, (mids[0], y + 2), (10, 288), "밸러스트탱크", CYAN)
        ui.callout(d, (mids[1], y + 2), (262, 288), "밸러스트탱크", CYAN)
    if "hull" in lb and t >= lb["hull"]: ui.callout(d, (135, y - 8), (262, 112), "사람이 타는 내압선체", GOLD)
    if "air" in lb and t >= lb["air"]: ui.callout(d, (135, y + 12), (10, 312), "고압 공기통", CYAN)
    forces(d, 135, y, a, t, y - 62, y + 32)
    if a.get("top"): center_text(d, 96, a["top"], INK, FB11)
    return im

KIT = {
    "swim": (swim, [], set(), "K21 수상도하 원리(개략). args: pose[[t,sink(잠긴 px)]], bags[t0,t1]|1, vane[t0,t1]|1, arrows{t,w,b,x}, disp(t)+disp_text, move(t), pump(t), top"),
    "ballast": (ballast, [], set(), "잠수함 밸러스트탱크 원리(개략). args: pose[[t,y(수면170),fill 0~1,pitch°]], vent[t0,t1], blow[t0,t1], arrows{t,w,b}, planes(t), labels{tank,hull,air}, top"),
}
