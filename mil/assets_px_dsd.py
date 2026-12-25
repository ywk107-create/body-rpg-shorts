"""MD94 대성동 3D: 가을 논 사이 마을(town, 내려오는 카메라)·협정 뒤의 두 마을(pair)·추수하는 주민(farm)·학교(school)·게양대 올려보기(mast)·두 게양대 높이 비교(two).
마을 배치·건물은 모두 개략(실제 위치·모습 아님). 초소·철책·경비 시설은 넣지 않는다. 깃발은 무늬 없는 천.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_dsd.py <샷> out/px3_md94 [장 번호,…]"""
from assets_px_land import *
from assets_px_hotpack import _wrap
from assets_px_1950 import scatter, spots
def gable(n, M, w, d, h, r, c="red", wall="cream"):
    """박공지붕 집: w(정면 폭)·d·벽 높이 h·지붕 높이 r"""
    bx(n + "b", M @ T3(0, 0, h / 2), (w / 2, d / 2, h / 2), wall, .02); e = .45; P = [(-w / 2 - e, -d / 2 - e, h - .15), (w / 2 + e, -d / 2 - e, h - .15), (w / 2 + e, 0, h + r), (-w / 2 - e, 0, h + r), (w / 2 + e, d / 2 + e, h - .15), (-w / 2 - e, d / 2 + e, h - .15)]
    mesh(n + "r", [M @ V(p) for p in P] + [M @ V((x, y, z + .22)) for x, y, z in P], [(6, 7, 8, 9), (9, 8, 10, 11), (0, 3, 2, 1), (3, 5, 4, 2), (0, 1, 7, 6), (5, 11, 10, 4), (0, 6, 9, 3), (3, 9, 11, 5), (1, 2, 8, 7), (2, 4, 10, 8)], c)
    mesh(n + "g", [M @ V(p) for p in ((-w / 2, -d / 2, h), (-w / 2, d / 2, h), (-w / 2, 0, h + r), (w / 2, -d / 2, h), (w / 2, d / 2, h), (w / 2, 0, h + r))], [(0, 2, 1), (3, 4, 5)], wall)
def win(n, M, w=.55, h=.55, lit=False): bx(n + "f", M, (w + .10, .06, h + .10), "cream" if not lit else "wood", 0); bx(n + "g", M @ T3(0, -.05, 0), (w, .04, h), "winl" if lit else "glass", 0); bx(n + "m", M @ T3(0, -.09, 0), (.04, .03, h), "cream", 0)
RC = ("red", "blue", "asph", "teal", "brickw", "wood")
def house(k, x, y, z, yaw, s=1.0):
    M = T3(x, y, z) @ E(0, 0, yaw); rn = random.Random(k); w, d = 9.5 * s * rn.uniform(.9, 1.15), 6.4 * s; gable(f"h{k}", M, w, d, 3.0 * s, 1.9 * s, RC[k % 6], "cream" if k % 4 else "wall")
    for j, u in enumerate((-.30, .28)): win(f"hw{k}{j}", M @ T3(w * u, -d / 2 - .02, 1.6 * s), .75 * s, .6 * s, (k + j) % 3 == 0)
    bx(f"hd{k}", M @ T3(-.1, -d / 2 - .04, 1.05 * s), (.5 * s, .06, 1.05 * s), "wood", 0); win(f"hv{k}", M @ T3(w / 2 + .02, 0, 1.6 * s) @ E(0, 0, 90), .6 * s, .55 * s)
    if k % 3 == 0: bx(f"hs{k}", M @ T3(-w / 2 - 2.0, .5, 1.1), (1.7, 2.0, 1.1), "wall", .02); bx(f"hs2{k}", M @ T3(-w / 2 - 2.0, .5, 2.28) @ E(0, 6, 0), (2.0, 2.3, .08), "steel", 0)
    if k % 4 == 1: rod(f"hy{k}", M @ V((w * .28, d * .1, 4.4 * s)), M @ V((w * .28, d * .1, 5.6 * s)), .30, "brickw")
FL = [0, 1.0]                                                                        # 들판 가운데 y, 앞뒤 늘림
def flat(x, y): y = (np.asarray(y, float) - FL[0]) / FL[1]; return np.clip(1 - (np.hypot(np.asarray(x, float) / 1.25, np.where(y < 0, y * .45, y)) - 210) / 160, 0, 1)
def hh(x, y): x, y = np.asarray(x, float), np.asarray(y, float); f = 1 - flat(x, y); f = f * f * (3 - 2 * f); return (fb(x * .02, y * .02, 4, 3) - .5) * 1.2 + f * (12 + 150 * fb(x * .0042, y * .0042, 12, 5) ** 1.5 * 1.6)
A0 = R(18); CA, SA = math.cos(A0), math.sin(A0)
def fields(X, Y):
    """논: 비스듬한 네모 칸마다 익은 벼·초록·벤 논, 사이는 흙 둑"""
    u, v = X * CA + Y * SA, -X * SA + Y * CA; v2 = v + 7 * np.sin(u / 90); a, b = np.floor(u / 30), np.floor(v2 / 17); du, dv = np.abs(u / 30 - a - .5) * 30, np.abs(v2 / 17 - b - .5) * 17; q = (np.sin(a * 12.9 + b * 78.2) * 43758.5) % 1
    k = np.where(q < .56, 1, np.where(q < .72, 2, np.where(q < .88, 3, 4))); k = np.where((du > 13.5) | (dv > 7.2), 0, k); hill = flat(X, Y) < .93 + .1 * (fb(X * .05, Y * .05, 8) - .5); k = np.where(hill, np.where(fb(X * .03, Y * .03, 9) > .56, 5, 6), k); return k
FN = ["soil", "mustard", "khaki", "uni", "soil", "uni2", "uni2"]
def land(nx=640, ny=620, x=(-900, 900), y=(-420, 1500), cy=0, p=2.0):
    vil = lambda X, Y: ((np.abs(X + 5) < 74) & (np.abs(Y - 34) < 40)); road = lambda X, Y: (np.abs(Y + 11 + 5 * np.sin(X / 60)) < 3.0) | ((np.abs(X - 2) < 2.0) & (np.abs(Y - 34) < 46)) | ((np.abs(Y - 34) < 1.8) & (np.abs(X + 5) < 72)) | ((np.abs(X + 5 + .25 * (Y + 10)) < 2.4) & (Y < -10) & (Y > -400))
    def f(X, Y): k = fields(X, Y); k = np.where(vil(X, Y), np.where(fb(X * .12, Y * .12, 6) > .50, 2, 3), k); return np.where(road(X, Y), 7, k)
    return ground(hh, x, y, (f, FN + ["wall"]), nx, ny, "gnd", p, 0, cy)
def trees(n=5200, seed=2, near=True):
    P = spots(n, (-850, 850), (-300, 1300), lambda X, Y: (flat(X, Y) < .80) & (fb(X * .012, Y * .012, 31) > .34), seed); scatter("fr", hh, P, 12, "grass", False, seed)
    if near:
        rn = random.Random(8)
        for k in range(26): x, y = rn.uniform(-84, 72), rn.choice((rn.uniform(74, 86), rn.uniform(-6, 4), rn.uniform(28, 40))); tree(k, x, y, float(hh(x, y)), rn.uniform(4, 7))
def tree(k, x, y, z, h):
    rod(f"tt{k}", (x, y, z), (x, y, z + h * .5), h * .035, "wood", h * .02, 6); c = np.array([x, y, z + h * .66]); r = h * .30
    nets(f"tl{k}", lambda p: np.linalg.norm((p - c) / np.array([1, 1, 1.15]), axis=-1) - r * (.55 + .85 * vn((p - c) / (r * .55) + k * 3.1)), c - r * 1.5, c + r * 1.6, ("uni", "uni2", "mustard", "rust")[k % 4], r / 7)
def cloth(n, p, w, h, i, N_=24, c="cream", wind=1.0):
    """무늬 없는 깃발: 깃대에서 멀수록 크게 물결"""
    a, b = 26, 12; vs = []; ph = 6.2832 * i / N_
    for v in range(b + 1):
        for u in range(a + 1): s = u / a; vs.append((p[0] + w * s * (.97 + .02 * math.sin(ph)), p[1] + h * .20 * wind * s ** .8 * math.sin(s * 9.2 - ph + v * .10), p[2] - h * v / b - h * .20 * s * s + h * .07 * s * math.sin(s * 7 - ph)))
    mesh(n, vs, [(v * (a + 1) + u, v * (a + 1) + u + 1, (v + 1) * (a + 1) + u + 1, (v + 1) * (a + 1) + u) for v in range(b) for u in range(a)], c, True)
def mast(n, x, y, z, H_, b=5.5, t=1.3, k=16, r=.32, c="cream"):
    """철골 게양대(개략): 네 기둥 + 가새 + 받침 + 꼭대기 깃대"""
    o0 = set(bpy.data.objects); L_ = H_ * .90; q = lambda u, s: (lambda w: V((x + s[0] * w, y + s[1] * w, z + L_ * u)))((b * (1 - u) ** 1.35 + t * (1 - (1 - u) ** 1.35)) / 2); C = ((-1, -1), (1, -1), (1, 1), (-1, 1)); us = [1 - (1 - i / k) ** 1.12 for i in range(k + 1)]
    for i in range(k):
        for j in range(4):
            a, a2, d, d2 = q(us[i], C[j]), q(us[i + 1], C[j]), q(us[i], C[(j + 1) % 4]), q(us[i + 1], C[(j + 1) % 4]); rod(f"{n}l{i}{j}", a, a2, r, c, verts=6); rod(f"{n}h{i}{j}", a2, d2, r * .6, c, verts=5); rod(f"{n}x{i}{j}", a, d2, r * .5, c, verts=5); rod(f"{n}y{i}{j}", d, a2, r * .5, c, verts=5)
        if i % 4 == 3: w = (q(us[i + 1], C[1]) - q(us[i + 1], C[0])).length / 2 + .7; bx(f"{n}p{i}", T3(x, y, z + L_ * us[i + 1]), (w, w, .18), "cream", 0)
    new = [o for o in bpy.data.objects if o not in o0]; bpy.context.view_layer.update(); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in new]; bpy.context.view_layer.objects.active = new[0]; bpy.ops.object.join()     # 한 덩이로: 가는 철골마다 외곽선이 생겨 새까매지지 않게
    bx(n + "bs", T3(x, y, z + .5), (b * .72, b * .72, .7), "wall", .05); rod(n + "t", (x, y, z + L_), (x, y, z + H_), r * 1.1, "cream", r * .8); return V((x, y, z + H_))
HS = [(-62, 20), (-45, 21), (-28, 19), (-12, 21), (18, 20), (35, 21), (52, 19), (-60, 47), (-44, 48), (-27, 46), (-11, 48), (17, 47), (34, 48), (51, 46), (-52, 64), (-34, 66), (-16, 64), (18, 65), (36, 66), (-61, 4), (-43, 3), (-26, 5), (18, 4), (36, 3)]
def village(mst=True, sch=True):
    for k, (x, y) in enumerate(HS): house(k, x, y, float(hh(x, y)), random.Random(k).uniform(-9, 9) + (180 if k % 7 == 5 else 0), 1.0)
    if sch: school(T3(86, 26, float(hh(86, 26))) @ E(0, 0, -6), .9, 1)
    return mast("m", 68, 62, float(hh(68, 62)), 99.8, 7, 1.6, 16, .42) if mst else None
def school(M, s=1.0, lo=0):
    """2층 학교: 창 줄·현관·시계·지붕 난간"""
    S0 = M @ Matrix.Scale(s, 4); w, d, h = 15, 5, 7.2; bx("sb", S0 @ T3(0, 0, h / 2), (w * s, d * s, h / 2 * s), "cream", .03); bx("sr", S0 @ T3(0, 0, h + .2), ((w + .4) * s, (d + .4) * s, .28 * s), "teal", .02); bx("sm", S0 @ T3(0, 0, 3.75), ((w + .06) * s, (d + .06) * s, .22 * s), "brickw", 0); bx("sq", S0 @ T3(0, 0, .35), ((w + .08) * s, (d + .08) * s, .38 * s), "wall", 0)
    for z in (2.05, 5.55):
        for k in range(9):
            if z < 3 and k == 4: continue
            win(f"sw{z}{k}", S0 @ T3(-12.4 + k * 3.1, -d - .03, z), 1.05 * s, .85 * s, (k + (z > 3)) % 4 == 1)
    bx("sc", S0 @ T3(0, -.6, 4.9), (2.3 * s, (d + .1) * s, 4.9 * s), "brickw", .02); bx("sct", S0 @ T3(0, -.6, 9.95), (2.6 * s, (d + .4) * s, .22 * s), "cream", 0); bx("sd", S0 @ T3(0, -d - .78, 1.45), (1.25 * s, .06 * s, 1.4 * s), "glass", 0); bx("sd2", S0 @ T3(0, -d - .84, 1.45), (.06 * s, .06 * s, 1.4 * s), "cream", 0); bx("scan", S0 @ T3(0, -d - 1.7, 3.2), (2.4 * s, 1.1 * s, .12 * s), "cream", .01); [rod(f"scp{j}", S0 @ V((j * 2.1, -d - 2.5, 0)), S0 @ V((j * 2.1, -d - 2.5, 3.2)), .10 * s, "cream") for j in (-1, 1)]
    k = 26; o = S0 @ V((0, -d - .76, 7.6)); mesh("ck", [S0 @ V((1.05 * math.cos(6.2832 * i / k), -d - .76, 7.6 + 1.05 * math.sin(6.2832 * i / k))) for i in range(k)], [tuple(range(k))], "cream"); rod("ckh", o + V((0, -.06, 0)), S0 @ V((-.42, -d - .82, 7.95)), .06 * s, "gun"); rod("ckm", o + V((0, -.06, 0)), S0 @ V((.1, -d - .82, 8.45)), .05 * s, "gun")
def s_town():
    """하늘에서 마을로 내려온다(60장)"""
    land(); trees(); top = village()
    def b(f, i):
        u = ease(i / 59); cloth("fl", (top.x, top.y, top.z - .3), 19, 12.5, i * 1.0, 24)
        return dict(cam=((150 - 60 * u, -330 + 120 * u, 215 - 95 * u), (8 + 16 * u, 34 + 6 * u, 18 + 8 * u), 43 - 3 * u), a=dict(v=V((-5, 30, 6)), s=V((86, 24, 9)), top=top, hz=V((0, 90000, 150))))
    return dict(cam=((150, -330, 215), (8, 34, 18), 43), n=60, anim=_wrap(b, 60), sun=(1.0, -.35, .62))
def s_pair():
    """들판을 사이에 둔 마을 두 곳(게양대 없던 때, 44장)"""
    FL[:] = [130, 1.5]
    land(y=(-420, 1700), cy=150, p=1.8); trees(6000, 4, False)
    for k in range(13): x, y = -92 + (k % 5) * 15 + 4 * (k // 5), 0 + (k // 5) * 20; house(k, x, y, float(hh(x, y)), 6 * math.sin(k * 2.1), 1.15)
    for k in range(13): x, y = 36 + (k % 5) * 18 + 3 * (k // 5), 205 + (k // 5) * 26; house(40 + k, x, y, float(hh(x, y)), 7 * math.sin(k * 1.7), 1.45)
    def b(f, i): u = i / 44; return dict(cam=((40 - 45 * u, -320 + 25 * u, 200), (-2, 130, 0), 36), a=dict(s=V((-58, 20, 12)), n=V((74, 230, 14)), hz=V((0, 90000, 200))))
    return dict(cam=((40, -320, 200), (-2, 130, 0), 36), n=44, anim=_wrap(b, 44), sun=(1.0, -.35, .62))
FARM = (dict(top="red", bot="denim", boot="boot", hat="bucket", hatc="cream", cuff=.95, shaft=.45, cargo=False, det=False), dict(top="blue", bot="khaki", boot="boot", hat="bucket", hatc="khaki", cuff=.95, shaft=.45, cargo=False, det=False), dict(top="cream", bot="uni2", boot="boot", hat="bucket", hatc="mustard", cuff=.95, shaft=.45, cargo=False, det=False))
def rice(n, x0, x1, y0, y1, st, seed, skip=lambda x, y: False):
    rn = random.Random(seed); P = [(x + rn.uniform(-.06, .06), y + rn.uniform(-.05, .05), 0) for x in np.arange(x0, x1, st) for y in np.arange(y0, y1, st * 1.1) if not skip(x, y)]
    tufts(n, P, .62, "mustard", 9, seed, (.55, .05), .010); tufts(n + "g", P[::2], .50, "uni", 5, seed + 1, (.45, .05), .012)
def s_farm():
    """황금 논에서 벼를 베어 묶는 주민들(24장 반복)"""
    ground(lambda X, Y: np.where(Y > 60, 0, 0) + (fb(X * .8, Y * .8, 4) - .5) * .10 + np.clip((np.asarray(Y, float) - 170) / 200, 0, 1) ** 1.6 * 70 * (.4 + fb(X * .012, Y * .012, 5)), (-260, 260), (-5, 700), (lambda X, Y: np.where(Y > 150, 5, np.where((np.abs(Y - 9.5) < .7) | (np.abs(Y - 26) < .8), 0, np.where(Y > 8, 1, 4))), FN), 260, 300)
    rice("r1", -4.5, 5.5, 2.3, 8.6, .20, 1); rice("r2", -10, 12, 10.6, 16, .34, 2); rice("r0", -3, 3.6, -1.9, -1.35, .16, 5)
    rn = random.Random(4); tufts("st", [(rn.uniform(-4, 5), rn.uniform(-1.2, 2.2), 0) for _ in range(150)], .10, "khaki", 6, 9, (.1, 0), .012)
    for k, (x, y) in enumerate(((-1.55, 1.75), (1.9, 1.85), (-2.9, 1.95))): nets(f"sh{k}", lambda p, x=x, y=y: np.maximum(np.hypot(p[..., 0] - x, p[..., 1] - y) - (.13 + .16 * np.abs(p[..., 2] - .34) ** 1.2 / .4) - .035 * (vn(np.stack([np.arctan2(p[..., 1] - y, p[..., 0] - x) * 5, p[..., 2] * 3, 0 * p[..., 0]], -1)) - .3), np.abs(p[..., 2] - .42) - .42), (x - .4, y - .4, -.02), (x + .4, y + .4, .9), "mustard", .022); [rod(f"sb{k}{j}", (x + .135 * math.cos(j), y + .135 * math.sin(j), .36), (x + .135 * math.cos(j + 1), y + .135 * math.sin(j + 1), .36), .018, "wood", verts=5) for j in range(7)]
    for k in range(9): x = -24 + k * 6.6; house(k + 3, x, 44 + 5 * (k % 3), .2, random.Random(k).uniform(-12, 12), .85)
    for k in range(8): tree(k, -26 + k * 7.6, 38 + 3 * (k % 2), .1, 5.2 + k % 3)
    scatter("fr", lambda X, Y: np.clip((np.asarray(Y, float) - 170) / 200, 0, 1) ** 1.6 * 70 * (.4 + fb(np.asarray(X) * .012, np.asarray(Y) * .012, 5)), spots(500, (-220, 220), (200, 420), lambda X, Y: X == X, 3), 12, "grass")
    def b(f, i):
        for j, (x, y, yw, ph) in enumerate(((-.62, 1.15, 62, 0), (.75, 1.0, 118, .45), (3.0, 4.9, 96, .7))):
            s = math.sin(6.2832 * (f + ph)); c = math.cos(6.2832 * (f + ph)); up = j == 1
            k = pose(pel=(-.10, 0, .80 if not up else .84), hip=(38 + 3 * s if not up else 22 + 4 * s, 0, 5 * s), chest=(20 + 3 * s if not up else 12, 0, 6 * s), head=(-22, 0, 0), hl=(.52, .10, .50) if not up else (.40, .14, .82 + .05 * s), hr=(.52 + .10 * s, -.18 - .06 * c, .36 + .05 * c) if not up else (.40, -.14, .82 + .05 * s), el=(-.2, 1, 0), er=(-.2, -1, 0), gl=(.8, 0, -.7), gr=(.9, .2, -.4), fl=(.20, .15, .09), fr=(-.12, -.15, .09), kl=(1, .2, .1), kr=(1, -.2, .1), grip=.8)
            q = person(f"p{j}", k, dict(FARM[j], nape=-.19), (), M=T3(x, y, 0) @ E(0, 0, yw), res=.0115 if j < 2 else .016)
            if up: h = (q["hl"] + q["hr"]) / 2; rs = random.Random(2); [rod(f"hs{e}", h + V((-.42, .05 * math.cos(e * 2.4) * (.6 + .02 * e), -.02 + .05 * math.sin(e * 2.4) * (.6 + .02 * e))), h + V((.50 + rs.uniform(-.08, .06), .19 * math.cos(e * 2.4) * rs.random() ** .5, -.05 + .17 * math.sin(e * 2.4) * rs.random() ** .5)), .013, ("mustard", "mustard", "khaki")[e % 3], .022, 5) for e in range(42)]; rod("hsb", h + V((-.16, 0, 0)), h + V((-.12, 0, 0)), .075, "wood", verts=10)
            elif j == 0:
                h = q["hr"]; [rod(f"sk{e}", h + V((.02 + .13 * math.sin(e * .42), .02 * e, .13 * (1 - math.cos(e * .42)) - .02)), h + V((.02 + .13 * math.sin((e + 1) * .42), .02 * (e + 1), .13 * (1 - math.cos((e + 1) * .42)) - .02)), .010, "steel") for e in range(5)]
        s = math.sin(6.2832 * f); return dict(cam=((.55 + .04 * s, -4.1, 1.62), (.12, 1.4, .92), 40), a=dict(p=V((0, 1.1, 1.2)), hz=V((0, 90000, 1.62))))
    return dict(cam=((.55, -4.1, 1.62), (.12, 1.4, .92), 40), n=24, anim=_wrap(b, 24), sun=(1.0, -.55, .60))
KID = (("red", "denim", "hair"), ("mustard", "blue", "cap"), ("teal", "khaki", "bun"))
def s_school():
    """운동장을 걸어 등교하는 아이들(44장)"""
    g = lambda X, Y: (fb(np.asarray(X) * .5, np.asarray(Y) * .5, 4) - .5) * .08 + np.clip((np.asarray(Y, float) - 60) / 120, 0, 1) ** 1.5 * 60 * (.4 + fb(np.asarray(X) * .014, np.asarray(Y) * .014, 5)); ground(g, (-200, 200), (-8, 500), (lambda X, Y: np.where(Y > 36, 5, np.where(np.abs(X) < 2.3 + .4 * fb(X * .6, Y * .6, 3), 7, np.where(fb(X * .35, Y * .35, 8) > .55, 3, 2))), FN + ["wall"]), 320, 300)
    school(T3(0, 27, 0)); scatter("fr", g, spots(420, (-150, 150), (75, 240), lambda X, Y: X == X, 3), 10, "grass"); [tree(k, x, y, 0, h) for k, (x, y, h) in enumerate(((-8.5, 13, 6.5), (9.5, 14, 7), (-13, 19, 7.5), (15, 20, 7), (12.5, 9, 5)))]
    for s in (-1, 1): [stone(s * (2.6 + .1 * (k % 2)), -1 + k * 1.0, .02, .13, 60 + k + 30 * s, "rock", (1.2, 1, .8)) for k in range(15)]
    for s in (-1, 1): bx(f"gp{s}", T3(s * 3.0, 3.6, 1.1), (.24, .24, 1.1), "brickw", .02); bx(f"gc{s}", T3(s * 3.0, 3.6, 2.26), (.32, .32, .09), "cream", .02); nets(f"bu{s}", lambda p, s=s: np.linalg.norm((p - np.array([s * 4.6, 3.8, .35])) / np.array([1.4, .7, .8]), axis=-1) - .55 * (.7 + .6 * vn(p / .22 + s)), (s * 4.6 - 1.4, 2.9, -.1), (s * 4.6 + 1.4, 4.7, 1.1), "uni", .05)
    def b(f, i):
        for j, (c, x, y0, ph, sc) in enumerate(((0, -.62, 1.2, 0, .76), (1, .50, .7, .4, .70), (2, 1.25, 3.4, .75, .74))):
            t = i / 12; k = walk(t * 1.6 + ph, .38, arm=.30); person(f"k{j}", k, dict(top=KID[c][0], bot=KID[c][1], boot="cream", hat=KID[c][2], nape=-.17, hatc="red", cuff=.95, shaft=.16, cargo=False, det=False), ("daypack",), M=T3(x, y0 + .2 + t * .73, 0) @ E(0, 0, 90) @ Matrix.Scale(sc, 4), res=.0115)
        u = i / 44; return dict(cam=((-.55 + .3 * u, -4.4 + .9 * u, 1.35), (.10, 8, 2.35), 37), a=dict(ck=V((0, 21.2, 7.6)), hz=V((0, 90000, 1.35))))
    return dict(cam=((-.55, -4.4, 1.35), (.1, 8, 2.35), 37), n=44, anim=_wrap(b, 44), sun=(1.0, -.6, .62))
def s_mast():
    """지붕 너머 솟은 게양대를 올려다본다(48장)"""
    land(420, 420); trees(4200, 3); village(False, False); top = mast("m", 6, 118, 0, 99.8, 8, 1.8, 20, .30); bx("mb", T3(6, 118, .8), (7, 7, .9), "wall", .05)
    def b(f, i): u = ease(i / 47); cloth("fl", (top.x, top.y, top.z - .3), 19, 12.5, i, 24); return dict(cam=((-40 + 8 * u, -58, 14), (9, 118, 30 + 18 * u), 30), a=dict(top=top, bot=V((6, 118, 0)), hz=V((0, 90000, 14))))
    return dict(cam=((-40, -58, 14), (9, 118, 30), 30), n=48, anim=_wrap(b, 48), sun=(1.0, -.45, .55))
def s_two():
    """같은 거리에 놓고 본 두 게양대 99.8m와 165m(48장)"""
    land(480, 460); trees(5200, 5); [house(k, x + 0, y, float(hh(x, y)), random.Random(k).uniform(-9, 9)) for k, (x, y) in enumerate(HS[:7] + HS[19:] + [(-78, 6), (-80, 24), (70, 5), (72, 22), (-94, 14), (88, 12)])]
    a = mast("m", -46, 40, 0, 99.8, 8, 1.8, 16, .45); c = mast("n", 34, 40, 0, 165, 13, 2.6, 20, .60)
    def b(f, i):
        cloth("fa", (a.x, a.y, a.z - .3), 19, 12.5, i, 24); cloth("fb", (c.x, c.y, c.z - .4), 30, 18, i + 9, 24, "teal"); s = i / 48
        return dict(cam=((-12 + 14 * s, -330, 52), (2, 40, 88), 35), a=dict(a=a, a0=V((-46, 40, 0)), c=c, c0=V((34, 40, 0)), hz=V((0, 90000, 52))))
    return dict(cam=((-12, -330, 52), (2, 40, 88), 35), n=48, anim=_wrap(b, 48), sun=(1.0, -.45, .55))
SHOTS = dict(town=s_town, pair=s_pair, farm=s_farm, school=s_school, mast=s_mast, two=s_two)
if __name__ == "__main__": main(SHOTS)
