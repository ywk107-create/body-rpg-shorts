"""MD103 DMZ 생태계 (최전방 지도, 픽셀 v3 재제작, 34초) → out/MD103/MD103.mp4 + contact.png
사용: python mil/px_md103.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_dmz.py → out/px3_md103)
흐름: 안개 낀 새벽 습지를 걷는 두루미(걷기 12단계)와 수달 → 내려다본 산·강(1,557㎢) → 날아가는 두루미 다섯 중 하나(약 20%, 날갯짓 12단계)
→ 숲의 반달가슴곰(91종) → 벼랑의 산양(Ⅰ급 16종) → 셋을 차례로 → 개울을 잘라 본 물속(흰수마자·수달) → 연잎 위 수원청개구리
→ 두루미·사향노루(여기서만 확인) → 떼 지어 나는 두루미(약 41%) → 첫 습지로.
사실은 2016-12-09 환경부·국립생태원 'DMZ 일원의 생물다양성 종합보고서' 보도자료와 언론 등 2곳 이상 확인된 것만. 풍경은 특정 장소·시설이 아닌 개략."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
px.SAFE = True
D = "out/px3_md103"; ep = Ep("MD103", 34.0, D); A = ep.anc
def mist(im, y0, h, t, dens=.6, cols=(K[2], S[1], S[2]), sp=9, seed=4, mask=None):
    """옆으로 흐르는 안개 띠"""
    f = L.flow(t * sp, 46, 13, seed); g = L.flow(-t * sp * .6, 90, 20, seed + 3); b = np.exp(-((YS - y0) / h) ** 2) * dens; v = b * (.25 + 1.3 * (f * .6 + g * .4)); m = v > BT * .9 + .10
    if mask is not None: m &= mask
    q = L.steps(np.clip(v * 1.15 + (f - .5) * .6, 0, 1), cols, .6); a = np.array(im); a[m] = q[m]; return Image.fromarray(a)
def flip(n, y0, dx=0, dy=0):
    """물에 비친 그림자(y0 기준으로 뒤집음)"""
    q, m = ep.spr(n)[:2]; a = np.asarray(q)[..., :3]; r = np.zeros((H, W, 3), np.uint8); mm = np.zeros((H, W), bool); ys = np.arange(H); src = 2 * int(y0) - ys; ok = (src >= 0) & (src < H); r[ok] = a[src[ok]]; mm[ok] = m[src[ok]]; return shifted(r, dx, 0), shifted(mm, dx, 0)
# ---------------- 습지 ----------------
MH = A("marsh")["hz"][1] + 1; FT = A("marsh")["foot"]
@lru_cache(None)
def msky(): im = L.sky(MH, 11).copy(); im = L.ridge(im, MH, 74, 5, (K[1], K[2], K[3])); im = L.ridge(im, MH, 36, 11, (K[0], K[1], K[2]), 40, 40); return im
def marsh(t, walk=True, dx0=0, fly=None, otter=None):
    s, m, cls, _ = ep.spr("marsh", hz=MH); im = mist(msky().copy(), MH - 16, 26, t, .75); wt = m & (cls == "glass"); im.paste(s, (0, 0), s); im = L.ocean(im, MH, t * .45, seed=33, sun=300, swell=.75, mask=wt); im = mist(im, MH + 26, 24, t, .55, seed=9)
    if fly:
        for x, y, k in fly: im = small(im, x, y, t + k)
    if otter is not None:
        n = f"ott{int(t * 12) % 8}"; o = A(n)["c"]; x, y = otter, 424 + 2 * math.sin(t * 5); q, mk = ep.spr(n)[:2]; mk = shifted(mk, x - o[0], y - o[1]) & (YS < y - 3 + 2 * np.sin(XS / 7 + t * 8)); im = put(im, shifted(np.asarray(q)[..., :3], x - o[0], y - o[1]), mk); im = foam(im, [(x - 82 + 9 * k, y - 1 + (k % 3)) for k in range(19)], t, 5, 5, .8)
    if walk:
        n = f"walk{int(t * 9) % 12:02d}"; dx = dx0 - (t % 40) * 7; rf, rm = flip(n, FT[1] + 1, dx); rm &= wt & (((XS + 3 * np.sin(YS * .5 + t * 4)).astype(int) + YS) % 3 > 0); im = put(im, (rf * .55 + np.array(Q[1]) * .45).astype(np.uint8), rm & (YS > FT[1])); im = ep.over(im, n, dx, 0); im = foam(im, [(FT[0] + dx - 6, FT[1] + 1), (FT[0] + dx + 12, FT[1] + 2)], t, 7, 4, .7)
    im = mist(im, 392, 30, t * 1.4, .30, (S[1], S[2], CREAM[1]), 12, 15); return L.meadow(L.dust(im, t, 26, 5, 250, 600, -10, (K[4], K[5], CREAM[1])), t, 548, 5, t * 5, 190)
def flock(t): x0 = 380 - (t % 25.6 % 31) * 34; return [(x0 + 26 * k, 214 + 9 * abs(k - 2) + 3 * math.sin(t + k), k * .27) for k in range(6)]
def hook(t): return marsh(t, True, 34, flock(t))
def fields(t): return marsh(t, True, 66, None, 300 - (t - 5) * 30 - 60)
# ---------------- 내려다본 땅 ----------------
ZH = 196
@lru_cache(None)
def zsky(): im = L.sky(ZH, 9).copy(); im = L.ridge(im, ZH, 40, 5, (K[1], K[2], K[3])); return L.ridge(im, ZH + 2, 20, 11, (K[0], K[1], K[2]), 40, 40)
def zone(t):
    im = ep.over(zsky().copy(), "zone"); s, m, cls, _ = ep.spr("zone"); w = m & (cls == "glass"); im = put(im, Q[3], w & (((YS * 1.0 - t * 26 + 6 * np.sin(XS / 9)) % 17) < 2)); im = put(im, CREAM[2], w & (((YS - t * 26 + 6 * np.sin(XS / 7 + 2)) % 41) < 2) & (BT < .6)); im = mist(im, 250, 40, t, .7, sp=16); im = mist(im, 420, 26, t, .45, seed=21, sp=26)
    f = t - 6.4
    for k in range(3): im = small(im, 300 - f * 46 - k * 34 + 6 * (k == 1), 300 - f * 8 + k * 17, t + k * .3)
    return L.dust(im, t, 22, 5, 200, 600, -10, (K[4], K[5], CREAM[1]))
def small(im, x, y, t):
    """멀리 나는 작은 새"""
    d = ImageDraw.Draw(im); a = 5 * math.sin(t * 9); d.line([x - 9, y - a, x - 4, y - a * .5, x, y, x + 5, y - a * .5, x + 10, y - a], fill=CREAM[2], width=2); d.line([x - 1, y, x + 3, y + 3], fill=INK, width=2); return im
# ---------------- 하늘을 나는 두루미 ----------------
def aloft(t, one=False):
    """구름 바다 위 두루미. one=다섯 중 하나만 밝게"""
    im = L.cloudsea(asky().copy(), 420, t * 60, seed=40, bob=6 * math.sin(t))
    P = [(-2, -92, 0, 1), (96, -20, 5, 0), (-104, -14, 8, 0), (150, 74, 2, 0), (-46, 92, 10, 0)] if one else [(110, -86, 4, 1), (-70, 52, 7, 1), (6, -20, 0, 1)]
    for x, y, k, hi in P:
        n = f"fly{int(t * 13 + k) % 12:02d}"; x += 8 * math.sin(t * .9 + k); y += 7 * math.sin(t * 1.3 + k * 2)
        if one and not hi:
            q, m = ep.spr(n)[:2]; a = np.asarray(q)[..., :3].astype(float).mean(-1); c = L.steps(np.clip(a / 235, 0, 1), (K[0], K[1], K[2], K[3]), .5); im = put(im, shifted(c, x, y), shifted(m, x, y))
        else: im = ep.over(im, n, x, y)
    im = L.streaks(im, 330, 330, 180, 60, 7, 30, 260, int(t * 12), (K[4], K[5])); return L.cloud_row(im, 570, t * 190, 25, 60, 16, 40, (K[0], K[1], K[2], K[3], K[4]), 34, 720, 420, .02)
@lru_cache(None)
def asky(): return L.sky(420, 3)
# ---------------- 숲·벼랑 ----------------
@lru_cache(None)
def bg(n, seed, cl=False):
    hz = A(n)["hz"][1] + 1; im = L.sky(hz, seed).copy(); im = L.ridge(im, hz, 66, 5, (K[1], K[2], K[3])); im = L.ridge(im, hz, 30, 11, (K[0], K[1], K[2]), 40, 40); return im
def breath(im, x, y, t, d=-1):
    p = (t * .55) % 1; return L.smoke(im, [(x + d * (6 + 30 * p + 7 * k), y + 3 - 7 * p - 2 * k, 3 + 5 * p + k) for k in range(3)], 5, (S[1], S[2], CREAM[2]), .8 * (1 - p), 7, t=t)
def bear(t): h = A("bear")["hz"][1] + 1; im = mist(bg("bear", 5).copy(), h - 8, 26, t, .8); im = ep.over(im, "bear", hz=h); x, y = A("bear")["head"]; im = breath(im, x - 24, y + 42, t); m = ep.mask("bear", hz=h); im = mist(im, h + 20, 22, t, .55, seed=9, mask=(YS < h + 60) & ~((XS > 70) & (XS < 300) & m)); return L.meadow(L.dust(mist(im, 470, 26, t * 1.4, .35, seed=15), t, 26, 5, 200, 600, -10, (K[4], K[5], CREAM[1])), t, 556, 7, t * 5, 170)
def cliff(n, seed):
    def f(t):
        h = A(n)["hz"][1] + 1; im = L.cloudsea(bg(n, seed).copy(), h, t * 22, seed=40, bob=3 * math.sin(t)); im = ep.over(im, n); x, y = A(n)["head"]; im = breath(im, x - 34, y + 10, t); im = mist(im, 560, 60, t, .85, seed=15, sp=20); return L.dust(im, t, 30, 5, 160, 600, -14, (K[4], K[5], CREAM[1]))
    return f
goral, musk = cliff("goral", 9), cliff("musk", 7)
def trio(t): return (goral, bear, musk)[min(2, int((t - 17.6) / .6))](t)
# ---------------- 물속 단면 ----------------
WL = A("brook")["wl"][1]; WB = 330
@lru_cache(None)
def bbg(): im = L.sky(WL + 6, 13).copy(); im = L.ridge(im, WL + 6, 60, 5, (K[1], K[2], K[3])); im = L.ridge(im, WL + 6, 30, 11, (K[0], K[1], K[2]), 40, 40); im = put(im, Q[0], YS > WL); return ep.over(im, "brook")
def water(im, t):
    """수면 아래를 푸르게 + 빛줄기 + 물결 선"""
    wl = WL + 5 + 2.2 * np.sin(XS / 13 + t * 3) + 1.4 * np.sin(XS / 5 - t * 4); m = (YS > wl) & (YS < 452 + 7 * np.sin(XS / 33)); u = np.clip((YS - wl) / 160, 0, 1); a = np.array(im).astype(float); a[m] = a[m] * .50 + np.array(Q[1]) * .50; im = Image.fromarray(a.astype(np.uint8)); ry = ((XS + (YS - WL) * .55 + 9 * np.sin(t * .8)) % 74); im = put(im, Q[2], m & (ry < 20) & ((1 - u) * .55 > BT)); im = put(im, Q[3], m & (ry > 6) & (ry < 11) & ((1 - u) * .5 > BT)); im = put(im, CREAM[2], np.abs(YS - wl) < 1.1); return put(im, Q[3], (YS > wl + 1) & (YS < wl + 5) & (((XS + t * 18) % 29) < 17)), m
def swim(im, n, x, y): o = A(n)["c"]; return ep.over(im, n, x - o[0], y - o[1])
def brook(t):
    f = t - 19.4; im, m = water(bbg().copy(), t); im = swim(im, f"fish{int(t * 12) % 8}", 300 - f * 62, 366 + 9 * math.sin(t * 2)) if f < 3.4 else im; im = swim(im, f"fish{int(t * 12 + 3) % 8}", 440 - f * 62, 408 + 7 * math.sin(t * 2 + 2)); im = swim(im, f"fish{int(t * 11 + 5) % 8}", 580 - f * 66, 352 + 8 * math.sin(t * 1.7 + 4))
    fg = f"fgs{int(2.5 + 2.4 * math.sin(t * 7))}"; o = A(fg)["c"]; im = ep.over(im, fg, 232 - o[0], WL + 2 - o[1]); im = L.airbub(im, [(70 + 50 * k + 6 * math.sin(t * 2 + k), 440 - ((t * 40 + k * 37) % 130), 2 + k % 3) for k in range(5)], t); return L.dust(im, t, 26, 5, 120, 280, -10, (K[4], K[5], CREAM[1]))
def frog(t):
    n = f"frog{int(round(2.5 + 2.5 * math.sin(t * 7)))}"; o = A(n)["c"]; im = Image.new("RGB", (W, H), Q[0]); im = fbgr().copy(); im = L.ocean(im, 236, t * .5, seed=33, sun=300, swell=.8); im = mist(im, 244, 26, t, .7); im = ep.over(im, n, 0, 10 + 2 * math.sin(t * 2), grime=.05); f = t - 24
    for k in range(4): r = ((f * 60 + k * 30) % 120); d = ImageDraw.Draw(im); d.arc([98 - r, 348 - r, 98 + r, 348 + r], 150, 250, fill=(CREAM[2], K[5], K[4], K[3])[int(r // 31)], width=2)
    return L.meadow(L.dust(im, t, 26, 5, 200, 600, -10, (K[4], K[5], CREAM[1])), t, 556, 3, t * 5, 170)
@lru_cache(None)
def fbgr(): im = L.sky(236, 11).copy(); im = L.ridge(im, 236, 60, 5, (K[1], K[2], K[3])); return L.ridge(im, 236, 30, 11, (K[0], K[1], K[2]), 40, 40)
def only(t): return marsh(t, True, 200, flock(t)) if t < 27.0 else musk(t)

z = lambda t, a, b, z0, z1, d=.8: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))
ep.scenes = [(0, hook, lambda t: (170, 185, z(t, 0, 5, 1.14, 1.05, 1.2))), (5.0, fields, lambda t: (180, 170, z(t, 5, 6.4, 1.14, 1.05, .6))), (6.4, zone, lambda t: (180, 335, z(t, 6.4, 9.2, 1.4, 1.05, 1.1))), (9.2, lambda t: aloft(t, True), lambda t: (180, 335, z(t, 9.2, 12.6, 1.25, 1.05))),
    (12.6, bear, lambda t: (178, 350, z(t, 12.6, 15.4, 1.35, 1.10))), (15.4, goral, lambda t: (178, 330, z(t, 15.4, 17.6, 1.3, 1.10))), (17.6, trio, lambda t: (178, 335, 1.32 - .18 * out_cubic(((t - 17.6) % .6) / .6) if t < 19.38 else 1.14)), (19.4, brook, lambda t: (180, 330 + 20 * in_out(seg(t, 19.6, 21)), z(t, 19.4, 24, 1.05, 1.22))),
    (24.0, frog, lambda t: (170, 330, z(t, 24, 25.6, 1.3, 1.08, .6))), (25.6, only, lambda t: (178, 170, z(t, 25.6, 28.4, 1.15, 1.07))), (28.4, aloft, lambda t: (180, 335, z(t, 28.4, 31, 1.3, 1.05))), (31, lambda t: marsh(t, True, 250, flock(t)), lambda t: (175, 185, z(t, 31, 34, 1.14, 1.12)))]
# ---------------- 글자(고정층) ----------------
def big(h, t, t0, top, n, unit, dur=.8, c=GOLD[1], pre="", sc=3, dec=0):
    k = pop(t, t0); u = out_cubic(seg(t, t0, t0 + dur)); title(h, 180, 110 + k, top, CREAM[2], 1); b = title(h, 176, 138 + k, f"{pre}{int(round(n * u)):,}{unit}", c, sc, w=3); return b
def o1(h, t):
    if t < 2.6: d = px.sign(h, [34, 104, 326, 190], None); px.text(d, (190, 115), "사람이 못 들어간 땅에", INK, FB22, "mt"); px.text(d, (180, 152), f"{int(4873 * out_cubic(seg(t, .1, 1.1))):,}종?", GOLD[0], FB22, "mt")
    else: big(h, t, 2.7, "DMZ 일원에 사는 생물", 4873, "종", .1); (t > 3.4) and px.tag(h, (54, 468), "2016 환경부·국립생태원 종합보고서")
def o2(h, t):
    big(h, t, 5.1, "식물·포유류·조류…", 7, "개 분야", .3, sc=2); dx = 66 - t * 7
    for q, s, p, to in ((5.2, "조류", (FT[0] + dx - 20, 300), (40, 236)), (5.5, "포유류", (240 - (t - 5) * 30 + 20, 424), (222, 452)), (5.8, "식물", (270, 322), (228, 226))):
        if t > q: tag(h, ep.at(t, *p), to, s)
def o3(h, t): big(h, t, 6.6, "DMZ 일원 면적", 1557, "㎢", 1.0)
def o4(h, t):
    big(h, t, 9.4, "한반도 생물종의", 20, "%", .8, pre="약 ")
    if t > 10.6: px.tag(h, (104, 468), "5종 중 1종꼴")
def o5(h, t): big(h, t, 12.8, "멸종위기 야생생물", 91, "종", .8, L.RED)
def o6(h, t): big(h, t, 15.5, "그중 Ⅰ급", 16, "종", .6, L.RED)
def o7(h, t): i = min(2, int((t - 17.6) / .6)); lines(h, t, 17.6 + .6 * i, "멸종위기 야생생물 Ⅰ급", ("산양", "반달가슴곰", "사향노루")[i], GOLD[1])
def o8(h, t):
    if t < 22.4: lines(h, t, 19.6, "개울을", "물속까지", CREAM[2])
    else: lines(h, t, 22.5, "여기에도", "Ⅰ급", L.RED)
    if 20.6 < t < 22.4: f = t - 19.4; x = 440 - f * 62; tag(h, ep.at(t, max(40, min(300, x - 30)), 408), (60, 446), "흰수마자")
    if 22.7 < t < 24: f = t - 19.4; x = 580 - f * 66; tag(h, ep.at(t, max(40, x - 30), 352), (60, 446), "흰수마자")
def o9(h, t): lines(h, t, 24.0, "연잎 위", "수원청개구리", GOLD[1])
def o10(h, t): lines(h, t, 25.7 if t < 27 else 27.0, "국내에선 DMZ 일원에서만", "두루미" if t < 27 else "사향노루", GOLD[1])
def o11(h, t): big(h, t, 28.6, "멸종위기 야생생물의", 41, "%", .9, pre="약 ")
def o12(h, t):
    if t > 31.2: k = pop(t, 31.2); d = px.sign(h, [34, 104 + k, 326, 190 + k], None); px.text(d, (190, 115 + k), "꼭 보고 싶은", INK, FB22, "mt"); px.text(d, (180, 152 + k), "동물은?", GOLD[0], FB22, "mt")
ep.scenes = [(*q, o) for q, o in zip(ep.scenes, (o1, o2, o3, o4, o5, o6, o7, o8, o9, o10, o11, o12))]
SFX = [(0, "whoosh_soft")] + [(.1 + i * .1, "tick") for i in range(10)] + [(1.2, "coin_get"), (2.7, "pop_low"), (3.4, "blip"), (4.3, "blip_soft"), (5.1, "pop_low"), (5.2, "blip"), (5.5, "blip"), (5.8, "blip"), (6.4, "whoosh_soft")] + [(6.6 + i * .1, "tick") for i in range(10)] + [(7.7, "coin_get"), (8.6, "whoosh_soft"), (9.2, "whoosh_rise"), (9.4, "pop_low"), (10.6, "blip"), (11.6, "whoosh_soft"), (12.6, "whoosh_soft"), (12.8, "boom"), (13.6, "clank"), (14.6, "blip_soft"), (15.4, "whoosh_soft"), (15.5, "boom"), (16.2, "clank"), (17.0, "blip_soft"), (17.6, "pop_low"), (18.2, "pop_low"), (18.8, "pop_low"), (19.4, "whoosh_soft"), (19.7, "pop_8bit"), (20.6, "blip"), (21.4, "pop_8bit"), (22.5, "pop_low"), (22.7, "blip"), (23.4, "pop_8bit"), (24, "pop_low"), (24.6, "blip_soft"), (25.1, "blip_soft"), (25.6, "whoosh_soft"), (25.7, "pop_low"), (26.4, "blip_soft"), (27, "pop_low"), (27.8, "blip_soft"), (28.4, "whoosh_rise")] + [(28.6 + i * .09, "tick") for i in range(10)] + [(29.6, "coin_get"), (30.3, "whoosh_soft"), (31, "whoosh_soft"), (31.2, "pop_low"), (32.3, "blip"), (33.2, "blip_soft")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "ocean")
