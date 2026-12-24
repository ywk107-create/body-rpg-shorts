"""MD117 정전협정(1953) 3D: 등불 켜진 회담장, 서류와 펜, 밤의 능선. 실존 인물·국기·부대 표시 없음(사람은 일반화한 모습), 건물·지형은 개략. 공용 부품은 assets_px_1950.
hall(마주 앉은 회담장)·empty(빈 회담장)·tents(들판의 천막과 목조 건물)·desk(서류·펜·등)·fork(갈림길에 선 사람)·docs(세 언어 협정문)·sign(서명하는 손, 연속)·ridge(밤 능선의 병사들)·wire(여름 들판의 철조망)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_truce.py <샷,…> out/px3_md117"""
from assets_px_1950 import *
SUIT = (dict(top="khaki", bot="khaki", boot="boot", hat="hair", hatc="hair"), dict(top="uni", bot="uni2", boot="boot", hat="hair", hatc="hair"), dict(top="blanket", bot="uni2", boot="boot", hat="hair", hatc="hair"), dict(top="canopy", bot="uni2", boot="boot", hat="hair", hatc="hair"))
def lampt(x, y, z, s=1.0):
    """갓 씌운 탁상 등"""
    r = empty(nm("lp"), (0, 0, 0)); fcyl(nm("la"), (0, 0, .02), .11, .04, "copper", "Z", r, 20); frod(nm("lb"), (0, 0, .03), (0, 0, .30), .014, "copper", r); fcyl(nm("lc"), (0, 0, .36), .17, .17, "winl", "Z", r, 24, .09); ftorus(nm("ld"), (0, 0, .275), .168, .008, "copper", r); r.scale = (s, s, s); r.location = (x, y, z); return r
def paper(x, y, z, yaw=0, w=.21, h=.297, lines_=9, c="paper", par=None, title_=True, sig=False):
    r = empty(nm("pa"), (0, 0, 0)); fbox(nm("pp"), (0, 0, 0), (w, h, .004), c, r, bevel=0); rn = random.Random(int(x * 91 + y * 57 + 3))
    if title_: fbox(nm("pt"), (0, h * .40, .003), (w * .5, .012, .002), "dark", r, bevel=0)
    for i in range(lines_): l = w * rn.uniform(.62, .80); fbox(nm("pl"), (-w * .40 + l / 2, h * (.30 - i * .62 / lines_), .003), (l, .0045, .002), "steel" if not sig else "dark", r, bevel=0)
    r.rotation_euler[2] = R(yaw); r.location = (x, y, z); r.parent = par; return r
def pen(p, q, par=None): p, q = V(p), V(q); frod(nm("pe"), p.lerp(q, .16), q, .0085, "dark", par, .0095, 14); frod(nm("pn"), p, p.lerp(q, .16), .0018, "mustard", par, .0085, 12); frod(nm("pg"), p.lerp(q, .52), p.lerp(q, .56), .0105, "mustard", par, None, 14)
def chair(x, y, yaw):
    r = empty(nm("ch"), (0, 0, 0)); fbox(nm("cs"), (0, 0, .45), (.42, .42, .05), "wood", r, bevel=.01); [frod(nm("cl"), (a * .18, b * .18, 0), (a * .18, b * .18, .45 if a > 0 else .98), .02, "wood", r) for a in (-1, 1) for b in (-1, 1)]; [fbox(nm("cb"), (-.19, 0, z), (.03, .36, .07), "wood", r, bevel=.005) for z in (.68, .80, .92)]; r.rotation_euler[2] = R(yaw); r.location = (x, y, 0)
def room(people=True):
    """목조 회담장: 안쪽 벽·창·긴 탁자. 카메라는 탁자 끝에서 안쪽을 본다"""
    fbox("fl", (0, 1, -.05), (9, 11, .1), "wood", bevel=0); [fbox(nm("fb"), (-4.4 + i * .30, 1, .004), (.02, 11, .012), "boot", bevel=0) for i in range(30)]; fbox("bw", (0, 5.2, 1.6), (9, .12, 3.4), "wall", bevel=0); fbox("lw", (-3.0, 1.5, 1.6), (.12, 8, 3.4), "wall", bevel=0); fbox("wa", (0, 5.12, .5), (9, .05, 1.0), "wood", bevel=0); fbox("wl", (-2.92, 1.5, .5), (.05, 8, 1.0), "wood", bevel=0)
    [fbox(nm("wr"), (0, 5.10, z), (9, .07, .06), "boot", bevel=0) for z in (1.02, 3.05)]; [fbox(nm("wr"), (-2.90, 1.5, z), (.07, 8, .06), "boot", bevel=0) for z in (1.02, 3.05)]; [fbox(nm("bm"), (0, y, 3.12), (6.2, .14, .16), "wood", bevel=0) for y in (.6, 2.3, 4.0)]
    for x in (-1.55, 1.55): fbox(nm("wd"), (x, 5.12, 1.95), (1.15, .05, 1.25), "dark", bevel=0); [fbox(nm("wm"), (x + q, 5.08, 1.95), (.06, .05, 1.3), "cream", bevel=0) for q in (-.58, 0, .58)]; [fbox(nm("wn"), (x, 5.08, 1.95 + q), (1.2, .05, .06), "cream", bevel=0) for q in (-.63, 0, .63)]
    fcyl("ck", (0, 5.08, 2.45), .26, .07, "cream", "Y", None, 32); ftorus("ck2", (0, 5.04, 2.45), .26, .025, "wood", rot=(R(90), 0, 0)); frod("ck3", (0, 5.0, 2.45), (-.10, 5.0, 2.57), .014, "dark"); frod("ck4", (0, 5.0, 2.45), (.0, 5.0, 2.66), .011, "dark")                                # 10시
    fbox("tb", (0, 1.6, .72), (1.35, 5.0, .06), "wood", bevel=.01); fbox("tc", (0, 1.6, .757), (1.28, 4.94, .02), "canopy2", bevel=0); fbox("td", (0, -.88, .60), (1.28, .03, .30), "canopy2", bevel=0); [fbox(nm("tl"), (a, b, .35), (.09, .09, .7), "wood", bevel=0) for a in (-.58, .58) for b in (-.75, 3.95)]
    rn = random.Random(4); [lampt(0, y, .77, 1.15) for y in (.35, 1.95, 3.45)]
    for i, y in enumerate((-.35, .75, 1.75, 2.8, 3.6)):
        for s in (-1, 1): paper(s * .36, y + rn.uniform(-.06, .06), .772, 90 * s + rn.uniform(-9, 9)); paper(s * .33, y + .27, .776, 90 * s + rn.uniform(-20, 20), .19, .26, 6); fcyl(nm("gl"), (s * .16, y - .22, .82), .032, .10, "glass", "Z", None, 12)
    for i, y in enumerate((.0, 1.1, 2.2, 3.3)):
        for s in (-1, 1):
            chair(s * 1.02, y, 180 if s > 0 else 0)
            if people: k = pose(pel=(0, 0, .56), hip=(4 + i, 0, 0), chest=(8 + 3 * (i % 2), 0, 0), head=(4 + 5 * (i % 2), 0, (-1) ** i * 8), fl=(.44, .12, .06), fr=(.42, -.12, .06), kl=(1, .1, .8), kr=(1, -.1, .8), hl=(.50, .15 - .06 * (i % 2), .82), hr=(.52, -.16, .82), el=(-.2, 1, -.6), er=(-.2, -1, -.6)); person(nm("d"), k, SUIT[(i % 2) if s < 0 else 2 + i % 2], (), M=T3(s * 1.02, y, 0) @ E(0, 0, 180 if s > 0 else 0), res=.016)
    return dict(sun=V((.72, -.55, .95)).normalized(), pow=2.9, amb=.26, cam=((.55, -4.3, 2.25), (-.05, 1.9, 1.10), 34), a=dict(hz=V((0, 90, 1.6)), l0=V((0, .35, 1.18)), l1=V((0, 1.95, 1.18)), l2=V((0, 3.45, 1.18)), ck=V((0, 5, 2.45))))
def s_hall(): return room(True)
def s_empty(): return room(False)
def tent(x, y, yaw, L_=5.5, w=3.6, h=2.7, c="canopy"):
    r = empty(nm("te"), (0, 0, 0)); n = 8; vs, fs = [], []
    for i in range(n + 1):
        q = -L_ / 2 + L_ * i / n; sg = .10 * math.sin(math.pi * (i % 4) / 4)
        vs += [(q, -w / 2 - .15, 0), (q, -w / 2, 1.35 - sg), (q, 0, h - sg * 1.3), (q, w / 2, 1.35 - sg), (q, w / 2 + .15, 0)]
    for i in range(n): fs += [(i * 5 + k, i * 5 + k + 1, i * 5 + 6 + k, i * 5 + 5 + k) for k in range(4)]
    fs += [(0, 1, 2, 3, 4), tuple(n * 5 + k for k in (4, 3, 2, 1, 0))]; F.link(nm("tt"), vs, fs, c, par=r); fbox(nm("tf"), (-L_ / 2 - .02, 0, .95), (.05, 1.0, 1.9), "dark", r, bevel=0)
    for i in range(4): q = -L_ / 2 + L_ * i / 3; [frod(nm("tr"), (q, s * w / 2, 1.35), (q, s * (w / 2 + 1.1), 0), .016, "cream", r, verts=5) for s in (-1, 1)]
    r.rotation_euler[2] = R(yaw); r.location = (x, y, 0); return r
def s_tents():
    """들판에 새로 선 회담장: 천막과 목조 건물, 흙길"""
    g = lambda x, y: (fb(np.asarray(x) * .5, np.asarray(y) * .5, 3, 3) - .5) * .16 + sm(50, 400, np.asarray(y, float)) * (6 + 60 * fb(np.asarray(x) * .008, np.asarray(y) * .008, 24, 5) ** 1.3); rd = lambda X, Y: np.abs(X - 1.2 - 2.2 * np.sin(Y * .07)) < 1.5
    ground(g, (-300, 300), (-12, 1000), (lambda X, Y: np.where(rd(X, Y), 3, np.where(fb(X * .3, Y * .3, 6, 3) > .54, 2, 0)), ("grass", "rock", "brick", "bag")), 420, 420, "gr", 2.4); scatter("f", g, spots(700, (-200, 200), (45, 420), lambda X, Y: fb(X * .03, Y * .03, 3, 2) > .47, 5), 7)
    rn = random.Random(3); tufts("tf", [(x, y, float(g(x, y))) for x, y in ((rn.uniform(-9, 10), rn.uniform(-7, 12)) for _ in range(1300)) if not rd(np.array(x), np.array(y))], .20, "grass", 6, 3); tent(-5.2, 8, 62); tent(-8.6, 14, 66, c="canopy2"); tent(9.6, 17, 112)
    r = empty("hu", (0, 0, 0)); fbox("h0", (0, 0, 1.45), (10, 5, 2.9), "cream", r, bevel=.03); F.link("h1", [(x, y, z) for x in (-5.4, 5.4) for y, z in ((-3.0, 2.75), (0, 4.6), (3.0, 2.75))], [(0, 1, 4, 3), (1, 2, 5, 4), (0, 3, 5, 2), (0, 2, 1), (3, 4, 5)], "slate" if False else "blanket", par=r); [fbox(nm("hw"), (-3.7 + i * 1.85, -2.53, 1.65), (1.0, .06, 1.1), "winl", r, bevel=0) for i in range(5) if i != 2]; [fbox(nm("hx"), (-3.7 + i * 1.85 + q, -2.57, 1.65), (.06, .05, 1.1), "wood", r, bevel=0) for i in range(5) if i != 2 for q in (-.5, 0, .5)]; fbox("hd", (0, -2.55, 1.1), (1.1, .06, 2.2), "wood", r, bevel=0); [fbox(nm("hb"), (0, -2.52, .3 + i * .29), (10, .02, .025), "wall", r, bevel=0) for i in range(9)]; fbox("hs", (0, -2.95, .12), (1.8, .8, .24), "wood", r); r.rotation_euler[2] = R(-10); r.location = (2.3, 16, 0)
    for i, (x, y, a, f, w) in enumerate(((.6, 3.6, 84, .1, 0), (1.5, 4.3, 88, .6, 1), (2.9, 9.5, 95, .3, 2))): person(nm("p"), walk(f, .28), {**SUIT[w], "hat": "cap", "hatc": SUIT[w]["top"]}, (), M=T3(x, y, float(g(x, y))) @ E(0, 0, a), res=.016)
    return dict(cam=((-.6, -7.2, 2.5), (1.0, 10, 2.15), 33), a=dict(hz=V((900, 5200, 2.5)), h=V((2.3, 13.4, 3.0))))
def s_desk():
    """등불 아래 협정문 초안과 펜"""
    fbox("tb", (0, .4, -.03), (3, 3, .06), "canopy2", bevel=0); paper(0, 0, .003, -7, .42, .594, 13); paper(.34, .22, .001, 14, .42, .594, 12, "cream"); paper(-.42, .30, .002, -22, .42, .594, 12, "cream"); pen((.10, -.16, .018), (.36, -.30, .034)); lampt(-.26, .74, 0, 1.5); fcyl("ik", (.40, .52, .05), .055, .10, "glass", "Z", None, 18); fcyl("ik2", (.40, .52, .115), .032, .035, "dark", "Z", None, 16); ftorus("st", (.16, .60, .03), .05, .012, "wood")
    fbox("fo", (-.52, -.18, .006), (.40, .56, .012), "bag", rot=(0, 0, .3), bevel=0); return dict(sun=V((.62, .15, .75)).normalized(), pow=2.8, amb=.26, cam=((.0, -1.18, 1.18), (.0, .06, .03), 42), a=dict(hz=V((0, 60, .2)), lp=V((-.26, .74, .53)), p=V((0, .05, 0))))
def s_fork():
    """갈림길 앞에 선 사람들: 두 갈래 길"""
    def rd(X, Y): y = np.clip(Y - 6, 0, 200); return np.minimum(np.abs(X - .16 * y - .012 * y ** 1.6), np.abs(X + .16 * y + .012 * y ** 1.6)) < 1.25 + .0 * Y
    g = lambda x, y: (fb(np.asarray(x) * .5, np.asarray(y) * .5, 3, 3) - .5) * .18 + sm(60, 420, np.asarray(y, float)) * (6 + 80 * fb(np.asarray(x) * .008, np.asarray(y) * .008, 25, 5) ** 1.3)
    ground(g, (-300, 300), (-12, 1000), (lambda X, Y: np.where(rd(X, Y), 3, np.where(fb(X * .3, Y * .3, 6, 3) > .54, 2, 0)), ("grass", "rock", "brick", "bag")), 480, 480, "gr", 2.4, 0, 6); scatter("f", g, spots(600, (-200, 200), (55, 420), lambda X, Y: fb(X * .03, Y * .03, 3, 2) > .47, 5), 7); rn = random.Random(3); tufts("tf", [(x, y, float(g(x, y))) for x, y in ((rn.uniform(-9, 9), rn.uniform(-6, 16)) for _ in range(1500)) if not rd(np.array(x), np.array(y))], .24, "grass", 6, 3)
    frod("po", (0, 9.2, 0), (0, 9.2, 2.7), .07, "wood"); [fbox(nm("sg"), (s * .62, 9.15, 2.35 - .0 * s), (1.2, .06, .34), "cream", rot=(0, s * .06, 0), bevel=.01) for s in (-1, 1)]; [F.link(nm("st"), [(s * 1.2, 9.12, 2.52), (s * 1.2, 9.12, 2.18), (s * 1.45, 9.12, 2.35), (s * 1.2, 9.18, 2.52), (s * 1.2, 9.18, 2.18), (s * 1.45, 9.18, 2.35)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)], "cream") for s in (-1, 1)]
    cl = dict(top="blanket", bot="khaki", boot="boot", hat="hair", hatc="hair"); [person(nm("p"), k, {**cl, "top": c}, (), M=T3(x, y, float(g(x, y))) @ E(0, 0, a), res=.013) for x, y, a, c, k in ((.05, -.2, 90, "blanket", pose(hl=(.03, .25, .85), hr=(.03, -.25, .85), head=(-2, 0, 0))), (-.95, 1.6, 97, "khaki", pose(hl=(.04, .25, .86), hr=(.12, -.22, .96), head=(4, 0, 12))), (1.0, 1.9, 84, "wall", pose(hl=(.10, .22, .92), hr=(.03, -.25, .86), head=(4, 0, -12))))]
    return dict(cam=((.05, -5.4, 2.25), (.0, 6, 1.85), 34), a=dict(hz=V((600, 5200, 2.25)), sl=V((-.9, 9.1, 2.4)), sr=V((.9, 9.1, 2.4))))
def s_docs():
    """나란히 놓인 세 권의 협정문"""
    fbox("tb", (0, .4, -.03), (3, 3, .06), "canopy2", bevel=0)
    for i, (x, y, a) in enumerate(((-.40, .10, 5), (0, -.02, 0), (.40, .10, -5))):
        for k in range(7): fbox(nm("sh"), (x + .003 * math.sin(k * 3), y + .003 * math.cos(k * 2), .004 + k * .006), (.35, .49, .005), "paper" if k % 2 else "cream", rot=(0, 0, R(a) + .01 * math.sin(k * 5)), bevel=0)
        paper(x, y, .050, a, .35, .49, 11); fbox(nm("rb"), (x - .165 * math.cos(R(a)), y - .165 * math.sin(R(a)), .054), (.022, .49, .008), ("mustard", "red", "teal")[i], rot=(0, 0, R(a)), bevel=0); pen((x + .08, y - .36, .012), (x - .12, y - .40, .02))
    lampt(0, .74, 0, 1.5); return dict(sun=V((.62, .10, .75)).normalized(), pow=2.8, amb=.26, cam=((.0, -1.30, 1.22), (.0, .08, .03), 40), a=dict(hz=V((0, 60, .2)), lp=V((0, .74, .53)), d0=V((-.40, .1, .05)), d1=V((0, 0, .05)), d2=V((.40, .1, .05))))
def s_sign(n=24):
    """서명란 위에서 움직이는 펜과 손"""
    fbox("tb", (0, .4, -.03), (3, 3, .06), "canopy2", bevel=0); paper(0, .02, .003, 0, .62, .84, 9, sig=False); fbox("sl", (.06, -.215, .008), (.34, .005, .002), "dark", bevel=0); lampt(-.42, .60, 0, 1.4); paper(.60, .30, .001, 12, .5, .7, 9, "cream"); W_ = dict(top="khaki", bot="khaki", boot="boot", hat="hair", hatc="hair"); hold = empty("hh", (0, 0, 0)); P0 = V((0, 0, .008)); pen((0, 0, .008), (.085, -.055, .165), hold)
    def fing(a, b, c, r0): frod(nm("fi"), a, b, r0, "skin", hold, r0 * .95, 12); fball(nm("fj"), b, r0 * .98, "skin", hold, seg=12); frod(nm("fk"), b, c, r0 * .95, "skin", hold, r0 * .78, 12); fball(nm("fe"), c, r0 * .80, "skin", hold, seg=12)
    fing((.115, -.060, .078), (.052, -.010, .088), (.018, -.013, .044), .0135); fing((.112, -.085, .062), (.050, -.046, .076), (.020, -.026, .034), .0135); fing((.118, -.105, .046), (.062, -.078, .055), (.038, -.050, .020), .0130); fing((.125, -.122, .030), (.078, -.104, .036), (.058, -.080, .012), .0115); fing((.150, -.045, .060), (.090, -.012, .056), (.034, -.030, .050), .0150)
    nets("palm", lambda p: smin(ell(p, T3(.150, -.092, .052) @ E(0, 12, -28), (.062, .048, .030)), cone(p, (.17, -.10, .05), (.26, -.155, .058), .030, .031), .03), (.06, -.22, -.01), (.32, .0, .12), "skin", .006); frod("cu", (.235, -.142, .056), (.275, -.168, .058), .042, "cream", None, .045, 22); nets("slv", lambda p: cone(p, (.27, -.165, .060), (.62, -.40, .090), .052, .078) + .006 * np.sin(p[..., 0] * 60 + p[..., 1] * 34) - .008 * vn(p * 22), (.18, -.52, -.03), (.74, -.06, .20), "khaki", .010)
    [setattr(bpy.data.objects[o], "parent", hold) for o in [o.name for o in bpy.data.objects] if o.startswith(("palm", "cu", "slv"))]
    def an(i): u = i / (n - 1); x = -.10 + .26 * u; y = -.196 + .020 * math.sin(u * 34) * (1 - .3 * u) + .006 * math.sin(u * 77); hold.location = (x, y, .0 + .004 * (math.sin(u * 50) > .85)); bpy.context.view_layer.update(); return dict(a=dict(nib=V((x, y, .008))))
    return dict(sun=V((.55, .25, .80)).normalized(), pow=2.8, amb=.26, cam=((.02, -.98, .72), (.04, -.13, .03), 50), a=dict(hz=V((0, 60, .2)), lp=V((-.42, .60, .5)), nib=P0), n=n, anim=an)
def s_ridge(two=True):
    """밤 능선: 참호 옆에 선 병사들 뒷모습과 겹겹의 산"""
    g = lambda x, y: (fb(np.asarray(x) * .7, np.asarray(y) * .7, 3, 3) - .5) * .28 - np.clip(np.asarray(y, float) - 1.6, 0, 60) * .62 + sm(90, 460, np.asarray(y, float)) * (34 + 110 * fb(np.asarray(x) * .009, np.asarray(y) * .009, 24, 5) ** 1.1); terrain(g, (-420, 420), (-9, 1300), 460, 460, px_=2.4); scatter("f", g, spots(900, (-260, 260), (70, 460), lambda X, Y: fb(X * .03, Y * .03, 3, 2) > .45, 5), 8)
    rn = random.Random(3); tufts("tf", [(x, y, float(g(x, y))) for x, y in ((rn.uniform(-7, 7), rn.uniform(-5, 2.4)) for _ in range(1200)) if not (-1.9 < x < 2.1 and -1.2 < y < .9)], .24, "grass", 6, 3)
    from assets_px_jipyeong import bagwall
    k = 0
    for r_ in range(2):
        for i in range(8): x = -1.75 + (i + .5 * (r_ % 2)) * .47; z = float(g(x, 1.05)) + .11 + r_ * .18; k += 1; M = T3(x, 1.05, z) @ E(3 * math.sin(k), 4 * math.sin(k * 1.7), 6 * math.sin(k * 2.9)); nets(nm("bg"), lambda p: rbox(p, M, (.25, .15, .095), .085) - .022 * vn(p * 9 + k) - .012 * vn(p * 26 + k), (x - .34, .76, z - .16), (x + .34, 1.34, z + .16), "bag", .022)
    KK = (pose(hl=(.22, .20, 1.02), hr=(.14, -.22, .96)), pose(hl=(.05, .26, .86), hr=(.05, -.26, .86), head=(-8, 0, 0)), pose(hl=(.36, .20, 1.02), hr=(.30, -.22, 1.02), hip=(10, 0, 0), chest=(8, 0, 0)))
    for i, (x, y, a, q) in enumerate(((-1.0, .15, 84, 0), (.0, -.15, 92, 1), (1.05, .2, 100, 2))): person(nm("s"), KK[q], GI, ("belt",) if i != 1 else ("belt", "pack"), M=T3(x, y, float(g(x, y))) @ E(0, 0, a), res=.013)
    frod("rr", (-1.42, .82, .05), (-1.30, 1.0, 1.05), .02, "gun"); return dict(cam=((.05, -5.4, 2.0), (.05, 6, 1.55), 35), a=dict(hz=V((900, 5200, 2.0)), f0=V((-60, 420, 52)), f1=V((70, 440, 56)), f2=V((10, 460, 60))))
def s_wire():
    """여름 들판의 낡은 철조망과 앉은 새"""
    g = lambda x, y: (fb(np.asarray(x) * .5, np.asarray(y) * .5, 3, 3) - .5) * .25 + sm(60, 460, np.asarray(y, float)) * (10 + 90 * fb(np.asarray(x) * .008, np.asarray(y) * .008, 26, 5) ** 1.2); terrain(g, (-400, 400), (-8, 1300), 440, 460, px_=2.4); scatter("f", g, spots(800, (-240, 240), (50, 460), lambda X, Y: fb(X * .03, Y * .03, 3, 2) > .47, 5), 7.5); rn = random.Random(3); tufts("tf", [(x, y, float(g(x, y))) for x, y in ((rn.uniform(-8, 8), rn.uniform(-4, 14)) for _ in range(1900))], .42, "grass", 7, 3)
    for i in range(70): x, y = rn.uniform(-4, 4), rn.uniform(-2.5, 8); z = float(g(x, y)); h = rn.uniform(.35, .6); frod(nm("fs"), (x, y, z), (x + .04, y, z + h), .008, "grass", verts=5); [fball(nm("fp"), (x + .04 + .035 * math.cos(q), y + .0, z + h + .035 * math.sin(q)), .026, ("cream", "mustard")[i % 3 == 0], None, seg=6) for q in (0, 1.57, 3.14, 4.71)]
    P = [(-3.6, 2.2), (-1.5, 1.5), (.75, 1.1), (3.0, 1.6), (5.4, 2.6)]
    for i, (x, y) in enumerate(P):
        z = float(g(x, y)); frod(nm("po"), (x, y, z - .2), (x + .05 * math.sin(i * 2), y, z + 1.65), .055, "wood", verts=9)
        if i: a = P[i - 1]; z0 = float(g(*a)); [[frod(nm("wi"), V((a[0], a[1], z0 + h)).lerp(V((x, y, z + h)), k / 8) - V((0, 0, .32 * (k / 8) * (1 - k / 8))), V((a[0], a[1], z0 + h)).lerp(V((x, y, z + h)), (k + 1) / 8) - V((0, 0, .32 * ((k + 1) / 8) * (1 - (k + 1) / 8))), .009, "rust", verts=5) for k in range(8)] for h in (.55, 1.0, 1.45)]; [[frod(nm("wb"), V((a[0], a[1], z0 + h)).lerp(V((x, y, z + h)), k / 8) + V((-.04, 0, .04 - .32 * (k / 8) * (1 - k / 8))), V((a[0], a[1], z0 + h)).lerp(V((x, y, z + h)), k / 8) + V((.04, 0, -.04 - .32 * (k / 8) * (1 - k / 8))), .008, "rust", verts=4) for k in range(1, 8)] for h in (.55, 1.0, 1.45)]
    x, y = P[2]; z = float(g(x, y)) + 1.70; fball("b0", (x + .03, y, z + .09), .085, "denim", None, (1.5, .9, .95), (0, R(-18), 0)); fball("b1", (x + .15, y, z + .19), .055, "denim", None); fball("b2", (x + .07, y - .02, z + .065), .070, "cream", None, (1.2, .9, .85)); frod("b3", (x + .19, y, z + .19), (x + .25, y, z + .18), .015, "mustard", None, .003, 8); fbox("b4", (x - .16, y, z + .05), (.20, .05, .02), "denim", rot=(0, .35, 0), bevel=0); fball("b5", (x + .17, y - .045, z + .20), .010, "dark", None, seg=6)
    return dict(cam=((.3, -3.7, 1.75), (.5, 6, 1.55), 35), a=dict(hz=V((900, 5200, 1.75)), b=V((x, y, z + .1))))
SH = dict(hall=s_hall, empty=s_empty, tents=s_tents, desk=s_desk, fork=s_fork, docs=s_docs, sign=s_sign, ridge=s_ridge, wire=s_wire)
if __name__ == "__main__":
    for k_, f_ in list(SH.items()): SH[k_] = (lambda f=f_: {"pow": 3.2, "amb": .22, **f()})
    main(SH, sun=V((1, -.50, .68)).normalized(), spp=40)
