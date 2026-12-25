"""MD102 1950 장진호 전투 (화풍 v3, 35초, 그날의 기록 = 차분한 추모 톤) → out/MD102/MD102.mp4 + contact.png
사용: python mil/px_md102.py [--still 초…|--preview 초…]   (3D: mil/assets_px_jangjin.py + assets_px_map.py jj → out/MD102/px3)
흐름: 눈보라 치는 산길의 긴 행렬(영하 30도) → 고원 능선의 병사들 → 실제 해안선 지도(포위 → 유담리·하갈우리·고토리 → 바다까지) → 끊긴 고갯길 다리 → 수송기가 내린 조립교 조각 → 공병이 잇다 → 차량이 건너다 → 지도(함흥 지역) → 흥남 앞바다 → 다시 눈보라 속 행렬.
지형·길·포위 표시는 개략. 흥남 장면에 배는 그리지 않는다(MD30과 겹침 방지). 글자는 고정층."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import px; px.SAFE = True
import assets_px_map as MP
from px_kitb import *
D, T, LAND = "out/MD102/px3", 35.0, 18.0; ep = K3.Ep("MD102", T, D, 20); A = ep.anc; M = lru_cache(None)(lambda n: MP.View(D, n)); FOG = (150, 146, 142); FOE = (186, 76, 60)
YD, HG, KT, PS, HH, HN = (127.10, 40.48), (127.25, 40.385), (127.30, 40.285), (127.31, 40.20), (127.535, 39.92), (127.62, 39.83)
RT = [YD, (127.17, 40.43), HG, (127.27, 40.33), KT, PS, (127.33, 40.10), (127.42, 40.00), HH, HN]
def blow(im, t, k=1.0, y=330):
    """옆으로 몰아치는 눈보라: 흰 띠 + 빠른 눈"""
    n = L.flow(t * 190, 90, 13, 41, 3); v = (n - .5) * 2.4 + .10 * k; g = np.clip(1 - np.abs(YS - y) / 330, .25, 1); im = put(im, (150, 162, 176), v * g * k > .34 + BT * .36); im = put(im, (206, 212, 214), v * g * k > .66 + BT * .34); return snow(im, t, int(170 * k), -190, big=1)
WALK = 8.0
def s_march(t): n = f"march{int(t * WALK) % 8:03d}"; im = tone(outdoor(ep, n, t, 9, water=False)); return blow(im, t, 1.0, 300)
def s_look(t): im = tone(outdoor(ep, "look", t, 12, water=False)); im = L.dust(im, t, 60, 8, 380, 620, -70, ((200, 206, 210), CREAM[2], (140, 152, 168))); return blow(im, t, .72, 260)
def snowmap(im):
    """겨울 고원 지도: 풀빛을 눈빛으로"""
    from scipy.ndimage import gaussian_filter as gf
    a = np.array(im); o = a.copy(); q = a.astype(np.float32); lum = q.sum(-1); sea = gf(((q[..., 2] > q[..., 0] + 26) & (lum < 330)).astype(np.float32), 2.5) > .5; v = lum * .42 + gf(lum, 2.4) * .58 + (BT - .5) * 40
    for hi, c in ((9999, (222, 224, 218)), (390, (186, 196, 204)), (310, (146, 160, 176)), (235, (110, 124, 146)), (165, (80, 92, 114))): o[~sea & (v < hi)] = c
    return Image.fromarray(o)
def route(im, v, u0, u1, c=CREAM[2], w=4):
    p = [v.px(*q, .2) for q in RT]; r = []
    for a, b in zip(p, p[1:]): r += [(a[0] + (b[0] - a[0]) * k / 12, a[1] + (b[1] - a[1]) * k / 12) for k in range(12)]
    r.append(p[-1]); i, j = int(u0 * (len(r) - 1)), int(u1 * (len(r) - 1)); d = ImageDraw.Draw(im)
    if j > i + 1: d.line([(x, y + 2) for x, y in r[i:j + 1]], fill=INK, width=w + 4, joint="curve"); d.line(r[i:j + 1], fill=c, width=w, joint="curve"); x, y = r[j]; d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=GOLD[1], outline=INK)
    return im
STOP = [(HG, .235), (KT, .46), (HH, .90), (HN, 1.0)]
def s_map(t):
    v = M("jj"); im = snowmap(v.frame(t, .35)); u = seg(t, 5.5, 7.4)
    for i in range(7):                                                                                    # 포위: 고원 둘레에서 조여 오는 화살표
        an = math.radians(200 + i * 33); c = np.array(v.px(127.20, 40.42, .2)); a = c + np.array([math.cos(an) * 128, math.sin(an) * 96]); b = c + np.array([math.cos(an) * 62, math.sin(an) * 46]); k = out_cubic(seg(t, 5.5 + i * .12, 6.7 + i * .12)); im = arrow(im, [a, a + (b - a) * (.92 + .08 * math.sin(t * 3 + i))], k, FOE, 7, head=10)
    q = .235 * in_out(seg(t, 8.0, 8.8)) + .225 * in_out(seg(t, 8.9, 9.8)) + .54 * in_out(seg(t, 10.7, 12.6)); im = route(im, v, 0, q) if t > 8 else im
    for p, at in ((YD, 5.4), (HG, 8.8), (KT, 9.7), (HN, 12.4)): im = pin(im, v, p, t, CREAM[2], 14) if t > at else im
    return snow(im, t, 80, -60)
def s_gap(t): im = tone(outdoor(ep, "gap", t, 14, water=False)); im = mist(im, 560, 90, t, .30, (84, 96, 116), (130, 142, 158), 12); return blow(im, t, .55, 240)
FALL = lru_cache(None)(lambda n, w: mini(ep, n, w))
def s_drop(t):
    """구름 낀 하늘: 수송기가 지나가고 낙하산에 매달린 조각이 흔들리며 내려온다"""
    im = L.sky(470, 8, drift=t * 12, sun=(330, None)); im = L.cloud_row(im, 330, t * 9, 51, 60, 14, 30, (K[1], K[2], K[3], K[4]), 30, 720, 90, -.05); im = L.cloud_row(im, 520, t * 16, 52, 90, 18, 40, (K[0], K[1], K[2], K[3]), 34, 720, 110, -.05); im = tone(im)
    p = FALL("plane", 214); x = -90 + 330 * seg(t, 15.8, 18.6) ** .9; im = stick(im, p, 70 + x, 246 - 18 * seg(t, 15.8, 18.6))
    q = FALL("load", 150); u = seg(t, 16.2, 18.6)
    if u > 0: s = q.rotate(5 * math.sin(t * 2.3), Image.NEAREST, expand=True); k = out_cubic(seg(t, 16.2, 16.8)); s = s if k >= 1 else s.resize((max(6, int(s.width * (.3 + .7 * k))), max(6, int(s.height * (.3 + .7 * k)))), Image.NEAREST); im = stick(im, s, 118 + 18 * math.sin(t * 1.1), 300 + 150 * u)
    r = FALL("load", 64)
    if t > 16.9: im = stick(im, r.rotate(4 * math.sin(t * 2.6 + 1), Image.NEAREST, expand=True), 254 + 8 * math.sin(t * 1.3), 296 + 62 * seg(t, 16.9, 18.6))
    return blow(im, t, .45, 420)
def s_asm(t):
    im = tone(outdoor(ep, "asm", t, 14, water=False)); x, y = A("asm")["t"]
    for q, dx, dy in ((19.0, -64, 6), (19.5, 20, 4), (20.0, 74, -2)):                                      # 망치질 불꽃 대신 작은 눈가루
        a = t - q
        if 0 <= a < .5: im = L.dust(im, t, int(20 * (1 - a * 2)), 7, int(y + dy) - 10, int(y + dy) + 8, 40, (CREAM[2], (200, 206, 210)))
    return blow(im, t, .42, 250)
def s_cross(t): i = int(clamp((t - 21.4) / 2.6) * 29); im = tone(outdoor(ep, f"cross{i:03d}", t, 14, water=False)); return blow(im, t, .38, 250)
def s_map2(t):
    v = M("jj"); im = snowmap(v.frame(t, .35)); im = route(im, v, 0, .46 + .44 * in_out(seg(t, 24.1, 25.5))); im = pin(im, v, HH, t, GOLD[1], 20) if t > 25.4 else im; im = pin(im, v, KT, t, CREAM[2], 12); return snow(im, t, 70, -40)
def s_sea(t): im = tone(outdoor(ep, "sea", t, 9, sun=300, sw=1.1), WARM); im = gulls(im, t, 5, 226); return snow(im, t, 90, -26)
def s_down(t): n = f"down{int(t * WALK) % 8:03d}"; im = tone(outdoor(ep, n, t, 11, water=False, sun=300), WARM); return snow(im, t, 130, -36, big=1)

def zoom(z0, z1, a, b, cx=180, cy=330, dx=0): return lambda t: (cx + dx * (seg(t, a, b) - .5), cy, z0 + (z1 - z0) * in_out(seg(t, a, b)))
def c_map(t):
    u = in_out(seg(t, 10.6, 12.2)); z = in_out(seg(t, 12.4, 13.2)); v = M("jj"); x, y = v.px(127.22, 40.36, .2); xp, yp = v.px(*PS, .2); cx, cy = x + (180 - x) * u, y - 22 + (330 - y + 22) * u; return cx + (xp - cx) * z, cy + (yp - cy) * z, 1.62 - .52 * u + 1.1 * z
def c_map2(t): v = M("jj"); x, y = v.px(*HH, .2); u = in_out(seg(t, 24, 25.6)); return 180 + (x - 180) * .6 * u, 330 - 62 * in_out(seg(t, 24, 24.8)), 1.12 + .22 * u
memo = lambda h, t, t0, a, b, c=CREAM[2]: lines(h, t, t0, a, b, c)
def city(h, t, p, s, at): K3.tag(h, ep.at(t, *M("jj").px(*p, .2)), at, s)
def o_cold(h, t): title(h, 180, 112, "포위된 산길, 영하", CREAM[1], 1); r = title(h, 160, 142, str(int(round(30 * out_cubic(seg(t, .1, 1.8))))), CREAM[2], 4, w=3); title(h, r[2] + 30, r[3] - 36, "도", CREAM[1], 1)
def o_look(h, t): memo(h, t, 2.7, "1950년 11월 27일", "장진호")
def o_map(h, t):
    if t < 8: memo(h, t, 5.5, "미 해병 1사단", "포위되다", K[4])
    elif t < 10.6: memo(h, t, 8.1, "고원에서 이어진 길", "산길 철수")
    else: title(h, 180, 112, "바다까지", CREAM[1], 1); r = title(h, 150, 142, str(int(round(100 * out_cubic(seg(t, 10.7, 12.0))))), CREAM[2], 3, w=3); title(h, r[2] + 46, r[3] - 26, "km 넘게", CREAM[1], 1)
    if t < 12.3: px.tag(h, (18, 218), "개략도")
    if t < 10.6: city(h, t, YD, "유담리", (30, 262)); city(h, t, HG, "하갈우리", (232, 272)) if t > 8.8 else 0; city(h, t, KT, "고토리", (236, 440)) if t > 9.7 else 0
def o_gap(h, t): memo(h, t, 13.3, "그런데 고갯길 다리가", "끊겼다", K[4]); K3.tag(h, ep.at(t, *A("gap")["l"]), (30, 440), "끊긴 다리") if t > 13.8 else 0
def o_drop(h, t): memo(h, t, 15.9, "수송기가 떨어뜨린", "하늘의 다리"); K3.tag(h, (128, 392 + 60 * seg(t, 16.8, 18.6)), (190, 446), "조립교 조각") if t > 17.0 else 0
def o_asm(h, t): memo(h, t, 18.7, "공병이 이어 놓자", "길이 열리다")
def o_cross(h, t): memo(h, t, 21.5, "차량과 장비가", "건너 내려오다")
def o_map2(h, t): title(h, 180, 112, "함흥 지역에 도착", CREAM[1], 1); title(h, 180, 142, "12월 11일", CREAM[2], 2); px.tag(h, (18, 218), "개략도"); city(h, t, HH, "함흥", (40, 440)) if t > 25.4 else 0
def o_sea(h, t): memo(h, t, 26.9, "이 시간이 이어진 곳", "흥남 철수")
def o_down(h, t): memo(h, t, 29.7, "얼어붙은 산길을 지켜낸", "2주")
def o_end(h, t): memo(h, t, 32.5, "1950. 11. 27 ~ 12. 11", "장진호 전투")
ep.scenes = [(0, s_march, zoom(1.12, 1.02, 0, 2.6), o_cold), (2.6, s_look, zoom(1.0, 1.08, 2.6, 5.4), o_look), (5.4, s_map, c_map, o_map), (13.2, s_gap, zoom(1.30, 1.05, 13.2, 15.8), o_gap), (15.8, s_drop, zoom(1.0, 1.05, 15.8, 18.6), o_drop), (18.6, s_asm, zoom(1.14, 1.04, 18.6, 21.4), o_asm),
             (21.4, s_cross, zoom(1.02, 1.08, 21.4, 24), o_cross), (24.0, s_map2, c_map2, o_map2), (26.8, s_sea, zoom(1.0, 1.08, 26.8, 29.6), o_sea), (29.6, s_down, zoom(1.08, 1.0, 29.6, 32.4), o_down), (32.4, s_march, zoom(1.02, 1.12, 32.4, T), o_end)]
ep.blend = .3; CAPS = ep.caps; _f = ep.frame
def frame(t): return _f(t)
ep.frame = frame
SFX = [(0.0, "whoosh_soft")] + [(0.1 + i * 0.055, "tick") for i in range(30)] + [(1.8, "clank"), (2.6, "blip_soft"), (5.4, "pop_low"), (5.6, "whoosh_soft"), (8.0, "blip_soft"), (8.8, "blip_soft"), (9.6, "blip_soft"), (10.6, "blip_soft"), (11.4, "whoosh_soft"),
       (13.2, "pop_low"), (13.6, "blip_soft"), (15.4, "whoosh_rise"), (16.2, "whoosh_soft"), (16.9, "whoosh_soft"), (18.6, "clank"), (19.0, "clank"), (19.5, "clank"), (20.0, "clank"), (21.4, "pop_low"), (22.4, "whoosh_soft"), (24.0, "pop_low")] + \
      [(25.6, "blip_soft"), (26.8, "blip_soft"), (27.0, "whoosh_soft"), (29.6, "pop_low"), (31.4, "whoosh_soft"), (32.4, "blip_soft")]
if __name__ == "__main__": ep.run(SFX, "requiem")
