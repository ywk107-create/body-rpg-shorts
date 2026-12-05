"""23편 디지털 위장무늬(camo·mixgrid)·24편 음성문자(radio·letters·phonetic) 원리 그림. f(t, a) → 270x480 RGB"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD
from kit import clamp, ease, eout, col

# ---------------- 23편: 위장무늬 ----------------
PAL = np.array([(58, 72, 44), (94, 106, 62), (130, 122, 84), (44, 38, 30)], np.uint8)  # 짙은 녹·올리브·흙·갈색

def noise(w, h, cell, seed):
    g = np.random.RandomState(seed).rand(h // cell + 3, w // cell + 3).astype(np.float32)
    im = Image.fromarray(g, "F").resize((g.shape[1] * cell, g.shape[0] * cell), Image.BICUBIC)
    return np.asarray(im)[:h, :w]

def quant(v, qs=(0.3, 0.56, 0.8)): return np.digitize(v, np.quantile(v, qs))

def pattern(kind, w, h, seed=1, s=1.0):
    """색 번호 배열. kind=flat(한 색)|blob(큰 얼룩)|small(작은 점만)|digital(큰 덩어리+작은 픽셀). s=무늬 크기 배율"""
    c = lambda n: max(1, int(n * s))
    if kind == "flat": return np.ones((h, w), int)
    if kind == "small": return quant(noise(w, h, c(3), seed))
    if kind == "blob": return quant(noise(w, h, c(44), seed) + 0.3 * noise(w, h, c(16), seed + 7))
    px = c(4)  # digital: 무늬를 px 크기 네모로 + 네모마다 작은 흔들림
    v = noise(w, h, c(44), seed) + 0.3 * noise(w, h, c(16), seed + 7)
    v = v[::px, ::px]; v = v + 0.32 * (np.random.RandomState(seed + 3).rand(*v.shape) - 0.5)
    return np.repeat(np.repeat(quant(v), px, 0), px, 1)[:h, :w]

WW, WH, FX_, FY_ = 1080, 1920, 540, 700  # 월드 크기·인물 중심
_world = {}

def figure_mask():
    m = Image.new("L", (WW, WH), 0); d = ImageDraw.Draw(m); x, y = FX_, FY_
    d.ellipse([x - 26, y - 168, x + 26, y - 118], fill=255); d.chord([x - 34, y - 176, x + 34, y - 120], 180, 360, fill=255)  # 머리·철모
    d.rectangle([x - 14, y - 124, x + 14, y - 108], fill=255)
    d.polygon([(x - 46, y - 110), (x + 46, y - 110), (x + 40, y + 20), (x - 40, y + 20)], fill=255)  # 몸통
    d.polygon([(x - 46, y - 108), (x - 64, y + 6), (x - 50, y + 10), (x - 36, y - 70)], fill=255)  # 팔
    d.polygon([(x + 46, y - 108), (x + 64, y + 6), (x + 50, y + 10), (x + 36, y - 70)], fill=255)
    d.polygon([(x - 40, y + 16), (x - 2, y + 16), (x - 8, y + 150), (x - 38, y + 150)], fill=255)  # 다리
    d.polygon([(x + 2, y + 16), (x + 40, y + 16), (x + 38, y + 150), (x + 8, y + 150)], fill=255)
    return np.asarray(m) > 128

def world(kind, bg="forest"):
    key = (kind, bg)
    if key not in _world:
        if bg == "forest":  # 숲 덤불: 큰 그늘 + 잎사귀 점
            v = noise(WW, WH, 60, 91) + 0.45 * noise(WW, WH, 12, 92) + 0.4 * noise(WW, WH, 3, 93)
            img = PAL[quant(v, (0.28, 0.55, 0.82))]
        else:
            img = np.zeros((WH, WW, 3), np.uint8) + np.array((34, 38, 28), np.uint8)
        m = figure_mask(); img = img.copy(); img[m] = PAL[pattern(kind, WW, WH, seed=5)][m]
        _world[key] = (Image.fromarray(img), Image.fromarray((m * 255).astype(np.uint8)))
    return _world[key]

def keys(seq, t, d=1.0):
    if not seq: return d
    if isinstance(seq, (int, float)): return seq
    if t <= seq[0][0]: return seq[0][1]
    for (t0, v0), (t1, v1) in zip(seq, seq[1:]):
        if t < t1: return v0 + (v1 - v0) * ease((t - t0) / max(1e-3, t1 - t0))
    return seq[-1][1]

def camo(t, a):
    """덤불 앞 위장복 인물. args: kind=flat|blob|small|digital, zoom=[[t,z]](z<1 확대해 픽셀 보기, z>1 멀리), focus=[x,y](확대 중심, 월드 좌표),
       outline=[t0,t1](윤곽 깜빡임), bg=forest|plain, tag(오른쪽 위 칩)"""
    img, m = world(a.get("kind", "digital"), a.get("bg", "forest"))
    z = keys(a.get("zoom"), t); fx, fy = a.get("focus", [FX_, FY_])
    fx = FX_ + (fx - FX_) * clamp((1.2 - z) / 0.9); fy = FY_ + (fy - FY_) * clamp((1.2 - z) / 0.9)
    fx += a.get("shift", [0, 0])[0]; fy += a.get("shift", [0, 0])[1]
    fx = min(max(fx, 135 * z), WW - 135 * z); fy = min(max(fy, 210 * z), WH - 270 * z)  # 월드 밖으로 안 나가게
    box = (fx - 135 * z, fy - 210 * z, fx + 135 * z, fy + 270 * z)
    rs = Image.BOX if z > 1 else Image.NEAREST
    im = img.resize((W, H), rs, box=box).convert("RGB")
    ol = a.get("outline")
    if ol and ol[0] <= t <= ol[1] and int((t - ol[0]) * 4) % 2 == 0:
        mm = m.resize((W, H), Image.BOX, box=box).point(lambda v: 255 if v > 110 else 0)
        edge = np.asarray(mm.filter(ImageFilter.MaxFilter(3))) ^ np.asarray(mm)
        arr = np.asarray(im).copy(); arr[edge > 0] = GOLD; im = Image.fromarray(arr)
    d = ImageDraw.Draw(im)
    if a.get("tag"): ui.chip(d, (W - 14 - ui.FB11.getlength(a["tag"]) - 12, 96), a["tag"], col(a.get("tag_color", "gold")))
    if z > 1.05 or a.get("dist"):
        s = a.get("dist") or ("멀리서" if z > 2.2 else "조금 멀리")
        ui.chip(d, (12, 96), s, CYAN)
    return im

def mixgrid(t, a):
    """같은 무늬를 가까이/멀리서. args: rows[{kind,label,near,far,color,t}], far_t(멀리 칸 등장), top"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im); rows = a.get("rows", [])
    ft = a.get("far_t", 1.2); cw, ch = 112, 56
    ui.ktext(d, (14 + cw / 2 - 18, 92), "가까이", CREAM, ui.FB11)
    if t > ft: ui.ktext(d, (144 + cw / 2 - 12, 92), "멀리", CYAN, ui.FB11)
    for i, r in enumerate(rows):
        rt = r.get("t", 0.2 + i * 0.4)
        if t < rt: continue
        y = 110 + i * 78 + int((1 - eout((t - rt) / 0.3)) * 10); c = col(r.get("color", "gold"))
        ui.chip(d, (14, y), r.get("label", ""), c)
        p = Image.fromarray(PAL[pattern(r.get("kind", "digital"), cw, ch, seed=11 + i, s=0.6)])
        d.rectangle([12, y + 19, 14 + cw + 1, y + 21 + ch], fill=INK); im.paste(p, (14, y + 20))
        if r.get("near"): note(d, 16, y + 20 + ch - 15, r["near"])
        if t > ft + i * 0.15:
            far = p.resize((cw // 9, ch // 9), Image.BOX).resize((cw, ch), Image.BICUBIC)
            d.rectangle([142, y + 19, 144 + cw + 1, y + 21 + ch], fill=INK); im.paste(far, (144, y + 20))
            d.polygon([(130, y + 42), (138, y + 48), (130, y + 54)], fill=CYAN)
            if r.get("far") and t > ft + 0.5 + i * 0.15: note(d, 146, y + 20 + ch - 15, r["far"], GOLD)
    if a.get("top"): ui.ktext(d, ((W - ui.FB11.getlength(a["top"])) / 2, 344 - 16), a["top"], GOLD, ui.FB11)
    return im

def note(d, x, y, s, c=CREAM):
    w = ui.F11.getlength(s) + 6; d.rectangle([x - 1, y - 1, x + w, y + 13], fill=INK); ui.ktext(d, (x + 2, y), s, c, ui.F11, None)

# ---------------- 24편: 음성문자 ----------------
NATO = ["ALFA", "BRAVO", "CHARLIE", "DELTA", "ECHO", "FOXTROT", "GOLF", "HOTEL", "INDIA", "JULIETT", "KILO", "LIMA", "MIKE",
        "NOVEMBER", "OSCAR", "PAPA", "QUEBEC", "ROMEO", "SIERRA", "TANGO", "UNIFORM", "VICTOR", "WHISKEY", "X-RAY", "YANKEE", "ZULU"]
READ = ["에이", "비", "씨", "디", "이", "에프", "지", "에이치", "아이", "제이", "케이", "엘", "엠", "엔", "오", "피", "큐", "알", "에스", "티",
        "유", "브이", "더블유", "엑스", "와이", "제트"]

def big(im, x, y, s, c=CREAM, k=2, center=True):
    """FB22를 k배 확대한 큰 픽셀 글자. center면 x가 가운데"""
    w = int(ui.FB22.getlength(s)) + 2; t_ = Image.new("RGBA", (w, 28), (0, 0, 0, 0)); td = ImageDraw.Draw(t_)
    td.text((1, 1), s, font=ui.FB22, fill=INK, fontmode="1"); td.text((0, 0), s, font=ui.FB22, fill=c, fontmode="1")
    t_ = t_.resize((w * k // 1, 28 * k), Image.NEAREST) if k != 1 else t_
    im.paste(t_, (int(x - t_.width / 2) if center else int(x), int(y)), t_)
    return t_.width

def handset(d, x, y, flip=1):
    d.rectangle([x - 11, y - 26, x + 11, y + 26], fill=INK); d.rectangle([x - 9, y - 24, x + 9, y + 24], fill=(70, 78, 56))
    d.line([x + 6 * flip, y - 26, x + 6 * flip, y - 54], fill=INK, width=3)
    for yy in range(y - 18, y - 4, 4): d.line([x - 6, yy, x + 6, yy], fill=INK)
    d.rectangle([x - 6, y + 4, x + 6, y + 12], fill=(40, 46, 32)); d.rectangle([x - 4, y + 6, x - 1, y + 9], fill=HUD)

def bubble(im, d, box, s, c, tail):
    x0, y0, x1, y1 = box
    d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=INK); d.rectangle(box, fill=CREAM); d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], fill=(250, 246, 230))
    tx, ty, ex, ey = tail; d.polygon([(tx - 6, ty), (tx + 6, ty), (ex, ey)], fill=CREAM)
    k = 2 if ui.FB22.getlength(s) * 2 < x1 - x0 - 10 else 1
    big(im, (x0 + x1) / 2, (y0 + y1) / 2 - 14 * k, s, c, k)

def radio(t, a):
    """무전기 둘 사이 잡음 낀 신호. args: say(보낸 말), hear[](들리는 후보, 차례로 바뀜), hear_t, noise 0~1, ok(최종 알아들음), ok_t, ok_color"""
    im = ui.grad((24, 30, 22), (40, 48, 32)); d = ImageDraw.Draw(im); nz = a.get("noise", 0.6)
    handset(d, 38, 236); handset(d, 232, 236, -1)
    pts = []
    for x in range(54, 218, 2):
        rr = np.random.RandomState(int(t * 15) * 997 + x)
        yy = 236 + 10 * np.sin(x / 6 - t * 9) * (0.5 + 0.5 * np.sin(x / 31)) + nz * 16 * (rr.rand() - 0.5) * (1 + 2 * (rr.rand() < nz * 0.3))
        pts.append((x, yy))
    d.line(pts, fill=HUD, width=1)
    if nz > 0.3:
        for k in range(int(nz * 4)):
            rr = np.random.RandomState(int(t * 4) * 31 + k)
            if rr.rand() < 0.7: ui.ktext(d, (70 + rr.rand() * 110, 200 + rr.rand() * 60), "치직", (200, 210, 170), ui.F11)
    if a.get("say"): bubble(im, d, (16, 104, 140, 160), a["say"], RED if a.get("say_red") else INK, (40, 160, 40, 200))
    ht, hear = a.get("hear_t", 1.2), a.get("hear", [])
    ok_t = a.get("ok_t", 99)
    if t >= ok_t and a.get("ok"):
        bubble(im, d, (120, 282, 256, 338), a["ok"], col(a.get("ok_color", "olive")) if a.get("ok_color") else (60, 110, 40), (232, 282, 232, 266))
    elif hear and t >= ht:
        s = hear[int((t - ht) / a.get("cycle", 0.5)) % len(hear)]
        bubble(im, d, (130, 282, 256, 338), s, RED, (232, 282, 232, 266))
    return im

def tile(d, x, y, w, h, c, fill=(30, 34, 24)):
    d.rectangle([x - 1, y - 1, x + w + 1, y + h + 1], fill=INK); d.rectangle([x, y, x + w, y + h], fill=c)
    d.rectangle([x + 1, y + 1, x + w - 1, y + h - 1], fill=fill)

def letters(t, a):
    """알파벳 26칸 + 한글 읽기. args: groups[{letters, t, color, label}](같은 소리 묶음 강조), start, gap, top"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im); gs = a.get("groups", [])
    lit = {}
    for g in gs:
        if t >= g.get("t", 1.0):
            for ch in g["letters"]: lit[ch] = col(g.get("color", "gold"))
    for i in range(26):
        v = clamp((t - a.get("start", 0) - i * a.get("gap", 0.03)) / 0.2)
        if v <= 0: continue
        ch = chr(65 + i); x = 12 + (i % 7) * 36; y = 100 + (i // 7) * 44 + int((1 - eout(v)) * 8)
        c = lit.get(ch); dim = lit and c is None
        tile(d, x, y, 32, 38, c or ((70, 74, 60) if dim else (120, 126, 96)))
        tw = ui.FB22.getlength(ch); fc = c or ((96, 100, 84) if dim else CREAM)
        d.text((x + 16 - tw / 2, y + 2), ch, font=ui.FB22, fill=fc, fontmode="1")
        r = READ[i]; d.text((x + 16 - ui.F11.getlength(r) / 2, y + 24), r, font=ui.F11, fill=fc, fontmode="1")
    yy = 284
    for g in gs:
        if t >= g.get("t", 1.0) + 0.2 and g.get("label"):
            ui.chip(d, (14, yy), g["label"], col(g.get("color", "gold"))); yy += 22
    return im

def phonetic(t, a):
    """NATO 음성문자. args: mode=board(26단어, start, gap, hi 글자들)|pair(rows[[왼쪽,오른쪽]] 차례로, t0, gap, strike=왼쪽 줄긋기, note[])|spell(word, t0, gap)"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im); mode = a.get("mode", "board")
    if mode == "board":
        hi = a.get("hi", "")
        for i, w in enumerate(NATO):
            v = clamp((t - a.get("start", 0.2) - i * a.get("gap", 0.08)) / 0.25)
            if v <= 0: continue
            x = 10 + (i % 3) * 86; y = 96 + (i // 3) * 26 + int((1 - eout(v)) * 6); ch = chr(65 + i)
            on = ch in hi; c = GOLD if on else (CREAM if not hi else (120, 124, 104))
            tile(d, x, y, 16, 18, c); d.text((x + 9 - ui.FB11.getlength(ch) / 2, y + 3), ch, font=ui.FB11, fill=c, fontmode="1")
            d.text((x + 22, y + 3), w, font=ui.FB11 if on else ui.F11, fill=c, fontmode="1")
        return im
    rows = a.get("rows") or [[ch, NATO[ord(ch) - 65]] for ch in a.get("word", "")]
    t0, gap = a.get("t0", 0.3), a.get("gap", 0.6); n = len(rows)
    step = 52 if n <= 4 else min(36, 230 // max(1, n))
    if mode == "spell" and a.get("word"):
        y0 = 96 + max(0, (230 - step * n) // 2)
    else:
        y0 = 104 + max(0, (220 - step * n) // 2)
    notes = a.get("note", [])
    for i, (l, r) in enumerate(rows):
        v = clamp((t - t0 - i * gap) / 0.3)
        if v <= 0: continue
        y = y0 + i * step; small = step < 46
        lc = col(a.get("left_color", "cream")); rc = col(a.get("right_color", "gold"))
        if mode == "spell":
            tile(d, 30, y, 26, step - 8, rc); d.text((43 - ui.FB22.getlength(l) / 2, y + (step - 8) / 2 - 12), l, font=ui.FB22, fill=rc, fontmode="1")
            p = eout(clamp((t - t0 - i * gap - 0.15) / 0.3)); s = r[:max(0, int(len(r) * p + 0.99))]
            d.text((70, y + (step - 8) / 2 - 12), s, font=ui.FB22, fill=CREAM, fontmode="1")
            continue
        k = 1 if small or ui.FB22.getlength(l) > 50 else 2
        big(im, 56, y, l, lc, k)
        if a.get("strike"): d.line([56 - ui.FB22.getlength(l) * k / 2 - 4, y + 14 * k, 56 + ui.FB22.getlength(l) * k / 2 + 4, y + 14 * k], fill=RED, width=3)
        pv = clamp((t - t0 - i * gap - 0.25) / 0.3)
        if pv > 0:
            d.polygon([(104, y + 8 + 6 * k), (114, y + 14 * k), (104, y + 20 + 6 * k - 6)], fill=CYAN)
            big(im, 122 + (1 - eout(pv)) * 10, y + (14 * k - 14), r, rc, 1, center=False)
        if i < len(notes) and notes[i] and t > t0 + i * gap + 0.6:
            note(d, 122, y + 14 * k + 16, notes[i], CREAM)
    return im

KIT = {
    "camo": (camo, [], set(), "덤불 앞 위장복 인물(줌으로 거리 표현). args: kind=flat|blob|small|digital, zoom[[t,z]](z<1 확대해 픽셀, z>1 멀리), focus[x,y](월드 540,700 중심), outline[t0,t1](윤곽 깜빡임), shift[dx,dy](카메라 이동), bg=forest|plain, tag, dist"),
    "mixgrid": (mixgrid, [], set(), "같은 무늬 가까이/멀리 비교 칸. args: rows[{kind,label,near,far,color,t}], far_t, top"),
    "radio": (radio, [], set(), "무전기 둘 사이 잡음 신호 + 말풍선. args: say, hear[](차례로 바뀜), hear_t, cycle, noise 0~1, ok, ok_t, ok_color"),
    "letters": (letters, [], set(), "알파벳 26칸+한글 읽기, 비슷한 소리 묶음 강조. args: groups[{letters,t,color,label}], start, gap"),
    "phonetic": (phonetic, [], set(), "NATO 음성문자. args: mode=board(hi, start, gap)|pair(rows[[왼,오]], t0, gap, strike, note[], left_color, right_color)|spell(word, t0, gap)"),
}
