"""MD122 1950 춘천·홍천 전투 (화풍 v3, 35초, 그날의 기록 = 차분한 추모 톤) → out/MD122/MD122.mp4 + contact.png
사용: python mil/px_md122.py [--still 초…|--preview 초…]   (3D: mil/assets_px_1950.py + assets_px_map.py chn → out/MD122/px3)
흐름: 새벽안개 낀 소양강과 다리 → 언덕의 병사들 → 실제 해안선 지도(첫날 목표 → 수원 방향 계획) → 강 남쪽 곡사포 → 물기둥 이는 강 → 물러나는 행렬 → 홍천 고갯길 → 날짜가 흐르는 분지 → 지도(어긋난 계획·한강 남쪽) → 강가 추모돌 → 처음 강으로.
지형·화살표는 개략. 실제 포진지·부대 배치는 그리지 않는다. 글자는 고정층."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import px; px.SAFE = True
import assets_px_map as MP
from px_kitb import *
D, T = "out/MD122/px3", 35.0; ep = K3.Ep("MD122", T, D, 20); A = ep.anc; M = lru_cache(None)(lambda n: MP.View(D, n)); FOG = (150, 146, 142)
CH, HC, GP, SW, SE = (127.73, 37.88), (127.89, 37.69), (127.51, 37.83), (127.03, 37.27), (126.98, 37.57)
HAN = [(127.70, 38.10), (127.69, 37.95), (127.66, 37.86), (127.52, 37.79), (127.42, 37.73), (127.33, 37.62), (127.31, 37.54), (127.18, 37.55), (127.08, 37.52), (126.97, 37.515), (126.88, 37.56), (126.78, 37.62), (126.68, 37.72), (126.56, 37.77)]; SOY = [(128.02, 37.97), (127.86, 37.96), (127.75, 37.92), (127.69, 37.90)]
P1 = [(127.72, 38.09), CH, (127.80, 37.79), HC]; P2 = [(127.70, 37.92), (127.60, 37.85), GP]; P3 = [HC, (127.66, 37.52), (127.34, 37.34), SW]; FOE = (186, 76, 60)
def s_riv(t): im = outdoor(ep, "riv", t); y = A("riv")["br"][1]; im = mist(im, y + 22, 26, t, .82, FOG); im = mist(im, y - 58, 24, t + 9, .60, (112, 118, 124), (150, 146, 142), 5, 31, 90, 9); return tone(gulls(im, t, 4, 190))
def s_ridge(t): im = outdoor(ep, "ridge", t, 11); im = mist(im, 332, 26, t, .74, FOG, keep=front(ep, "ridge")); return tone(L.dust(im, t, 16, 4, 380, 620, -10, ((88, 104, 62), (132, 130, 72))))
def mapbase(t): v = M("chn"); im = v.frame(t, .45); im = river(im, v, HAN); im = river(im, v, SOY, w=2); d = ImageDraw.Draw(im); px.dotted(d, [v.px(126.75 + i * .05, 38.0) for i in range(30)], 1, CREAM[1], 6, 5); return im, v
def path(v, P): return [v.px(*p, .15) for p in P]
def s_map(t):
    im, v = mapbase(t); im = pin(im, v, CH, t, CREAM[2], 18)
    im = arrow(im, path(v, P1), out_cubic(seg(t, 5.7, 7.2)), FOE); im = arrow(im, path(v, P2), out_cubic(seg(t, 6.4, 7.4)), FOE)
    if t > 8.3: im = arrow(im, path(v, P3), in_out(seg(t, 8.4, 10.0)), FOE, 6, True, t); im = pin(im, v, SW, t, CREAM[1], 14)
    return tone(im)
def s_map2(t):
    im, v = mapbase(t); u = seg(t, 26.2, 28.4); g = tuple(int(FOE[i] + ((112, 110, 108)[i] - FOE[i]) * u) for i in range(3)); im = arrow(im, path(v, P1), 1, g); im = arrow(im, path(v, P2), 1 - .35 * u, g); 1 - u > .05 and arrow(im, path(v, P3), 1 - in_out(u), g, 6, True, t)
    if t > 29:                                                                                          # 한강 남쪽을 따라 밝아지는 선
        k = out_cubic(seg(t, 29.2, 31)); q = [(a, b - .045) for a, b in HAN[6:]]; p = [v.px(a, b, .15) for a, b in q]; n = max(2, int(len(p) * k + .5)); d = ImageDraw.Draw(im); d.line(p[:n], fill=INK, width=8, joint="curve"); d.line(p[:n], fill=GOLD[1], width=5, joint="curve"); d.line(p[:n], fill=CREAM[2], width=2 if int(t * 3) % 2 else 1, joint="curve"); im = pin(im, v, SE, t, CREAM[2], 14)
    return tone(im, {})
SHOT = (11.35, 12.25, 13.15)
def s_art(t):
    a = min([t - q for q in SHOT if t >= q], default=9); n = "art1" if .02 < a < .22 else "art"; im = outdoor(ep, n, t, 14, water=False); x, y = A("art")["muz"]
    if a < .10: im = L.fire(im, [(x + 5, y - 3, 13, 8, 0)], 3, 7, t=t); im = L.light_splash(im, YS > 260, x, y + 20, 60, K[4], K[5], .4)
    for q in SHOT:
        b = t - q
        if 0 <= b < 2.2: im = L.smoke(im, [(x + 6 + i * 8 * min(1, b * 3) + b * 12, y - 4 - i * 5 * min(1, b * 3) - b * 9, (6 + i * 1.6) * (.6 + b * .8)) for i in range(5)], 3, (K[1], K[2], S[1], CREAM[1]), .9 * (1 - b / 2.2), 8, t=t)
        if 0 <= b < .7: im = L.dust(im, t, int(26 * (1 - b)), 7, 400, 470, -30, ((120, 104, 78), (170, 150, 112)))
    return tone(L.dust(im, t, 14, 4, 380, 620, -10, ((88, 104, 62), (132, 130, 72))))
HIT = ((14.35, "w1", 26, 66), (15.0, "w0", 34, 88), (15.7, "w2", 24, 60), (16.3, "w1", 28, 70))
def s_bank(t):
    im = outdoor(ep, "bank", t, 12, sw=1.0); e = A("bank")
    for i, (q, n, w, h) in enumerate(HIT):
        b = t - q; x, y = e[n]; x += i * 9 - 12
        if 0 <= b < 1.5: im = L.spray(im, x, y, w, h, b / .75, t, 6 + i); im = L.foam(im, [(x + j * (4 + b * 9), y + abs(j) * .4, (7 - abs(j)) * (1 - b / 1.6) + 1) for j in range(-5, 6)], t * 2, 6)
        elif b < 4 and b >= 1.5: im = L.foam(im, [(x + j * 15, y + 2, 2.5) for j in range(-4, 5)], t, 6, dens=.6)
    im = mist(im, 246, 26, t, .32, (112, 118, 124), FOG, 8); return tone(im)
def s_col(t): n = f"col{int(t * 8) % 8:03d}"; im = outdoor(ep, n, t, 15, water=False); im = L.dust(im, t, 34, 6, 330, 520, -14, ((120, 104, 78), (170, 150, 112), (92, 88, 80))); return tone(im, WARM)
def s_pas(t): im = outdoor(ep, "pas", t, 16, water=False); im = mist(im, 286, 30, t, .30, (112, 118, 124), FOG, 7); return tone(L.dust(im, t, 22, 4, 330, 600, -12, ((120, 104, 78), (132, 130, 72))))
def s_val(t):
    """분지 위로 낮과 밤이 흐른다"""
    q = (t - 23) / 2.0 * 3; u = clamp(.5 - .95 * math.cos(2 * math.pi * (q + .0))) if q < 3 else 1.0; u = seg(t, 24.7, 25.3) if t > 24.7 else u; x = 60 + (q % 1) * 260
    a = tone(outdoor(ep, "val", t * 2.5, 17), WARM); b = outdoor(ep, "val", t * 2.5, 17, night=True); im = daynight(a, b, u); im = mist(im, 330, 60, t * 2, .16, FOG if u < .5 else K[2], (196, 192, 182) if u < .5 else S[1], 14); return im
def s_mem(t): im = outdoor(ep, "mem", t, 9, sun=300); im = mist(im, 322, 20, t, .70, (182, 142, 108), (232, 206, 160), keep=front(ep, "mem", ("wall", "rock"))); im = gulls(im, t, 4, 200); return tone(L.dust(im, t, 18, 4, 330, 600, -10, (CREAM[1], (232, 206, 160))), WARM)

def zoom(z0, z1, a, b, cx=180, cy=330, dx=0): return lambda t: (cx + dx * (seg(t, a, b) - .5), cy, z0 + (z1 - z0) * in_out(seg(t, a, b)))
def c_map(t): u = in_out(seg(t, 8.2, 9.6)); return 214 - 34 * u, 300 + 34 * u, 1.36 - .28 * u
def c_map2(t): u = in_out(seg(t, 28.8, 30)); return 190 - 40 * u, 330, 1.10 + .24 * u
memo = lambda h, t, t0, a, b, c=CREAM[2]: lines(h, t, t0, a, b, c)
def o_riv(h, t): title(h, 180, 112, "첫날 점령될 계획이던 도시", CREAM[1], 1); r = title(h, 160, 142, str(max(1, int(round(6 * out_cubic(seg(t, .3, 1.5)))))), CREAM[2], 4, w=3); title(h, r[2] + 30, r[3] - 36, "일", CREAM[1], 1)
def o_ridge(h, t): memo(h, t, 2.7, "1950년 6월 25일 새벽", "국군 제6사단")
def city(h, t, v, p, s, at, st=None): K3.tag(h, ep.at(t, *v.px(*p, .15)), at, s)
def o_map(h, t):
    v = M("chn")
    if t < 8.2: memo(h, t, 5.5, "북한군 계획", "첫날 목표", K[4]); city(h, t, v, HC, "홍천", (226, 440)); city(h, t, v, GP, "가평", (30, 420)); city(h, t, v, CH, "춘천", (226, 226))
    else: memo(h, t, 8.3, "이어 수원까지", "퇴로 차단", K[4]); city(h, t, v, SW, "수원", (40, 446)) if t > 9.6 else 0; city(h, t, v, HC, "홍천", (232, 420)) if t > 9.6 else 0
    px.tag(h, (18, 218), "개략도")
def o_art(h, t): memo(h, t, 11.1, "소양강 앞, 국군 포병", "정확한 사격")
def o_bank(h, t): memo(h, t, 14.1, "그날 북한군은", "강을 못 넘다")
def o_col(h, t): memo(h, t, 17.1, "명령에 따라 춘천에서 물러남", "6월 27일")
def o_pas(h, t): memo(h, t, 20.1, "물러나면서도 다시", "홍천을 막다")
def o_val(h, t):
    n = 27 + min(3, int((t - 23) / 2.0 * 3 + .5)); title(h, 180, 112, "홍천을 내준 저녁" if t > 25 else "홍천 길목에서 버틴 날", CREAM[1], 1); title(h, 180, 142, f"6월 {n}일", GOLD[1] if t > 25 else CREAM[2], 2)
def o_map2(h, t):
    v = M("chn"); px.tag(h, (18, 218), "개략도")
    if t < 29: memo(h, t, 26.1, "북한군의 포위 계획", "어긋났다")
    else: memo(h, t, 29.1, "한강 남쪽 방어선", "벌어 준 시간"); city(h, t, v, SE, "서울", (30, 250)) if t > 30 else 0
def o_mem(h, t): title(h, 180, 112, "북한군 계획은 첫날", CREAM[1], 1) if t < 33.4 else title(h, 180, 112, "그 6일을 지킨 모든 이를", CREAM[1], 1); title(h, 180, 142, "실제로는 6일" if t < 33.4 else "기억합니다", CREAM[2], 2)
ep.scenes = [(0, s_riv, zoom(1.14, 1.04, 0, 2.6, dx=10), o_riv), (2.6, s_ridge, zoom(1.0, 1.08, 2.6, 5.4), o_ridge), (5.4, s_map, c_map, o_map), (11.0, s_art, zoom(1.0, 1.08, 11, 14), o_art), (14.0, s_bank, zoom(1.12, 1.03, 14, 17, dx=-10), o_bank), (17.0, s_col, zoom(1.04, 1.10, 17, 20, dx=14), o_col),
             (20.0, s_pas, zoom(1.0, 1.08, 20, 23), o_pas), (23.0, s_val, zoom(1.0, 1.10, 23, 26), o_val), (26.0, s_map2, c_map2, o_map2), (32.0, s_mem, zoom(1.0, 1.06, 32, T), o_mem)]
ep.blend = .3; CAPS = ep.caps; _f = ep.frame
def frame(t): return _f(t)
ep.frame = frame
SFX = [(0.0, "whoosh_soft")] + [(0.4 + k * 0.2, "tick") for k in range(5)] + [(1.4, "blip_soft"), (2.4, "whoosh_soft"), (2.6, "blip_soft"), (3.2, "blip_soft"), (5.4, "blip_soft"), (5.6, "whoosh_soft"), (7.0, "clank"), (8.2, "blip_soft"), (8.4, "whoosh_soft"), (9.8, "blip_soft"), (10.2, "whoosh_rise"), (11.0, "blip_soft")] + \
      [(q, "boom") for q in SHOT] + [(14.0, "blip_soft")] + [(q[0], "whoosh_soft") for q in HIT] + [(17.0, "blip_soft"), (17.6, "blip_soft"), (17.8, "whoosh_soft"), (20.0, "clank"), (20.6, "blip_soft"), (22.8, "whoosh_soft"), (23.0, "blip_soft")] + [(23.2 + k * 0.36, "tick") for k in range(6)] + \
      [(25.0, "clank"), (25.8, "whoosh_soft"), (26.0, "blip_soft"), (27.6, "blip_soft"), (29.0, "blip_soft"), (29.2, "whoosh_soft"), (30.6, "blip_soft"), (31.8, "whoosh_soft"), (32.0, "blip_soft"), (33.4, "blip_soft")]
if __name__ == "__main__": ep.run(SFX, "heal3")
