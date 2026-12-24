"""MD109 K2 vs M4 vs AK-74 (비교·랭킹, 픽셀 v3 재제작, 34초) → out/MD109/MD109.mp4 + contact.png
사용: python mil/px_md109.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_rifle.py → out/px3_md109)
흐름: 공구판에 걸린 소총 3정, 작업등이 차례로 비춤 → 작업대의 탄 세 발(5.56·5.56·5.45) → AK-74(1974년) → M4 가스 구멍으로 줌인
→ 단면: 가스가 관을 타고 노리쇠를 직접 민다 / 가스가 피스톤을, 피스톤이 노리쇠를 민다(끊기지 않는 슬로 모션) → AK-74도 피스톤
→ M16A1 → K2(국방과학연구소) → 공구판에서 한눈에 비교 → 질문.
사실은 대본 sources에서 2곳 이상 일치한 것만. 겉모습은 개략, 단면은 작동 순서만 보이는 개념도(분해·개조 방법·치수 없음)."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
px.SAFE = True
D = "out/px3_md109"; ep = Ep("MD109", 34.0, D); A = ep.anc
NAME = ("K2", "M4", "AK-74")
@lru_cache(None)
def room(n, k=.5, dim=.0):
    im = ep.over(Image.new("RGB", (W, H), K[0]), n, grime=.05); im = L.night(im.convert("RGBA")).convert("RGB"); return im
def lit(n, k, mask=None): s, _, _, _ = ep.spr(n, grime=.05); return L.firelight(room(n).copy(), s, ep.spr(n + "F", grime=.05)[3], k, mask)
@lru_cache(None)
def litc(n, k): return lit(n, k)
def glow(im, n, t):
    """등갓 아래 빛줄기 + 떠다니는 먼지"""
    m = ep.spr(n, grime=.05)[2] == "lamp"; im = put(im, CREAM[2], m); ys, xs = np.where(m)
    if len(xs) and n != "rack": cx = xs.mean(); y0 = ys.max(); w = 24 + (YS - y0) * .5; im = put(im, K[5], (YS > y0) & (np.abs(XS - cx) < w) & (.13 * (1 - (YS - y0) / 420) > BT) & ~np.isin(ep.spr(n, grime=.05)[2], ("dark", "steel", "copper", "expl")))
    return L.dust(L.dust(im, t, 40, 5, 120, 460, -8, (K[4], K[5], CREAM[1])), t * 1.4, 26, 9, 200, 560, 9, (K[5], CREAM[2], K[4]))
def band(y0, y1): return (YS >= y0) & (YS < y1)
R0 = A("rack"); RY = [R0[f"c{q}"][1] for q in range(3)]
def rack(t, hot=None, alt=False):
    """공구판: hot=비출 총 번호들(나머지는 어둡게)"""
    im = room("rack").copy(); full = litc("rack", .55); h = (RY[1] - RY[0]) / 2
    for q in range(3):
        on = hot is None or q in hot; m = band(RY[q] - h if q else 0, RY[q] + h if q < 2 else H); a = np.array(im); b = np.asarray(full); mm = m & (BT < (1.1 if on else .28)); a[mm] = b[mm]; im = Image.fromarray(a)
    s, m, cls, _ = ep.spr("rack", grime=.05); w = (XS + YS * .5 - t * 150) % 420; im = put(im, CREAM[2], m & np.isin(cls, ("steel", "dark", "copper")) & (w < 14) & (BT < .40)); return glow(im, "rack", t)
def hook(t): k = int(t / .85) if t < 2.4 else 2; return rack(t, None if t < .15 else (min(2, k),) if t < 2.3 else (2,))
def ammo(t):
    im = litc("ammo", .55).copy(); s, m, cls, _ = ep.spr("ammo", grime=.05); a = A("ammo"); w = (XS + YS * .4 - t * 110) % 260; im = put(im, CREAM[2], m & np.isin(cls, ("expl", "copper")) & (w < 9) & (BT < .7))
    if t > 3.9: x, y = a["b2"]; d = ImageDraw.Draw(im); q = 34 + 3 * math.sin(t * 6); px.brackets(d, [x - q, y - 120, x + q, y + 62], L.RED, 9, 0)
    return glow(im, "ammo", t)
def one(n, sp=120):
    def f(t):
        im = litc(n, .55).copy(); s, m, cls, _ = ep.spr(n, grime=.05); w = (XS + YS * .5 - t * sp) % 380; im = put(im, CREAM[2], m & np.isin(cls, ("steel", "dark", "copper", "burnt")) & (w < 12) & (YS < 430) & (BT < .42)); return glow(im, n, t)
    return f
ak, m4, k2, m16 = one("ak"), one("m4"), one("k2"), one("m16")
def gasin(t):
    im = m4(t); x, y = A("m4")["gas"]; d = ImageDraw.Draw(im); q = 18 + 3 * math.sin(t * 8); px.brackets(d, [x - q, y - q, x + q, y + q], GOLD[1], 7, 0); return im
# ---------------- 단면 ----------------
S0 = A("shM"); PX_ = S0["bolt"][0]; U = (S0["muz"][0] - S0["cham"][0]) / 4.6                          # 1단위 = U 픽셀
@lru_cache(None)
def table():
    """단면 뒤: 어두운 도면판"""
    im = ep.over(Image.new("RGB", (W, H), K[0]), "wall", grime=.05, night=True); dl = ep.spr("wallF", grime=.05); return L.firelight(im, dl[0], dl[3], .11)
CY = 4.0
def cyc(t, t0):
    """한 발의 느린 주기: 탄 위치, 가스 앞머리(0~1), 뭉치가 물러난 정도(0~1)"""
    f = (t - t0) % CY; b = seg(f, .25, 1.35); g = seg(f, 1.0, 2.0); c = in_out(seg(f, 1.75, 2.75)) * (1 - in_out(seg(f, 3.1, 3.9))); return f, b, g, c
GC = (K[3], K[4], K[5], CREAM[2])
def gas(im, x0, x1, y0, y1, t, k, seed=3):
    """칸(x0~x1, y0~y1)을 채우는 뜨거운 가스"""
    if k <= .03 or x1 - x0 < 2: return im
    n = L.flow(-t * 60, 13, 7, seed); m = (XS >= x0) & (XS < x1) & (YS >= y0) & (YS < y1) & (n * .8 + .35 * k + .1 > BT * .7 + .25); return put(im, L.steps(np.clip(n * .8 + .25 * k, 0, 1), GC, .5), m)
def section(t, t0, pist):
    f, b, g, c = cyc(t, t0); im = table().copy(); sh, ca = ("shK", "caK") if pist else ("shM", "caM"); dy = 26; pt, p2, cy, key, tb = S0["port"], S0["port2"], S0["cham"][1] + dy, S0["key"], S0["tube"][1] + dy; r = .15 * U; mv = -1.55 * U * c; mz = S0["muz"][0]; bx = S0["cham"][0] - 6 + b * (mz + 90 - S0["cham"][0]); hot = 1 - seg(f, 2.0, 3.0)
    im = ep.over(im, sh, 0, dy, grime=.04); s, m, cls, _ = ep.spr(sh, grime=.04); im = L.hatch(im, shifted(m & (cls == "sec"), 0, dy), S[1], 1, 6)
    if 0 < b: im = gas(im, S0["cham"][0] - 4, min(bx, mz + 4), cy - r, cy + r + 1, t, hot, 3)           # 총열 속 가스
    if b < .97: q = A("blt"); im = ep.over(im, "blt", bx - q["c"][0], dy, grime=0)
    if g > 0:                                                                                 # 구멍 → 위쪽 관
        up = seg(g, 0, .25); im = gas(im, pt[0] - 7, pt[0] + 7, cy - r - (cy - r - tb) * up, cy - r + 2, t, hot, 5); end = A(ca)["pist"][0] + mv if pist else A(ca)["key"][0] + mv + 34; x1 = pt[0] + 8; x0 = x1 - (x1 - end) * seg(g, .2, .75); h = .22 * U if pist else .07 * U; im = gas(im, x0, x1 + (8 if pist else 0), tb - h, tb + h + 1, t, hot, 7)
    im = ep.over(im, ca, mv, dy, grime=.04); d = ImageDraw.Draw(im); hit = seg(g, .7, .8) * (1 - seg(f, 2.2, 2.7))
    if hit > 0: x, y = (A(ca)["pist"] if pist else A(ca)["key"]); im = L.light_splash(im, ep.mask(ca, mv, dy, grime=.04), x + mv, y + dy, 46, K[4], CREAM[2], .8 * hit); px.star(ImageDraw.Draw(im), x + mv + 6, y + dy, 9)
    if b > .8 and f < 2.1: im = fire(im, [(mz + 6 + 9 * q, cy, max(2, (11 - 1.6 * q) * (1 - seg(f, 1.3, 2.1)))) for q in range(5)], 3, 8, t=t * 4)
    if 0 < c and f < 2.9:                                                                     # 뒤로 미는 화살표
        for q in range(3): x = A(ca)["c"][0] + mv - 10 - ((t * 60 + q * 22) % 66); y = cy + .80 * U + 44; d = ImageDraw.Draw(im); d.polygon([(x + 8, y - 9), (x - 6, y), (x + 8, y + 9), (x + 2, y)], fill=(GOLD[1], CREAM[2], GOLD[0])[q], outline=INK)
    return L.dust(im, t, 30, 6, 140, 560, -14, (K[4], K[5], CREAM[1]))
def born(t): return m16(t) if t < 23.3 else k2(t)

z = lambda t, a, b, z0, z1, d=.8: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))
G4 = A("m4")["gas"]
ep.scenes = [(0, hook, lambda t: (180, 330, z(t, 0, 2.6, 1.2, 1.06))), (2.6, ammo, lambda t: (180 + 30 * in_out(seg(t, 3.8, 4.5)), 340, z(t, 2.6, 5.2, 1.35, 1.16))), (5.2, ak, lambda t: (180, 340, z(t, 5.2, 8.4, 1.3, 1.12))), (8.4, gasin, lambda t: (180 + (G4[0] - 180) * in_out(seg(t, 9.2, 10.4)), 335, z(t, 8.4, 9.4, 1.2, 1.04) + 1.4 * in_cubic(seg(t, 9.4, 11.0)))),
    (11.0, lambda t: section(t, 11.0, 0), lambda t: (190, 335, z(t, 11, 15, 1.4, 1.04))), (15.0, lambda t: section(t, 15.0, 1), lambda t: (190, 335, z(t, 15, 19, 1.3, 1.04))), (19.0, lambda t: ak(t) if t < 20.4 else section(t, 19.55, 1), lambda t: (180, 340, z(t, 19, 20.4, 1.3, 1.1)) if t < 20.4 else (190, 335, z(t, 20.4, 22.2, 1.3, 1.04))),
    (22.2, born, lambda t: (180, 340, z(t, 22.2, 23.3, 1.25, 1.1, .5) if t < 23.3 else z(t, 23.3, 27, 1.3, 1.14))), (27.0, lambda t: rack(t, (2,) if t < 28.7 else (1,)), lambda t: (180, 330, z(t, 27, 30.6, 1.25, 1.05))), (30.6, lambda t: rack(t, None if t < 31.2 else (int((t - 31.2) / .9) % 3,)), lambda t: (180, 330, z(t, 30.6, 34, 1.15, 1.2)))]
# ---------------- 글자(고정층) ----------------
def names(h, t, q0=(0, 1, 2)):
    for q in q0: x, y = ep.at(t, *R0[f"c{q}"]); px.tag(h, (24, int(y) + 22), NAME[q])
def o1(h, t):
    d = px.sign(h, [34, 104, 326, 190], None); px.text(d, (190, 115), "셋 중 하나만", GOLD[0], FB22, "mt"); px.text(d, (180, 152), "총알이 다르다?", INK, FB22, "mt")
    if t > .4: names(h, t)
def o2(h, t):
    if t < 3.9: lines(h, t, 2.8, "K2·M4는", "5.56mm", CREAM[2])
    else: lines(h, t, 3.9, "AK-74만", "5.45mm", L.RED)
    for q in range(3):
        if t > 2.9 + q * .3: x, y = ep.at(t, *A("ammo")[f"b{q}"]); px.tag(h, (int(clamp(x - 22, 18, 244)), 446), NAME[q])
def o3(h, t): lines(h, t, 5.4, "AK-74의 74", "1974년", GOLD[1], sc=3); (t > 6.4) and px.tag(h, (112, 462), "소련군 채택 연도")
def o4(h, t):
    lines(h, t, 8.6, "진짜 차이는 총 속", "가스 길", GOLD[1])
    if t > 9.2: tag(h, ep.at(t, *G4), (30, 446), "가스가 나오는 곳")
def sect(h, t, t0, pist, nm):
    f, b, g, c = cyc(t, t0); s = lambda n: ep.at(t, S0[n][0], S0[n][1] + 26)
    if f < 1.6 and g > 0: tag(h, s("port"), (190, 452), "가스 구멍")
    if 1.6 <= f < 3.9: ca = "caK" if pist else "caM"; p = A(ca)["pist"] if pist else A(ca)["key"]; tag(h, ep.at(t, p[0] - 1.55 * U * c, p[1] + 26), (150 if pist else 60, 214), "피스톤" if pist else "가스가 바로 민다")
    if 2.2 < f < 3.9: x, y = A("caM")["c"]; tag(h, ep.at(t, x - 1.55 * U * c, y + 26), (40, 452), "노리쇠 뭉치")
def o5(h, t): lines(h, t, 11.2, "M4: 가스가 노리쇠를", "직접", GOLD[1]); sect(h, t, 11.0, 0, "M4")
def o6(h, t): lines(h, t, 15.2, "K2: 가스가 먼저 미는 건", "피스톤", GOLD[1]); sect(h, t, 15.0, 1, "K2")
def o7(h, t):
    lines(h, t, 19.2, "AK-74도", "피스톤", GOLD[1])
    if t > 20.5: sect(h, t, 19.55, 1, "AK-74")
def o8(h, t):
    if t < 24.8: lines(h, t, 22.4 if t < 23.3 else 23.3, "M16A1을 대신하려고" if t >= 23.3 else "그전에 쓰던", "K2" if t >= 23.3 else "M16A1", GOLD[1] if t >= 23.3 else CREAM[2], sc=3 if t >= 23.3 else 2)
    else: lines(h, t, 24.9, "K2를 개발한 곳", "국방과학연구소", GOLD[1], sc=1)
def o9(h, t):
    names(h, t)
    if t < 28.7: lines(h, t, 27.2, "탄이 다른 건", "AK-74", L.RED)
    else: lines(h, t, 28.7, "가스 길이 다른 건", "M4", L.RED)
    for q, s in enumerate(("5.56mm · 피스톤", "5.56mm · 직접", "5.45mm · 피스톤")): x, y = ep.at(t, *R0[f"c{q}"]); (t > 27.4 + q * .25) and px.tag(h, (170, int(y) + 22), s)
def o10(h, t):
    names(h, t)
    if t > 30.8: k = pop(t, 30.8); d = px.sign(h, [34, 104 + k, 326, 190 + k], None); px.text(d, (190, 115 + k), "당신이 쏴 본 총은", INK, FB22, "mt"); px.text(d, (180, 152 + k), "어느 쪽?", GOLD[0], FB22, "mt")
ep.scenes = [(*q, o) for q, o in zip(ep.scenes, (o1, o2, o3, o4, o5, o6, o7, o8, o9, o10))]; ep.shakes = [(11.25, 2), (15.25, 2)]
def shotfx(t0): return [(t0 + .25, "hit_crunch"), (t0 + .27, "boom"), (t0 + 1.0, "zap"), (t0 + 1.75, "clank"), (t0 + 2.3, "whoosh_soft"), (t0 + 3.1, "buzz_down"), (t0 + 3.8, "clank")]
SFX = [(0, "clank"), (.85, "tick"), (1.7, "tick"), (2.0, "blip_soft"), (2.6, "clank"), (2.9, "blip"), (3.2, "blip"), (3.5, "blip"), (3.9, "pop_low"), (4.6, "blip_soft"), (5.2, "whoosh_soft"), (5.4, "pop_low"), (6.4, "clank"), (7.4, "blip_soft"), (8.4, "whoosh_soft"), (8.6, "pop_low"), (9.2, "blip"), (9.7, "whoosh_rise")] + shotfx(11.0) + shotfx(15.0) + [(19, "whoosh_soft"), (19.2, "pop_low"), (20.4, "whoosh_soft"), (20.6, "zap"), (21.3, "clank"), (21.9, "whoosh_soft"), (22.4, "pop_low"), (23.3, "clank"), (24, "blip_soft"), (24.9, "pop_low"), (25.8, "clank"), (26.5, "blip_soft"), (27, "whoosh_soft"), (27.2, "pop_low"), (27.4, "blip"), (27.65, "blip"), (27.9, "blip"), (28.7, "pop_low"), (29.6, "blip_soft"), (30.6, "whoosh_soft"), (30.8, "pop_low"), (32.1, "tick"), (33, "tick"), (33.6, "blip_soft")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "hangar")
