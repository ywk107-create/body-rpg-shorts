"""MD123 1999.6.15 제1연평해전 (화풍 v3, 35초, 그날의 기록 = 차분한 추모 톤) → out/MD123/MD123.mp4 + contact.png
사용: python mil/px_md123.py [--still 초…|--preview 초…]   (3D: mil/assets_px_wship.py → out/MD123/px3, 지도: assets_px_map.py inc → out/MD119/px3)
흐름: 흐린 새벽 바다의 고속정 → 실제 해안선 지도(연평도, 9일째) → 고속정·초계함 → 밀어내기 → 먼저 쏜 상대 → 대응 사격 → 14분 뒤 연기 걷히는 바다·결과 → 빈 바다의 부표 → 동트는 갑판의 수병들.
배치·항로·실제 북방한계선 좌표는 그리지 않는다. 폭발 과장 없음, 글자는 고정층(크림·회색)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import px; px.SAFE = True
import assets_px_map as MP
from px_kitb import *
D, T, HITT, FIRE = "out/MD123/px3", 35.0, 12.4, 14.7; ep = K3.Ep("MD123", T, D, 20); A = ep.anc; M = lru_cache(None)(lambda n: MP.View("out/MD119/px3", n)); YP = (125.70, 37.665)
# 흐린 새벽: 노을 주황을 회색·옅은 살구로 낮춘다
DAWN = {K[2]: (62, 70, 80), K[3]: (92, 98, 106), K[4]: (150, 146, 142), K[5]: (214, 200, 174), E[1]: (62, 66, 74), GOLD[1]: (186, 176, 156), L.RED: (142, 66, 54)}
def dawn(im, k=None):
    a = np.array(im); o = a.copy()
    for c, n in DAWN.items(): o[(a[..., :3] == c).all(-1), :3] = n
    return Image.fromarray(o)
WARM = {**DAWN, K[4]: (182, 142, 108), K[5]: (232, 206, 160), K[3]: (112, 96, 96)}
def fog(im, hz, t, k=.8, c=(150, 146, 142)):
    """수평선에 걸린 옅은 안개 띠"""
    q = np.exp(-((YS - hz) / 26) ** 2) * k + (L.flow(t * 7, 60, 12, 23, 3) - .5) * .5 * np.exp(-((YS - hz) / 40) ** 2); return put(im, c, q > BT * .9 + .18)
def base(n, t, dy=0, seed=9, sw=1.1, dx=0.0, sun=330, mist=.62):
    hz = A(n)["hz"][1] + 1; q, sh = split(ep, n); im = L.cloud_row(L.sky(hz, seed, drift=t * 6, sun=(sun, None)), hz - 40, t * 6, 41, 34, 10, 20, (K[1], K[2], K[3], K[4]), 34, 720, 60, -.06); im = L.ocean(im, hz, t, dx=dx, sun=sun, swell=sw, shade=np.roll(sh, dy, 0)); return fog(im, hz, t, mist), q, hz
def wake(im, n, t, k=1.0, dy=0, bow=True):
    """뱃전을 따라 이는 물거품"""
    e = A(n); b, s = e["bow"], e["st"]; P = hem((s[0], s[1] + dy), (b[0], b[1] + dy), t, 4.6 * k, 5 * k); im = L.foam(im, P, t * 2, 6); im = L.foam(im, [(s[0] - q * 11 * (1 if b[0] > s[0] else -1), s[1] + dy + 2 + q * .8, (8 - q * .4) * k) for q in range(14)], t * 2, 8, dens=.8)
    return L.spray(im, b[0] - 5, b[1] + dy + 2, 13 * k, 26 * k, (t * .9) % 1 * 2, t, 6, -.5) if bow else im
def s_pk(t):
    b = int(round(2 * math.sin(t * 1.6))); im, q, hz = base("pk", t, b, dx=t * 9); im = gulls(im, t, 4, 232); im = wake(im, "pk", t, 1, b, False); im.paste(q, (0, b), q); return dawn(wake(im, "pk", t, 1, b))
def s_map(t): v = M("inc"); im = v.frame(t, .5); return dawn(pin(im, v, YP, t, CREAM[2], 22))
def s_duo(t): b = int(round(1.6 * math.sin(t * 1.5))); im, q, hz = base("duo", t, b, 12, dx=t * 9); im.paste(q, (0, b), q); return dawn(wake(im, "duo", t, 1, b))
def s_push(t):
    """배로 밀어내기: 다가가 닿고, 상대 뒷부분이 밀려난다"""
    u = in_out(seg(t, 11.0, HITT)); g = out_cubic(seg(t, HITT, 14.2)); im, q, hz = base("pa", t, 0, 12, 1.0, t * 6); e = A("pa"); h = A("pb"); pb, _ = split(ep, "pb"); ox, oy = int(16 * g), int(-9 * g); ax, ay = int(-52 * (1 - u) + 12 * g), int(24 * (1 - u) - 7 * g); rk = int(round(1.5 * math.sin(t * 1.8)))
    def fm(im, a, b, dx, dy, k):
        return L.foam(im, hem((a[0] + dx, a[1] + dy), (b[0] + dx, b[1] + dy), t, 5 * k, 2, y=4), t * 2, 7)
    im = fm(im, h["st"], (W + 40, h["st"][1] + 8), ox, oy, 1.2); im.paste(pb, (ox, oy + rk), pb); im = fm(im, e["st"], e["bow"], ax, ay, 1.2); im.paste(q, (ax, ay - rk), q)
    a = t - HITT
    if a > -.1: im = L.foam(im, [(e["bow"][0] + ax - 6 + i * 8, e["bow"][1] + ay + 12 + abs(i) * 1.4, 8 * (1 - .4 * seg(a, .6, 2))) for i in range(-3, 6)], t * 3, 5)
    if 0 <= a < 1.4: im = L.spray(im, e["bow"][0] + ax, e["bow"][1] + ay + 10, 20, 40, a / .7, t, 6, .3)
    return dawn(im)
def flashes(im, x, y, t, ts, dirx=1, r=13):
    for q in ts:
        a = t - q
        if 0 <= a < .12: im = L.fire(im, [(x + dirx * 7, y, r, 6, 0)], 3, 7, t=t); im = L.light_splash(im, YS > 0, x, y, 28, K[4], K[5], .5)
        if 0 <= a < 1.6: im = L.smoke(im, [(x + dirx * (8 + i * 6) + a * 9, y - 3 - a * 10 - i * 2, (5 + i * 1.2) * (.5 + a * .8)) for i in range(4)], 3, (K[1], K[2], S[1], CREAM[1]), .85 * (1 - a / 1.6), 8, t=t)
    return im
def s_en(t):
    b = int(round(1.8 * math.sin(t * 1.5))); im, q, hz = base("en", t, b, 7, dx=-t * 6); e = A("en"); im = wake(im, "en", t, .8, b, False); im.paste(q, (0, b), q); x, y = e["muz"]; d_ = 1 if x > e["mid"][0] else -1; im = flashes(im, x, y + b, t, (FIRE, FIRE + .5, FIRE + 1.0), d_, 11)
    for i, q0 in enumerate((FIRE + .3, FIRE + .8, FIRE + 1.4)): im = L.spray(im, (210, 120, 262)[i], (430, 452, 440)[i], 9, 40, (t - q0) * 1.5, t, 6 + i)
    return dawn(im)
SH = [17.3 + i * .55 for i in range(5)]
def s_gun(t):
    b = int(round(2 * math.sin(t * 1.6))); k = max([1 - (t - q) / .25 for q in SH if 0 <= t - q < .25], default=0); im, q, hz = base("gun", t, b, 15, dx=t * 9); im.paste(q, (int(-2 * k), b), q); x, y = A("gun")["muz"]; im = L.foam(im, hem((0, 452 + b), (360, 468 + b), t, 7, 0), t * 2, 6); im = flashes(im, x - 2 * k, y + b, t, SH, 1, 15); d = ImageDraw.Draw(im)
    for i, q0 in enumerate(SH):                                                                          # 떨어지는 탄피
        a = t - q0
        if 0 < a < .8: X, Y = x - 74 - 40 * a, y + 6 + b - 34 * a + 170 * a * a; d.rectangle([X - 2, Y - 1, X + 2, Y + 1], fill=K[4], outline=INK)
    return dawn(im)
def s_after(t):
    """14분 뒤: 연기가 걷히며 다시 드러나는 바다"""
    b = int(round(1.4 * math.sin(t * 1.3))); im, q, hz = base("duo", t, b, 12, .85, t * 3, mist=.8); im = L.smoke(im, [(296 + i * 9 + (t - 20) * 5, hz - 6 - i * 15, 8 + i * 3.4) for i in range(8)], 8, (K[1], K[2], K[3], S[1]), .8 - .4 * seg(t, 23, 26), 13, t=t); im.paste(q, (0, b), q); im = wake(im, "duo", t, .6, b, False); u = 1 - seg(t, 20, 25)
    im = L.smoke(im, [((i * 71 + t * 14) % 480 - 60, 330 + (i * 37) % 80, 30 + (i * 13) % 20) for i in range(8)], 5, (K[2], S[1], S[1], CREAM[1]), .55 * u, 20, t=t) if u > 0 else im; return dawn(im)
def s_home(t): b = int(round(1.6 * math.sin(t * 1.4))); im, q, hz = base("pk", t, b, 9, .9, t * 6); im = gulls(im, t, 5, 226); im = wake(im, "pk", t, .7, b, False); im.paste(q, (0, b), q); return warm(im)
def warm(im):
    a = np.array(im); o = a.copy()
    for c, n in WARM.items(): o[(a[..., :3] == c).all(-1), :3] = n
    return Image.fromarray(o)
def s_buoy(t):
    n = "buoy"; hz = A(n)["hz"][1] + 1; q, sh = split(ep, n); r = 4 * math.sin(t * 1.2); b = int(round(4 * math.sin(t * 1.2 + 1))); im, _, _ = base(n, t, b, 14, 1.0, t * 2); w = q.rotate(r, Image.NEAREST, center=(180, 430)); im.paste(w, (0, b), w); im = L.foam(im, [(166 + i * 6, 462 + b - (i / 11) ** 2 * 9, 5 + 1.5 * math.sin(i * 2.1 + t * 3)) for i in range(-11, 12)], t, 6); x, y = A(n)["lamp"]
    if t % 2 < .9: im = L.light_splash(im, YS < hz + 200, x, y + b, 26)
    return dawn(im)
def s_watch(t):
    hz = A("watch")["hz"][1] + 1; q, sh = split(ep, "watch"); u = seg(t, 32, T); im = L.sky(hz, 9, drift=t * 6, sun=(262, hz + 6 - 26 * u)); d = ImageDraw.Draw(im); sy = hz + 8 - 26 * u; d.ellipse([246, sy - 15, 276, sy + 15], fill=CREAM[2], outline=K[5]); im = L.cloud_row(im, hz - 30, t * 6, 41, 24, 8, 15, (K[1], K[2], K[3], K[4]), 30, 720, 40, .0); im = L.ocean(im, hz, t, sun=262); im = fog(im, hz, t, .35, K[4]); im = gulls(im, t, 5, 228); im.paste(q, (0, 0), q); return warm(im)

def zoom(z0, z1, a, b, cx=180, cy=330): return lambda t: (cx, cy, z0 + (z1 - z0) * in_out(seg(t, a, b)))
def c_map(t): u = in_out(seg(t, 5.2, 8)); x, y = M("inc").px(*YP); return 180 + (x - 180) * .5, 330 + (y - 330) * .4, 1.12 + .30 * u
def memo(h, t, t0, small, large, c=CREAM[2], sc=2): return lines(h, t, t0, small, large, c, sc=sc)
def o_hook(h, t):
    if t < 2.6: title(h, 180, 112, "첫 번째 연평해전", CREAM[1], 1); r = title(h, 164, 142, str(int(round(14 * out_cubic(seg(t, .1, 1.2))))), CREAM[2], 4, w=3); title(h, r[2] + 28, r[3] - 36, "분", CREAM[1], 1)
    else: memo(h, t, 2.7, "1999년 6월 15일", "서해 연평도")
def o_map(h, t): n = min(9, 1 + int((t - 5.5) / .2)) if t > 5.5 else 1; title(h, 180, 112, "북한 경비정이 선을 넘어온 지", CREAM[1], 1); r = title(h, 160, 142, str(n), CREAM[2], 3, w=3); title(h, r[2] + 32, r[3] - 28, "일째", CREAM[1], 1); K3.tag(h, ep.at(t, *M("inc").px(*YP, .2)), (40, 440), "연평도(위치 표시)")
def o_duo(h, t): memo(h, t, 8.1, "우리 해군", "막아서다"); e = A("duo"); x, y = ep.at(t, *e["mid"]); K3.tag(h, (x, y - 26), (40, 446), "고속정"); x, y = ep.at(t, *e["cv"]); K3.tag(h, (min(x, 250), y - 34), (196, 446), "초계함") if t > 9 else 0
def o_push(h, t): memo(h, t, 11.1, "배로 막는 방식", "밀어내기"); e = A("pb"); K3.tag(h, ep.at(t, e["hit"][0] + 8, e["hit"][1]), (180, 446), "선체 뒷부분") if t > HITT + .1 else 0
def o_en(h, t): memo(h, t, 14.1, "오전, 북한 경비정이 먼저", "9시 28분", CREAM[2])
def o_gun(h, t): memo(h, t, 17.1, "우리 함정", "대응 사격")
def o_after(h, t):
    if t < 23: title(h, 180, 112, "14분 만에 멎은 교전", CREAM[1], 1); title(h, 180, 142, f"9시 {28 + int(round(14 * seg(t, 20, 21.2)))}분", CREAM[2], 2)
    else:
        title(h, 180, 112, "교전 결과(합참 발표)", CREAM[1], 1); title(h, 180, 142, "북 어뢰정 1척 침몰", CREAM[2], 1); title(h, 180, 172, "경비정 5척 대파", CREAM[2], 1) if t > 24.2 else 0
def o_home(h, t): memo(h, t, 26.1, "우리 장병 7명 부상", "전사자 없음")
def o_buoy(h, t): memo(h, t, 29.3, "3년 뒤, 같은 바다에서", "두 번째 해전", CREAM[1])
def o_watch(h, t): memo(h, t, 32.2, "그날 서해를 지킨 장병들", "기억합니다")
ep.scenes = [(0, s_pk, zoom(1.10, 1.02, 0, 5.2), o_hook), (5.2, s_map, c_map, o_map), (8.0, s_duo, zoom(1.0, 1.10, 8, 11), o_duo), (11.0, s_push, zoom(1.02, 1.16, 11, 14), o_push), (14.0, s_en, zoom(1.14, 1.04, 14, 17), o_en), (17.0, s_gun, zoom(1.0, 1.08, 17, 20), o_gun),
             (20.0, s_after, zoom(1.12, 1.02, 20, 26), o_after), (26.0, s_home, zoom(1.02, 1.10, 26, 29), o_home), (29.0, s_buoy, zoom(1.10, 1.02, 29, 32), o_buoy), (32.0, s_watch, zoom(1.0, 1.06, 32, T), o_watch)]
ep.blend = .3; ep.shakes = [(HITT, 2)]; CAPS = ep.caps; _f = ep.frame
def frame(t): return _f(t)
ep.frame = frame
SFX = [(0.0, "whoosh_soft")] + [(0.2 + i * 0.07, "tick") for i in range(14)] + [(1.2, "clank"), (2.6, "blip_soft"), (3.2, "blip_soft"), (4.2, "whoosh_rise"), (5.2, "pop_low")] + [(5.6 + i * 0.2, "tick") for i in range(9)] + [(7.4, "blip_soft"), (8.0, "pop_low"), (10.8, "whoosh_soft"),
       (11.0, "pop_low"), (HITT, "hit_crunch"), (14.0, "pop_low"), (FIRE, "boom"), (16.8, "whoosh_soft"), (17.0, "pop_low")] + [(q, "boom") for q in SH[:3]] + [(20.0 + i * 0.085, "tick") for i in range(14)] + [(21.2, "clank"), (22.8, "whoosh_soft"),
       (23.0, "pop_low"), (23.4, "blip_soft"), (24.2, "blip_soft"), (26.0, "blip_soft"), (28.8, "whoosh_soft"), (29.2, "pop_low"), (30.0, "blip_soft"), (32.0, "blip_soft")]
if __name__ == "__main__": ep.run(SFX, "requiem")
