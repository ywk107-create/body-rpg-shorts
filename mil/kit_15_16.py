"""16편(제2연평해전) 전용: 고속정 측면 실루엣이 있는 조용한 바다. 추모 톤(폭발·게임 연출 없음). f(t, a) → 270x480 RGB"""
import math, random
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM
from kit import clamp, ease

HZ = 236
SKY = {"day": ((60, 100, 150), (160, 198, 218), (28, 70, 110), (110, 160, 200)),
       "gray": ((56, 64, 78), (132, 140, 148), (34, 54, 70), (96, 120, 136)),
       "dusk": ((52, 48, 88), (206, 138, 108), (38, 42, 76), (124, 98, 138))}

def boat(num="357", s=1.0):
    """참수리급 고속정 측면(뱃머리 오른쪽). 130x60 RGBA, 흘수선 y=48"""
    im = Image.new("RGBA", (130, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    hull, deck, lite, dark = (104, 114, 126), (136, 146, 156), (176, 184, 190), (62, 68, 80)
    d.polygon([(4, 37), (96, 36), (127, 32), (116, 48), (8, 48)], fill=hull)
    d.line([(4, 37), (96, 36), (127, 32)], fill=lite)
    d.polygon([(8, 45), (118, 45), (116, 48), (8, 48)], fill=dark)
    d.polygon([(44, 36), (46, 24), (80, 24), (86, 36)], fill=deck); d.rectangle([54, 17, 76, 24], fill=deck)
    d.line([(54, 17), (76, 17)], fill=lite)
    for x in range(57, 74, 5): d.rectangle([x, 19, x + 2, 21], fill=INK)
    d.line([(62, 17), (62, 2)], fill=dark, width=2); d.line([(56, 7), (68, 7)], fill=dark); d.line([(58, 12), (66, 12)], fill=lite)
    d.rectangle([36, 28, 42, 36], fill=dark)
    for x0, dr in ((98, 1), (22, -1)):  # 함수·함미 포
        d.rectangle([x0 - 5, 30, x0 + 5, 36], fill=deck); d.line([(x0, 31), (x0 + 13 * dr, 28)], fill=dark, width=2)
    d.polygon([(4, 37), (5, 22), (6, 22), (6, 37)], fill=dark); d.rectangle([6, 22, 13, 27], fill=CREAM)  # 함미 깃대
    d.text((90, 38), num, font=ui.F11, fill=CREAM, fontmode="1")
    if s != 1.0: im = im.resize((int(130 * s), int(60 * s)), Image.NEAREST)
    return im

def put(im, b, x, y, ang=0.0, sunk=0.0):
    """흘수선 왼쪽 끝 기준 (x, y)에 배치. ang=기울기(도), sunk=가라앉은 깊이(px) → 수면 아래는 잘림"""
    k = b.width / 130; wl = int(48 * k)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pad = Image.new("RGBA", (b.width + 40, b.height + 60), (0, 0, 0, 0)); pad.paste(b, (20, 30))
    if ang: pad = pad.rotate(ang, Image.NEAREST, center=(20 + b.width / 2, 30 + wl))
    lay.paste(pad, (int(x) - 20, int(y + sunk) - wl - 30), pad)
    ImageDraw.Draw(lay).rectangle([0, int(y) + 1, W, H], fill=(0, 0, 0, 0))
    im.paste(lay, (0, 0), lay)

def foam(d, x0, x1, y, t, c):
    for x in range(int(x0), int(x1), 3):
        if (x // 3 + int(t * 6)) % 4: d.line([x, y + 1 + (x // 3) % 2, x + 2, y + 1 + (x // 3) % 2], fill=c)

def pkm(t, a):
    """args: kind=patrol(항해, second=true면 2척)|tow(358이 357 예인)|sink(조용히 가라앉음)|raise(인양)|empty(빈 바다)|names(함정 6척),
       time=day|gray|dusk, smoke(옅은 연기), t0, t1(sink·raise 진행 구간)"""
    kind = a.get("kind", "patrol"); top, bot, sea, glint = SKY[a.get("time", "day")]
    im = ui.grad(top, bot); d = ImageDraw.Draw(im)
    d.polygon([(0, HZ)] + [(x, HZ - 5 - 4 * math.sin(x / 27 + 1)) for x in range(0, 92, 4)] + [(100, HZ)], fill=tuple((p + q) // 2 for p, q in zip(sea, bot)))  # 먼 섬
    d.rectangle([0, HZ, W, H], fill=sea)
    for k in range(60):
        r = random.Random(k); y = r.uniform(HZ + 4, 350); x = (r.uniform(0, W) - t * r.uniform(3, 9)) % W
        if (k + int(t * 2)) % 3: d.line([x, y, x + r.randint(3, 9), y], fill=glint)
    bob = lambda ph: 1.2 * math.sin(t * 2 + ph)
    p = ease((t - a.get("t0", 0.5)) / max(0.1, a.get("t1", 4.0) - a.get("t0", 0.5)))
    if kind == "patrol":
        x = 118 + t * 3 if a.get("second") else 66 + t * 4
        if a.get("second"):
            put(im, boat("358", 0.75), 4 + t * 3, 252 + bob(2)); foam(d, 0, 20 + t * 3, 252, t, glint)
        y = 278; put(im, boat("357", 1.1), x, y + bob(0)); d = ImageDraw.Draw(im)
        foam(d, x - 34, x + 132, y, t, (190, 214, 222))
    elif kind == "tow":
        put(im, boat("358", 0.8), 14 + t * 2, 266 + bob(2))
        put(im, boat("357", 0.9), 144 + t * 2, 276 + bob(0), ang=-6, sunk=5); d = ImageDraw.Draw(im)
        d.line([(116 + t * 2, 258 + bob(2)), (134 + t * 2, 266), (150 + t * 2, 262 + bob(0))], fill=CREAM)
        foam(d, 14, 120, 266, t, glint); foam(d, 146, 258, 276, t, glint)
    elif kind in ("sink", "raise"):
        q = p if kind == "sink" else 1 - p
        put(im, boat("357", 1.2), 58, 282 + bob(0) * (1 - q), ang=-16 * q, sunk=58 * q); d = ImageDraw.Draw(im)
        foam(d, 60, 212, 282, t, glint)
        if q > 0.6:  # 잔잔한 물결 고리
            for i in range(3):
                rr = 20 + ((t * 14 + i * 26) % 80); d.arc([135 - rr, 284 - rr * 0.18, 135 + rr, 284 + rr * 0.18], 0, 360, fill=glint)
        if kind == "raise":  # 인양 크레인 줄
            for x in (96, 172): d.line([x, 90, x, 268 + 58 * q - 18], fill=INK)
            d.line([60, 90, 210, 90], fill=INK, width=3)
    elif kind == "names":
        names = ["윤영하", "한상국", "조천형", "황도현", "서후원", "박동혁"]
        for i, n in enumerate(names):
            v = clamp((t - 0.4 - i * 0.45) / 0.6)
            if v <= 0: continue
            col_, row = i % 2, i // 2; x = 22 + col_ * 128 - (1 - ease(v)) * 20; y = 244 + row * 43
            put(im, boat("", 0.72), x, y + bob(i)); d = ImageDraw.Draw(im); foam(d, x, x + 90, y, t, glint)
            s = f"{n}함"; ui.ktext(d, (x + 47 - ui.F11.getlength(s) / 2, y + 5), s, CREAM, ui.F11)
    if a.get("smoke"):  # 옅은 연기(폭발 연출 없음)
        sm = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sm)
        for i in range(14):
            u = (t * 0.22 + i / 14) % 1; r = 4 + 16 * u; cx = 168 - 90 * u + t * 4; cy = 250 - 62 * u + 5 * math.sin(i)
            sd.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=(60, 62, 68, int(130 * (1 - u))))
        im.paste(sm, (0, 0), sm)
    return im

KIT = {"pkm": (pkm, [], set(), "고속정 측면 바다(추모 톤). args: kind=patrol(second)|tow|sink|raise|empty|names, time=day|gray|dusk, smoke, t0, t1")}
