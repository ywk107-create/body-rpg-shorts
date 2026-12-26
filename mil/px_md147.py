"""MD147 접경지역 네 고장(최전방 지도, 픽셀 v3, 32.55초, 맑은 낮 톤). 3D = mil/assets_px_four.py(지도 14단계 mz* 포함) → out/MD147/px3. 부대·시설 표시 없음, 지도는 실제 해안선 + 휴전선 좌표(georgique/world-geojson), 38선은 위도 38.0.
흐름: 지도에 38선·휴전선 → 접경으로 빨려듦 → 네 고장이 켜짐 → 하얀 숲은 누가? → 철원 용암 → 양구 그릇 → 해안면 이름은 돼지 해 → 화천 언 강 → 답: 인제, 사람이 심은 자작나무 → 나무 위로 솟아올라 다시 지도"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_gen_mat as GMT, assets_px_map as MP; GMT.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 32.55; BGM = "horizon"
ep = Ep(ID, T, D, colors=56); A = ep.anc
T2, T3, T4, T5, T6, T7, T8, T9 = 3.8, 7.6, 11.1, 15.1, 18.55, 22.0, 25.5, 29.4; F = 15
@lru_cache(None)
def have(n, i):
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
fr = lambda t, t0, n, fps=F: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
ease_ = lambda q: q * q * (3 - 2 * q)
@lru_cache(64)
def back(hz, dr, e=0): im = L.sky(max(60, hz + 4), 5, drift=dr).copy(); im = L.ridge(im, hz + 14, 46 + e, 15, (K[1], K[2], K[3])); return L.ridge(im, hz + 20, 24 + e // 2, 9, (K[0], K[1], K[2]), 44, 0)
def lay(n, i, t, wind=5):
    q = K0(n, i); hz = int(max(20, min(560, A(q)["hz"][1]))) if "hz" in A(q) else None; im = back(hz or 330, int(t * wind)).copy(); s = PP.seq(D, q, None, hz); im.paste(s, (0, 0), s); return im, A(q), np.asarray(s)
def air(im, t, n=20, wind=-16): return L.dust(im, t, n, 5, 200, 600, wind, (CREAM[1], CREAM[2], K[5]))
PUFF = ((150, 160, 168), (204, 210, 208), (244, 242, 230))

# ---------------- 지도 ----------------
MDL = [(128.36175,38.61692),(128.31046,38.59149),(128.31512,38.51855),(128.28306,38.43642),(128.24836,38.41823),(128.21299,38.37383),(128.17432,38.36342),(128.14050,38.33396),(128.11193,38.33491),(128.07826,38.31036),(127.95666,38.31758),(127.87710,38.33098),(127.88194,38.31692),(127.82383,38.30493),(127.79771,38.32200),(127.78342,38.34835),(127.75311,38.33432),(127.73856,38.33987),(127.71604,38.32932),(127.69991,38.33605),(127.68866,38.32222),(127.61754,38.32348),(127.61402,38.33486),(127.57534,38.33716),(127.49878,38.29701),(127.47383,38.31322),(127.38438,38.33383),(127.30408,38.31599),(127.23792,38.33219),(127.15319,38.30544),(127.13791,38.31547),(127.12669,38.29976),(127.01234,38.23663),(127.00297,38.21754),(126.98768,38.21341),(126.96248,38.18976),(126.97473,38.18107),(126.95060,38.15958),(126.96780,38.14660),(126.96398,38.13465),(126.94117,38.13194),(126.90654,38.11683),(126.89770,38.10005),(126.88135,38.10369),(126.85352,38.03756),(126.83501,38.02985),(126.82176,38.00661),(126.70389,37.95474),(126.66813,37.95564),(126.67242,37.92613),(126.69116,37.91735),(126.67873,37.89358),(126.69458,37.83567)][::-1]   # 서 → 동
TOWN = (("철원", 127.31, 38.15), ("화천", 127.71, 38.106), ("양구", 127.99, 38.11), ("인제", 128.17, 38.07)); TC = (((132, 26, 28), (222, 52, 44), (255, 164, 140)), ((26, 60, 128), (58, 116, 206), (150, 200, 246)), ((34, 104, 84), (72, 186, 146), (190, 240, 212)), ((150, 152, 160), (240, 238, 228), (255, 255, 250))); LIT = ((176, 104, 20), (238, 172, 44), (255, 226, 128)); SIDE = (104, 58, 24); px_tone.KEEP.update(LIT + (SIDE,) + sum(TC, ()))
C38 = ((120, 24, 24), (222, 52, 40), (255, 170, 140)); CMDL = ((40, 44, 60), (246, 240, 220), (255, 255, 250)); px_tone.KEEP.update(C38 + CMDL)
MEAD = {(92, 100, 52): (98, 160, 64), (172, 160, 86): (182, 212, 100), (40, 46, 34): (52, 98, 44), (36, 29, 29): (34, 72, 46), (84, 62, 46): (62, 116, 56), (146, 102, 62): (120, 174, 60), (70, 66, 72): (98, 92, 100), (104, 108, 110): (152, 146, 142), (214, 202, 168): (236, 228, 204), (246, 196, 104): (236, 228, 150)}; px_tone.KEEP.update(MEAD.values())   # 지도 땅을 맑은 낮 풀빛으로
@lru_cache(16)
def view(k):
    v = MP.View(D, f"mz{k:02d}"); g = np.array(v.rgba); g0 = g.copy()
    for a, b in MEAD.items(): g[(g0[..., :3] == a).all(-1), :3] = b
    v.rgba = Image.fromarray(g); p = [v.px(a, b) for a, b in MDL if b > 38.0] + [v.px(a, b) for a, b in ((129.4, 38.70), (129.4, 38.0), (126.80, 38.0))]; m = Image.new("1", (W, H)); ImageDraw.Draw(m).polygon([tuple(map(float, q)) for q in p], fill=1); v.band = np.array(m) & (np.asarray(v.rgba)[..., 3] > 0); v.lum = np.asarray(v.rgba)[..., :3].mean(-1); return v
@lru_cache(4)
def strip_(k, n):
    """38선~휴전선 사이 땅을 밝히고 살짝 들어 올린 층. n=0~24 서쪽부터 켜진 정도"""
    v = view(k); m = v.band & (np.nan_to_num(v.lon, nan=999) < 126.75 + 2.0 * n / 24); o = np.zeros((H, W, 4), np.uint8); h = 5 if n else 0; up = np.zeros_like(m); up[:H - h] = m[h:]
    for j in range(h): s = np.zeros_like(m); s[:H - j] = m[j:]; o[s] = (*SIDE, 255)
    lu = np.zeros((H, W)); lu[:H - h] = v.lum[h:]; q = np.array(LIT)[np.where(lu > 150, 2, np.where(lu > 88, 1, 0))]; o[up, :3] = q[up]; o[up, 3] = 255; e = up & ~(np.roll(up, 1, 0) & np.roll(up, -1, 0) & np.roll(up, 1, 1) & np.roll(up, -1, 1)); o[e, :3] = INK; return Image.fromarray(o)
def mk(t): return max(0, min(13, round(13 * ease_(seg(t, 1.75, 2.95)))))
def back_(t): return 13 - mk(t)
def land(t, k, n, l38, lm, pins, trees=0):
    v = view(k); im = v.frame(t).copy(); w = 3 if k < 6 else 4
    if n > 0: s = strip_(k, n); im.paste(s, (0, 0), s)
    im, _ = PP.road(im, [v.px(125.35 + .1 * i, 38.0) for i in range(41)], l38, w, C38, 3)
    if lm > 0: im, _ = PP.road(im, [(x, y - 5 * (n > 0)) for x, y in (v.px(a, b) for a, b in MDL)], lm, w - 1, CMDL, 3)
    for (nm, lo, la), c, q in sorted(zip(TOWN, TC, pins), key=lambda r: -r[0][2]):
        if q > 0: x, y = v.px(lo, la); y -= 5 * (n > 0); H_ = (24 + k * .7) * q; d = ImageDraw.Draw(im); d.ellipse([x - 8, y - 3, x + 4, y + 3], fill=SIDE); d.line([x, y, x, y - H_], fill=INK, width=5); d.line([x, y, x, y - H_], fill=CREAM[2], width=2); PP.ball(im, x, y - H_, (5.5 + k * .16) * min(1, q + .2), c)
    return im
def bounce(q): return 0 if q <= 0 else 1 if q >= 1 else 1 + 1.9 * (q - 1) ** 3 + .9 * (q - 1) ** 2
def s1(t):
    k = mk(t); im = land(t, k, int(24 * seg(t, .62, 1.25)), .30 + .70 * out_cubic(seg(t, 0, .42)), seg(t, .22, .66), [bounce(seg(t, .62 + .11 * i, .92 + .11 * i)) for i in range(4)])
    if 0 < k < 13: im = L.streaks(im, 170, 300, 0, 360, 22, 190 - 40 * seg(t, 1.75, 2.95), 420, int(t * 20), (CREAM[2], px_tone.CLOUD[1]))
    return im
def lit(t, i): return T2 + .45 + .62 * i
def s2(t):
    im = land(t, 13, 24, 1, 1, [1 + .55 * math.sin(math.pi * seg(t, lit(t, i), lit(t, i) + .35)) for i in range(4)]); v = view(13); d = ImageDraw.Draw(im)
    for i, (nm, lo, la) in enumerate(TOWN):
        u = t - lit(t, i)
        if 0 <= u < .8:
            x, y = v.px(lo, la); r = 6 + 60 * u; d.ellipse([x - r, y - 5 - r * .62, x + r, y - 5 + r * .62], outline=INK, width=4); d.ellipse([x - r, y - 5 - r * .62, x + r, y - 5 + r * .62], outline=CREAM[2], width=2)
            im = L.debris(im, u, 9, x, y - 26, 30 + i, (40, 90), (-160, -20), 170, .8, (K[5], CREAM[2], LIT[1])); d = ImageDraw.Draw(im)
    return im
# ---------------- 3D 장면 ----------------
@lru_cache(None)
def tree_(): s = PP.seq(D, "tr", None, None); return s.crop(s.getbbox()).resize((64, 128), Image.NEAREST)
def drift(im, t, t0, d=1.35, y=300):
    """하얀 나무가 바람을 타고 스쳐 지나간다('하얀 숲 찾기'의 표시)"""
    u = seg(t, t0, t0 + d)
    if 0 < u < 1: s = tree_().rotate(14 * math.sin(u * 9), Image.NEAREST, True); im.paste(s, (int(-60 + 430 * u), int(y - 60 * math.sin(math.pi * u))), s); im = L.streaks(im, -60 + 430 * u, y + 40, 180, 40, 5, 30, 110, int(t * 12), (CREAM[2], px_tone.CLOUD[1]))
    return im
def s3(t):
    im, a, s = lay("fw", fr(t, T3, 52), t); u = t - T3; im = L.streaks(im, 176, 320, 0, 360, 14, 210, 430, int(t * 15), (CREAM[2], L.O[4] if len(L.O) > 4 else CREAM[1])) if u < 2.0 else im
    return L.debris(im, u - 1.9, 26, 176, 430, 5, (60, 170), (-150, -30), 60, 1.6, ((176, 212, 96), (120, 180, 60), CREAM[2])) if u > 1.9 else im
def s4(t):
    u = t - T4; im, a, s = lay("ch", fr(t, T4, 60), t); m = s[..., 3] > 0
    if u < 1.9: f = a["front"]; im = L.light_splash(im, m, 180, min(600, max(80, f[1])), 90, K[5], CREAM[2], .35 * (1 - seg(u, 1.4, 1.9))); R_ = random.Random(3); im = L.smoke(im, [(R_.uniform(20, 340), f[1] - 20 - 90 * ((u * .8 + j / 9) % 1), 16 - 8 * ((u * .8 + j / 9) % 1)) for j in range(9)], 4, ((92, 84, 92), (150, 142, 146), (212, 204, 200)), .55 * (1 - seg(u, 1.5, 1.9)), 10, t); im = L.dust(im, t, 26, 9, 150, 560, 10, (K[5], K[4], CREAM[2]))
    if 1.0 < u < 2.7: R_ = random.Random(9); im = L.smoke(im, [(R_.uniform(10, 300), R_.uniform(250, 520) - 70 * v, 5 + 12 * v) for v in (((u * .9 + R_.random()) % 1) for _ in range(16))], 6, PUFF, .55 * seg(u, 1.0, 1.4) * (1 - seg(u, 2.1, 2.7)), 10, t)
    return drift(air(im, t, 10) if u > 1.9 else im, t, T4 + 2.75, 1.3, 330)
PUFF = ((150, 160, 168), (204, 210, 208), (244, 242, 230))
def s5(t): return drift(air(lay("yp", fr(t, T5, 52), t)[0], t), t, T5 + 2.2, 1.2, 250)
def s6(t):
    u = t - T6; im, a, s = lay("pg", fr(t, T6, 52), t)
    if u > .8: p = a["pig"]; im = L.smoke(im, [(p[0] - 60 - 24 * j, p[1] + 66 - 5 * j, 7 + 2 * j) for j in range(3)], 7, PUFF, .55, 10, t) if p[0] < 420 else im
    return air(im, t)
def s7(t):
    u = t - T7; im, a, s = lay("ic", fr(t, T7, 52), t); f = a["fish"]; h = a["hole"]
    if 1.72 < u < 2.6: im = L.debris(im, u - 1.72, 18, h[0], h[1] - 4, 8, (50, 120), (-140, -40), 260, .85, ((120, 196, 236), (250, 252, 246), (46, 104, 178)))
    im = L.dust(im, t, 46, 12, 90, 620, -22, ((250, 252, 246), CREAM[2], (250, 252, 246))); return drift(im, t, T7 + 2.35, 1.1, 300)
def s8(t):
    u = t - T8; im, a, s = lay("ij", fr(t, T8, 106), t)
    for k, t0 in enumerate((.55, .75, .95)):
        if 0 <= u - t0 < 1.3: im = L.debris(im, u - t0, 14, (70, 280, 170)[k], (330, 340, 300)[k], 40 + k, (40, 130), (-165, -15), 190, 1.3, ((214, 120, 48), (238, 188, 84), (120, 72, 40)))
    return air(im, t, 24) if u < 4.6 else L.dust(im, t, 34, 6, 120, 620, -20, ((176, 212, 96), CREAM[2], (120, 180, 60)))

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK, t1=None):
    px._NUM["34,326"] = no; k = pop(t, t0) if t1 is None else -int(4 * math.sin(math.pi * seg(t, t1, t1 + .2))); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); px.text(d, (180, 150 + k), large, c, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k])
def chip(h, t, t0, s, x=22, y=460): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
ORD = ("철원", "양구", "화천", "인제")
def strip(h, t, now, t0):
    """네 고장 진행 줄: 지금 어디인지, 몇 곳 남았는지"""
    d = ImageDraw.Draw(h); w = 46
    for k, s in enumerate(ORD):
        x = 81 + k * 50; on = k + 1 < now or (k + 1 == now and t > t0); j = -int(3 * math.sin(math.pi * seg(t, t0, t0 + .25))) if k + 1 == now else 0; d.rectangle([x, 194 + j, x + w - 1, 210 + j], fill=GOLD[1] if on else px.NIGHT[1], outline=INK); d.line([x + 1, 195 + j, x + w - 2, 195 + j], fill=GOLD[2] if on else px.NIGHT[2]); px.text(d, (x + w // 2, 197 + j), s, INK if on else CREAM[1], FB11, "mt")
def o1(h, t):
    card(h, t, 1, -1, "38선 북쪽인데", "우리 고장?", L.RED); v = view(mk(t))
    if .30 < t < 1.7: tag(h, ep.at(t, *v.px(126.9, 38.0)), (24, 372), "38선")
    if .75 < t < 1.7: tag(h, ep.at(t, *v.px(128.2, 38.37)), (236, 214), "휴전선")
    if t > 3.0: tag(h, ep.at(t, *v.px(127.0, 38.0)), (24, 440), "38선"); tag(h, ep.at(t, *v.px(127.55, 38.32)), (60, 206), "휴전선")
def o2(h, t):
    card(h, t, 2, T2 + .1, "1954년", "우리 행정 시작", GOLD[0]); v = view(13)
    for i, (p, q) in enumerate(((24, 206), (96, 440), (168, 206), (236, 440))):
        if t > lit(t, i): lo, la = TOWN[i][1:]; x, y = v.px(lo, la); tag(h, ep.at(t, x, y - (30 if q < 300 else 2)), (p, q), TOWN[i][0])
def o3(h, t): card(h, t, 3, T3 + .1, "이 하얀 숲에", "69만 그루", GOLD[0]); t > T3 + 1.75 and chip(h, t, T3 + 1.75, "하얀 숲은 네 곳 중 어디?")
def o4(h, t):
    u = t - T4; card(h, t, 4, T4 + .1, "철원", "용암이 만든 땅", L.RED); strip(h, t, 1, T4 + .25); i = fr(t, T4, 60)
    if .35 < u < 1.2: tag(h, at("ch", i, t, "lava"), (24, 440), "용암")
    if 1.35 < u < 2.0: tag(h, at("ch", i, t, "lava"), (24, 440), "식으면 검은 바위")
    if u > 2.75: tag(h, at("ch", i, t, "wall"), (190, 440), "협곡")
def o5(h, t):
    u = t - T5; card(h, t, 5, T5 + .1, "양구 해안면", "펀치볼", GOLD[0]); strip(h, t, 2, T5 + .25); i = fr(t, T5, 52)
    if .3 < u < 1.0: tag(h, at("yp", i, t, "gh"), (24, 456), "시래기 말리는 곳")
    if u > 1.75: tag(h, at("yp", i, t, "bw"), (24, 456), "화채 그릇을 닮았다")
def o6(h, t):
    u = t - T6; k = 1.55
    if u < k: card(h, t, 6, T6 + .1, "산속인데 이름이", "해안면?", L.RED)
    else: card(h, t, 6, 0, "바다가 아니라", "돼지 해", L.RED, T6 + k)
    strip(h, t, 2, 0); i = fr(t, T6, 52)
    if .3 < u < 1.3: tag(h, at("pg", i, t, "ring"), (24, 222), "바다는 어디?")
    if u > 1.75: chip(h, t, T6 + 1.75, "뱀을 쫓은 돼지 이야기")
def o7(h, t):
    u = t - T7; card(h, t, 7, T7 + .1, "화천", "언 강 축제", GOLD[0]); strip(h, t, 3, T7 + .25); i = fr(t, T7, 52)
    if .9 < u < 1.7: tag(h, at("ic", i, t, "hole"), (24, 440), "얼음 구멍")
    if u > 1.95: chip(h, t, T7 + 1.95, "그럼 하얀 숲은?")
def o8(h, t):
    u = t - T8; i = fr(t, T8, 106); strip(h, t, 4, T8 + .25)
    if t < T9: card(h, t, 8, T8 + .1, "하얀 숲의 답", "인제", L.RED)
    else: card(h, t, 9, T9 + .05, "모두 사람 손으로", "69만 그루", GOLD[0])
    if .15 < u < .75: tag(h, at("ij", i, t, "old"), (24, 222), "병든 소나무")
    if 1.75 < u < 2.5: tag(h, at("ij", i, t, "sap"), (24, 222), "어린 자작나무")
    if 2.1 < u < 3.85: chip(h, t, T8 + 2.1, "더 신기한 지도는 프로필에")
ep.scenes = [(0, s1, lambda t: (176, 320, 1.0 + .02 * seg(t, 0, 1.7) * (1 - seg(t, 1.75, 2.9))), o1), (T2, s2, lambda t: (176, 330, z(t, T2, T3, 1.0, 1.05)), o2), (T3, s3, lambda t: (180, 330, 1.0), o3), (T4, s4, lambda t: (176, 330, 1.0), o4), (T5, s5, lambda t: (180, 330, 1.0), o5), (T6, s6, lambda t: (190, 340, z(t, T6, T7, 1.0, 1.06)), o6), (T7, s7, lambda t: (150, 330, z(t, T7, T8, 1.0, 1.10)), o7), (T8, s8, lambda t: (180, 330, 1.0), o8)]
ep.shakes = [(.24, 3), (.80, 2), (1.1, 2), (2.95, 2)] + [(T2 + .45 + .62 * i, 1) for i in range(4)] + [(T4 + 1.95, 3), (T6 + 1.55, 2), (T7 + 1.75, 2), (T8 + .75, 2)]
SFX = [(0, "whoosh_rise"), (.24, "clank"), (.32, "whoosh_soft")] + [(.74 + .11 * i, "tick") for i in range(4)] + [(1.05, "blip_soft"), (1.75, "whoosh_rise"), (2.95, "pop_low"), (3.35, "blip"), (T2, "whoosh_soft")] + [(T2 + .45 + .62 * i, "coin_get") for i in range(4)] + \
      [(T2 + 3.1, "tick"), (T3, "whoosh_rise"), (T3 + .7, "whoosh_soft"), (T3 + 1.35, "whoosh_soft"), (T3 + 1.95, "whoosh_rise"), (T3 + 2.7, "blip_soft"), (T4, "launch_roar"), (T4 + 1.25, "buzz_down"), (T4 + 1.95, "boom"), (T4 + 2.6, "blip"), (T4 + 2.9, "whoosh_soft"), (T4 + 3.5, "tick"), (T5, "whoosh_soft"), (T5 + .35, "blip"), (T5 + .8, "whoosh_rise"), (T5 + 1.8, "coin_get"), (T5 + 2.4, "whoosh_soft"), (T5 + 3.0, "tick"), (T6, "whoosh_soft"), (T6 + .4, "alarm_2tone"), (T6 + 1.55, "hit_crunch"), (T6 + 1.95, "blip_soft"), (T6 + 2.6, "whoosh_soft"), (T6 + 3.1, "tick"),
       (T7, "whoosh_rise"), (T7 + .75, "clank"), (T7 + 1.2, "pop_low"), (T7 + 1.75, "coin_get"), (T7 + 2.0, "blip_soft"), (T7 + 2.5, "whoosh_soft"), (T7 + 3.1, "tick"), (T8, "whoosh_soft"), (T8 + .3, "whoosh_soft"), (T8 + .75, "hit_crunch"), (T8 + 1.3, "blip"), (T8 + 1.6, "pop_low"), (T8 + 1.9, "pop_low"), (T8 + 2.5, "whoosh_rise"), (T8 + 3.35, "coin_get"), (T9 + .1, "blip"), (T9 + .5, "whoosh_rise"), (T9 + 1.4, "whoosh_soft"), (T9 + 2.2, "blip_soft"), (T9 + 2.75, "whoosh_rise")]
def frame(t):
    out = ep.frame(t); return px.dissolve(out, ep.frame(0), seg(t, T - .15, T)) if t > T - .15 else out

# ---------------- 점검 도구(그대로 둔다) ----------------
def _look(t):
    try: return px.safe_view(frame(t)).resize((W, H), 0)
    except Exception as e: return f"{t}초: {type(e).__name__} {str(e)[:160]}"
def _lab(k):
    r = []; bl = Image.new("RGB", (W, H), (90, 90, 90))
    for i in range(k, int(T * 30), 4):
        try: px.overlay(bl.copy(), i / 30, ep.sc(i / 30)[3])
        except Exception as e: r.append(f"{i / 30:.2f}초 {str(e)[:120]}")
    return r
def _sheet(R, f, c=6):
    [print(r) for r in R if isinstance(r, str)]; R = [r for r in R if not isinstance(r, str)]; os.makedirs(f"out/{ID}", exist_ok=True)
    if R: s = Image.new("RGB", (366 * min(c, len(R)), 646 * -(-len(R) // c))); [s.paste(r, (i % c * 366, i // c * 646)) for i, r in enumerate(R)]; s.save(f"out/{ID}/{f}"); print(f"out/{ID}/{f}")
def _video(ts):
    import subprocess as sp
    v = f"out/{ID}/{ID}.mp4"; go = lambda *a: ["ffmpeg", "-loglevel", "error", *a, "-vf", "scale=360:640:flags=neighbor", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]; n = W * H * 3
    _sheet([Image.frombytes("RGB", (W, H), sp.run(go("-ss", str(t), "-i", v, "-frames:v", "1"), capture_output=True).stdout) for t in ts], "video.png"); p = sp.Popen(go("-i", v), stdout=sp.PIPE); B, F, k = [], [], 0
    while len(b := p.stdout.read(n)) == n:
        B = (B + [np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.int16)])[-3:]; k += 1
        if len(B) == 3: F.append((float(((np.abs(B[1] - B[0]).max(-1) > 40) & (np.abs(B[2] - B[0]).max(-1) < 12)).mean() * 100), round((k - 2) / 30, 2)))
        if min(B[-1][:, 0].max(), B[-1][:, -1].max(), B[-1][0].max(), B[-1][-1].max()) < 14: print("화면 끝이 검다:", round((k - 1) / 30, 2), "초")
    print("깜빡임 % 큰 순서(4 넘으면 그 순간을 연속 프레임으로 볼 것):", [(round(a, 1), t) for a, t in sorted(F, reverse=True)[:6]])
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor as Pool
    a = sys.argv; ts = [float(x) for x in a[2:]]
    if "--look" in a:
        with Pool(3) as p: _sheet(list(p.map(_look, ts)), "look.png")
    elif "--labels" in a:
        with Pool(4) as p: R = sum(p.map(_lab, range(4)), [])
        print(f"글자 문제 {len(R)}곳", *R[:12], sep="\n")
    elif "--video" in a: _video(ts)
    else: px.render_video(frame, T, f"out/{ID}", ID, SFX, (), bgm=BGM, only=ts if "--preview" in a else None); print("done", ID)
