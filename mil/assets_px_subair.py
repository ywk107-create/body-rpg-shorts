"""MD145 잠수함 안의 공기 3D(미국 공개 자료의 원리만 그린 개략 그림. 실제 배치·장치 모양 아님, 국기·함명·표식 없음).
색 약속: 산소 파랑(lox) / 수소 노랑(ker) / 이산화탄소 회색(co2) / 바닷물 청록(water) / 맑은 물 ice / 붙잡는 액체 초록(amine)
샷: a(바닷물이 쏟아지고 파란 알갱이 20) b(깊은 바다의 잠수함 단면으로 빠짐 28) c(승조원이 들이쉼 16) d(바닷물→맑은 물→전기로 쪼갬 54) e(산소는 안, 수소는 바다 48) f(내쉰 숨이 쌓임 48) g(액체가 붙잡음 54) h(데우면 떨어져 바다로 48) i(손전등과 원통 42) j(산소 양초 48) k(맑아진 방 22)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_subair.py 샷,샷 out/MD145/px3 [장번호]"""
from assets_px_kslv import *

O2, H2, CO = "lox", "ker", "co2"; SUNR = (.62, -1, .85)
crew = lambda nm, M, ps, hat="hair", top="xbl", **k: person(nm, ps, dict(hat=hat, hatc="xbl", top=top, bot=top, boot="boot", **k), (), M=M)
FACE = E(0, 0, -90)                                                                                 # 카메라(-Y)를 보고 선 자세
def gauge(nm, x, y, z, r=.13, a=40):
    M = T3(x, y, z) @ E(90, 0, 0); lathe(nm, M, [(.01, -.03), (r, -.03), (r, .035), (r * .84, .04), (r * .82, .02)], "brass", 26); lathe(nm + "f", M, [(r * .83, .022), (.005, .024)], "xwh", 26); q = R(a); rod(nm + "n", (x, y - .032, z), (x + r * .66 * math.sin(q), y - .032, z + r * .66 * math.cos(q)), .012, "red", None, 6); dots(nm + "d", [(x + r * .66 * math.sin(R(g)), y - .028, z + r * .66 * math.cos(R(g))) for g in range(-120, 121, 40)], .010, "gun", 5, 3)
def cabin(x0=-2.6, x1=2.6, y=1.35, h=2.75, floor=True, seed=1, lamps=(0,), bunk=None, fr_=12):
    """배 안 벽: 둥근 갈비뼈·판벽·배관·계기·격자 바닥(개략)"""
    rn = random.Random(seed); n = int((x1 - x0) / .52)
    for i in range(n + 1):
        x = x0 + .26 + i * (x1 - x0 - .52) / max(1, n); w = (x1 - x0) / (n + 1) / 2 - .01
        bx(f"cu{i}", T3(x, y, 1.72), (w, .04, 1.0), "cream2", .02); bx(f"cl{i}", T3(x, y, .36), (w, .045, .34), "hall", .02); dots(f"cd{i}", [(x + sx * (w - .04), y - .045, z) for sx in (-1, 1) for z in (.8, 1.5, 2.2)], .014, "steel", 5, 3)
    for i in range(int((x1 - x0) / 1.04) + 1): x = x0 + .02 + i * 1.04; tube(f"rb{i}", [(x, y - .06 - .55 * max(0, (z - 1.7) / 1.1) ** 2, z) for z in np.linspace(0, h, 14)] + [(x, y - .61, z) for z in (3.3, 4.0, 5.2)], .055, "xgr", 8)
    for i in range(n + 1): x = x0 + .26 + i * (x1 - x0 - .52) / max(1, n); bx(f"cv{i}", T3(x, y + .02, 3.98), ((x1 - x0) / (n + 1) / 2 - .01, .04, 1.22), "hall", .02)
    rod("dc", (x0, y - .34, 3.10), (x1, y - .34, 3.10), .20, "steel", None, 20); [lathe(f"dk{i}", T3(x0 + .5 + i * .8, y - .34, 3.10) @ E(0, 90, 0), [(.20, -.04), (.235, -.03), (.235, .03), (.20, .04)], "xgr", 20) for i in range(int((x1 - x0) / .8))]
    bx("cr", T3((x0 + x1) / 2, y - .03, .73), ((x1 - x0) / 2, .05, .03), "xgr", .01)
    for k, (z, c, r) in enumerate(((2.42, "blue", .062), (2.24, "red", .040), (2.12, "brass", .040), (1.98, "tgr", .034))):
        rod(f"pp{k}", (x0, y - .17, z), (x1, y - .17, z), r, c, None, 12); [lathe(f"pc{k}{i}", T3(x0 + .4 + i * .9 + k * .13, y - .17, z) @ E(0, 90, 0), [(r, -.035), (r * 1.4, -.03), (r * 1.4, .03), (r, .035)], "steel", 14) for i in range(int((x1 - x0) / .9))]
    for i, x in enumerate(lamps): bx(f"lp{i}", T3(x, y - .42, 2.62), (.34, .10, .045), "steel", .02); bx(f"lq{i}", T3(x, y - .42, 2.565), (.30, .075, .02), "lampo", .01)
    if floor: [bx(f"fl{i}{j}", T3(x0 + .2 + i * .4, y - .2 - j * .4, -.03), (.194, .194, .03), "deck", .012) for i in range(int((x1 - x0) / .4)) for j in range(fr_)]; bx("fe", T3((x0 + x1) / 2, y - .02 - .4 * fr_, -.05), ((x1 - x0) / 2, .05, .05), "mustard", .01)
    if bunk is not None:
        for k in range(2): z = .55 + k * .85; bx(f"bk{k}", T3(bunk, y - .38, z), (.62, .30, .05), "xgr", .02); nets(f"bq{k}", lambda p, z=z: rbox(p, T3(bunk, y - .38, z + .10), (.58, .27, .07), .05) - .02 * vn(p / .09), (bunk - .7, y - .75, z), (bunk + .7, y, z + .25), "blanket", .03); nets(f"bp{k}", lambda p, z=z: rbox(p, T3(bunk - .42, y - .38, z + .20), (.14, .20, .06), .05), (bunk - .62, y - .65, z + .08), (bunk - .2, y - .1, z + .34), "xwh", .025)
def bplate(nm, M, w, h, c="xgr"): bx(nm, M, (w, .03, h), c, .02); [dots(nm + "b", [tuple(M @ V((sx * (w - .05), -.035, sz * (h - .05)))) for sx in (-1, 1) for sz in (-1, 1)], .02, "steel", 6, 4)]
def flow(P, n, t, sp, seed=1, r=.05, spread=.06, on=1.0, off=0.0):
    """길 P를 따라 흘러가는 알갱이들의 (점, 크기). on=앞머리가 간 데(0~1), off=꼬리"""
    P = np.asarray(P, float); rn = np.random.default_rng(seed); G = rn.random((n, 5)); o, q = [], []; s = np.linspace(0, 1, len(P))
    for g in G:
        u = (g[0] + t * sp) % 1
        if off <= u <= on: o.append([np.interp(u, s, P[:, k]) + (g[1 + k] - .5) * 2 * spread for k in range(3)]); q.append(r * (.65 + .7 * g[4]) * min(1, u * 9 + .25, (1 - u) * 9 + .25))
    return o, q
def cloud(n, box, t, seed=2, r=.05, amp=.05):
    """떠다니는 알갱이 n개"""
    rn = np.random.default_rng(seed); G = rn.random((max(n, 1), 7))[:n]; a, b = np.array(box[0]), np.array(box[1]); return [a + (b - a) * g[:3] + amp * np.array([math.sin(t * 1.3 + g[3] * 9), .4 * math.sin(t + g[4] * 9), math.sin(t * 1.1 + g[5] * 9)]) for g in G], [r * (.6 + .8 * g[6]) for g in G]
def merge(nm, c, *S_):
    P = [p for s in S_ for p in s[0]]; q = [r for s in S_ for r in s[1]]
    if P: dots(nm, P, np.array(q), c, 10, 6)
def jet(nm, a, b, r0, r1, t, c="water", bend_=.0):
    """쏟아지는 물줄기: 굵기가 흘러내리며 출렁"""
    a, b = np.array(a, float), np.array(b, float); n = 22; tube(nm, [a + (b - a) * (k / n) ** 1.0 + np.array([bend_ * (k / n) ** .5 - bend_, 0, 0]) + np.array([.02 * math.sin(k * .9 - t * 22), 0, 0]) for k in range(n + 1)], [(r0 + (r1 - r0) * k / n) * (1 + .13 * math.sin(k * 1.15 - t * 26) + .06 * math.sin(k * 2.7 - t * 31)) for k in range(n + 1)], c, 14)
def crown(nm, x, y, z, t, k=1.0, c="water", n=46, seed=3):
    """물줄기가 부딪히는 곳: 튀는 물방울이 끊임없이"""
    G = np.random.default_rng(seed).random((n, 4)); P, q = [], []
    for g in G: u = (g[0] + t * 1.9) % 1; a = g[1] * 2 * pi; v = (.25 + .5 * g[2]) * k; P.append((x + v * u * math.cos(a) * 1.1, y + v * u * math.sin(a), z + k * (1.15 * u - 1.35 * u * u) * (.4 + .8 * g[3]))); q.append((.022 + .045 * g[3]) * k * (1 - .5 * u))
    dots(nm, P, np.array(q), c, 9, 6)

# ---------------- a: 바닷물 → 전기 → 파란 알갱이 ----------------
CA5 = ((.25, -6.3, 1.15), (0, 0, .15), 44)
def cell():
    """잘린 물통 + 두 전극"""
    zs = [-2.2, -1.9, .10, .16]; shell("tk", I4, [(1.18, z) for z in zs], [(1.10, z) for z in zs], "xgr", "intr", "sec", 0, 180, 48); shell("tr", I4, [(1.18, .06), (1.27, .08), (1.27, .17), (1.18, .19)], [(1.10, .06)] * 4, "steel", "steel", "sec", 0, 180, 48); dots("trb", [(1.225 * math.cos(R(a)), 1.225 * math.sin(R(a)), .18) for a in range(4, 180, 12)], .026, "gun", 6, 4)
    for s, c in ((-1, "copper"), (1, "steel")): bx(f"el{s}", T3(s * .62, -.46, -.55), (.075, .30, .80), c, .02); [bx(f"eh{s}{k}", T3(s * (.62 - .085), -.46, -1.1 + k * .28), (.012, .20, .03), "gun", 0) for k in range(5)]; bx(f"ec{s}", T3(s * .62, -.46, .30), (.13, .16, .08), "red" if s > 0 else "blue", .02)
def s_a5(n=20):
    """0번 장부터 물이 쏟아지고 파란 알갱이가 터져 나온다"""
    T3(0, 0, 0); cabin(-3, 3, 1.9, 2.75, False, 2, ()); [bx(f"lw{i}", T3(-2.6 + i * .75, 1.9, -1.75), (.36, .05, 1.65), "hall", .02) for i in range(8)]; cell(); gauge("g1", 1.42, 1.55, 1.12, .20, 30); gauge("g2", -1.45, 1.55, .15, .17, -50)
    P = curve([(-2.8, 0, 1.02), (-1.7, 0, 1.02), (-.62, 0, 1.0), (-.22, 0, .84), (-.10, 0, .52)], 40); tube("pi", P, .27, "xbl", 20); lathe("pm", T3(-.10, 0, .50), [(.27, .10), (.35, .08), (.35, -.02), (.27, -.04), (.22, -.03), (.22, .06)], "steel", 30); [lathe(f"pf{x}", T3(x, 0, 1.02) @ E(0, 90, 0), [(.27, -.06), (.37, -.05), (.37, .05), (.27, .06)], "steel", 28) for x in (-1.55, -1.0)]; ringbolts("pfb", T3(-1.0, 0, 1.02) @ E(0, 90, 0), .32, .06, 12, .022, "gun")
    for s, c in ((-1, "blue"), (1, "red")): tube(f"wr{s}", curve([(s * .62, -.30, .34), (s * .80, -.1, .75), (s * 1.35, .6, .9), (s * 1.7, 1.6, .6)], 24), .032, c, 8)
    def b(p, i):
        t = i / 12 + .35; h = slosh(-.72, t, .06, 7, 1.1, .045); liquid("w", 0, 0, lambda z: 1.08, -2.2, h, "water", 12, 64); jet("jt", (-.10, 0, .52), (-.10, -.05, -.72), .20, .29, t); crown("cw", -.10, -.10, -.72, t, .95)
        G = np.random.default_rng(6).random((50, 6)); P, q = [], []
        for g in G:                                                                          # 전극 사이에서 솟아 카메라 쪽으로 터지는 알갱이
            u = (g[0] + t * (.42 + .20 * g[5])) % 1; a = (g[1] - .5) * 2.6; P.append((.05 + math.sin(a) * (.25 + 1.6 * u), -.75 - 1.5 * u * (.3 + g[2]), -1.15 + (2.35 * u ** .85) * (.55 + .5 * math.cos(a)) + .05 * math.sin(t * 5 + g[3] * 9))); q.append((.042 + .070 * g[4]) * min(1, u * 5) * (1 if u < .9 else (1 - u) * 10))
        dots("o", P, np.array(q), O2, 12, 8); k = i % 3; return dict(a=dict(e1=V((-.54, -.76, -.36)), e2=V((.54, -.76, -.36)), mid=V((0, -.8, -.40)), jet=V((-.1, -.3, .1)), o=V((.55, -1.2, .35))))
    return loop(n, b, CA5, a={}, amb=.26, sun=SUNR)

# ---------------- b: 깊은 바다의 잠수함 단면 ----------------
def sub():
    """개략 잠수함(특정 함정 아님): 앞=+X. 옆구리를 잘라 두 층의 방이 보인다"""
    X = E(0, 90, 0); r = 1.6; mid = [-3.6, -1.4, .8, 2.8]
    pr = lambda a, b, n, f: [(f(x), x) for x in np.linspace(a, b, n)]; bow = lambda x: r * math.sqrt(max(0, 1 - ((x - 2.8) / 2.5) ** 2)); st_ = lambda x: r * (1 - ((-3.6 - x) / 4.4) ** 2 * .88)
    lathe("hb", X, pr(2.8, 5.299, 16, bow), "hull", 48); lathe("hs", X, pr(-8.0, -3.6, 14, st_), "hull", 48); shell("hm", X, [(r, x) for x in mid], [(r - .12, x) for x in mid], "hull", "cream2", "sec", -32, 212, 48)
    for x in (-3.6, 2.8): lathe(f"hr{x}", X, [(r - .02, x - .05), (r + .03, x - .04), (r + .03, x + .04), (r - .02, x + .05)], "xgr", 48)
    for x in (-6.0, -5.0, -4.2, 3.6, 4.3): q = bow(x) if x > 0 else st_(x); lathe(f"hq{x}", X, [(q + .004, x - .02), (q + .014, x), (q + .004, x + .02)], "seam", 48)
    for x in (-3.55, -.75, 2.75): shell(f"bh{x}", X, [(r - .12, x - .04), (r - .12, x + .04)], [(.01, x - .04), (.01, x + .04)], "hall", "hall", "sec", -28, 208, 30)                     # 칸막이 벽
    for z, c in ((-.92, "deck"), (.26, "deck")): w = math.sqrt((r - .13) ** 2 - z * z); bx(f"dk{z}", T3(-.4, 0, z - .03), (3.15, w, .035), c, 0); bx(f"dq{z}", T3(-.4, -w + .02, z - .03), (3.15, .03, .05), "mustard", 0)
    for i in range(9): shell(f"ri{i}", X, [(r - .12, -3.2 + i * .70 - .03), (r - .12, -3.2 + i * .70 + .03)], [(r - .20, -3.2 + i * .70 - .03), (r - .20, -3.2 + i * .70 + .03)], "xgr", "xgr", "xgr", -28, 208, 28)
    nets("sail", lambda p: np.maximum(np.sqrt((np.abs(p[..., 0] - 1.75) / 1.05) ** 2.2 + (np.abs(p[..., 1]) / .30) ** 2) - 1, 0) * .30 + np.maximum(p[..., 2] - 2.65 + .03 * p[..., 0], 1.2 - p[..., 2]) if 0 else np.maximum((np.sqrt((np.abs(p[..., 0] - 1.75) / 1.05) ** 2 + (p[..., 1] / .30) ** 2) - 1) * .30, np.maximum(p[..., 2] - 2.65, 1.2 - p[..., 2])), (.6, -.4, 1.2), (2.9, .4, 2.75), "hull", .05)
    for s in (-1, 1): bx(f"sp{s}", T3(2.0, s * .75, 2.25), (.34, .50, .04), "hull", .02)
    for k, x in enumerate((1.5, 1.75, 2.05)): rod(f"ms{k}", (x, 0, 2.6), (x, 0, 3.05 + .18 * k), .045, "steel")
    for a in (0, 90, 180, 270): bx(f"tf{a}", T3(-7.0, 0, 0) @ E(a, 0, 0) @ T3(0, 0, .95), (.42, .045, .62), "hull", .02)
    for a in range(0, 360, 60): bx(f"pr{a}", T3(-8.1, 0, 0) @ E(a, 0, 0) @ T3(0, 0, .42) @ E(0, 0, 35), (.05, .16, .36), "brass", .02)
    bx("cs1", T3(1.6, .55, .62), (.75, .22, .32), "teal", .03); [bx(f"cv{i}", T3(1.05 + i * .38, .32, .84) @ E(-24, 0, 0), (.15, .02, .11), "screen", .01) for i in range(4)]; bx("tb", T3(-1.9, .35, .62), (.55, .28, .03), "wood", .01); [rod(f"tl{s}", (-1.9 + s * .45, .35, .26), (-1.9 + s * .45, .35, .6), .03, "steel") for s in (-1, 1)]
    for k in range(2): bx(f"bu{k}", T3(1.45, .85, -.62 + k * .48), (.95, .28, .035), "xgr", .01); bx(f"bm{k}", T3(1.45, .82, -.55 + k * .48), (.90, .25, .05), ("blanket", "uni")[k], .03); bx(f"bp{k}", T3(.70, .80, -.47 + k * .48), (.13, .18, .045), "xwh", .03)
    lathe("ge", T3(-2.1, .45, -.92), [(.02, 0), (.40, 0), (.42, .08), (.42, .72), (.30, .88), (.02, .90)], "teal", 28); lathe("gw", T3(-2.1, .45, -.92), [(.425, .22), (.45, .24), (.45, .56), (.425, .58)], "brass", 28); lathe("gl", T3(-2.1, .45, -.92), [(.44, .27), (.462, .30), (.462, .50), (.44, .53)], O2, 28); tube("gp", [(-2.1, .45, -.1), (-2.1, .45, .1), (-1.4, .5, .12), (.4, .5, .12)], .05, "xbl", 8); tube("gs", [(-2.5, .45, -.6), (-3.0, .5, -.6), (-3.1, .5, -1.3)], .06, "xgr", 8)
def small(nm, x, y, z, ps, hat="hair", rz=0, k=.52): return crew(nm, T3(x, y, z) @ FACE @ E(0, 0, rz) @ Matrix.Scale(k, 4), ps, hat)
def s_b5(n=28):
    """기계 옆 가까이에서 시작해 깊은 바다의 잠수함 단면으로 빠진다"""
    sub()
    with Grp() as g0: small("p1", -1.45, -.35, -.92, pose(hl=(.30, .30, 1.05), hr=(.30, -.22, 1.10)), rz=-24); small("p2", -2.55, -.10, .26, pose(hl=(.10, .34, .9)), "cap", 14); small("p3", -1.05, -.25, .26, pose(hr=(.28, -.32, 1.2)), rz=-12); small("p4", 1.15, -.30, .26, pose(hl=(.25, .28, 1.1), hr=(.25, -.28, 1.1)), "cap", 10); small("p5", 2.05, -.30, .26, pose(), rz=-10); small("p6", .55, -.35, -.92, pose(hl=(.1, .3, .9)), rz=8)
    C0, C1 = ((-1.6, -4.6, -.1), (-1.95, 0, -.28), 40), ((6.2, -13.4, 2.3), (.55, 0, .34), 31)
    def b(p, i):
        t = i / 12; u = ease(t / 1.15); d = .10 * max(0, t - 1.15); cam = (mix(C0[0], C1[0], u), mix(C0[1], C1[1], u), C0[2] + (C1[2] - C0[2]) * u); cam = ((cam[0][0] - 2.2 * d, cam[0][1] - .5 * d, cam[0][2]), cam[1], cam[2])
        S_ = [flow([(-2.1, .30, .0), (-1.8, .0, .10), (-1.1, -.1, .12), (.4, -.1, .11), (2.4, -.1, .08)], 40, t, .5, 3, .072, .07), flow([(-3.2, .2, .5), (-3.1, .0, 1.05), (-2.6, -.1, 1.30), (.6, -.1, 1.34), (2.5, .0, 1.24)], 50, t, .5, 4, .078, .09)]; merge("o", O2, *S_)
        return dict(cam=cam, a=dict(ge=V((-2.1, 0, -.5)), up=V((-1.5, -.6, .9)), bow=V((5.2, 0, 0)), stern=V((-8, 0, 0)), sail=V((1.75, 0, 2.7)), mid=V((-.4, -1.4, .2)), top=V((1.9, 0, 3.2))))
    return loop(n, b, C1, a={}, amb=.25, sun=(.5, -1, .8))

# ---------------- c·k: 들이쉬는 승조원 ----------------
CCC = ((.05, -5.0, 1.42), (0, 0, 1.13), 48)
def breathe(t, f=2.6): return .5 - .5 * math.cos(f * t)
def s_c5(n=16):
    """파란 알갱이가 얼굴로 빨려 들어가고 가슴이 부푼다"""
    cabin(-2.4, 2.4, bunk=1.35, lamps=(-.5,)); gauge("g1", -.98, 1.27, 1.45, .17, 20)
    def b(p, i):
        t = i / 12; u = ease(t / .95); q = crew("s", FACE @ Matrix.Scale(1.0 + .012 * u, 4), pose(chest=(1 - 7 * u, 0, 0), head=(2 - 9 * u, 3 * math.sin(t * 3), 0), hl=(.16 + .06 * u, .30 + .10 * u, .92 + .14 * u), hr=(.16 + .06 * u, -.30 - .10 * u, .92 + .14 * u), el=(-.4, 1, 0), er=(-.4, -1, 0))); f = q["head"] + V((0, -.36, -.28)); S_ = []
        for j, a in enumerate((-62, -40, -20, 0, 18, 162, 180, 200, 220, 242)): e = V((1.6 * math.cos(R(a)), -.35, f.z + 1.05 * math.sin(R(a)))); S_.append(flow([e, e.lerp(f, .5) + V((.10 * math.sin(j), -.2, -.05)), f], 5, t, .95, 20 + j, .040, .11, on=.84))
        merge("o", O2, *S_, cloud(26, ((-1.6, .35, .3), (1.6, 1.0, 2.5)), t, 8, .05)); return dict(a=dict(head=q["head"], face=f, chest=q["chest"]))
    return loop(n, b, CCC, a={}, amb=.26, sun=SUNR)
def s_k5(n=22):
    """맑아진 방: 두 승조원이 함께 크게 들이쉰다"""
    cabin(-2.4, 2.4, bunk=1.45, lamps=(-.4,)); gauge("g1", -1.62, 1.27, 1.5, .15, 20)
    def b(p, i):
        t = i / 12; S_ = []; fz = []
        for s, hat, ph in ((-1, "cap", 0), (1, "hair", .22)):
            u = ease((t - ph) / .9) * (1 - .8 * ease((t - ph - 1.15) / .6)); q = crew(f"s{s}", T3(s * .58, .05 * s, 0) @ FACE @ E(0, 0, -s * 8), pose(chest=(1 - 7 * u, 0, 0), head=(2 - 9 * u, s * 3, 0), hl=(.14, .30 + .16 * u, .92 + .38 * u), hr=(.14, -.30 - .16 * u, .92 + .38 * u), el=(-.4, 1, 0), er=(-.4, -1, 0)), hat); f = q["head"] + V((0, -.36, -.28)); fz.append(f)
            for j, a in enumerate((-70, -35, 0, 180, 215)): e = V((f.x + .95 * math.cos(R(a)), -.35, f.z + .85 * math.sin(R(a)))); S_.append(flow([e, e.lerp(f, .55) + V((.08 * math.sin(j), -.15, -.04)), f], 5, t, .9, 30 + j + s, .040, .11, on=.82))
        merge("o", O2, *S_, cloud(90, ((-1.9, .32, .2), (1.9, 1.05, 2.7)), t, 9, .055)); return dict(a=dict(f0=fz[0], f1=fz[1]))
    return loop(n, b, ((.05, -5.4, 1.42), (0, 0, 1.13), 48), a={}, amb=.28, sun=SUNR)

# ---------------- d: 바닷물 → 맑은 물 → 쪼개기 ----------------
CD5 = ((.2, -6.3, .75), (0, 0, .12), 44); DC = V((0, -.35, -.50))
def s_d5(n=54):
    """거르는 통을 지난 맑은 물방울에 전기가 닿자 파랑·노랑 두 알갱이로 갈라진다"""
    cabin(-3, 3, 1.9, 2.75, False, 3, ()); [bx(f"lw{i}", T3(-2.6 + i * .75, 1.9, -1.75), (.36, .05, 1.65), "hall", .02) for i in range(8)]; X = E(0, 90, 0); shell("fd", T3(0, 0, .88) @ X, [(.40, -.85), (.40, .85)], [(.35, -.85), (.35, .85)], "teal", "intr", "sec", -20, 200, 40)
    for s in (-1, 1): shell(f"fe{s}", T3(0, 0, .88) @ X, [(.47, s * .85 - .05), (.47, s * .85 + .05)], [(.20, s * .85 - .05), (.20, s * .85 + .05)], "steel", "steel", "sec", -20, 200, 36); dots(f"feb{s}", [(s * .85 + s * .06, .43 * math.cos(R(a)), .88 + .43 * math.sin(R(a))) for a in range(0, 360, 36)], .022, "gun", 6, 4)
    for k in range(5): shell(f"fm{k}", T3(0, 0, .88) @ X, [(.345, -.22 + k * .11 - .02), (.345, -.22 + k * .11 + .02)], [(.02, -.22 + k * .11 - .02), (.02, -.22 + k * .11 + .02)], ("khaki", "cream", "xwh", "cream", "xwh")[k], "cream", ("khaki", "cream", "xwh", "cream", "xwh")[k], -14, 194, 30)
    gutter("pl", curve([(-2.4, 0, .88), (-1.6, 0, .88), (-.9, 0, .88)], 16), .20, "xbl"); PO = curve([(.9, 0, .88), (1.25, 0, .82), (1.32, 0, .52), (1.05, -.1, .30), (.45, -.25, .30), (.06, -.34, .26), (0, -.35, .12)], 40); tube("po", PO, .10, "steel", 14); lathe("no", T3(0, -.35, .10), [(.10, .06), (.15, .04), (.15, -.04), (.09, -.07)], "brass", 24)
    for s, c in ((-1, "copper"), (1, "steel")): rod(f"er{s}", (s * 2.3, -.35, -.50), (s * .98, -.35, -.50), .075, "gun", None, 14); rod(f"et{s}", (s * 1.0, -.35, -.50), (s * .72, -.35, -.50), .055, c, .012, 14); [lathe(f"ei{s}{k}", T3(s * (1.12 + k * .16), -.35, -.50) @ X, [(.07, -.03), (.15, -.015), (.15, .015), (.07, .03)], "red" if s > 0 else "blue", 20) for k in range(4)]; bx(f"eb{s}", T3(s * 1.75, .1, -1.05), (.10, .5, .8), "xgr", .02)
    bx("bs", T3(0, .1, -1.72), (2.4, .7, .10), "xgr", .02); lathe("dsh", T3(0, -.35, -1.62), [(.02, .02), (.50, .02), (.62, .14), (.66, .13), (.54, -.02), (.02, -.02)], "steel", 36)
    G = np.random.default_rng(12).random((90, 6))
    def b(p, i):
        t = i / 12; u = seg(t, .0, .55); Z = .88
        if u > .02: tube("sw", [(-2.4 + 2.05 * u * k / 14, 0, Z + .012 * math.sin(k - t * 9)) for k in range(15)], [.155 + (.10 if (-2.4 + 2.05 * u * k / 14) > -.82 else 0) + .008 * math.sin(k * 1.2 - t * 14) for k in range(15)], "water", 16)
        S1 = flow([(-2.4, -.16, Z), (-.9, -.18, Z), (-.75, -.27, Z), (-.32, -.27, Z)], 46, t, .55, 3, .030, .11, on=u); merge("dt", "dirt", S1); st_ = [g for g in G[:40] if g[0] < seg(t, .4, 2.4)]; dots("ds", [(-.28 - .10 * g[1], -.10 - .26 * math.cos((g[2] - .5) * 2.6), Z + .33 * math.sin((g[2] - .5) * 2.6)) for g in st_], .028, "dirt", 6, 4) if st_ else None      # 찌꺼기는 거름막에 걸린다
        w = seg(t, .55, .95)
        if w > .02: tube("cw", [(.28 + .60 * w * k / 8, 0, Z + .010 * math.sin(k - t * 9)) for k in range(9)], [.27 + .010 * math.sin(k * 1.3 - t * 12) for k in range(9)], "ice", 16)
        g_ = seg(t, 1.0, 1.75); f = ease(seg(t, 1.75, 2.1)); sp = seg(t, 2.35, 3.5); rr = .40 * g_ ** .6 * (1 - ease(seg(t, 2.45, 3.4))); c = V((0, -.35, .02 - .75 * g_ * .25)).lerp(DC, f); wb = .06 * math.sin(t * 13) * (1 if t < 2.35 else 1.8)
        if rr > .03: nets("dp", lambda p: smin(ell(p, T3(*c), (rr * (1 + wb), rr * (1 + wb), rr * (1 - wb))), cone(p, tuple(c), tuple(c + V((0, 0, rr * 1.75 * (1 - f)))), rr * .75, .03), .12) - .035 * rr * np.sin(p[..., 0] * 17 + t * 11) * np.sin(p[..., 2] * 15 - t * 9) * (3 if t > 2.35 else 1), np.array(tuple(c)) - .62, np.array(tuple(c)) + np.array([.62, .62, .85]), "ice", .035)
        A_, B_ = ([], []), ([], [])
        for j, g in enumerate(G[:78]):
            t0 = 2.42 + .95 * g[0]; v = t - t0
            if v <= 0: continue
            s = -1 if j % 3 == 0 else 1; e = 1 - math.exp(-2.6 * v); a = R(18 + 62 * g[1]); dst = (.40 + .95 * g[2]); q = (s * (.18 + dst * math.cos(a) * 1.05) * e, -.35 - .45 * (g[3] - .3) * e, DC.z - .12 + dst * math.sin(a) * e * .92 + .05 * math.sin(t * 2.2 + g[4] * 9)); o = A_ if s < 0 else B_; o[0].append(q); o[1].append((.085 if s < 0 else .060) * (.8 + .5 * g[5]) * min(1, v * 6))
        merge("o", O2, A_); merge("h", H2, B_)
        return dict(a=dict(sea=V((-.62, -.3, .88)), pure=V((.6, -.3, .88)), drop=c, e1=V((-.72, -.35, -.5)), e2=V((.72, -.35, -.5)), o=V((-.85, -.4, .0)), h=V((.85, -.4, .0))))
    return loop(n, b, CD5, a={}, amb=.26, sun=SUNR)

# ---------------- e: 산소는 안, 수소는 바다 ----------------
CE5 = ((.60, -8.2, 1.14), (.50, 0, .90), 43); WX = .78
def hullwall(x=WX, z0=-2.6, z1=5.0):
    """잘린 배 옆벽(두꺼운 단면 + 바깥 판 + 갈비뼈)"""
    f = lambda z: x + .20 - .10 * (abs(z - 1.0) / 1.6) ** 1.6; n = 22; zs = np.linspace(z0, z1, n)
    for nm, a, b_, c in (("in", -.10, 0, "sec"), ("md", 0, .12, "xgr"), ("ou", .12, .20, "hull")): mesh("hw" + nm, [(f(z) + q, y, z) for z in zs for q, y in ((a, -.45), (b_, -.45), (a, 1.6), (b_, 1.6))], [(i * 4 + j, i * 4 + k, i * 4 + 4 + k, i * 4 + 4 + j) for i in range(n - 1) for j, k in ((0, 1), (1, 3), (3, 2), (2, 0))], c)
    dots("hwb", [(f(z) + .06, -.46, z) for z in np.arange(z0 + .2, z1, .28)], .028, "steel", 6, 4); return f
def machine(x, z=0.0):
    """물을 쪼개는 장치(개략): 둥근 창으로 물과 알갱이가 보인다"""
    nets("mc", lambda p: rbox(p, T3(x, .25, z + .52), (.46, .38, .52), .08), (x - .6, -.25, z - .05), (x + .6, .75, z + 1.15), "teal", .04); M = T3(x, -.13, z + .60) @ E(90, 0, 0); lathe("mw", M, [(.27, -.02), (.36, 0), (.36, .06), (.27, .08)], "brass", 34); lathe("mwf", M, [(.275, .02), (.005, .03)], "ice", 34); ringbolts("mwb", M, .315, .075, 10, .022, "gun"); [bx(f"mf{s}", T3(x + s * .34, -.02, z + .04), (.09, .12, .05), "gun", .02) for s in (-1, 1)]; bx("mp", T3(x, -.15, z + .16), (.30, .03, .08), "xgr", .02); dots("mpd", [(x - .2 + k * .1, -.19, z + .16) for k in range(5)], .024, "red", 7, 5)
def s_e5(n=48):
    """파란 알갱이는 승조원에게, 노란 알갱이는 관을 타고 배 밖 바다로"""
    cabin(-2.6, .72, 1.45, lamps=(-1.1,)); hullwall(); machine(.10); bx("fs", T3(-.9, -.3, -1.5), (1.72, 1.9, 1.40), "xgr", .02); [bx(f"fsr{i}", T3(-2.3 + i * .55, -2.22, -.62), (.03, .03, .5), "steel", .01) for i in range(6)]; [rod(f"up{k}", (-2.6, -2.30, zz), (.80, -2.30, zz), rr, c, None, 14) for k, (zz, rr, c) in enumerate(((-.36, .075, "blue"), (-.58, .055, "red"), (-.80, .085, "steel"), (-1.04, .05, "brass")))]; [lathe(f"uc{k}{i}", T3(-2.1 + i * .8 + k * .2, -2.30, (-.36, -.80)[k]) @ E(0, 90, 0), [(.08, -.05), (.12, -.04), (.12, .04), (.08, .05)], "gun", 16) for i in range(4) for k in (0, 1)]
    P2 = curve([(.34, .10, 1.02), (.42, .02, 1.32), (.62, -.05, 1.40), (1.0, -.05, 1.40), (1.32, -.05, 1.40)], 30); gutter("hp", P2, .115, "brass", open_=130); lathe("hc", T3(1.30, -.05, 1.40) @ E(0, 90, 0), [(.115, -.05), (.17, -.04), (.17, .05), (.10, .06)], "steel", 22); lathe("oc", T3(-.12, .15, 1.04), [(.10, 0), (.10, .14), (.17, .24), (.15, .25), (.07, .14)], "xbl", 22)
    def b(p, i):
        t = i / 12; u = ease((t - 1.0) / .8); br = breathe(t, 2.4) * u; q = crew("s", T3(-.92, -.25, 0) @ FACE @ E(0, 0, 26), pose(chest=(2 - 6 * br, 0, 0), head=(0 - 7 * br, 2, 8 * (1 - u)), hl=(.20 + .1 * u, .30, .95 + .22 * u), hr=(.14, -.30, .90), el=(-.4, 1, 0), er=(-.4, -1, 0))); f = q["head"] + V((.16, -.34, -.27)); on1, on2 = seg(t, .1, 1.0), seg(t, 1.3, 2.3)
        merge("o", O2, flow([(-.12, .12, 1.18), (-.16, -.05, 1.62), (-.36, -.40, 1.72), (-.44, -.60, 1.34), f], 40, t, .62, 5, .052, .055, on=.90 * on1), cloud(int(26 * seg(t, .8, 3.2)), ((-1.5, .3, .3), (-.1, 1.0, 2.5)), t, 7, .050))
        S_ = [flow([(p_[0], -.10, p_[2]) for p_ in P2], 30, t, .75, 6, .050, .028, on=on2)]
        if t > 2.1: S_.append(flow([(1.36, -.1, 1.40), (1.62, -.15, 1.55), (1.74, -.15, 2.1), (1.64, -.15, 2.9), (1.80, -.15, 4.0)], 56, t, .5, 9, .070, .14, on=seg(t, 2.1, 3.1)))
        merge("h", H2, *S_); G = np.random.default_rng(3).random((16, 4)); dots("wb", [(.10 + (g[0] - .5) * .40, -.20, .42 + .36 * ((g[1] + t * .9) % 1)) for g in G], .022 + .014 * G[:, 2], O2, 7, 5)
        return dict(a=dict(o=V((-.42, -.35, 1.86)), h=V((1.32, -.1, 1.40)), sea=V((1.6, -.1, 2.2)), wall=V((WX + .2, -.45, .5)), win=V((.10, -.2, .6)), head=q["head"], face=f))
    return loop(n, b, CE5, a={}, amb=.26, sun=SUNR)

# ---------------- f: 내쉰 숨이 쌓인다 ----------------
def s_f5(n=48):
    """둘이 숨을 내쉴 때마다 회색 알갱이가 늘어 방을 채운다"""
    cabin(-2.4, 2.4, bunk=1.45, lamps=(0,), seed=5); gauge("g1", -1.62, 1.27, 1.5, .15, -30)
    G = np.random.default_rng(21).random((170, 8))
    def b(p, i):
        t = i / 12; fs = []
        for s, hat in ((-1, "cap"), (1, "hair")):
            u = .5 - .5 * math.cos(2 * pi * max(0, t + (0 if s < 0 else -.35)) / 1.35); d = ease((t - 2.4) / 1.0); q = crew(f"s{s}", T3(s * .60, 0, 0) @ FACE @ E(0, 0, s * 16), pose(chest=(6 * u + 5 * d, 0, 0), head=(5 * u + 5 * d, s * 4 * d, -s * 6), hl=(.16, .30, .90 + .05 * u), hr=(.16 + .10 * d, -.30 + .10 * d, .90 + .42 * d * (s < 0)), el=(-.4, 1, 0), er=(-.4, -1, 0)), hat); fs.append(q["head"] + V((-s * .10, -.32, -.19)))
        P, r = [], []
        for j, g in enumerate(G):
            t0 = 3.5 * g[0] ** .75; v = t - t0
            if v <= 0: continue
            f = fs[j % 2]; hx = -.60 if j % 2 == 0 else .60; dz = .25 + 2.2 * g[3] ** .7; dx = -1.65 + 3.3 * g[1]; dx = dx if dz < f.z - .1 else (-.13 + .26 * g[1] if j % 3 else math.copysign(1.12 + .55 * g[1], hx)); ex, ez = 1 - math.exp(-3.6 * v), (1 - math.exp(-1.25 * max(0, v - .18))); q = V((f.x + (dx - f.x) * ex, f.y + (-.55 + 1.3 * g[2] - f.y) * ez, f.z + (dz - f.z) * ez)); P.append((q.x + .05 * math.sin(t * 1.3 + g[4] * 9), q.y, q.z + .05 * math.sin(t + g[5] * 9))); r.append((.034 + .044 * g[6]) * min(1, v * 5))
        B_ = cloud(70, ((-1.9, .42, 1.2), (1.9, 1.05, 2.8)), t, 22, .062); nb = 70 * seg(t, .7, 3.7); P += [tuple(x) for x in B_[0]]; r += [max(.0005, q * min(1, max(0, (nb - k) / 6))) for k, q in enumerate(B_[1])]; dots("c", P, np.array(r), CO, 10, 6); return dict(a=dict(f0=fs[0], f1=fs[1], g=V((0, -.6, 1.75))))
    return loop(n, b, ((.05, -5.6, 1.42), (0, 0, 1.12), 48), a={}, amb=.24, sun=SUNR)

# ---------------- g·h: 액체로 붙잡고, 데워서 떼어 낸다 ----------------
def vat(x, r, z0, z1, a0=-6, a1=186):
    zs = [z0, z0 + .10, z1 - .12, z1]; po = [(r * .72, z0 - .10), (r, z0 + .08), (r, z1 - .10), (r * .80, z1 + .06), (.16, z1 + .16)]; shell("vt", T3(x, 0, 0), [(q + .07, z) for q, z in po], po, "steel", "intr", "sec", a0, a1, 48)
    for z in (z0 + .16, z1 - .18): shell(f"vr{z:.1f}", T3(x, 0, 0), [(r + .07, z - .05), (r + .14, z - .035), (r + .14, z + .035), (r + .07, z + .05)], [(r + .06, z - .05)] * 4, "xgr", "xgr", "sec", a0, a1, 44); dots(f"vb{z:.1f}", [(x + (r + .105) * math.cos(R(a)), (r + .105) * math.sin(R(a)), z + .04) for a in range(0, 186, 14)], .022, "gun", 6, 4)
CG5 = ((.2, -7.6, .55), (0, 0, .28), 47)
def s_g5(n=54):
    """뿌연 공기가 아래로 들어가면 회색만 초록 액체에 달라붙고, 파란 공기는 위로 빠져나온다"""
    cabin(-3, 3, 1.9, 2.75, False, 6, ()); [bx(f"lw{i}", T3(-2.6 + i * .75, 1.9, -1.75), (.36, .05, 1.65), "hall", .02) for i in range(8)]; vat(0, .92, -1.45, 1.12); PI_ = curve([(-2.4, -.1, .10), (-1.75, -.1, .05), (-1.45, -.1, -.35), (-1.35, -.1, -.75), (-.95, -.1, -.92), (-.45, -.1, -.95)], 36); PQ = curve([(.10, -.1, .98), (.55, -.1, 1.02), (1.05, -.1, .92), (1.35, -.1, .55), (1.75, -.1, .42), (2.4, -.1, .42)], 36); gutter("pi", PI_, .20, "xgr", open_=130); gutter("po", PQ, .20, "xbl", open_=130); gauge("g1", 1.45, 1.55, -.35, .19, 10)
    for x in (-.55, .55): bx(f"vl{x}", T3(x, .3, -1.85), (.07, .07, .35), "xgr", .02)
    G = np.random.default_rng(31).random((150, 8)); LV = .30
    def b(p, i):
        t = i / 12; h = slosh(LV, t, .05, 5, .9, .035); liquid("am", 0, 0, lambda z: .905 if z > -1.30 else .905 - (-1.30 - z) * 1.2, -1.50, h, "amine", 12, 60); on = seg(t, .05, .75); C_, O_ = ([], []), ([], [])
        a = flow(PI_, 64, t, .75, 5, .060, .085, on=on); C_[0].extend(a[0][::2]); C_[1].extend(a[1][::2]); O_[0].extend(a[0][1::2]); O_[1].extend(a[1][1::2])
        for j, g in enumerate(G):
            t0 = .75 + 3.5 * g[0]; v = t - t0
            if v <= 0: continue
            x = -.45 + (1.15 * g[1] + .02) * (1 - math.exp(-2.2 * v)); y = lambda x: -math.sqrt(max(.02, .93 ** 2 - x * x)) - .02
            if j % 3: z = -.95 + (.15 + 1.0 * g[2]) * (1 - math.exp(-1.6 * v)); C_[0].append((x, y(x), z + .02 * math.sin(t * 2 + j))); C_[1].append((.045 + .035 * g[3]) * min(1, v * 6))             # 회색은 액체 속에 붙잡혀 멈춘다
            else:
                z = -.95 + 1.55 * v
                if z < LV + .55: O_[0].append((x + .05 * math.sin(t * 6 + j), y(x), z)); O_[1].append((.05 + .03 * g[3]) * min(1, v * 6, (LV + .55 - z) * 8))
        O2_ = flow([(-.3, -.5, .48), (.0, -.4, .75), *[(q[0], -.16, q[2]) for q in PQ]], 46, t, .55, 8, .062, .085, on=seg(t, 1.6, 2.6)); merge("c", CO, C_); merge("o", O2, O_, O2_)
        return dict(a=dict(inn=V((-1.4, -.2, -.55)), stick=V((.35, -.9, -.45)), out=V((1.35, -.2, .55)), liq=V((-.6, -.75, -.1)), fog=V((-1.75, -.2, .05))))
    return loop(n, b, CG5, a={}, amb=.26, sun=SUNR)
CH5 = ((.52, -8.2, .60), (.42, 0, .34), 43)
def s_h5(n=48):
    """아래 코일이 달아오르면 회색 알갱이가 떨어져 나와 관을 타고 바다로 나간다"""
    cabin(-2.8, .72, 1.9, 2.75, False, 7, ()); [bx(f"lw{i}", T3(-2.5 + i * .62, 1.9, -1.75), (.30, .05, 1.65), "hall", .02) for i in range(6)]; hullwall(WX, -3.2, 4.6); X0 = -.55; vat(X0, .86, -1.45, .92); PQ = curve([(X0, -.1, .80), (X0 + .25, -.1, 1.12), (X0 + .75, -.1, 1.20), (.60, -.1, 1.20), (1.32, -.1, 1.20)], 36); gutter("po", PQ, .16, "xgr", open_=130); lathe("hc", T3(1.32, -.1, 1.20) @ E(0, 90, 0), [(.16, -.05), (.22, -.04), (.22, .05), (.15, .06)], "steel", 22); [bx(f"vl{x}", T3(X0 + x, .3, -1.85), (.07, .07, .35), "xgr", .02) for x in (-.5, .5)]
    G = np.random.default_rng(41).random((110, 8)); LV = .12; CP = [(X0 + .72 * math.cos(a), -.10 - .82 * abs(math.sin(a)) ** .8 if math.sin(a) < 0 else .4 * math.sin(a), -1.22 + .040 * a) for a in np.linspace(0, 2 * pi * 2.5, 110)]
    def b(p, i):
        t = i / 12; k = seg(t, .1, 1.0); h = slosh(LV, t, .03 + .05 * k, 6, .86, .03 + .06 * k); liquid("am", X0, 0, lambda z: .845 if z > -1.30 else .845 - (-1.30 - z) * 1.2, -1.50, h, "amine", 12, 60); tube("coil", [(x, y - .06, z) for x, y, z in CP], .062, "gun" if t < .35 else "rust" if t < .70 else "red" if t < 1.0 else "hot", 10); C_ = ([], [])
        for j, g in enumerate(G):
            t0 = .95 + 2.3 * g[0]; v = t - t0; x = X0 + (g[1] - .5) * 1.45; y = -math.sqrt(max(.02, .87 ** 2 - (x - X0) ** 2)) - .02; z = -1.05 + 1.05 * g[2]
            if v > 0: z += .75 * v + .9 * v * v; x += .04 * math.sin(t * 9 + j)
            if z < LV + .5: C_[0].append((x, y, z + .015 * math.sin(t * 14 + j) * k)); C_[1].append((.045 + .035 * g[3]) * min(1, max(0, (LV + .5 - z) * 6)))
        rn = np.random.default_rng(6).random((30, 3)); dots("bb", [(X0 + (q[0] - .5) * 1.4, -math.sqrt(max(.02, .87 ** 2 - ((q[0] - .5) * 1.4) ** 2)) - .01, -1.0 + 1.1 * ((q[1] + t * 1.3) % 1)) for q in rn], .012 + .028 * rn[:, 2] * k, "frost", 7, 5) if k > .2 else None
        S_ = [C_, flow([(X0 - .1, -.5, .30), (X0, -.4, .62), *[(q[0], -.15, q[2]) for q in PQ]], 50, t, .62, 8, .055, .06, on=seg(t, 1.4, 2.4))]
        if t > 2.25: S_.append(flow([(1.38, -.12, 1.20), (1.62, -.15, 1.32), (1.74, -.15, 1.8), (1.64, -.15, 2.5), (1.80, -.15, 3.7)], 58, t, .5, 9, .070, .14, on=seg(t, 2.25, 3.2)))
        merge("c", CO, *S_); return dict(a=dict(coil=V((X0 - .45, -.75, -1.05)), stick=V((X0 + .4, -.8, -.5)), out=V((1.34, -.1, 1.20)), sea=V((1.62, -.1, 1.8)), liq=V((X0, -.86, -.5)), wl=V((X0, -.5, LV))))
    return loop(n, b, CH5, a={}, amb=.26, sun=SUNR)

# ---------------- i·j: 비상용 산소 양초 ----------------
def candle(x, z, k=1.0, cut=True):
    """굵은 원통(개략): 잘린 앞쪽으로 속 덩어리가 보인다. 아래 받침·위 구멍 뚜껑"""
    M = T3(x, 0, z) @ Matrix.Scale(k, 4); a = (-8, 188) if cut else (0, 360); shell("cn", M, [(.36, 0), (.38, .03), (.38, .92), (.36, .95)], [(.33, .01), (.33, .03), (.33, .92), (.33, .94)], "xwh", "xgr", "sec", *a, 44); [shell(f"cr{q}", M, [(.38, q - .02), (.41, q - .012), (.41, q + .012), (.38, q + .02)], [(.375, q - .02)] * 4, c, c, "sec", *a, 40) for q, c in ((.14, "blue"), (.80, "blue"))]
    lathe("cb", M, [(.01, -.10), (.46, -.10), (.48, -.02), (.40, .0), (.01, .01)], "gun", 40); shell("ct", M, [(.37, .95), (.40, 1.0), (.28, 1.06)], [(.34, .95), (.36, .98), (.22, 1.02)], "steel", "steel", "sec", 0, 360, 40); return M
CI5 = ((.05, -6.0, 1.45), (.08, 0, 1.06), 47); CNX, CNZ = .62, .72
def s_i5(n=42):
    """어두워진 방에서 손전등이 굵은 원통을 찾아 비춘다"""
    cabin(-2.6, 2.6, seed=8, lamps=(-.6,)); bx("sf", T3(CNX, .1, CNZ - .16), (.62, .42, .05), "xgr", .02); [rod(f"sl{sx}{sy}", (CNX + sx * .52, .1 + sy * .32, 0), (CNX + sx * .52, .1 + sy * .32, CNZ - .18), .035, "steel") for sx in (-1, 1) for sy in (-1, 1)]; candle(CNX, CNZ, .92, False); gauge("g1", 1.62, 1.27, 1.55, .15, -70)
    def b(p, i):
        t = i / 12; u = ease((t - .9) / .8); w = 14 * math.sin(t * 4.2) * (1 - u); h_ = V((-.36, -.58, 1.18)); q = crew("s", T3(-.80, -.05, 0) @ FACE @ E(0, 0, 40), pose(chest=(6 + 3 * u, 0, 6 * u), head=(4, 3, 8 - 10 * u + w * .4), hl=(.46, .10 + .003 * w, 1.10 + .02 * math.sin(t * 5)), hr=(.10, -.32, .92), el=(-.3, 1, -.4), gl=(1, 0, .1))); hd = q["hl"]; tg = V((CNX, -.3, CNZ + .45)).lerp(V((CNX - .3 + .05 * w, 1.2, 1.5)), 1 - u); d = (tg - hd).normalized(); rod("fb", hd - d * .10, hd + d * .16, .042, "gun", None, 14); rod("fh", hd + d * .15, hd + d * .25, .045, "steel", .075, 16); rod("fl", hd + d * .25, hd + d * .256, .066, "lampo", None, 16)
        n_ = int(16 * (1 - .82 * seg(t, .2, 2.8))); merge("o", O2, cloud(n_, ((-1.4, -.6, .6), (1.4, .5, 2.1)), t, 13, .055)); return dict(a=dict(lamp=hd + d * .26, aim=hd + d * 1.6, tgt=tg, can=V((CNX, -.38, CNZ + .45)), ctop=V((CNX, -.2, CNZ + 1.0)), cr=V((CNX + .4, 0, CNZ + .45)), head=q["head"], ceil=V((-.6, .9, 2.55))))
    return loop(n, b, CI5, a={}, amb=.24, sun=SUNR)
CJ5 = ((.10, -5.0, 1.55), (.02, 0, 1.12), 47)
def s_j5(n=48):
    """원통 속 덩어리가 위부터 타 내려가며 파란 알갱이가 솟고, 승조원이 숨을 고른다"""
    cabin(-2.6, 2.6, seed=8, lamps=(-.6,)); X, Z = .42, .62; bx("sf", T3(X, .1, Z - .16), (.70, .46, .05), "xgr", .02); [rod(f"sl{sx}{sy}", (X + sx * .60, .1 + sy * .36, 0), (X + sx * .60, .1 + sy * .36, Z - .18), .035, "steel") for sx in (-1, 1) for sy in (-1, 1)]; candle(X, Z)
    G = np.random.default_rng(51).random((90, 6))
    def b(p, i):
        t = i / 12; zt = .90 - .42 * seg(t, .35, 4.0); on = seg(t, .3, .6); shell("bl", T3(X, 0, Z), [(.325, .03), (.325, zt)], [(.01, .03), (.01, zt)], "cream", "cream", "cream", -6, 186, 34); sp = np.random.default_rng(3); dots("bs", [(X + s * r * math.cos(R(6)), -r * math.sin(R(6)) - .006, Z + z) for r, z, s in zip(sp.uniform(.03, .30, 40), sp.uniform(.06, .86, 40), sp.choice((-1, 1), 40)) if z < zt - .07], .013, O2, 6, 4)
        if on: shell("bh", T3(X, 0, Z), [(.328, zt - .055 * on), (.328, zt + .02)], [(.01, zt - .045 * on), (.01, zt + .025)], "hot", "hot", "hot", -8, 188, 34)
        u = ease((t - 1.7) / .9); br = breathe(t - 1.7, 2.6) * u; q = crew("s", T3(-.62, .15, 0) @ FACE @ E(0, 0, 22), pose(chest=(8 - 10 * u - 5 * br, 0, 0), head=(8 - 10 * u - 6 * br, 3, 6), hl=(.24, .20 + .12 * u, 1.16 - .14 * u), hr=(.14, -.32, .92 + .1 * u), el=(-.4, 1, 0), er=(-.4, -1, 0)), "hair"); f = q["head"] + V((.16, -.36, -.28)); P, r = [], []
        for g in G:
            v = (g[0] + t * .42) % 1; t0 = t - v / .42
            if t0 < .45 - .2: continue
            a = (g[1] - .5); P.append((X + a * (.40 + 2.4 * v) - .55 * v * v, -.15 - .5 * v * g[2], Z + .92 + 1.55 * v ** .85 + .04 * math.sin(t * 4 + g[3] * 9))); r.append((.034 + .046 * g[4]) * min(1, v * 8, (1 - v) * 7))
        S_ = [(P, r)]; S_.append(flow([(X - .1, -.4, Z + 1.25), (-.02, -.6, Z + 1.0), (-.12, -.66, 1.22), f], 16, t, .8, 7, .038, .05, on=.86 * seg(t, 1.2, 2.0))) if t > 1.2 else None; merge("o", O2, *S_)
        return dict(a=dict(fire=V((X, -.2, Z + zt)), can=V((X, -.36, Z + .5)), cr=V((X + .40, 0, Z + .4)), top=V((X, -.2, Z + 1.05)), o=V((X + .2, -.4, Z + 1.7)), head=q["head"], face=f))
    return loop(n, b, CJ5, a={}, amb=.24, sun=SUNR)
SHOTS = dict(a=s_a5, b=s_b5, c=s_c5, d=s_d5, e=s_e5, f=s_f5, g=s_g5, h=s_h5, i=s_i5, j=s_j5, k=s_k5)
if __name__ == "__main__": main(SHOTS)
