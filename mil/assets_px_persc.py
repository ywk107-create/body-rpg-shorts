"""MD161 잠망경과 카메라 기둥 3D(공개된 원리만 그린 개략 그림. 실제 배치·치수·장치 모양 아님, 국기·함명·글자 없음). 앞 = +X, 카메라 = -Y 쪽
샷: a(허공을 잡는 손 + 켜지는 화면 52장, 뒤 12장은 손을 뻗기 직전) p(옛 잠망경 윤곽 한 장) b(관 속 거울 두 장 68) c(잠수함 → 단면으로 60) d(관이 빠진다 68) e(물 위로 솟는 카메라 기둥 68) f(큰 화면을 함께 보는 두 사람 68) k(화면 속 배 한 장) g(선체는 그대로 60) h(지휘실이 한 층 아래로 52) i(게임기 조종기 34)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_persc.py 샷,샷 px3/MD161 [장번호]"""
from assets_px_kslv import *
import px_ps_mat
S.M.update({k: c for k, (c, _) in px_ps_mat.NM.items()})
F = 15; SUNR = (.62, -1, .85); FACE = E(0, 0, -90); lerp = lambda a, b, u: a + (b - a) * u
def crew(nm, M, ps, hat="hair", top="xbl", **k): return person(nm, ps, dict(dict(hat=hat, hatc="xbl", top=top, bot=top, boot="boot"), **k), (), M=M)
def B(name, x0, x1, y0, y1, z0, z1, c, bev=.02): return bx(name, T3((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0) / 2, abs(y1 - y0) / 2, abs(z1 - z0) / 2), c, bev)
def side(name, P, y0, y1, c): n = len(P); return mesh(name, [(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P], [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], c)
LED = ("bgr", "bor", "brd", "scs")
# ---------------- 지휘실 ----------------
def room(x0=-2.0, x1=2.0, y=1.0, seed=1, floor=True, skip=(9, 9)):
    """어두운 지휘실 벽: 장비 선반·작은 화면·단추·배관(개략). skip=(x0,x1) 사이는 윗 장비를 비운다"""
    rn = random.Random(seed); w = .62; n = int(math.ceil((x1 - x0) / w)); led = {c: [] for c in LED}; B("wb", x0, x1, y + .02, y + .1, -1.2, 5.2, "wnv", 0)
    for i in range(n):
        a = x0 + i * w; b = a + w; c = (a + b) / 2
        B(f"lc{i}", a + .015, b - .015, y - .36, y, .02, .80, "con", .02); [B(f"ld{i}{k}", a + .06, b - .06, y - .385, y - .355, .10 + k * .23, .27 + k * .23, "wn2", .012) for k in range(3)]; [B(f"lh{i}{k}", c - .07, c + .07, y - .41, y - .38, .20 + k * .23, .222 + k * .23, "xgr", 0) for k in range(3)]
        B(f"ds{i}", a, b, y - .55, y, .80, .86, "cop", .02); B(f"de{i}", a, b, y - .565, y - .545, .79, .845, "xgr", 0); mesh(f"kb{i}", [(a + .05, y - .50, .875), (b - .05, y - .50, .875), (b - .05, y - .14, 1.0), (a + .05, y - .14, 1.0)], [(0, 1, 2, 3)], "con")
        for q in range(16): led[rn.choice(LED)].append((a + .09 + (q % 8) * .062, y - .44 + (q // 8) * .16, .905 + (q // 8) * .056))
        B(f"fr{i}", a + .01, a + .05, y - .16, y, 1.0, 2.62, "xgr", .01)
        if skip[0] < c < skip[1]: B(f"pn{i}", a + .05, b, y - .04, y, 1.0, 2.6, "wnv", 0); [B(f"pv{i}{k}", a + .10, b - .06, y - .06, y - .03, 1.1 + k * .09, 1.14 + k * .09, "wn2", 0) for k in range(16)]; continue
        for k in range(3):
            z = 1.04 + k * .52; B(f"rk{i}{k}", a + .06, b - .01, y - .13, y, z, z + .48, "wn2", .015); t = rn.choice("svkks" if k else "sskv")
            if t == "s": B(f"sm{i}{k}", a + .11, b - .06, y - .15, y - .12, z + .10, z + .43, "ctb", .01); B(f"sc{i}{k}", a + .14, b - .09, y - .158, y - .148, z + .13, z + .40, "scs", 0); [led[rn.choice(LED)].append((a + .13 + q * .06, y - .135, z + .05)) for q in range(6)]
            if t == "v": [B(f"vt{i}{k}{q}", a + .11, b - .06, y - .142, y - .12, z + .07 + q * .055, z + .095 + q * .055, "con", 0) for q in range(7)]
            if t == "k": [rod(f"kn{i}{k}{q}", (a + .15 + (q % 3) * .15, y - .13, z + .14 + (q // 3) * .19), (a + .15 + (q % 3) * .15, y - .19, z + .14 + (q // 3) * .19), .036, "xgr", None, 12) for q in range(6)]; [led[rn.choice(LED)].append((a + .15 + (q % 3) * .15, y - .135, z + .235 + (q // 3) * .19)) for q in range(6)]
    [dots("le" + c, P, .013, c, 6, 4) for c, P in led.items()]
    for k, (z, c, r) in enumerate(((2.74, "xgr", .07), (2.90, "cop", .05), (3.02, "brd", .035), (3.13, "xgr", .05))): rod(f"pp{k}", (x0, y - .16, z), (x1, y - .16, z), r, c, None, 14); [lathe(f"pc{k}{i}", T3(x0 + .4 + i * .85 + k * .17, y - .16, z) @ E(0, 90, 0), [(r, -.035), (r * 1.4, -.03), (r * 1.4, .03), (r, .035)], "xgr", 14) for i in range(int((x1 - x0) / .85))]
    rod("dc", (x0, y - .32, 3.42), (x1, y - .32, 3.42), .20, "cop", None, 22); [lathe(f"dk{i}", T3(x0 + .5 + i * .8, y - .32, 3.42) @ E(0, 90, 0), [(.20, -.04), (.235, -.03), (.235, .03), (.20, .04)], "xgr", 20) for i in range(int((x1 - x0) / .8))]
    [B(f"lp{x}", x - .3, x + .3, y - .62, y - .46, 2.62, 2.68, "xgr", .02) or B(f"lq{x}", x - .26, x + .26, y - .60, y - .48, 2.60, 2.625, "lampo", 0) for x in ((x0 + x1) / 2 - .9, (x0 + x1) / 2 + .9)]
    if floor: [bx(f"fl{i}{j}", T3(x0 + .2 + i * .4, y - .2 - j * .4, -.03), (.194, .194, .03), "cop", .012) for i in range(int((x1 - x0) / .4)) for j in range(9)]
def monitor(nm, M, w, h):
    """큰 화면: 테두리 + scr(도트 쪽에서 그림을 넣는다). 네 귀 앵커"""
    bx(nm + "b", M @ T3(0, .05, 0), (w / 2 + .06, .05, h / 2 + .06), "ctb", .03); bx(nm + "r", M @ T3(0, .012, 0), (w / 2 + .025, .02, h / 2 + .025), "ct2", .01); mesh(nm + "s", [tuple(M @ V((sx * w / 2, -.012, sz * h / 2))) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))], [(0, 1, 2, 3)], "scr"); dots(nm + "l", [tuple(M @ V((w / 2 - .02 - k * .05, -.012, -h / 2 - .035))) for k in range(3)], .010, "bgr", 6, 4)
    return {f"s{k}": M @ V((sx * w / 2, -.012, sz * h / 2)) for k, (sx, sz) in enumerate(((-1, 1), (1, 1), (1, -1), (-1, -1)))}
# ---------------- a: 허공을 잡는 손 ----------------
CA = ((.35, -5.7, 1.62), (.12, 0, 1.47), 47); MA = T3(-.52, -.10, 0) @ E(0, 0, -20)
def ps_a(t):
    r = ease((t + .75) / .85); g = ease((t - .16) / .16); l = ease((t - .30) / .30) * (1 - ease((t - 1.05) / .40)); dn = ease((t - 1.0) / .35); s = ease((t - 1.72) / .22); w = math.sin(t * 13) * l * .03; q = 1 - .85 * dn
    x = .05 + .47 * r * q + .05 * l; y = lerp(.27, lerp(.21, .07, g), r * q); z = lerp(.84, 1.27, r) - .22 * dn * (1 - s) - .16 * l; x = lerp(x, .22, s); y = lerp(y, .37, s); z = lerp(z, 1.34 + .02 * math.sin(t * 6), s); dy = .10 * dn * (1 - s)
    return pose(pel=(.10 * l, 0, .93), chest=(3 + 8 * r * q + 24 * l - 9 * s, 0, 2 * w * 30), head=(2 - 2 * r + 16 * dn * (1 - s) - 10 * s, 5 * s, -14 * dn * (1 - s) + 6 * s), hl=(x, y + dy, z + w), hr=(x, -y - dy, z - w), el=(-.5, 1, -.3), er=(-.5, -1, -.3), fl=(.10 * r + .10 * l, .11, .09), fr=(-.06 * r, -.11, .09), gl=(.6 + .4 * r, 0, -.4 + .6 * s), gr=(.6 + .4 * r, 0, -.4 + .6 * s))
def s_a(n=64):
    """0~51: 손을 뻗어 허공을 잡고 휘청 → 화면이 켜지자 놀란다. 52~63: 손을 뻗기 직전 0.8초(마지막 장면 끝)"""
    room(-2.2, 2.2, 1.05, 3, True, (.2, 1.6)); a = monitor("mo", T3(.72, .20, 1.50) @ E(0, 0, -20), 1.02, .84); rod("ma", (.80, .42, 1.6), (.95, .95, 1.75), .05, "xgr"); rod("mb", (.74, .28, 1.0), (.78, .5, .86), .05, "xgr")
    def b(p, i): t = i / F if i < 52 else (i - 64) / F; q = crew("s", MA, ps_a(t)); return dict(a=dict(hd=q["head"], hl=q["hl"], hr=q["hr"], md=(q["hl"] + q["hr"]) / 2))
    return loop(n, b, CA, a=a, amb=.30, sun=SUNR)
def oldscope(M, z0=.98, z1=4.6, r=.12):
    """옛 잠망경: 긴 관 + 눈대 + 접는 손잡이. M의 -X쪽에 사람이 선다"""
    P = lambda *p: M @ V(p); rod("ot", P(0, 0, z0), P(0, 0, z1), r, "brass", None, 26); lathe("ob", M @ T3(0, 0, z0), [(.02, -.06), (r * 1.35, -.05), (r * 1.6, .02), (r * 1.6, .52), (r * 1.2, .60), (r, .62)], "hu2", 30); rod("oe", P(-r * 1.3, 0, z0 + .37), P(-r * 1.3 - .11, 0, z0 + .37), .07, "ctb", .085, 18)
    for s in (-1, 1): rod(f"oh{s}", P(0, s * r * 1.5, z0 + .22), P(-.02, s * (r + .23), z0 + .20), .034, "xgr", None, 12); rod(f"og{s}", P(-.02, s * (r + .11), z0 + .205), P(-.02, s * (r + .26), z0 + .198), .046, "ctb", None, 12)
def s_p(): oldscope(MA @ T3(.60, 0, -.34)); return dict(cam=CA, a={}, amb=.3, sun=SUNR)
# ---------------- b: 거울 두 장 ----------------
CB = ((0, -12, 2.42), (0, 0, 2.42), 63); ZS = 2.95; ZU, ZD = 3.48, 1.34; XT = -.12
def ship(nm, M, k=1.0, det=True):
    """작은 화물선(상상). 길이 약 9, 물높이 z=0"""
    M = M @ Matrix.Scale(k, 4); P = lambda *p: tuple(M @ V(p)); H_ = [(-4.4, -.5), (4.0, -.5), (5.0, 1.5), (3.6, 1.35), (3.4, 1.05), (-3.0, 1.05), (-3.1, 1.3), (-4.6, 1.3)]; n = len(H_)
    mesh(nm + "h", [P(x, -.95, z) for x, z in H_] + [P(x, .95, z) for x, z in H_], [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], "red"); b = lambda t, x0, x1, y, z0, z1, c, e=.03: bx(nm + t, M @ T3((x0 + x1) / 2, 0, (z0 + z1) / 2), ((x1 - x0) / 2, y, (z1 - z0) / 2), c, e)
    b("w", -4.3, 4.2, .97, .70, .80, "xwh", 0); b("c", -4.0, -1.9, .80, 1.25, 2.5, "xwh"); b("c2", -3.7, -2.1, .85, 2.5, 3.2, "xwh"); b("r", -3.8, -2.0, .92, 3.2, 3.3, "xgr", 0); b("f", -3.75, -3.15, .3, 3.3, 4.1, "xor"); b("ft", -3.75, -3.15, .31, 3.9, 4.12, "gun", 0); [b(f"g{q}", -3.5 + q * .42, -3.2 + q * .42, .87, 2.72, 3.02, "lns", 0) for q in range(3)]; [b(f"p{q}", -3.8 + q * .5, -3.55 + q * .5, .82, 1.75, 2.0, "gun", 0) for q in range(4)]
    for q in range(5): b(f"x{q}", -1.5 + q * .98, -.60 + q * .98, .8, 1.05, 1.62, ("teal", "mustard", "blue", "xor", "teal")[q]); b(f"y{q}", -1.5 + q * .98, -.60 + q * .98, .8, 1.64, 2.16, ("blue", "teal", "mustard", "blue", "brick")[q]) if q < 4 else 0
    rod(nm + "m", P(3.9, 0, 1.3), P(3.9, 0, 3.0), .06 * k, "xgr"); return {"fun": M @ V((-3.45, 0, 4.2)), "br": M @ V((-2.9, 0, 2.9))}
def s_b(n=68):
    """물 위의 배 → 위 거울 → 아래 거울 → 눈"""
    r = .20; gutter("tb", [(XT, 0, z) for z in np.linspace(ZD - .30, ZU + .26, 30)], r, "brass", "hu2", "hsc", .80, 14, 150); lathe("tc", T3(XT, 0, ZU + .26), [(.215, -.03), (.215, .03), (.14, .09), (.01, .10)], "brass", 26); lathe("tn", T3(XT, 0, ZD - .30), [(.01, -.06), (.24, -.05), (.24, .03), (.20, .03)], "hu2", 26)
    [lathe(f"tr{z}", T3(XT, 0, z), [(.20, -.03), (.235, -.025), (.235, .025), (.20, .03)], "hu2", 26) for z in (1.72, 2.16, 2.80, 3.16)]
    rod("wi", (XT - .16, 0, ZU), (XT - .34, 0, ZU), .15, "hu2", .17, 22); rod("wj", (XT - .335, 0, ZU), (XT - .35, 0, ZU), .135, "lns", None, 22); rod("ey", (XT + .16, 0, ZD), (XT + .36, 0, ZD), .10, "hu2", .085, 20); rod("ez", (XT + .34, 0, ZD), (XT + .40, 0, ZD), .10, "ctb", .11, 20)
    for k, z in ((0, ZU), (1, ZD)): M = T3(XT, -.06, z) @ E(0, 45, 0); bx(f"mi{k}", M, (.025, .11, .235), "mir", .004); bx(f"mk{k}", M @ T3(.04 * (1 if k == 0 else -1), .0, 0), (.016, .12, .245), "xor", .004)
    for s in (-1, 1): rod(f"hd{s}", (XT + .05, -s * .2, ZD - .13), (XT + .07, -s * .44, ZD - .15), .04, "ctb", None, 12)
    X = np.linspace(-2.6, 2.6, 40); z = lambda x: 2.32 - .028 * x * x                                       # 선체 단면(위가 둥근 벽)
    for e, (x0, x1) in enumerate(((-2.6, XT - .23), (XT + .23, 2.6))): q = np.linspace(x0, x1, 24); side(f"hu{e}", [(x, z(x)) for x in q] + [(x, z(x) - .15) for x in q[::-1]], -.02, 1.6, "hsc"); side(f"ht{e}", [(x, z(x) + .05) for x in q] + [(x, z(x)) for x in q[::-1]], -.03, 1.6, "hub")
    B("w0", -2.7, 2.7, 1.55, 1.7, -1.2, 2.3, "wnv", 0); rn = random.Random(4); [B(f"wp{i}", -2.62 + i * .66, -2.62 + i * .66 + .62, 1.48, 1.56, .95, 2.06, "wn2", .02) for i in range(8)]; [B(f"wq{i}", -2.62 + i * .66, -2.62 + i * .66 + .62, 1.10, 1.56, .0, .82, "con", .02) for i in range(8)]; [B(f"wt{i}", -2.62 + i * .66, -2.62 + i * .66 + .64, 1.0, 1.56, .82, .88, "cop", .01) for i in range(8)]; [B(f"ws{i}", -2.50 + i * .66, -2.12 + i * .66, 1.45, 1.49, 1.35, 1.75, "scs" if i % 3 else "ctb", .01) for i in range(8)]
    for c in LED: dots("wl" + c, [(rn.uniform(-2, 2), 1.45, rn.choice((1.06, 1.14, 1.22))) for _ in range(22)], .022, c, 6, 4)
    for k, zz in enumerate((1.98, 1.86)): rod(f"wr{k}", (-2.6, 1.3, zz), (2.6, 1.3, zz), .05, ("xgr", "brd")[k], None, 12)
    [bx(f"fl{i}{j}", T3(-2.5 + i * .5, .1 + j * .5, -.04), (.24, .24, .04), "cop", .015) for i in range(11) for j in range(-1, 3)]; B("fe", -2.7, 2.7, -.68, -.62, -.12, .0, "mustard", 0); [B(f"ub{i}", -2.6 + i * .7, -2.05 + i * .7, -.5, 1.2, -.95, -.2, "con", .03) for i in range(8)]; rod("up", (-2.7, -.52, -.42), (2.7, -.52, -.42), .07, "xgr", None, 14)
    a = ship("sh", T3(-1.33, 1.0, ZS - .02), .085); MP = T3(XT + .93, .02, 0) @ E(0, 0, 172)
    def b(p, i): t = i / F; u = .5 + .5 * math.sin(t * 2.2); q = crew("s", MP, reach(pose(chest=(10 + 1.5 * u, 0, 0), head=(-6, 0, 0)), MP, hl=V((XT + .09, -.40, ZD - .15)), hr=V((XT + .09, .40, ZD - .15)))); return dict(a=dict(hd=q["head"]))
    return loop(n, b, CB, a=dict(a, m0=V((XT, -.12, ZU)), m1=V((XT, -.12, ZD)), wn=V((XT - .36, -.12, ZU)), ey=V((XT + .40, -.12, ZD)), sf=V((0, 0, ZS)), sh=V((-1.33, 1, ZS + .1)), hull=V((1.2, 0, 2.3)), fun=a["fun"]), amb=.30, sun=SUNR)
from assets_px_doll import reach
# ---------------- 잠수함 단면(c·d·g) ----------------
RH = 1.6; TH = .13; XC0, XC1 = -3.3, 3.3; DK = (.18, -1.05); XX = E(0, 90, 0); SX0, SX1, SZ = -1.0, 1.0, 3.10; XO = .02
def hull_ends():
    pr = lambda a, b, n, f: [(f(x), x) for x in np.linspace(a, b, n)]; bow = lambda x: RH * math.sqrt(max(0, 1 - ((x - 3.3) / 2.6) ** 2)); st_ = lambda x: RH * (1 - (max(0, -6.4 - x) / 5.2) ** 1.8 * .90)
    lathe("hb", XX, pr(XC1, 5.899, 18, bow), "hub", 56); lathe("hs", XX, pr(-11.6, XC0, 26, st_), "hub", 56)
    for x in (-10.2, -9, -7.8, -6.6, -5.4, -4.3, 3.9, 4.7): q = bow(x) if x > 0 else st_(x); lathe(f"hq{x}", XX, [(q + .004, x - .025), (q + .018, x), (q + .004, x + .025)], "hu2", 56)
    for a in (0, 90, 180, 270): bx(f"tf{a}", T3(-10.6, 0, 0) @ E(a, 0, 0) @ T3(0, 0, 1.0), (.50, .05, .85), "hub", .02)
    for a in range(0, 360, 60): bx(f"pr{a}", T3(-11.7, 0, 0) @ E(a, 0, 0) @ T3(0, 0, .40) @ E(0, 0, 35), (.05, .17, .38), "brass", .02)
    for x in (XC0, XC1): lathe(f"cp{x}", XX, [(.01, x), (RH, x)], "wnv", 40)
def inside(new=False):
    shell("hm", XX, [(RH, XC0), (RH, XC1)], [(RH - TH, XC0), (RH - TH, XC1)], "hub", "wn2", "hsc", 0, 180, 60); q = RH + .035; shell("hn", XX, [(q, XC0), (q, XC1)], [(RH, XC0), (RH, XC1)], "hub", "hub", "hub", 0, 180, 60); ri = RH - TH
    for i in range(11): x = XC0 + .3 + i * .6; shell(f"ri{i}", XX, [(ri, x - .035), (ri, x + .035)], [(ri - .07, x - .035), (ri - .07, x + .035)], "cop", "cop", "cop", 0, 180, 40)
    for k, z in enumerate(DK): w = math.sqrt(ri ** 2 - z * z); B(f"dk{k}", XC0, XC1, 0, w, z - .06, z, "cop", 0); B(f"dq{k}", XC0, XC1, -.03, .0, z - .07, z, "mustard", 0)
    for k, (x, z0, z1) in enumerate(((-1.75, DK[0], 1.45), (1.75, DK[0], 1.45), (-2.2, DK[1], DK[0]), (.9, DK[1], DK[0]))): B(f"bh{k}", x - .04, x + .04, .0, .9, z0, z1 - .06, "cop", 0)
    rn = random.Random(8); led = {c: [] for c in LED}
    for i in range(6):                                                                                      # 위층 지휘실 장비
        x = -1.62 + i * .55; y = .72; B(f"cs{i}", x, x + .50, y, y + .3, DK[0], DK[0] + .36, "con", .02); B(f"ct{i}", x, x + .50, y - .10, y + .2, DK[0] + .36, DK[0] + .40, "cop", .01); B(f"cm{i}", x + .05, x + .45, y + .05, y + .10, DK[0] + .46, DK[0] + .80, "ctb", .01); B(f"cz{i}", x + .08, x + .42, y + .035, y + .05, DK[0] + .49, DK[0] + .77, "scs", 0); [led[rn.choice(LED)].append((x + .06 + q * .08, y - .11, DK[0] + .38)) for q in range(5)]
    [dots("lz" + c, P, .02, c, 6, 4) for c, P in led.items()]; rod("cp1", (XC0, .35, 1.28), (XC1, .35, 1.28), .045, "xgr", None, 10); rod("cp2", (XC0, .5, 1.18), (XC1, .5, 1.18), .035, "brd", None, 10)
    for k in range(2): B(f"bu{k}", 1.05, 2.9, .5, 1.0, DK[1] + .18 + k * .45, DK[1] + .23 + k * .45, "xgr", 0); B(f"bm{k}", 1.1, 2.85, .5, .95, DK[1] + .23 + k * .45, DK[1] + .32 + k * .45, ("blanket", "teal")[k], .03); B(f"bp{k}", 1.12, 1.4, .5, .9, DK[1] + .32 + k * .45, DK[1] + .40 + k * .45, "xwh", .03)
    B("tb", -1.5, -.5, .35, .8, DK[1] + .40, DK[1] + .45, "wood", .01); [rod(f"tl{s}", (-1 + s * .4, .5, DK[1]), (-1 + s * .4, .5, DK[1] + .4), .03, "xgr") for s in (-1, 1)]; [B(f"lk{k}", .02 + k * .28, .27 + k * .28, .85, 1.1, DK[1], DK[1] + .95, "rmf", .02) for k in range(3)]
    lathe("ge", T3(-2.75, .5, DK[1]), [(.02, 0), (.36, 0), (.38, .08), (.38, .70), (.26, .85), (.02, .88)], "teal", 26); lathe("gw", T3(-2.75, .5, DK[1]), [(.385, .22), (.41, .24), (.41, .5), (.385, .52)], "brass", 26); [rod(f"tq{k}", (1.95 + k * .45, .5, DK[0]), (1.95 + k * .45, .5, 1.1 - .15 * k), .16, ("xgr", "teal", "xgr")[k], None, 20) for k in range(3)]; [B(f"rk{k}", -3.2 + k * .48, -2.8 + k * .48, .5, .8, DK[0], DK[0] + .9, "wn2", .02) for k in range(3)]
def sail_cut(gaps):
    """탑 단면: 뒤쪽 반(y>0)만 + 잘린 옆모습. 물이 드나드는 겉껍데기라 선체(주황)와 다른 색"""
    n = 30; e = lambda k: (lambda a: ((SX0 + SX1) / 2 + (SX1 - SX0) / 2 * math.copysign(abs(math.cos(a)) ** .55, math.cos(a)), .34 * math.sin(a) ** .8))(math.pi * k / n); P = [e(k) for k in range(n + 1)]; z0 = 1.50
    mesh("so", [(x, y, z) for z in (z0, SZ) for x, y in P], [(k, k + 1, k + n + 2, k + n + 1) for k in range(n)], "hub", True); mesh("si", [(x * .95 + .0, y * .9, z) for z in (z0, SZ - .02) for x, y in P], [(k, k + 1, k + n + 2, k + n + 1) for k in range(n)], "hu2", True); mesh("st", [(x, y, SZ) for x, y in P], [tuple(range(n + 1))], "hub")
    [B(f"sr{k}", SX0 + .05, SX1 - .05, .22, .30, z0 + .25 + k * .42, z0 + .29 + k * .42, "cop", 0) for k in range(4)]; [B(f"sv{k}", SX0 + .35 + k * .43, SX0 + .39 + k * .43, .22, .30, z0, SZ - .05, "cop", 0) for k in range(4)]
    B("sf", SX1 - .07, SX1, -.03, .03, z0, SZ, "mst", 0); B("sb", SX0, SX0 + .07, -.03, .03, z0, SZ, "mst", 0); g = [SX0] + [v for a, b in gaps for v in (a, b)] + [SX1]; [B(f"sg{k}", g[k], g[k + 1], -.03, .03, SZ - .07, SZ, "mst", 0) for k in range(0, len(g), 2)]; side("sl", [(SX1, 1.55), (SX1 + .55, 1.55), (SX1 + .25, 1.66), (SX1 + .08, 1.86), (SX1, 2.1)], -.03, .1, "hub")
def small(nm, x, y, z, ps, rz=0, k=.52, **kw): return crew(nm, T3(x, y, z) @ E(0, 0, rz) @ Matrix.Scale(k, 4), ps, **kw)
def tube_old():
    rod("ot", (XO, 0, .62), (XO, 0, 3.95), .115, "brass", None, 26); [lathe(f"or{z}", T3(XO, 0, z), [(.115, -.03), (.145, -.02), (.145, .02), (.115, .03)], "hu2", 24) for z in (1.15, 1.9, 2.4, 2.9, 3.4)]; lathe("oh", T3(XO, 0, 3.95), [(.115, -.02), (.15, .0), (.15, .30), (.08, .38), (.01, .39)], "brass", 26); B("ow", XO - .17, XO + .02, -.16, -.10, 4.02, 4.20, "lns", .01); lathe("ob", T3(XO, 0, .50), [(.01, -.03), (.17, -.02), (.18, .02), (.18, .30), (.13, .38)], "hu2", 26); rod("oe", (XO + .15, -.04, .74), (XO + .26, -.04, .74), .06, "ctb", .07, 16); [rod(f"og{s}", (XO, s * .16, .62), (XO + .04, s * .30, .60), .035, "ctb", None, 10) for s in (-1, 1)]
def sub_old():
    hull_ends(); inside(); sail_cut([(XO - .2, XO + .2)])
    M = lambda x, y, z, rz: T3(x, y, z) @ E(0, 0, rz) @ Matrix.Scale(.52, 4); m1 = M(XO + .54, .0, DK[0], 178); crew("p1", m1, reach(pose(chest=(8, 0, 0), head=(-2, 0, 0)), m1, hl=V((XO + .06, -.22, .62)), hr=V((XO + .06, .22, .62)))); small("p2", -1.1, .3, DK[0], pose(hl=(.30, .22, 1.05), hr=(.30, -.22, 1.05)), 60); small("p3", -.2, .2, DK[1], pose(hl=(.1, .3, .9)), -70, hat="cap"); small("p4", 2.45, .2, DK[0], pose(hr=(.3, -.2, 1.1)), -120)
CLO = ((-.05, -16.5, 1.10), (-.05, 0, 1.10), 62); FAR = ((-2.9, -54, 3.0), (-2.9, 0, .7), 62)
def cmix(a, b, u): return (tuple(lerp(x, y, u) for x, y in zip(a[0], b[0])), tuple(lerp(x, y, u) for x, y in zip(a[1], b[1])), lerp(a[2], b[2], u))
SA = dict(cr=V((-1.0, -.05, DK[0] + .55)), ex=V((XO, -.12, 3.55)), top=V((XO, -.12, 4.2)), bot=V((XO, -.12, .55)), hl=V((XO, -.05, RH - .06)), ws=V((0, 0, 3.42)), sail=V((SX0 + .1, -.05, 2.5)), sl=V((-3.2, 0, RH)), sr=V((3.2, 0, RH)), rl=V((-1.72, 0, DK[0])), rr=V((1.72, 0, DK[0])), rt=V((-1.72, 0, 1.44)), ru=V((1.72, 0, 1.44)))
def s_c(n=60):
    """잠수함 전체 → 단면으로 다가감"""
    sub_old(); tube_old()
    def an(i): t = i / F; c = cmix(FAR, CLO, ease((t - .25) / 1.25)); c = c if t < 1.5 else ((c[0][0] + .08 * (t - 1.5), c[0][1] + .35 * (t - 1.5), c[0][2]), c[1], c[2]); return dict(cam=c, a=dict(SA))
    return dict(cam=FAR, n=n, anim=an, amb=.32, sun=SUNR)
def s_d(n=68):
    """관이 쑥 빠지고 구멍이 닫힌다"""
    sub_old()
    with Grp() as g: tube_old()
    with Grp() as hole: B("ho", -.135, .135, -.05, .02, RH - TH - .01, RH + .04, "gun", 0)
    def an(i):
        t = i / F; u = max(0, t - .55); z = .06 * math.sin(t * 40) * (t < .55) * (t > .2) + 6.5 * (u / 1.15) ** 2.2; g.set(T3(0, 0, min(z, 9))); c = 1 - ease((t - 1.95) / .28); hole.set(T3(XO, 0, 0) @ Matrix.Diagonal((max(c, .001), 1, 1, 1))); hole.show(c > .01); k = t * .12; return dict(cam=((CLO[0][0], CLO[0][1] + 1.35 * ease((t - 2.1) / 2.2), 1.10), (CLO[1][0], 0, 1.10), 62), a=dict(SA, tp=V((XO, -.12, 4.2 + z)), tb=V((XO, -.12, .55 + z))))
    return dict(cam=CLO, n=n, anim=an, amb=.32, sun=SUNR)
XM = (-.42, .34)
def head(nm, M, r=.15, h=.46):
    """카메라 기둥 머리: 원통 + 유리창 둘. -Y를 본다"""
    lathe(nm + "a", M, [(.01, h + .05), (r * .80, h + .045), (r, h), (r, .05), (r * .9, 0), (.01, 0)], "mst", 34); lathe(nm + "b", M @ T3(0, 0, h * .20), [(r, -.018), (r * 1.10, -.012), (r * 1.10, .012), (r, .018)], "hu2", 34); lathe(nm + "c", M @ T3(0, 0, h * .97), [(r, -.018), (r * 1.10, -.012), (r * 1.10, .012), (r, .018)], "hu2", 34)
    bx(nm + "w", M @ T3(0, -r * .86, h * .60), (r * .66, r * .22, h * .27), "ctb", r * .12); bx(nm + "g", M @ T3(0, -r * 1.04, h * .67), (r * .50, r * .08, h * .13), "lns", r * .08); bx(nm + "g2", M @ T3(-r * .18, -r * 1.04, h * .43), (r * .30, r * .08, h * .065), "bor", r * .05); rod(nm + "g3", M @ V((r * .34, -r * 1.0, h * .43)), M @ V((r * .34, -r * 1.13, h * .43)), r * .13, "brd", None, 12)
def s_g(n=60):
    """새 기둥은 탑 안에서만 오르내린다: 내려와도 선체 앞에서 멈춘다"""
    hull_ends(); inside(); sail_cut([(x + s * .17, x + s * .17 + 0) if 0 else (x - .17, x + .17) for x in XM]); small("p1", .55, .1, DK[0], pose(hl=(.30, .2, 1.1), hr=(.30, -.2, 1.1), head=(-14, 0, 0)), 168); small("p2", -1.1, .3, DK[0], pose(hl=(.30, .22, 1.05), hr=(.30, -.22, 1.05)), 60); small("p3", -.2, .2, DK[1], pose(hl=(.1, .3, .9)), -70, hat="cap"); small("p4", 2.45, .2, DK[0], pose(hr=(.3, -.2, 1.1)), -120)
    for k, x in enumerate(XM): lathe(f"tk{k}", T3(x, 0, 0), [(.01, 1.74), (.20, 1.74), (.20, 1.84), (.15, 1.86), (.15, 2.24), (.18, 2.25), (.18, 2.33), (.10, 2.33)], "hu2", 28); dots(f"tb{k}", [(x + .175 * math.cos(R(a)), .175 * math.sin(R(a)), 1.85) for a in range(0, 360, 45)], .022, "xgr", 6, 4)
    G = []
    for k, x in enumerate(XM):
        with Grp() as g: rod(f"ms{k}", (0, 0, 0), (0, 0, 1), .095, "mst", None, 24)
        with Grp() as h: head(f"mh{k}", T3(x, 0, 3.55))
        G.append((x, g, h))
    def an(i):
        t = i / F; d = [-1.10 * ease((t - .35 - .12 * k) / .75) + 1.10 * ease((t - 2.05 - .14 * k) / .8) for k in (0, 1)]; [(h.set(T3(0, 0, z)), g.set(T3(x, 0, 1.88) @ Matrix.Diagonal((1, 1, 1.70 + z, 1)))) for (x, g, h), z in zip(G, d)]; c = 2.6 * ease((t - .3) / 1.0) - 2.6 * ease((t - 2.0) / 1.0); return dict(cam=((-.05, -16.5 + c, 1.10 + .10 * c), (-.05, 0, 1.10 + .14 * c), 62), a=dict(SA, m0=V((XM[0], -.2, 3.85 + d[0])), m1=V((XM[1], -.2, 3.85 + d[1])), b0=V((XM[0], -.2, 1.74)), b1=V((XM[1], -.2, 1.74)), h0=V((XM[0], -.02, RH)), h1=V((XM[1], -.02, RH))))
    return dict(cam=CLO, n=n, anim=an, amb=.32, sun=SUNR)
# ---------------- e: 물 위로 솟는 카메라 기둥 ----------------
CE = ((1.6, -10.2, .62), (.02, 0, -.10), 62)
def s_e(n=68):
    """물속 탑 꼭대기에서 기둥 둘이 솟아 물 밖으로 나와 둘러본다. 물낯 z=0"""
    f = lambda p: np.maximum((np.sqrt((np.abs(p[..., 0]) / 1.35) ** 4 + (np.abs(p[..., 1]) / .46) ** 2.4) - 1) * .40, p[..., 2] + 1.30); nets("sa", f, (-1.4, -.5, -3.4), (1.4, .5, -1.25), "hub", .05); lathe("hu", T3(0, 0, -4.9) @ XX, [(1.9, -9), (1.9, 9)], "hub", 50)
    [B(f"ln{k}", -.98, .98, -.475, -.44, -1.75 - k * .55, -1.72 - k * .55, "hu2", 0) for k in range(3)]; [B(f"lv{k}", -.9 + k * .6, -.87 + k * .6, -.475, -.44, -3.3, -1.36, "hu2", 0) for k in range(4)]; B("pl1", -.4, .65, .4, 1.5, -2.55, -2.45, "hub", .03)
    for x in (-.50, .42): lathe(f"cl{x}", T3(x, 0, -1.30), [(.30, 0), (.30, .05), (.24, .08), (.22, .08)], "hu2", 30); dots(f"cd{x}", [(x + .27 * math.cos(R(a)), .27 * math.sin(R(a)), -1.23) for a in range(0, 360, 40)], .022, "xgr", 6, 4)
    rod("an", (1.02, 0, -1.3), (1.02, 0, .55), .035, "xgr", .02); G = []; 
    for k, x in enumerate((-.50, .42)):
        with Grp() as g: rod(f"mr{k}", (0, 0, -2.5), (0, 0, .02), .15, "mst", None, 30); [lathe(f"mq{k}{z}", T3(0, 0, z), [(.15, -.03), (.178, -.02), (.178, .02), (.15, .03)], "hu2", 28) for z in (-.95, -.45)]
        with Grp() as h: head(f"he{k}", T3(0, 0, 0), .24, .74)
        G.append((x, g, h))
    def an(i):
        t = i / F; a = {}
        for k, (x, g, h) in enumerate(G):
            u = (t - .15 - .32 * k) / .85; z = -2.10 + (2.42 - .28 * k) * (1 - (1 - max(0, min(1, u))) ** 3) + (.05 * math.sin((t - 1) * 9) * math.exp(-(t - 1) * 3) if t > 1 else 0); w = (-22 + 50 * ease((t - 1.35) / .8) - 58 * ease((t - 2.6) / 1.0)) if k == 0 else (28 - 60 * ease((t - 1.7) / .9) + 54 * ease((t - 3.0) / 1.0)); g.set(T3(x, 0, z)); h.set(T3(x, 0, z) @ E(0, 0, w)); a[f"h{k}"] = V((x, -.1, z + .42)); a[f"t{k}"] = V((x, -.1, z + .78)); a[f"w{k}"] = V((x, -.24, 0)); a[f"b{k}"] = V((x, -.1, z)); a[f"g{k}"] = T3(x, 0, z) @ E(0, 0, w) @ V((0, -.27, .5))
        c = ((1.6 - .35 * t, -10.2 + .25 * t, .62), CE[1], 62); return dict(cam=c, a=dict(a, hz=HZ(c), wl=V((0, -.2, 0)), sl=V((-1.1, -.3, -1.7))))
    return dict(cam=CE, n=n, anim=an, amb=.30, sun=SUNR)
# ---------------- f·i: 큰 화면 ----------------
CF = ((0, -5.3, 1.60), (0, 0, 1.56), 48); MW, MH = 1.92, 1.20
def big(): room(-2.2, 2.2, 1.35, 6, False, (-1.3, 1.3)); return monitor("mo", T3(0, .9, 1.76), MW, MH)
def s_f(n=68):
    """두 사람이 한 화면을 함께 본다"""
    a = big(); B("dsk", -1.5, 1.5, .1, .8, .60, .68, "cop", .02); [B(f"dkk{k}", -1.4 + k * .72, -.75 + k * .72, .12, .16, .0, .58, "con", .02) for k in range(4)]
    def b(p, i):
        t = i / F; s = math.sin(t * 2.4); pt = ease((t - 2.15) / .3); q = crew("s1", T3(-.52, -.35, -.62) @ E(0, 0, 84), pose(chest=(4, 0, 0), head=(-8 + 1.5 * s, 3 * s, -10), hl=(.2, .3, 1.0), hr=(.25, -.25, 1.05)), nape=-.19); r = crew("s2", T3(.56, -.30, -.60) @ E(0, 0, 98), pose(chest=(4 + 3 * pt, 0, 0), head=(-8 - 1.5 * s, -3 * s, 12), hl=(.2 + .30 * pt, .28 - .1 * pt, 1.0 + .62 * pt + .02 * s * pt), hr=(.2, -.3, .95), el=(-.3, 1, 0), gl=(.5, 0, .6)), "cap", nape=-.19); return dict(a=dict(h1=q["head"], h2=r["head"], pt=r["hl"]))
    return loop(n, b, CF, a=a, amb=.30, sun=SUNR)
def s_k():
    """화면 속 배 한 장"""
    c = ((3.5, -32, 2.6), (.2, 0, 2.2), 44); a = ship("sh", E(0, 0, 0), 1.0); return dict(cam=c, a=dict(a, hz=HZ(c), wl=V((0, -1, 0)), bw=V((5, 0, 1.4)), st=V((-4.5, 0, 1))), amb=.3, sun=SUNR)
def pad():
    """게임기 조종기(상표 없는 일반 모양): 앞면 = +Z, 위쪽 = +Y"""
    f = lambda p: smin(smin(rbox(p, T3(0, .01, 0), (.20, .085, .036), .034), cone(p, (-.165, .015, -.030), (-.225, -.155, -.034), .066, .048), .03), cone(p, (.165, .015, -.030), (.225, -.155, -.034), .066, .048), .03); nets("pd", f, (-.31, -.23, -.09), (.31, .13, .08), "ctb", .0075)
    for x, y in ((-.150, .035), (.075, -.045)): lathe(f"wl{x}", T3(x, y, .030), [(.050, 0), (.054, .012), (.044, .016), (.036, .008), (.01, .006)], "ct2", 28)
    for c, x, y in (("bor", 0, 1), ("brd", 1, 0), ("bgr", 0, -1), ("bbl", -1, 0)): lathe("bt" + c, T3(.155 + x * .037, .040 + y * .037, .034), [(.021, 0), (.021, .016), (.015, .022), (.01, .023), (.001, .023)], c, 18)
    bx("dp", T3(-.075, -.045, .038), (.034, .011, .010), "ct2", .004); bx("dq", T3(-.075, -.045, .038), (.011, .034, .010), "ct2", .004); lathe("lg", T3(0, .045, .032), [(.020, 0), (.020, .008), (.012, .010), (.001, .010)], "xgr", 20); [lathe(f"lo{s}", T3(s * .045, .02, .032), [(.010, 0), (.010, .008), (.001, .009)], "ct2", 12) for s in (-1, 1)]; [rod(f"sb{s}", (s * .09, .10, .0), (s * .19, .085, .0), .020, "ct2", None, 12) for s in (-1, 1)]
def stick(nm): rod(nm + "a", (0, 0, 0), (0, 0, .040), .015, "ct2", None, 14); lathe(nm + "b", T3(0, 0, .036), [(.012, 0), (.034, .004), (.036, .014), (.028, .020), (.018, .015), (.001, .014)], "ctb", 24)
def mitt(s):
    """장갑손: 조종기 손잡이를 감싼 둥근 주먹 + 소매"""
    c = (s * .275, -.105, -.050); f = lambda p: smin(smin(ell(p, T3(*c) @ E(0, 0, -s * 12), (.085, .115, .075)), cone(p, (s * .215, .005, -.055), (s * .150, .055, -.050), .036, .030), .03), cone(p, (s * .235, -.06, -.06), (s * .150, -.02, -.055), .036, .030), .03) + .004 * vn(p / .05); nets(f"mt{s}", f, (min(s * .10, s * .36), -.24, -.14), (max(s * .10, s * .36), .11, .07), "skind", .0075)
    g = lambda p: cone(p, (s * .275, -.185, -.045), (s * .46, -.62, -.16), .082, .125) + .010 * vn(p / .045); nets(f"sv{s}", g, (min(s * .15, s * .62), -.78, -.32), (max(s * .15, s * .62), -.10, .10), "xbl", .014); M = T3(s * .272, -.178, -.043) @ E(90 - 14, 0, s * 23); lathe(f"cf{s}", M, [(.080, -.022), (.096, -.018), (.096, .022), (.080, .026)], "xbl", 26)
def thumb(nm, s): nets(nm, lambda p: smin(cone(p, (0, 0, .066), (s * .055, -.030, .060), .029, .031), cone(p, (s * .055, -.030, .060), (s * .105, -.075, .010), .031, .040), .02), (-.05 if s > 0 else -.16, -.13, -.04), (.16 if s > 0 else .05, .05, .11), "skind", .0065)
def s_i(n=34):
    """앞: 조종기를 쥔 장갑손이 막대를 민다 / 뒤: 큰 화면이 따라 돈다"""
    a = big(); MP = T3(.0, -2.95, 1.235) @ E(52, 0, 0) @ Matrix.Scale(1.0, 4)
    with Grp() as g0: pad(); [mitt(s) for s in (-1, 1)]
    G = []
    for nm, x, y, s in (("L", -.150, .035, -1), ("R", .075, -.045, 1)):
        with Grp() as g: stick("st" + nm); thumb("th" + nm, s)
        G.append((g, x, y, s))
    def an(i):
        t = i / F; k = ease((t - .30) / .22) - 1.75 * ease((t - 1.25) / .25) + .75 * ease((t - 1.95) / .2); M = MP @ T3(0, .006 * math.sin(t * 5), 0) @ E(0, 5 * k, -2.5 * k); g0.set(M); [g.set(M @ T3(x, y, .034) @ E(-6 * math.sin(t * 6) * .5, 24 * (k if s > 0 else .25 * math.sin(t * 5)), 0)) for g, x, y, s in G]; return dict(cam=((.10 - .06 * t, -5.3 + .08 * t, 1.60), CF[1], 48), a=dict(a, pd=M @ V((.155, .04, .05)), st=M @ V((.075, -.045, .10)), pc=M @ V((0, 0, .03))))
    return dict(cam=CF, n=n, anim=an, amb=.30, sun=SUNR)
# ---------------- h: 앞에서 본 단면, 지휘실이 한 층 내려간다 ----------------
CH = ((0, -14.0, .55), (0, 0, .55), 78)
def s_h(n=52):
    """둥근 선체를 앞에서 자른 단면: 위층은 둥근 벽 때문에 좁고, 한 층 아래는 넓다"""
    Y = E(90, 0, 0); ri = RH - TH; lathe("rg", Y, [(RH + .035, 0), (RH + .035, -2.4)], "hub", 80); lathe("rf", Y, [(ri, -.0), (RH, .0)], "hsc", 80); lathe("ro", Y, [(RH, .0), (RH + .035, .0)], "hub", 80); lathe("rn", Y, [(ri, 0), (ri, -1.5)], "wn2", 80); lathe("rb", Y, [(.01, -1.5), (ri, -1.5)], "wnv", 60); lathe("rr", Y, [(ri, -.5), (ri - .07, -.5), (ri - .07, -.6), (ri, -.6)], "cop", 70)
    for k, z in enumerate((.32, -.66)): w = math.sqrt(ri ** 2 - z * z) - .01; B(f"dk{k}", -w, w, .02, 1.5, z - .06, z, "cop", 0); B(f"dq{k}", -w, w, .0, .03, z - .07, z, "mustard", 0)
    for s in (-1, 1): rod(f"pa{s}", (s * .95, .3, .92), (s * .95, 1.5, .92), .07, ("brd", "xgr")[s > 0], None, 14); rod(f"pb{s}", (s * 1.12, .3, .62), (s * 1.12, 1.5, .62), .09, ("xgr", "teal")[s > 0], None, 14)
    [B(f"tk{k}", -.9 + k * .62, -.4 + k * .62, .4, 1.2, -1.25 + .06 * abs(k - 1), -.76, ("teal", "xgr", "teal")[k], .06) for k in range(3)]
    side("sa", [(-.19, 1.55), (.19, 1.55), (.17, 2.5), (.10, 2.62), (-.10, 2.62), (-.17, 2.5)], .3, 1.6, "hub"); [B(f"pl{s}", s * .15, s * .85, .7, 1.0, 2.05, 2.12, "hub", .02) for s in (-1, 1)]
    for k, x in enumerate((-.07, .08)): rod(f"m{k}", (x, .5 + k * .5, 2.6), (x, .5 + k * .5, 2.9), .045, "mst"); head(f"mh{k}", T3(x, .5 + k * .5, 2.88), .065, .2)
    H0, W0, W1 = .84, .70, 1.27
    with Grp() as pl: B("fl", -1, 1, -.10, .55, -.04, .0, "rmf", 0); B("ce", -1, 1, -.10, .55, H0, H0 + .04, "rmf", 0); B("bk", -1, 1, .55, .58, 0, H0, "wn2", 0)
    with Grp() as fr_: B("f1", -1, 1, -.13, -.10, -.05, .0, "lampo", 0); B("f2", -1, 1, -.13, -.10, H0, H0 + .05, "lampo", 0)
    WL = []
    for s in (-1, 1):
        with Grp() as g: B(f"wa{s}", -.03, .03, -.13, .55, -.05, H0 + .05, "rmf", 0); B(f"wc{s}", -.035, .035, -.135, -.10, -.05, H0 + .05, "lampo", 0)
        with Grp() as c: B(f"co{s}", -.17, .17, .16, .5, 0, .26, "con", .02); B(f"cc{s}", -.18, .18, .10, .5, .26, .29, "cop", .01); B(f"cb{s}", -.16, .16, .36, .40, .33, .60, "ctb", .01); B(f"cs{s}", -.135, .135, .35, .362, .355, .575, "scs", 0); dots(f"cl{s}", [(-.13 + q * .052, .095, .275) for q in range(6)], .014, "bor", 6, 4)
        WL.append((s, g, c))
    with Grp() as mid: B("mb", -.36, .36, .50, .54, .36, .76, "ctb", .02); 
    a_ = [(-.335, .74), (.335, .74), (.335, .38), (-.335, .38)]; mesh("mid", [(x, .49, z) for x, z in a_], [(0, 1, 2, 3)], "scr"); ms = bpy.data.objects["mid"] if "mid" in bpy.data.objects else None
    NEW = []
    for s in (-1, 1):
        with Grp() as c: B(f"nc{s}", -.17, .17, .16, .5, 0, .26, "con", .02); B(f"nd{s}", -.18, .18, .10, .5, .26, .29, "cop", .01); B(f"nb{s}", -.16, .16, .36, .40, .33, .60, "ctb", .01); B(f"ns{s}", -.135, .135, .35, .362, .355, .575, "scs", 0)
        NEW.append((s, c))
    PP_ = []
    for k, (x, hat, rz) in enumerate(((-.17, "hair", 60), (.20, "cap", 120), (-.55, "cap", 70), (.60, "hair", 110))):
        with Grp() as g: crew(f"q{k}", E(0, 0, rz - 120 if k % 2 == 0 else rz - 240) @ Matrix.Scale(.36, 4), pose(hl=(.2, .26, 1.0), hr=(.2, -.26, 1.0)), hat)
        PP_.append((x, g))
    Z0, Z1 = .40, -.58
    def an(i):
        t = i / F; u = max(0, min(1, (t - .55) / .50)); d = u * u; bo = -.05 * math.sin((t - 1.05) * 16) * math.exp(-(t - 1.05) * 6) if t > 1.05 else 0; sh = .012 * math.sin(t * 70) if .3 < t < .55 else 0; z = lerp(Z0, Z1, d) + abs(bo); e = ease((t - 1.25) / .45); w = lerp(W0, W1, e) + .04 * math.sin(max(0, t - 1.7) * 14) * math.exp(-max(0, t - 1.7) * 6) * (t > 1.7); T_ = T3(sh, 0, z); pl.set(T_ @ Matrix.Diagonal((w, 1, 1, 1))); fr_.set(T_ @ Matrix.Diagonal((w, 1, 1, 1)))
        for s, g, c in WL: g.set(T_ @ T3(s * w, 0, 0)); c.set(T_ @ T3(s * (w - .20), 0, 0))
        mid.set(T_ @ T3(0, 0, .01)); ms.matrix_world = T_ @ T3(0, 0, .01)
        for s, c in NEW: q = ease((t - 1.55) / .2); c.set(T_ @ T3(s * .72, 0, 0) @ Matrix.Diagonal((1, 1, max(q, .001), 1))); c.show(q > .01)
        for k, (x, g) in enumerate(PP_): q = 1 if k < 2 else ease((t - 1.75 - .1 * k) / .18); x_ = lerp(x, x * 1.5, e) if k < 2 else x * 1.55; j = abs(math.sin(min(1, max(0, (t - 1.02) / .3)) * pi)) * .10; g.set(T_ @ T3(x_, -.0, j + .02 * abs(math.sin(t * 5 + k)) * (t > 2)) @ Matrix.Scale(max(q, .001), 4)); g.show(q > .01)
        return dict(cam=((0, -14.0, .55), (0, 0, .55), 78), a={"ws": V((0, 0, 2.74))} | {f"s{k}": T_ @ V((x, .48, zz + .01)) for k, (x, zz) in enumerate(a_)} | dict(rm=V((0, -.1, z + H0 / 2)), l=V((-w, -.1, z + .4)), r=V((w, -.1, z + .4)), up=V((-.78, 0, 1.24)), ur=V((.78, 0, 1.24)), old=V((0, 0, Z0 + .42)), z0=V((-W0, -.1, Z0)), z1=V((W0, -.1, Z0 + H0)), cor=V((-1.05, 0, 1.0))))
    return dict(cam=CH, n=n, anim=an, amb=.32, sun=SUNR)
SHOTS = dict(a=s_a, p=s_p, b=s_b, c=s_c, d=s_d, e=s_e, f=s_f, k=s_k, g=s_g, h=s_h, i=s_i)
if __name__ == "__main__": main(SHOTS)
