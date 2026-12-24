"""화풍 v3 바다·지도·기록 편 공용(그룹 B): 물판 떼기, 작은 도트로 줄이기, 배 출렁임, 지도 표시. px_kit3.Ep과 함께 쓴다."""
from functools import lru_cache
import px_ppl
L = px_ppl.setup()
import px_kit3 as K3
from px_kit3 import *
def title(im, x, y, s, c=CREAM[2], scale=2, f=FB22, w=2):
    """L.title과 같지만 '2013.12.8'처럼 점이 섞인 글자의 끝이 잘리지 않게 실제 찍힌 칸으로 잰다"""
    m = Image.new("L", (f.getbbox(s)[2] + 40, 60)); d = ImageDraw.Draw(m); d.fontmode = "1"; d.text((8, 8), s, fill=255, font=f); m = m.crop(m.getbbox()); m = m.resize((m.width * scale, m.height * scale), Image.NEAREST); x0 = x - m.width // 2
    for dx in range(-w, w + 1):
        for dy in range(-w, w + 3): im.paste(INK, (x0 + dx, y + dy), m)
    im.paste(c, (x0, y), m); return x0, y, x0 + m.width, y + m.height
K3.title = title
_C = {}
def split(ep, n, night=False, grime=.07):
    """물 자리(흙 판)를 뗀 그림, 물 위 그림자 마스크"""
    k = (ep.id, n, night)
    if k not in _C:
        q, mk, cls, lit = ep.spr(n, grime=grime); a = np.array(q); sea = cls == "soil"; a[sea, 3] = 0; r = Image.fromarray(a); _C[k] = (L.night(r) if night else r, sea & (lit < .42) & mk)
    return _C[k]
def mini(ep, n, w, pal=None, flip=False):
    """물체만 잘라 너비 w로 줄인 도트(외곽선 다시 그림)"""
    k = (ep.id, n, w, flip, "m")
    if k not in _C:
        q = ep.crop(n); h = max(2, round(w * q.height / q.width)); src = np.asarray(q)[..., :3].reshape(-1, 3); u, c = np.unique(src[np.asarray(q)[..., 3].reshape(-1) > 0], axis=0, return_counts=True); P = u[np.argsort(-c)[:14]].astype(int)
        f = np.asarray(q).astype(np.float32); al = f[..., 3:] / 255; f = np.concatenate([f[..., :3] * al, f[..., 3:]], -1); r = np.stack([np.asarray(Image.fromarray(f[..., i]).resize((w, h), Image.BOX)) for i in range(4)], -1); m = r[..., 3] > 110; rgb = r[..., :3] / np.maximum(r[..., 3:] / 255, .05)
        o = np.zeros((h + 2, w + 2, 4), np.uint8); M = np.zeros((h + 2, w + 2), bool); M[1:-1, 1:-1] = m; o[1:-1, 1:-1, :3] = P[np.argmin(((rgb[..., None, :] - P) ** 2).sum(-1), -1)]; e = M.copy()
        for s in ((1, 0), (-1, 0), (0, 1), (0, -1)): e |= np.roll(M, s, (0, 1))
        o[e & ~M, :3] = INK; o[..., 3] = e * 255; o = Image.fromarray(o); _C[k] = o.transpose(Image.FLIP_LEFT_RIGHT) if flip else o
    return _C[k]
def stick(im, spr, x, y): im.paste(spr, (int(round(x - spr.width / 2)), int(round(y - spr.height / 2))), spr); return im
def pin(im, v, p, t, c, h=16):
    """지도 위 자리 표시: 물결 고리 + 짧은 깃대"""
    x, y = v.px(*p); d = ImageDraw.Draw(im)
    for k in range(2): r = (t * .7 + k * .5) % 1; d.ellipse([x - 4 - r * 14, y - 2 - r * 9, x + 4 + r * 14, y + 2 + r * 9], outline=c)
    d.ellipse([x - 5, y - 3, x + 5, y + 3], fill=INK); d.ellipse([x - 3, y - 2, x + 3, y + 2], fill=c); d.line([x, y, x, y - h], fill=INK, width=3); d.line([x, y, x, y - h], fill=CREAM[2]); d.rectangle([x - 2, y - h - 3, x + 2, y - h + 1], fill=c, outline=INK); return im
def gulls(im, t, n=5, y=262, c=(CREAM[1], S[1])):
    d = ImageDraw.Draw(im)
    for i in range(n): X = (40 + i * 67 + t * (9 + i * 2)) % (W + 40) - 20; Y = y + i * 17 % 48 + 6 * math.sin(t * .9 + i); w = (3, 1, -2, 1)[int(t * 6 + i) % 4]; d.line([X - 5, Y - w, X, Y, X + 5, Y - w], fill=c[i % 2])
    return im
