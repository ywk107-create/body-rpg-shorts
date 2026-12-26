"""MD153 1831년 브로턴 쇠사슬 다리 3D(남은 사진이 없어 기록의 치수·설명만 따른 개략: 길이 약 44m, 폭 5.5m, 쇠사슬·쇠기둥). 1단위 = 1m. 병사는 캐릭터형, 부대 표지 없음.
샷: a(첫 장면: 한쪽이 내려앉음 53) b(되감겨 다시 선 다리 60) c(발맞춘 행진 앞모습 60) d(뒤에서 본 출렁임 60) e(물음표 60) f(그네 60) g(옆에서 본 공진 68) h(볼트 60) i(발 깨기 → 다시 맞음 60)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_bridge.py 샷,샷 out/MD153/px3 [장 번호]"""
from assets_px_stand import *
HX, HW, WZ, NC = 22.0, 2.75, -5.0, 18                  # 반 길이, 반 폭, 물 높이, 걸음 한 바퀴 장 수(1.2초, 0.6초마다 '척')
HZ = lambda cam: (lambda a, b: V((a.x + (b.x - a.x) * 9000, a.y + (b.y - a.y) * 9000, WZ)))(V(cam[0]), V(cam[1]))
def stretch(o, a, b, u=1.0):
    d = V(b) - V(a); o.matrix_world = Matrix.Translation(V(a)) @ (d.to_track_quat("Z", "Y").to_matrix() @ Matrix.Diagonal((u, u, max(d.length, 1e-4)))).to_4x4()
def unit(nm, r, c, n=6): o = rod(nm, (0, 0, 0), (0, 0, 1), r, c, None, n); o["keep_"] = 1; return o
def wave(x, ph, amp):
    """출렁임: ph = 걸음 바퀴(0~1 두 번 '척')"""
    s = (x + HX) / (2 * HX); c = math.cos(4 * math.pi * ph); return amp * (.55 * math.sin(math.pi * s) * c + .75 * math.sin(2 * math.pi * s) * math.cos(4 * math.pi * ph - .9))
class Bridge:
    def __init__(b, rail=True):
        b.xs = [-HX + .55 * (k + .5) for k in range(80)]; b.pl = [bx(f"pk{k}", T3(0, 0, 0), (.255, HW, .07), "wood" if k % 7 else "stn", .015) for k in range(80)]; b.hx = [-HX + 2 * k for k in range(23)]; b.bm = [[unit(f"bm{s}{k}", .13, "chn") for k in range(22)] for s in (-1, 1)]
        b.ch = [[unit(f"ch{s}{k}", .10, "chn") for k in range(22)] for s in (-1, 1)]; b.jt = [[rod(f"jt{s}{k}", (0, -.09, 0), (0, .09, 0), .19, "steel", None, 10) for k in range(23)] for s in (-1, 1)]; b.hg = [[unit(f"hg{s}{k}", .045, "chn", 5) for k in range(23)] for s in (-1, 1)]; b.rl = [[[unit(f"rl{s}{k}{h}", .045, "mkw", 5) for k in range(22)] for h in (.55, 1.0)] for s in (-1, 1)]; b.rp = [[unit(f"rp{s}{k}", .06, "mkw", 5) for k in range(23)] for s in (-1, 1)]; b.bs = {(s, e): unit(f"bs{s}{e}", .12, "chn") for s in (-1, 1) for e in (-1, 1)}; b.bj = {(s, e, k): rod(f"bj{s}{e}{k}", (0, -.09, 0), (0, .09, 0), .19, "steel", None, 10) for s in (-1, 1) for e in (-1, 1) for k in range(5)}
        for o in bpy.data.objects:
            if o.name[:2] in ("pk", "jt", "bj"): o["keep_"] = 1
        b.col = {}
        for e in (-1, 1):
            for s in (-1, 1):
                with Grp() as g: rod("co", (0, 0, 0), (0, 0, 5.6), .30, "chn", .20, 12); [rod(f"cr{z}", (0, 0, z), (0, 0, z + .16), r, "steel", None, 12) for z, r in ((0, .46), (.3, .38), (2.7, .32), (5.35, .34))]; nets("cb", lambda p: np.linalg.norm(p - np.array([0, 0, 5.85]), axis=-1) - .30, (-.4, -.4, 5.4), (.4, .4, 6.3), "steel", .05)
                b.col[s, e] = g
        with Grp() as b.arch:
            for x in (-HX - .1, HX + .1):
                rod(f"cx{x}", (x, -3.1, 5.0), (x, 3.1, 5.0), .12, "chn"); [rod(f"cz{x}{k}", (x, -3.1 + 1.24 * k, 5.0), (x, -3.1 + 1.24 * (k + 1), 4.45 if k % 2 == 0 else 5.0), .05, "chn") for k in range(5)]
    def set(b, ph=0.0, amp=0.0, c=0.0, sw=0.0):
        """c = 왼쪽 앞 모서리가 내려앉은 정도 0~1, sw = 무너진 뒤 흔들림"""
        w = lambda x: max(0, min(1, (-5 - x) / 17)) ** 1.35; zf = lambda x: wave(x, ph, amp) - 4.9 * c * w(x) + sw * w(x); rf = lambda x: math.radians(25 * c * w(x) + 3.0 * amp * math.sin(4 * math.pi * ph + x * .2)); b.z = zf; b.r = rf
        def P_(x, y, h): r = rf(x); return V((x, y * math.cos(r) - h * math.sin(r), zf(x) + y * math.sin(r) + h * math.cos(r)))
        b.p = P_
        for o, x in zip(b.pl, b.xs): sl = math.atan2(zf(x + .3) - zf(x - .3), .6); o.matrix_world = Matrix.Translation(P_(x, 0, -.07)) @ E(0, -math.degrees(sl), 0) @ E(math.degrees(rf(x)), 0, 0)
        for i, s in enumerate((-1, 1)):
            fall = c * (1.0 if s < 0 else .16); tl = V((-HX - .1 + 5.6 * math.sin(fall * 1.25), s * 3.1, 5.7 * math.cos(fall * 1.25) - .8 * fall)); tr = V((HX + .1, s * 3.1, 5.7)); b.col[s, -1].set(T3(-HX - .1, s * 3.1, -.8 * fall) @ E(0, math.degrees(fall * 1.25), 0)); b.col[s, 1].set(T3(HX + .1, s * 3.1, 0))
            C = []
            for k in range(23): x = b.hx[k]; q = abs(x) / HX; base = P_(x, s * 2.95, .95); t_ = tl if x < 0 else tr; C.append(V((x + (t_.x - math.copysign(HX, x)) * q ** 2, base.y + (t_.y - base.y) * q ** 2, base.z + (t_.z - base.z) * q ** 1.9 - 1.6 * fall * math.sin(math.pi * q) * (x < 0))))
            for k in range(22): stretch(b.ch[i][k], C[k], C[k + 1]); stretch(b.bm[i][k], P_(b.hx[k], s * (HW + .02), -.22), P_(b.hx[k + 1], s * (HW + .02), -.22)); [stretch(b.rl[i][j][k], P_(b.hx[k], s * 2.68, h), P_(b.hx[k + 1], s * 2.68, h)) for j, h in enumerate((.55, 1.0))]
            for k in range(23): b.jt[i][k].matrix_world = Matrix.Translation(C[k]); stretch(b.hg[i][k], P_(b.hx[k], s * 2.85, -.2), C[k]); stretch(b.rp[i][k], P_(b.hx[k], s * 2.68, 0), P_(b.hx[k], s * 2.68, 1.06))
            for e, tp in ((-1, tl), (1, tr)):
                an = V((e * 31, s * 3.3, .25)); an = an if not (e < 0 and s < 0) else an.lerp(tp + V((-3.5, -.6, -3.2)), min(1, c * 1.3)); stretch(b.bs[s, e], an, tp)
                for k in range(5): b.bj[s, e, k].matrix_world = Matrix.Translation(an.lerp(tp, (k + .5) / 5))
        b.arch.set(Matrix.Identity(4)); [setattr(o, "hide_render", c > .02 and w_.translation.x < 0 and False) for o, w_ in b.arch.o]; return b
def land(seed=5, mills=True, far=1.0):
    """강 양쪽 풀밭·돌 축대·나무·벽돌 공장. 강은 y 방향으로 흐른다"""
    cv = lambda X, Y: np.where(X < 0, np.clip((-5.6 - Y) / 4.5, 0, 1) * 17.0, 0.0)          # 왼쪽 앞 강둑은 물러나 다리 모서리가 보인다
    def h(X, Y): X = X + cv(X, Y); q = np.clip((np.abs(X + 1.5 * np.sin(Y * .05)) - 21.5) / 3.0, 0, 1); near = np.exp(-(Y / 9) ** 2); q = q * (1 - near) + near * (np.abs(X) > 23.5); return -6.5 + 6.45 * q * q * (3 - 2 * q) + (LD.fb(X * .09, Y * .09, seed) - .5) * 1.6 * q * (1 - .9 * np.exp(-(Y / 7) ** 2)) + np.clip((np.abs(X) - 60) / 90, 0, 1) * 12
    def pick(x, y): x = x + cv(x, y); k = LD.fb(x * .25, y * .25, 3); r = (np.abs(y + .2 * np.sin(x * .3)) < 2.4 + k * .8) & (np.abs(x) > 23); d = np.abs(x + 1.5 * np.sin(y * .05)) < 22.6 + .5 * np.sin(y * .31); return np.where(r, 1, np.where(d, 1, np.where(k > .62, 2, 0)))
    LD.ground(h, (-120, 150), (-46, 210), (pick, ["lawn", "sol", "lawn2"]), 330, 330, "gd", 1.9); mesh("water", [(-75, -200, WZ), (26, -200, WZ), (26, 900, WZ), (-26, 900, WZ), (-26, -5, WZ), (-75, -5, WZ)], [(0, 1, 2, 3, 4, 5)], "water"); rn = random.Random(seed)
    for nm, x0, x1, y0, y1 in (("g1", -900, -26, 205, 900), ("g2", 26, 900, 205, 900), ("g3", -900, -118, 20, 206), ("g4", 148, 900, -46, 206)): mesh(nm, [(x0, y0, -.5), (x1, y0, -.5), (x1, y1, -.5), (x0, y1, -.5)], [(0, 1, 2, 3)], "lawn")
    for k in range(150):
        e = rn.choice((-1, 1)); y = rn.uniform(-24, 60); z = rn.uniform(.25, .9)
        if abs(y) > 5.5: xx = e * 21.9 - 1.5 * math.sin(y * .05) - float(cv(np.float64(e), np.float64(y))); nets(f"rk{k}", lambda p, c=np.array([xx + rn.uniform(-.5, .5), y, WZ + .1]): np.linalg.norm((p - c) / np.array([1.2, 1, .7]), axis=-1) - z + .3 * z * vn(p * 1.7 + k), (xx - 2, y - 1.6, WZ - 1), (xx + 2, y + 1.6, WZ + 1.4), "stn" if k % 3 else "conc2", .22)
    LD.tufts("rd", [(e * (22.6 + rn.uniform(-.4, 1.2)) - 1.5 * math.sin(y * .05) - float(cv(np.float64(e), np.float64(y))), y, -4.6) for e in (-1, 1) for y in (rn.uniform(-22, 60) for _ in range(120)) if abs(y) > 5.5], .9, "tre2", 7, seed + 2)
    for e in (-1, 1):
        for r in range(8):
            for k in range(9): bx(f"ab{e}{r}{k}", T3(e * 24.1 + rn.uniform(-.06, .06), -4.6 + 1.15 * k + .55 * (r % 2), -.45 - .78 * r), (2.05, .54, .36), "stn" if (r * 3 + k) % 4 else "conc2", .06)
        for s in (-1, 1): bx(f"an{e}{s}", T3(e * 31.6, s * 3.3, .15), (1.3, .9, .75), "stn", .08); bx(f"ao{e}{s}", T3(e * 31.6, s * 3.3, .98), (1.45, 1.05, .12), "conc2", .04)
    P_ = []
    for _ in range(420):
        x, y = rn.choice((-1, 1)) * rn.uniform(27, 100), rn.uniform(-30, 190)
        if abs(y) > 6.5 and not (x < -24 and y < 9): P_.append((x, y, float(h(np.float64(x), np.float64(y))) - .2, rn.uniform(3.2, 7.0)))
    trees("lt", P_, seed, 12); LD.tufts("tf", [q for q in [(e * rn.uniform(24.5, 40), rn.choice((-1, 1)) * rn.uniform(3.2, 12), -.05) for e in (-1, 1) for _ in range(110)] if q[0] > 0 or q[1] > -5.5], .55, "tre2", 7, seed)
    if mills:
        for k, (x, y, w, d, hh) in enumerate(((44, 92, 13, 7, 12), (72, 108, 9, 7, 9), (-52, 118, 12, 7, 11), (20 + 40, 135, 10, 6, 10), (-78, 100, 8, 6, 8))):
            z = float(h(np.float64(x), np.float64(y))) - .5; bx(f"mb{k}", T3(x, y, z + hh / 2), (w, d, hh / 2), "brickw", .05); [bx(f"mw{k}{i}{j}", T3(x - w + 1.6 + i * (2 * w - 3.2) / 5, y - d - .05, z + 2 + 3 * j), (.75, .1, 1.0), "glass" if (i + j) % 3 else "winl", 0) for i in range(6) for j in range(int(hh / 3.2))]
            mesh(f"mr{k}", [(x - w - .4, y - d - .4, z + hh), (x + w + .4, y - d - .4, z + hh), (x + w + .4, y + d + .4, z + hh), (x - w - .4, y + d + .4, z + hh), (x - w, y, z + hh + 3.4), (x + w, y, z + hh + 3.4)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], "pod"); rod(f"mc{k}", (x + w * .55, y + 2, z), (x + w * .55, y + 2, z + hh * 2.0), 1.25, "brickw", .85, 12); rod(f"md{k}", (x + w * .55, y + 2, z + hh * 2.0 - .8), (x + w * .55, y + 2, z + hh * 2.0), 1.1, "conc2", None, 12)

# ---------------- 병사 ----------------
WR = dict(top="gcoat", bot="cream", boot="boot", hand="glove", hat="hair", hatc="gun", cargo=False)
def soldier(nm, k, musket=True, w=None):
    """옛 군복 병사: 짙은 초록 웃옷·흰 바지·원통 모자(표지 없음)·엇멜빵·어깨에 멘 총"""
    q = person(nm, k, {**WR, **(w or {})}); U = q["U"]; Mh, Mc = q["Mh"], q["Mc"]; W = lambda *v: Mh @ V(v)
    rod(nm + "sk", W(-.01, 0, .10), W(-.03, 0, .40), .225 * U, "gun", .25 * U, 18); rod(nm + "sb", W(-.008, 0, .10), W(-.012, 0, .145), .235 * U, "steel", .235 * U, 18); rod(nm + "st", W(-.03, 0, .395), W(-.031, 0, .415), .262 * U, "chn", .262 * U, 18); nets(nm + "vi", lambda p: np.maximum(np.maximum(np.hypot((loc(p, Mh)[..., 0] - .15) / 1.0, loc(p, Mh)[..., 1]) - .185, .12 - loc(p, Mh)[..., 0]), np.abs(loc(p, Mh)[..., 2] - .105 + .35 * (loc(p, Mh)[..., 0] - .2)) - .014) * U, np.array(tuple(W(.2, 0, .1))) - .36, np.array(tuple(W(.2, 0, .1))) + .36, "chn", .013)
    rod(nm + "pp", W(.21, 0, .33), W(.20, 0, .47), .030 * U, "mkw", .045 * U, 8)
    import assets_px_salute as SA
    for s in (-1, 1): SA.wear(f"{nm}x{s}", q, lambda l, s=s: np.maximum(SA.bodyf(l, .020), np.abs((l[..., 1] * s + (l[..., 2] - .08) * .75)) - .020), "mkw", .013)
    SA.wear(nm + "bt", q, lambda l: np.maximum(SA.bodyf(l, .024), np.abs(l[..., 2] + .015) - .022), "mkw", .013)
    if musket: h = q["hl"]; f = Mc.to_3x3().normalized(); a = h + f @ V((.05, .0, -.10)); d = (f @ V((-.34, .02, 1.0))).normalized(); rod(nm + "mk", a, a + d * .62, .042, "wood", .032, 8); rod(nm + "mb", a + d * .55, a + d * 1.30, .024, "steel", .020, 8); rod(nm + "ms", a - d * .02, a - d * .16 + f @ V((.04, 0, 0)), .046, "wood", .065, 8)
    return q
def marchpose(f, **k): p = walk(f, .33, .20, 1, hands=True); p.update(hl=(.20, .24, 1.02), el=(-.6, 1, -.5), gl=(.2, 0, 1)); p.update(k); return p
class Squad:
    """자세마다 한 번 만들고, 병사마다 메시만 갈아 끼운다. sets = [자세 목록]"""
    def __init__(s, n, sets):
        s.sets = []
        for poses in sets:
            L = []
            for p in poses:
                o0 = set(bpy.data.objects); q = soldier("so", p); bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in o0]; L.append(([(o.data, o.matrix_world.copy()) for o in new], {k: q[k].copy() for k in ("head", "hl", "hr", "top") if k in q})); [bpy.data.objects.remove(o, do_unlink=True) for o in new]
            s.sets.append(L)
        s.o = []
        for j in range(n):
            row = [bpy.data.objects.new(f"sq{j}_{i}", d) for i, (d, _) in enumerate(s.sets[0][0][0])]
            for o in row: bpy.context.collection.objects.link(o); o["keep_"] = 1
            s.o.append(row)
    def put(s, j, M, i=0, st=0):
        parts, pts = s.sets[st][i % len(s.sets[st])]
        for o, (d, w) in zip(s.o[j], parts): o.data = d; o.matrix_world = M @ w; o.hide_render = False
        return {k: M @ v for k, v in pts.items()}
    def hide(s, j): [setattr(o, "hide_render", True) for o in s.o[j]]
WK = lambda **k: [marchpose((i + .5) / NC, **k) for i in range(NC)]
def wob(): return [pose(pel=(0, .02 * math.sin(a), .84), hip=(8 + 5 * math.sin(a), 6 * math.cos(a), 0), chest=(2, 8 * math.cos(a), 0), head=(-6, -8 * math.cos(a), 10 * math.sin(a)), hl=(.12, .58, 1.18 + .16 * math.sin(a)), hr=(.12, -.58, 1.18 - .16 * math.sin(a)), el=(-.3, 1, .1), er=(-.3, -1, .1), gl=(.2, 1, .2), gr=(.2, -1, .2), fl=(.12, .17, .09), fr=(-.12, -.17, .09)) for a in (2 * math.pi * k / 12 for k in range(12))]
FY = (-1.80, -.62, .62, 1.80); V_ = 1.30                 # 줄 간격, 걷는 빠르기(m/s)
def onb(b, x, y): r = b.r(x); return Matrix.Translation(b.p(x, y, 0)) @ E(math.degrees(r), 0, 0) @ E(0, 0, 180)

# ---------------- 샷 ----------------
CA = ((-38.0, -32.0, 11.0), (-12.6, 1.1, -2.7), 56)
X0 = -11.0                                               # 첫 장면 시작 때 맨 앞줄 자리
def crowd(b, sq, t, x0, rows, ph, off=None, st=0, lean=0):
    pts = []
    for r in range(rows):
        for f in range(4):
            j = r * 4 + f; o = off[j] if off is not None else 0.0; x = x0 - V_ * t + 1.75 * r + (.0 if off is None else .22 * math.sin(j * 2.1) * min(1, abs(o) * 3)); pts.append(sq.put(j, onb(b, x, FY[f] * .98) if abs(x) < 23 else T3(x, FY[f], 0) @ E(0, 0, 180), int(((ph + o) % 1) * NC), st))
    return pts
def coll(t): return max(0, min(1, (t - .10) / .55)) ** 1.7
def s_a():
    land(); b = Bridge(); sq = Squad(20, [WK(), wob()])
    def an(i):
        t = i / F; clip(2); ph = (t / 1.2) % 1; c = coll(t); v = max(0, t - .65); sw = .45 * math.exp(-2.2 * v) * math.sin(v * 10) if v else 0; amp = .34 * (1 - .75 * seg(t, .7, 2.5)); b.set(ph, amp, c, sw)
        if t < .30: P_ = crowd(b, sq, t, X0, 5, ph)
        else: P_ = [sq.put(r * 4 + f, onb(b, X0 - V_ * .30 + 1.75 * r + .5 * ease(seg(t, .3, 1.0)), FY[f] * .98) @ E(0, 0, 14 * math.sin(r * 3 + f)), int(t * 12 + r * 2 + f * 3), 1) for r in range(5) for f in range(4)]
        u = seg(t, .2, 3.5); cam = ((CA[0][0] + 2.0 * u, CA[0][1] - 1.5 * u, CA[0][2] + .8 * u), CA[1], CA[2]); return dict(cam=(V(cam[0]), V(cam[1]), CA[2]), a=dict(hz=HZ(cam), cor=V((-21, -2.6, WZ)), cor2=V((-17, 0, WZ)), col=V((-HX + 5.3 * math.sin(c * 1.25), -3.1, 5.6 * math.cos(c * 1.25))), sq=P_[1]["head"], end=b.p(-21, -2.6, 0), l0=V((-23.8, -4, WZ)), an=V((-31, -3.3, 1)), mid=V((0, -2.7, WZ))))
    return dict(cam=CA, n=53, anim=an)
CB = ((-50, -26, 16), (-2, -.4, 1.2), 51)
def s_b():
    """무너진 조각이 되감기듯 다시 서고, 카메라가 물러나 다리 전체가 보인다. 오른쪽 둑에서 병사들이 다가온다"""
    land(); b = Bridge(); sq = Squad(20, [WK()])
    def an(i):
        t = i / F; clip(2); c = 1 - ease(seg(t, .05, .75)); b.set((t / 1.2) % 1, .05, c, 0); crowd(b, sq, t, 23.5, 5, (t / 1.2) % 1); u = ease(seg(t, 0, 1.2)); w = seg(t, 1.0, 4.0); A0 = (CA[0][0] + 2, CA[0][1] - 1.5, CA[0][2] + .8); C1 = (CB[0][0] + 3 * w, CB[0][1] - 1 * w, CB[0][2] - 1.5 * w); mx = lambda p, q: tuple(x + (y - x) * u for x, y in zip(p, q)); cam = (mx(A0, C1), mx(CA[1], CB[1]), CA[2] + (CB[2] - CA[2]) * u); return dict(cam=(V(cam[0]), V(cam[1]), cam[2]), a=dict(hz=HZ(cam), chn=b.p(-10, -2.95, 2.2), l=V((-22, -3, .4)), r=V((22, -3, .4)), dk=b.p(3, -2.8, 0), sq=V((28 - V_ * t, -1, 2)), cor=V((-21, -2.6, WZ)), l0=V((-23.6, -4.5, WZ)), l1=V((23, -4.5, WZ))))
    return dict(cam=CB, n=60, anim=an)
def s_c():
    """맨 앞줄 정면: 발이 한꺼번에 떨어질 때마다 상판이 눌린다"""
    land(); b = Bridge(); sq = Squad(20, [WK()])
    def an(i):
        t = i / F; clip(.8); ph = (t / 1.2) % 1; b.set(ph, .10 + .10 * seg(t, 0, 4), 0); x = 12.0; P_ = crowd(b, sq, t, x, 5, ph); fx = x - V_ * t; z0 = b.z(fx) * .35; cam = ((fx - 7.6, -2.3 + .5 * t / 4, 2.05 + z0 - .5 * seg(t, 0, 4)), (fx + 1.2, -.05, .92 + z0), 56); return dict(cam=(V(cam[0]), V(cam[1]), 56), a=dict(hz=HZ(cam), **{f"f{k}": b.p(fx - .25, FY[k], .02) for k in range(4)}, h0=P_[0]["head"], h1=P_[1]["head"], h2=P_[2]["head"], h3=P_[3]["head"]))
    return dict(cam=((4.4, -2.3, 2), (13, 0, 1.3), 56), n=60, anim=an)
def s_d():
    """행렬 뒤에서: 앞으로 뻗은 상판이 점점 크게 출렁인다"""
    land(); b = Bridge(); sq = Squad(24, [WK()])
    def an(i):
        t = i / F; clip(1); ph = (t / 1.2) % 1; am = .15 + 1.55 * seg(t, .1, 3.4) ** 1.3; b.set(ph, am, 0); P_ = crowd(b, sq, t, 3.5, 6, ph); x = 21.5 - V_ * t * .75; cam = ((x - 1, -6.8 - 1.2 * math.sin(t * .45), 5.4), (-6, .2, -.1), 52); return dict(cam=(V(cam[0]), V(cam[1]), 52), a=dict(hz=HZ(cam), ch=b.p(2, -2.95, 1.2), far=b.p(-12, -2.7, 1), bk=P_[20]["head"], lo=b.p(-11, 2.7, 0), l0=V((-22, -4, WZ))))
    return dict(cam=((21, -1, 5), (-6, 0, .8), 50), n=60, anim=an)
def s_e():
    """앞줄 가까이: 걸으면서 고개를 갸웃한다"""
    land(); b = Bridge(); sq = Squad(12, [WK(), WK(head=(4, 13, 10)), WK(head=(4, -13, -10))])
    def an(i):
        t = i / F; clip(.6); ph = (t / 1.2) % 1; b.set(ph, .42, 0); x = 8.0; pts = []; k_ = t > .45
        for r in range(3):
            for f in range(4): xx = x - V_ * t + 1.75 * r + (.0 if r else .0); pts.append(sq.put(r * 4 + f, onb(b, xx, FY[f] * .92), int(ph * NC), ((1 if (f + r + int(t / 1.3)) % 2 else 2) if k_ else 0)))
        fx = x - V_ * t; z0 = b.z(fx) * .45; cam = ((fx - 6.3, .7 - .3 * t, 1.75 + z0), (fx + .6, -.22, 1.32 + z0), 52); return dict(cam=(V(cam[0]), V(cam[1]), 52), a=dict(hz=HZ(cam), **{f"h{k}": pts[k]["head"] + V((0, 0, .52)) for k in range(4)}, dk=b.p(fx - .4, 0, 0)))
    return dict(cam=((3, .9, 1.7), (9, 0, 1.4), 52), n=60, anim=an)
PV, RL, PP_ = 4.55, 3.35, 20                             # 그네 축 높이·줄 길이·한 번 왕복 장 수
def amp_(t):
    """밀 때마다 한 뼘씩 커지는 폭(라디안)"""
    p = PP_ / F; a = .16
    for k, g in enumerate((.18, .20, .22)): a += g * ease(seg(t, k * p + .02, k * p + p * .55))
    return a
def s_f():
    rn = random.Random(5)
    LD.ground(lambda X, Y: (LD.fb(X * .2, Y * .2, 3) - .5) * .35 * np.clip((np.hypot(X, Y) - 2) / 4, 0, 1) + np.clip((Y - 9) / 40, 0, 1) * 5, (-30, 34), (-13.2, 70), (lambda x, y: np.where((np.abs(x) < 2.2 + .5 * np.sin(y * 3)) & (np.abs(y) < .75 + .25 * np.sin(x * 4)), 1, np.where(LD.fb(x * .5, y * .5, 4) > .6, 2, 0)), ["lawn", "sol", "lawn2"]), 240, 220, "gd", 1.6)
    LD.tufts("tf", [(x, y, 0) for x, y in ((rn.uniform(-7, 8), rn.uniform(-9, 12)) for _ in range(420)) if abs(y) > 1.2 or abs(x) > 3.6], .28, "tre2", 8, 5); trees("bt", [(rn.uniform(-26, 28), rn.uniform(20, 62), 1.2, rn.uniform(3.5, 7)) for _ in range(120)], 4, 6)
    tx = 3.5; nets("tk", lambda p: smin(cone(p, (tx, .5, -.3), (tx - .15, .5, 4.2), .52, .36), smin(cone(p, (tx - .1, .5, 3.9), (-2.4, .05, PV + .28), .30, .15), cone(p, (tx, .5, 4.0), (tx + 1.6, 1.0, 6.4), .30, .16), .25), .25) - .05 * vn(p * np.array([5, 5, 1.3])), (-2.8, -.5, -.4), (5.6, 1.7, 6.8), "wood", .07)
    for k, (x, y, z, r) in enumerate(((3.2, .9, 6.6, 1.7), (1.0, 1.0, 6.9, 1.5), (5.0, 1.1, 6.2, 1.5), (-1.6, .8, 6.3, 1.15), (2.2, .5, 7.8, 1.6))): nets(f"lf{k}", lambda p: np.linalg.norm((p - np.array([x, y, z])) / np.array([1.15, .9, .8]), axis=-1) - r + .55 * vn(p / .42 + k) + .20 * vn(p / .16), (x - r * 1.4, y - r * 1.2, z - r), (x + r * 1.4, y + r * 1.2, z + r), "tre2" if k % 2 else "lawn", .09)
    [rod(f"fw{k}", (x, y, 0), (x, y, .22), .012, "tre2") or bx(f"fx{k}", T3(x, y, .24), (.045, .045, .03), ("mrd", "mky", "mkw")[k % 3], .01) for k, (x, y) in enumerate((rn.uniform(-5, 6), rn.choice((-1, 1)) * rn.uniform(1.3, 3)) for _ in range(40))]
    with Grp() as sg: bx("se", T3(0, 0, -RL), (.17, .34, .035), "wood", .01); [rod(f"rp{s}", (0, s * .30, 0), (0, s * .30, -RL), .022, "cream") for s in (-1, 1)]
    KID = dict(top="mrd", bot="denim", boot="boot", hand="skin", hat="hair", size=.74, cargo=False, anchor="pel"); BIG = dict(top="mustard", bot="khaki", boot="boot", hand="skin", hat="cap", hatc="teal", size=.98, cargo=False); st = [[]]
    def an(i):
        t = i / F; clip(.8); clear(st[0]); o0 = set(bpy.data.objects); w = 2 * math.pi * i / PP_; A_ = amp_(t); th = -A_ * math.cos(w); fw = math.sin(w); M = T3(0, 0, PV) @ E(0, -math.degrees(th), 0); sg.set(M); g = .5 + .5 * fw                 # fw>0 앞으로 가는 중: 다리를 편다
        S_ = M @ T3(-.02, 0, -RL - .62 * .74); q = person("kd", pose(pel=(0, 0, .60), hip=(-10 - 14 * g, 0, 0), chest=(4 + 8 * (1 - g), 0, 0), head=(-2 + 8 * (1 - g), 0, 0), hl=(.26, .24, 1.16), hr=(.26, -.24, 1.16), el=(-.6, 1, -.6), er=(-.6, -1, -.6), gl=(0, 0, 1), gr=(0, 0, 1), fl=(.62, .11, .30 + .32 * g), fr=(.62, -.11, .30 + .32 * g), tl=(-10 + 20 * g, 0), tr=(-10 + 20 * g, 0)), KID, (), S_)
        for s, k in ((1, "hl"), (-1, "hr")): pass
        c = max(0, math.cos(w)) ** 3 if i % PP_ < PP_ / 2 else max(0, math.cos(w)) ** 6; ps = seg(i % PP_, 0, 5) * (1 - seg(i % PP_, 5, 11)) if i % PP_ < 11 else 0; bx0 = -RL * math.sin(A_) * .90 - .62; px_ = bx0 - .10 + .34 * ps; r = person("bg", pose(hip=(5 + 13 * ps, 0, 0), chest=(4 + 8 * ps, 0, 0), head=(-6 - 6 * ps, 0, 0), hl=(.40 + .20 * ps, .20, 1.22), hr=(.40 + .20 * ps, -.20, 1.22), el=(-.5, 1, -.8), er=(-.5, -1, -.8), gl=(.6, 0, 1), gr=(.6, 0, 1), fl=(.24, .12, .09), fr=(-.26, -.12, .09)), BIG, (), T3(px_, .02, 0)); st[0] = [o for o in bpy.data.objects if o not in o0]
        cam = ((-.48, -14.2, 2.4), (-.42, 0, 1.95), 39); return dict(cam=(V(cam[0]), V(cam[1]), 39), a=dict(hz=V((0, 9000, -340)), kid=q["head"], big=r["head"], push=r["hl"], pv=V((0, -.3, PV)), seat=M @ V((0, 0, -RL)), **{f"r{k}": V((RL * math.sin(A_ * (k / 6 - 1)), -.4, PV - RL * math.cos(A_ * (k / 6 - 1)))) for k in range(13)}))
    return dict(cam=((-.35, -11.8, 2.6), (-.25, 0, 2.42), 55), n=60, anim=an)
def s_g():
    """옆에서: 발소리 박자마다 상판 출렁임이 커진다"""
    land(); b = Bridge(); sq = Squad(32, [WK()])
    def an(i):
        t = i / F; clip(4); ph = (t / 1.2) % 1; am = .08 + 1.8 * seg(t, .3, 4.0) ** 1.3; b.set(ph, am, 0); P_ = crowd(b, sq, t, -3.5, 8, ph); cam = ((-1.5 - .5 * t, -29.5, 3.4), (-1.9 - .5 * t, 0, -1.0), 56); return dict(cam=(V(cam[0]), V(cam[1]), 56), a=dict(hz=HZ(cam), **{f"d{k}": b.p(-14 + 2 * k, -2.8, -.3) for k in range(15)}, **{f"b{k}": V((-14 + 2 * k, -2.8, -.3)) for k in range(15)}, **{f"f{r}": b.p(-3.5 - V_ * t + 1.75 * r, -1.8, 0) for r in range(8)}))
    return dict(cam=((1, -37, 2.6), (0, 0, 2.0), 56), n=68, anim=an)
TB = 2.0
def s_h():
    """쇠사슬 끝 볼트: 흔들릴 때마다 금이 벌어지다 2.0초에 똑"""
    rn = random.Random(3)
    for r in range(9):
        for k in range(7): bx(f"sw{r}{k}", T3(-2.6 + 1.02 * k + .5 * (r % 2), 1.15 + rn.uniform(-.05, .05), -2.6 + .66 * r), (.49, .5, .31), ("stn", "conc2", "stn", "wall")[(r * 5 + k * 3) % 4], .06)
    bx("bk", T3(0, 2.2, 0), (6, .6, 6), "wall", 0)
    for r in range(4): bx(f"sb{r}", T3(-1.95 + rn.uniform(-.03, .03), .0, -1.55 + .92 * r), (.75, 1.0, .44), "stn" if r % 2 else "conc2", .07)
    bx("pl0", T3(-1.13, 0, 0), (.09, .62, .95), "chn", .03); [rod(f"pn{y}{z}", (-1.06, y, z), (-.96, y, z), .10, "steel", None, 6) for y in (-.45, .45) for z in (-.75, .75)]
    for s in (-1, 1): nets(f"fk{s}", lambda p: np.maximum(np.minimum(np.hypot(p[..., 0], p[..., 1]) - .46, rbox(p, T3(-.6, 0, s * .52), (.55, .38, .3), .02)), np.abs(p[..., 2] - s * .52) - .10), (-1.2, -.6, s * .52 - .2), (.6, .6, s * .52 + .2), "chn", .03)
    BL = lambda nm: nm
    with Grp() as up: rod("bh", (0, 0, .64), (0, 0, .86), .30, "rust", None, 6); nets("bu", lambda p: np.maximum(np.maximum(np.hypot(p[..., 0], p[..., 1]) - .165, .27 + .05 * np.sin(np.arctan2(p[..., 1], p[..., 0]) * 5) + .03 * np.sin(p[..., 0] * 40) - p[..., 2]), p[..., 2] - .66), (-.25, -.25, .15), (.25, .25, .75), "rust", .018)
    with Grp() as lo: nets("bl", lambda p: np.maximum(np.maximum(np.hypot(p[..., 0], p[..., 1]) - .165, p[..., 2] - .265 - .05 * np.sin(np.arctan2(p[..., 1], p[..., 0]) * 5) - .03 * np.sin(p[..., 0] * 40)), -.95 - p[..., 2]), (-.25, -.25, -1.0), (.25, .25, .40), "rust", .018); rod("bn", (0, 0, -.84), (0, 0, -.64), .29, "steel", None, 6); [rod(f"bt{k}", (0, 0, -.93 + .05 * k), (0, 0, -.915 + .05 * k), .180, "chn", None, 12) for k in range(2)]
    with Grp() as ey:
        nets("ey", lambda p: np.maximum(np.maximum(np.minimum(np.hypot(p[..., 0], p[..., 1]) - .40, rbox(p, T3(1.25, 0, 0), (1.25, .19, .5), .02)), .19 - np.hypot(p[..., 0], p[..., 1])), np.abs(p[..., 2]) - .13), (-.5, -.5, -.2), (2.6, .5, .2), "steel", .03); nets("e2", lambda p: np.maximum(np.minimum(np.hypot(p[..., 0] - 2.6, p[..., 1]) - .40, rbox(p, T3(4.0, 0, .24), (1.4, .19, .5), .02)), np.abs(p[..., 2] - .24) - .12), (2.1, -.5, .05), (5.5, .5, .45), "chn", .04); rod("ej", (2.6, 0, -.25), (2.6, 0, .5), .16, "steel", None, 8)
    cr = [rod(f"ck{k}", (.170 * math.cos(a), .170 * math.sin(a), .27 + .05 * math.sin(a * 5)), (.170 * math.cos(a + .2), .170 * math.sin(a + .2), .27 + .05 * math.sin((a + .2) * 5)), .018, "gun", None, 5) for k, a in enumerate(-3.05 + .2 * j for j in range(15))]; [o.__setitem__("keep_", 1) for o in cr]
    def an(i):
        t = i / F; clip(.4); k = .012 + .05 * seg(t, 0, TB) ** 1.5; j = math.sin(t * 2 * math.pi / .6) * (1 if t < TB else 0); v = t - TB; g = .035 * seg(t, .9, TB) + (0 if v < 0 else 0)
        for n, o in enumerate(cr): o.hide_render = not (n < 15 * seg(t, .35, 1.7)) or v >= 0
        if v < 0: up.set(T3(k * .6 * j, 0, g) @ E(0, 2.5 * j * seg(t, .8, TB) + 3 * seg(t, 1.2, TB), 0)); lo.set(T3(k * .4 * j, 0, 0)); ey.set(T3(k * j, 0, k * .8 * j) @ E(0, -9 + 2.6 * j * (.4 + seg(t, 0, TB)), 0))
        else: v = .16 * min(1, v * 5) + .36 * v; up.set(T3(.50 * v, -.80 * v, .05 + 2.7 * v - 3.0 * v * v) @ E(v * 220, v * 330, 0)); lo.set(T3(-.02, -.05 * v, -.02 - .75 * v * v) @ E(0, -9 * v, 0)); ey.set(T3(.35 * min(1, v * 6) + 1.5 * v, -.15 * v, 1.1 * v) @ E(0, -9 - 16 * v + 5 * math.sin(v * 14), 0))
        z_ = seg(t, 0, TB); cam = ((1.0 - .35 * z_, -7.6 + 1.7 * z_, 2.35 - .6 * z_), (.35 - .15 * z_, 0, .42), 58); return dict(cam=(V(cam[0]), V(cam[1]), 58), a=dict(crk=V((.05, -.17, .27)), bolt=V((0, -.3, .74)), eye=V((1.3, -.2, .15)), stone=V((-1.9, -1.0, .4))))
    return dict(cam=((1, -7.6, 2.3), (.3, 0, .4), 58), n=60, anim=an)
def s_i():
    """발을 흐트러뜨려 걷는다(다리 잠잠) → 2.3초부터 발이 다시 맞는다 → 끝 장이 첫 장면 첫 장"""
    land(); b = Bridge(); sq = Squad(20, [WK()]); rn = random.Random(12); of = [((rn.random() + .5) % 1) - .5 for _ in range(20)]
    def an(i):
        t = i / F; tt = t - 4.0; clip(2); ph = (tt / 1.2) % 1; k = 1 - ease(seg(t, 2.2, 3.4)); b.set(ph, .02 + .32 * seg(t, 2.8, 4.0), 0); P_ = crowd(b, sq, tt, X0, 5, ph, [o * k for o in of]); u = 1 - ease(seg(t, 0, 3.6)); cam = ((CA[0][0] + 6 * u, CA[0][1] - 1.0 * u, CA[0][2] - 3.0 * u), (CA[1][0] + 7.5 * u, CA[1][1], CA[1][2] - .2 * u), CA[2]); return dict(cam=(V(cam[0]), V(cam[1]), CA[2]), a=dict(hz=HZ(cam), sq=P_[1]["head"], ft=b.p(X0 - V_ * tt, -1.8, 0), cor=V((-21, -2.6, WZ)), l0=V((-23.8, -4, WZ)), dk=b.p(-14, -2.7, 0)))
    return dict(cam=CA, n=60, anim=an)
SHOTS = dict(a=s_a, b=s_b, c=s_c, d=s_d, e=s_e, f=s_f, g=s_g, h=s_h, i=s_i)
if __name__ == "__main__": main(SHOTS, spp=32)
