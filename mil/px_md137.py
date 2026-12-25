"""MD137 경례의 유래 (군대 공감 원리, 픽셀 v3 밝은 톤, 39.5초) → out/MD137/MD137.mp4 + contact.png
사용: python mil/px_md137.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_salute.py → out/px3_md137)
흐름: 1745년 병사가 모자를 벗으려는데 명령서가 펼쳐진다 → 그 전의 예의(모자 벗기) → 구겨지는 모자 → 손만 올리기 → 물음표·돌벽
→ 설: 기사의 투구 가리개 → 설: 로마의 빈손 → 액자 둘에 증거 도장 → 시작은 미상 → 우리 군 거수경례 + 1745년 병사 → 첫 장면.
지킬 것: 1745년은 기록이 남은 해이지 시작한 해가 아니다. 기사·로마 장면의 '설' 표시는 지우지 않는다."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP; PP.setup()
px.SAFE = True
D = "out/px3_md137"; T = 39.5; ep = Ep("MD137", T, D, colors=56); A = ep.anc
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
K0 = lambda n, i: f"{n}{i:03d}"
@lru_cache(None)
def backdrop(hz, seed=5): im = L.sky(hz, seed).copy(); return L.ridge(im, hz, 40, 15, (K[1], K[2], K[3]))
def lay(n, i=None):
    q = n if i is None else K0(n, i); hz = max(60, min(560, int(A(q)["hz"][1]))) if "hz" in A(q) else None; im = backdrop(hz or 330).copy(); s = PP.seq(D, n, i, hz); im.paste(s, (0, 0), s); return im
def air(im, t, y0=250, y1=600): return L.dust(im, t, 26, 5, y0, y1, -20, (K[5], CREAM[1], E[2]))
fr = lambda t, t0, n, fps=12: max(0, min(n - 1, int((t - t0) * fps)))

def s1(t): return air(lay("a", fr(t, 0, 24)), t)
def s2(t): return air(lay("b", fr(t, 4, 48)), t)
def drop(im, x, y, s=1.0):
    d = ImageDraw.Draw(im); r = 6 * s; P = [(x, y - 13 * s), (x + r, y), (x - r, y)]
    d.polygon([(x, y - 16 * s), (x + r + 2, y), (x - r - 2, y)], fill=INK); d.ellipse([x - r - 2, y - r - 1, x + r + 2, y + r + 2], fill=INK); d.polygon(P, fill=(92, 164, 216)); d.ellipse([x - r, y - r + 1, x + r, y + r], fill=(92, 164, 216)); d.ellipse([x - r + 2, y - 1, x - 1, y + r - 2], fill=(222, 238, 232)); return im
def s3(t):
    i = fr(t, 8, 44); im = lay("c", i); c = A(K0("c", i))["sweat"]
    if t > 10.4: u = ((t - 10.4) * .8) % 1; drop(im, c[0] + 12, c[1] + 6 + int(26 * u * u), 1.2 if u < .8 else .8)
    return air(im, t)
def s4n(t): return air(lay("n", fr(t, 12.25, 10)), t)
def s4(t): return air(lay("d", fr(t, 13.4, 30)), t)
@lru_cache(None)
def jag(): r = (np.arange(H) + 6) // 30; rn = np.random.default_rng(4); return (rn.integers(-26, 26, 40)[r])[:, None] + ((r % 2) * 14)[:, None]
def quest(im, t, x, y, n="qs"):
    s = PP.seq(D, n, int(t * 10) % 16); im.paste(s, (int(x - 180), int(y - 320 + 4 * math.sin(t * 3))), s); return im
def s5(t):
    a, b = lay("eb"), lay("ec"); e = W + 60 - (W + 120) * in_out(seg(t, 16.9, 18.7)); X = XS + jag(); m = X > e; aa, bb = np.asarray(a.convert("RGB")), np.asarray(b.convert("RGB")); o = aa.copy(); o[m] = bb[m]
    df = (aa != bb).any(-1); edge = df & (np.abs(X - e) < 4); o[edge] = CREAM[2]; o[df & (X - e >= 4) & (X - e < 26) & (BT > .5)] = K[5]
    im = air(Image.fromarray(o), t); k = out_back(seg(t, 16.3, 16.75))
    return quest(im, t, 262, 312 - 120 * (1 - k)) if t > 16.3 else im
def s6(t): return air(lay("f", fr(t, 19.5, 24)), t)
def s6g(t): return air(lay("g", fr(t, 21.4, 26)), t)
def s7(t): return air(lay("r", fr(t, 23.5, 40)), t)
def pic(im, side, t, u):
    """액자 속 그림: 앞 장면을 같은 도트 크기로 잘라 끼운다. u=흐려짐"""
    c = A("p"); (x0, y0), (x1, y1) = c[side + "tl"], c[side + "br"]; w, h = x1 - x0, y1 - y0
    if side == "l": q = lay("g", 21 + int(1.5 + 1.5 * math.sin(t * 5))); cx, cy = 184, 330
    else: q = lay("r", 34 + int(2 + 2 * math.sin(t * 4))); cx, cy = 178, 352
    q = q.crop((cx - w // 2, cy - h // 2, cx - w // 2 + w, cy - h // 2 + h)).convert("RGB"); a = np.asarray(q).copy(); bt = BT[:h, :w]; yy, xx = np.mgrid[:h, :w]; a[((yy < 7) | (xx > w - 7)) & (bt < .6)] = E[0]
    a[bt < u * 1.02] = (208, 190, 146); im.paste(Image.fromarray(a), (x0, y0)); return im
def s8(t):
    im = lay("p"); u = in_out(seg(t, 30.0, 31.3)) * .8; im = pic(pic(im, "l", t, u), "r", t, u); return L.dust(im, t, 22, 9, 200, 560, -14, (K[5], CREAM[1], K[4]))
@lru_cache(None)
def dark():
    a = np.asarray(lay("m").convert("RGB")).astype(float) * (.30, .36, .52); return (a // 10 * 10).astype(np.uint8)
def s9(t):
    a, b = dark(), np.asarray(lay("m").convert("RGB")); e = H + 50 - (H + 100) * in_out(seg(t, 32.2, 34.6)); o = np.where((YS + BT * 46 > e)[..., None], b, a); im = Image.fromarray(o.astype(np.uint8))
    return quest(air(im, t), t, 180, 344, "q")
def s10(t):
    im = lay("k", fr(t, 35.6, 14)); v = seg(t, 37.0, 37.5)
    if v > 0: im = Image.composite(lay("kk", fr(t, 37.3, 14)).convert("RGB"), im.convert("RGB"), Image.fromarray(((BT < v) * 255).astype(np.uint8)))
    return air(im, t)

ep.scenes = [(0, s1, lambda t: (160, 330, z(t, 0, 4, 1.12, 1.03))), (4, s2, lambda t: (184, 335, z(t, 4, 8, 1.0, 1.07))), (8, s3, lambda t: (182, 385, z(t, 8, 12, 1.16, 1.06))), (12, s4n, lambda t: (182, 330, 1.02 + .08 * seg(t, 12, 13.4))),
    (13.4, s4, lambda t: (160, 335, z(t, 13.4, 16, 1.10, 1.03))), (16, s5, lambda t: (184, 330, z(t, 16, 19.5, 1.0, 1.06))), (19.5, s6, lambda t: (178 - 40 * in_cubic(seg(t, 20.4, 21.4)), 330 - 20 * in_cubic(seg(t, 20.4, 21.4)), 1.0 + .02 * seg(t, 19.5, 20.4) + .75 * in_cubic(seg(t, 20.4, 21.4)))),
    (21.4, s6g, lambda t: (182, 340, z(t, 21.4, 23.5, 1.14, 1.02))), (23.5, s7, lambda t: (180 - 14 * in_out(seg(t, 25.8, 26.8)), 335, 1.0 + .02 * seg(t, 23.5, 25.6) + .20 * in_out(seg(t, 25.8, 27.0)) + .02 * seg(t, 27, 27.5))), (27.5, s8, lambda t: (180, 335, z(t, 27.5, 31.5, 1.10, 1.0))),
    (31.5, s9, lambda t: (180, 330, 1.0 + .06 * seg(t, 31.5, 35.5))), (35.5, s10, lambda t: (182, 335, z(t, 35.5, T, 1.13, 1.02)))]
ep.shakes = [(12.7, 3), (28.4, 3), (29.2, 3)]

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); px.text(d, (180, 150 + k), large, c, FB22, "mt")
def stampbox(h, t, t0, x, y, s):
    if t < t0: return
    g = int(round(9 * (1 - out_cubic(seg(t, t0, t0 + .16))))); w = int(FB22.getlength(s)) // 2 + 9; d = ImageDraw.Draw(h); d.rectangle([x - w - g, y - 18 - g, x + w + g, y + 18 + g], fill=CREAM[2], outline=INK); d.rectangle([x - w - g + 2, y - 16 - g, x + w + g - 2, y + 16 + g], outline=L.RED, width=3); px.text(d, (x, y - 10), s, L.RED, FB22, "mt")
def o1(h, t): card(h, t, 1, -1, "1745년 명령서", "모자 벗지 마라?", L.RED); t > 2.0 and tag(h, ep.at(t, 270, 290), (214, 214), "명령서")
def o2(h, t): card(h, t, 2, 4.1, "그 전의 예의", "모자 벗기", GOLD[0]); t > 6.2 and tag(h, ep.at(t, *(lambda q: (330, 330))(0)), (268, 214), "장교")
def o3(h, t): card(h, t, 3, 8.1, "크고 복잡한 모자", "벗기도 불편", L.RED); t > 10.0 and tag(h, ep.at(t, 124, 470), (28, 300), "풀린 장식")
def o4n(h, t): card(h, t, 4, 12.05, "1745년 명령서", "모자는 그대로", L.RED)
def o4(h, t): card(h, t, 5, 13.5, "영국 근위연대", "손만 올리기", GOLD[0])
def o5(h, t): card(h, t, 6, 16.1, "그럼 경례는", "여기서 시작?", GOLD[0])
def o6(h, t): card(h, t, 7, 19.6, "설 1 : 기사", "투구 가리개 올리기", GOLD[0]); t > 22.4 and tag(h, ep.at(t, 200, 246), (232, 206), "투구 가리개")
def o7(h, t): card(h, t, 8, 23.6, "설 2 : 로마", "빈 오른손 들기", GOLD[0]); t > 26.2 and tag(h, ep.at(t, 124, 338), (62, 232), "빈손")
def o8(h, t):
    card(h, t, 9, 27.6, "두 가지 설", "증거는 있을까?" if t < 28.4 else "증거가 부족", L.RED)
    c = A("p"); mx = lambda s: ep.at(t, (c[s + "tl"][0] + c[s + "br"][0]) / 2, c[s + "br"][1] - 26); a, b = mx("l"), mx("r"); stampbox(h, t, 28.4, int(a[0]), int(a[1]), "거의 없음"[:5]); stampbox(h, t, 29.2, min(250, int(b[0])), int(b[1]), "없음")
def o9(h, t): card(h, t, 10, 31.7, "경례의 정확한 시작", "밝혀지지 않았다", L.RED)
def o10(h, t):
    card(h, t, 11, 35.6, "지금 우리 군 기본은", "거수경례", GOLD[0])
    if t > 36.5: tag(h, ep.at(t, 112, 300), (28, 214), "우리 군")
    if t > 38.1: tag(h, ep.at(t, 262, 300), (246, 214), "1745년")
ep.scenes = [(*q, o) for q, o in zip(ep.scenes, (o1, o2, o3, o4n, o4, o5, o6, o6, o7, o8, o9, o10))]
SFX = [(0, "whoosh_rise"), (.3, "pop_low"), (.9, "whoosh_soft"), (1.4, "blip"), (1.6, "pop_low"), (2.6, "blip_soft"), (4.0, "whoosh_soft"), (4.2, "pop_low"), (5.0, "tick"), (5.4, "whoosh_rise"), (6.2, "blip_soft"), (7.0, "tick"), (8.0, "whoosh_soft"), (8.5, "clank"), (9.35, "hit_crunch"), (10.2, "hit_crunch"), (10.8, "buzz_down"), (12.0, "whoosh_soft"), (12.7, "hit_crunch"), (13.4, "whoosh_soft"), (13.9, "pop_low"), (14.8, "coin_get"), (16.0, "whoosh_soft"), (16.3, "zap"), (16.9, "whoosh_rise"), (18.5, "clank"),
       (19.5, "whoosh_soft"), (19.7, "clank"), (20.4, "whoosh_rise"), (21.7, "clank"), (22.6, "coin_get"), (23.5, "whoosh_soft"), (24.0, "tick"), (24.5, "tick"), (25.0, "whoosh_rise"), (25.8, "pop_low"), (26.3, "blip"), (27.5, "whoosh_soft"), (27.7, "blip"), (28.4, "hit_crunch"), (29.2, "hit_crunch"), (30.2, "buzz_down"), (31.5, "whoosh_soft"), (31.8, "zap"), (32.4, "whoosh_rise"), (34.4, "blip_soft"), (35.5, "whoosh_soft"), (36.2, "clank"), (37.0, "whoosh_rise"), (38.0, "coin_get"), (39.0, "blip")]
def frame(t):
    out = ep.frame(t); return px.dissolve(out, ep.frame(0), seg(t, T - .3, T)) if t > T - .3 else out
if __name__ == "__main__":
    a = sys.argv
    if "--still" in a: ep.run(SFX, "march")
    elif "--preview" in a: px.render_video(frame, T, "out/MD137", "MD137", SFX, (), bgm="march", only=[float(x) for x in a[a.index("--preview") + 1:]])
    else: px.render_video(frame, T, "out/MD137", "MD137", SFX, (), bgm="march"); print("done MD137")
