"""67편 애프터버너(jetcut·tradeoff), 68편 행군 물집(blister).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
원리 설명용 개략 그림(실제 엔진 치수·피부 두께와 다름)."""
import math
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD, F11, FB11
from kit import clamp, ease, eout, col
from kit_43_44 import frame, arrow

AIR = (120, 190, 240)
HOTC = (255, 170, 60)
GAS = (150, 150, 158)
METAL, METAL_D = (120, 128, 140), (78, 84, 96)

def label(d, x, y, s, c=CREAM, anchor="c"):
    w = F11.getlength(s)
    x0 = x - w / 2 if anchor == "c" else x
    d.rectangle([x0 - 2, y - 1, x0 + w + 2, y + 12], fill=(16, 18, 24))
    ui.ktext(d, (x0, y), s, c, F11)

# ── 제트엔진 단면 ──
EY = 215          # 엔진 중심선
SEG = {"intake": (18, 52), "comp": (52, 100), "burner": (100, 128), "turbine": (128, 156),
       "ab": (156, 214), "nozzle": (214, 248)}

def jetcut(t, a):
    """제트엔진 옆 단면(왼쪽=공기 들어옴). args: ab_t(애프터버너 켜지는 시각, 없으면 꺼진 상태), air_t(배기에 남은 공기 표시),
    hl=burner|turbine|ab|nozzle(강조 부위), tags[{part,text,t}](부위 이름표: intake|comp|burner|turbine|ab|nozzle|ring|holder), top, foot"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im)
    ab_t = a.get("ab_t"); on = ab_t is not None and t >= ab_t
    kab = ease(clamp((t - ab_t) / 0.6)) if on else 0.0
    air_on = a.get("air_t") is not None and t >= a["air_t"]
    hl = a.get("hl")
    # 몸통(바깥 케이스)
    def hh(part):  # 반높이
        if part == "intake": return 22
        if part in ("comp", "burner"): return 24 if part == "comp" else 26
        if part == "turbine": return 24
        if part == "ab": return 28
        return 0
    x0, x1 = SEG["intake"]
    d.polygon([(x0, EY - 14), (x1, EY - 22), (x1, EY + 22), (x0, EY + 14)], fill=METAL_D, outline=INK)
    for part in ("comp", "burner", "turbine", "ab"):
        xa, xb = SEG[part]; h = hh(part)
        c = {"comp": METAL, "burner": (150, 80, 50), "turbine": METAL, "ab": (92, 98, 110)}[part]
        if hl == part: c = tuple(min(255, v + 40) for v in c)
        d.rectangle([xa, EY - h, xb, EY + h], fill=c, outline=INK)
    # 압축기 날개
    for i in range(6):
        x = 56 + i * 8
        d.line([x, EY - 20, x, EY - 6], fill=(200, 206, 214)); d.line([x, EY + 6, x, EY + 20], fill=(200, 206, 214))
    # 터빈 날개
    for i in range(3):
        x = 134 + i * 8
        d.line([x, EY - 20, x, EY - 6], fill=(220, 190, 140)); d.line([x, EY + 6, x, EY + 20], fill=(220, 190, 140))
    d.rectangle([52, EY - 4, 156, EY + 4], fill=(60, 64, 74))  # 축
    # 연소기 불
    xa, xb = SEG["burner"]
    for i in range(5):
        y = EY - 18 + i * 9 + math.sin(t * 14 + i) * 2
        d.ellipse([xa + 6, y - 3, xb - 6, y + 3], fill=HOTC if i % 2 else (255, 214, 120))
    # 노즐: 켜면 열림
    xn0, xn1 = SEG["nozzle"]
    open_h = 16 + 10 * kab
    d.polygon([(xn0, EY - 28), (xn1, EY - open_h), (xn1, EY - open_h - 4), (xn0, EY - 32)], fill=METAL, outline=INK)
    d.polygon([(xn0, EY + 28), (xn1, EY + open_h), (xn1, EY + open_h + 4), (xn0, EY + 32)], fill=METAL, outline=INK)
    if hl == "nozzle":
        d.rectangle([xn0, EY - 36, xn1, EY - 34], fill=GOLD); d.rectangle([xn0, EY + 34, xn1, EY + 36], fill=GOLD)
    # 애프터버너 연료 고리·화염 홀더
    xr = 166
    d.line([xr, EY - 26, xr, EY + 26], fill=(210, 214, 220), width=2)
    for yy in (-24, 24):
        d.ellipse([xr - 3, EY + yy - 3, xr + 3, EY + yy + 3], fill=(230, 230, 230), outline=INK)
    xh = 186
    for yy in (-14, 14):
        d.polygon([(xh, EY + yy), (xh + 7, EY + yy - 5), (xh + 7, EY + yy + 5)], fill=(200, 170, 120), outline=INK)
    # 흐름 점
    for i in range(34):
        ph = ((t * 0.55 + i / 34.0) % 1.0)
        x = 20 + ph * 228
        y = EY + ((i * 37) % 21 - 10) * (0.5 if x < 100 else 0.9)
        if x < SEG["burner"][0]:
            c = AIR
        elif x < SEG["turbine"][1]:
            c = HOTC
        else:
            if on and x > xr + 4:
                c = (255, 230, 150)
            elif air_on:
                c = (150, 190, 215)
            else:
                c = GAS
        r = 2
        if SEG["ab"][0] < x < xn1 and on: r = 3
        d.rectangle([x - 1, y - 1, x + r - 1, y + r - 1], fill=c)
    # 애프터버너 불꽃(노즐 밖까지)
    if kab > 0:
        L = 12 + 12 * kab + math.sin(t * 40) * 2
        for k, c in enumerate(((230, 90, 40), (255, 160, 60), (255, 230, 150))):
            hw = (open_h + 4) * (1 - 0.28 * k)
            ln = L * (1 - 0.25 * k)
            d.polygon([(xr + 4, EY - 14 + k * 4), (xn1, EY - hw), (xn1 + ln, EY), (xn1, EY + hw), (xr + 4, EY + 14 - k * 4)], fill=c)
        for i in range(8):  # 불꽃 점
            x = xn1 + ((t * 120 + i * 13) % (L + 8)); y = EY + math.sin(i * 2.3 + t * 20) * 8
            d.rectangle([x, y, x + 1, y + 1], fill=(255, 250, 220))
    # 연료 분사 화살표
    if on and kab > 0.3:
        for yy in (-1, 1):
            arrow(d, xr, EY + yy * 40, xr, EY + yy * 28, GOLD, 2, 4)
    # 이름표
    NAMES = {"intake": ("공기 흡입", 35), "comp": ("압축기", 76), "burner": ("연소기", 114), "turbine": ("터빈", 142),
             "ab": ("애프터버너", 185), "nozzle": ("노즐", 231), "ring": ("연료 고리", 166), "holder": ("화염 홀더", 190)}
    for i, tg in enumerate(a.get("tags", [])):
        if t < tg.get("t", 0): continue
        nm, cx = NAMES[tg["part"]]
        txt = tg.get("text", nm)
        up = tg.get("up", i % 2 == 0)
        yy = EY - 62 if up else EY + 48
        c = col(tg.get("color"), CYAN)
        d.line([cx, yy + (13 if up else 0), cx, EY + (-30 if up else 30)], fill=c)
        label(d, max(30, min(W - 30, cx)), yy, txt, c)
    if air_on:
        label(d, 195, EY + 72, "쓰지 않고 남은 공기", (150, 200, 230))
        d.line([195, EY + 70, 195, EY + 34], fill=(150, 200, 230))
    frame(d, a)
    return im

def tradeoff(t, a):
    """추력·연료 막대 개념 비교(수치 아님). args: t0, top, foot, left{label,h}, right{label,h}"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im)
    t0 = a.get("t0", 0.3)
    base = 300
    items = [("추력", a.get("thrust", 0.55), CYAN, "조금 더 ↑"), ("연료", a.get("fuel", 1.0), RED, "훨씬 더 ↑")]
    for i, (nm, h, c, sub) in enumerate(items):
        x = 62 + i * 90
        # 기준(꺼짐) 막대
        d.rectangle([x, base - 70, x + 50, base], fill=(46, 50, 60), outline=INK)
        ui.ktext(d, (x + 4, base + 4), "끔", (170, 176, 170), F11)
        # 켠 막대
        p = ease(clamp((t - t0 - i * 0.4) / 0.9))
        hh = 70 + (h * 80) * p
        d.rectangle([x + 54, base - hh, x + 104 - 4, base], fill=c, outline=INK)
        ui.ktext(d, (x + 58, base + 4), "켬", CREAM, F11)
        if p > 0.9:
            label(d, x + 76, base - hh - 16, sub, c)
        label(d, x + 52, base + 18, nm, CREAM)
    ui.ktext(d, (6, 336), "개념 비교(수치 아님)", (150, 156, 150), F11)
    frame(d, a)
    return im

# ── 마찰 물집(피부 단면) ──
SKIN_X0, SKIN_X1 = 30, 240
Y_EPI0, Y_EPI1, Y_DER1, Y_FAT1 = 214, 226, 262, 290
SK_EPI, SK_DER, SK_FAT = (226, 184, 150), (206, 100, 96), (236, 206, 120)

def blister(t, a):
    """피부 단면. args: mode=layers(표피·진피 이름표)|rub(신발·양말이 문지름, 겹이 갈라짐)|shield(막이 덮은 물집+밴드),
    rub_t(문지르기 시작), split_t(틈 벌어짐), fluid_t(액체 고임), sweat_t(땀방울+마찰 강해짐), size_t(큰 신발: 발이 헐렁 미끄러짐 표시 안 함, 대신 마찰 화살표 굵게),
    band_t(밴드), names(표피·진피 이름표 시각), top, foot"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im)
    rub_t = a.get("rub_t"); split_t = a.get("split_t"); fluid_t = a.get("fluid_t")
    rubbing = rub_t is not None and t >= rub_t
    ksplit = ease(clamp((t - split_t) / 1.0)) if split_t is not None and t >= split_t else 0.0
    kfl = ease(clamp((t - fluid_t) / 1.2)) if fluid_t is not None and t >= fluid_t else 0.0
    cx = 135
    gap = 18 * ksplit
    # 피하 · 진피
    d.rectangle([SKIN_X0, Y_DER1, SKIN_X1, Y_FAT1], fill=SK_FAT, outline=INK)
    d.rectangle([SKIN_X0, Y_EPI1 + gap, SKIN_X1, Y_DER1], fill=SK_DER, outline=INK)
    for i in range(14):
        x = SKIN_X0 + 8 + (i * 29) % (SKIN_X1 - SKIN_X0 - 16); y = Y_EPI1 + gap + 6 + (i * 13) % max(4, 30 - int(gap))
        d.rectangle([x, y, x + 2, y + 2], fill=(150, 60, 70))
    # 틈 + 액체
    if ksplit > 0:
        bx0, bx1 = cx - 52, cx + 52
        d.rectangle([bx0, Y_EPI1, bx1, Y_EPI1 + gap], fill=(214, 236, 250) if kfl > 0 else (70, 40, 44))
        if kfl > 0:
            for i in range(5):
                x = bx0 + 10 + i * 20 + math.sin(t * 3 + i) * 2; y = Y_EPI1 + gap * 0.5
                d.rectangle([x, y, x + 2, y + 2], fill=(255, 255, 255))
    # 표피: 틈 위로 볼록(돔)
    if ksplit > 0:
        pts = []
        for x in range(SKIN_X0, SKIN_X1 + 1, 6):
            dx = (x - cx) / 52.0
            lift = gap * max(0.0, 1 - dx * dx) if abs(dx) < 1 else 0.0
            pts.append((x, Y_EPI0 - lift))
        top_pts = pts + [(SKIN_X1, Y_EPI1), (SKIN_X0, Y_EPI1)]
        d.polygon(top_pts, fill=SK_EPI, outline=INK)
    else:
        d.rectangle([SKIN_X0, Y_EPI0, SKIN_X1, Y_EPI1], fill=SK_EPI, outline=INK)
    # 신발+양말(문지름)
    shake = 16 * math.sin((t - (rub_t or 0)) * 7) if rubbing and fluid_t is None else (6 * math.sin(t * 7) if rubbing else 0)
    if a.get("mode") != "shield":
        sy = Y_EPI0 - 40 - (gap * 0.9 if ksplit > 0 else 0)
        if ksplit > 0: sy = Y_EPI0 - 40 - gap
        d.rectangle([SKIN_X0 + 6 + shake, sy - 24, SKIN_X1 - 6 + shake, sy - 4], fill=(86, 80, 66), outline=INK)
        d.rectangle([SKIN_X0 + 6 + shake, sy - 4, SKIN_X1 - 6 + shake, sy + 12], fill=(210, 206, 190), outline=INK)
        ui.ktext(d, (SKIN_X0 + 12 + shake, sy - 20), "신발", CREAM, F11)
        ui.ktext(d, (SKIN_X0 + 12 + shake, sy - 1), "양말", INK, F11)
        if rubbing:
            wd = 3 if a.get("heavy") else 2
            arrow(d, cx - 30, sy + 22, cx - 56, sy + 22, RED, wd, 5)
            arrow(d, cx + 30, sy + 22, cx + 56, sy + 22, RED, wd, 5) if False else None
            arrow(d, cx + 30, Y_EPI0 + 4, cx + 56, Y_EPI0 + 4, RED, wd, 5) if False else None
            label(d, cx + 40, sy + 20, "문지름", RED)
    else:
        # 막이 덮인 물집 + 밴드
        d.rectangle([cx - 56, Y_EPI0 - gap - 14, cx + 56, Y_EPI0 - gap - 4], fill=(240, 220, 190), outline=INK)
        if a.get("band_t") is not None and t >= a["band_t"]:
            d.rectangle([cx - 40, Y_EPI0 - gap - 22, cx + 40, Y_EPI0 - gap - 6], fill=(230, 200, 150), outline=INK)
            d.rectangle([cx - 14, Y_EPI0 - gap - 20, cx + 14, Y_EPI0 - gap - 8], fill=(248, 244, 232))
            label(d, cx, Y_EPI0 - gap - 44, "밴드로 마찰 막기", GOLD)
    # 땀
    if a.get("sweat_t") is not None and t >= a["sweat_t"]:
        for i in range(8):
            x = SKIN_X0 + 20 + i * 26 + math.sin(t * 5 + i) * 3
            y = Y_EPI0 - 14 + ((t * 20 + i * 5) % 8)
            d.ellipse([x - 2, y - 3, x + 2, y + 2], fill=(150, 210, 250))
    # 이름표
    if a.get("names_t") is not None and t >= a["names_t"]:
        label(d, 205, Y_EPI0 - 1, "표피(맨 바깥)", GOLD, "c") if False else None
        ui.ktext(d, (SKIN_X0 + 4, Y_EPI0 + 1), "표피", INK, F11)
        ui.ktext(d, (SKIN_X0 + 4, Y_EPI1 + gap + 10), "진피", CREAM, F11)
        ui.ktext(d, (SKIN_X0 + 4, Y_DER1 + 6), "피하지방", INK, F11)
    if kfl > 0.8 and a.get("liquid_text"):
        label(d, cx, Y_EPI0 + 28 + gap, a["liquid_text"], (214, 236, 250))
        d.line([cx, Y_EPI0 + 26 + gap, cx, Y_EPI1 + gap * 0.6], fill=(214, 236, 250))
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "jetcut":   _k(jetcut, "제트엔진 옆 단면. ab_t(애프터버너 켜짐: 연료 분사·불꽃·노즐 열림), air_t(배기에 남은 공기 표시), hl=burner|turbine|ab|nozzle, tags[{part:intake|comp|burner|turbine|ab|nozzle|ring|holder,text,t,color,up}], top, foot"),
    "tradeoff": _k(tradeoff, "추력·연료 막대 개념 비교(끔 vs 켬, 수치 아님). t0, thrust(0~1), fuel(0~1), top, foot"),
    "blister":  _k(blister, "피부 단면. mode=layers|rub|shield, rub_t(신발·양말 문지름), split_t(표피·진피 틈), fluid_t(액체 고임)+liquid_text, sweat_t(땀), heavy(마찰 굵게), names_t(표피·진피 이름), band_t(밴드), top, foot"),
}
