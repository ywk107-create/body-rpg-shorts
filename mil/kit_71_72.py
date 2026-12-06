"""71편 동서남북 끝(geowide).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
geowide = geomap과 같은 args + 넓은 해안선(mil/data/korea_land_wide.json: 112~145E, 26~50N, 독도 포함)
        + isles=[{at:[경,위], r(px)}](너무 작아 지도에 안 잡히는 섬을 점으로 그림)
        + coord=[{text, t, color, y}](화면 아래 좌표 칩)"""
import json, os
from PIL import ImageDraw
import ui
from ui import W, FB11
import kit
from kit import col

_WIDE = None
def wide():
    global _WIDE
    if _WIDE is None:
        d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "korea_land_wide.json")))
        _WIDE = [(p, (min(x for x, _ in p), min(y for _, y in p), max(x for x, _ in p), max(y for _, y in p))) for p in d["polys"]]
    return _WIDE

def geowide(t, a):
    old = kit._LAND; kit._LAND = wide()
    try:
        view = a["view"]
        if a.get("from"):
            z0, z1 = a.get("zoom", [0.2, 1.6]); view = kit.lerp_view(a["from"], view, kit.ease((t - z0) / (z1 - z0)))
        pr, _ = kit.projector(view)
        pins = a.get("pins", []); b = dict(a); b["pins"] = []
        im = kit.geomap(t, b); d = ImageDraw.Draw(im)
        for s in a.get("isles", []):  # 지도에 안 잡히는 작은 섬
            x, y = pr(*s["at"]); r = s.get("r", 2)
            d.ellipse([x - r, y - r, x + r, y + r], fill=kit.LAND_C, outline=kit.COAST_C)
        for pn in pins:  # geomap 핀과 같은 모양(섬 위에 오도록 여기서 그림)
            if t < pn.get("t", 0): continue
            x, y = pr(*pn["at"]); c = col(pn.get("color", "red")); age = t - pn.get("t", 0)
            r = 4 + (age * 10) % 8
            if age < 2.5: d.ellipse([x - r, y - r, x + r, y + r], outline=c)
            d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=c); d.point((x, y), fill=ui.CREAM)
            if pn.get("text"):
                dx = pn.get("dx", 8); ui.chip(d, (x + dx if dx >= 0 else x + dx - FB11.getlength(pn["text"]) - 12, y - 8 + pn.get("dy", 0)), pn["text"], c)
        for cc in a.get("coord", []):
            if t < cc.get("t", 0): continue
            s = cc["text"]; w = FB11.getlength(s) + 12
            ui.chip(d, ((W - w) / 2, cc.get("y", 312)), s, col(cc.get("color", "gold")))
        return im
    finally:
        kit._LAND = old

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "geowide": _k(geowide, "넓은 실제 해안선 지도(동경 112~145°, 북위 26~50°, 독도 포함). geomap과 같은 args + isles[{at,r}](작은 섬 점) + coord[{text,t,color,y}](가운데 좌표 칩)"),
}
