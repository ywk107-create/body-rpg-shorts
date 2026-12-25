"""MD126 DMZ 평화의 길 3D: 새벽 동해 해안 철책 옆길을 걷는 여행자들(walk)·모래밭을 걷는 뒷모습(sand)·길 입구에 선 사람들(gate). 철책·풍경은 개략(실제 위치·시설 아님).
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_coast.py <샷> out/MD126/px3 [장 번호,…]"""
from assets_px_land import *
CYC, ST = 12, .34; STEP = 2 * ST * .482 / .6 / CYC   # .482 = 캐릭터의 짧은 다리 보폭
P1 = dict(nape=-.19, top="red", bot="denim", boot="khaki", hat="bucket", hatc="khaki", cuff=.96, shaft=.20, cargo=False, pack="teal", strap="gun", hem=.10)
P2 = dict(nape=-.19, top="teal", bot="boot", boot="wood", hat="bun", hatc="mustard", cuff=.96, shaft=.20, cargo=False, pack="mustard", strap="gun", hem=.08)
P3 = dict(nape=-.19, top="blue", bot="khaki", boot="boot", hat="cap", hatc="denim", cuff=.92, shaft=.24, cargo=True, pack="red", strap="gun", hem=.10)
P4 = dict(nape=-.19, top="mustard", bot="denim", boot="boot", hat="beanie", hatc="red", cuff=.94, shaft=.24, cargo=False, pack="blue", strap="gun", hem=.10)
def gc(x, y):
    """걷는 길(y 0) → 철책(y 1.5) → 바위 둔덕 → 바다(y 7 뒤는 물 밑)"""
    x, y = np.asarray(x, float), np.asarray(y, float); e = np.clip((np.abs(y) - .7) / .8, 0, 1); return (fb(x * .7, y * .7, 4) - .5) * .34 * e + (fb(x * 4, y * 4, 8, 2) - .5) * .05 - np.clip(y - 2.2, 0, 40) * .20 + .25 * e * (fb(x * .3, y * .3, 5) - .4)
def wires(name, segs, r, c):
    """가는 철사 여러 가닥을 한 메시로"""
    vs, fs = [], []
    for a, b in segs:
        a, b = V(a), V(b); d = (b - a).normalized(); u = d.cross(V((0, 1, 0)) if abs(d.y) < .9 else V((1, 0, 0))).normalized() * r; w = d.cross(u); i = len(vs)
        for p in (a, b): vs += [p + u, p + w, p - u, p - w]
        fs += [(i + k, i + (k + 1) % 4, i + 4 + (k + 1) % 4, i + 4 + k) for k in range(4)]
    return mesh(name, vs, fs, c)
def fence(x0, x1, y, g, h=2.0, sd=0, cell=.19):
    n = int((x1 - x0) / 2.2)
    for i in range(n + 1): x = x0 + i * 2.2; z = g(x, y); rod(f"fp{sd}{i}", (x, y, z - .2), (x, y, z + h), .034, "steel"); rod(f"fq{sd}{i}", (x, y, z + h), (x, y - .26, z + h + .30), .022, "steel"); nets(f"fc{sd}{i}", lambda p, x=x, z=z: rbox(p, T3(x, y, z), (.12, .12, .07), .02) - .01 * vn(p / .05), (x - .18, y - .18, z - .1), (x + .18, y + .18, z + .12), "rock", .02)
    for i in range(n):
        x = x0 + i * 2.2; za, zb = g(x, y) + .10, g(x + 2.2, y) + .10; S_ = []; zz = lambda q: za + (zb - za) * (q - x) / 2.2; m_ = int((h - .2) / cell); w = 2.2
        for k in range(-m_, int(w / cell) + 1):
            for s in (1, -1):
                a, b = max(0, -k if s > 0 else 0), m_; p, q = (x + k * cell, 0), (x + (k + m_) * cell, m_ * cell)
                if s < 0: p, q = (x + k * cell, m_ * cell), (x + (k + m_) * cell, 0)
                u0, u1 = max(0, (x - p[0]) / (q[0] - p[0])), min(1, (x + w - p[0]) / (q[0] - p[0]))
                if u1 > u0: A_, B_ = [(p[0] + (q[0] - p[0]) * u, y, p[1] + (q[1] - p[1]) * u) for u in (u0, u1)]; S_.append(((A_[0], y, zz(A_[0]) + A_[2]), (B_[0], y, zz(B_[0]) + B_[2])))
        wires(f"fm{sd}{i}", S_, .0055, "web"); rod(f"ft{sd}{i}", (x, y, za + h - .14), (x + w, y, zb + h - .14), .016, "steel")
        W_ = []
        for l, (dy, dz) in enumerate(((-.08, .08), (-.17, .18), (-.26, .28))):
            pts = [(x + w * u, y + dy, zz(x + w * u) + h - .10 + dz - .03 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 9)]; W_ += list(zip(pts, pts[1:])); W_ += [((a[0], a[1], a[2] - .025), (a[0] + .02, a[1], a[2] + .025)) for a in pts]
        wires(f"fb{sd}{i}", W_, .007, "gun")
def poles(q, k, i, z=0.0):
    """등산 스틱 한 쌍: 손(반환 hl·hr)에서 땅(z)까지"""
    for s, h in ((1, "hl"), (-1, "hr")): p = q[h]; rod(f"pl{k}{s}", p + V((.02, 0, .06)), p + V((-.10 - .10 * math.sin(6.2832 * i / CYC) * s, .02 * s, z - .01 - p.z)), .010, "steel", verts=5); rod(f"pg{k}{s}", p + V((.025, 0, .10)), p + V((.01, 0, -.04)), .016, "gun", verts=6)
def hikers(i, who, x0=0.0):
    out = []
    for j, (dx, y, ph, w, load, pl) in enumerate(who):
        fr = (i + ph) % CYC; x = x0 + i * STEP + dx
        def mk():
            k = walk(fr / CYC, ST, .11, 3, 0, .24, load, True)
            if pl: sw = math.cos(6.2832 * (fr / CYC - .03)); k.update(hl=(.26 - .16 * sw, .29, 1.02), hr=(.26 + .16 * sw, -.29, 1.02), gl=(1, 0, -.1), gr=(1, 0, -.1), pl=(0, 1, 0), pr=(0, -1, 0), grip=.95)
            return person(f"h{j}", k, w, ("daypack",) + (("scarf",) if j == 1 else ()), res=.0105 if j < 2 else .012)
        q = cached((j, fr), T3(x, y, float(gc(x, y)) * .3), mk); pl and poles(q, j, i, float(gc(x, y)) * .3); out.append(q)
    return out
def scatter(x0, x1, g, seed=3, ys=((.75, 1.4), (1.7, 3.4), (-3.0, -.85))):
    rn = random.Random(seed)
    for k in range(4): tufts(f"tf{k}", [(X, Y, g(X, Y)) for X, Y in ((rn.uniform(x0, x1), rn.uniform(*rn.choice(ys))) for _ in range(90))], (.12, .20, .28, .16)[k], ("grass", "khaki", "khaki", "uni2")[k], 9, k, (.45, 0))
    for i in range(26): X, Y = rn.uniform(x0, x1), rn.uniform(*rn.choice(ys)); stone(X, Y, g(X, Y) + .01, rn.uniform(.05, .20), i)
def sea(z): bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, z)); o = bpy.context.object; o.name = "seaplane"; o.data.materials.append(m("water"))
def s_walk():
    sea(-1.2)
    n = 104; L_ = n * STEP; g = lambda x, y: float(gc(x, y)); ground(gc, (-22, L_ + 24), (-7, 26), nx=420, ny=170, cx=L_ / 2, cy=1); fence(-7.7, L_ + 9, 1.5, g); scatter(-8, L_ + 8, g)
    rn = random.Random(7); [stone(-8 + i * 1.15 + rn.uniform(-.4, .4), rn.uniform(4.6, 7.0), g(0, 5.6) + .1, rn.uniform(.35, .95), 300 + i) for i in range(int((L_ + 18) / 1.15))]
    who = [(0, 0, 0, P1, .10, True), (-1.42, .34, 4, P2, .05, False), (-2.95, -.05, 8, P3, .10, True), (-4.3, .3, 2, P4, .1, False)]
    def b(f, i): q = hikers(i, who); x = i * STEP; u = i / n; return dict(cam=((x + 2.35, -4.3, 1.28), (x - .62, .3, 1.16), 41), a=dict(head=q[0]["head"], hz=V((x, 90000, 1.28)), shore=V((x, 8.5, -1.2)), fen=V((x + .6, 1.5, 1.5))))
    return loop(n, b, ((2.35, -4.3, 1.28), (-.62, .3, 1.16), 41))
def gs2(x, y):
    """모래밭: 왼쪽(+y) 철책 둔덕, 오른쪽(-y)으로 갈수록 바다로 낮아짐"""
    x, y = np.asarray(x, float), np.asarray(y, float); return (fb(x * .8, y * .8, 4) - .5) * .16 + (fb(x * 5, y * 5, 8, 2) - .5) * .045 - np.clip(-y - 1.0, 0, 60) * .085 + np.clip(y - 1.2, 0, 3) * .16
def s_sand():
    """뒤에서 따라가는 모래밭 길. 지나간 자리에 발자국이 남는다(68장)"""
    sea(-.62)
    n = 68; L_ = n * STEP; g = lambda x, y: float(gs2(x, y)); ground(gs2, (-14, 90), (-26, 16), nx=420, ny=220, cx=L_ / 2, cy=0, px_=1.9); fence(-6, L_ + 34, 2.5, g, 2.1, 1); scatter(-5, L_ + 26, g, 5, ((1.5, 2.3), (1.4, 2.4), (2.8, 5)))
    rn = random.Random(7); [stone(6 + i * 2.1, -5.4 - i * .5 + rn.uniform(-1, 1), -.5, rn.uniform(.2, .8), 300 + i) for i in range(14)]
    who = [(0, -.15, 0, P2, .05, False), (.95, .98, 5, P1, .10, True), (2.7, -.72, 9, P4, .1, False)]; dents = []
    for j, (dx, y, ph, *_ ) in enumerate(who):
        for k in range(-14, int(L_ / (CYC * STEP)) * 2 + 4):
            c = (k * CYC / 2 - ph) ; s = 1 if k % 2 == 0 else -1; x = c * STEP + dx + ST * .482; t = c
            if x < -5: continue
            yy = y + s * .12; z = g(x, yy); vs = [(x + .145 * math.cos(a) * (1 if math.cos(a) > 0 else .85), yy + .074 * math.sin(a) + .012 * s * math.cos(a), z + .012) for a in np.linspace(0, 6.2832, 13)[:-1]]; o = mesh(f"dn{j}{k}", vs, [tuple(range(12))], "wood"); rim = nets(f"dr{j}{k}", lambda p, x=x, yy=yy, z=z: np.abs(np.hypot((p[..., 0] - x) / 1.0, (p[..., 1] - yy) * 1.95) - .158) * .6 + np.abs(p[..., 2] - z - .010) * .7 - .014, (x - .22, yy - .13, z - .03), (x + .22, yy + .13, z + .05), "soil", .012); dents.append((t, o, rim))
    def b(f, i):
        for t, o, r_ in dents:
            for o_ in (o, r_):
                if o_: o_.hide_render = i < t + 2
        out = []
        for j, (dx, y, ph, w, load, pl) in enumerate(who):
            fr = (i + ph) % CYC; x = i * STEP + dx
            def mk():
                k = walk(fr / CYC, ST, .11, 3, 0, .24, load, True)
                if pl: sw = math.cos(6.2832 * (fr / CYC - .03)); k.update(hl=(.26 - .16 * sw, .29, 1.02), hr=(.26 + .16 * sw, -.29, 1.02), gl=(1, 0, -.1), gr=(1, 0, -.1), pl=(0, 1, 0), pr=(0, -1, 0), grip=.95)
                return person(f"h{j}", k, w, ("daypack",) + (("scarf",) if j == 0 else ()), res=.0105)
            q = cached((j, fr), T3(x, y, g(x, y) - .01), mk); pl and poles(q, j, i, g(x, y)); out.append(q)
        x = i * STEP; return dict(cam=((x - 3.9, -1.35, 1.75), (x + 1.2, .22, .92), 40), a=dict(hz=V((x + 90000, 27000, 1.75)), sea=V((x + 6, -9, -.75)), fen=V((x + 3.2, 2.5, 1.9))), )
    return loop(n, b, ((-3.9, -1.35, 1.75), (1.2, .22, .92), 40), sun=V((.55, -.9, .50)).normalized())
def s_gate():
    """길 입구: 나무 문과 안내판 앞에 선 세 사람(24장 반복)"""
    sea(-1.2)
    g = lambda x, y: float(gc(x, y)); ground(gc, (-22, 24), (-7, 26), nx=360, ny=170, cy=1); fence(-7.7, 9, 2.4, g); scatter(-6, 7, g, 8, ((1.2, 2.2), (2.6, 4), (-3, -1.0))); [stone(-8 + i * 1.3, 5.5 + .8 * math.sin(i * 2.1), -.6, .4 + .3 * abs(math.sin(i * 1.7)), 300 + i) for i in range(14)]
    for x in (-1.75, 1.75): log((x, 1.05, -.2), (x, 1.05, 2.72), .085, int(x * 10) + 40)
    log((-2.2, 1.05, 2.62), (2.2, 1.05, 2.66), .085, 5); log((-2.0, 1.05, 2.30), (2.0, 1.05, 2.32), .050, 6); bx("sg", T3(0, 1.0, 2.47), (1.15, .035, .13), "paper"); [bx(f"sd{k}", T3(-.80 + k * .20, .955, 2.47 + .03 * (-1) ** k) @ E(0, 12 * (-1) ** k), (.055, .006, .024), "wood", .004) for k in range(6)]; mesh("sar", [(x, .95, z) for x, z in ((.48, 2.445), (.72, 2.445), (.72, 2.40), (.88, 2.47), (.72, 2.54), (.72, 2.495), (.48, 2.495))], [tuple(range(7))], "red"); log((1.32, .72, -.1), (1.32, .72, 1.0), .05, 8); bx("mp", T3(1.32, .66, 1.12) @ E(-28), (.36, .03, .25), "wood"); bx("mq", T3(1.32, .615, 1.125) @ E(-28), (.31, .012, .20), "paper"); [bx(f"ml{k}", T3(1.32 - .05 * k, .598, 1.05 + .07 * k) @ E(-28), (.16 - .03 * k, .006, .012), ("teal", "red", "blue")[k], 0) for k in range(3)]
    def b(f, i):
        s = math.sin(6.2832 * f); a = person("a", pose(pel=(0, .02 * s, .925), chest=(4, 0, 6), head=(-4, 0, -16 + 6 * s), hl=(.12, .25, .86), hr=(.52, -.18, 1.46 + .02 * s), er=(-.3, -1, -.6), gr=(1, .1, .25), pr=(0, -1, 0), grip=(.5, .25), fl=(.05, .12, .09), fr=(-.08, -.12, .09)), P1, ("daypack",), M=T3(.42, .05, 0) @ E(0, 0, 52), res=.0105)
        person("b", pose(pel=(0, -.015 * s, .92), chest=(3 + s, 0, -4), head=(-3, 0, 14 - 5 * s), hl=(.20, .12, 1.06), hr=(.22, -.10, 1.10), el=(-.3, 1, -.6), er=(-.3, -1, -.6), gl=(.6, -.6, .3), gr=(.6, .6, .3), fl=(.03, .10, .09), fr=(.0, -.12, .09)), P2, ("daypack", "scarf"), M=T3(-.42, .25, 0) @ E(0, 0, 70), res=.0105); person("c", pose(pel=(0, .015 * s, .925), chest=(2, 0, 0), head=(2 + 3 * s, 0, 20), hl=(.05, .27, .86), hr=(.10, -.26, .88), fl=(.02, .13, .09), fr=(-.03, -.13, .09)), P4, ("daypack",), M=T3(-1.18, -.05, 0) @ E(0, 0, 40), res=.011); return dict(a=dict(sign=V((0, 1, 2.47)), board=V((1.32, .6, 1.12)), hz=V((0, 90000, 1.35)), shore=V((0, 8.5, -1.2))))
    return loop(24, b, ((-.9, -4.9, 1.35), (.05, .4, 1.30), 40))
SHOTS = dict(walk=s_walk, sand=s_sand, gate=s_gate)
if __name__ == "__main__": main(SHOTS)
