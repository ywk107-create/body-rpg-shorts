"""옛 형식 대본(beats)을 v3 형식으로 바꾼다: conv("MD96", 38.6, [(시작초, 자막, 강조어)…], thumb=dict(lines=[…], hl=…, t=…), post={…})"""
import json, os
def conv(id, dur, caps, thumb=None, post=None, **top):
    f = f"{os.path.dirname(os.path.abspath(__file__))}/specs/{id}.json"; s = json.load(open(f, encoding="utf-8")); ts = [c[0] for c in caps[1:]] + [dur]
    for a, c, h in caps: assert h in c, (c, h)
    b = [dict(scene="px_v2", t=[a, e], caption=c, hl=h) for (a, c, h), e in zip(caps, ts)]; o = {}
    th = {**s["thumb"], **(thumb or {})}; th.pop("beat", None); s["post"].update(post or {}); s.update(top)
    for k in ("id", "series", "sub", "title"): o[k] = s[k]
    o.update(format="픽셀 v3", script=f"mil/px_{id.lower()}.py", dur=dur, thumb=th, beats=b); [o.setdefault(k, v) for k, v in s.items() if k not in o]
    json.dump(o, open(f, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
