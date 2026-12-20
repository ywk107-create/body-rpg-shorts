"""픽셀 v2 썸네일(릴스 커버·쇼츠 썸네일) 1080x1920 — 편 스크립트(px_mdXX.py)의 대표 프레임 1장 + 큰 제목 명판.
옛 편(make.py 장면)은 mil/thumb.py, MD99부터의 픽셀 v2 편은 이 파일.
사용: python mil/px_thumb.py MD120 [MD119 …]   (저장소 루트에서. 인자 없으면 px_mdXX.py가 있는 편 전체)
  → out/<ID>/thumb.png, ../milidot_out/episodes/<ID>_<부제>/thumb.png 에 같은 파일, 여러 편이면 out/thumbs_v2.png(3:4 그리드 모음)
대본 필드: "thumb": {"lines": ["두세 줄", "짧게"], "hl": "강조어", "t": 2.0}   t = 대표 프레임 시각(초, 간판·큰 숫자가 보이는 순간)
  lines 없으면 제목을 쉼표·물음표에서 나눈다. 자막 바는 빼고 그린다.
인스타 그리드는 가운데 3:4(격자 y 80~560)만 보이므로 글자는 그 안에 둔다. 블러·그라데이션 없음(어둡게는 Bayer 디더).
'그날의 기록'은 추모 톤: 금색·조준선 없이 크림 단색, 칩도 차분하게."""
import importlib, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import px
from px import W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, panel, screw, text, big

FB33 = ImageFont.truetype(f"{px.FD}/Galmuri11-Bold.ttf", 33)
SAFE = (80, 560)     # 3:4 안전영역(격자 y)
MEMORIAL = "그날의 기록"

def lines_of(spec):
    th = spec.get("thumb") or {}
    if th.get("lines"): return th["lines"]
    return [p.strip() for p in re.split(r"(?<=[,?])\s*", spec["title"]) if p.strip()][:3]

def scene(sid, t):
    """편 스크립트의 frame(t)를 자막·고정층 간판 없이 그려 360x640 격자로 되돌린다(제목은 썸네일 명판 하나만)"""
    if not hasattr(px, "BRAND"): px.BRAND = False   # 다른 세션이 px.py를 고치는 중이어도 기본 모양으로
    m = importlib.import_module(f"px_{sid.lower()}"); m.CAPS = []
    if hasattr(m, "overlay"): m.overlay = lambda out, t_, fn: out
    return m.frame(t).convert("RGB").resize((W, H), Image.NEAREST)

def outline_text(d, xy, s, font, fill, w=2):
    x, y = xy; d.fontmode = "1"
    for dx in range(-w, w + 1):
        for dy in range(-w, w + 1):
            if dx or dy: d.text((x + dx, y + dy), s, font=font, fill=INK)
    d.text((x, y), s, font=font, fill=fill)

def make(spec):
    sid = spec["id"]; th = spec.get("thumb") or {}; mem = spec.get("series") == MEMORIAL
    hl = th.get("hl"); hc = CREAM[2] if mem else GOLD[1]; base = CREAM[1]
    im = scene(sid, th.get("t", 2.0))
    im = Image.fromarray((np.asarray(im) * (0.7 if mem else 0.8)).astype(np.uint8))   # 한 단계 어둡게(평평하게, 그라데이션 없음)
    rows = []   # (문자열, 글꼴 or None=큰 숫자, 높이)
    for ln in lines_of(spec):
        if hl and ln.strip() == hl and FB33.getlength(ln) * 4 / 3 <= 320: rows.append((ln, None, 48))
        else: rows.append((ln, FB33, 40))
    # 천장에 매단 큰 명판: 위 간판 자리(격자 y 14~)를 덮고, 글자는 3:4 안전영역(y 80~) 안 아래쪽에
    x0, x1, y0 = 8, W - 8, 14
    ty = 108; y1 = max(196, ty + sum(h for _, _, h in rows) + 14)
    d = ImageDraw.Draw(im)
    for cx in (x0 + 30, x1 - 30):
        for yy in range(0, y0, 4): d.rectangle([cx - 1, yy, cx + 1, yy + 2], outline=STEEL[1] if (yy // 4) % 2 else STEEL[0])
    d.rectangle([x0 + 4, y0 + 4, x1 + 4, y1 + 4], fill=INK)
    panel(d, [x0, y0, x1, y1], STEEL, bevel=2); panel(d, [x0 + 5, y0 + 5, x1 - 5, y1 - 5], NIGHT, bevel=1)
    for sx, sy in ((x0 + 10, y0 + 10), (x1 - 10, y0 + 10), (x0 + 10, y1 - 10), (x1 - 10, y1 - 10)): screw(d, sx, sy)
    # 채널 표시(명판 윗부분: 9:16 전체 화면에서만 보임)
    nm = "밀리도트"; nw = int(px.FB11.getlength(nm))
    if mem: text(d, ((W - nw) // 2, 42), nm, CREAM[1])
    else:
        gx = (W - nw - 22) // 2; gy = 48
        d.ellipse([gx - 6, gy - 6, gx + 6, gy + 6], outline=GOLD[1]); d.line([gx - 9, gy, gx + 9, gy], fill=GOLD[1]); d.line([gx, gy - 9, gx, gy + 9], fill=GOLD[1])
        text(d, (gx + 14, 42), nm, GOLD[1])
    # 시리즈 칩(안전영역 맨 위)
    ser = spec["series"]; cw = int(px.FB11.getlength(ser)) + 14; cx = (W - cw) // 2; cy = 86
    d.rectangle([cx + 2, cy + 2, cx + cw + 2, cy + 18], fill=INK)
    panel(d, [cx, cy, cx + cw, cy + 16], CREAM if mem else GOLD); text(d, (cx + 7, cy + 2), ser, INK)
    y = ty
    for s, f, h in rows:
        if f is None:   # 강조어만 있는 줄: 22px 글꼴 2배 큰 숫자(그림자)
            big(im, (W // 2, y + h // 2), s, hc, scale=2); d = ImageDraw.Draw(im)
        else:
            x = (W - f.getlength(s)) / 2; parts = [(s, base)]
            if hl and hl in s:
                i = s.index(hl); parts = [(s[:i], base), (hl, hc), (s[i + len(hl):], base)]
            for part, col in parts:
                if part: outline_text(d, (x, y + 2), part, f, col); x += f.getlength(part)
        y += h
    ny = y1
    assert SAFE[0] <= cy and ny <= SAFE[1], (sid, cy, ny)
    big_ = px.up(im)
    od = f"{px.ROOT}/out/{sid}"; os.makedirs(od, exist_ok=True); big_.save(f"{od}/thumb.png")
    pub = f"{px.ROOT}/../milidot_out/episodes/{sid}_{spec['sub'].replace(' ', '_')}"
    if os.path.isdir(pub): shutil.copy2(f"{od}/thumb.png", f"{pub}/thumb.png")
    return big_

def sheet(ims, path, cols=6):
    sm = [i.crop((0, 240, 1080, 1680)).resize((270, 360), Image.NEAREST) for i in ims]
    sh = Image.new("RGB", (cols * 274, -(-len(sm) // cols) * 364), INK)
    for k, i in enumerate(sm): sh.paste(i, ((k % cols) * 274, (k // cols) * 364))
    sh.save(path)

def main(ids):
    here = os.path.dirname(os.path.abspath(__file__))
    if not ids: ids = sorted((re.match(r"px_(md\d+)\.py", f).group(1).upper() for f in os.listdir(here) if re.match(r"px_md\d+\.py", f)), key=lambda s: int(s[2:]))
    ims = []
    for sid in ids:
        spec = json.load(open(f"{here}/specs/{sid}.json", encoding="utf-8")); ims.append(make(spec)); print("thumb", sid, flush=True)
    if len(ims) > 1: sheet(ims, f"{px.ROOT}/out/thumbs_v2.png")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); os.chdir(px.ROOT); main(sys.argv[1:])
