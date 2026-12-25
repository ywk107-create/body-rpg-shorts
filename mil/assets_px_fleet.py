"""MD72 군함 이름 3D: 항구에 나란히 묶인 배들(port)·구축함(ddg)·잠수함(sub)·군수지원함과 호수 산(aoe)·상륙함과 산봉우리(lst)·대형수송함과 바위섬(lph). 각 66장, 카메라가 천천히 돈다.
배는 공개된 겉모습을 크게 단순화한 개략(특정 함정 아님). 함번·깃발·마크·글자는 넣지 않는다. 1단위 = 약 10m. 물 자리는 soil 판 → 그림 쪽에서 물결로 바꾼다.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_fleet.py <샷> out/px3_md72 [장 번호,…]     anchors: wl00~wl11 = 카메라 쪽 물 닿는 선"""
from assets_px_land import *
import assets_sea as SE
from assets_bpy import box, cyl, empty
N = 66
def bymat(c, *a, **k):
    r, g, b = c[:3]; y = (r + g + b) / 3
    if r > .4 and b < .2: return m("rust" if g < .4 else "mustard")
    if r > .3 and g < .1: return m("red")
    if b > r * 2 and y < .08: return m("glass")
    return m("snow" if y > .6 else "hull" if y > .10 else "asph" if y > .05 else "gun")
S.M.update(hull=(.46, .52, .60), side=(.40, .52, .66)); SE.mat = bymat; SE.sea = lambda k, *a, **kw: k
def sea(s=6000): bpy.ops.mesh.primitive_plane_add(size=s, location=(0, 0, 0)); o = bpy.context.object; o.name = "water"; o.data.materials.append(m("soil"))
def drop(*pre): [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.context.scene.objects) if o.name.startswith(pre)]
HULL0, FORM = SE.hull, {}
class Form:
    """선체 겉면: x = 앞뒤, t = 0(물 닿는 선)~1(갑판선). 뱃머리는 양옆이 한 줄로 모이고 위로 갈수록 앞으로 나간다"""
    def __init__(f, L, B, H, sheer, bow): f.L, f.B, f.H, f.sh, f.bow = L, B, H, sheer, bow
    def zd(f, x): return f.H + f.sh * max(0, ((x + f.L / 2) / f.L - .50) / .50) ** 2
    def tip(f, t): return f.L * (.435 + .080 * t ** .8)
    def start(f, t): return f.tip(t) - f.L * (f.bow + .06 * (1 - t))
    def w(f, x, t): a, b = f.start(t), f.tip(t); q = min(1, max(0, (x - a) / (b - a))); return f.B / 2 * (.90 + .10 * t) * (1 - q ** (1.5 + .8 * t))
    def p(f, x, t, s, out=0.0): x = min(x, f.tip(t) - 1e-4); return (x, s * (f.w(x, t) + out), t * f.zd(x))
    def xs(f, t, na=10, nb=30): a = f.start(t); return [-f.L / 2 + (a + f.L / 2) * i / na for i in range(na)] + [a + (f.tip(t) - a) * i / nb for i in range(nb + 1)]
    def strip(f, nm, ts, s, c, r, out=0.0):
        """높이 ts 사이를 잇는 겉판 띠(뱃머리까지)"""
        n = len(f.xs(0)); vs = [f.p(x, t, s, out) for t in ts for x in f.xs(t)]; F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(ts) - 1) for i in range(n - 1)]
        o = mesh(nm, vs, F if s < 0 else [q[::-1] for q in F], c, True); o.parent = r; return o
def hull(name, L, B, H, draft, M, r, sheer=.3, bow_len=.28, bow_min=.02, flare=.92, n=28):
    """뾰족하고 기운 뱃머리 선체 + 어두운 물띠·이음선·현창·닻. 대형수송함(앞이 네모난 갑판)은 원래 선체 그대로"""
    if bow_min > .2: return HULL0(name, L, B, H, draft, M, r, sheer=sheer, bow_len=bow_len, bow_min=bow_min, flare=flare, n=n)
    f = FORM[(L, B)] = Form(L, B, H, sheer * 1.45, bow_len + .05); T0 = .25; lv = [T0 + (1 - T0) * i / 7 for i in range(8)]
    for s in (-1, 1):
        k = f"{name}{s}"; f.strip(k, lv, s, "side", r); f.strip(k + "bt", (0, .08, .16, T0), s, "asph", r, .004); f.strip(k + "rb", (.955, 1.0), s, "steel", r, .022); f.strip(k + "sl", (.55, .585), s, "steel", r, .008)
        us = f.xs(0); q = len(us); v = [f.p(x, 0, s) for x in us] + [(x, s * f.w(x, 0) * .4, -draft * min(1, .1 + 4 * (f.tip(0) - x) / L)) for x in us]; o = mesh(k + "uw", v, [(i, i + 1, q + i + 1, q + i) for i in range(q - 1)], "asph"); o.parent = r
        def seam(nm, x, t0, t1, c="steel", w=.045):
            a, b = [f.p(x, t0 + (t1 - t0) * i / 4, s, .010) for i in range(5)], [f.p(x + w, t0 + (t1 - t0) * i / 4, s, .010) for i in range(5)]; o = mesh(nm, a + b, [(i, 5 + i, 6 + i, i + 1) for i in range(4)], c); o.parent = r
        st = L / 9.5
        for i in range(9): x = -L / 2 + st * (i + .55); seam(f"{k}u{i}", x, .585, .955); seam(f"{k}v{i}", x + st / 2, T0, .55) if x + st / 2 < f.tip(.2) - .4 else None
        for i in range(int(L * .62 / .62)):
            x = -L * .32 + i * .62
            if i % 5 != 4: a = V(f.p(x, .76, s)); d = V((f.p(x + .05, .76, s)[0] - a.x, f.p(x + .05, .76, s)[1] - a.y, 0)).normalized(); nr = V((d.y, -d.x, 0)) * (-s if d.x > 0 else s) * -1; nr = nr if nr.y * s > 0 else -nr; o = rod(f"{k}pr{i}", a - nr * .02, a + nr * .014, .066, "steel", verts=10); o.parent = r; o = rod(f"{k}ph{i}", a - nr * .02, a + nr * .022, .044, "glass", verts=10); o.parent = r
        x = f.tip(.7) - L * .085; a = V(f.p(x, .74, s)); b = V(f.p(x - .02, .50, s)); nr = V((.35, s, -.25)).normalized(); o = rod(k + "hw", a - nr * .05, a + nr * .03, .13, "gun", verts=14); o.parent = r
        o = rod(k + "as", a + nr * .06, b + nr * .07, .034, "asph", verts=8); o.parent = r; e = b + nr * .07; o = rod(k + "af", e + V((-.17, 0, .10)), e, .036, "asph", .045); o.parent = r; o = rod(k + "ag", e, e + V((.17, s * -.05, .10)), .045, "asph", .036); o.parent = r
        o = rod(k + "ch", (x - .9, s * .16, f.zd(x - .9) + .05), (x - .05, s * f.w(x, 1) * .72, f.zd(x) + .05), .022, "gun", verts=5); o.parent = r; [cyl(f"{k}bo{i}", (x - .5 - i * 1.15, s * f.w(x - .5 - i * 1.15, 1) * .78, f.zd(x - .5 - i * 1.15) + .07), .045, .14, m("gun"), "Z", r, verts=8) for i in range(3)]
    dx = f.xs(1); nd = len(dx); o = mesh(name + "dk", [f.p(x, 1, -1) for x in dx] + [f.p(x, 1, 1) for x in dx], [(i, i + 1, nd + i + 1, nd + i) for i in range(nd - 1)], "asph"); o.parent = r
    q = [f.p(-L / 2, t, -1) for t in (0, .5, 1)] + [f.p(-L / 2, t, 1) for t in (1, .5, 0)]; o = mesh(name + "tr", q, [tuple(range(6))], "hull"); o.parent = r
    x = f.tip(1) - .10; o = rod(name + "js", (x, 0, f.zd(x)), (x + .04, 0, f.zd(x) + .55), .014, "steel", verts=5); o.parent = r; return f.zd
SE.hull = hull
def deco(r, L, B, zf, x0, x1, k):
    """난간: 갑판선을 따라 뱃머리까지"""
    f = FORM[(L, B)]; x1 = f.tip(1) - .12; n = int((x1 - x0) / .55)
    for s in (-1, 1):
        P = []
        for i in range(n + 1): x = x0 + (x1 - x0) * i / n; y = s * f.w(x, 1) * .97; z = f.zd(x); P.append((x, y, z)); cyl(f"rl{k}{s}{i}", (x, y, z + .09), .008, .20, m("steel"), "Z", r, verts=4)
        for a, b in zip(P, P[1:]): o = rod(f"rr{k}{s}{a[0]:.1f}", (a[0], a[1], a[2] + .19), (b[0], b[1], b[2] + .19), .007, "steel", verts=4); o.parent = r
def ddg(): k = SE.build_ddg(); drop("sm_", "vls_hole", "anchor"); deco(k["root"], 16.6, 2.1, None, -7.9, 0, "d"); return k["root"], 16.6, 2.1
def sub():
    o0 = SE.mat; SE.mat = lambda c, *a, **k: m("gun") if sum(c) < .02 else m("subm"); k = SE.build_sub(); SE.mat = o0; r = k["root"]
    for i, x in enumerate((-1.6, -.5, .6, 2.2)): cyl(f"sz{i}", (x, 0, 0), .484, .02, m("gun"), "X", r, verts=32)
    for i in range(13): cyl(f"srl{i}", (-1.9 + i * .22, -.16, .58), .006, .14, m("steel"), "Z", r, verts=4); cyl(f"srr{i}", (-1.9 + i * .22, .16, .58), .006, .14, m("steel"), "Z", r, verts=4)
    return r, 8.6, .9
S.M.update(subm=(.16, .20, .26))
def aoe():
    """군수지원함(개략): 앞쪽 선루, 가운데 보급 기둥과 컨테이너, 뒤 격납고·비행갑판"""
    M = SE._mats(); r = empty("aoe", (0, 0, 0)); L, B = 19.0, 2.6; zf = SE.hull("ahull", L, B, .95, .9, M, r, sheer=.45, bow_len=.26, bow_min=.03); H = m("hull"); D = m("asph")
    box("asup", (4.6, 0, 1.55), (2.6, 2.3, 1.3), H, r, bevel=.05); box("asup2", (4.7, 0, 2.45), (2.0, 2.1, .60), H, r, bevel=.04); box("abr", (4.9, 0, 2.98), (1.5, 2.5, .48), H, r, bevel=.04); box("abw", (5.66, 0, 3.02), (.03, 2.3, .17), m("glass"), r, bevel=0); [box(f"abs{s}", (5.0, s * 1.26, 3.02), (1.1, .02, .16), m("glass"), r, bevel=0) for s in (-1, 1)]; box("amst", (4.4, 0, 3.75), (.32, .36, 1.2), H, r, bevel=.03); box("amy", (4.4, 0, 4.1), (.08, 1.3, .06), m("steel"), r, bevel=0); box("ard", (4.4, 0, 4.48), (.10, .85, .20), m("steel"), r, bevel=0); cyl("amt", (4.4, 0, 4.85), .03, .7, m("steel"), "Z", r, verts=6)
    for q in range(3): [box(f"awn{q}{s}", (3.8 + q * .7, s * 1.16, 1.75), (.22, .02, .14), m("glass"), r, bevel=0) for s in (-1, 1)]
    for j, x in enumerate((1.9, -.9)):
        for s in (-1, 1): box(f"ap{j}{s}", (x, s * .72, 2.05), (.22, .20, 2.2), H, r, bevel=.02); box(f"apa{j}{s}", (x, s * 1.12, 3.0), (.12, .9, .10), m("steel"), r, bevel=0); cyl(f"aph{j}{s}", (x, s * 1.42, 2.72), .045, .5, m("gun"), "Z", r, verts=8); [box(f"apr{j}{s}{q}", (x + .115, s * .72, 1.3 + q * .3), (.02, .16, .03), m("steel"), r, bevel=0) for q in range(6)]
        box(f"apt{j}", (x, 0, 3.12), (.26, 1.7, .20), H, r, bevel=.02)
    for q, c in enumerate(("red", "blue", "mustard", "teal", "blue", "rust")): box(f"act{q}", (1.05 - (q % 3) * .56, -.42 + .84 * (q // 3), 1.24), (.50, .74, .42), m(c), r, bevel=.01); [box(f"acr{q}{w}", (1.05 - (q % 3) * .56 - .17 + w * .115, -.42 + .84 * (q // 3) - .375, 1.24), (.03, .012, .36), m("cream"), r, bevel=0) for w in range(4)]
    for q in range(4): cyl(f"apip{q}", (-2.0, -.6 + q * .4, 1.10), .05, 1.6, m("mustard" if q % 2 else "steel"), "X", r, verts=8)
    box("ahg", (-4.7, 0, 1.75), (3.4, 2.4, 1.6), H, r, bevel=.05); box("afn", (-3.9, 0, 2.95), (1.2, 1.1, .95), H, r, bevel=.05); box("aft", (-3.9, 0, 3.46), (.9, .8, .08), m("gun"), r, bevel=0); [box(f"ahd{s}", (-6.42, s * .58, 1.62), (.03, 1.0, 1.1), m("steel"), r, bevel=0) for s in (-1, 1)]; [box(f"ahv{q}{s}", (-5.8 + q * .7, s * 1.21, 1.9), (.4, .02, .18), m("asph"), r, bevel=0) for q in range(4) for s in (-1, 1)]
    cyl("afd", (-7.9, 0, .965), .85, .012, m("snow"), "Z", r, verts=28); cyl("afe", (-7.9, 0, .970), .78, .012, D, "Z", r, verts=28); box("afl", (-7.9, 0, .978), (2.6, .05, .008), m("snow"), r, bevel=0)
    for s in (-1, 1): box(f"abt{s}", (-2.6, s * 1.22, 1.35), (1.1, .22, .26), m("rust"), r, bevel=.05); [cyl(f"arf{s}{q}", (3.1 + q * .32, s * 1.24, 1.12), .09, .24, m("snow"), "X", r, verts=10) for q in range(3)]
    box("awd", (7.6, 0, zf(7.6) + .10), (.5, .5, .20), m("steel"), r, bevel=.03); cyl("acr", (6.7, 0, 1.55), .07, .9, m("steel"), "Z", r, verts=8); deco(r, L, B, zf, -9.1, 8.4, "a"); return r, L, B
def lst():
    """상륙함(개략): 앞 갑판이 길고 뒤쪽에 선루, 옆에 상륙정, 뒤 비행갑판"""
    M = SE._mats(); r = empty("lst", (0, 0, 0)); L, B = 13.4, 2.0; zf = SE.hull("lhull", L, B, .95, .55, M, r, sheer=.40, bow_len=.28, bow_min=.05); H = m("hull"); D = m("asph")
    box("ls1", (.6, 0, 1.40), (4.4, 1.86, .95), H, r, bevel=.04); box("ls2", (1.0, 0, 2.10), (2.8, 1.6, .50), H, r, bevel=.04); box("lbr", (1.75, 0, 2.52), (1.2, 1.9, .40), H, r, bevel=.03); box("lbw", (2.36, 0, 2.56), (.03, 1.7, .15), m("glass"), r, bevel=0); [box(f"lbs{s}", (1.8, s * .96, 2.56), (.9, .02, .14), m("glass"), r, bevel=0) for s in (-1, 1)]
    box("lms", (1.1, 0, 3.2), (.26, .30, 1.1), H, r, bevel=.02); box("lmy", (1.1, 0, 3.5), (.06, 1.1, .05), m("steel"), r, bevel=0); box("lrd", (1.1, 0, 3.85), (.08, .7, .16), m("steel"), r, bevel=0); box("lfn", (-.75, 0, 2.35), (.9, .8, .75), H, r, bevel=.04); box("lft", (-.75, 0, 2.76), (.65, .55, .07), m("gun"), r, bevel=0)
    for s in (-1, 1): box(f"lcv{s}", (-.3, s * 1.0, 1.35), (1.8, .30, .30), m("steel"), r, bevel=.06); box(f"lcw{s}", (-.3, s * 1.10, 1.52), (1.5, .20, .06), m("gun"), r, bevel=0); [box(f"ldv{s}{q}", (-.95 + q * 1.3, s * .98, 1.80), (.08, .42, .10), m("steel"), r, bevel=0) for q in (0, 1)]; [box(f"lwn{s}{q}", (.0 + q * .5, s * .935, 1.72), (.14, .015, .12), m("glass"), r, bevel=0) for q in range(5)]
    box("lgt", (4.6, 0, zf(4.6) + .16), (.46, .42, .28), H, r, bevel=.04); cyl("lgb", (5.0, 0, zf(4.6) + .20), .028, .55, m("steel"), "X", r, verts=8); box("lhc", (3.55, 0, zf(3.5) + .05), (.95, 1.1, .08), m("steel"), r, bevel=.01); [box(f"lhs{q}", (3.2 + q * .23, 0, zf(3.5) + .10), (.03, 1.0, .02), m("asph"), r, bevel=0) for q in range(4)]; cyl("lck", (2.9, .55, 1.65), .05, 1.1, m("mustard"), "Z", r, verts=8); o = box("lcj", (3.6, .55, 2.25), (1.5, .07, .07), m("mustard"), r, rot=(0, R(-12), 0), bevel=0)
    cyl("lfd", (-4.7, 0, .965), .72, .012, m("snow"), "Z", r, verts=28); cyl("lfe", (-4.7, 0, .970), .66, .012, D, "Z", r, verts=28); box("lfl", (-4.6, 0, .978), (3.2, .045, .008), m("snow"), r, bevel=0); box("lsd", (-6.71, 0, .5), (.03, 1.3, .6), m("steel"), r, bevel=0); deco(r, L, B, zf, -6.5, 5.9, "l"); return r, L, B
def lph(): k = SE.build_lph(); return k["root"], 19.9, 2.7
def rig(r, at, yaw):
    """배 하나를 자리에 놓고 물결에 흔들기: fn(i)"""
    def f(i): a = 6.2832 * i / 44; r.matrix_world = T3(at[0], at[1], .03 * math.sin(a)) @ E(.8 * math.sin(a + at[0]), .45 * math.sin(a * .5 + 1), yaw)
    return f
def wl(L, B, at, yaw, side=-1, bow=.28, n=12):
    """물 닿는 선 wl00~(뱃머리가 끝). 새 선체는 뱃머리에서 비스듬히 벌어지는 물살 bw00~05도 준다"""
    q = {}; f = FORM.get((L, B)); M = T3(at[0], at[1], 0) @ E(0, 0, yaw)
    for i in range(n):
        x = -L / 2 + ((f.tip(0) if f else L / 2) + L / 2) * i / (n - 1); u = i / (n - 1); w = f.w(x, 0) if f else B / 2 * .92 * (max(.0, ((1 - u) / bow)) ** .62 if u > 1 - bow else 1); q[f"wl{i:02d}"] = M @ V((x, side * w, 0))
    if f:
        for i in range(6): d = L * .055 * i; q[f"bw{i:02d}"] = M @ V((f.tip(0) - d, side * (f.w(f.tip(0) - d, 0) + d * .20), 0))
    return q
def cruise(build, yaw, c0, c1, tgt, lens, back=None, bow=.28, at=(0, 0)):
    """한 척이 바다를 간다. 카메라는 c0→c1로 천천히(배가 화면 왼쪽 안전 영역에 들게 카메라를 오른쪽으로 조금 민다)"""
    r, L, B = build(); sea(); back and back(); g = rig(r, at, yaw); W0 = wl(L, B, at, yaw, -1, bow)
    def an(i): u = i / (N - 1); g(i); c = tuple(a + (b - a) * u for a, b in zip(c0, c1)); d = V(tgt) - V(c); R_ = V((-d.y, d.x, 0)).normalized() * -.05 * d.length; return dict(cam=(tuple(V(c) + R_), tuple(V(tgt) + R_), lens * .86), a=dict(W0, hz=V((c[0] + d.x * 9000, c[1] + d.y * 9000, c[2])), top=V((at[0], at[1], 3.5))))
    return dict(cam=(c0, tgt, lens * .86), n=N, anim=an, sun=V((.82, -.55, .60)).normalized(), amb=.25)
def mount(name, cx, cy, w, h, seed, c=("grass", "brick", "rock"), sharp=1.0, d=None, tree=0, rock=.62):
    """산(물가에서 솟음): 능선 + 골짜기. 높은 곳은 바위"""
    d = d or w * .6; n = 200; X, Y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, int(n * .7))); r = np.hypot(X, Y); rg = 1 - np.abs(fb(X * 1.7 + seed, Y * 1.7, seed, 5) - .5) * 2.2; Z = np.clip((1 - r ** 1.25), 0, 1) ** sharp * (.35 + .85 * rg) + (fb(X * 7, Y * 7, seed + 3, 3) - .5) * .13 * np.clip(1.2 - r, 0, 1); Z = Z * h - .5
    vs = [(cx + X[j, i] * w, cy + Y[j, i] * d, Z[j, i]) for j in range(X.shape[0]) for i in range(n)]; F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(X.shape[0] - 1) for i in range(n - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], F); [me.materials.append(m(q)) for q in c]; k = np.where(Z / h > rock + (fb(X * 9, Y * 9, seed + 5, 3) - .5) * .5, 2, np.where(fb(X * 11, Y * 11, seed + 7, 3) > .53, 1, 0)); me.polygons.foreach_set("material_index", k[:-1, :-1].ravel().astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    return lambda x, y: float(Z[int(np.clip((y - cy + d) / (2 * d) * (X.shape[0] - 1), 0, X.shape[0] - 1)), int(np.clip((x - cx + w) / (2 * w) * (n - 1), 0, n - 1))])
def coast(): mount("m0", -34, 70, 36, 9, 3); mount("m1", 26, 82, 46, 13, 8); mount("m2", 80, 95, 40, 8, 12); mount("m3", -86, 95, 40, 10, 15)
def s_ddg(): return cruise(ddg, -28, (7.6, -15.5, 2.6), (12.2, -12.6, 3.2), (.5, 0, 1.7), 31, coast, .30)
def s_sub(): return cruise(sub, -30, (4.4, -8.6, 1.5), (7.2, -6.8, 1.9), (.35, 0, .70), 33, coast, .22)
def s_aoe():
    """군수지원함 뒤로 호수처럼 산이 둘러싼 물"""
    return cruise(aoe, -30, (9.2, -18.0, 3.4), (14.6, -14.6, 4.2), (.6, 0, 1.9), 30, lambda: (mount("m0", -22, 60, 30, 14, 21, rock=.50), mount("m1", 18, 66, 32, 17, 25, rock=.46), mount("m2", 58, 74, 34, 13, 29, rock=.5), mount("m3", -64, 72, 34, 12, 33, rock=.5)), .26)
def s_lst():
    """상륙함 뒤로 뾰족한 산봉우리"""
    return cruise(lst, -30, (6.4, -13.4, 2.6), (10.4, -11.0, 3.2), (.3, 0, 2.0), 30, lambda: (mount("pk", 2, 64, 34, 34, 41, ("grass", "brick", "rock"), 1.5, 30, rock=.42), mount("m1", 44, 80, 34, 17, 45, sharp=1.2), mount("m2", -42, 80, 36, 15, 49, sharp=1.2)), .28)
def s_lph():
    """대형수송함 뒤로 바위섬 둘(개략)"""
    return cruise(lph, -30, (9.4, -18.4, 4.6), (15.0, -14.6, 5.6), (.2, 0, 1.6), 30, lambda: (mount("i0", -12, 56, 9, 15, 52, ("rock", "wall", "grass"), .62, 7, rock=.80), mount("i1", 13, 60, 8, 10, 57, ("rock", "wall", "grass"), .62, 6.5, rock=.78), mount("i2", 1, 58, 1.8, 3.2, 60, ("rock", "wall", "rock"), .7, 1.6)), .26)
def gantry(x, y, h=7.5, c="mustard"):
    for a in (-1, 1):
        for b_ in (-1, 1): rod(f"gl{x}{a}{b_}", (x + a * 1.1, y + b_ * .9, .9), (x + a * .8, y + b_ * .9, h), .11, c, verts=6)
        rod(f"gx{x}{a}", (x - 1.0, y + a * .9, 3), (x + .9, y + a * .9, h - 1), .06, c, verts=6); rod(f"gt{x}{a}", (x + a * .8, y - .9, h), (x + a * .8, y + .9, h), .10, c, verts=6)
    bx(f"gj{x}", T3(x - 1.0, y - 1.6, h + .15), (.16, 5.4, .18), c, 0); bx(f"gh{x}", T3(x, y + .6, h + .5), (.7, .8, .45), "cream", .02); rod(f"gm{x}", (x - 1, y, h), (x - 1, y, h + 2.4), .07, c); rod(f"gs{x}", (x - 1, y, h + 2.4), (x - 1, y - 6.5, h + .3), .03, "gun", verts=5); rod(f"gs2{x}", (x - 1, y, h + 2.4), (x - 1, y + 3.4, h + .3), .03, "gun", verts=5); rod(f"gc{x}", (x - 1, y - 4.4, h), (x - 1, y - 4.4, h - 2.6), .025, "gun", verts=5); bx(f"gk{x}", T3(x - 1, y - 4.4, h - 2.8), (.34, .20, .2), "red", .01)
def s_port():
    """항구: 뱃머리를 이쪽으로 두고 부두에 나란히 묶인 배 다섯 척"""
    sea(); rn = random.Random(8); Y0 = 9.5
    bx("quay", T3(0, Y0 + 20, .2), (60, 20, .72), "wall", .03); bx("qed", T3(0, Y0 + .1, .95), (60, .22, .06), "cream", 0); bx("qrd", T3(0, Y0 + 4.2, .925), (60, 1.1, .012), "asph", 0); [bx(f"qln{k}", T3(-30 + k * 1.6, Y0 + 4.2, .94), (.42, .045, .008), "snow", 0) for k in range(38)]; [bx(f"qf{k}", T3(-30 + k * 1.5, Y0 - .06, .45), (.16, .10, .34), "gun", .03) for k in range(41)]
    SH = ((aoe, -8.6, 1.0), (ddg, -4.1, .2), (sub, -.7, -2.2), (lst, 2.7, -.6), (lph, 7.3, 1.6)); g = []; a = {}
    for j, (f, x, dy) in enumerate(SH): o0 = set(bpy.data.objects); r, L, B = f(); at = (x, Y0 - .8 - L / 2 + min(0, dy) * .4); [setattr(o, "name", f"{j}_{o.name}") for o in bpy.data.objects if o not in o0]; g.append(rig(r, at, -90)); a.update({f"s{j}{q[2:]}": v for q, v in wl(L, B, at, -90, -1, .28, 8).items()}); a.update({f"p{j}{q[2:]}": v for q, v in wl(L, B, at, -90, 1, .28, 8).items()}); [rod(f"mr{j}{s}", (x + s * B * .4, Y0 - 1.0, 1.0), (x + s * (B * .5 + .5), Y0 + .3, 1.02), .025, "cream", verts=5) for s in (-1, 1)]; [rod(f"bol{j}{s}", (x + s * (B * .5 + .5), Y0 + .3, .92), (x + s * (B * .5 + .5), Y0 + .3, 1.12), .08, "gun", verts=10) for s in (-1, 1)]
    for k, (x, w, d, h, c) in enumerate(((-13, 3.4, 2.4, 2.6, "red"), (-6.0, 3.0, 2.4, 2.2, "blue"), (.6, 3.0, 2.4, 2.8, "teal"), (7.4, 3.2, 2.4, 2.3, "rust"), (14.4, 3.2, 2.4, 2.8, "blue"))):
        y = Y0 + 9; bx(f"wh{k}", T3(x, y, .9 + h / 2), (w, d, h / 2), "cream", 0); mesh(f"wr{k}", [(x - w - .2, y - d - .3, .9 + h), (x + w + .2, y - d - .3, .9 + h), (x + w + .2, y + d + .3, .9 + h), (x - w - .2, y + d + .3, .9 + h), (x - w - .2, y, .9 + h + 1.1), (x + w + .2, y, .9 + h + 1.1)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], c); [bx(f"wd{k}{q}", T3(x - w * .6 + q * w * .6, y - d - .03, 1.75), (w * .22, .04, .85), "steel" if q % 2 else c, 0) for q in range(3)]; [bx(f"ww{k}{q}", T3(x - w * .8 + q * w * .32, y - d - .03, .9 + h - .32), (w * .10, .04, .14), "glass", 0) for q in range(6)]
    gantry(-10.6, Y0 + 2.2); gantry(5.0, Y0 + 2.2, 8.2, "red")
    for k in range(18): x = -14 + (k % 9) * 1.15 + (9 if k % 9 > 4 else 0); bx(f"ct{k}", T3(x, Y0 + 6.1, 1.15 + .5 * (k // 9)), (.52, .24, .24), rn.choice(("red", "blue", "mustard", "teal", "rust")), .01)
    for k in range(30): x = -34 + k * 2.4 + rn.uniform(-.6, .6); h = rn.uniform(1.6, 4.4); y = Y0 + 15 + rn.uniform(0, 5); bx(f"tb{k}", T3(x, y, .9 + h / 2), (rn.uniform(.8, 1.2), .9, h / 2), rn.choice(("cream", "wall", "snow", "wall")), 0); bx(f"tc{k}", T3(x, y, .9 + h + .1), (1.0, 1.0, .10), rn.choice(("rust", "teal", "brickw", "blue")), 0); [bx(f"tw{k}{q}", T3(x, y - .92, 1.5 + q * .62), (.62, .03, .14), "glass", 0) for q in range(int(h / .62) - 1)]
    mount("m0", -26, 58, 34, 11, 3); mount("m1", 20, 64, 42, 16, 8); mount("m2", 66, 74, 34, 10, 12); mount("m3", -76, 74, 36, 12, 15)
    def an(i): u = i / (N - 1); [f(i) for f in g]; c = (-5.2 + 8.2 * u, -22.0, 8.8 - .5 * u); T_ = (-.9 + 1.0 * u, 2.5, 1.7); d = V(T_) - V(c); return dict(cam=(c, T_, 37), a=dict(a, hz=V((c[0] + d.x * 9000, c[1] + d.y * 9000, c[2]))))
    return dict(cam=((-5.2, -22, 8.8), (0, 2.5, 1.7), 37), n=N, anim=an, sun=V((.80, -.62, .62)).normalized(), amb=.25)
if __name__ == "__main__": main(dict(port=s_port, ddg=s_ddg, sub=s_sub, aoe=s_aoe, lst=s_lst, lph=s_lph))
