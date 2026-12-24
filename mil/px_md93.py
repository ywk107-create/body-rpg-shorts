"""MD93 1950 낙동강 방어선 (픽셀 v3, 39.4초, 그날의 기록 = 추모 톤) → out/MD93/MD93.mp4 + contact.png
사용: python mil/px_md93.py [--warm | --still 초… | --preview 초…]   (3D = mil/assets_px_nak.py, 지도 = mil/assets_px_map.py pus·kor → out/px3_md93)
흐름: 새벽 강 둔덕의 병사들 → 피란길 → 실제 해안선 입체 지도(남은 땅·지킨 선) → 끊긴 철교 → 달밤의 참호 → 물통을 나누는 병사들 → 지도(인천) → 북으로 걷는 행렬 → 왜관 언덕의 추모 → 빈 둔덕의 철모와 국화(첫 장면과 같은 자리)
사실·출처는 mil/specs/MD93.json. 지형·다리·선·조형물은 개략. 폭발·교전·게임 요소 없음, 글자는 고정층."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import px; px.SAFE = True
import px_ppl as PP, px_eset as G, assets_px_map as MP
from px_kitb import *
D, T = "out/px3_md93", 39.4; ep = K3.Ep("MD93", T, D, 48)
FL, M1, M2, IR, HO, SH, M3, AD, ME, EN = 4.0, 7.6, 11.0, 14.6, 18.2, 21.8, 25.4, 28.6, 32.0, 35.4
N = dict(dawn=24, flee=40, iron=40, hold=24, share=40, adv=36, mem=40, end=0)
KW = lambda n, i: dict(hz=int(G.anc(D, n, i)["hz"][1]), grain=G.LAND + ("grass",))
FOG, FOG2 = (156, 150, 152), (206, 196, 184)
SOFT = {tuple(K[0]): (46, 58, 88), tuple(K[1]): (76, 90, 120), tuple(K[2]): (126, 126, 144), tuple(K[3]): (168, 134, 122), tuple(K[4]): (222, 176, 132), tuple(K[5]): (246, 218, 168)}
@lru_cache(90)
def sad(n, i, night):
    """땅·사람 색을 새벽빛으로 가라앉힌 층"""
    q = G.lay(D, n, i, **KW(n, i))
    _, cls, _ = L.toon3(D, G.key(D, n, i).split("/")[-1], bands=(.40, .80), hz=None, grime=.05); from scipy.ndimage import binary_dilation as bd; a = np.array(q); ink = (a[..., :3] == INK).all(-1); a[ink & bd((cls == "soil") & ~ink, iterations=2) & ~bd(np.isin(cls, ("boot", "skin", "gun", "dark", "helm")) & ~ink, iterations=2), :3] = L.RAMP["soil"][0]
    if n in ("mem", "end"):                                                  # 국화는 푸른 그늘 없이 흰색으로
        for c0, c1 in zip(L.RAMP["snow"], ((150, 140, 128), (226, 216, 196), (250, 244, 226))): a[(a[..., :3] == c0).all(-1), :3] = c1
    if n in ("dawn", "iron", "mem", "end"):                                  # 둔덕은 흙 얼룩을 마른 풀색으로
        for c0, c1 in zip(L.RAMP["soil"], L.RAMP["uni"]): a[(a[..., :3] == c0).all(-1) & (YS > 380), :3] = c1
    q = Image.fromarray(a)   # 흙 얼룩의 딱딱한 테두리를 부드럽게
    if night: a = np.array(q); a[..., :3] = G.nightc(a[..., :3], (.50, .56, .72), (8, 12, 24)); return Image.fromarray(a)
    a = np.array(q); f = a[..., :3].astype(float); ink = (a[..., :3] == INK).all(-1); g = f.mean(-1, keepdims=True); o = np.clip((f * .74 + g * .26) * (.93, .88, .95) + (6, 4, 8), 0, 255).astype(np.uint8); o[ink] = INK; a[..., :3] = o; return Image.fromarray(a)
@lru_cache(90)
def water(n, i): a = np.asarray(G.lay(D, n, i, **KW(n, i))); w = np.zeros(a.shape[:2], bool); [w.__ior__((a[..., :3] == c).all(-1) & (a[..., 3] > 0)) for c in L.RAMP["water"]]; return w
@lru_cache(40)
def sky_(hz, dr, seed): return PP.grade(L.ridge(L.sky(hz, seed, drift=dr), hz, 60, 5, (K[1], K[2], K[3])), SOFT)
def scene(n, i, t, seed=3, night=False, wat=True, fog=.62, keep=True):
    """하늘 + 강물 + 새벽빛 땅 + 강 위로 흐르는 물안개"""
    i = i if i is None else int(clamp(i, 0, N[n] - 1)); hz = KW(n, i)["hz"]; q = sad(n, i, night); a = np.asarray(q)
    im = L.night_sky(max(hz, 60), seed, drift=t * 5, moon=(304, 66, 12), t=t) if night else sky_(hz, int(t * 5), seed).copy()
    im = L.cloud_row(im, hz - 96, t * 5, 41, 30, 9, 18, (K[0], K[1], K[2], S[1]) if night else ((52, 68, 96), (104, 106, 126), (168, 134, 122), (222, 176, 132)), 34, 720, 60, -.04)
    im.paste(q, (0, 0), q)
    if wat:
        w = water(n, i); im = L.ocean(im, hz, t, 0, 70, 262 if night else 300, .8, w); im = im if night else PP.grade(im, SOFT); land = (a[..., 3] > 0) & ~w; v = L.fbm((XS + t * 5) / 20, YS / 6, 6, 3); near = np.zeros_like(w)
        for k in (1, 2, 3): near |= np.roll(land, -k, 0) & (v * 4.2 > k + .3)
        im = L.put(im, (92, 112, 134) if night else (150, 158, 158), w & near & (YS > hz + 30))
    if fog:
        y = hz + 74
        im = mist(im, y, 20, t, fog, (74, 88, 112) if night else FOG, (112, 126, 148) if night else FOG2, 7, 23, 80, 11, keep=near_(n, i))
    return im
@lru_cache(90)
def near_(n, i):
    """안개 앞에 남길 것: 사람·풀·조형물(먼 산·물·모래만 안개에 잠긴다)"""
    _, cls, lit = L.toon3(D, G.key(D, n, i).split("/")[-1], bands=(.40, .80), hz=None, grime=.05); return np.isin(cls, FOLK + ("wall", "rock", "snow", "wood", "red", "blue", "blanket", "teal2", "scarf", "bag")) & (YS > 150)
def s_dawn(t): return gulls(scene("dawn", int(t * 9) % 24, t), t, 4, 150)
def low(im, k): a = np.asarray(im); return Image.fromarray(np.concatenate([a[:k][::-1], a[:-k]]))     # 그림을 k칸 내려 제목 자리를 비운다(위는 하늘을 이어 붙임)
def s_flee(t): return L.dust(low(scene("flee", (t - FL) * 11, t, 4, fog=.45), 46), t, 26, 5, 380, 520, -12, ((120, 104, 88), (170, 150, 126)))
def s_iron(t): return gulls(scene("iron", (t - IR) * 11, t, 5, fog=.70), t, 3, 170)
def s_hold(t): return scene("hold", int(t * 9) % 24, t, 8, True, fog=.55)
def s_share(t): return L.dust(scene("share", int((t - SH) * 10.8) % 40, t, 6, fog=.40), t, 14, 4, 380, 620, -8, (FOG, FOG2))
def s_adv(t): return L.dust(scene("adv", (t - AD) * 10.6, t, 7, wat=False, fog=0), t, 34, 6, 300, 560, -14, ((120, 104, 88), (170, 150, 126), FOG2))
def s_mem(t): return gulls(scene("mem", (t - ME) * 11.6, t, 5, fog=.66), t, 4, 180)
def s_end(t):
    im = scene("end", None, t + 6); d = ImageDraw.Draw(im)
    for k in range(16):                                                      # 바람에 날리는 흰 꽃잎
        z = .6 + (k * 7 % 10) / 10; x = (k * 53 + t * 26 * z + 10 * math.sin(t * 1.3 + k)) % 400 - 20; y = 300 + (k * 47 + t * 15 * z) % 300; c = CREAM[2] if z > 1 else FOG2; d.rectangle([x, y, x + (2 if z > 1.1 else 1), y + 1], fill=c)
    return gulls(im, t, 4, 150)
# ---------------- 지도 ----------------
view = lru_cache(None)(lambda n: MP.View(D, n))
NAK = [(128.73, 36.56), (128.4, 36.56), (128.26, 36.40), (128.37, 36.12), (128.40, 35.99), (128.42, 35.83), (128.42, 35.70), (128.37, 35.58), (128.47, 35.38), (128.84, 35.39), (128.98, 35.31), (128.95, 35.08)]
LINE = [(128.48, 35.06), (128.46, 35.24), (128.47, 35.38), (128.37, 35.58), (128.42, 35.75), (128.40, 35.99), (128.65, 36.2), (129.0, 36.2), (129.45, 36.33)]     # 원 대본의 개략 구역 경계
AREA = LINE + [(130.2, 36.3), (130.0, 34.95), (129.1, 34.9), (128.9, 34.6), (128.48, 34.6)]
@lru_cache(None)
def inside(n):
    v = view(n); x, y = np.nan_to_num(v.lon), np.nan_to_num(v.lat); r = np.zeros(x.shape, bool)
    for (a, b), (c, d) in zip(AREA, AREA[1:] + AREA[:1]):
        if b != d: r ^= ((b > y) != (d > y)) & (x < (c - a) * (y - b) / (d - b) + a)
    return r & v.land
def mapf(n, t, dim, u=0.0):
    """남은 땅만 금빛으로, 나머지는 어둡게(dim=0~1) + 낙동강 + 지킨 선(u=이어진 정도)"""
    v = view(n); im = v.frame(t, .3); a = np.array(im); f = a.astype(float); s = inside(n); o = v.land & ~s; f[o] = f[o] * (1 - .52 * dim) + np.array([10, 12, 20]) * dim; g = s & (BT < .34 * dim); f[g] = f[g] * .55 + np.array(GOLD[1]) * .45; im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)); im = river(im, v, NAK, w=3 if n == "pus" else 1)
    if u > 0:
        q = [v.px(a_, b_, .10) for a_, b_ in LINE]; s_ = np.r_[0, np.cumsum([math.dist(p, r) for p, r in zip(q, q[1:])])]; e = s_[-1] * u; r = [q[0]] + [p for p, k in zip(q[1:], s_[1:]) if k < e] + [tuple(np.interp(e, s_, [p[j] for p in q]) for j in (0, 1))]; d = ImageDraw.Draw(im); d.line(r, fill=INK, width=8, joint="curve"); d.line(r, fill=GOLD[1], width=4, joint="curve"); d.line([(x, y - 1) for x, y in r], fill=CREAM[2], width=1)
    return im
CITY = (((128.57, 35.21), "마산", .5), ((128.6, 35.87), "대구", 1.2), ((129.22, 35.86), "경주", 1.9)); INC = (126.63, 37.46)
def s_m1(t): return tone(mapf("kor", t, out_cubic(seg(t, M1 + .3, M1 + 1.5))), {})
def s_m2(t):
    im = mapf("pus", t, 1, in_out(seg(t, M2 + .1, M2 + 2.4))); v = view("pus")
    for p, _, k in CITY: t > M2 + k and pin(im, v, p, t, CREAM[2], 18)
    return im
def s_m3(t):
    v = view("kor"); im = mapf("kor", t, 1, 1); im = arrow(im, [v.px(125.3, 36.7, .05), v.px(125.75, 37.2, .05), v.px(126.45, 37.42, .05)], out_cubic(seg(t, M3 + .3, M3 + 1.6)), (120, 170, 190), 8); return pin(im, v, INC, t, CREAM[2], 20) if t > M3 + 1.2 else im
# ---------------- 글자(고정층) ----------------
def at(t, n, p): return ep.at(t, *view(n).px(*p, .15))
def o_dawn(h, t): title(h, 180, 112, "더는 물러설 곳이 없던", CREAM[1], 1); r = title(h, 164, 142, str(max(1, int(round(55 * out_cubic(seg(t, .2, 1.6)))))), CREAM[2], 4, w=3); title(h, r[2] + 28, r[3] - 36, "일", CREAM[1], 1)
def o_flee(h, t): lines(h, t, FL, "1950년 8월 1일", "낙동강까지", CREAM[2])
def o_m1(h, t): lines(h, t, M1, "남은 땅은 국토의", "약 10%", CREAM[2]); px.tag(h, (18, 218), "개략도"); t > M1 + 1.2 and K3.tag(h, at(t, "kor", (128.9, 35.7)), (190, 470), "부산 교두보")
def o_m2(h, t):
    lines(h, t, M2, "낙동강을 따라 이어진", "최후의 저지선", CREAM[2]); px.tag(h, (18, 218), "개략도")
    for (p, s, k), q in zip(CITY, ((36, 470), (30, 300), (238, 280))): t > M2 + k and K3.tag(h, at(t, "pus", p), q, s)
def o_iron(h, t): lines(h, t, IR, "대구로 가는 길목", "왜관·다부동", CREAM[2]); px.tag(h, (18, 486), "다리 모습은 개략")
def o_hold(h, t): lines(h, t, HO, "8월 공세" if t < HO + 1.7 else "8월 공세, 9월 공세", "막아냈다", CREAM[2])
def o_share(h, t): lines(h, t, SH, "국군과 유엔군", "함께 지켰다", CREAM[2])
def o_m3(h, t): lines(h, t, M3, "1950년 9월 15일", "인천상륙작전", CREAM[2]); px.tag(h, (18, 218), "개략도"); t > M3 + 1.3 and K3.tag(h, at(t, "kor", INC), (30, 250), "인천")
def o_adv(h, t): lines(h, t, AD, "9월 16일 오전 9시", "총반격", CREAM[2])
def o_mem(h, t): lines(h, t, ME, "칠곡 왜관 언덕에서", "그날을 새기다", CREAM[2]); px.tag(h, (18, 486), "조형물 모습은 개략")
def o_end(h, t): lines(h, t, EN, "그 55일을 지킨 이들을", "기억합니다", CREAM[2])
def zoom(z0, z1, a, b, cx=180, cy=330, dx=0): return lambda t: (cx + dx * (seg(t, a, b) - .5), cy, z0 + (z1 - z0) * in_out(seg(t, a, b)))
def c_m1(t): x, y = view("kor").px(128.7, 35.8); u = in_out(seg(t, M1 + 1.0, M2)); return 180 + (x - 180) * u * .8, 330 + (y - 330) * u * .5, 1.0 + .6 * u
ep.scenes = [(0, s_dawn, zoom(1.0, 1.07, 0, FL, 180, 360, 8), o_dawn), (FL, s_flee, zoom(1.0, 1.05, FL, M1, 180, 380), o_flee), (M1, s_m1, c_m1, o_m1), (M2, s_m2, zoom(1.0, 1.08, M2, IR, 180, 350), o_m2), (IR, s_iron, zoom(1.0, 1.06, IR, HO, 200, 350), o_iron), (HO, s_hold, zoom(1.0, 1.07, HO, SH, 180, 400), o_hold),
             (SH, s_share, zoom(1.04, 1.0, SH, M3, 180, 380), o_share), (M3, s_m3, zoom(1.0, 1.10, M3, AD, 150, 320), o_m3), (AD, s_adv, zoom(1.0, 1.06, AD, ME, 180, 360), o_adv), (ME, s_mem, zoom(1.0, 1.06, ME, EN, 200, 330), o_mem), (EN, s_end, zoom(1.34, 1.20, EN, T, 180, 390, 8), o_end)]
ep.blend = .4; frame = ep.frame
SFX = [(q, "whoosh_soft") for q in (0.0, FL, M1, IR, HO, SH, M3, AD, ME, EN)]
if __name__ == "__main__":
    if "--warm" in sys.argv: G.warm([(D, n, i, KW(n, i)) for n in N for i in (range(N[n]) if N[n] else (None,))])
    else: ep.run(SFX, "requiem")
