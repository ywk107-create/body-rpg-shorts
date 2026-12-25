"""MD91 전차 포 안정장치 (원리 과학, 픽셀 v3 재제작, 37초) → out/MD91/MD91.mp4 + contact.png
사용: python mil/px_md91.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_field.py → out/px3_md91)
흐름: 아침 들판을 덜컹이며 달리는 전차, 포구만 고요 → 포가 붙어 있으면 포구가 춤춤(파형) → 안정장치로 수평 → 닭(머리 제자리) → 자이로 원판
→ 차내 단면: 차체가 들리면 포를 내리고, 내려가면 올림 → 위에서 본 포탑 반대 회전 → 1941년 전차, 멈춰 서서 사격 → 달리면서 사격 → 닭 질문(첫 장면으로).
사실은 대본 verified 그대로. 흔들림 과장·개략 그림, 명중률·특정 전차 비교 없음."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
import px_tank_mat as TK, px_ppl as PP
px.SAFE = True; TK.setup()
D = "out/px3_md91"; ep = Ep("MD91", 37.0, D, colors=24); A = ep.anc
DAY = {K[0]: (40, 56, 80), K[1]: (66, 88, 114), K[2]: (116, 128, 144), K[3]: (180, 158, 140), K[4]: (232, 186, 128), K[5]: (252, 226, 172), INK: (16, 18, 24)}   # 맑은 아침
@lru_cache(260)
def lay(n):
    f = f"{D}/{n}_ly.png"; src = f"{D}/{n}_oid.png"
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(src): return Image.open(f).convert("RGBA")
    im = L.toon3(D, n, bands=(.42, .80), hz=None, grime=.06)[0]; q = f"{f}.{os.getpid()}.png"; im.save(q)
    try: os.replace(q, f)
    except PermissionError: os.remove(q)                                                                # 다른 일꾼이 같은 그림을 막 저장한 때
    return im
@lru_cache(60)
def bg(hz, dr=0): h = max(60, min(560, hz)); return L.ridge(L.ridge(L.sky(h, 3, drift=dr), h, 62, 5, (K[1], K[2], K[3])), h, 26, 11, (K[1], K[1], K[2]), 40, 0)
def dusty(im, x, y, t, k=1.0, n=11, dirn=-1):
    """궤도 뒤로 날리는 흙먼지"""
    return L.smoke(im, [(x + dirn * (q * 15 + (t * 60) % 15), y - q * 3.2 - 3 * math.sin(t * 5 + q * 1.7), (6 + q * 2.6) * k) for q in range(n)], 7, (E[1], E[2], K[3], K[4]), .80, 10, t=t * 3)
def view(n, t, dust=34, y0=330, y1=600): im = bg(A(n)["hz"][1], int(t * 14)).copy(); s = lay(n); im.paste(s, (0, 0), s); return L.dust(im, t * 2, dust, 5, y0, y1, -60, (E[2], K[4], CREAM[1]))
fin = lambda im: PP.grade(im, DAY)
ix = lambda t, f=12, n=24: int(t * f) % n
def side(n, t, dx=None): m = f"{n}{ix(t):03d}"; im = view(m, t); x, y = A(m)["back"]; return dusty(im, x + 26, y + 34, t, .8)
def run(t): m = f"run{ix(t):03d}"; im = view(m, t); x, y = A(m)["back"]; return fin(dusty(im, x + 4, y + 26, t, 1.1, 8))
def lock(t): return fin(side("lock", t))
def stab(t):
    m = f"stab{ix(t):03d}"; im = side("stab", t); x, y = A(m)["muz"]; px.brackets(ImageDraw.Draw(im), [x - 13, y - 11, x + 9, y + 11], GOLD[1], 6, 0); return fin(im)
def hen(t):
    m = f"hen{ix(t):03d}"; im = view(m, t, 26, 380, 600); return fin(im)
def gyro(t): return L.dust(view(f"gyro{ix(t, 10):03d}", t, 10), t, 26, 9, 90, 560, -14, (K[4], K[5], CREAM[2]))
def mi(t): return int(24 + (t - 17.0) * 7.2) % 48 if t < 20.2 else int((t - 20.2) * 8.4) % 48
def mech(t): return fin(view(f"mech{mi(t):03d}", t, 26, 400, 600))
def top(t): m = f"top{ix(t, 9):03d}"; im = view(m, t, 0); return fin(L.dust(im, t * 2, 40, 5, 60, 600, -60, (E[2], K[4], CREAM[1])))
def flash(im, x, y, a, dx=1.0, k=1.0):
    """포구 화염·연기(실제로 포가 나가는 순간)"""
    if a < 0 or a > 2.4: return im
    g = out_cubic(min(1, a / .35)); im = L.smoke(im, [(x + dx * (8 + 15 * q * g) + 5 * a * q * .4, y - 3 * q * a - 2 * math.sin(q), (7 + 4.5 * q * .7) * g * k) for q in range(8)], 5, (K[2], K[3], CREAM[1], CREAM[2]), max(0, .95 - a / 2.3), 11, t=a * 4)
    if a < .42: im = L.light_splash(im, YS > y - 20, x, y + 30, int(110 * k), K[4], K[5], .55 * (1 - a / .42)); im = L.fire(im, [(x + dx * 20 * k, y, 34 * k * g, 13 * k, 0), (x + dx * 46 * k * g, y, 26 * k * g, 10 * k, 0)], 3, 9, t=a * 9, heat=1 - a / .5); a < .07 and px.star(ImageDraw.Draw(im), x + dx * 12, y, int(34 * k))
    return L.debris(im, a, 18, x, y + 40, 6, (30, 120), (-160, -20), 220, 1.0, (E[2], E[1], K[4]))
FO, FM = 31.0 - .3, 33.4
def old(t):
    u = t - 26.4; f = u * 12 if u < 3.0 else 36 + 6 * out_cubic(min(1, (u - 3.0) / 1.1)); m = f"old{int(f) % 24:03d}"; im = view(m, t if u < 3 else 29.4 + (t - 29.4) * .5); x, y = A(m)["muz"]
    if u < 4: im = dusty(im, 40, 408, t, .9 * (1 - .8 * seg(u, 3, 4)), 7)
    return fin(flash(im, x + 2, y, t - FO, 1, .7))
def shoot(t): m = f"stab{ix(t):03d}"; im = side("stab", t); x, y = A(m)["muz"]; return fin(flash(im, x + 2, y, t - FM, 1, 1.0))
z = lambda t, a, b, z0, z1, d=.7: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))
# ---------------- 글자(고정층) ----------------
def scope(h, t, t0, rows, y=196):
    """작은 파형판: 줄마다 (이름, 값함수, 색) — 옛 편의 계기판 요소"""
    d = ImageDraw.Draw(h); x0, x1 = 24, 336; hh = 27 * len(rows) + 6; px.panel(d, [x0, y, x1, y + hh], (K[0], (22, 30, 38), K[1]), bevel=1)
    for x in range(x0 + 12 - int(t * 24) % 24 + 60, x1 - 4, 24): d.line([x, y + 3, x, y + hh - 3], fill=(40, 54, 62))
    for j, (nm, fn, c) in enumerate(rows):
        ym = y + 17 + 27 * j; px.text(d, (x0 + 8, ym - 6), nm, CREAM[1], FB11); pts = [(x, ym - clamp(fn(t - (x1 - 10 - x) / 90) * 10, -10, 10)) for x in range(x0 + 44, x1 - 9, 3) if t - (x1 - 10 - x) / 90 > t0]
        if len(pts) > 1: d.line(pts, fill=c, width=2); a, b = pts[-1]; d.rectangle([a - 2, b - 2, a + 2, b + 2], fill=CREAM[2])
def ys(n, k): v = [A(f"{n}{i:03d}")[k][1] for i in range(24)]; m = sum(v) / 24; return v, m
@lru_cache(None)
def wav(n, k): return ys(n, k)
def val(n, k, t, g=.075): v, m = wav(n, k); q = (t * 12) % 24; i = int(q); return -(v[i] + (v[(i + 1) % 24] - v[i]) * (q - i) - m) * g
def o1(h, t): d = px.sign(h, [34, 104, 326, 188], None); px.text(d, (190, 115), "덜컹대며 달리는데", INK, FB22, "mt"); px.text(d, (180, 151), "포는 그대로?", GOLD[0], FB22, "mt")
def o2(h, t): lines(h, t, 3.1, "포가 차체에 붙어 있으면", "포구가 춤", L.RED, 104); scope(h, t, 3.0, [("차체", lambda q: val("lock", "nose", q), S[1]), ("포구", lambda q: val("lock", "muz", q), K[4])], 192)
def o3(h, t): lines(h, t, 5.8, "포 안정장치를 켜면", "포구는 그대로", GOLD[1], 104); scope(h, t, 5.7, [("차체", lambda q: val("stab", "nose", q), S[1]), ("포구", lambda q: val("stab", "muz", q), GOLD[1])], 192)
def o4(h, t):
    k = pop(t, 9.1); title(h, 190, 106 + k, "몸은 흔들, 머리는 그대로", CREAM[1], 1); m = f"hen{ix(t):03d}"; x, y = ep.at(t, *A(m)["head"]); d = ImageDraw.Draw(h); y = int(y)
    for i in range(24, 292, 12): d.line([i, y, i + 6, y], fill=GOLD[1])
    if t > 9.8: px.tag(h, (24, y - 20), "머리 높이")
    if t > 10.6: bx, by = ep.at(t, *A(m)["body"]); tag(h, (bx - 10, by + 6), (28, 432), "몸통")
def o5(h, t):
    lines(h, t, 12.9, "① 재는 장치", "자이로 센서", GOLD[1], 104); m = f"gyro{ix(t, 10):03d}"
    if t > 13.8: tag(h, ep.at(t, *A(m)["rot"]), (206, 404), "도는 원판")
    if t > 14.8: tag(h, ep.at(t, *A(m)["base"]), (28, 440), "기우는 차체")
def arrow(h, x, y, up, c, k=1.0):
    d = ImageDraw.Draw(h); s = -1 if up else 1; x, y = int(x), int(y); P = [(x - 5, y), (x + 5, y), (x + 5, y + s * 14), (x + 11, y + s * 14), (x, y + s * 27), (x - 11, y + s * 14), (x - 5, y + s * 14)]; d.polygon(P, fill=c, outline=INK)
def o6(h, t):
    up = t < 20.2; lines(h, t, 17.1 if up else 20.3, "차체가 들리면" if up else "차체가 내려가면", "포를 내린다" if up else "포를 올린다", GOLD[1], 104); a = A(f"mech{mi(t):03d}"); b = 3 * math.sin(t * 9); x, y = ep.at(t, *a["nose"]); arrow(h, clamp(x + 6, 30, 200), y - 18 + b if up else y + 2 + b, up, L.RED); x, y = ep.at(t, *a["mz"]); arrow(h, clamp(x + 34, 40, 200), y - 34 - b if up else y - 14 - b, not up, GOLD[1])
    if t > 18.2 and up: tag(h, ep.at(t, *a["cyl"]), (196, 436), "구동장치")
    if t > 21.2: tag(h, ep.at(t, *a["gy"]), (208, 206), "자이로")
def o7(h, t):
    lines(h, t, 23.1, "좌우로 꺾일 땐", "포탑을 반대로", GOLD[1], 104); a = A(f"top{ix(t, 9):03d}"); x, y = ep.at(t, *a["nose"]); tag(h, (x, y + 4), (28, 440), "차체") if t > 23.9 else None
    if t > 24.6: x, y = ep.at(t, *a["muz"]); tag(h, (x - 20, y + 8), (28, 214), "포구는 한 방향")
def o8(h, t): k = pop(t, 26.5); r = title(h, 160, 106 + k, "1941", GOLD[1], 3, w=3); title(h, r[2] + 22, 126 + k, "년", CREAM[2], 2); t > 27.4 and px.tag(h, (30, 440), "위아래만 안정")
def o9(h, t): lines(h, t, 29.3, "대부분", "멈춰 서서 발사", L.RED, 104)
def o10(h, t): lines(h, t, 31.7, "냉전 시기부터 흔해져", "달리면서 발사", GOLD[1], 104)
def o11(h, t): k = pop(t, 34.5); d = px.sign(h, [34, 104 + k, 326, 172 + k], None); px.text(d, (188, 127 + k), "닭 머리 같지 않나요?", INK, FB22, "mt")
SD = lambda a, b, z0, z1: lambda t: (185, 350, z(t, a, b, z0, z1))
ep.scenes = [(0, run, lambda t: (178, 350, z(t, 0, 3.0, 1.2, 1.06)), o1), (3.0, lock, SD(3.0, 5.7, 1.2, 1.04), o2), (5.7, stab, SD(5.7, 9.0, 1.0, 1.06), o3), (9.0, hen, lambda t: (200, 330, z(t, 9.0, 12.8, 1.3, 1.10)), o4), (12.8, gyro, lambda t: (180, 330, z(t, 12.8, 17.0, 1.5, 1.10)), o5), (17.0, mech, lambda t: (180, 345, z(t, 17.0, 20.2, 1.3, 1.05)), o6), (20.2, mech, lambda t: (180, 345, 1.05 + .05 * in_out(seg(t, 20.2, 23.0))), o6), (23.0, top, lambda t: (190, 330, z(t, 23.0, 26.4, 1.25, 1.07)), o7), (26.4, old, lambda t: (182, 350, z(t, 26.4, 29.2, 1.2, 1.04)), o8), (29.2, old, lambda t: (182, 350, 1.04 + .06 * seg(t, 29.2, 31.6)), o9), (31.6, shoot, SD(31.6, 34.4, 1.15, 1.03), o10), (34.4, run, lambda t: (178, 350, z(t, 34.4, 37.0, 1.02, 1.17, .3)), o11)]
ep.shakes = [(FO, 3), (FM, 3)]
SFX = [(0, "launch_roar"), (.4, "clank"), (1.2, "hit_crunch"), (2.0, "clank"), (3.0, "whoosh_soft"), (3.1, "pop_low"), (3.6, "clank"), (4.2, "buzz_down"), (4.8, "clank"), (5.7, "zap"), (5.8, "coin_get"), (6.8, "clank"), (7.6, "launch_roar"), (8.4, "clank"), (9.0, "whoosh_soft"), (9.1, "pop_low"), (9.8, "blip"), (10.6, "blip"), (11.4, "tick"), (12.0, "tick"), (12.8, "whoosh_rise"), (12.9, "pop_low"), (13.8, "blip"), (14.8, "blip"), (15.6, "radar_ping"), (17.0, "whoosh_soft"), (17.1, "pop_low"), (18.2, "clank"), (19.0, "buzz_down"), (20.2, "zap"), (20.3, "pop_low"), (21.2, "blip"), (21.9, "clank"), (23.0, "whoosh_soft"), (23.1, "pop_low"), (23.9, "blip"), (24.6, "blip"), (25.4, "clank"), (26.4, "whoosh_soft"), (26.5, "pop_low"), (27.4, "blip"), (28.2, "clank"), (29.3, "buzz_down"), (30.0, "clank"), (FO, "boom"), (FO + .02, "hit_crunch"), (31.6, "whoosh_soft"), (31.7, "pop_low"), (32.2, "launch_roar"), (FM, "boom"), (FM + .02, "hit_crunch"), (34.4, "whoosh_soft"), (34.5, "pop_low"), (35.2, "clank"), (36.0, "launch_roar"), (36.6, "blip_soft")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "lab")
