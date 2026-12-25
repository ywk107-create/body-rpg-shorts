"""화풍 v3 편 공통 뼈대(그룹 C): 3D 층 읽기·겹치기, 장면표 → frame(t), 카메라에 맞춘 지시선 좌표, 등장 튐. 편 파일은 장면 함수와 글자층만 적는다.
  ep = Ep("MD112", 34.0, "out/px3_md112"); ep.scenes = [(시작초, 장면함수, 카메라함수(t)->(cx,cy,z), 글자함수)]; frame = ep.frame; ep.run(SFX, "horizon")"""
import json, math, os, random, sys
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
import px, px_look as L
from px import W, H, INK, CREAM, GOLD, FB11, FB22, seg, in_out, out_cubic, in_cubic, out_back, step, clamp
from px_look import K, E, O, S, Q, V, XS, YS, BT, put, title
C3 = dict(skin=(E[1], (170, 112, 80), (232, 182, 134)), snow=((62, 76, 96), (146, 160, 172), CREAM[2]), red=((84, 30, 26), L.RED, K[4]), navy=(K[0], (38, 56, 76), (92, 118, 136)), glass=(K[1], (60, 118, 128), (178, 214, 206)), lamp=(K[4], K[5], CREAM[2]), conc=(K[1], (92, 92, 92), (164, 158, 142)), teal=((14, 44, 48), (34, 92, 92), (104, 164, 148)))
L.RAMP.update(C3); L.MATC.update(skin=(.78, .48, .30), snow=(.70, .78, .92), red=(.62, .06, .04), navy=(.06, .12, .30), glass=(.10, .45, .55), lamp=(1.0, .60, .02), conc=(.42, .40, .36), teal=(.02, .30, .28))

def shifted(q, dx, dy):
    o = np.zeros_like(q); dx, dy = int(round(dx)), int(round(dy)); h, w = q.shape[:2]
    if abs(dx) < w and abs(dy) < h: o[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = q[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return o
def pop(t, t0, d=.35, h=26): return max(0, int(round(h * .25 * (out_back(seg(t, t0, t0 + d)) - 1)))) if t < t0 + d else 0
def tag(h, p, q, s):
    """p(그림 속 자리)에서 q(명판 자리)로 지시선"""
    y = clamp(p[1], 90, 506); p = (clamp(p[0], 20, 290 if max(y, q[1]) > 270 else 338), y)                 # 지시선 끝도 앱 안전 영역 안으로
    d = ImageDraw.Draw(h); px.leader(d, [*p, q[0] + 8, q[1] + (0 if p[1] < q[1] else 14)], GOLD[1]); px.tag(h, q, s)
def foam(im, pts, t, seed=5, r=7, dens=1.0): return L.foam(im, [(x, y, r * (.8 + .4 * ((i * 7) % 5) / 4)) for i, (x, y) in enumerate(pts)], t, seed, dens=dens)
def fire(im, pts, *a, **k): return L.fire(im, [(*p, p[2] * .85, 0) if len(p) == 3 else p for p in pts], *a, **k)   # (x, y, r)만 줘도 됨
def lines(h, t, t0, small, large, c=GOLD[1], y=112, sc=2):
    """하늘에 얹는 두 줄: 작은 크림 줄 + 큰 금색 줄"""
    k = pop(t, t0); title(h, 180, y + k, small, CREAM[1], 1); return title(h, 180, y + 30 + k, large, c, sc)

class Ep:
    def __init__(s, id, T, D, colors=18, blend=.15):
        s.id, s.T, s.D, s.colors, s.blend, s.scenes, s.shakes = id, T, D, colors, blend, [], []; s._a, s._s = {}, {}
        s.caps = [(b["t"][0], b["t"][1], b["caption"], b["hl"]) for b in json.load(open(f"{px.ROOT}/mil/specs/{id}.json", encoding="utf-8"))["beats"]]
    def anc(s, n):
        if n not in s._a: s._a[n] = json.load(open(f"{s.D}/{n}_anchors.json"))
        return s._a[n]
    def spr(s, n, hz=None, grime=.08, night=False, bands=(.47, .80)):
        k = (n, hz, grime, night, bands)
        if k not in s._s:
            t, cls, lit = L.toon3(s.D, n, bands=bands, hz=hz, grime=grime); a = np.array(t); a[:, 0, 3] = np.where((a[:, 0, :3] == INK).all(-1), 0, a[:, 0, 3]); a[0, :, 3] = np.where((a[0, :, :3] == INK).all(-1), 0, a[0, :, 3]); t = Image.fromarray(a); t = L.night(t) if night else t; s._s[k] = (t, np.asarray(t)[..., 3] > 0, cls, lit)
        return s._s[k]
    def over(s, im, n, dx=0, dy=0, **k): q = s.spr(n, **k)[0]; im.paste(q, (int(round(dx)), int(round(dy))), q); return im
    def mask(s, n, dx=0, dy=0, **k): return shifted(s.spr(n, **k)[1], dx, dy)
    def crop(s, n, **k):
        """물체가 있는 칸만 잘라낸 그림(작은 입자로 여러 번 붙일 때)"""
        q, mk = s.spr(n, **k)[:2]; ys, xs = np.where(mk); return q.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    def sc(s, t): return [q for q in s.scenes if t >= q[0]][-1]
    def at(s, t, x, y):
        cx, cy, z = s.sc(t)[2](t); z = max(1, z); x0, y0 = clamp(cx - W / z / 2, 0, W - W / z), clamp(cy - H / z / 2, 0, H - H / z); return (x - x0) * z, (y - y0) * z
    def shot(s, t): _, fn, cam, _ = s.sc(t); return px.cam(px.limit(fn(t), s.colors), *cam(t))
    def frame(s, t):
        out = s.shot(t); nx = [q[0] for q in s.scenes if q[0] > t]
        if nx and nx[0] - t < s.blend: out = px.dissolve(out, s.shot(nx[0] + .001), 1 - (nx[0] - t) / s.blend)
        out = px.shake(out, t, s.shakes); out = px.overlay(out, t, s.sc(t)[3]) if px.BRAND else out; return px.hud(out, t, s.caps)
    def run(s, sfx, bgm):
        a = sys.argv
        fr = getattr(sys.modules["__main__"], "frame", None); fr = fr if fr == s.frame else s.frame   # 편 파일의 frame과 같은 객체를 넘겨야 px.frames가 병렬로 그린다(편 파일에 frame = ep.frame 필수)
        if "--still" in a:                                                                   # 장면 그림만 한 장에(글자·검사 없이)
            ts = [float(x) for x in a[a.index("--still") + 1:]]; c = min(len(ts), 6); sh = Image.new("RGB", (c * 366, (len(ts) + c - 1) // c * (H + 6)), INK); os.makedirs(f"out/{s.id}", exist_ok=True)
            for i, t in enumerate(ts): sh.paste(px.limit(s.sc(t)[1](t), s.colors), (i % c * 366, i // c * (H + 6)))
            sh.save(f"out/{s.id}/still.png")
        elif "--preview" in a: px.render_video(fr, s.T, f"out/{s.id}", s.id, sfx, (), bgm=bgm, only=[float(x) for x in a[a.index("--preview") + 1:]])
        else: px.render_video(fr, s.T, f"out/{s.id}", s.id, sfx, (), bgm=bgm); print("done", s.id)
