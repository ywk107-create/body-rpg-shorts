"""MD134 K2 자동장전장치 3D(개략): 지붕과 앞쪽 벽을 떼어 낸 포탑. 뒤쪽 포탄 칸의 위아래 2단 벨트 → 가운데 장전 자리 → 포 뒤(약실도 잘라 보임).
포탄 수·크기·간격, 밀대 모양은 설명용으로 단순화한 그림(실제 도면 아님).
샷: fire(사격 12장) lift(지붕이 들림 16장) belt(벨트 회전 76장) ram(밀어 넣기 60장) cyc(전체 과정 40장) mov(달리며 장전 36장) trio(해치 3개 24장, 사람 없음)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_loader.py 샷,샷 out/MD134/px3 [장번호,…]"""
import assets_px_field as FD
from assets_px_field import *
AX, LO, X0, HW, RR = .60, .24, -2.57, 1.02, .18              # 위 단 높이(=포 축)·아래 단·포탄 칸 중심 x·직선 반폭·끝 반원 반지름 (포탑 기준)
NC = 14; PERI = 4 * HW + 2 * math.pi * RR; PITCH = PERI / NC
P_ = [(2.45, -.42), (1.0, -1.52), (-1.95, -1.52), (-1.95, -1.38), (-3.22, -1.38), (-3.22, 1.38), (-1.95, 1.38), (-1.95, 1.52), (1.0, 1.52), (2.45, .42)]
KIND = ("a", "b", "a", "a", "b", "a", "b", "b", "a", "a", "b", "a", "a", "b")                     # 두 종류(노란 통·초록 통)
def track_at(s):
    """벨트 고리 위 자리 s → (y, z). s=0이면 위 단 가운데, 늘어나면 +y 쪽으로"""
    s = (s + HW) % PERI
    if s < 2 * HW: return -HW + s, AX
    s -= 2 * HW
    if s < math.pi * RR: a = s / RR; return HW + RR * math.sin(a), AX - RR + RR * math.cos(a)
    s -= math.pi * RR
    if s < 2 * HW: return HW - s, LO
    s -= 2 * HW; a = s / RR; return -HW - RR * math.sin(a), AX - RR - RR * math.cos(a)
def shellround(name, par, kind="a"):
    e = empty(name, (0, 0, 0)); e.parent = par; c = "brass" if kind == "a" else "leo"; q = 1.32
    lathe(name + "b", [(-.52, .088 * q), (-.45, .088 * q), (-.45, .078 * q)], "steel", e, 20); lathe(name + "c", [(-.45, .080 * q), (.12, .080 * q), (.18, .060 * q)], c, e, 20); cyl(name + "g", (.02, 0, 0), .082 * q, .035, "rub", "X", e, 20)
    if kind == "a": lathe(name + "t", [(.18, .056 * q), (.28, .050 * q), (.50, .006)], "boxr", e, 18)
    else: lathe(name + "t", [(.18, .050 * q), (.36, .050 * q), (.44, .030 * q), (.50, .028 * q)], "cream", e, 18)
    n = V((0, -.62, .78)); L_ = empty(name + "lb", tuple(n * .103)); L_.parent = e; L_.rotation_euler = (math.atan2(.62, .78), 0, 0); box("lb", (-.16, 0, .003), (.26, .115, .008), "cream", L_, bevel=0); [box("ls", (-.27 + i * .031, 0, .009), ((.010, .018, .010, .014)[i % 4], .085, .006), "rub", L_, bevel=0) for i in range(8)]
    return e
def walls(par):
    Q = inset(P_, .10); n = len(P_); far = {5: .90, 6: .90, 7: .90, 8: .90}; low = .24
    for i in range(n):
        h = far.get(i, low) if i != 4 else low; h = .14 if i == 9 else h; j = (i + 1) % n; a, b, c, d = P_[i], P_[j], Q[j], Q[i]; z0 = .06
        link("wo", [(*a, z0), (*b, z0), (*b, h), (*a, h)], [(0, 1, 2, 3)], "k2", par=par); link("wi", [(*d, z0), (*c, z0), (*c, h), (*d, h)], [(3, 2, 1, 0)], "intr", par=par); link("wt", [(*a, h), (*b, h), (*c, h), (*d, h)], [(0, 1, 2, 3)], "cutm", par=par)
        for p, q in ((a, d), (b, c)): link("we", [(*p, z0), (*q, z0), (*q, h), (*p, h)], [(0, 1, 2, 3)], "cutm", par=par)
    link("fl", [(x, y, .075) for x, y in P_], [tuple(range(n))], "intr", par=par); cyl("hole", (-.35, 0, .08), 1.18, .02, "rub", "Z", par, 32); torus("hr", (-.35, 0, .10), 1.18, .03, "steel", par)
    for s, h in ((1, .90), (-1, .24)): link("bk", *slab_(-1.99, -1.90, s * .24, s * 1.40, .07, h), "k2", par=par); link("bkt", [(-1.99, s * .24, h + .002), (-1.90, s * .24, h + .002), (-1.90, s * 1.40, h + .002), (-1.99, s * 1.40, h + .002)], [(0, 1, 2, 3)], "cutm", par=par); link("bks", [(-1.99, s * .24 - s * .002, .07), (-1.90, s * .24 - s * .002, .07), (-1.90, s * .24 - s * .002, h), (-1.99, s * .24 - s * .002, h)], [(0, 1, 2, 3)], "cutm", par=par)
    bolts([(-1.88, y, z) for y in (.36, .7, 1.04, 1.32) for z in (.20, .80)], par, .04)                 # 칸막이·안벽 기기·전선
    rn = random.Random(3)
    for i in range(6): x = .75 - i * .42; w = rn.uniform(.26, .36); box("pn", (x, 1.36, .58 + rn.uniform(-.04, .05)), (w, .12, rn.uniform(.24, .34)), ("leo", "k2", "wallm")[i % 3], par, bevel=.015); [cyl("kb", (x - .08 + j * .08, 1.295, .68), .022, .03, ("lampo", "boxr", "steel")[(i + j) % 3], "Y", par, 8) for j in range(3)]; box("scn", (x, 1.295, .55), (w * .6, .02, .11), "glass" if i % 2 else "rub", par, bevel=0)
    [tube("cb", [(.95, 1.38, .28 + j * .05), (-.4, 1.36, .24 + j * .05), (-1.2, 1.38, .30 + j * .04), (-1.85, 1.34, .26 + j * .05)], .016, ("boxr", "rub", "lampo")[j], par) for j in range(3)]
def slab_(x0, x1, y0, y1, z0, z1):
    v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; return v, [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]
def magazine(par):
    """2단 벨트: 양 끝 바퀴 4개 + 사슬 고리 2줄 + 받침대 달린 포탄"""
    C_ = []; ch = []
    for x in (X0 - .42, X0 + .40):
        for y in (-HW, HW): cyl("spk", (x, y, AX - RR), RR - .03, .05, "steel", "X", par, 20); cyl("spc", (x, y, AX - RR), .06, .10, "boxr", "X", par, 10); [box("spt", (x, y + math.cos(q * .7854) * (RR - .02), AX - RR + math.sin(q * .7854) * (RR - .02)), (.045, .045, .045), "steel", par, bevel=0) for q in range(8)]
        for z in (AX - .115, LO + .115): box("rail", (x, 0, z - (0 if z > .4 else .0)), (.05, 2 * HW, .03), "wallm", par, bevel=0)
        for k in range(42): o = box("cl", (0, 0, 0), (.035, .085, .035), "steel" if k % 2 else "trk", par, bevel=0); ch.append((o, x, k * PERI / 42))
    for y in (-HW, HW): rod("shf", (X0 - .42, y, AX - RR), (X0 + .40, y, AX - RR), .035, "steel", par, verts=8)
    box("mot", (X0 + .30, 1.18 + .06, .18), (.30, .16, .18), "mustard", par, bevel=.02)
    for i in range(NC):
        e = empty(f"cell{i}", (0, 0, 0)); e.parent = par; r = shellround(f"s{i}", e, KIND[i])
        for x in (-.36, .30): link("crd", [(x + dx, .125 * math.cos(R(a)), .125 * math.sin(R(a))) for a in range(200, 341, 20) for dx in (-.03, .03)], [(2 * q, 2 * q + 1, 2 * q + 3, 2 * q + 2) for q in range(7)], "wallm", par=e)
        C_.append((e, r))
    return C_, ch
def turn(C_, ch, u):
    """벨트를 u칸 돌림. i번 포탄은 u=-i일 때 가운데(장전 자리)"""
    for i, (e, r) in enumerate(C_): y, z = track_at((i + u) * PITCH); e.location = (X0, y, z)
    for o, x, s in ch: y, z = track_at(s + u * PITCH); y2, z2 = track_at(s + u * PITCH + .02); o.location = (x, y, z - (.0)); o.rotation_euler[0] = math.atan2(z2 - z, y2 - y)
def cutgun(par):
    """잘라 본 포 뒤쪽: 약실 통(앞쪽 부채꼴을 떼어 냄) + 아래로 열리는 폐쇄기 + 후퇴 장치. par 기준 뒷면 x=0"""
    a0, a1, n = 195, 445, 22
    lathe("bo", [(0, .26), (.50, .26), (.50, .215), (1.45, .20)], "steel", par, n, a0, a1); lathe("bi", [(0, .125), (1.45, .125)], "intr", par, n, a0, a1)
    for a in (a0, a1): c, s = math.cos(R(a)), math.sin(R(a)); link("sf", [(x, r * c, r * s) for x, r in ((0, .125), (0, .26), (.50, .26), (.50, .215), (1.45, .20), (1.45, .125))], [tuple(range(6))], "sec", par=par)
    ring = [(0, r * math.cos(R(a0 + (a1 - a0) * j / n)), r * math.sin(R(a0 + (a1 - a0) * j / n))) for r in (.125, .26) for j in range(n + 1)]; link("rf", ring, [(j, j + 1, j + n + 2, j + n + 1) for j in range(n)], "steel", par=par)
    for y in (-.36, .36): cyl("rec", (.72, y, -.16), .06, 1.2, "k2", "X", par, 12); cyl("rec2", (.12, y, -.16), .03, .3, "steel", "X", par, 10)
    for y in (-.21, .21): box("gdr", (-.05, y, -.34), (.12, .05, .30), "steel", par, bevel=.01)
    w = box("wdg", (-.055, 0, 0), (.09, .34, .34), "sec", par, bevel=.015); return w
def seat_(x, y, z):
    e = empty("st", (x, y, z)); box("sb", (0, 0, 0), (.40, .42, .10), "web", e, bevel=.03); box("sk", (-.24, 0, .34), (.10, .40, .60), "web", e, (0, R(-10), 0), .03); cyl("sp", (0, 0, -.22), .05, .40, "steel", "Z", e, 10); return e
def opened(field_=False, top=False):
    k = tank("k2"); tur = k["tur"]; g = k["gun"]; bpy.context.view_layer.update(); gs = set(g.children_recursive) | {g}; lid = empty("lid", (0, 0, 0)); lid.parent = tur
    for o in list(tur.children_recursive):
        if o in gs or o == lid or o.name.startswith("ring"): continue
        bb = [tur.matrix_world.inverted() @ (o.matrix_world @ V(c)) for c in o.bound_box] if o.type != "EMPTY" else [V((0, 0, 0))]
        if min(b.y for b in bb) > .3 and max(b.z for b in bb) < .97 and max(b.x for b in bb) > -1.8 and o.type != "EMPTY": continue
        if top:
            if o.parent == tur: o.parent = lid
        elif o.type != "EMPTY": bpy.data.objects.remove(o, do_unlink=True)
    for o in list(g.children_recursive):                                                             # 포신은 포탑 앞쪽부터만(안쪽은 잘라 본 약실)
        if o.name.startswith("mant"): bpy.data.objects.remove(o, do_unlink=True)
    g.location.z = AX; b = empty("bre", (-1.30, 0, 0)); b.parent = g; w = cutgun(b); walls(tur); C_, ch = magazine(tur)
    for y in (-.13, .13): box("ty", (-1.02, y, AX - .13), (1.80, .035, .05), "steel", tur, bevel=.005)      # 포탄이 지나는 받침 길
    for i in range(8): cyl("tr", (-1.82 + i * .23, 0, AX - .145), .03, .25, "rub", "Y", tur, 10)
    for x in (-1.75, -.3): box("tl", (x, 0, .24), (.06, .10, .34), "wallm", tur, bevel=0)
    ram = empty("ram", (0, 0, AX)); ram.parent = tur; box("rh", (0, 0, 0), (.07, .17, .17), "boxr", ram, bevel=.02); links = [box("rl", (-.09 - j * .10, 0, 0), (.085, .06, .075), "steel" if j % 2 else "trk", ram, bevel=.01) for j in range(30)]
    box("rb", (-3.36, 0, AX - .02), (.24, .34, .36), "mustard", tur, bevel=.03); cyl("rbw", (-3.36, -.18, AX - .02), .11, .05, "steel", "Y", tur, 14)
    for x, y in ((-.10, .92), (-.55, -.98)):                                                       # 빈 좌석(사람 없음)
        for o in (seat_(x, y, .50),): o.parent = tur
    box("sb1", (-2.45, -1.31, .30), (.16, .10, .46), "wallm", tur, bevel=.01); box("sb2", (-2.45, -.98, 1.02 - .0), (.12, .62, .06), "wallm", tur, bevel=.01); box("sb3", (-2.45, -1.31, .78), (.12, .06, .52), "wallm", tur, bevel=.01); sc = box("scan", (-2.62, -.70, .95), (.30, .20, .13), "xor", tur, bevel=.02); box("scl", (-2.62, -.70, .878), (.20, .10, .02), "boxr", tur, bevel=0)
    return dict(k=k, tur=tur, gun=g, w=w, C=C_, ch=ch, ram=ram, links=links, lid=lid, bre=b, scan=sc)
def push(D_, i0, b, c):
    """i0번 포탄을 b=0→1 밀어 넣고 c=0→1 밀대가 돌아옴"""
    e, r = D_["C"][i0]; xr = b * (1.60 + 1.02); r.location.x = xr; rx = X0 + xr - .555 if c <= 0 else (X0 + 2.62 - .555) * (1 - c) + (X0 - .62) * c
    if b <= 0: rx = X0 - .62
    D_["ram"].location.x = rx
    for j, o in enumerate(D_["links"]): o.hide_render = rx - .09 - j * .10 < -3.30
def block(D_, u): D_["w"].location.z = -.40 * (1 - u)
def anchors(D_, i0=0):
    bpy.context.view_layer.update(); T_ = D_["tur"].matrix_world; e, r = D_["C"][i0]; f = lambda *v: T_ @ V(v)
    return dict(sel=r.matrix_world.translation.copy(), tip=r.matrix_world @ V((.5, 0, 0)), rm=D_["ram"].matrix_world.translation.copy(), br=D_["bre"].matrix_world @ V((.3, 0, .25)), scan=f(-2.62, -.70, .87), sa=f(-2.86, -.70, AX + .10), sb=f(-2.42, -.70, AX + .10), mg=f(X0, 0, .85), mgb=f(-3.2, -1.0, .2), mid=f(X0, 0, AX), wd=D_["w"].matrix_world.translation.copy(), up=f(X0, .75, AX + .1), dn=f(X0 - .5, -.6, LO))
CUT = ((-5.6, -8.2, 6.6), (-.55, 0, 1.75), 28); BELT = ((-6.0, -3.5, 4.75), (-2.38, -.02, 1.88), 35); RAMC = ((-1.7, -6.3, 4.8), (-.85, 0, 2.0), 33)
def ground():
    G_ = field(); trees(G_, 34); return G_
def base(D_): D_["k"]["body"].location.z = .10
def s_lift():
    ground(); D_ = opened(top=True); base(D_); turn(D_["C"], D_["ch"], 0); push(D_, 0, 0, 0); block(D_, 0)
    def an(i): u = i / 15; D_["lid"].location = (-.3 * u, .6 * ease(u), 9.0 * ease(u) ** 1.3); D_["lid"].rotation_euler[1] = R(5) * math.sin(u * 3.14); return dict(a=anchors(D_))
    return shot(CUT, {}, n=16, anim=an)
def stepq(v, d=.55):
    """칸마다 멈칫하며 도는 값(판독기가 하나씩 읽는 느낌, 완전히 멈추지는 않음)"""
    k = math.floor(v); f = v - k; return k + .12 * f + .88 * ease(f / d)
SEL = 7                                                                                     # 고를 포탄(처음엔 아래 단에 있음)
def s_belt():
    ground(); D_ = opened(); base(D_); push(D_, 0, 0, 0); block(D_, 0)
    def an(i):
        t = i / 12; v = 4 * min(1, t / 3.0) if t < 3.0 else 4 + (t - 3.0) / 2.4 * 3; v = -SEL + (stepq(v) if t < 3.0 else 4 + 3 * ease((t - 3.0) / 2.5)); turn(D_["C"], D_["ch"], v); a = anchors(D_, SEL); a["v"] = V((v, 0, 0)); return dict(a=a)
    return shot(BELT, {}, n=76, anim=an)
def s_ram():
    ground(); D_ = opened(); base(D_); turn(D_["C"], D_["ch"], -SEL)
    def an(i): t = i / 12; push(D_, SEL, ease((t - .35) / 2.35), ease((t - 2.95) / 1.0)); block(D_, ease((t - 3.55) / .35)); return dict(a=anchors(D_, SEL))
    return shot(RAMC, {}, n=60, anim=an)
def cyc(D_, u, i0=2): turn(D_["C"], D_["ch"], -i0 - 2 + 2 * ease(u / .34)); push(D_, i0, ease((u - .36) / .32), ease((u - .72) / .20)); block(D_, ease((u - .80) / .10))
def s_cyc():
    ground(); D_ = opened(); base(D_)
    def an(i): cyc(D_, i / 39); return dict(a=anchors(D_, 2))
    return shot(((-6.6, -7.2, 6.2), (-.55, 0, 1.75), 27), {}, n=40, anim=an)
def s_mov():
    G_ = ground(); D_ = opened()
    def an(i): d, pit, hv = drive(D_["k"], i % 24, True, 0); D_["bre"].rotation_euler[1] = 0; G_.location.x = -d; cyc(D_, i / 35); a = anchors(D_, 2); a["back"] = D_["k"]["body"].matrix_world @ V((-3.7, 0, .5)); return dict(a=a)
    return shot(((-4.4, -11.2, 5.2), (.35, 0, 1.55), 27), {}, n=36, anim=an)
def s_fire():
    ground(); k = tank("k2"); k["body"].location.z = .10; g0 = k["gun"].location.x
    for i, (x, y) in enumerate(((7.5, 19), (11.5, 21), (15.5, 20))): box("tg", (x, y, 1.6), (1.5, .08, 1.5), "cream", None, bevel=0); torus("tr", (x, y - .06, 1.6), .45, .07, "boxr", None, (R(90), 0, 0)); [rod("tp", (x + s * .6, y, 0), (x + s * .6, y, 1), .05, "wood") for s in (-1, 1)]
    rod("fp", (-5.0, 9, 0), (-5.0, 9, 5.2), .05, "steel"); link("fg", [(-5.0, 9, 5.1), (-3.5, 9, 4.85), (-3.6, 9, 4.2), (-5.0, 9, 4.1)], [(0, 1, 2, 3)], "boxr")
    def an(i):
        t = i / 12; r = 0 if i == 0 else math.exp(-((t - .083) / .28) ** 1) if t > 0 else 0; k["gun"].rotation_euler[1] = -R(4); k["gun"].location.x = g0 - .42 * r; k["body"].rotation_euler[1] = -R(2.2) * r * math.cos(t * 9); k["body"].location.x = -.10 * r; bpy.context.view_layer.update(); return dict(a=dict(muz=W0(k["muz"]), bus=k["tur"].matrix_world @ V((-2.55, 0, .6))))
    return shot(((10.6, -10.2, 2.0), (2.0, 0, 2.35), 27), {}, n=12, anim=an)
def s_trio():
    ground(); k = tank("k2"); k["body"].location.z = .10; tur = k["tur"]; hs = ((tur, -.95, .62, .97, .36), (tur, -1.05, -.66, .97, .36), (k["body"], 1.75, 0, 1.41, .33))
    for o in list(k["root"].children_recursive):
        if o.name.startswith(("hl~", "hh~", "dh~")) : bpy.data.objects.remove(o, do_unlink=True)
    P3 = []
    for j, (pr, x, y, z, r) in enumerate(hs):                                                     # 열린 해치 3개(사람 대신 번호표 자리)
        cyl("hol", (x, y, z + .045), r * .98, .03, "rub", "Z", pr, 20); torus("hrim", (x, y, z + .07), r * 1.02, .045, "lampo", pr); cyl("lidx", (x - r - .10, y, z + .36), r, .08, "k2", "X", pr, 20); cyl("lidy", (x - r - .05, y, z + .36), r * .7, .03, "steel", "X", pr, 16)
        P3.append((pr, V((x, y, z + .30))))
    def an(i): w = 6.2832 * i / 24; tur.rotation_euler[2] = R(-12 + 5 * math.sin(w)); k["gun"].rotation_euler[1] = -R(4 + 2 * math.sin(w + 1)); k["body"].rotation_euler[1] = R(.35) * math.sin(w * 2); bpy.context.view_layer.update(); return dict(a={f"p{j}": pr.matrix_world @ v for j, (pr, v) in enumerate(P3)})
    return shot(((8.2, -6.9, 3.5), (.95, -.05, 2.2), 25), {}, n=24, anim=an)
SHOTS.clear(); SHOTS.update(fire=s_fire, lift=s_lift, belt=s_belt, ram=s_ram, cyc=s_cyc, mov=s_mov, trio=s_trio)
if __name__ == "__main__": main(SHOTS)
