"""65편 재난문자(alertpop·cellcast), 66편 민통선(ccl).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
원리 설명용 개략 그림(실제 휴대폰 화면·기지국 배치·민통선 위치와 다름)."""
import math
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD, F11, FB11
from kit import clamp, ease, eout, col
from kit_43_44 import frame, arrow
from kit_59_60 import keyval

KIND = {"위급": (226, 54, 44), "긴급": (240, 150, 40), "안내": (80, 170, 220)}
SCR = (22, 26, 34)

def center(d, y, s, c=CREAM, f=FB11):
    ui.ktext(d, ((W - f.getlength(s)) / 2, y), s, c, f)

def phone(d, cx, y0, y1, w=128):
    x0, x1 = cx - w / 2, cx + w / 2
    d.rounded_rectangle([x0, y0, x1, y1], 10, fill=(40, 42, 48), outline=INK, width=2)
    d.rectangle([x0 + 6, y0 + 16, x1 - 6, y1 - 14], fill=SCR)
    d.rectangle([cx - 12, y0 + 6, cx + 12, y0 + 9], fill=(70, 72, 80))
    return x0 + 6, y0 + 16, x1 - 6, y1 - 14

def wrap(s, f, maxw):
    out, cur = [], ""
    for ch in s:
        if ch == "\n": out.append(cur); cur = ""; continue
        if f.getlength(cur + ch) > maxw and cur:
            if " " in cur: i = cur.rfind(" "); out.append(cur[:i]); cur = cur[i + 1:] + ch
            else: out.append(cur); cur = ch
        else: cur += ch
    if cur: out.append(cur)
    return out

def toggle(d, x, y, on, lock=False):
    c = (120, 120, 126) if lock else (HUD if on else (70, 72, 80))
    d.rounded_rectangle([x, y, x + 22, y + 11], 5, fill=c, outline=INK)
    kx = x + 13 if on else x + 2
    d.ellipse([kx, y + 1, kx + 8, y + 10], fill=CREAM)
    if lock:  # 자물쇠
        lx, ly = x - 14, y + 1
        d.arc([lx + 1, ly - 4, lx + 8, ly + 4], 180, 360, fill=GOLD, width=2)
        d.rectangle([lx, ly + 1, lx + 9, ly + 9], fill=GOLD, outline=INK)

def alertpop(t, a):
    """큰 휴대폰 화면. mode=alert(재난문자 팝업: kind=위급|긴급|안내, head, body, pop_t, shake 진동·소리 물결)
    |settings(수신 설정: rows[{text,on,lock,off_t}], title). args: top, foot"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im)
    mode = a.get("mode", "alert")
    pt = a.get("pop_t", 0.3)
    sx = 0
    if mode == "alert" and a.get("shake", True) and pt <= t < pt + 1.6:
        sx = 3 * math.sin((t - pt) * 70)
    cx = 135 + sx
    X0, Y0, X1, Y1 = phone(d, cx, 120, 326, 128 if mode == "alert" else 176)
    if mode == "alert":
        # 잠금화면 시계
        center(d, Y0 + 14, a.get("clock", "07:42"), (150, 156, 170), FB11)
        if t >= pt:
            p = eout((t - pt) / 0.3)
            c = KIND.get(a.get("kind", "위급"), RED)
            py0 = Y0 + 40 + (1 - p) * 30
            d.rectangle([X0 + 4, py0, X1 - 4, py0 + 128], fill=(240, 238, 230), outline=INK)
            d.rectangle([X0 + 4, py0, X1 - 4, py0 + 20], fill=c)
            head = a.get("head", "[위급재난문자]")
            ui.ktext(d, ((X0 + X1 - FB11.getlength(head)) / 2, py0 + 4), head, CREAM, FB11)
            for i, ln in enumerate(wrap(a.get("body", ""), F11, X1 - X0 - 20)[:7]):
                d.text((X0 + 10, py0 + 26 + i * 14), ln, fill=INK, font=F11)
            d.rectangle([X0 + 30, py0 + 108, X1 - 30, py0 + 124], fill=(210, 206, 196), outline=(150, 150, 150))
            ok = a.get("ok", "확인")
            d.text(((X0 + X1 - F11.getlength(ok)) / 2, py0 + 110), ok, fill=INK, font=F11)
            if a.get("shake", True) and t < pt + 2.4:  # 소리 물결
                c2 = c
                for k in range(3):
                    r = ((t - pt) * 30 + k * 10) % 30
                    for side in (-1, 1):
                        bx = cx + side * (70 + r)
                        d.arc([bx - 8, 200 - 14, bx + 8, 200 + 14], 300 if side > 0 else 120, 60 if side > 0 else 240, fill=c2, width=2)
    else:
        center(d, Y0 + 8, a.get("title", "재난문자 수신 설정"), CREAM, FB11)
        d.line([X0 + 6, Y0 + 24, X1 - 6, Y0 + 24], fill=(70, 72, 80))
        for i, r in enumerate(a.get("rows", [])):
            y = Y0 + 36 + i * 34
            kc = KIND.get(r.get("kind", ""), CREAM)
            d.rectangle([X0 + 6, y + 2, X0 + 9, y + 12], fill=kc)
            ui.ktext(d, (X0 + 14, y), r["text"], CREAM, F11)
            on = r.get("on", True)
            if r.get("off_t") is not None and t >= r["off_t"]: on = False
            toggle(d, X1 - 30, y + 1, on, r.get("lock", False))
            if r.get("sub"): ui.ktext(d, (X0 + 14, y + 14), r["sub"], (150, 156, 170), F11)
    frame(d, a)
    return im

# ── 기지국 방송 ──
def hexpts(cx, cy, r):
    return [(cx + r * math.cos(math.radians(60 * k)), cy + r * math.sin(math.radians(60 * k))) for k in range(6)]

def tower(d, x, y, c=(190, 196, 200)):
    d.line([x, y - 18, x - 6, y], fill=c, width=2); d.line([x, y - 18, x + 6, y], fill=c, width=2)
    d.line([x - 3, y - 8, x + 3, y - 8], fill=c)
    d.ellipse([x - 3, y - 22, x + 3, y - 16], fill=GOLD, outline=INK)

def mini(d, x, y, lit, c=GOLD):
    d.rectangle([x - 3, y - 5, x + 3, y + 5], fill=(c if lit else (60, 64, 72)), outline=INK)

PH = [(-30, -28), (24, -34), (-8, -8), (34, 2), (-36, 12), (10, 26), (-14, 38), (40, 34), (-44, -6), (20, -8)]

def cellcast(t, a):
    """위에서 본 동네 + 기지국. mode=sms(편지가 폰마다 하나씩 차례로: gap)|cb(t0에 전파 고리 → 셀 안 모든 폰 동시에)
    |cells(육각 셀 7개, pick[셀 번호]만 t0에 켜짐). args: t0, gap, tower_text, count_text, top, foot"""
    im = ui.grad((24, 34, 30), (16, 22, 20)); d = ImageDraw.Draw(im)
    for x in range(0, W, 18):  # 골목 격자
        d.line([x, 100, x, 345], fill=(30, 42, 36))
    for y in range(100, 346, 18): d.line([0, y, W, y], fill=(30, 42, 36))
    mode = a.get("mode", "cb"); t0 = a.get("t0", 0.6)
    kc = col(a.get("color"), GOLD)
    if mode == "cells":
        R = 44; cells = [(135, 222)]
        for k in range(6):
            ang = math.radians(60 * k + 30); cells.append((135 + R * 1.732 * math.cos(ang), 222 + R * 1.732 * math.sin(ang)))
        pick = set(a.get("pick", [0]))
        for i, (cx, cy) in enumerate(cells):
            on = i in pick and t >= t0
            d.polygon(hexpts(cx, cy, R), fill=((70, 56, 26) if on else (28, 38, 34)), outline=((250, 204, 72) if on else (60, 80, 70)))
            tower(d, cx, cy + 4)
            for j, (dx, dy) in enumerate(PH[:5]):
                mini(d, cx + dx * 0.6, cy + dy * 0.6 + 10, on and t >= t0 + 0.2, kc)
            if on:
                r = ((t - t0) * 40) % 40
                d.ellipse([cx - r, cy - 18 - r * 0.6, cx + r, cy - 18 + r * 0.6], outline=kc)
    else:
        cx, cy, R = 135, 222, 96
        d.polygon(hexpts(cx, cy, R), fill=(30, 44, 38), outline=(80, 110, 90))
        tower(d, cx, cy - 6)
        if a.get("tower_text"): ui.ktext(d, (cx + 8, cy - 34), a["tower_text"], CREAM, FB11)
        n = len(PH)
        if mode == "sms":
            gap = a.get("gap", 0.45)
            done = 0
            for i, (dx, dy) in enumerate(PH):
                ts = t0 + i * gap
                x, y = cx + dx * 2, cy + dy * 2 + 10
                got = t >= ts + gap * 0.9
                mini(d, x, y, got, CYAN)
                if ts <= t < ts + gap * 0.9:
                    p = (t - ts) / (gap * 0.9)
                    ex, ey = cx + (x - cx) * p, cy - 20 + (y - cy + 20) * p
                    d.rectangle([ex - 4, ey - 3, ex + 4, ey + 3], fill=CREAM, outline=INK)
                    d.line([ex - 4, ey - 3, ex, ey, ex + 4, ey - 3], fill=INK)
                done += got
            ct = a.get("count_text", "{n}명 전송")
            ui.chip(d, (12, 312), ct.replace("{n}", str(done)), CYAN)
        else:
            if t >= t0:
                for k in range(3):
                    r = ((t - t0) * 70 + k * 35) % 105
                    if t - t0 < 0.6 and r > (t - t0) * 70 + 1: continue
                    d.ellipse([cx - r, cy - 20 - r * 0.8, cx + r, cy - 20 + r * 0.8], outline=kc)
            lit = t >= t0 + 0.45
            for dx, dy in PH:
                mini(d, cx + dx * 2, cy + dy * 2 + 10, lit, kc)
            if lit and a.get("count_text"):
                ui.chip(d, (12, 312), a["count_text"].replace("{n}", str(n)), kc)
    frame(d, a)
    return im

# ── 민통선 단면(위=북) ──
KM0, PXKM = 128, 16.5   # 군사분계선 y, 1km당 px

def ky(km): return KM0 + km * PXKM

def house(d, x, y, c=(200, 170, 120)):
    d.rectangle([x - 5, y - 4, x + 5, y + 4], fill=c, outline=INK)
    d.polygon([(x - 7, y - 4), (x, y - 10), (x + 7, y - 4)], fill=(170, 70, 50), outline=INK)

def person(d, x, y, c=CREAM):
    d.ellipse([x - 2, y - 9, x + 2, y - 5], fill=c)
    d.line([x, y - 5, x, y + 1], fill=c, width=2)
    d.line([x, y + 1, x - 2, y + 5], fill=c); d.line([x, y + 1, x + 2, y + 5], fill=c)

def ccl(t, a):
    """민통선 개략 단면(위=북, 왼쪽 눈금=군사분계선에서 km). line[[t,km]] 민통선 위치(애니),
    draw_t(선이 그어짐), name(선 이름, 기본 '민통선'), zone_t(남방한계선~민통선 사이 칠함)+zone_text,
    law_t(10km 점선 '법: 10km 이내'), fields_t(선 북쪽 논밭), farm_t(사람이 검문소 지나 북으로), gate_t(검문소 차단봉),
    village_t+village_text(선 북쪽 마을), ghost[{km,text,t}](흐린 옛 위치), km_text(현재 km 칩, {km} 치환), top, foot"""
    im = Image.new("RGB", (W, H), (20, 24, 18)); d = ImageDraw.Draw(im)
    LX = 46
    # 땅: 위쪽(DMZ) 숲빛, 아래 평야
    d.rectangle([LX, 100, W, 345], fill=(52, 70, 44))
    for i in range(40):
        x = LX + (i * 37) % (W - LX); y = 104 + (i * 53) % 236
        d.ellipse([x, y, x + 5, y + 4], fill=(44, 60, 38))
    # 북쪽(MDL 위)
    d.rectangle([LX, 100, W, KM0], fill=(40, 46, 40))
    ui.ktext(d, (W - 34, 103), "북", (170, 176, 170), FB11)
    ui.ktext(d, (W - 34, 330), "남", (170, 176, 170), FB11)
    # DMZ 남쪽 절반(0~2km)
    d.rectangle([LX, KM0, W, ky(2)], fill=(40, 62, 36))
    for i in range(14):
        x = LX + 8 + (i * 29) % (W - LX - 16); y = KM0 + 6 + (i * 11) % 22
        d.polygon([(x, y - 5), (x - 4, y + 4), (x + 4, y + 4)], fill=(30, 50, 30))
    km = keyval(a.get("line"), t, 8.0)
    # 사이 구역
    zt = a.get("zone_t")
    if zt is not None and t >= zt:
        p = clamp((t - zt) / 0.6)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rectangle([LX, ky(2), W, ky(km)], fill=(250, 204, 72, int(60 * p)))
        im.paste(ov, (0, 0), ov); d = ImageDraw.Draw(im)
        if a.get("zone_text"):
            s = a["zone_text"]; ui.ktext(d, ((LX + W - FB11.getlength(s)) / 2, (ky(2) + ky(km)) / 2 - 6), s, GOLD, FB11)
    # 논밭(선 북쪽)
    ft = a.get("fields_t")
    if ft is not None and t >= ft:
        for i in range(6):
            x = 150 + (i % 3) * 32; y = ky(km) - 34 + (i // 3) * 14
            if y > ky(2) + 4: d.rectangle([x, y, x + 26, y + 10], fill=(140, 150, 70), outline=(96, 104, 50))
    vt = a.get("village_t")
    if vt is not None and t >= vt:
        for i, (x, dy) in enumerate([(64, -22), (82, -18), (100, -24), (76, -36), (96, -38)]):
            if t >= vt + i * 0.15: house(d, x + 20, ky(km) + dy)
        if a.get("village_text"): ui.ktext(d, (66, max(ky(2) + 16, ky(km) - 56)), a["village_text"], CREAM, FB11)
    # 도로(세로)
    RX = 214
    d.rectangle([RX - 6, KM0 + 34, RX + 6, 345], fill=(96, 92, 80))
    for y in range(KM0 + 36, 345, 12): d.line([RX, y, RX, y + 5], fill=(170, 160, 120))
    # 옛 위치
    for g in a.get("ghost", []):
        if t >= g.get("t", 0):
            y = ky(g["km"])
            for x in range(LX, W, 8): d.line([x, y, x + 4, y], fill=(150, 150, 130))
            if g.get("text"): ui.ktext(d, (LX + 4, y + 2), g["text"], (190, 190, 170), F11)
    # 법 10km 점선
    lt = a.get("law_t")
    if lt is not None and t >= lt:
        y = ky(10)
        for x in range(LX, W, 6): d.line([x, y, x + 3, y], fill=CYAN, width=2)
        ui.ktext(d, (LX + 4, y + 3), a.get("law_text", "법: 10km 이내"), CYAN, FB11)
    # 군사분계선·남방한계선
    d.line([LX, KM0, W, KM0], fill=RED, width=3)
    ui.ktext(d, (LX + 4, KM0 + 3), "군사분계선", RED, FB11)
    y2 = ky(2)
    for x in range(LX, W, 7): d.line([x, y2, x + 4, y2], fill=(220, 220, 210), width=2)
    ui.ktext(d, (LX + 4, y2 + 2), "남방한계선", (220, 220, 210), F11)
    # 민통선
    dt = a.get("draw_t", 0.0)
    if t >= dt:
        p = eout((t - dt) / 0.8); y = ky(km)
        d.line([LX, y, LX + (W - LX) * p, y], fill=GOLD, width=3)
        if p > 0.6: ui.ktext(d, (LX + 4, y - 15), a.get("name", "민통선"), GOLD, FB11)
        if a.get("km_text") and p >= 1:
            ui.chip(d, (150, y + 5), a["km_text"].replace("{km}", f"{km:.0f}"), GOLD)
    # 검문소
    gt = a.get("gate_t")
    if gt is not None and t >= gt:
        y = ky(km)
        d.rectangle([RX + 10, y - 8, RX + 24, y + 4], fill=(200, 200, 190), outline=INK)
        mt = a.get("farm_t")
        up = mt is not None and mt + 0.6 <= t < mt + 2.4
        if up: d.line([RX - 8, y, RX - 8, y - 22], fill=RED, width=3)
        else: d.line([RX - 8, y, RX + 8, y], fill=RED, width=3)
    mt = a.get("farm_t")
    if mt is not None and t >= mt:
        p = clamp((t - mt) / 2.6); y = ky(km) + 40 - 70 * ease(p)
        person(d, RX - 14, y, CREAM)
    # 왼쪽 눈금
    d.rectangle([0, 100, LX - 1, 345], fill=(18, 20, 16))
    for k in range(0, 13, 2):
        y = ky(k)
        if y > 340: break
        d.line([LX - 6, y, LX - 1, y], fill=CREAM)
        ui.ktext(d, (4, y - 6), f"{k}km", (190, 190, 170), F11)
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "alertpop": _k(alertpop, "큰 휴대폰 화면. mode=alert(재난문자 팝업: kind=위급|긴급|안내, head, body, clock, pop_t, shake)|settings(수신 설정: title, rows[{text,kind,on,lock,off_t,sub}]), top, foot"),
    "cellcast": _k(cellcast, "위에서 본 동네+기지국. mode=sms(편지가 폰마다 차례로: gap, count_text '{n}명')|cb(t0 전파 고리 → 셀 안 모든 폰 동시에)|cells(육각 셀 7개, pick[셀 번호 0~6]만 켜짐), t0, color, tower_text, count_text, top, foot"),
    "ccl":      _k(ccl, "민통선 개략 단면(위=북, 왼쪽 km 눈금). line[[t,km]] 위치 애니, draw_t, name, zone_t+zone_text, law_t+law_text(10km 점선), fields_t, farm_t(사람이 검문소 지나 북으로), gate_t, village_t+village_text, ghost[{km,text,t}], km_text('{km}'), top, foot"),
}
