"""MD157 U-2 정찰기와 추격차 3D(공개 제원 날개폭 약 31m·길이 19.2m·높이 약 5m, 공개 사진 기준 개략. 1인승, 부대 표지·꼬리 글자·숫자 없음). 앞 = +X, 왼쪽 = +Y, 단위 m, 땅 z = 0, 원점 = 앞바퀴가 땅에 닿는 자리.
바퀴: 몸통 밑 앞(큰 한 쌍)·뒤(작은 한 쌍)뿐. 보조바퀴(포고)는 이륙 전에만 날개 중간에 하나씩.
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_u2.py 샷,샷 out/MD157/px3 [장번호]"""
from assets_px_people import *
import assets_px_land as LD, assets_px_doll as DD
from px_u2_mat import NM
S.M.update({k: c for k, (c, _) in NM.items()})
HZ = lambda cam: (lambda a, b: V((a.x + (b.x - a.x) * 9000, a.y + (b.y - a.y) * 9000, a.z)))(V(cam[0]), V(cam[1]))
F = 15; U = DD.U0; I4 = Matrix.Identity(4); sg = lambda t, a, b: max(0., min(1., (t - a) / (b - a))); mix = lambda a, b, u: tuple(x + (y - x) * u for x, y in zip(a, b)); oc = lambda u: 1 - (1 - max(0, min(1, u))) ** 3
class Grp:
    def __enter__(s): s.b = set(bpy.data.objects); return s
    def __exit__(s, *e):
        bpy.context.view_layer.update(); s.o = [(o, o.matrix_world.copy()) for o in bpy.data.objects if o not in s.b]
        for o, _ in s.o: o["keep_"] = 1
    def set(s, M):
        for o, w in s.o: o.matrix_world = M @ w
    def show(s, on=True):
        for o, _ in s.o: o.hide_render = not on

# ---------------- U-2 ----------------
ST = ((8.30, 1.60, .03), (8.05, 1.60, .16), (7.4, 1.61, .32), (6.5, 1.64, .46), (5.4, 1.68, .57), (4.4, 1.71, .65), (3.2, 1.74, .73), (1.8, 1.76, .79), (0, 1.76, .80), (-2.5, 1.76, .80), (-5.0, 1.78, .75), (-7.2, 1.82, .66), (-9.0, 1.88, .56), (-10.3, 1.93, .47), (-11.0, 1.95, .42))
def loft(name, secs, c, cap=True, smooth=True):
    n = len(secs[0]); vs = [p for s in secs for p in s]; fs = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(len(secs) - 1) for j in range(n)]
    if cap: fs += [tuple(range(n)), tuple(range((len(secs) - 1) * n, len(secs) * n))[::-1]]
    o = mesh(name, vs, fs, c, smooth); bpy.context.view_layer.objects.active = o
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); return o
AF = ((0, 0), (.02, .030), (.10, .058), (.30, .072), (.55, .055), (.80, .026), (1, .004), (.80, -.012), (.55, -.026), (.30, -.036), (.10, -.032), (.02, -.018))     # 날개 단면(앞전 0 → 뒷전 1)
FL = .55                                                                                 # 떠 있을 때 날개 끝이 휘어 올라간 높이
def wz(y, fl): return 1.90 + fl * (abs(y) / 15.7) ** 2
def wx(y): u = (abs(y) - .7) / 15.0; return 1.75 - 1.25 * u, -2.75 + 1.45 * u           # 앞전·뒷전
def u2(fl=FL, gear=True):
    """→ (몸통 덩이, 바퀴 덩이)"""
    with Grp() as g:
        loft("fus", [[(x, r * math.cos(a), z + r * math.sin(a)) for a in [6.2832 * k / 28 for k in range(28)]] for x, z, r in ST], "ub"); rod("exh", (-11.03, 0, 1.95), (-10.9, 0, 1.95), .35, "us", None, 20)
        for x in (6.55, 5.35, 2.2, -4.2, -7.6): z, r = np.interp(-x, [-q[0] for q in ST], [q[1] for q in ST]), np.interp(-x, [-q[0] for q in ST], [q[2] for q in ST]); rod(f"sm{x}", (x - .02, 0, z), (x + .02, 0, z), r + .006, "us", None, 28)
        nets("cnp", lambda p: ell(p, T3(4.25, 0, 2.18) @ E(0, 3, 0), (1.05, .43, .46)), (3.0, -.6, 1.7), (5.5, .6, 2.8), "cg", .03)
        for x in (3.95, 4.75): nets(f"cf{x}", lambda p, x=x: np.maximum(ell(p, T3(4.25, 0, 2.18) @ E(0, 3, 0), (1.08, .455, .485)), np.abs(p[..., 0] - x) - .035), (3.0, -.6, 1.7), (5.5, .6, 2.8), "us", .02)
        nets("spn", lambda p: cone(p, (3.3, 0, 2.26), (-1.5, 0, 2.30), .30, .26), (-2, -.5, 1.8), (3.7, .5, 2.7), "ub", .04)
        for s in (1, -1):
            nets(f"int{s}", lambda p, s=s: np.maximum(smin(cone(p, (2.4, s * .74, 1.92), (-.6, s * .66, 1.90), .44, .46), cone(p, (-.6, s * .66, 1.90), (-5.0, s * .30, 1.85), .46, .40), .2), p[..., 0] - 2.45), (-5.6, min(s * 1.3, 0), 1.2), (2.7, max(s * 1.3, 0), 2.6), "ub", .035); rod(f"inh{s}", (2.40, s * .80, 1.92), (2.475, s * .80, 1.92), .34, "rub", None, 20)
            sec = []
            for k in range(13):
                y = .55 + 15.15 * k / 12; a, b = wx(y); c = a - b; z = wz(y, fl); sec.append([(a - q * c, s * y, z + h * c * (1.25 - .35 * k / 12)) for q, h in AF])
            loft(f"wg{s}", sec, "ub"); y0, y1 = 1.5, 7.6
            for k, (ya, yb, u) in enumerate(((1.6, 7.4, .74), (7.8, 14.4, .78))):         # 플랩·에일러론 틈
                q = []
                for y in (ya, yb): a, b = wx(y); c = a - b; q += [(a - u * c + .035, s * y, wz(y, fl) + .045 * c), (a - u * c - .035, s * y, wz(y, fl) + .043 * c)]
                mesh(f"fl{s}{k}", q, [(0, 1, 3, 2)], "us")
                for y in (ya, yb): a, b = wx(y); c = a - b; mesh(f"fk{s}{k}{y}", [(a - u * c, s * (y - .03), wz(y, fl) + .046 * c), (a - u * c, s * (y + .03), wz(y, fl) + .046 * c), (b, s * (y + .03), wz(y, fl) + .014 * c), (b, s * (y - .03), wz(y, fl) + .014 * c)], [(0, 1, 2, 3)], "us")
            a, b = wx(15.7); nets(f"tp{s}", lambda p, s=s: ell(p, T3((a + b) / 2, s * 15.75, wz(15.7, fl) - .02), (1.0, .10, .16)), (-2.2, s * 15.75 - .2, wz(15.7, fl) - .3), (1.4, s * 15.75 + .2, wz(15.7, fl) + .3), "ul", .03)
            loft(f"hs{s}", [[(xa - q * c, s * y, 2.44 + h * c) for q, h in AF] for y, xa, c in ((.10, -8.0, 2.35), (2.0, -8.45, 1.85), (3.95, -8.95, 1.30))], "ub"); mesh(f"he{s}", [(-9.62, s * .5, 2.50), (-9.68, s * .5, 2.50), (-9.83, s * 3.8, 2.47), (-9.77, s * 3.8, 2.47)], [(0, 1, 2, 3)], "us")
        loft("fin", [[(xa - q * c, h * c * .9 * (1 if i < 6 else 1), z) for i, (q, h) in enumerate(AF)] for z, xa, c in ((2.15, -6.7, 4.0), (3.1, -7.55, 3.3), (4.2, -8.5, 2.6), (5.05, -9.25, 1.95))], "ub")
        for y in (.17, -.09): mesh(f"rd{y}", [(-9.72, y, 2.6), (-9.80, y, 2.6), (-10.55, y * .55, 4.95), (-10.47, y * .55, 4.95)], [(0, 1, 2, 3)], "us")
        rod("ant", (1.0, 0, .98), (.8, 0, .62), .03, "ul"); rod("bcn", (-1.2, 0, 2.52), (-1.2, 0, 2.66), .07, "tail", .05, 10)
    with Grp() as w:
        rod("mst", (.05, 0, 1.15), (0, 0, .42), .075, "steel"); rod("mdr", (-.55, 0, 1.05), (-.05, 0, .55), .04, "steel"); rod("max", (0, -.26, .39), (0, .26, .39), .05, "steel")
        for s in (1, -1): rod(f"mw{s}", (0, s * .10, .39), (0, s * .29, .39), .39, "rub", None, 26); rod(f"mh{s}", (0, s * .285, .39), (0, s * .305, .39), .20, "cw", None, 18); mesh(f"md{s}", [(.75, s * .36, 1.08), (-.75, s * .36, 1.08), (-.75, s * .52, .72), (.75, s * .52, .72)], [(0, 1, 2, 3)], "cw")
        rod("tst", (-7.0, 0, 1.30), (-7.25, 0, .20), .05, "steel"); rod("tdr", (-6.6, 0, 1.22), (-7.18, 0, .5), .03, "steel")
        for s in (1, -1): rod(f"tw{s}", (-7.25, s * .05, .17), (-7.25, s * .16, .17), .17, "rub", None, 20); rod(f"th{s}", (-7.25, s * .155, .17), (-7.25, s * .170, .17), .08, "cw", None, 12); mesh(f"tdd{s}", [(-6.5, s * .26, 1.24), (-7.5, s * .26, 1.26), (-7.5, s * .38, .98), (-6.5, s * .38, .96)], [(0, 1, 2, 3)], "cw")
    w.show(gear); return g, w
def pogo(name="pg"):
    """보조바퀴: 휘어진 강철 막대 + 작은 바퀴 한 쌍. 원점 = 날개에 꽂히는 끝, 아래로 1.55m"""
    with Grp() as g:
        P_ = [(0, 0, 0), (0, 0, -.35), (-.07, 0, -.75), (-.05, 0, -1.10), (.05, 0, -1.38)]
        for k, (a, b) in enumerate(zip(P_, P_[1:])): rod(f"{name}{k}", a, b, .055 - .006 * k, "steel", None, 10)
        rod(name + "c", (0, 0, -.02), (0, 0, -.20), .085, "tail", None, 14); rod(name + "a", (.05, -.20, -1.38), (.05, .20, -1.38), .035, "steel")
        for s in (1, -1): rod(f"{name}w{s}", (.05, s * .10, -1.38), (.05, s * .22, -1.38), .18, "rub", None, 20); rod(f"{name}h{s}", (.05, s * .215, -1.38), (.05, s * .235, -1.38), .085, "amb", None, 14)
    return g
PY = 8.5                                                                                 # 포고 자리(날개 중간)

# ---------------- 추격차 ----------------
def car(inside=False, name="cr"):
    """흰 승용차(회사 로고·번호판 글자 없음), 지붕에 주황 경광등. inside=창을 비워 운전자가 보이게"""
    CZ = .98
    def cab(p, g=0.): x, y, z = p[..., 0], p[..., 1], p[..., 2]; d = np.maximum((x - (1.05 - 1.15 * (z - CZ))) * .66, (-(x + 1.75) + 1.15 * (z - CZ)) * .66); d = np.maximum(d, np.abs(y) - (.80 - .30 * (z - CZ))); return smin(np.maximum(d, z - 1.46), d, .001) + 0 - g
    def body(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; d = rbox(p, T3(0, 0, .66), (2.38, .93, .34), .17); d = np.maximum(d, z - (.99 - .055 * np.clip(x - .6, 0, 2) ** 1.5)); d = np.maximum(d, z - (1.02 - .05 * np.clip(-x - 1.7, 0, 2)))
        for wx_ in (1.45, -1.42): d = np.maximum(d, .42 - np.hypot(x - wx_, z - .36) - 9 * (np.abs(y) < .60))
        return d
    with Grp() as g:
        nets(name + "b", body, (-2.5, -1.05, .2), (2.5, 1.05, 1.15), "cw", .028)
        if inside:
            def shell(p):
                x, y, z = p[..., 0], p[..., 1], p[..., 2]; d = np.maximum(cab(p) - .02, -(cab(p, -.07))); hole = np.maximum(np.maximum(z - 1.40, 1.00 - z), np.maximum(x - (.86 - 1.15 * (z - CZ)), -(x + 1.52) + 1.15 * (z - CZ))); post = np.abs(x + .84) - .05; d = np.maximum(d, -np.maximum(hole, -post)); ws = np.maximum(np.maximum(np.abs(y) - (.68 - .3 * (z - CZ)), z - 1.39), 1.02 - z); return np.maximum(d, -ws)
            nets(name + "c", shell, (-1.9, -.9, .9), (1.2, .9, 1.55), "cw", .022); bx(name + "st", T3(-.45, .36, .92) @ E(0, -10, 0), (.07, .24, .34), "rub", .04); bx(name + "s2", T3(-.45, -.36, .92) @ E(0, -10, 0), (.07, .24, .34), "rub", .04); bx(name + "ds", T3(.72, 0, .96), (.16, .74, .07), "rub", .03)
            [rod(f"{name}sw{k}", V((.50, .36, 1.05)) + V((.05 * math.cos(a) * -1, .15 * math.sin(a), .15 * math.cos(a))), V((.50, .36, 1.05)) + V((.05 * math.cos(b) * -1, .15 * math.sin(b), .15 * math.cos(b))), .016, "rub") for k in range(12) for a, b in [(6.2832 * k / 12, 6.2832 * (k + 1) / 12)]]
        else:
            nets(name + "c", lambda p: cab(p) - .015, (-1.9, -.95, .9), (1.3, .95, 1.55), "cw", .025)
            nets(name + "g", lambda p: np.maximum(cab(p) - .030, np.maximum(np.maximum(p[..., 2] - 1.40, 1.01 - p[..., 2]), -np.minimum(np.minimum(np.abs(p[..., 0] + .42) - .05, np.maximum(np.abs(p[..., 0] - (.95 - 1.15 * (p[..., 2] - CZ))), -9) - .05 + 9 * (np.abs(p[..., 1]) < .62)), np.abs(p[..., 0] + 1.63 - 1.15 * (p[..., 2] - CZ)) - .05 + 9 * (np.abs(p[..., 1]) < .62)))), (-1.9, -.95, .9), (1.3, .95, 1.55), "cg", .022)
        for x in (1.45, -1.42):
            for s in (1, -1): rod(f"{name}w{x}{s}", (x, s * .70, .36), (x, s * .92, .36), .36, "rub", None, 26); rod(f"{name}h{x}{s}", (x, s * .91, .36), (x, s * .94, .36), .23, "ul", None, 20); [rod(f"{name}k{x}{s}{k}", (x, s * .945, .36), (x + .20 * math.cos(k * 1.257), s * .945, .36 + .20 * math.sin(k * 1.257)), .030, "cw") for k in range(5)]
        for s in (1, -1): bx(f"{name}hl{s}", T3(2.30, s * .66, .72) @ E(0, 0, -s * 14), (.05, .17, .06), "amb", .02); bx(f"{name}tl{s}", T3(-2.36, s * .62, .80), (.03, .22, .06), "tail", .02); bx(f"{name}mr{s}", T3(.72, s * .98, 1.05), (.06, .09, .06), "cw", .02); bx(f"{name}dr{s}", T3(-.42, s * .932, .72), (.010, .006, .22), "ul", 0); bx(f"{name}hd{s}", T3(-.20, s * .94, .86), (.07, .012, .016), "ul", 0)
        bx(name + "gr", T3(2.37, 0, .55), (.03, .46, .07), "rub", .01); bx(name + "bp", T3(-2.37, 0, .46), (.03, .60, .07), "rub", .01); bx(name + "np", T3(-2.40, 0, .66), (.012, .20, .06), "ul", 0)
        bx(name + "lb", T3(-.40, 0, 1.53), (.09, .52, .025), "us", .01); [bx(f"{name}lz{k}", T3(-.40, -.40 + .20 * k, 1.585), (.075, .085, .035), "amb", .015) for k in range(5)]; rod(name + "an", (-1.45, .3, 1.35), (-1.75, .3, 2.05), .010, "us")
    return g
def wheelspin(*a): pass

# ---------------- 활주로 ----------------
def strip(x0=-60, x1=420, apron=0):
    """활주로(고정) + 흐르는 점선 덩이. move(d)=앞으로 달린 거리만큼 점선·풀을 뒤로 민다"""
    LD.ground(lambda X, Y: np.where((np.abs(Y) < 24) | (Y * apron > 0), 0, .22 * S.noise2(X * .15 + 9, Y * .15 + 9, 4) * np.clip((np.abs(Y) - 24) / 8, 0, 1)) - .02, (x0, 900), (-420, 420), (lambda X, Y: np.where((np.abs(Y) < 17) | (Y * apron > 0), 0, np.where(S.noise2(X * .06, Y * .16, 7) > .56, 2, 1)), ["rwy", "dry", "dry2"]), 260, 260)
    for s in (1, -1): mesh(f"el{s}", [(x0, s * 15.4, .01), (900, s * 15.4, .01), (900, s * 16.1, .01), (x0, s * 16.1, .01)], [(0, 1, 2, 3)], "rwl")
    G = []; sp = 24
    with Grp() as d:
        for k in range(-3, 22): mesh(f"cd{k}", [(k * sp, -.45, .012), (k * sp + 13, -.45, .012), (k * sp + 13, .45, .012), (k * sp, .45, .012)], [(0, 1, 2, 3)], "rwl")
        for k in range(-3, 22):
            for s in (1, -1): rod(f"lt{k}{s}", (k * sp + 6, s * 18.2, 0), (k * sp + 6, s * 18.2, .45), .07, "amb"); rod(f"lb{k}{s}", (k * sp + 6, s * 18.2, .4), (k * sp + 6, s * 18.2, .62), .14, "cw")
        rn = random.Random(3); LD.tufts("tf", [(k * sp + rn.uniform(0, sp), s * rn.uniform(19.5, 46), 0) for k in range(-2, 9) for s in (1, -1) if s != apron for _ in range(16)], .9, "dry2", 7, 5, w=.05)
        rn = random.Random(8)
        for k in range(-2, 12): q = [(k * sp + rn.uniform(0, 20), rn.uniform(-7, 7)) for _ in range(3)]; [mesh(f"sk{k}{j}", [(x, y, .008), (x + 9, y + .1, .008), (x + 9, y + .32, .008), (x, y + .22, .008)], [(0, 1, 2, 3)], "us") for j, (x, y) in enumerate(q)]
    return lambda dist: d.set(T3(-(dist % sp), 0, 0))
def far():
    """먼 격납고·관제탑(어느 기지도 아닌 상상 모양)"""
    for i, (x, y, w, h) in enumerate(((300, 120, 34, 15), (360, 172, 34, 15), (420, -150, 40, 16), (330, -205, 34, 14))): bx(f"hg{i}", T3(x, y, h * .35), (18, w / 2, h * .35), "cream", .2); nets(f"hr{i}", lambda p, x=x, y=y, w=w, h=h: np.maximum(cone(p, (x - 18, y, h * .30), (x + 18, y, h * .30), w * .5, w * .5) , h * .62 - p[..., 2]), (x - 40, y - w * .6, 0), (x + 40, y + w * .6, h * 1.6), "teal", 1.2)
    rod("twr", (310, 78, 0), (310, 78, 24), 2.6, "cream", None, 14); rod("tw2", (310, 78, 24), (310, 78, 29), 5.2, "cg", 5.8, 14); rod("tw3", (310, 78, 29), (310, 78, 30.4), 6.2, "cw", None, 14)
PM = lambda x, y, z, pit=0, rol=0, yaw=0: T3(x, y, z) @ E(0, 0, yaw) @ E(0, -pit, 0) @ E(rol, 0, 0)

# 장면 1: 머리 위로 날개가 지나가고 차가 튀어 나온다
C1 = ((0, -.9, 2.4), (30, -.5, 3.9), 27)
def chase(n, t0):
    move = strip(); far(); g, w = u2(); c = car()
    def an(i):
        t = t0 + i / F; u = t + .25; x = 4 + (51 * (1 - math.exp(-u * 1.1)) if u > 0 else 34 * u); z = 1.0 + 3.7 * math.exp(-max(u, 0) * .9); r = 2.2 * math.sin(t * 2.4); M = PM(x, .4 + .5 * math.sin(t * 1.3), z, 2.2, r); g.set(M); w.set(M)
        v = max(0, t + .12); cx = -4.5 + 14.8 * oc(v / 1.5) + .5 * math.sin(max(0, v - 1.2) * 1.6); cy = -4.6 + 3.2 * ease(sg(v, .1, 1.2)); ya = 16 * math.sin(math.pi * sg(v, .1, 1.35)); c.set(T3(cx, cy, .02 * math.sin(t * 40)) @ E(0, 0, ya) @ E(0, -2.0 * (1 - sg(v, .3, 1.2)), 0)); move(62 * (t + 3))
        return dict(a=dict(wl=M @ V((0, 15.7, 2.4)), wr=M @ V((0, -15.7, 2.4)), tail=M @ V((-11, 0, 1.95)), mw=M @ V((0, 0, 0)), tw=M @ V((-7.25, 0, 0)), car=V((cx, cy, .9)), cf=V((cx - 1.4, cy + .8, 0)), cg=V((cx - 1.4, cy - .8, 0))))
    return dict(cam=C1, n=n, anim=an, a=dict(hz=HZ(C1)))
def s_a(): return chase(53, 0)
def s_j(): return chase(16, -16 / F)
# 장면 2: 구름 위로
C2 = ((26, -27, 12), (-.9, -1.9, 1.6), 29)
def s_b(n=68):
    g, w = u2(.9, False)
    def an(i):
        t = i / F; M = T3(-.8 + 1.4 * sg(t, 0, 4.5), 0, 1.2 * math.sin(t * 1.1) * .3 - 1.8 + 1.8 * ease(sg(t, 0, 2.2))) @ E(0, 0, 0) @ E(0, -13 + 11 * ease(sg(t, 1.6, 3.2)), 0) @ E(9 * math.sin(t * .9) - 10, 0, 0); g.set(M); return dict(a=dict(tail=M @ V((-11, 0, 1.95)), nose=M @ V((8.3, 0, 1.6)), wl=M @ V((0, 15.7, 2.8)), wr=M @ V((0, -15.7, 2.8)), c=M @ V((0, 0, 1.8))))
    return dict(cam=C2, n=n, anim=an, a={})
# 장면 3: 여압복 헬멧
C3 = ((3.6, .10, 1.47), (0, 0, 1.33), 60)
def s_c(n=60):
    LD.ground(lambda X, Y: X * 0, (-60, 9), (-50, 50), "rwy"); g, w = u2(.2); g.set(T3(-6.3, 5.2, 0) @ E(0, 0, -58)); w.set(T3(-6.3, 5.2, 0) @ E(0, 0, -58))
    for z_ in range(6): rod(f"ld{z_}", (-2.35, -1.05, .28 * z_ + .1), (-2.35, -.62, .28 * z_ + .1), .022, "amb")
    for y in (-1.05, -.62): rod(f"lr{y}", (-2.35, y, 0), (-2.35, y, 1.75), .028, "amb")
    with Grp() as h:                                                                     # 둥근 헬멧: 얼굴 쪽이 뚫려 있다(머리 기준, 배율 1)
        def shell(p): d = ell(p, T3(-.005, 0, .005), (.292, .296, .288)); d = np.maximum(d, -ell(p, T3(-.005, 0, .005), (.262, .266, .258))); face = np.sqrt((p[..., 1] / .215) ** 2 + ((p[..., 2] + .025) / .165) ** 2) * .16 - .16 + 9 * (p[..., 0] < 0); return np.maximum(np.maximum(d, -face), -.235 - p[..., 2])
        nets("hsh", shell, (-.33, -.33, -.28), (.33, .33, .33), "cw", .008); nets("hrm", lambda p: np.maximum(np.abs(ell(p, T3(-.005, 0, .005), (.296, .300, .292))) - .012, np.abs(np.sqrt((p[..., 1] / .215) ** 2 + ((p[..., 2] + .025) / .165) ** 2) * .16 - .172) - .012 + 9 * (p[..., 0] < 0)), (-.05, -.33, -.28), (.34, .33, .28), "ul", .008)
        rod("hrg", (0, 0, -.262), (0, 0, -.215), .235, "ul", None, 30)
        for s in (1, -1): rod(f"hpv{s}", (.02, s * .285, .02), (.02, s * .325, .02), .050, "ul", None, 18)
    with Grp() as vz: nets("viz", lambda p: np.maximum(np.maximum(np.abs(ell(p, T3(-.005, 0, .005), (.312, .316, .308))) - .007, np.sqrt((p[..., 1] / .24) ** 2 + ((p[..., 2] + .02) / .185) ** 2) * .18 - .18), .02 - p[..., 0]), (.0, -.34, -.24), (.35, .34, .22), "vis", .008)
    wd = dict(top="suit", bot="suit", boot="boot", hand="suitd", hat="hair", cargo=False)
    def build(p, i):
        t = i / F; k = ease(sg(t, .25, 1.05)); bn = .02 * math.exp(-(t - 1.05) * 9) * math.cos((t - 1.05) * 30) if t > 1.05 else 0; dz = .52 * (1 - k) + bn; dn = ease(sg(t, 1.65, 2.05)); off = ease(sg(t, 1.15, 1.6)); wv = ease(sg(t, 2.5, 2.9)); q0 = pose(head=(-2, 3 * math.sin(t * 2), 7 * math.sin(t * 1.6) * (t > 1.2)))
        H = DD.doll("q_", q0, wd, (), I4, cut=("head", "legs", "boot0", "boot1", "top", "hand0", "hand1"))["Mh"]; HM = H @ T3(0, 0, dz) @ Matrix.Scale(U, 4); hd = lambda s: HM @ V((.02, s * .330, .02)); lo = lambda s: V((.22, s * .30, .86)); pt = lambda s: hd(s).lerp(lo(s), off)
        if dn > 0 and t < 2.4: vr = HM @ V((.12, -.37, .20 - .20 * dn)); R_ = pt(-1).lerp(vr, ease(sg(t, 1.5, 1.7)) * (1 - ease(sg(t, 2.15, 2.4))))
        else: R_ = pt(-1).lerp(V((.34, -.42, 1.42 + .03 * math.sin(t * 9))), wv)
        r = person("s", DD.reach(q0, I4, hl=pt(1), hr=R_), wd, ("belt",), res=.012); h.set(HM); vz.set(HM @ T3(-.005, 0, .005) @ E(0, -78 * (1 - dn), 0) @ T3(.005, 0, -.005)); nets("nrg", lambda q: np.maximum(np.abs(np.hypot(q[..., 0] - H.translation.x, q[..., 1]) - .305) - .030, np.abs(q[..., 2] - (H.translation.z - .335)) - .030), (H.translation.x - .4, -.4, H.translation.z - .42), (H.translation.x + .4, .4, H.translation.z - .25), "ul", .012)
        a = r["chest"]; Mc = r["Mc"]; [rod(f"hs{k}", Mc @ V((.20 + .05 * math.sin(3.14 * k / 6), .10 + .16 * k / 6, .03 - .13 * math.sin(1.57 * k / 6))), Mc @ V((.20 + .05 * math.sin(3.14 * (k + 1) / 6), .10 + .16 * (k + 1) / 6, .03 - .13 * math.sin(1.57 * (k + 1) / 6))), .024, "ul") for k in range(6)]; rod("hsv", Mc @ V((.17, .10, .03)), Mc @ V((.215, .10, .03)), .045, "tail", None, 14); rod("hsw", Mc @ V((.17, -.10, .03)), Mc @ V((.215, -.10, .03)), .045, "cg", None, 14)
        return dict(a=dict(head=H.translation.copy(), helm=HM @ V((0, 0, .29)), vis=HM @ V((.31, 0, -.02)), chest=a, hr=r["hr"]))
    return loop(n, build, C3, a=dict(hz=HZ(C3)))
# 장면 4: 이륙, 보조바퀴 툭
C4 = ((1.3, 11.6, 1.25), (-7.0, 3.2, 2.0), 30)
CLB = lambda d: 2.0 * (1 - math.exp(-.9 * d ** 1.6)) + .25 * d
def s_d(n=68):
    move = strip(-420); g, w = u2(.1); P_ = [pogo("pa"), pogo("pb")]; up = .85
    def an(i):
        t = i / F; z = 0 if t < up else CLB(t - up); x = -3 + 1.5 * t + (0 if t < up else .5 * (t - up) ** 2); M = PM(x, 0, z + .012 * math.sin(t * 50) * (t < up), 0 if t < up else min(8, 7 * (t - up)), 1.0 * math.sin(t * 3) * (t > up)); g.set(M); w.set(M); move(40 * (t + 1)); a = {}
        for j, s in enumerate((1, -1)):
            rel = up + (.42 if s > 0 else .60); at = lambda tt: PM(-3 + 1.5 * tt + (0 if tt < up else .5 * (tt - up) ** 2), 0, 0 if tt < up else CLB(tt - up), 0 if tt < up else min(8, 7 * (tt - up))) @ T3(-.35, s * PY, 1.70)
            if t < rel: Q_ = at(t)
            else:
                q = t - rel; p0 = at(rel).translation; h0 = p0.z - 1.56; tb, z_ = 0, h0; T0 = math.sqrt(2 * max(h0, .05) / 9.8); hs = [(0, T0, h0, 0)]; v = 9.8 * T0 * .55; ta = T0
                for _ in range(4): d_ = 2 * v / 9.8; hs.append((ta, d_, 0, v)); ta += d_; v *= .55
                zz = 0
                for a0, d_, hh, vv in hs:
                    if a0 <= q < a0 + d_: e = q - a0; zz = hh + vv * e - 4.9 * e * e
                tilt = 88 * ease(sg(q, T0 * .8, T0 + .9)); Q_ = T3(p0.x - .75 * q, p0.y - .62 * q * s, 1.56 * (1 - tilt / 88 * .84) + max(0, zz)) @ E(0, 0, 100 * q * s) @ E(tilt, 0, 0) @ E(0, 0, 160 * q)
            P_[j].set(Q_); a[f"p{j}"] = Q_ @ V((0, 0, -.8)); a[f"q{j}"] = Q_ @ V((0, 0, -1.4))
        return dict(a={**a, "mw": M @ V((0, 0, 0)), "nose": M @ V((8.3, 0, 1.6)), "wt": M @ V((-.3, 15.7, 2.0)), "slot": M @ V((-.35, PY, 1.95))})
    return dict(cam=C4, n=n, anim=an, a=dict(hz=HZ(C4)))
# 장면 5: 밑에서 올려다본다
def s_e(n=68):
    g, w = u2(.7, False)
    with Grp() as dl:
      for x in (.0, -7.0): bx(f"dl{x}", T3(x, 0, .97 if x == 0 else 1.165), (.75 if x == 0 else .5, .012, .02), "us", 0); [bx(f"dc{x}{e}", T3(x + e, 0, .975 if x == 0 else 1.17), (.012, .30, .02), "us", 0) for e in ((-.75, .75) if x == 0 else (-.5, .5))]
    def an(i):
        t = i / F; q = ease(sg(t, 2.3, 3.5)); M = E(5 * math.sin(t * 1.2), 0, 0) @ E(0, 0, 40 + 5 * math.sin(t * .8) - 14 * q); g.set(M); dl.set(M); c = M @ V((-1.6 - 1.6 * q, 0, 1.6)); c0 = c + V((0, -9, -35)).lerp(V((0, -9, -15.5)), q); return dict(cam=(tuple(c0), tuple(c), 27), a=dict(wl=M @ V((-.3, PY, 2.0)), wr=M @ V((-.3, -PY, 2.0)), b=M @ V((0, 0, .95)), b2=M @ V((-7, 0, 1.15)), c=M @ V((-3, 0, 1.0))))
    return dict(cam=((0, -9, -33), (0, 0, 1.6), 27), n=n, anim=an, a={}, sun=(.35, -.75, -.25), amb=.30)
# 장면 6: 옆모습 + 자전거
CX = -1.7; C6 = ((CX, -44, 1.0), (CX, 0, 1.75), 38)
def bike(name="bk"):
    """자전거(바퀴 사이 1.1m): 원점 = 앞바퀴가 땅에 닿는 자리"""
    WB, R_ = 1.10, .34
    with Grp() as fr_:
        P_ = dict(h=(-.22, 0, .92), f=(0, 0, R_), r=(-WB, 0, R_), b=(-.64, 0, .30), s=(-.80, 0, .86), hb=(-.20, 0, .80)); L_ = lambda a, b, r, c="tail": rod(f"{name}{a}{b}", P_[a], P_[b], r, c)
        L_("h", "f", .020); L_("hb", "b", .024); L_("hb", "s", .022); L_("s", "b", .022); L_("s", "r", .016); L_("b", "r", .016); rod(name + "hh", (-.24, -.24, 1.02), (-.24, .24, 1.02), .016, "steel"); rod(name + "st", P_["h"], (-.24, 0, 1.02), .018, "steel"); bx(name + "sd", T3(-.83, 0, .93), (.13, .06, .03), "rub", .02); rod(name + "sp", P_["s"], (-.82, 0, .92), .014, "steel"); rod(name + "cr", (-.64, -.03, .30), (-.64, .03, .30), .085, "ul", None, 16)
    ws = []
    for j, x in enumerate((0, -WB)):
        with Grp() as g:
            for k in range(20): a, b = 6.2832 * k / 20, 6.2832 * (k + 1) / 20; rod(f"{name}t{j}{k}", (R_ * math.cos(a), 0, R_ * math.sin(a)), (R_ * math.cos(b), 0, R_ * math.sin(b)), .030, "rub", None, 7)
            for k in range(8): a = 6.2832 * k / 8; rod(f"{name}s{j}{k}", (0, 0, 0), (R_ * math.cos(a), 0, R_ * math.sin(a)), .007, "cw", None, 5)
            rod(f"{name}u{j}", (0, -.05, 0), (0, .05, 0), .035, "steel", None, 10)
        ws.append((g, x))
    def put(M, ang): fr_.set(M); [g.set(M @ T3(x, 0, R_) @ E(0, ang, 0)) for g, x in ws]
    return put
def s_f(n=68):
    """뒤: 활주로 위를 낮게 나는 U-2(옆). 앞: 같은 화면 간격으로 바퀴가 맞는 자전거"""
    move = strip(-160, apron=-1); far(); g, w = u2(.5); put = bike(); K_ = 6.30 / 7.25 * 1.0; D0 = -44; s0 = 7.25 / 1.10                    # 비행기 바퀴 사이 7.25m
    dist = 44 / s0; yb = -44 + dist * 1.0; sc = 1.0                                       # 거리 비 = 바퀴 간격 비 → 화면에서 간격이 똑같다
    def an(i):
        t = i / F; k = oc(sg(t, .45, 1.7)); M = PM(0, 0, 1.55 + .12 * math.sin(t * 2.2), 0, .8 * math.sin(t * 1.7)); g.set(M); w.set(M); e = 1 - k; xb = CX - CX / s0 - 2.9 * e; zb = 0; B = T3(xb, yb, zb); put(B, (xb * 180 / math.pi / .34) + 520 * t); move(46 * (t + 1)); a = dict(mw=M @ V((0, 0, 0)), tw=M @ V((-7.25, 0, 0)), bf=B @ V((0, 0, .68)), br=B @ V((-1.10, 0, .68)), bg=B @ V((-.5, 0, 0)), nose=M @ V((8.3, 0, 1.6)))
        return dict(a=a)
    return dict(cam=C6, n=n, anim=an, a=dict(hz=HZ(C6)))
# 장면 7·8: 꼬리 바로 뒤의 차(화면 왼쪽으로 달린다)
def driver(M, t, name="dv"):
    """운전하는 U-2 조종사: 모자·무전 헤드셋, 오른손엔 무전기"""
    A_ = M @ T3(-.34, .40, .15); ps = pose(pel=(0, 0, .54), hip=(-4, 0, 0), chest=(6, 0, 0), head=(-3, 0, 46 + 8 * math.sin(t * 2.3)), fl=(.40, .1, .3), fr=(.40, -.1, .3)); w = dict(top="uni", hat="cap", hatc="blue", size=.66, anchor="pel", cargo=False); L_ = lambda v: M @ V(v)
    H = DD.doll("q_", ps, w, (), A_, cut=("head", "legs", "boot0", "boot1", "top", "hand0", "hand1")); mic = H["Mh"] @ V((.24, .10, -.13)); r = person(name, DD.reach(ps, A_, hl=L_((.50, .50, 1.10)), hr=mic, size=.66), w, (), M=A_, cut=("legs", "boot0", "boot1"), res=.013); h = r["hr"]; bx(name + "rd", Matrix.Translation(h) @ M.to_3x3().to_4x4(), (.035, .03, .07), "rub", .01); rod(name + "ra", h + V((0, 0, .06)), h + V((0, 0, .20)), .008, "rub")
    for s in (1, -1): rod(f"{name}ea{s}", H["Mh"] @ V((0, s * .185, -.01)), H["Mh"] @ V((0, s * .225, -.01)), .055, "rub", None, 14)
    return r, H["Mh"].translation.copy()
C7 = ((-.3, 9.2, 1.9), (-.1, 0, 2.3), 23)
def s_g(n=60):
    move = strip(-160, apron=1); g, w = u2(.5); c = car(True)
    def build(p, i):
        t = i / F; cx = -2.4 + 1.9 * oc(sg(t, 0, .9)) + .12 * math.sin(t * 2); C = T3(cx, .9, .012 * math.sin(t * 43)) @ E(0, .5 * math.sin(t * 9), 0); c.set(C); M = PM(12.9 + .25 * math.sin(t * 1.4), 0, 1.5 + .16 * math.sin(t * 2.1), 1.5, 1.4 * math.sin(t * 1.7)); g.set(M); w.set(M); move(49 * (t + 1)); r, hd = driver(C, t)
        k = ease(sg(t, .7, 1.7)); cam = (mix(C7[0], (-.5, 6.1, 1.75), k), mix(C7[1], (-.45, 0, 1.92), k), 23 + 4 * k); return dict(cam=cam, a=dict(head=hd, tail=M @ V((-11, 0, 1.95)), tw=M @ V((-7.25, 0, 0)), car=C @ V((0, 0, 1.6)), rf=C @ V((-1.42, .95, 0)), ff=C @ V((1.45, .95, 0)), hz=HZ(cam)))
    return dict(loop(n, build, C7, a=dict(hz=HZ(C7))))
C8 = ((-.6, 27, 2.6), (-.6, 0, 3.2), 20)
def hgt(t): return 3.05 - 1.0 * sg(t, .1, .75) - 1.0 * sg(t, .85, 1.45) - 1.05 * ease(sg(t, 1.5, 2.15)) + .10 * math.sin(math.pi * sg(t, 2.15, 2.45))
def s_h(n=53):
    move = strip(-160, apron=1); g, w = u2(.45); c = car()
    def an(i):
        t = i / F; h = max(0, hgt(t)); M = PM(3.4, 0, h, 1.2 * (h > .1), 1.2 * math.sin(t * 1.9) * min(1, h)); g.set(M); w.set(M); C = T3(-7.9 + .3 * math.sin(t * 1.7), 1.2, .02 * math.sin(t * 41)); c.set(C); move(46 * (t + 1)); return dict(a=dict(mw=M @ V((0, .3, 0)), tw=M @ V((-7.25, .2, 0)), gm=V((3.4, .3, 0)), gt=V((-3.85, .2, 0)), car=C @ V((0, 0, 1.6)), rf=C @ V((-1.42, .95, 0)), bot=M @ V((0, .8, 0)), nose=M @ V((8.3, 0, 1.6))))
    return dict(cam=C8, n=n, anim=an, a=dict(hz=HZ(C8)))
# 장면 9: 운전석에서
C9 = ((-.42, .06, 1.14), (3.2, .02, .91), 24)
def s_i(n=37):
    move = strip(-60); far(); g, w = u2(.6)
    bx("dsh", T3(.62, 0, .80), (.22, 1.1, .16), "rub", .06); bx("dst", T3(.70, 0, .965), (.26, 1.1, .012), "us", .01); nets("hod", lambda p: np.maximum(cone(p, (.52, .12, .92), (.62, .12, .92), .19, .19), np.maximum(.86 - p[..., 2], .41 - p[..., 0])), (.2, -.3, .7), (.85, .5, 1.2), "rub", .012)
    rod("gsb", (.395, .12, .925), (.40, .12, .925), .150, "cw", None, 40); rod("gsf", (.385, .12, .925), (.392, .12, .925), .138, "us", None, 40)
    dv = lambda a: V((0, -math.sin(a), math.cos(a)))                                    # 화면에서 시계 방향 = -Y쪽
    for k in range(13): a = R(-125 + 250 * k / 12); q = V((.380, .12, .925)); rod(f"tc{k}", q + dv(a) * .104, q + dv(a) * .128, .0042 if k % 3 else .007, "amb" if k < 9 else "tail", None, 6)
    with Grp() as nd: rod("ndl", (.372, 0, -.03), (.372, 0, .108), .0075, "tail", .003, 8); rod("ndc", (.366, 0, 0), (.378, 0, 0), .018, "cw", None, 14)
    for s in (1, -1): rod(f"apl{s}", (.95, s * .95, .90), (.10, s * .72, 1.72), .045, "cw")
    rod("rof", (.12, -.8, 1.70), (.12, .8, 1.70), .05, "cw");
    with Grp() as sw:
        for k in range(28): a, b = 6.2832 * k / 28, 6.2832 * (k + 1) / 28; rod(f"sw{k}", (0, .235 * math.sin(a), .235 * math.cos(a)), (0, .235 * math.sin(b), .235 * math.cos(b)), .020, "us", None, 9)
        for s in (1, -1):
            nets(f"hn{s}", lambda p, s=s: smin(cone(p, (-.015, s * .235, .03), (-.01, s * .235, .10), .046, .044), cone(p, (-.03, s * .20, .10), (.0, s * .185, .12), .022, .022), .015), (-.12, s * .235 - .12, -.05), (.08, s * .235 + .12, .2), "skind", .007); nets(f"cu{s}", lambda p, s=s: cone(p, (-.05, s * .25, .02), (-.40, s * .36, -.26), .052, .085) - .006 * vn(p / .04), (-.6, s * .3 - .25, -.45), (.0, s * .3 + .25, .12), "uni", .011)
    def an(i):
        t = i / F; sp = 1 - math.exp(-t * 2.1); a = -125 + 250 * (.10 + .60 * sp) + 1.6 * math.sin(t * 31) * sp; nd.set(T3(0, .12, .925) @ E(a, 0, 0)); sw.set(T3(.30, .12, .74) @ E(0, 24, 0) @ E(7 * math.sin(t * 2.6), 0, 0)); u = t / 2; M = PM(118 - 46 * u, 1.5 - 1.5 * u, 17 - 8.5 * u, 2, 3 * math.sin(t * 2)); g.set(M); w.set(M); move(20 * t + 30 * t * t); return dict(a=dict(gc=V((.37, .12, .925)), pl=M @ V((0, 0, 1.8)), wl=M @ V((0, 15.7, 2.4)), wr=M @ V((0, -15.7, 2.4))))
    return dict(cam=C9, n=n, anim=an, a=dict(hz=HZ(C9)))
SHOTS = dict(a=s_a, j=s_j, b=s_b, c=s_c, d=s_d, e=s_e, f=s_f, g=s_g, h=s_h, i=s_i)
if __name__ == "__main__": main(SHOTS)
