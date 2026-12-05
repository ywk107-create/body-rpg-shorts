"""29편(아덴만 여명작전)·30편(흥남 철수) 전용: 상선 측면 바다, 겨울 부두. 추모 톤(폭발·사격·게임 연출 없음). f(t, a) → 270x480 RGB"""
import math, random
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM
from kit import clamp, ease

HZ = 236
SKY = {"day": ((60, 100, 150), (160, 198, 218), (28, 70, 110), (110, 160, 200)),
       "night": ((10, 14, 30), (34, 40, 66), (12, 20, 36), (60, 74, 110)),
       "dawn": ((40, 48, 90), (226, 156, 112), (30, 46, 80), (200, 150, 120)),
       "winter": ((70, 78, 92), (150, 156, 164), (36, 50, 64), (120, 136, 150)),
       "gray": ((56, 64, 78), (132, 140, 148), (34, 54, 70), (96, 120, 136)),
       "dusk": ((52, 48, 88), (206, 138, 108), (38, 42, 76), (124, 98, 138))}

def mix(a, b, p): return tuple(int(x + (y - x) * p) for x, y in zip(a, b))

def tanker(s=1.0):
    """화학물질 운반선 측면(뱃머리 오른쪽, 선교는 뒤쪽). 220x70, 흘수선 y=58"""
    im = Image.new("RGBA", (220, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    hull, red, deck, lite, dark = (52, 66, 84), (128, 52, 46), (150, 156, 160), (196, 200, 200), (34, 40, 52)
    d.polygon([(6, 38), (196, 38), (216, 30), (206, 58), (12, 58)], fill=hull)
    d.polygon([(12, 52), (208, 52), (206, 58), (12, 58)], fill=red)
    d.line([(6, 38), (196, 38), (216, 30)], fill=lite)
    for x in range(56, 190, 12): d.line([(x, 36), (x + 8, 36)], fill=deck)  # 갑판 배관
    d.line([(52, 33), (196, 33)], fill=(92, 100, 110))
    d.rectangle([14, 14, 46, 38], fill=deck); d.rectangle([10, 12, 50, 15], fill=lite)  # 선교
    for x in range(17, 44, 6): d.rectangle([x, 18, x + 3, 21], fill=INK)
    d.rectangle([22, 2, 30, 12], fill=dark); d.rectangle([22, 4, 30, 6], fill=(150, 60, 50))  # 굴뚝
    d.line([(204, 30), (204, 16)], fill=dark)
    if s != 1.0: im = im.resize((int(220 * s), int(70 * s)), Image.NEAREST)
    return im

def victory(s=1.0, crowd=0.0, seed=3):
    """2차대전형 화물선(빅토리선) 측면, 선교 가운데. 230x80, 흘수선 y=66. crowd 0~1 = 갑판 위 사람 점"""
    im = Image.new("RGBA", (230, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    hull, deck, lite, dark = (70, 74, 78), (150, 146, 136), (196, 190, 176), (40, 42, 46)
    d.polygon([(4, 40), (206, 40), (226, 32), (214, 66), (14, 66)], fill=hull)
    d.line([(4, 40), (206, 40), (226, 32)], fill=lite)
    d.polygon([(14, 60), (216, 60), (214, 66), (14, 66)], fill=dark)
    d.rectangle([96, 18, 136, 40], fill=deck); d.rectangle([92, 16, 140, 19], fill=lite)
    for x in range(99, 134, 6): d.rectangle([x, 22, x + 3, 25], fill=INK)
    d.rectangle([110, 4, 120, 16], fill=dark)
    for mx in (52, 176):  # 하역 기둥·붐
        d.line([(mx, 40), (mx, 8)], fill=dark, width=2); d.line([(mx, 12), (mx + 20, 34)], fill=dark); d.line([(mx, 12), (mx - 20, 34)], fill=dark)
    if crowd > 0:
        r = random.Random(seed)
        for _ in range(int(900 * crowd)):
            x = r.uniform(8, 210); y = r.uniform(26, 39) if not (94 < x < 138) else r.uniform(10, 16)
            c = r.choice([(46, 42, 40), (84, 70, 58), (120, 104, 84), (30, 30, 34)])
            d.rectangle([x, y, x + 1, y + 2], fill=c)
    if s != 1.0: im = im.resize((int(230 * s), int(80 * s)), Image.NEAREST)
    return im

def warship(s=1.0):
    """먼 수평선의 구축함 실루엣(회색). 120x30, 흘수선 y=26"""
    im = Image.new("RGBA", (120, 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (96, 106, 118)
    d.polygon([(2, 18), (100, 18), (118, 14), (110, 26), (6, 26)], fill=c)
    d.polygon([(40, 18), (44, 8), (66, 8), (70, 18)], fill=c); d.line([(56, 8), (56, 0)], fill=c, width=2)
    d.rectangle([20, 12, 30, 18], fill=c); d.line([(90, 16), (100, 13)], fill=c, width=2)
    if s != 1.0: im = im.resize((int(120 * s), int(30 * s)), Image.NEAREST)
    return im

def put(im, b, x, y, wl, bob=0.0):
    """흘수선(wl) 기준 (x, y)에 배치, 수면 아래는 잘림"""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(b, (int(x), int(y + bob) - wl), b)
    ImageDraw.Draw(lay).rectangle([0, int(y) + 1, W, H], fill=(0, 0, 0, 0)); im.paste(lay, (0, 0), lay)

def sea(t, a, hz=HZ):
    tm = a.get("time", "day"); top, bot, s, glint = SKY[tm]
    if a.get("dawn"):  # 밤 → 새벽 하늘이 밝아짐
        p = ease((t - a["dawn"][0]) / max(0.1, a["dawn"][1] - a["dawn"][0])); n, w = SKY["night"], SKY["dawn"]
        top, bot, s, glint = (mix(n[i], w[i], p) for i in range(4))
    im = ui.grad(top, bot); d = ImageDraw.Draw(im)
    if tm == "dawn" or a.get("dawn"):
        p = 1 if not a.get("dawn") else ease((t - a["dawn"][0]) / max(0.1, a["dawn"][1] - a["dawn"][0]))
        r = 18; cy = hz + 10 - 22 * p
        if p > 0.05: d.ellipse([196 - r, cy - r, 196 + r, cy + r], fill=mix(bot, (250, 214, 150), p))
    d.rectangle([0, hz, W, H], fill=s)
    for k in range(60):
        r = random.Random(k); y = r.uniform(hz + 4, 350); x = (r.uniform(0, W) - t * r.uniform(3, 9)) % W
        if (k + int(t * 2)) % 3: d.line([x, y, x + r.randint(3, 9), y], fill=glint)
    return im, glint

def snowfall(im, t, n=70):
    d = ImageDraw.Draw(im)
    for k in range(n):
        r = random.Random(100 + k); x = (r.uniform(0, W) + 6 * math.sin(t + k)) % W; y = (r.uniform(0, H) + t * r.uniform(14, 26)) % 350
        d.point((x, y), fill=(232, 236, 240))

def merchant(t, a):
    """args: kind=tanker|victory, time=day|night|dawn|winter|dusk, dawn[t0,t1](밤→새벽), escort(먼 구축함), escort_x,
       crowd 0~1(victory 갑판 사람), move(px/초), snow"""
    im, glint = sea(t, a); d = ImageDraw.Draw(im)
    if a.get("escort"):
        ex = a.get("escort_x", 170) + t * 2; put(im, warship(0.8), ex, HZ + 4, int(26 * 0.8))
    bob = 1.2 * math.sin(t * 1.6); mv = a.get("move", 3)
    if a.get("kind", "tanker") == "tanker":
        x = 22 + t * mv; y = 300; put(im, tanker(1.05), x, y, int(58 * 1.05), bob)
    else:
        x = 14 + t * mv; y = 300; put(im, victory(1.0, a.get("crowd", 0)), x, y, 66, bob)
    d = ImageDraw.Draw(im)
    for xx in range(int(x) - 20, int(x) + 236, 3):
        if (xx // 3 + int(t * 6)) % 4: d.line([xx, y + 1 + (xx // 3) % 2, xx + 2, y + 1 + (xx // 3) % 2], fill=glint)
    if a.get("snow"): snowfall(im, t)
    return im

def pier(t, a):
    """겨울 부두: 정박한 화물선 + 부두에 모인 피란민 실루엣. args: crowd 0~1, board[t0,t1](줄이 배로 오름), ship(true), time=winter|dusk|night, snow"""
    a = dict(a); a.setdefault("time", "winter")
    im, glint = sea(t, a, hz=200); d = ImageDraw.Draw(im)
    d.polygon([(0, 200)] + [(x, 200 - 16 - 10 * abs(math.sin(x / 40 + 0.6))) for x in range(0, W + 6, 6)] + [(W, 200)], fill=(110, 118, 128))  # 먼 산(눈)
    if a.get("ship", True): put(im, victory(0.95, a.get("crowd_ship", 0.0)), 40, 262, int(66 * 0.95))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 268, W, 346], fill=(88, 86, 82)); d.line([(0, 268), (W, 268)], fill=(150, 146, 136))  # 부두
    for x in range(0, W, 24): d.line([(x, 270), (x, 346)], fill=(76, 74, 70))
    r = random.Random(11); n = int(420 * a.get("crowd", 0.8))
    b0, b1 = a.get("board", [99, 100]); p = ease((t - b0) / max(0.1, b1 - b0))
    for i in range(n):
        x = r.uniform(4, W - 4); y = r.uniform(276, 342); c = r.choice([(40, 38, 40), (70, 60, 52), (104, 92, 76), (56, 50, 60)])
        if i < n * 0.35 and p > 0:  # 일부가 사다리로 이동
            q = clamp(p * 1.4 - (i / (n * 0.35)) * 0.4)
            x = x + (150 - x) * q; y = y + (232 - y) * q
            if q >= 1: continue
        h = 5 if y > 300 else 4
        d.rectangle([x, y - h, x + 1, y], fill=c); d.point((x, y - h - 1), fill=(150, 130, 110))
    d.line([(150, 232), (176, 268)], fill=(60, 56, 50), width=2)  # 승선 사다리
    if a.get("snow", True): snowfall(im, t)
    return im

KIT = {"merchant": (merchant, [], set(), "상선 측면 바다(추모 톤). args: kind=tanker|victory, time=day|night|dawn|winter|dusk, dawn[t0,t1](밤→새벽), escort(먼 구축함), escort_x, crowd 0~1, move, snow"),
       "pier": (pier, [], set(), "겨울 부두: 화물선 + 피란민 실루엣. args: crowd 0~1, crowd_ship, board[t0,t1](배로 오름), ship, time=winter|dusk|night, snow")}
