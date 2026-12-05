"""썸네일(릴스 커버·쇼츠 썸네일) 1080x1920 — 대본의 장면 1프레임 + 큰 제목
python mil/thumb.py [대본…]   (없으면 mil/specs 전체) → out/<ID>/thumb.png + out/thumbs.png(한눈에 보기)
대본 선택 필드: "thumb": {"lines": ["두세 줄", "짧게"], "hl": "강조어", "beat": 0, "t": 2.5}
  lines 없으면 제목을 쉼표에서 나눔. 인스타 그리드는 가운데 3:4만 보이므로 글자는 그 안(원본 y 60~420)에 둔다."""
import os, sys, glob
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import ui, episodes as EP, scenes as SC, check as CK

FB33 = ImageFont.truetype(f"{ui.FD}/Galmuri11-Bold.ttf", 33)

def outline(d, xy, s, font, fill, w=2):
    x, y = xy
    for dx in range(-w, w + 1):
        for dy in range(-w, w + 1):
            if dx or dy: d.text((x + dx, y + dy), s, font=font, fill=ui.INK, fontmode="1")
    d.text((x, y), s, font=font, fill=fill, fontmode="1")

def make(spec):
    th = spec.get("thumb", {}); bi = th.get("beat", 0); b = spec["beats"][bi]
    for s in SC.SCENES[b["scene"]][1]:
        if s not in EP.SH: EP.SH[s] = EP.Shot(s)
    t = th.get("t", b.get("dur", 4) * 0.6)
    im = SC.frame_fn(b["scene"], b.get("args"))(t).convert("RGB")
    a = np.asarray(im).astype(float) * 0.7
    lines = th.get("lines") or [p.strip() for p in spec["title"].split(",")]
    lh = 40; y0 = 240 - len(lines) * lh // 2
    yy = np.arange(a.shape[0])[:, None, None]; band = np.clip(1 - np.maximum(y0 - 14 - yy, yy - (y0 + len(lines) * lh + 10)) / 30, 0, 1)
    a *= 1 - 0.55 * band  # 글자 줄 뒤만 더 어둡게(위아래로 부드럽게)
    im = ui.vignette(Image.fromarray(a.astype("uint8")), 0.5); d = ImageDraw.Draw(im)
    W = im.width
    # 시리즈 칩
    s = spec["series"]; w = ui.FB11.getlength(s) + 12; x = (W - w) // 2
    d.rectangle([x, 96, x + w, 112], fill=ui.GOLD); d.text((x + 6, 98), s, font=ui.FB11, fill=ui.INK, fontmode="1")
    # 큰 제목 (가운데 정렬, 강조어 금색)
    hl = th.get("hl"); y = y0
    for ln in lines:
        x = (W - FB33.getlength(ln)) / 2
        if hl and hl in ln:
            i = ln.index(hl)
            for part, col in ((ln[:i], ui.CREAM), (hl, ui.GOLD), (ln[i + len(hl):], ui.CREAM)):
                if part: outline(d, (x, y), part, FB33, col); x += FB33.getlength(part)
        else: outline(d, (x, y), ln, FB33, ui.CREAM)
        y += lh
    # 채널 표시 (조준선 + 이름)
    cx, cy, nm = W // 2 - 30, 392, "밀리도트"
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], outline=ui.GOLD); d.line([cx - 9, cy, cx + 9, cy], fill=ui.GOLD); d.line([cx, cy - 9, cx, cy + 9], fill=ui.GOLD)
    d.text((cx + 14, cy - 6), nm, font=ui.FB11, fill=ui.GOLD, fontmode="1")
    big = im.resize((W * 4, im.height * 4), Image.NEAREST)
    od = f"{EP.ROOT}/out/{spec['id']}"; os.makedirs(od, exist_ok=True); big.save(f"{od}/thumb.png")
    return big

def main(argv):
    files = [p for p in CK.spec_files(argv or [f"{os.path.dirname(os.path.abspath(__file__))}/specs"])]
    ims = []
    for p in files:
        spec = CK.load(p); ims.append(make(spec)); print("thumb", spec["id"])
    if len(ims) > 1:  # 한눈에 보기: 3:4 그리드 크롭, 1/4 크기
        sm = [i.crop((0, 240, 1080, 1680)).resize((270, 360), Image.NEAREST) for i in ims]
        cols = 5; sheet = Image.new("RGB", (cols * 274, -(-len(sm) // cols) * 364), ui.INK)
        for k, i in enumerate(sm): sheet.paste(i, ((k % cols) * 274, (k // cols) * 364))
        sheet.save(f"{EP.ROOT}/out/thumbs.png")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); main(sys.argv[1:])
