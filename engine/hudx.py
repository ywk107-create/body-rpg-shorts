"""HUD v2: HP 애니메이션(감소 플래시/저HP 경고) + 상태이상 아이콘 + 한글 자막 박스"""
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import lib, anim
from lib import text, tw, box, W, H
from anim import clamp, eout, INK, CREAM, GOLD, WARN

FONT = ImageFont.truetype(os.path.join(os.path.dirname(__file__), "fonts", "Galmuri11.ttf"), 11)
CAP_X, CAP_Y, CAP_W, LINE_H, MAX_LINES = 4, 196, 150, 14, 3
READ_CPS = 8.0  # 한글 읽기 속도(자/초) — 정보 전달용이라 일반 자막보다 느리게

# ---- 상태이상 아이콘 ----
def _ic_zz(d, x, y): text(d, x, y, "Z", (160, 170, 230))
def _ic_bolt(d, x, y): d.polygon([(x + 4, y), (x + 1, y + 4), (x + 3, y + 4), (x + 2, y + 7), (x + 6, y + 2), (x + 4, y + 2)], fill=GOLD)
def _ic_drop(d, x, y): d.ellipse([x + 1, y + 2, x + 6, y + 7], fill=WARN); d.point((x + 3, y + 1), fill=WARN)
def _ic_down(d, x, y): d.polygon([(x, y + 2), (x + 6, y + 2), (x + 3, y + 6)], fill=WARN)
def _ic_up(d, x, y): d.polygon([(x, y + 6), (x + 6, y + 6), (x + 3, y + 2)], fill=(120, 210, 120))
ICONS = {"INFECTED": lib.ic_virus, "FEVER": lib.ic_fire, "FATIGUE": _ic_zz, "SORE": _ic_bolt, "SPRAIN": _ic_bolt,
         "BLEED": _ic_drop, "SWELL": _ic_drop, "FOCUS-": _ic_down, "BUFF": lib.ic_shield, "REGEN": _ic_up, "PUMP": _ic_up}

def hud(d, hp, prev_hp, lt, statuses):
    box(d, 4, 4, 118, 40)
    text(d, 9, 8, "P1", GOLD); text(d, 24, 8, "BODY", CREAM)
    text(d, 9, 19, "HP", CREAM)
    dropping = hp < prev_hp and lt < 0.9
    low = hp <= 40
    col = lib.HPG if hp > 60 else lib.HPY if hp > 40 else lib.HPR
    if dropping and int(lt * 12) % 2 == 0: col = CREAM
    if low and int(lt * 4) % 2 == 0: col = (255, 120, 110)
    for i in range(10):
        ghost = i < round(prev_hp / 10) and dropping
        f = col if i < round(hp / 10) else ((150, 60, 60) if ghost else (64, 68, 50))
        d.rectangle([24 + i * 7, 20, 24 + i * 7 + 5, 25], fill=f)
    text(d, 96, 19, str(int(round(hp))), (255, 120, 110) if low else CREAM)
    x = 9
    for s in statuses[:2]:
        d.rectangle([x, 31, x + 8, 39], fill=(64, 68, 50)); ICONS.get(s, _ic_down)(d, x + 1, 32)
        lab = s if len(statuses) == 1 else s[:8]
        text(d, x + 11, 32, lab, CREAM); x += 11 + tw(lab) + 5

def hp_now(beat_hp, prev_hp, lt):
    return prev_hp + (beat_hp - prev_hp) * eout(clamp(lt / 0.8))

def wrap(s):
    lines, cur = [], ""
    for word in s.split(" "):
        test = (cur + " " + word).strip()
        if FONT.getlength(test) <= CAP_W - 10: cur = test
        else:
            if cur: lines.append(cur)
            while FONT.getlength(word) > CAP_W - 10:  # 긴 단어 강제 분할
                k = len(word)
                while FONT.getlength(word[:k]) > CAP_W - 10: k -= 1
                lines.append(word[:k]); word = word[k:]
            cur = word
    if cur: lines.append(cur)
    return lines

def caption(img, s, lt, hl=None):
    """한글 설명 자막 (타자 효과). hl: 강조할 단어(금색)"""
    if not s: return img
    d = ImageDraw.Draw(img)
    lines = wrap(s)[:MAX_LINES]
    h = 8 + LINE_H * len(lines)
    box(d, CAP_X, CAP_Y, CAP_W, h, (28, 32, 22), CREAM)
    n = int(lt * 30)  # 타자 속도(자/초) — 읽기 시간은 별도로 확보
    shown = 0
    for i, ln in enumerate(lines):
        part = ln[:max(0, n - shown)]; shown += len(ln)
        x = CAP_X + 6; y = CAP_Y + 4 + i * LINE_H
        if hl and hl in part:
            a, b = part.split(hl, 1)
            d.text((x, y), a, font=FONT, fill=CREAM, fontmode="1"); x += FONT.getlength(a)
            d.text((x, y), hl, font=FONT, fill=GOLD, fontmode="1"); x += FONT.getlength(hl)
            d.text((x, y), b, font=FONT, fill=CREAM, fontmode="1")
        else:
            d.text((x, y), part, font=FONT, fill=CREAM, fontmode="1")
    return img

READ_WPS = 3.2  # 영어 읽기 속도(단어/초) — 정보 전달용이라 느리게
def read_time(s):
    if not s: return 0
    if sum(ord(c) > 0x3000 for c in s) > len(s) * 0.3:  # 한글 위주
        return 1.0 + len(s.replace(" ", "")) / READ_CPS
    return 1.0 + len(s.split()) / READ_WPS

def status_fx(img, statuses, hp, lt):
    """상태이상 화면 효과: 피로=채도↓, 저HP=붉은 맥박 테두리"""
    if "FATIGUE" in statuses:
        img = ImageEnhance.Color(img).enhance(0.6)
    if hp <= 40:
        a = 0.5 + 0.5 * math.sin(lt * 6)
        d = ImageDraw.Draw(img)
        for k in range(3):
            c = tuple(int(v) for v in (180 * a + 40, 30, 40))
            d.rectangle([k, k, W - 1 - k, H - 1 - k], outline=c)
    return img
