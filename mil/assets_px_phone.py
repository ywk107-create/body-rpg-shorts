"""MD104 병사 휴대폰 3D: 18시로 넘어가는 시계와 켜지는 폰(desk)·저녁 생활관에서 폰 보는 병사(use)·넘어가는 탁상달력(cal)·일과 마치고 돌아오는 병사(back)·24시간 문자판(hours)·폰 뒷면(rear)·카메라 단면(lens)·훈련병(tri). 생활관·막사는 특정 부대가 아닌 개략, 휴대폰은 가상의 모양.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_phone.py <샷> out/MD104/px3 [장 번호,…]"""
from assets_px_room import *
def phone(M, nm="ph", on=True, s=1.0, rear=False):
    """가상의 휴대폰. M 원점=가운데, 화면은 -Y, 위는 +Z (s=크기 배율)"""
    M = M @ Matrix.Scale(s, 4); o = [bx(nm + "b", M, (.038, .0050, .079), "gun", .0045), bx(nm + "s", M @ T3(0, -.0052, 0), (.0345, .0008, .0745), "screen" if on else "glass", 0), bx(nm + "k", M @ T3(.0388, 0, .025), (.0012, .0022, .014), "steel", 0)]
    if on:
        o.append(bx(nm + "t", M @ T3(0, -.0062, .062), (.030, .0005, .004), "paper", 0))
        for i in range(12): c = ("red", "mustard", "blue", "cream", "winl", "teal")[(i * 5 + i // 4) % 6]; o.append(bx(f"{nm}i{i}", M @ T3(-.0225 + (i % 4) * .015, -.0062, .030 - (i // 4) * .020), (.0052, .0006, .0062), c, 0))
        for i in range(4): o.append(bx(f"{nm}d{i}", M @ T3(-.0225 + i * .015, -.0062, -.058), (.0052, .0006, .0062), ("grass", "blue", "red", "paper")[i], 0))
    if rear:
        o.append(bx(nm + "m", M @ T3(.016, .0062, .053), (.0165, .0022, .0195), "steel", .002))
        for i, (x, z, r) in enumerate(((.0225, .062, .0068), (.0225, .045, .0068), (.0085, .0535, .0052))): a = M @ V((x, .0075, z)); b = M @ V((x, .0112, z)); o += [rod(f"{nm}l{i}", a, b, r * s, "gun", verts=28), rod(f"{nm}n{i}", b, M @ V((x, .0116, z)), r * .74 * s, "glass", verts=28), rod(f"{nm}o{i}", b, M @ V((x, .0119, z)), r * .34 * s, "blue", verts=20)]
        o.append(rod(nm + "f", M @ V((.0085, .008, .066)), M @ V((.0085, .0092, .066)), .0028 * s, "winl", verts=14))
    return o
def s_desk():
    """17:59→18:00으로 넘어가는 순간 침대 옆 탁자의 폰이 켜진다(30장: 6장부터 넘어감)"""
    for i in range(7): bx(f"tp{i}", T3(-2.4 + i * .8, .2, -.06), (.399, 1.4, .03), "wood", .008)
    y = 2.2; [bx(f"w{k}", T3(*c), h, "wall", 0) for k, (c, h) in enumerate((((-2.2, y, 1.2), (1.15, .06, 2.4)), ((2.3, y, 1.2), (.75, .06, 2.4)), ((.25, y, -.2), (1.35, .06, .62)), ((.25, y, 2.9), (1.35, .06, .75))))]; frame_win(.25, y - .1, 1.28, 1.30, .86)
    nets("hel", lambda p: np.maximum(np.linalg.norm((p - np.array([-.62, .62, -.02])) / np.array([1.15, 1, .95]), axis=-1) - .27 - .006 * vn(p / .03), -p[..., 2] - .03), (-1.1, .2, -.05), (-.2, 1.1, .5), "helm", .015); rod("cu", (.62, .25, -.03), (.62, .25, .18), .075, "blue", .085, 20); sheet("cl", T3(.60, .78, .04) @ E(0, 0, 8), (.30, .22, .07), "uni", 4, .008); sheet("cm", T3(.60, .78, .15) @ E(0, 0, 4), (.27, .20, .06), "uni2", 7, .008)
    bx("st", T3(.05, -.66, -.02), (.16, .11, .018), "uni2")
    def b(f, i): u = ease((i - 6) / 10) if i > 6 else 0; clock(T3(-.03, .18, 0) @ E(0, 0, -4) @ Matrix.Scale(.86, 4), "1759", ("1800", u)); on = i >= 17; j = .012 * math.sin(i * 2.4) * (17 <= i < 25); phone(T3(.05 + j, -.58, .185) @ E(-16, 0, 5), "ph", on, 2.55); return dict(cam=((.30 - .1 * f, -3.0, .98), (.0, 0, .34), 47), a=dict(ph=V((.05, -.6, .19)), ck=V((0, .05, .3)), hz=V((0, 90000, .2))))
    return loop(30, b, ((.30, -3.0, .98), (.0, 0, .34), 47), sun=V((.70, -.62, .52)).normalized())
def user(nm, M, f, look=0, w=None, ph=0, res=.0098, sit=.56, yaw=0):
    """걸터앉아 두 손으로 폰을 보는 사람. 폰은 두 손 사이(반환 hl·hr)에 붙인다. yaw=폰을 카메라 쪽으로 돌려 화면이 보이게"""
    s = math.sin(6.2832 * f + ph); th = .010 * math.sin(6.2832 * f * 4 + ph); 
    q = person(nm, pose(pel=(0, 0, sit), hip=(6, 0, 0), chest=(6 + s, 0, 0), head=(4 + 1.5 * s, 0, look), fl=(.44, .14, .07), fr=(.41, -.15, .07), kl=(1, .18, 1), kr=(1, -.18, 1), hl=(.52, .125, sit + .30), hr=(.52, -.125, sit + .30 + th), el=(-.45, 1, -.5), er=(-.45, -1, -.5), gl=(.7, -.35, .6), gr=(.7, .35, .6), pl=(-.4, -.8, .3), pr=(-.4, .8, .3), grip=(.55, .62), tl=(0, 10), tr=(0, 12)), {**dict(hat="hair", boot="boot"), **(w or {})}, (), M=M, res=res); R_ = M.to_3x3().to_4x4(); c = (q["hl"] + q["hr"]) / 2 + R_ @ V((.05, 0, .10)); phone(Matrix.Translation(c) @ R_ @ E(0, 0, yaw - 90) @ E(-32, 0, 0), nm + "p", True, 2.3, not yaw); q["ph"] = c; return q
TEE = dict(top="khaki", bot="uni")
def s_use():
    """저녁 생활관: 침대에 걸터앉아 폰을 보는 병사들(24장 반복)"""
    shell((-1.55, 1.35)); [bed(x, 1.35, i, True) for i, x in enumerate((-2.75, -.95, .85, 2.6))]; locker(-3.75, .2, 0, 90); locker(-3.75, -.9, 1, 90)
    [nets(f"bt{s}", lambda p, s=s: np.minimum(rbox(p, T3(.95 + s * .09, -.75, .045), (.042, .13, .04), .03), rbox(p, T3(.95 + s * .09, -.67, .13), (.04, .055, .10), .03)), (.6, -1.0, -.02), (1.3, -.4, .3), "boot", .013) for s in (-1, 1)]
    def b(f, i): q = user("a", T3(-.92, .10, 0) @ E(0, 0, -14), f, -8, TEE, yaw=52); user("b", T3(.90, .22, 0) @ E(0, 0, -112), f, 6, dict(top="cream", bot="uni"), 2, .0115); s = math.sin(6.2832 * f); return dict(cam=((-.10 + .02 * s, -3.0, 1.34), (-.42, .25, 1.06), 34), a=dict(ph=q["ph"], head=q["head"], win=V((1.35, 2.6, 1.55)), hz=V((0, 90000, .5))))
    return loop(24, b, ((-.10, -3.0, 1.34), (-.42, .25, 1.06), 34), sun=V((.46, -.62, .56)).normalized(), amb=.20)
def s_cal():
    """탁상달력: 2019.4 장이 넘어가 2020.7이 나온다(40장: 14장부터 넘어감)"""
    for i in range(7): bx(f"tp{i}", T3(-2.4 + i * .8, .2, -.06), (.399, 1.4, .03), "wood", .008)
    bx("wl", T3(0, 1.9, 1.3), (4, .06, 1.7), "wall", 0); bx("wr", T3(0, 1.83, .75), (4, .03, .03), "khaki"); nets("hel", lambda p: np.maximum(np.linalg.norm((p - np.array([.95, .75, -.02])) / np.array([1.15, 1, .95]), axis=-1) - .30 - .006 * vn(p / .03), -p[..., 2] - .03), (.4, .3, -.05), (1.5, 1.3, .5), "helm", .016); [bx(f"bk{k}", T3(-.95, .7, .02 + k * .085) @ E(0, 0, (-6, 4, -2, 7)[k]), (.34, .25, .040), ("denim", "red", "teal", "mustard")[k]) for k in range(4)]
    phone(T3(.52, -.62, -.018) @ E(-90, 0, 0) @ E(0, 24, 0), "ph", False, 2.4); rod("pn", (-.62, -.55, -.015), (-.30, -.72, -.015), .014, "mustard", .012); Mb = T3(0, .10, 0) @ E(-14)
    bx("cb", Mb @ T3(0, .02, .42), (.52, .012, .44), "khaki"); bx("cb2", T3(0, .34, .40) @ E(16), (.52, .010, .44), "khaki"); bx("cf", T3(0, .2, -.02), (.54, .30, .012), "khaki")
    def page(M, big_, n, first, nm, red=None):
        bx(nm + "p", M @ T3(0, 0, -.40), (.49, .004, .40), "paper", .002); bx(nm + "h", M @ T3(0, -.006, -.10), (.49, .003, .085), "red", 0); txt(big_, M @ T3(0, -.012, -.105), .15, "cream", .003, nm + "t")
        for d_ in range(1, n + 1): k = d_ + first - 1; c, r = k % 7, k // 7; P = M @ T3(-.39 + c * .13, -.008, -.27 - r * .098); d_ == red and bx(f"{nm}r{d_}", P @ T3(0, .001, 0), (.052, .002, .042), "mustard", 0); txt(str(d_), P @ T3(0, -.003, 0), .070, "red" if c == 0 or d_ == red else "gun", .002, f"{nm}d{d_}")
    top = Mb @ T3(0, .0, .85)
    def b(f, i):
        u = ease((i - 14) / 13); page(top @ T3(0, -.002, 0), "2020. 7", 31, 3, "n", 1)
        if u < .97: page(top @ T3(0, -.012, 0) @ E(-168 * u, 0, 0), "2019. 4", 30, 1, "o")
        for k in range(15): p = [top @ V((-.45 + k * .064, .012 + .030 * math.cos(a), .004 + .030 * math.sin(a))) for a in np.linspace(0, 6.2832, 9)]; [rod(f"rg{k}{j}", x, y_, .005, "gun", verts=5) for j, (x, y_) in enumerate(zip(p, p[1:]))]
        return dict(cam=((.35 - .2 * f, -3.0, 1.0), (.0, .1, .42), 47), a=dict(d1=top @ V((-.39 + 3 * .13, -.01, -.27)), hz=V((0, 90000, .5))))
    return loop(40, b, ((.35, -3.0, 1.0), (.0, .1, .42), 47), sun=V((.62, -.70, .62)).normalized())
def s_back():
    """해 질 녘 일과를 마치고 막사로 돌아오는 병사 셋(24장)"""
    from assets_px_snow import barracks, lamp, gs
    ground(lambda x, y: gs(x, y) * .7, (-24, 24), (-6, 40), "soil", 320, 220); barracks(); lamp(2.7, 3.0); clear([o for o in bpy.data.objects if o.name.startswith(("wsn", "cans", "roofs", "ic", "lsn"))]); rn = random.Random(3); g = lambda x, y: float(gs(x, y)) * .7
    for k in range(3): tufts(f"tf{k}", [(X, Y, g(X, Y)) for X, Y in ((rn.uniform(-8, 8), rn.choice((rn.uniform(1.4, 5), rn.uniform(-3, -1.3)))) for _ in range(110))], (.13, .18, .24)[k], ("grass", "khaki", "uni2")[k], 9, k)
    for i, (x, y, h) in enumerate(((-6.4, 5.6, 4.6), (5.2, 6.0, 5.2), (-9.8, 7.5, 5.4), (9, 8, 6))): pine(x, y, .1, h, 400 + i)
    CYC, ST = 12, .32; STEP = 2 * ST * .482 / .6 / CYC; Wk = [(0, 0, 0, None, ("belt",)), (-1.25, .55, 4, dict(top="khaki"), ("belt",)), (-2.55, .05, 8, None, ("belt",))]
    def b(f, i):
        for j, (dx, y, ph, w, g_) in enumerate(Wk):
            fr = (i + ph) % CYC; x = i * STEP + dx - .4; k = lambda: walk(fr / CYC, ST, .11, 3, 0, .26, 0, False); cached((j, fr), T3(x, y, .01), lambda: person(f"p{j}", k(), {**dict(hat="cap", hatc="uni2"), **(w or {})}, g_, res=.0105 if j == 0 else .012))
        x = i * STEP; return dict(cam=((x + 1.7, -4.1, 1.25), (x - .95, .2, 1.10), 41), a=dict(lamp=V((2.08, 3.0, 3.36)), hz=V((x, 90000, 1.25))))
    return loop(30, b, ((1.7, -4.1, 1.25), (-.95, .2, 1.10), 41))
def s_hours():
    """24시간 문자판: 0~19장 평일 18~21시가 붉게 차오름 → 20~59장 휴일 08:30~21시"""
    dial_face(T3(0, 0, 1.45), True, "b"); [bx(f"pn{i}", T3(-2.6 + i * .40, .35, .6), (.192, .05, 3.2), "wood", .008) for i in range(14)]; bx("sf", T3(0, -.1, .10), (2.8, .5, .05), "wood"); phone(T3(-.95, -.25, .33) @ E(-12, 0, 8), "ph", True, 2.3); nets("hel", lambda p: np.maximum(np.linalg.norm((p - np.array([.85, -.08, .16])) / np.array([1.15, 1, .95]), axis=-1) - .24 - .006 * vn(p / .03), .15 - p[..., 2]), (.5, -.4, .1), (1.2, .3, .5), "helm", .014)
    def wedge(h0, h1, c):
        n = max(1, int((h1 - h0) * 6)); vs, fs = [], []
        for k in range(n + 1):
            a = 6.2832 * (h0 + (h1 - h0) * k / n) / 24
            for r in (.12, .54):
                for y in (-.050, -.005): vs.append((r * math.sin(a), y, 1.45 + r * math.cos(a)))
        for k in range(n): q = 4 * k; fs += [(q, q + 2, q + 6, q + 4), (q + 2, q + 3, q + 7, q + 6), (q + 1, q, q + 4, q + 5)]
        fs += [(0, 1, 3, 2), (4 * n, 4 * n + 2, 4 * n + 3, 4 * n + 1)]; mesh("wg", vs, fs, c)
    def b(f, i):
        wk = i < 20; h0, h1 = (18, 21) if wk else (8.5, 21); u = ease(i / 13) if wk else ease((i - 20) / 26); h = h0 + (h1 - h0) * max(.02, u); wedge(h0, h, "red" if wk else "mustard"); a = 15 * h; M = T3(0, -.07, 1.45) @ E(0, a, 0); bx("hd", M @ T3(0, 0, .24), (.030, .012, .34), "gun", .004); bx("hp", M @ T3(0, 0, .58) @ E(0, 45), (.05, .012, .05), "red", .004); rod("hc", (0, -.11, 1.45), (0, -.02, 1.45), .09, "steel", verts=18); return dict(cam=((.55 - .4 * f, -5.2, 1.72), (0, 0, 1.36), 46), a=dict(c=V((0, 0, 1.45)), hz=V((0, 90000, 1.75))))
    return loop(60, b, ((.55, -5.2, 1.72), (0, 0, 1.36), 46), sun=V((.75, -.75, .55)).normalized())
def s_rear():
    """폰 뒷면이 돌아 카메라가 보인다(30장)"""
    for i in range(7): bx(f"tp{i}", T3(-2.4 + i * .8, .4, -.98), (.399, 1.8, .03), "wood", .008)
    bx("wl", T3(0, 2.2, 1.0), (4, .06, 2.4), "wall", 0); bx("wr", T3(0, 2.13, .1), (4, .03, .03), "khaki"); nets("hel", lambda p: np.maximum(np.linalg.norm((p - np.array([.70, .95, -.94])) / np.array([1.15, 1, .95]), axis=-1) - .30 - .006 * vn(p / .03), -p[..., 2] - .95), (.2, .4, -.97), (1.3, 1.5, -.5), "helm", .016); bx("hl", T3(0, .16, -.91), (.34, .24, .04), "uni2")
    def b(f, i): a = 180 * ease((i - 1) / 15) + 2.0 * math.sin(i * .4); M = T3(0, .05, .0) @ E(-6, 0, a); phone(M, "ph", True, 11.0, True); return dict(a=dict(cam_=M @ V((.0225 * 11, .012 * 11, .062 * 11)), hz=V((0, 90000, .2))))
    return loop(30, b, ((.45, -3.9, .62), (0, 0, .36), 48), sun=V((.72, -.72, .55)).normalized())
def halflathe(name, prof, c, cf="sec", n=26):
    """옆모습 prof=[(z, r)…](축에서 시작해 축으로 끝나거나 닫힌 고리)를 뒤쪽(y>0) 반만 돌린 단면"""
    k = len(prof); vs, fs, mt = [], [], []; closed = prof[0][1] > 0 or prof[-1][1] > 0
    for i in range(n + 1): a = math.pi * i / n; vs += [(r * math.cos(a), r * math.sin(a), z) for z, r in prof]
    for i in range(n):
        for j in range(k if closed else k - 1): q = (j + 1) % k; fs.append((i * k + j, i * k + q, (i + 1) * k + q, (i + 1) * k + j)); mt.append(0)
    for i in (0, n): fs.append(tuple(i * k + j for j in range(k))); mt.append(1)
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = add(name, me, c, cf); me.polygons.foreach_set("material_index", mt); me.update(); return o
def lensprof(z, R_, a, b, m_=9):
    """a·b = 윗면·아랫면의 불룩한 정도(+ 볼록)"""
    up = [(z + .05 + a * (1 - (r / R_) ** 2), r) for r in np.linspace(0, R_, m_)]; dn = [(z - .05 - b * (1 - (r / R_) ** 2), r) for r in np.linspace(R_, 0, m_)]; return up + dn
def s_lens():
    """카메라 모듈 단면(60장): 빛이 렌즈를 지나 센서로 → 20장부터 보안 앱(붉은 막)이 센서 앞을 가린다"""
    halflathe("brl", [(1.45, .62), (1.45, .86), (-1.15, 1.02), (-1.15, .78)], "gun"); halflathe("cov", [(1.62, 0), (1.62, .98), (1.47, .98), (1.47, 0)], "glass", "ice"); halflathe("bez", [(1.70, .98), (1.70, 1.22), (1.30, 1.22), (1.30, .98)], "steel")
    for k, (z, r, a, b_) in enumerate(((1.05, .60, .16, .02), (.62, .60, -.03, .14), (.18, .66, .13, .08), (-.32, .72, .02, -.03))): halflathe(f"ln{k}", lensprof(z, r, a, b_), "glass", "ice"); halflathe(f"sp{k}", [(z + .02, r), (z + .02, r + .16), (z - .16, r + .16), (z - .16, r)], "web")
    halflathe("hs", [(-1.15, 1.02), (-1.15, 1.35), (-1.75, 1.35), (-1.75, 1.02)], "steel"); bx("pcb", T3(0, .55, -1.78), (1.42, .62, .06), "grass"); bx("pcf", T3(0, -.075, -1.78), (1.42, .006, .06), "sec", 0); bx("sen", T3(0, .42, -1.62), (.66, .44, .055), "blue"); [bx(f"px{i}{j}", T3(-.57 + i * .143, .06 + j * .143, -1.555), (.056, .056, .010), ("teal", "red", "grass", "blue")[(i + 2 * j) % 4], 0) for i in range(9) for j in range(5)]; [rod(f"wr{s}{i}", (s * (.68 + .0), .1 + i * .13, -1.60), (s * .92, .1 + i * .13, -1.70), .010, "winl", verts=5) for s in (-1, 1) for i in range(6)]
    for i in range(5): bx(f"ic{i}", T3(-1.15 + (i % 2) * 2.3, .25 + i * .15, -1.68), (.10, .05, .04), "gun")
    def b(f, i): u = ease((i - 20) / 12); bx("blk", T3(-2.35 + 2.35 * u, .40, -1.02) @ E(0, 0, 0), (.82, .42, .045), "red", .02); [bx(f"bs{k}", T3(-2.35 + 2.35 * u - .60 + k * .30, -.022, -1.02), (.07, .004, .045), "cream", 0) for k in range(5)]; return dict(cam=((.9 - .7 * f, -7.4, .9), (0, 0, -.08), 50), a=dict(top=V((0, 0, 1.7)), blk=V((0, 0, -.97)), sen=V((0, 0, -1.55)), edge=V((.6, 0, -1.55)), r1=V((.5, 0, 1.6)), blx=V((-2.35 + 2.35 * u + .82, 0, -1.02))))
    return loop(60, b, ((.9, -7.4, .9), (0, 0, -.08), 50), sun=V((.80, -.85, .62)).normalized())
def s_tri():
    """주말 낮: 마루에 걸터앉아 폰을 보는 훈련병 셋(24장 반복)"""
    shell((-1.2, 1.2), z=1.75); bx("mr", T3(0, 1.45, .25), (4.2, 1.1, .20), "wood", .02); [bx(f"mb{i}", T3(-4 + i * .5, .345, .25), (.012, .01, .19), "khaki", 0) for i in range(17)]
    for i in range(5): x = -2.5 + i * 1.25; sheet(f"bd{i}", T3(x, 2.15, .54), (.40, .24, .09), "blanket", i, .010); sheet(f"be{i}", T3(x, 2.15, .69), (.38, .22, .06), "cream", i + 5, .010); nets(f"bh{i}", lambda p, x=x: np.maximum(np.linalg.norm((p - np.array([x, 2.12, .74])) / np.array([1.15, 1, .95]), axis=-1) - .17, .73 - p[..., 2]), (x - .25, 1.9, .7), (x + .25, 2.35, .95), "helm", .018)
    TW = dict(top="uni", bot="uni", hat="hair", boot="boot")
    def b(f, i): qs = [user(f"t{k}", T3(x, .52, 0) @ E(0, 0, -90 + rz), f, lk, TW, k * 2.1, .0110, .50) for k, (x, rz, lk) in enumerate(((-.88, 14, 4), (0, 0, -5), (.88, -14, -3)))]; s = math.sin(6.2832 * f); return dict(cam=((.35 + .03 * s, -3.4, 1.36), (0, .4, 1.04), 30.5), a=dict(**{f"p{k}": q["ph"] for k, q in enumerate(qs)}, hz=V((0, 90000, .5))))
    return loop(24, b, ((.35, -3.4, 1.36), (0, .4, 1.04), 32), sun=V((.50, -.66, .58)).normalized(), amb=.22)
SHOTS = dict(desk=s_desk, use=s_use, cal=s_cal, back=s_back, hours=s_hours, rear=s_rear, lens=s_lens, tri=s_tri)
if __name__ == "__main__": main(SHOTS)
