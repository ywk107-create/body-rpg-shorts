"""49편 소나 원리(sonar·medium), 50편 6·25 전쟁 첫날(dawn50·radio50).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
모두 원리 설명·추모용 개략 그림(실제 함정·잠수함·지형과 다름, 거리 비율 무시)."""
import math, random
from PIL import ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, FB11
from kit import clamp, ease, eout
from kit_43_44 import chip_c, frame, arrow

SEA_T, SEA_B = (34, 84, 120), (8, 22, 40)
SKY_T, SKY_B = (120, 170, 210), (190, 214, 230)
HULL, HULL_D = (96, 104, 114), (60, 66, 74)
SUBC = (44, 50, 56)
PING = (150, 230, 255)

def mix(c1, c2, p):
    p = clamp(p); return tuple(int(c1[i] + (c2[i] - c1[i]) * p) for i in range(3))

# ---------------- 49편: 소나 ----------------
SURF = 150  # 수면 y

def ship(d, x, y, old=False):
    """수면 위 배(옆, 오른쪽이 앞). (x,y)=수면 위 배 중심"""
    c = (70, 60, 52) if old else HULL
    d.polygon([(x - 44, y - 10), (x + 40, y - 10), (x + 50, y - 16), (x + 34, y + 6), (x - 40, y + 6)], fill=c, outline=INK)
    if old:
        for i, h in enumerate((24, 30, 24)):
            d.rectangle([x - 26 + i * 22, y - 10 - h, x - 20 + i * 22, y - 10], fill=(40, 34, 30), outline=INK)
            d.rectangle([x - 26 + i * 22, y - 10 - h, x - 20 + i * 22, y - 10 - h + 5], fill=(170, 60, 40))
    else:
        d.rectangle([x - 16, y - 22, x + 14, y - 10], fill=mix(c, CREAM, 0.25), outline=INK)
        d.rectangle([x - 4, y - 34, x + 0, y - 22], fill=mix(c, CREAM, 0.25), outline=INK)
        for i in range(4): d.rectangle([x - 12 + i * 7, y - 19, x - 9 + i * 7, y - 16], fill=(40, 60, 80))
    d.rectangle([x - 6, y + 6, x + 6, y + 10], fill=(150, 150, 150), outline=INK)   # 송수신기(개략)

def sub(d, x, y, face=1, c=SUBC, s=1.0):
    """잠수함 옆 실루엣. (x,y)=중심"""
    L, R = 46 * s, 9 * s
    d.ellipse([x - L, y - R, x + L, y + R], fill=c, outline=INK)
    sx = x + face * 8 * s
    d.rectangle([sx - 8 * s, y - R - 10 * s, sx + 8 * s, y - R + 2], fill=c, outline=INK)
    tx = x - face * L
    d.polygon([(tx, y), (tx - face * 8 * s, y - 8 * s), (tx - face * 8 * s, y + 8 * s)], fill=c, outline=INK)
    d.ellipse([x + face * (L - 8 * s) - 3, y - 3, x + face * (L - 8 * s) + 3, y + 3], fill=(150, 150, 150))  # 앞쪽 소나(개략)

def iceberg(d, x, y):
    ice, sh = (226, 240, 246), (170, 200, 220)
    d.polygon([(x - 18, y), (x - 8, y - 26), (x + 4, y - 18), (x + 14, y - 34), (x + 24, y)], fill=ice, outline=INK)
    d.polygon([(x - 26, y), (x + 34, y), (x + 44, y + 40), (x + 16, y + 74), (x - 20, y + 66), (x - 36, y + 26)], fill=sh, outline=INK)

def dolphin(d, x, y, face=1):
    c = (120, 140, 160)
    P = lambda pts: [(x + face * px, y + py) for px, py in pts]
    d.polygon(P([(-26, 0), (-10, -7), (12, -7), (24, -3), (30, -1), (24, 2), (6, 6), (-16, 4)]), fill=c, outline=INK)
    d.polygon(P([(-2, -7), (2, -16), (8, -7)]), fill=c, outline=INK)
    d.polygon(P([(-26, 0), (-34, -7), (-32, 0), (-34, 7)]), fill=c, outline=INK)
    d.rectangle([x + face * 16 - 1, y - 4, x + face * 16 + 1, y - 2], fill=INK)

def fish(d, x, y, n=7, t=0):
    r = random.Random(5)
    for i in range(n):
        fx = x + r.uniform(-18, 18) + math.sin(t * 2 + i) * 2; fy = y + r.uniform(-12, 12)
        d.ellipse([fx - 4, fy - 2, fx + 4, fy + 2], fill=(190, 200, 210)); d.polygon([(fx - 4, fy), (fx - 7, fy - 2), (fx - 7, fy + 2)], fill=(190, 200, 210))

def sea_bg(t):
    im = ui.grad(SKY_T, SKY_B); d = ImageDraw.Draw(im)
    sea = ui.grad(SEA_T, SEA_B, h=H)
    im.paste(sea.crop((0, SURF, W, H)), (0, SURF))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 6):
        y = SURF + math.sin(x * 0.12 + t * 2.4) * 1.2
        d.rectangle([x, y - 1, x + 5, y], fill=(170, 210, 230))
    d.polygon([(0, 346), (40, 336), (90, 342), (150, 332), (210, 340), (270, 334), (270, H), (0, H)], fill=(40, 46, 40))
    r = random.Random(2)
    for i in range(14):   # 떠다니는 작은 입자
        px = (r.uniform(0, W) + t * r.uniform(2, 6)) % W; py = r.uniform(SURF + 10, 330)
        d.point((px, py), fill=(90, 130, 160))
    return im, d

def rings(d, cx, cy, r, c, arc=None, w=1):
    if r <= 0: return
    box = [cx - r, cy - r, cx + r, cy + r]
    if arc: d.arc(box, arc[0], arc[1], fill=c, width=w)
    else: d.ellipse(box, outline=c, width=w)

def sonar(t, a):
    """소나 단면(개략). mode=active(핑→반사→수신, timer)|passive(상대 소음을 듣기만)|exposed(핑을 적이 들음)|none
    args: src=ship|sub|dolphin|oldship, target=sub|iceberg|fish|none, t0, period, timer{total,label}, dist_text, dist_t, src_text, tgt_text, top, foot"""
    im, d = sea_bg(t)
    mode = a.get("mode", "active"); src = a.get("src", "ship"); tgt = a.get("target", "sub")
    t0 = a.get("t0", 0.3); per = a.get("period", 3.6)
    sx, sy = (64, SURF + 4) if src in ("ship", "oldship") else (62, 210)
    tx, ty = a.get("tx", 206), a.get("ty", 270 if tgt == "sub" else (SURF + 8 if tgt == "iceberg" else 280))
    if src == "ship": ship(d, sx, sy)
    elif src == "oldship": ship(d, sx, sy, old=True)
    elif src == "sub": sub(d, sx, sy, 1)
    elif src == "dolphin": dolphin(d, sx, sy, 1)
    if tgt == "sub": sub(d, tx, ty, -1, (54, 44, 44))
    elif tgt == "iceberg": iceberg(d, tx, ty)
    elif tgt == "fish": fish(d, tx, ty, t=t)
    ex, ey = (sx, sy + 10) if src in ("ship", "oldship") else (sx + 40, sy)
    hx, hy = (tx - 40, ty) if tgt == "sub" else ((tx - 30, ty + 20) if tgt == "iceberg" else (tx - 16, ty))
    D = math.hypot(hx - ex, hy - ey); v = D / 1.2
    tt = (t - t0) % per if t >= t0 else -1
    if mode in ("active", "exposed") and tt >= 0:
        r = v * tt
        fade = clamp(1 - r / (D * 1.6))
        for k in range(3):
            rr = r - k * 5
            if rr > 0: rings(d, ex, ey, rr, mix(SEA_B, PING, fade * (1 - k * 0.3)), (-10, 190) if src in ("ship", "oldship") else None)
        if mode == "active" and tt > 1.2 and tgt != "none":
            r2 = v * (tt - 1.2)
            if r2 < D + 4:
                for k in range(2):
                    rr = r2 - k * 5
                    if rr > 0: rings(d, hx, hy, rr, mix(SEA_B, GOLD, 0.9 - k * 0.3), (150, 250) if src in ("ship", "oldship") else (120, 240))
            if tt < 1.6:
                d.ellipse([hx - 4, hy - 4, hx + 4, hy + 4], fill=GOLD)
            if r2 >= D - 2 and tt < 2.4 + 0.6:
                d.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], outline=GOLD, width=2)
        if mode == "exposed" and tt > 1.2:
            if int(tt * 4) % 2 == 0:
                ui.chip(d, (tx - 10, ty - 34), "!", RED)
    if mode == "passive":
        # 표적이 내는 소음(물결 모양 점)이 퍼져 듣는 쪽에 닿음
        for k in range(5):
            rr = ((t * 26) + k * 22) % 130
            col = mix(SEA_B, (200, 160, 140), clamp(1 - rr / 130) * 0.9)
            rings(d, tx - 30, ty, rr, col, (150, 260))
        ph = (t * 0.8) % 1
        if t > t0 + 0.8:
            d.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], outline=CYAN, width=2)
        cx = (tx - 30 + ex) / 2
        if a.get("quiet_text") and t > t0:
            ui.chip(d, (sx - 34, sy - (52 if src in ("ship", "oldship") else 30)), a["quiet_text"], CYAN)
    tm = a.get("timer")
    if tm and mode == "active" and tt >= 0:
        sec = min(tt, 2.4) / 2.4 * tm.get("total", 2.0)
        s = f"{tm.get('label', '왕복')} {sec:.1f}초"
        ui.chip(d, (W - FB11.getlength(s) - 18, 112), s, GOLD if tt >= 2.4 else CREAM)
    if a.get("dist_text") and t >= a.get("dist_t", 2.6):
        y = 326; d.line([ex, y, hx, y], fill=GOLD, width=1)
        for x in (ex, hx): d.line([x, y - 4, x, y + 4], fill=GOLD)
        chip_c(d, y - 18, a["dist_text"], GOLD)
    if a.get("src_text"): ui.chip(d, (max(4, sx - 40), (sy + 22) if src not in ("ship", "oldship") else 118), a["src_text"], CYAN)
    if a.get("tgt_text"): ui.chip(d, (min(W - 70, tx - 34), ty + 18 if tgt != "iceberg" else ty + 80), a["tgt_text"], (200, 160, 140))
    frame(d, a)
    return im

def medium(t, a):
    """물속에서 전파·빛 vs 소리(개략): 위 줄 전파는 금방 약해짐, 아래 줄 소리는 멀리. args: radio_text, sound_text, t0, top, foot"""
    im = ui.grad((30, 70, 104), (8, 20, 36)); d = ImageDraw.Draw(im)
    t0 = a.get("t0", 0.3); x0 = 30
    for row, (cy, kind, txt) in enumerate(((176, "radio", a.get("radio_text", "전파·빛")), (272, "sound", a.get("sound_text", "소리")))):
        d.rectangle([x0 - 16, cy - 10, x0 - 2, cy + 10], fill=(150, 150, 150), outline=INK)
        p = clamp((t - t0 - row * 0.4) / 2.4)
        reach = (W - x0 - 10) * p
        if kind == "radio":
            for x in range(0, int(reach), 2):
                amp = 12 * math.exp(-x / 26)
                if amp < 0.6: break
                y = cy + math.sin(x * 0.45 - t * 9) * amp
                d.rectangle([x0 + x, y - 1, x0 + x + 1, y + 1], fill=mix((60, 80, 100), (255, 140, 110), amp / 12))
        else:
            for k in range(int(reach / 14) + 1):
                xx = x0 + k * 14
                if xx > x0 + reach: break
                c = mix((70, 110, 140), PING, 1 - k * 0.025)
                d.arc([xx - 10, cy - 14, xx + 10, cy + 14], -60, 60, fill=c, width=2)
        ui.chip(d, (x0 - 16, cy - 36), txt, (255, 150, 120) if kind == "radio" else CYAN)
    frame(d, a)
    return im

# ---------------- 50편: 6·25 첫날(추모 톤) ----------------
def hills(d, base, c, seed, amp, step=8):
    r = random.Random(seed); pts = [(0, H)]; y = base
    for x in range(0, W + step, step):
        y = max(base - amp, min(base + amp * 0.4, y + r.uniform(-6, 6))); pts.append((x, y))
    pts.append((W, H)); d.polygon(pts, fill=c)

def dawn50(t, a):
    """1950년 6월 새벽 능선(개략, 추모 톤). mode=quiet|flash(먼 능선에 희미한 섬광)|rain. args: t0, top, foot"""
    mode = a.get("mode", "quiet")
    lift = clamp(t / 6) * 0.25 + a.get("light", 0.0)
    im = ui.grad(mix((14, 18, 34), (60, 66, 90), lift), mix((40, 44, 60), (150, 130, 120), lift)); d = ImageDraw.Draw(im)
    t0 = a.get("t0", 0.4)
    if mode == "flash" and t >= t0:
        r = random.Random(7)
        for i in range(10):
            ft = r.uniform(0, 3.0); x = r.uniform(10, W - 10)
            q = ((t - t0 - ft) % 3.0)
            if 0 <= q < 0.35:
                k = 1 - q / 0.35
                for rr in (26, 16, 8):
                    d.ellipse([x - rr * 1.6, 244 - rr, x + rr * 1.6, 244 + rr * 0.3], fill=mix((60, 56, 70), (200, 150, 110), k * (1 - rr / 34)))
    hills(d, 250, (34, 36, 46), 3, 30)
    hills(d, 292, (24, 26, 32), 9, 26)
    hills(d, 330, (14, 16, 20), 13, 18)
    if mode == "rain" or a.get("rain"):
        r = random.Random(4)
        for i in range(60):
            x = (r.uniform(0, W) + t * 30) % W; y = (r.uniform(0, H) + t * 260) % 250 + 95
            d.line([x, y, x - 2, y + 6], fill=(120, 130, 150))
    frame(d, a)
    return im

def radio50(t, a):
    """옛 진공관 라디오가 놓인 방(개략, 추모 톤). on_t부터 다이얼 불빛·소리 결. args: on_t, text, text_t, top, foot"""
    im = ui.grad((54, 44, 36), (26, 22, 20)); d = ImageDraw.Draw(im)
    d.rectangle([150, 112, 238, 196], fill=(110, 120, 140), outline=INK)            # 창
    d.line([194, 112, 194, 196], fill=INK, width=3); d.line([150, 154, 238, 154], fill=INK, width=3)
    d.rectangle([0, 268, W, 345], fill=(70, 50, 36)); d.line([0, 268, W, 268], fill=INK, width=2)   # 탁자
    x, y = 70, 196
    d.rounded_rectangle([x, y, x + 120, y + 74], 10, fill=(120, 76, 44), outline=INK, width=2)
    d.rectangle([x + 10, y + 12, x + 58, y + 62], fill=(186, 160, 116), outline=INK)  # 스피커 천
    for i in range(6): d.line([x + 12, y + 18 + i * 8, x + 56, y + 18 + i * 8], fill=(150, 126, 90))
    on_t = a.get("on_t", 0.6); on = t >= on_t
    d.rectangle([x + 66, y + 14, x + 110, y + 30], fill=(255, 210, 120) if on else (90, 80, 60), outline=INK)
    for k in range(5): d.line([x + 70 + k * 9, y + 16, x + 70 + k * 9, y + 20], fill=INK)
    for k, cx in enumerate((x + 74, x + 100)):
        d.ellipse([cx - 8, y + 40, cx + 8, y + 56], fill=(70, 46, 30), outline=INK)
    if on:
        for k in range(3):
            rr = ((t - on_t) * 22 + k * 14) % 42 + 6
            c = mix((60, 46, 36), CREAM, clamp(1 - rr / 48) * 0.7)
            d.arc([x - rr, y + 37 - rr, x + rr, y + 37 + rr], 150, 210, fill=c, width=2)
            d.arc([x + 120 - rr, y + 37 - rr, x + 120 + rr, y + 37 + rr], -30, 30, fill=c, width=2)
    if a.get("text") and t >= a.get("text_t", 1.0):
        chip_c(d, 130 if not a.get("top") else 124, a["text"], CREAM)
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "sonar":  _k(sonar, "소나 단면(개략): mode=active(핑→반사→수신)|passive(듣기만)|exposed(핑을 적이 들음)|none, src=ship|sub|dolphin|oldship, target=sub|iceberg|fish|none, t0, period, timer{total,label}, dist_text, dist_t, src_text, tgt_text, quiet_text, top, foot"),
    "medium": _k(medium, "물속 전파·빛(금방 약해짐) vs 소리(멀리). args: radio_text, sound_text, t0, top, foot"),
    "dawn50": _k(dawn50, "1950년 새벽 능선(추모 톤): mode=quiet|flash(먼 섬광)|rain, light, t0, top, foot"),
    "radio50": _k(radio50, "옛 진공관 라디오 방(추모 톤): on_t, text, text_t, top, foot"),
}
