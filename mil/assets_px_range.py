"""MD130 총의 반동 3D: 노을 사격장의 엎드려쏴 병사(prone)·느린 재생(close)·총 단면(cut)·저울(bal)·줄에 매단 총(hang)·어깨(shd)·총구(muz). 총·사수·사격장은 개략(특정 모델 치수·표식 아님).
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_range.py <샷> out/MD130/px3 [장 번호,…]"""
from assets_px_land import *
def gy(x, y): x, y = np.asarray(x, float), np.asarray(y, float); e = np.clip((np.hypot(x * .6, y) - 1.0) / 2, 0, 1); return (fb(x * .7, y * .7, 4) - .5) * .30 * e + (fb(x * 4, y * 4, 8, 2) - .5) * .035 * np.exp(-(y / 8) ** 2) + (2.0 + 1.5 * (fb(x * .35, y * .35, 6) - .5)) * np.exp(-((y - 16 - 1.6 * (fb(x * .3, y * 0, 9) - .5)) / 3.6) ** 2)
def rng(second=True, seed=2):
    g = lambda x, y: float(gy(x, y)); rn = random.Random(seed); ground(gy, (-30, 30), (-7, 40), nx=380, ny=260)
    for j, (y, x) in enumerate(((0, -.95), (2.7, -.7), (5.4, -.9))): mat3(x, y, j)
    for k in range(4): tufts(f"tf{k}", [(X, Y, g(X, Y)) for X, Y in ((rn.uniform(-7, 8), rn.choice((rn.uniform(1.0, 1.9), rn.uniform(-3, -.8), rn.uniform(3.4, 12)))) for _ in range(80))], (.12, .18, .16, .26)[k], ("grass", "khaki", "uni2", "khaki")[k], 9, k)
    for i in range(14): X, Y = rn.uniform(-6, 7), rn.choice((rn.uniform(1.2, 9), rn.uniform(-2.6, -1.1))); stone(X, Y, g(X, Y) + .01, rn.uniform(.05, .17), i)
    for i in range(9): X = -13 + i * 3.3 + rn.uniform(-.8, .8); pine(X, 19, 1.0, rn.uniform(3.6, 5.6), 300 + i)
    for k in range(3): tufts(f"tg{k}", [(X, Y, g(X, Y)) for X, Y in ((rn.uniform(-16, 16), rn.uniform(9.5, 15.5)) for _ in range(170))], (.22, .34, .28)[k], ("grass", "khaki", "uni2")[k], 9, 20 + k)
    for i in range(16): X, Y = rn.uniform(-14, 14), rn.uniform(11, 15); stone(X, Y, g(X, Y), rn.uniform(.12, .38), 60 + i)
    for k in range(6):                                                                   # 과녁판(둥근 표적)
        X = -5.4 + k * 2.2; z = g(X, 11.5); [rod(f"tl{k}{s_}", (X + s_ * .36, 11.5, z - .1), (X + s_ * .36, 11.5, z + 1.25), .035, "wood") for s_ in (-1, 1)]; bx(f"tb{k}", T3(X, 11.45, z + .95), (.46, .03, .46), "paper"); [rod(f"tr{k}{q}", (X, 11.41 - .01 * q, z + .95), (X, 11.40 - .01 * q, z + .95), (.36, .22, .08)[q], ("gun", "paper", "red")[q], verts=20) for q in range(3)]
    fx, fy = -2.7, 7.0; rod("fp", (fx, fy, 0), (fx, fy, 3.1), .035, "wood"); n = 9; vs = [(fx - i * .13, fy + .05 * math.sin(i * 1.1), 3.05 - .05 * i - j * (.62 - .035 * i)) for i in range(n) for j in (0, 1)]; mesh("flag", vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)], "red", True)
    for x in (2.3, 3.7): rod(f"tw{x}", (x, 9.0, 0), (x + (.12 if x < 3 else -.12), 9.2, 2.7), .05, "wood"); rod(f"tb{x}", (x, 10.2, 0), (x, 10.0, 2.7), .05, "wood")
    bx("twf", T3(3.0, 9.6, 2.7), (.95, .75, .05), "wood"); bx("twr", T3(3.0, 9.6, 4.05) @ E(0, 6), (1.1, .95, .05), "helm"); [rod(f"tp{x}{y}", (x, y, 2.7), (x, y, 4.0), .035, "wood") for x in (2.15, 3.85) for y in (8.95, 10.25)]; [bx(f"twb{z}", T3(3.0, 8.88, z), (.95, .02, .05), "wood") for z in (2.95, 3.2)]
def mat3(x, y, j):
    vs, fs = [], []; n = 26
    for i in range(n + 1): X = x - 1.05 + 2.0 * i / n; z = .035 + .012 * (i % 2); vs += [(X, y - .42, z), (X, y + .42, z), (X, y - .42, -.05), (X, y + .42, -.05)]
    for i in range(n): a = 4 * i; fs += [(a, a + 4, a + 5, a + 1), (a, a + 2, a + 6, a + 4)]
    mesh(f"mat{j}", vs, fs, "blanket")
def recoil(t):
    """발사 뒤 t초 → (밀린 거리 m, 총구 들림°, 몸 밀림 m). 설명용 크기"""
    if t < 0: return 0, 0, 0
    a = min(1, t / .06) * math.exp(-max(0, t - .06) * 5.5); b = min(1, t / .12) * math.exp(-max(0, t - .12) * 4); return .055 * a, 2.6 * b, .030 * b
def shooter(t, y=0.0, nm="s", gap=0.0, res=.0105, br=0.0, wear=None, k=1.0, detail=True):
    """엎드려쏴. t=발사 뒤 초, gap=개머리판과 어깨 사이 틈(m), k=반동 크기"""
    dx, up, db = [q * k for q in recoil(t)]; Rf = T3(-.215 - dx + gap, y - .105, .335 + br * .4) @ E(0, -up); W_ = lambda *v: V(v); M = T3(-.66 - db, y + .22, .20) @ E(0, 0, -9) @ E(0, 90, 0); inv = M.inverted(); loc_ = lambda v: tuple(inv @ v); d_ = lambda v: tuple(inv.to_3x3() @ V(v)); rr = Rf.to_3x3()
    q = person(nm, pose(pel=(0, 0, 0), hip=(-3, 0, 0), chest=(-24 - br * 60, 0, 4), head=(-52, 10, 0), hl=loc_(Rf @ V((.16, .035, -.02))), hr=loc_(Rf @ V((-.085, .0, -.05))), gl=d_(rr @ V((1, -.10, .12))), pl=d_(rr @ V((0, .25, -1))), gr=d_(rr @ V((1, .02, .15))), pr=d_(rr @ V((0, -1, -.1))), el=d_((.1, .5, -1)), er=d_((-.1, -.75, -1)), grip=(.62, .85), thumb=(1, 1), fl=(-.02, .34, -.83), fr=(-.02, -.30, -.83), kl=(1, .3, 0), kr=(1, -.3, 0), tl=(62, 42), tr=(62, 42)), {**dict(hat="helm", hatc="helm", hand="skin", hem=.05, reach=1), **(wear or {})}, ("vest", "belt") if detail else ("belt",), M=M, res=res, wind=0)
    rifle(Rf, nm + "r"); return q, Rf
ANC = lambda Rf: dict(muz=Rf @ V((.70, 0, .055)), butt=Rf @ V((-.33, 0, .005)), ej=Rf @ V((.06, -.03, .05)), mid=Rf @ V((.1, 0, .03)))
def s_prone():
    rng(); shooter(-1, 2.7, "o", res=.014, wear=dict(hat="cap", hatc="uni2"), detail=False)
    def b(f, i): q, Rf = shooter((i - 5) / 12, br=.012 * math.sin(6.2832 * f)); return dict(a=dict(**ANC(Rf), hz=V((0, 90000, .7))))
    return loop(36, b, ((2.2, -2.6, .66), (-.24, 0, .47), 42))
def s_close():
    rng()
    def b(f, i): q, Rf = shooter((i - 5) / 34); return dict(a=dict(**ANC(Rf), hz=V((0, 90000, .55))))
    return loop(34, b, ((.10, -2.75, .64), (-.20, 0, .46), 45))
def s_shd():
    """0~33장: 틈이 있어 총만 튀어 어깨를 때림 → 34~67장: 꽉 붙여 총과 몸이 함께 조금 밀림"""
    rng(False)
    def b(f, i): loose = i < 34; j = i if loose else i - 34; t = (j - 9) / 30; g = .10 if loose else 0; dx = recoil(t)[0] * 1.6; q, Rf = shooter(t, gap=g, k=1.9 if loose else .75, res=.009); return dict(a=dict(**ANC(Rf), sh=q["shoR"], hz=V((0, 90000, .7))))
    return loop(68, b, ((-.36, -1.95, .80), (-.38, 0, .50), 31))
def halfpipe(name, x0, x1, r0, r1, c, cf="sec", n=22, r0b=None):
    """y>0 쪽만 남긴 통(앞이 잘려 속이 보임). cf=잘린 면 재질. r0=0이면 속이 찬 봉"""
    vs, fs, mt = [], [], []; r0b = r0 if r0b is None else r0b
    for X, ri in ((x0, r0), (x1, r0b)):
        for r in (ri, r1): vs += [(X, r * math.sin(math.pi * i / n), r * math.cos(math.pi * i / n)) for i in range(n + 1)]
    m_ = n + 1; ix = lambda a, b, i: (a * 2 + b) * m_ + i
    for i in range(n): fs += [(ix(0, 1, i), ix(1, 1, i), ix(1, 1, i + 1), ix(0, 1, i + 1)), (ix(0, 0, i), ix(0, 0, i + 1), ix(1, 0, i + 1), ix(1, 0, i)), (ix(0, 0, i), ix(0, 1, i), ix(0, 1, i + 1), ix(0, 0, i + 1)), (ix(1, 0, i), ix(1, 0, i + 1), ix(1, 1, i + 1), ix(1, 1, i))]; mt += [0, 0, 1, 1]
    for i in (0, n): fs.append((ix(0, 0, i), ix(0, 1, i), ix(1, 1, i), ix(1, 0, i))); mt.append(1)
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = add(name, me, c, cf); me.polygons.foreach_set("material_index", mt); me.update(); return o
def bullet(name, M, s=1.0, c="copper"):
    prof = [(-.50, .0), (-.50, .090), (-.42, .100), (.05, .100), (.22, .085), (.38, .055), (.50, .012), (.505, 0)]; n = 20; vs = [(x, r * math.cos(6.2832 * i / n), r * math.sin(6.2832 * i / n)) for x, r in prof for i in range(n)]; fs = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(prof) - 1) for i in range(n)]
    o = mesh(name, vs, fs, c, True); o.matrix_world = M @ Matrix.Scale(s, 4); return o
def s_cut():
    """가스가 총알과 노리쇠를 양쪽으로 미는 단면(68장): 0~8장 터지기 전 → 총알이 오른쪽으로, 총 전체는 왼쪽으로 조금씩"""
    def b(f, i):
        u = max(0, (i - 9) / 46); x = -.12 * min(1.2, u) ** 1.0; bxx = .30 + 2.9 * u ** 1.55
        halfpipe("brl", .02 + x, 3.4 + x, .105, .27, "gun"); halfpipe("chm", -.72 + x, .02 + x, .165, .36, "gun"); halfpipe("ext", .02 + x, .50 + x, .27, .36, "gun"); halfpipe("case", -.70 + x, -.03 + x, .140, .163, "copper", "expl"); halfpipe("rim", -.75 + x, -.70 + x, 0, .163, "copper", "expl")
        halfpipe("bolt", -1.75 + x, -.76 + x, 0, .205, "steel"); halfpipe("rcv", -2.4 + x, -.72 + x, .225, .36, "gun"); [halfpipe(f"lug{k}", -.98 + x, -.80 + x, .205, .300, "steel") for k in (0,)]
        for k in range(5): rod(f"rf{k}", (.10 + x + k * .55, .098, -.03), (.62 + x + k * .55, .060, .080), .010, "steel", verts=5)
        for k in range(7): bx(f"rb{k}", T3(.75 + x + k * .36, .13, .262), (.055, .10, .035), "web"); bx(f"rc{k}", T3(.75 + x + k * .36, .13, -.262), (.055, .10, .035), "web")
        for k in range(6): p = V((-2.35 + x + k * .13, .10, 0)); rod(f"sp{k}", p + V((0, 0, -.17)), p + V((.065, 0, .17)), .018, "steel", verts=6); rod(f"sq{k}", p + V((.065, 0, .17)), p + V((.13, 0, -.17)), .018, "steel", verts=6)
        if bxx < 4.4: bullet("blt", T3(bxx + x, 0, 0))
        a = i / 68; return dict(cam=((.12 + .12 * a, -5.2, 1.0), (.12 + .12 * a, 0, .06), 48), a=dict(gl=V((-.68 + x, 0, 0)), gr=V((min(bxx, 4) - .5 + x, 0, 0)), blt=V((min(bxx, 4) + x, 0, 0)), bolt=V((-1.2 + x, 0, .1)), top=V((0, 0, .105))))
    return loop(68, b, ((.12, -5.2, 1.0), (.12, 0, .06), 48))
def s_bal():
    """0~33장 왼쪽 접시에 총알 하나 → 34~66장 오른쪽에 소총이 놓이며 기움 → 67~100장 총알이 800개 넘게 쌓여 다시 수평"""
    rng(False); rn = random.Random(4); me = bullet("b0", T3(0, 0, -50), .085, "mustard").data; N = 825; pos = []
    lay, z = 0, .02
    while len(pos) < N:
        r = .44 * (1 - lay / 15) ** .6; k = int(r * r * 3.14 / (.034 * .078)) + 1
        for q in range(k):
            rr = r * math.sqrt((q + .5) / k); a = q * 2.39996 + lay; pos.append((rr * math.cos(a), rr * math.sin(a), z + rn.uniform(-.006, .006)))
        lay += 1; z += .030
    pos = pos[:N]; rn2 = random.Random(5); order = list(range(N)); hp = []
    for j in order: o = bpy.data.objects.new(f"hb{j}", me); bpy.context.collection.objects.link(o); o.scale = (.115,) * 3; o.rotation_euler = (rn2.uniform(0, 6), rn2.uniform(-.3, .3), rn2.uniform(0, 6)); o.hide_render = True; hp.append(o)
    Y0 = .3; C = V((0, Y0, 1.62)); rod("post", (0, Y0 + .03, 0), (0, Y0 + .03, 1.7), .035, "wood", .028); nets("base", lambda p: rbox(p, T3(0, Y0, .05), (.34, .24, .06), .03) - .004 * vn(p / .05), (-.4, Y0 - .3, -.05), (.4, Y0 + .3, .15), "wood", .012); rod("piv", C + V((0, -.07, 0)), C + V((0, .08, 0)), .030, "copper")
    def b(f, i):
        fall = ease((i - 36) / 7); add_ = ease((i - 67) / 26); n = 1 if i < 67 else int(1 + (N - 1) * add_); u = 0 + 1.0 * ease((i - 42) / 8) + .10 * math.exp(-max(0, i - 50) * .25) * math.sin(max(0, i - 48) * .9) * (i > 42); u = u * (1 - ease((i - 78) / 18)) if i >= 67 else u; ang = 11 * u + .5 * math.sin(i * .35)
        for j, o in enumerate(hp): o.hide_render = j >= n
        Rb = T3(*C) @ E(0, ang); L_ = Rb @ V((-.62, 0, 0)); R_ = Rb @ V((.62, 0, 0)); o = rod("beam", L_, R_, .022, "copper"); nets("hub", lambda p: ell(p, Rb, (.075, .05, .055)), Rb.translation - V((.1, .1, .1)), Rb.translation + V((.1, .1, .1)), "copper", .008); out = {}
        for s, e in (("l", L_), ("r", R_)):
            pc = e + V((0, 0, -.88)); out["pan" + s] = pc
            for a in (90, 210, 330): rod(f"ch{s}{a}", e, pc + V((.50 * math.cos(R(a)), .50 * math.sin(R(a)) * .8, .03)), .007, "steel", verts=5)
            nets("pan" + s, lambda p, pc=pc: np.maximum(np.abs(np.hypot((p[..., 0] - pc[0]) / 1, (p[..., 1] - pc[1]) / .8) * .0 + p[..., 2] - pc[2] - .16 * (np.hypot(p[..., 0] - pc[0], (p[..., 1] - pc[1]) / .8) / .52) ** 4 * .5) - .010, np.hypot(p[..., 0] - pc[0], (p[..., 1] - pc[1]) / .8) - .52), pc - V((.56, .5, .05)), pc + V((.56, .5, .14)), "steel", .011)
        for j in range(n):
            x, y, z = pos[j] if n > 1 else (0, 0, .02); hp[j].location = out["panl"] + V((x, y * .8, z + .5 * max(0, 1 - (add_ * N - j) / 60) ** 2 * (i >= 67) * (j > 0)))
        if n == 1: hp[0].rotation_euler = (0, 0, .5); hp[0].scale = (.42,) * 3; hp[0].location.z += .045
        else: hp[0].scale = (.115,) * 3
        if i >= 34: rifle(T3(*(out["panr"] + V((-.12, -.06, .10 + .9 * (1 - fall))))) @ E(82, 0, 24) @ Matrix.Scale(.92, 4), "rf")
        return dict(cam=((.25, -4.6, 1.15), (0, .3, .98), 44), a=dict(**out, hz=V((0, 90000, 1.15)), bl=out["panl"] + V((0, 0, .06))))
    return loop(101, b, ((.25, -4.6, 1.15), (0, .3, .98), 44))
def s_hang():
    """줄에 매단 총이 쏘는 순간 뒤로(왼쪽) 밀려 흔들림(34장)"""
    rng(False)
    for x in (-1.25, 1.25): log((x, .25, -.05), (x * .92, .25, 2.25), .055, int(x * 10) + 60)
    log((-1.4, .25, 2.22), (1.4, .25, 2.24), .055, 9)
    def b(f, i):
        t = max(0, (i - 5) / 12); a = 24 * math.sin(min(t * 2.05, 2.6)) * math.exp(-t * .12); dx = -1.15 * math.sin(R(a)); z = 2.2 - 1.15 * math.cos(R(a)); M = T3(dx + .02, .25, z - .14) @ E(0, 0); rifle(M, "rf")
        for x in (-.30, .34): p = M @ V((x, 0, .10)); rod(f"st{x}", V((x, .25, 2.2)), p, .007, "cream", verts=5); [rod(f"lp{x}{k}", p, M @ V((x, s * .025, -.0)), .008, "cream", verts=5) for k, s in enumerate((-1, 1))]
        return dict(a=dict(**ANC(M), hz=V((0, 90000, .95)), rest=V((.02 - .33, .25, .91))))
    return loop(34, b, ((.15, -3.35, 1.0), (.0, .25, 1.20), 48))
def s_muz(): rng(False); rifle(T3(-.62, 0, .55), "rf"); person("h", pose(), None, (), M=T3(-9, 0, 0)); return dict(cam=((.95, -1.15, .70), (.17, 0, .60), 44), a=dict(muz=V((.08, 0, .605)), hz=V((0, 90000, .70))))
SHOTS = dict(prone=s_prone, close=s_close, shd=s_shd, cut=s_cut, bal=s_bal, hang=s_hang, muz=s_muz)
if __name__ == "__main__": main(SHOTS)
