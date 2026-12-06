"""63편 레드닷 조준기(dotview·dotcut·moonride). 64편 군용기 이름은 기존 장면(arms·bigtext·specs·mrtt)만 사용.
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
원리 설명용 개략 그림(실제 조준기 내부 구조·광선 각도와 다름)."""
import math
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD, F11, FB11
from kit import clamp, ease, eout, col
from kit_43_44 import chip_c, frame, arrow
from kit_59_60 import keyval

DOT = (255, 46, 40)
TX, TY = 135, 214  # 표적 중심(풍경 좌표)

def range_scene():
    """사격장 풍경: 하늘·먼 능선·풀밭·표적판"""
    im = ui.grad((120, 170, 210), (206, 222, 214)); d = ImageDraw.Draw(im)
    ui.mountains(d, 214, (120, 140, 120), 5, amp=14, step=6)
    d.rectangle([0, 226, W, H], fill=(104, 136, 70))
    for x in range(0, W, 9):
        d.line([x, 230 + (x * 7) % 11, x + 2, 226 + (x * 7) % 11], fill=(84, 112, 56))
    d.rectangle([TX - 2, TY + 14, TX + 2, 236], fill=(90, 70, 50))
    for r, c in ((16, CREAM), (12, INK), (8, CREAM), (4, INK)):
        d.ellipse([TX - r, TY - r, TX + r, TY + r], fill=c)
    return im

def dot(d, x, y, r=3):
    d.ellipse([x - r - 2, y - r - 2, x + r + 2, y + r + 2], fill=(255, 140, 120))
    d.ellipse([x - r, y - r, x + r, y + r], fill=DOT)

def dotview(t, a):
    """조준기 창 너머 표적. head[[t,dx]]로 눈(창)이 좌우로 움직임.
    mode=dot(점이 표적에 붙어 있음)|sticker(유리에 찍은 점: 창과 같이 움직여 표적에서 벗어남)|both(위 dot·아래 sticker 나란히 아님: 점 2개)"""
    im = range_scene()
    mode = a.get("mode", "dot")
    dx = keyval(a.get("head"), t, 0.0)
    wx, wy, R = TX + dx, TY, 58
    # 조준기 몸통(창만 뚫림)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rectangle([0, 0, W, H], fill=(26, 28, 24, 255))
    od.ellipse([wx - R, wy - R, wx + R, wy + R], fill=(0, 0, 0, 0))
    im.paste(ov, (0, 0), ov); d = ImageDraw.Draw(im)
    d.ellipse([wx - R, wy - R, wx + R, wy + R], outline=(70, 74, 66), width=4)
    d.ellipse([wx - R - 6, wy - R - 6, wx + R + 6, wy + R + 6], outline=(46, 48, 42), width=3)
    # 유리 살짝 붉은 반사
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    gd.ellipse([wx - R, wy - R, wx + R, wy + R], fill=(255, 120, 90, 22))
    im.paste(gl, (0, 0), gl); d = ImageDraw.Draw(im)
    def inside(x, y): return (x - wx) ** 2 + (y - wy) ** 2 < (R - 4) ** 2
    if t >= a.get("dot_t", 0.0):
        if mode in ("dot", "both") and inside(TX, TY): dot(d, TX, TY)
        if mode in ("sticker", "both"):
            if mode == "both": d.rectangle([wx - 3, wy - 3, wx + 3, wy + 3], fill=(255, 160, 40), outline=INK)
            else: dot(d, wx, wy)
    # 눈 위치 표시(아래 작은 화살표)
    ex = 135 + dx * 1.6
    d.polygon([(ex, 318), (ex - 6, 328), (ex + 6, 328)], fill=CREAM)
    if a.get("eye_text"): ui.ktext(d, (ex - FB11.getlength(a["eye_text"]) / 2, 330 - 26), a["eye_text"], CREAM, FB11)
    frame(d, a)
    return im

def eye(d, x, y, c=CREAM):
    d.ellipse([x - 7, y - 5, x + 7, y + 5], fill=c, outline=INK)
    d.ellipse([x - 4, y - 3, x + 2, y + 3], fill=(60, 90, 120))
    d.ellipse([x - 2, y - 1, x, y + 1], fill=INK)

def dotcut(t, a):
    """레드닷 옆 단면(앞=왼쪽, 눈=오른쪽). 오목거울(왼쪽)·LED(아래 뒤쪽).
    args: rays_t(LED→거울 빛), ref_t(거울→눈 나란한 빛), scene_t(바깥 풍경 빛이 거울을 통과), eyes[y..](여러 눈 위치), eyes_t,
    led_text, mirror_text, coat_text, coat_t, top, foot"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im)
    X0, X1, Y0, Y1 = 34, 214, 170, 262
    d.rectangle([X0, Y0 - 8, X1, Y0], fill=(70, 74, 66), outline=INK)
    d.rectangle([X0, Y1, X1, Y1 + 8], fill=(70, 74, 66), outline=INK)
    d.rectangle([X0 - 6, Y1 + 8, X1 + 6, Y1 + 22], fill=(56, 58, 52), outline=INK)  # 레일 받침
    # 오목거울(왼쪽, 오른쪽으로 오목)
    MX = 66
    pts = [(MX - 12 * (1 - ((y - 216) / 46) ** 2) + 2, y) for y in range(Y0, Y1 + 1, 2)]
    mp = [(MX + 14 - 12 * (((y - 216) / 46) ** 2), y) for y in range(Y0, Y1 + 1, 2)]
    d.line(mp, fill=(200, 230, 240), width=4)
    d.line([(x + 2, y) for x, y in mp], fill=(255, 120, 110), width=1)
    # LED
    LX, LY = 196, 254
    on = t >= a.get("rays_t", 0.0)
    d.rectangle([LX - 5, LY - 4, LX + 5, LY + 6], fill=(60, 60, 60), outline=INK)
    d.ellipse([LX - 4, LY - 7, LX + 4, LY + 1], fill=DOT if on else (120, 60, 56), outline=INK)
    # 바깥 풍경 빛(초록) 통과
    st = a.get("scene_t")
    if st is not None and t >= st:
        p = clamp((t - st) / 0.8)
        for yy in (184, 206, 228, 246):
            x_end = 4 + (260 - 4) * p
            d.line([4, yy, x_end, yy], fill=(120, 210, 120), width=2)
            if p >= 1: arrow(d, 236, yy, 252, yy, (120, 210, 120))
    # LED → 거울
    ys = [184, 200, 216, 232, 248]
    if on:
        p = clamp((t - a["rays_t"]) / 0.7)
        for y in ys:
            mx = MX + 14 - 12 * (((y - 216) / 46) ** 2)
            x = LX + (mx - LX) * p; yy = LY - 4 + (y - (LY - 4)) * p
            d.line([LX, LY - 4, x, yy], fill=(255, 110, 100), width=1)
    # 거울 → 눈(나란히)
    rt = a.get("ref_t")
    if rt is not None and t >= rt:
        p = clamp((t - rt) / 0.7)
        for y in ys:
            mx = MX + 14 - 12 * (((y - 216) / 46) ** 2)
            d.line([mx, y, mx + (258 - mx) * p, y], fill=DOT, width=2)
    # 여러 눈 위치
    eyes = a.get("eyes")
    if eyes and t >= a.get("eyes_t", 0.0):
        for i, y in enumerate(eyes):
            if t >= a.get("eyes_t", 0.0) + i * 0.4: eye(d, 252, y)
    # 라벨
    if a.get("led_text") and on:
        ui.ktext(d, (LX - 40, 300), a["led_text"], DOT, FB11); d.line([LX, 290, LX, LY + 8], fill=DOT)
    if a.get("mirror_text"):
        ui.ktext(d, (14, 140), a["mirror_text"], (200, 230, 240), FB11); d.line([MX + 6, 152, MX + 6, Y0], fill=(200, 230, 240))
    if a.get("coat_text") and t >= a.get("coat_t", 0.0):
        ui.ktext(d, (14, 298), a["coat_text"], (255, 150, 140), FB11)
    frame(d, a)
    return im

def moonride(t, a):
    """달리는 차 창밖(저녁): 가까운 나무는 휙휙, 먼 산은 천천히, 달은 그대로.
    args: speed, moon_text, tree_text, text_t, top, foot"""
    im = ui.grad((20, 26, 60), (120, 90, 110)); d = ImageDraw.Draw(im)
    sp = a.get("speed", 1.0)
    MX, MY = 196, 140
    d.ellipse([MX - 15, MY - 15, MX + 15, MY + 15], fill=(250, 240, 200))
    d.ellipse([MX - 6, MY - 8, MX - 1, MY - 3], fill=(226, 214, 176))
    off = (t * 14 * sp) % 60
    pts = [(x, 236 - 16 * math.sin((x + off) / 19) - 8 * math.sin((x + off) / 7)) for x in range(-10, W + 12, 6)]
    d.polygon([(-10, 280)] + pts + [(W + 12, 280)], fill=(46, 44, 70))
    d.rectangle([0, 262, W, 345], fill=(40, 52, 40))
    toff = (t * 150 * sp) % 70
    for k in range(-1, 6):
        x = W - (k * 70 + toff)
        d.polygon([(x, 196), (x - 16, 264), (x + 16, 264)], fill=(22, 40, 26))
        d.rectangle([x - 3, 264, x + 3, 280], fill=(40, 30, 22))
    d.rectangle([0, 286, W, 300], fill=(70, 70, 76))
    # 차 창틀
    d.rectangle([0, 0, W, 104], fill=(30, 30, 34)); d.rectangle([0, 306, W, H], fill=(30, 30, 34))
    d.rectangle([0, 95, 8, 345], fill=(30, 30, 34)); d.rectangle([W - 8, 95, W, 345], fill=(30, 30, 34))
    tt = a.get("text_t", 0.6)
    if a.get("moon_text") and t >= tt:
        ui.ktext(d, (MX - FB11.getlength(a["moon_text"]) / 2, MY + 20), a["moon_text"], GOLD, FB11)
    if a.get("tree_text") and t >= tt + 0.5:
        ui.ktext(d, (20, 312), a["tree_text"], HUD, FB11)
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "dotview":  _k(dotview, "레드닷 창 너머 표적. head[[t,dx]] 눈(창) 좌우 이동. mode=dot(점이 표적에 붙음)|sticker(유리에 찍은 점: 창 따라 움직임)|both(빨간 점+주황 네모 스티커), dot_t, eye_text, top, foot"),
    "dotcut":   _k(dotcut, "레드닷 옆 단면(앞=왼쪽): 오목거울+LED. args: rays_t(LED→거울), ref_t(거울→눈 나란한 빛), scene_t(바깥 초록 빛 통과), eyes[y..]+eyes_t(여러 눈 위치), led_text, mirror_text, coat_text+coat_t, top, foot"),
    "moonride": _k(moonride, "달리는 차 창밖(저녁): 나무 휙휙·산 천천히·달 그대로. args: speed, moon_text, tree_text, text_t, top, foot"),
}
