"""27편(판문점 JSA) 그림. 관광·언론에 공개된 겉모습만 단순화(건물 수·배치·비율은 개략, 사람·경비 없음).
f(t, a) → 270x480 RGB"""
import math
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, F11, FB11
from kit import clamp, ease, col

GRAY = (110, 116, 120)
BLUE = (64, 128, 200); BLUE_D = (40, 84, 140)
SILV = (168, 172, 176); SILV_D = (118, 122, 128)
CONC = (196, 192, 180); GRAVEL = (146, 136, 112)

def chip_c(d, x, y, s, c):
    w = FB11.getlength(s) + 12; ui.chip(d, (clamp(x - w / 2, 4, W - w - 4), y), s, c)

def foot(d, s): ui.ktext(d, (8, 338), s, GRAY, F11)

def blink(t, t0, hz=3): return t >= t0 and int((t - t0) * hz) % 2 == 0

def dash_h(d, x0, x1, y, c, on=5, off=3, w=2):
    x = x0
    while x < x1:
        d.rectangle([x, y, min(x + on, x1) - 1, y + w - 1], fill=c); x += on + off

# ---------------- 회담장 건물 줄(남쪽에서 본 모습) ----------------
ROW = [("g", 16), ("b", 66), ("b", 116), ("b", 166), ("g", 216)]  # 개략: 가운데 파란 건물, 양옆 회색

def jsa(t, a):
    """args: hl=blue|gray(테두리 깜빡), hl_t, hl_text, mdl_t(분계선 점선), sides(북·남 표시), back_text, foot"""
    im = ui.grad((120, 160, 196), (206, 212, 200)); d = ImageDraw.Draw(im)
    ui.mountains(d, 128, (120, 138, 128), 3, 18, 6)
    d.rectangle([0, 150, W, H], fill=GRAVEL)
    for i in range(0, W, 7):  # 자갈 점
        for j in range(152, 250, 9): d.point((i + (j * 3) % 5, j), fill=(126, 118, 98))
    # 뒤쪽 큰 건물(북측)
    d.rectangle([68, 104, 202, 152], fill=(150, 150, 146), outline=INK)
    d.rectangle([62, 98, 208, 106], fill=(120, 120, 118), outline=INK)
    for x in range(76, 198, 12): d.rectangle([x, 112, x + 5, 148], fill=(118, 120, 122))
    if a.get("back_text"): chip_c(d, 135, 160, a["back_text"], CREAM)
    # 남쪽 콘크리트 바닥
    d.rectangle([0, 256, W, 340], fill=CONC)
    for x in range(0, W, 30): d.line([x, 256, x - 20, 340], fill=(180, 176, 164))
    # 분계선 콘크리트 턱(건물 사이에 보임)
    d.rectangle([0, 250, W, 256], fill=(222, 220, 210), outline=INK)
    hl, ht = a.get("hl"), a.get("hl_t", 0.6)
    for kind, x in ROW:
        c, cd = (BLUE, BLUE_D) if kind == "b" else (SILV, SILV_D)
        d.rectangle([x, 186, x + 38, 196], fill=cd, outline=INK)          # 지붕
        d.rectangle([x + 2, 196, x + 36, 276], fill=c, outline=INK)       # 앞면
        for wx in (x + 6, x + 24): d.rectangle([wx, 208, wx + 8, 222], fill=(210, 230, 240), outline=INK)
        d.rectangle([x + 14, 244, x + 24, 276], fill=cd, outline=INK)     # 문
        on = (hl == "blue" and kind == "b") or (hl == "gray" and kind == "g")
        if on and blink(t, ht): d.rectangle([x - 1, 184, x + 39, 278], outline=GOLD, width=2)
    if hl and t >= ht and a.get("hl_text"):
        xs = [x for k, x in ROW if (k == "b") == (hl == "blue")]
        chip_c(d, (min(xs) + max(xs) + 38) / 2, 160, a["hl_text"], GOLD)
    mt = a.get("mdl_t")
    if mt is not None and t >= mt:
        p = ease(clamp((t - mt) / 1.0)); dash_h(d, 0, int(W * p), 252, RED)
        if p >= 1: chip_c(d, 135, 286, a.get("mdl_text", "군사분계선"), RED)
    if a.get("sides", True):
        ui.chip(d, (6, 160), "북", SILV); ui.chip(d, (6, 300), "남", CONC)
    foot(d, a.get("foot", "개략도 · 건물 수·배치 단순화"))
    return im

# ---------------- 회의실 안(위에서 본 모습) ----------------
def confroom(t, a):
    """args: mdl_t(마이크 선=분계선 강조), mdl_text, walk[t0,t1](방문객 점이 북측으로), walk_text, foot"""
    im = Image.new("RGB", (W, H), (30, 36, 44)); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 26, 96, 244, 318
    d.rectangle([x0, y0, x1, y1], fill=BLUE_D, outline=INK)
    d.rectangle([x0 + 6, y0 + 6, x1 - 6, y1 - 6], fill=(178, 168, 146))
    for x in range(x0 + 6, x1 - 6, 12):
        for y in range(y0 + 6, y1 - 6, 12):
            if (x // 12 + y // 12) % 2: d.rectangle([x, y, x + 11, y + 11], fill=(168, 158, 136))
    for dy, s in ((y0, "북측 문"), (y1 - 6, "남측 문")):  # 양쪽 문
        d.rectangle([118, dy, 152, dy + 6], fill=(220, 214, 196), outline=INK)
    ui.ktext(d, (118, y0 - 16), "북측 문", CREAM, F11); ui.ktext(d, (118, y1 + 4), "남측 문", CREAM, F11)
    my = 207
    for cx in range(82, 196, 22):  # 의자
        for cy in (174, 232): d.rectangle([cx, cy, cx + 10, cy + 10], fill=(110, 80, 60), outline=INK)
    d.rectangle([70, 188, 200, 226], fill=(58, 112, 76), outline=INK)  # 녹색 천 탁자
    d.line([72, my, 198, my], fill=(30, 30, 30), width=2)               # 마이크 선
    for mx in (96, 135, 174): d.rectangle([mx - 2, my - 3, mx + 2, my + 3], fill=(60, 60, 60))
    mt = a.get("mdl_t")
    if mt is not None and t >= mt:
        p = ease(clamp((t - mt) / 1.0)); dash_h(d, x0 + 6, x0 + 6 + int((x1 - x0 - 12) * p), my - 1, RED)
        if p >= 1: chip_c(d, 135, 236 + 20, a.get("mdl_text", "마이크 선 = 분계선"), RED)
    wk = a.get("walk")
    if wk:
        p = ease(clamp((t - wk[0]) / (wk[1] - wk[0]))); vy = 290 - 150 * p; vx = 222
        d.ellipse([vx - 5, vy - 5, vx + 5, vy + 5], fill=GOLD, outline=INK)
        if vy < my and blink(t, wk[0], 2) or (p >= 1): chip_c(d, 200, 120, a.get("walk_text", "여기부터 북측"), GOLD)
    ui.chip(d, (6, 64), "북", SILV); ui.chip(d, (6, 300), "남", CONC)
    ui.ktext(d, (40, 340), a.get("foot", "개략도 · 위에서 본 모습"), GRAY, F11)
    return im

# ---------------- 콘크리트 경계석(옆에서 본 단면) ----------------
def person(d, x, y, s, phase, c):
    """옆모습 실루엣(발 위치 x,y), 키 170cm*s"""
    h = 170 * s; hd = h * 0.12
    sw = math.sin(phase) * h * 0.12
    d.line([x, y - h * 0.48, x + sw, y], fill=c, width=max(2, int(h * 0.06)))
    d.line([x, y - h * 0.48, x - sw, y], fill=c, width=max(2, int(h * 0.06)))
    d.rectangle([x - h * 0.08, y - h * 0.84, x + h * 0.08, y - h * 0.46], fill=c)
    d.ellipse([x - hd / 2, y - h, x + hd / 2, y - h + hd], fill=c)

def curb(t, a):
    """args: s(픽셀/cm, 기본 2.0=확대), ruler_t, h_text, w_text, cross[t0,t1](두 사람이 넘어감), chip, chip_t, foot"""
    s = a.get("s", 2.0); gy = 282
    im = ui.grad((150, 180, 206), (214, 216, 206)); d = ImageDraw.Draw(im)
    for x in (14, 64, 168, 218): d.rectangle([x, 196, x + 38, 250], fill=(140, 170, 200) if x in (64, 168) else (186, 190, 194))
    d.rectangle([0, 250, W, gy], fill=(200, 198, 188))
    cw, ch = 50 * s, 5 * s; cx0 = 135 - cw / 2
    d.rectangle([0, gy, cx0 + cw / 2, H], fill=CONC); d.rectangle([cx0 + cw / 2, gy, W, H], fill=GRAVEL)
    for i in range(int(cx0 + cw) + 2, W, 6): d.point((i, gy + 3 + i % 4), fill=(120, 110, 90))
    d.rectangle([cx0, gy - ch, cx0 + cw, gy + 14], fill=(226, 224, 216), outline=INK)
    ui.chip(d, (6, 130), "남", CONC); ui.chip(d, (W - 30, 130), "북", SILV)
    rt = a.get("ruler_t")
    if rt is not None and t >= rt:
        p = ease(clamp((t - rt) / 0.8)); yy = gy + 24
        d.line([cx0, yy, cx0 + cw * p, yy], fill=RED, width=2)
        for xx in (cx0, cx0 + cw * p): d.line([xx, yy - 4, xx, yy + 4], fill=RED, width=2)
        hx = cx0 + cw + 8
        d.line([hx, gy, hx, gy - ch * p], fill=RED, width=2)
        if p >= 1:
            chip_c(d, 135, yy + 8, a.get("w_text", "폭 약 50cm"), RED)
            chip_c(d, min(hx + 40, W - 50), gy - ch - 30, a.get("h_text", "높이 약 5cm"), GOLD)
    cr = a.get("cross")
    if cr:
        p = clamp((t - cr[0]) / (cr[1] - cr[0])); x = 40 + 190 * ease(p)
        for dx, c in ((0, (54, 60, 70)), (12, (80, 86, 96))):
            lift = ch + 2 if abs(x + dx - 135) < cw / 2 + 4 else 0
            person(d, x + dx, gy - lift, s, p * 18 + dx, c)
    if a.get("chip") and t >= a.get("chip_t", 0.5): chip_c(d, 135, 90, a["chip"], GOLD)
    foot(d, a.get("foot", "개념도 · 수치는 언론 보도 기준"))
    return im

KIT = {
    "jsa":      (jsa, [], set(), "판문점 회담장 건물 줄(남쪽에서 본 개략도, 사람 없음). args: hl=blue|gray, hl_t, hl_text, mdl_t, mdl_text, sides, back_text, foot"),
    "confroom": (confroom, [], set(), "회의실을 위에서 본 개략도: 녹색 탁자·마이크 선=분계선. args: mdl_t, mdl_text, walk[t0,t1], walk_text, foot"),
    "curb":     (curb, [], set(), "콘크리트 경계석 옆 단면 + 자(폭·높이), 두 사람 넘어가기. args: s(픽셀/cm), ruler_t, h_text, w_text, cross[t0,t1], chip, chip_t, foot"),
}
