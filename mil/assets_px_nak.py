"""MD93 낙동강 방어선 3D(추모): 새벽 둔덕의 병사들(dawn)·피란길(flee)·끊긴 철교(iron)·밤 참호(hold)·물통을 나누는 병사들(share)·북으로 걷는 행렬(adv)·왜관 언덕 추모(mem)·빈 둔덕의 철모와 국화(end).
지형·다리·추모 조형물은 모두 개략. 부대 표시·실제 배치 없음, 폭발·교전 장면 없음.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_nak.py <샷> out/px3_md93 [장 번호,…]"""
from assets_px_1950 import *
from assets_px_hotpack import _wrap
S.M.update(teal2=(.24, .46, .44))
SAND = "khaki"
def nh(x, y):
    """낙동강: x축을 따라 굽어 흐르는 넓은 물과 모래톱(물 z=0), 건너편 낮은 들과 겹겹의 산"""
    x, y = np.asarray(x, float), np.asarray(y, float); c = 62 + 16 * np.sin(x * .010 + .5); d = np.abs(y - c) - 40 - 7 * fb(x * .03, y * .03, 9, 2); bar = 1.5 * np.exp(-((y - c - 14 - 10 * np.sin(x * .021)) / 9) ** 2) * (fb(x * .02, y * .05, 6, 2) > .42) * fb(x * .06, y * .1, 7, 2) * 1.7; m = sm(170, 420, y) * (10 + 74 * fb(x * .009, y * .009, 21, 4) ** 1.4) + sm(400, 1200, y) * (34 + 190 * fb(x * .0032, y * .0032, 33, 4))
    return np.where(d < 0, -1.2 + bar, -1.2 + 2.0 * sm(0, 16, d) + sm(14, 46, d) * (2.2 + 1.6 * fb(x * .03, y * .03, 4, 3)) + m + (fb(x * .5, y * .5, 3, 2) - .5) * .3 * sm(0, 6, d))
def nset(town=True):
    mesh("wat", [(-4000, -4000, 0), (4000, -4000, 0), (4000, 9000, 0), (-4000, 9000, 0)], [(0, 1, 2, 3)], "water")
    def f(X, Y): z = nh(X, Y); n = fb(X * .10, Y * .10, 5, 3); k = np.where(z < 1.05, 0, np.where(n > .56, 2, np.where((n < .42) & (Y < 330), 3, 1))); return k
    ground(nh, (-900, 900), (-40, 1900), (f, (SAND, "uni2", "grass", "uni")), 460, 460, "ter", 2.0, 0, 30); ok = lambda X, Y: (nh(X, Y) > 2.4) & (Y > 112) & (fb(X * .02, Y * .02, 8, 2) > .46)
    scatter("f1", nh, spots(1800, (-330, 330), (112, 460), ok, 3), 7, "grass", seed=2); scatter("f2", nh, spots(2200, (-800, 800), (420, 1200), ok, 4), 13, "grass", seed=5)
    if town: [hut(x, y, float(nh(x, y)) - .1, a, 1.15) for x, y, a in ((44, 128, 10), (56, 134, -8), (67, 127, 25), (-70, 130, 4), (-83, 137, -20), (-57, 140, 12), (18, 139, 5))]
def mound(g, x=(-16, 16), y=(-60, -22), cy=-42, n=1100, skip=lambda x, y: False, h=.32):
    ground(lambda X, Y: np.where(np.abs(X) > x[1] - 1, -8, g(X, Y)), x, y, (lambda X, Y: np.where(fb(X * .7, Y * .7, 6, 3) > .54, 1, np.where(fb(X * 1.1, Y * 1.1, 9, 2) > .60, 2, 0)), ("uni2", "uni", "soil")), 280, 220, "hl", 1.0, 0, cy); rn = random.Random(4)
    tufts("tf", [(a, b, float(g(a, b))) for a, b in ((rn.uniform(-7, 7), rn.uniform(cy - 6, cy + 5)) for _ in range(n)) if not skip(a, b)], h, "grass", 8, 3); tufts("tg", [(a, b, float(g(a, b))) for a, b in ((rn.uniform(-7, 7), rn.uniform(cy - 6, cy + 5)) for _ in range(n // 3)) if not skip(a, b)], h * 1.5, "khaki", 5, 7, (.45, 0), .008)
GD = lambda x, y: 10.6 - np.clip(np.asarray(y, float) + 40.5, 0, 60) * .62 + (fb(np.asarray(x) * .5, np.asarray(y) * .5, 3, 3) - .5) * .7
def s_dawn():
    """새벽 강을 내려다보는 병사 셋의 뒷모습(24장 반복: 숨쉬기·고개)"""
    nset(); mound(GD)
    def b(f, i):
        s, c = math.sin(6.2832 * f), math.cos(6.2832 * f); K_ = (pose(chest=(4 + s, 0, 0), head=(6, 0, 10 + 7 * s), hl=(.20, .20, 1.03 + .006 * s), hr=(.06, -.27, .84), gl=(0, 0, 1)), pose(pel=(0, 0, .50), hip=(8, 0, 0), chest=(10 + 1.2 * c, 0, 0), head=(4, 0, -6 * c), fl=(.30, .14, .06), fr=(-.38, -.12, .06), kl=(1, .1, .6), kr=(1, -.1, -.5), hl=(.40, .14, .62), hr=(.22, -.20, .58)), pose(chest=(6 + s, 0, 0), head=(12, 0, -12 - 4 * c), hl=(.22, .20, 1.02), hr=(.14, -.24, .96)))
        for j, (x, y, yaw) in enumerate(((-.92, -42.6, 82), (.10, -43.0, 94), (1.12, -42.3, 103))):
            z = float(GD(x, y)) - .03; person(f"r{j}", K_[j], GI if j != 1 else COAT, ("belt", "pack") if j != 1 else ("belt",), M=T3(x, y, z) @ E(0, 0, yaw), res=.0125)
            if j == 0: rifle(T3(x - .20, y - .10, z + 1.18) @ E(0, 74, yaw + 8) @ E(90, 0, 0), "rf0")
            if j == 2: rifle(T3(x + .05, y + .22, z + .98) @ E(0, -40, yaw + 34), "rf2")
        return dict(cam=((.12 + .05 * s, -47.6, 12.35), (.08, -30, 11.30), 35), a=dict(hz=V((0, 90000, 12.35))))
    return dict(cam=((.12, -47.6, 12.35), (.08, -30, 11.30), 35), n=24, anim=_wrap(b, 24))
def jige(M, seed):
    """지게에 쌓은 이불·보따리·솥"""
    rn = random.Random(seed); 
    for s in (-1, 1): rod(f"jg{seed}{s}", M @ V((-.16, s * .15, .62)), M @ V((-.24, s * .09, 1.62)), .018, "wood"); rod(f"jh{seed}{s}", M @ V((-.18, s * .13, .92)), M @ V((-.52, s * .13, 1.02)), .015, "wood")
    for k, (z, w, h, c) in enumerate(((1.10, .25, .11, "cream"), (1.31, .23, .10, "blue"), (1.49, .19, .09, "mustard"))): nets(f"jb{seed}{k}", lambda p, z=z, w=w, h=h: rbox(p, M @ T3(-.35, 0, z), (.15, w, h), .07) - .035 * vn(p / .07 + k + seed), M @ V((-.35, 0, z)) - V((.42, .42, .22)), M @ V((-.35, 0, z)) + V((.42, .42, .22)), c, .016)
    rod(f"jr{seed}", M @ V((-.20, .2, 1.58)), M @ V((-.50, .2, 1.04)), .009, "khaki", verts=5); rod(f"jt{seed}", M @ V((-.20, -.2, 1.58)), M @ V((-.50, -.2, 1.04)), .009, "khaki", verts=5)
def s_flee():
    """강둑길을 따라 남으로 걷는 피란민(40장)"""
    nset(); g = lambda x, y: 5.2 + (fb(np.asarray(x) * .5, np.asarray(y) * .5, 3, 3) - .5) * .24 - np.clip(np.asarray(y, float) + 3.2, 0, 40) * .52 - np.clip(-6.6 - np.asarray(y, float), 0, 40) * .15
    ground(lambda X, Y: g(X, Y), (-40, 60), (-14, 6), (lambda X, Y: np.where((np.abs(Y + 4.7 + .3 * np.sin(X * .3)) < 1.25), np.where(fb(X * 1.2, Y * 2, 8, 2) > .56, 1, 0), np.where(fb(X * .7, Y * .7, 6, 3) > .54, 3, 2)), ("soil", "khaki", "uni2", "uni")), 420, 160, "hl", 1.0, 0, -5); rn = random.Random(4); tufts("tf", [(x, y, float(g(x, y))) for x, y in ((rn.uniform(-9, 18), rn.choice((rn.uniform(-3.3, -1.8), rn.uniform(-9.5, -6.3)))) for _ in range(1500))], .28, "grass", 8, 3)
    W = (dict(top="cream", bot="cream", boot="boot", hat="hair", hatc="hair", cuff=.9, shaft=.1, cargo=False, det=False, hem=.16), dict(top="cream", bot="dark", boot="cream", hat="bun", hatc="dark", cuff=.95, shaft=.1, cargo=False, det=False, hem=.10), dict(top="teal2", bot="khaki", boot="boot", hat="hair", hatc="hair", cuff=.9, shaft=.1, cargo=False, det=False), dict(top="wall", bot="denim", boot="boot", hat="cap", hatc="khaki", cuff=.9, shaft=.1, cargo=False, det=False), dict(top="blanket", bot="cream", boot="boot", hat="hair", hatc="hair", cuff=.9, shaft=.1, cargo=False, det=False))
    P_ = ((0, 1.55, -4.55, 0, 1.0), (1, .45, -5.0, .4, .95), (2, -.12, -4.6, .15, .66), (3, -1.35, -4.85, .7, 1.0), (4, -2.5, -4.5, .3, .97), (0, -3.7, -5.0, .55, .98), (1, 3.1, -4.5, .8, .95), (3, 4.5, -4.8, .1, 1.0))
    def b(f, i):
        for j, (w, x, y, ph, sc) in enumerate(P_):
            t = i / 14 / math.sqrt(sc); k = walk(t + ph, .27, .08, 7, 0, .16, .75 if w in (0, 3) else .3, True)
            if w == 1: k["hr"] = (.05, -.17, 1.60); k["er"] = (.1, -1, -.1); k["gr"] = (0, .6, 1); k["head"] = (0, 0, 0)
            xx = x + i * .040; z = float(g(xx, y)); M = T3(xx, y, z) @ E(0, 0, -3) @ Matrix.Scale(sc, 4); person(f"p{j}", k, W[w], ("scarf",) if w == 4 else (), M=M, res=.0125 if abs(x) < 2.6 else .017)
            if w in (0, 3): jige(M @ E(0, 12, 0) @ T3(-.16, 0, 0), j)
            if w == 1: nets(f"hb{j}", lambda p, c=M @ V((.06, 0, 1.83)): np.linalg.norm((p - np.array(c)) / np.array([1.25, 1.1, .8]), axis=-1) - .17 * (.78 + .4 * vn(p / .07 + j)), M @ V((-.25, -.3, 1.6)), M @ V((.36, .3, 2.1)), "red" if j == 1 else "blue", .014)
            if w == 4: rod(f"st{j}", M @ V((.32 + .1 * math.sin(6.2832 * (t + ph)), -.28, .02)), M @ V((.22, -.27, .95)), .014, "wood")
        c = i * .040; return dict(cam=((c + 1.05, -11.0, 6.55), (c + .25, 0, 5.05), 41), a=dict(hz=V((0, 90000, 6.55))))
    return dict(cam=((1.05, -11.0, 6.55), (.25, 0, 5.05), 41), n=40, anim=_wrap(b, 40))
def truss(x, a, b, z, h=6.4, w=5.0, dz=0.0, n=6, nm_="t"):
    """남북으로 놓인 철교 한 칸(곡현 트러스): y=a~b, 끝에서 dz만큼 내려앉음"""
    o0 = set(bpy.data.objects); P = lambda u, s, q: V((x + s * w / 2, a + (b - a) * u, z - dz * u + q * h * (.72 + .28 * math.sin(math.pi * u))))
    for s in (-1, 1):
        for k in range(n): u, v = k / n, (k + 1) / n; rod("q", P(u, s, 0), P(v, s, 0), .28, "steel", verts=6); 0 < k and rod("q", P(u, s, 0), P(u, s, 1), .17, "steel", verts=5); 0 < k < n - 1 and rod("q", P(u, s, 1), P(v, s, 1), .24, "steel", verts=6); 0 < k < n - 1 and rod("q", P(u, s, (k + 1) % 2), P(v, s, k % 2), .14, "steel", verts=5)
        rod("q", P(0, s, 0), P(1 / n, s, 1), .24, "steel", verts=6); rod("q", P(1, s, 0), P(1 - 1 / n, s, 1), .24, "steel", verts=6)
    for k in range(n + 1): rod("q", P(k / n, -1, 0), P(k / n, 1, 0), .16, "steel", verts=5); 0 < k < n and rod("q", P(k / n, -1, 1), P(k / n, 1, 1), .13, "steel", verts=5)
    new = [o for o in bpy.data.objects if o not in o0]; bpy.context.view_layer.update(); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in new]; bpy.context.view_layer.objects.active = new[0]; bpy.ops.object.join(); q0, q1 = P(0, 0, 0), P(1, 0, 0)
    mesh(f"dk{a}", [q0 + V((-1.6, 0, .4)), q0 + V((1.6, 0, .4)), q1 + V((1.6, 0, .4)), q1 + V((-1.6, 0, .4))], [(0, 1, 2, 3)], "wood")
def s_iron():
    """한 칸이 내려앉은 철교와 모래톱, 둔덕의 두 병사(40장: 천천히 옆으로)"""
    nset(); g = lambda x, y: 8.6 - np.clip(np.asarray(y, float) + 40, 0, 60) * .5 + (fb(np.asarray(x) * .5, np.asarray(y) * .5, 3, 3) - .5) * .7; mound(g, n=900)
    for k, (a, b_, dz) in enumerate(((-6, 20, 0), (20, 46, 0), (46, 71, 10.2), (74, 100, 0), (100, 126, 0))): truss(15, a, b_, 9.4, dz=dz, nm_=f"t{k}")
    for y in (20, 46, 74, 100): nets(f"pr{y}", lambda p, y=y: np.maximum(np.maximum(np.abs(p[..., 0] - 15) - 3.6 - .06 * (9 - p[..., 2]), np.abs(p[..., 1] - y) - 1.3 - .05 * (9 - p[..., 2])), np.abs(p[..., 2] - 4) - 5.0) - .3 * vn(p / 1.1), (10, y - 3, -1.6), (20, y + 3, 9.4), "wall", .30)
    K_ = (pose(pel=(0, 0, .50), hip=(8, 0, 0), chest=(10, 0, 0), head=(0, 0, -14), fl=(.30, .14, .06), fr=(-.38, -.12, .06), kl=(1, .1, .6), kr=(1, -.1, -.5), hl=(.40, .14, .62), hr=(.22, -.20, .58)), pose(chest=(5, 0, 0), head=(2, 0, -18), hl=(.22, .20, 1.02), hr=(.14, -.24, .96)))
    for j, (x, y, yaw) in enumerate(((-1.75, -41.6, 78), (-.62, -42.2, 82))): z = float(g(x, y)) - .02; person(f"w{j}", K_[j], (GI, COAT)[j], ("belt", "pack") if j else ("belt",), M=T3(x, y, z) @ E(0, 0, yaw), res=.0125); j and rifle(T3(x + .05, y + .22, z + .98) @ E(0, -40, yaw + 34), "rf")
    def b(f, i): return dict(cam=((-.9 + 1.0 * f, -47.8, 10.75), (1.9 + .6 * f, -30, 10.0), 34), a=dict(hz=V((0, 90000, 10.75)), br=V((15, 58, 9))))
    return dict(cam=((-.9, -47.8, 10.75), (1.9, -30, 10.0), 34), n=40, anim=_wrap(b, 40))
def s_hold():
    """달빛 아래 참호의 두 병사(24장 반복)"""
    nset(); g = lambda x, y: 10.0 - np.clip(np.asarray(y, float) + 39.3, 0, 60) * .55 + (fb(np.asarray(x) * .6, np.asarray(y) * .6, 3, 3) - .5) * .5 + .42 * np.exp(-((np.asarray(y, float) + 40.6 + .2 * np.sin(np.asarray(x, float) * .9)) / .55) ** 2) - 1.25 * sm(.95, .55, np.abs(np.asarray(y, float) + 42.1 + .2 * np.sin(np.asarray(x, float) * .8)))
    ground(lambda X, Y: np.where(np.abs(X) > 15, -8, g(X, Y)), (-16, 16), (-56, -26), (lambda X, Y: np.where(np.abs(Y + 41.7) < 1.5, np.where(fb(X * 1.4, Y * 1.4, 8, 2) > .58, 1, 0), np.where(fb(X * .7, Y * .7, 6, 3) > .54, 3, 2)), ("soil", "khaki", "uni2", "uni")), 420, 380, "hl", 1.15, 0, -42)
    rn = random.Random(4); tufts("tf", [(x, y, float(g(x, y))) for x, y in ((rn.uniform(-6, 6), rn.choice((rn.uniform(-40.0, -37), rn.uniform(-47.5, -43.4)))) for _ in range(1300))], .30, "grass", 8, 3)
    for k in range(15): stone(-3.6 + k * .5 + rn.uniform(-.1, .1), -40.75 + rn.uniform(-.1, .1), float(g(-3.6 + k * .5, -40.75)) + .06, rn.uniform(.13, .22), 90 + k, "rock")
    log((-2.6, -41.2, 9.75), (-1.4, -41.15, 9.8), .07, 3); log((1.7, -41.2, 9.8), (3.0, -41.1, 9.75), .08, 4)
    def b(f, i):
        s, c = math.sin(6.2832 * f), math.cos(6.2832 * f)
        for j, (x, y, yaw, dz) in enumerate(((-.58, -42.0, 82, 0), (.70, -42.05, 100, 0))):
            z = float(g(x, y)); k = pose(chest=(16 + s, 0, 0), head=(-6, 0, 12 * s if j == 0 else -8 * c), hl=(.42, .16, 1.24), hr=(.30, -.18, 1.20), el=(-.2, 1, -.8), er=(-.2, -1, -.8), fl=(.12, .14, .09), fr=(-.14, -.14, .09)); person(f"h{j}", k, (COAT, GI)[j], ("belt",), M=T3(x, y, z) @ E(0, 0, yaw), res=.0125); rifle(T3(x + (.10 if j == 0 else .02), y + .46, z + 1.36) @ E(0, -3, yaw), f"hr{j}")
        return dict(cam=((.10 + .05 * s, -46.3, 11.05), (.05, -34, 9.85), 38), a=dict(hz=V((0, 90000, 11.05))))
    return dict(cam=((.10, -46.3, 11.05), (.05, -34, 9.85), 38), n=24, anim=_wrap(b, 24))
def s_share():
    """둔덕에 앉아 물통을 건네는 두 병사(40장 왕복)"""
    nset(); g = lambda x, y: 9.2 - np.clip(np.asarray(y, float) + 41, 0, 60) * .5 + (fb(np.asarray(x) * .5, np.asarray(y) * .5, 3, 3) - .5) * .3; mound(g, n=900, skip=lambda x, y: abs(x) < 1.5 and -43.9 < y < -41.5, h=.26); log((-1.35, -42.05, 9.36), (1.45, -42.0, 9.36), .17, 8)
    bx("bk", T3(1.45, -42.6, 9.42) @ E(0, 0, 20), (.20, .15, .22), "blanket", .06); bx("bk2", T3(1.45, -42.6, 9.68) @ E(0, 0, 20), (.22, .10, .06), "khaki", .05)
    def b(f, i):
        u = .5 - .5 * math.cos(6.2832 * f); s = math.sin(6.2832 * f)
        for j, sx in enumerate((-1, 1)):
            x = sx * .60; yaw = -90 + sx * -34; z = 9.13; W_ = T3(x, -42.12, z) @ E(0, 0, yaw); inv = W_.inverted(); cup = V((-.10 + .16 * u, -42.62, z + .98 + .03 * u))
            tg = inv @ (cup + V((sx * .06, .02, -.03))); near, far = ("l", "r") if j == 0 else ("r", "l"); q = 1 if near == "l" else -1
            k = pose(pel=(0, 0, .45), hip=(4, 0, 0), chest=(12, 0, 0), head=(8 - 3 * s, 0, q * 16), fl=(.42, .15, .09), fr=(.40, -.16, .09), kl=(1, .2, .6), kr=(1, -.2, .6), grip=.6); k["h" + near] = tuple(tg); k["e" + near] = (-.2, q, -.8); k["g" + near] = tuple((inv.to_3x3() @ V((-sx, -.2, .1)))); k["h" + far] = (.34, -q * .16, .56); k["g" + far] = (1, 0, -.3)
            person(f"s{j}", k, (GI, {**COAT, "top": "khaki", "bot": "khaki"})[j], ("belt",), M=W_ @ Matrix.Scale((.96, 1.05)[j], 4), res=.0105)
        c = cup; nets("can", lambda p: np.maximum(np.linalg.norm((p - np.array(c)) / np.array([.085, .05, .11]), axis=-1) - 1, -9) * .05, c - V((.12, .08, .14)), c + V((.12, .08, .14)), "steel", .009); rod("cap", c + V((0, 0, .10)), c + V((0, 0, .145)), .022, "gun"); nets("cov", lambda p: np.maximum((np.linalg.norm((p - np.array(c)) / np.array([.092, .057, .117]), axis=-1) - 1) * .05, p[..., 2] - c.z - .03), c - V((.12, .08, .14)), c + V((.12, .08, .06)), "blanket", .009)
        return dict(cam=((.16 - .08 * f, -46.05, 10.55), (0, -34, 9.75), 41), a=dict(hz=V((0, 90000, 10.55))))
    return dict(cam=((.16, -46.05, 10.55), (0, -34, 9.75), 41), n=40, anim=_wrap(b, 40))
def s_adv():
    """아침 강을 건너 북으로 난 길을 걷는 행렬의 뒷모습(36장)"""
    g = lambda x, y: (fb(np.asarray(x) * .4, np.asarray(y) * .4, 3, 3) - .5) * .20 + sm(26, 70, np.abs(np.asarray(x, float) - .04 * np.asarray(y, float))) * 26 * fb(np.asarray(x) * .012, np.asarray(y) * .012, 12, 4) + sm(160, 700, np.asarray(y, float)) * (20 + 170 * fb(np.asarray(x) * .004, np.asarray(y) * .004, 23, 5)); rd = lambda y: 2.4 * np.sin(np.asarray(y, float) * .045 + .3) - .7
    ground(g, (-420, 420), (-6, 1300), (lambda X, Y: np.where(np.abs(X - rd(Y)) < 2.0, np.where((np.abs(np.abs(X - rd(Y)) - .8) < .15) & (fb(X * 1.5, Y * .5, 5, 3) > .45), 1, 0), np.where(fb(X * .25, Y * .25, 6, 3) > .54, 3, 2)), ("khaki", "soil", "uni2", "uni")), 1100, 760, "gr", 2.6, 0, 4); rn = random.Random(4); tufts("tf", [(x, y, float(g(x, y))) for x, y in ((rn.uniform(-9, 9), rn.uniform(-3, 26)) for _ in range(2400)) if abs(x - float(rd(y))) > 2.2], .34, "grass", 8, 3)
    scatter("f1", g, spots(1500, (-300, 300), (60, 600), lambda X, Y: np.abs(X - .04 * Y) > 34, 3), 8, "grass"); [pine(x, y, float(g(x, y)), h, 900 + k, "grass") for k, (x, y, h) in enumerate(((-7.5, 17, 7), (8.8, 20, 8), (-10, 30, 8), (11.5, 34, 9), (6.8, 12, 5)))]; [hut(x, y, float(g(x, y)), a) for x, y, a in ((-15, 48, 30), (17, 55, -20), (-21, 57, 10))]
    def path(s, w): return float(rd(s)) + w, s, float(g(float(rd(s)) + w, s)), 90 - math.degrees(math.atan(float(rd(s + .1) - rd(s - .1)) / .2))
    def b(f, i): hide_cached(); march("m", lambda s, w: path(s + 1.4, w), 11, 2.1, 12, .34, res=.0135, load=.45, i=i, rows=2); s = i / 36; return dict(cam=((.55 - .2 * s, -4.6 + 1.6 * s, 2.45), (.1, 10, 1.30), 36), a=dict(hz=V((0, 90000, 2.45))))
    return dict(cam=((.55, -4.6, 2.45), (.1, 10, 1.30), 36), n=36, anim=_wrapk(b, 36))
def _wrapk(b, n):
    """cached()로 만든 몸은 남겨 두는 _wrap"""
    st = [[]]
    def an(i): clear(st[0]); o0 = set(bpy.data.objects); r = b(i / n, i); st[0] = [o for o in bpy.data.objects if o not in o0 and not o.get("keep_")]; return r
    return an
def mum(x, y, z, h, k, lean=0.0):
    """흰 국화 한 송이"""
    t = V((x + lean, y, z + h)); rod(f"mst{k}", (x, y, z), t, .007, "uni", verts=5); [mesh(f"mlf{k}{s}", [V((x + lean * .4, y, z + h * .4)), V((x + lean * .4 + s * .07, y - .02, z + h * .55)), V((x + lean * .4 + s * .10, y, z + h * .46))], [(0, 1, 2)], "uni") for s in (-1, 1)]
    vs, fs = [], []
    for r_, (_, q) in enumerate(((.082, 15), (.060, 12), (.036, 8))):
        for j in range(q): a = 6.2832 * (j + .5 * r_) / q; e = len(vs); c, s = math.cos(a), math.sin(a); vs += [t + V((c * .012 - s * .011, s * .012 + c * .011, .012 * r_)), t + V((c * .012 + s * .011, s * .012 - c * .011, .012 * r_)), t + V((c * r_ * 0 + c * r_ ** 0 * (.082, .060, .036)[r_] + s * .010, s * (.082, .060, .036)[r_] - c * .010, .010 + .022 * r_)), t + V((c * (.082, .060, .036)[r_] - s * .010, s * (.082, .060, .036)[r_] + c * .010, .010 + .022 * r_))]; fs.append((e, e + 1, e + 2, e + 3))
    mesh(f"mpt{k}", vs, fs, "snow"); fball(f"mct{k}", tuple(t + V((0, 0, .03))), .020, "mustard", None, seg=8)
def s_mem():
    """왜관 언덕의 추모 조형물(개략)과 국화, 묵념하는 가족(40장: 천천히 다가감)"""
    nset(); g = lambda x, y: 11.0 - np.clip(np.asarray(y, float) + 37, 0, 60) * .5 + (fb(np.asarray(x) * .5, np.asarray(y) * .5, 3, 3) - .5) * .12; mound(g, n=900, skip=lambda x, y: -2.6 < x < 3.6 and y < -39, h=.20)
    for k in range(3): bx(f"ps{k}", T3(.95, -40.2, 11.06 + k * .16), (2.3 - k * .38, 1.5 - k * .32, .085), ("wall", "rock", "wall")[k], .02)
    for k, (dx, h, w) in enumerate(((-.80, 1.75, .26), (0, 2.55, .34), (.80, 1.75, .26))): nets(f"pl{k}", lambda p, dx=dx, h=h, w=w: rbox(p, T3(.95 + dx, -40.2 + .12 * abs(dx), 11.46 + h / 2), (w, .22, h / 2), .05) - .035 * vn(p * 3.2) - .012 * vn(p * 13), (.95 + dx - .6, -40.8, 11.3), (.95 + dx + .6, -39.6, 11.6 + h), "wall", .020); bx(f"pp{k}", T3(.95 + dx, -40.45 + .12 * abs(dx), 11.55 + h * .5), (w * .72, .02, h * .34), "steel", .004)
    turn_ = [rod(f"wr{k}", (.95 + .34 * math.cos(k * .3927), -41.02 - .10 * math.sin(k * .3927), 11.86 + .34 * math.sin(k * .3927)), (.95 + .34 * math.cos((k + 1) * .3927), -41.02 - .10 * math.sin((k + 1) * .3927), 11.86 + .34 * math.sin((k + 1) * .3927)), .075, "grass", verts=8) for k in range(16)]; [fball(f"wf{k}", (.95 + .34 * math.cos(k * .785), -41.10 - .10 * math.sin(k * .785), 11.86 + .34 * math.sin(k * .785)), .062, "snow", None, (1, .7, 1), seg=8) for k in range(8)]
    for i in range(22): mum(-.30 + (i % 11) * .25 + .05 * math.sin(i * 2.3), -41.86 - .20 * (i // 11), 11.0, .20 + .05 * math.sin(i * 1.7), i, .03 * math.sin(i))
    ci = (dict(top="dark", bot="dark", boot="boot", hat="hair", hatc="hair", cargo=False), dict(top="denim", bot="dark", boot="boot", hat="bun", hatc="dark", cargo=False, det=False), dict(top="cream", bot="denim", boot="boot", hat="hair", hatc="hair", cargo=False, det=False))
    def b(f, i):
        s = math.sin(6.2832 * i / 40)
        for j, (x, y, sc) in enumerate(((-1.62, -42.5, 1.0), (-.92, -43.0, .95), (-2.02, -43.1, .72))): person(f"v{j}", pose(hip=(3, 0, 0), chest=(7 + .8 * s, 0, 0), head=(30 + 1.5 * s, 0, 0), hl=(.20, .03, .92), hr=(.21, -.03, .94), el=(-.4, 1, -.3), er=(-.4, -1, -.3)), ci[j], (), M=T3(x, y, float(g(x, y)) - .01) @ E(0, 0, 58 - 6 * j) @ Matrix.Scale(sc, 4), res=.0125)
        return dict(cam=((-.25 + .1 * f, -50.4 + .5 * f, 12.9), (.80, -30, 12.45), 37), a=dict(hz=V((0, 90000, 12.9)), st=V((.95, -40.4, 13.4))))
    return dict(cam=((-.25, -50.4, 12.9), (.80, -30, 12.45), 37), n=40, anim=_wrap(b, 40))
def s_end():
    """dawn과 같은 자리: 비어 있는 둔덕에 철모와 국화 다발"""
    nset(); mound(GD, skip=lambda x, y: math.hypot(x - .05, y + 42.5) < .75 or (abs(x - .05) < .5 and -45.2 < y < -42.5)); x, y = .05, -42.5; z = float(GD(x, y)); stone(x + .02, y + .10, z + .02, .30, 7, "rock", (1.5, 1, .62)); c = V((x + .02, y + .04, z + .24))
    nets("hel", lambda p: np.maximum(np.abs(np.linalg.norm((loc(p, T3(*c) @ E(-6, 8, 0))) / np.array([1.18, 1.0, .92]), axis=-1) - .165) - .010 - .012 * np.exp(-(loc(p, T3(*c) @ E(-6, 8, 0))[..., 2] / .022) ** 2), -.012 - loc(p, T3(*c) @ E(-6, 8, 0))[..., 2]), c - V((.26, .24, .06)), c + V((.26, .24, .22)), "helm", .0075); rod("st1", c + V((-.17, -.04, .0)), c + V((-.23, -.16, -.10)), .008, "khaki", verts=6)
    for i in range(9): mum(x - .52 + i * .125 + .02 * math.sin(i * 3), y - .26 - .07 * (i % 3), float(GD(x - .5 + i * .125, y - .3)) - .02, .20 + .07 * (i % 2) + .03 * math.sin(i), i, .05 * math.sin(i * 1.9))
    return dict(cam=((.12, -47.0, 12.05), (.08, -30, 10.75), 35), a=dict(hz=V((0, 90000, 12.05)), he=c))
SHOTS = {k: (lambda f=f: {"pow": 3.3, "amb": .20, **f()}) for k, f in dict(dawn=s_dawn, flee=s_flee, iron=s_iron, hold=s_hold, share=s_share, adv=s_adv, mem=s_mem, end=s_end).items()}
if __name__ == "__main__": main(SHOTS, sun=V((1, -.55, .62)).normalized())
