"""MD95 소화기 3D: 복도 소화기(hall)·압력계 확대(gauge)·옮기기(carry)·안전핀 뽑기(pin)·바람 등지고 쏘기(aim)·부엌 식용유 불(pan)·물이 튀는 순간(boom). 생활관·부엌은 개략, 특정 제품 아님.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_exting.py <샷> out/px3_md95 [장 번호,…]"""
from assets_px_land import *
from assets_px_hotpack import _wrap, ball_
S.M.update(gr=(.10, .55, .12), teal2=(.24, .46, .44))                    # px_eset.EX와 같은 값
MAN = dict(top="uni", bot="uni2", hat="cap", hatc="uni2", hand="skin")
def turn(nm, M, prof, c, n=28):
    """Z축 돌림체 [(r, z)]"""
    vs = [M @ V((r * math.cos(6.2832 * k / n), r * math.sin(6.2832 * k / n), z)) for r, z in prof for k in range(n)]; fs = [(i * n + k, i * n + (k + 1) % n, i * n + n + (k + 1) % n, i * n + n + k) for i in range(len(prof) - 1) for k in range(n)]
    return mesh(nm, vs, fs, c, True)
def tube(nm, pts, r, c, k=5):
    P = [V(p) for p in pts]; Q = []
    for i in range(len(P) - 1):
        a, b, c_, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for j in range(k): t = j / k; Q.append(.5 * ((2 * b) + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d) * t * t + (3 * b - a - 3 * c_ + d) * t ** 3))
    Q.append(P[-1])
    for i, (a, b) in enumerate(zip(Q, Q[1:])): e = (b - a).normalized() * r * .4; rod(f"{nm}{i}", a - e, b + e, r, c, verts=10)
def gauge(M, r, ang=0.0, nm="ga"):
    """압력계: M의 +X를 본다. ang=바늘 각(0=가운데 위, 초록 칸 안. -=왼쪽 빨강)"""
    B_ = M @ E(0, 90, 0); turn(nm + "c", B_, [(r * .90, -r * .5), (r * 1.12, -r * .4), (r * 1.14, r * .22), (r * 1.02, r * .30), (r * 1.0, r * .16)], "steel", 40)
    P = lambda a, q, h=0: M @ V((r * (.13 + h), -q * r * math.sin(R(a)) * -1, q * r * math.cos(R(a))))
    def fan(n_, a0, a1, q0, q1, c, h): k = 22; vs = [P(a0 + (a1 - a0) * i / k, q, h) for i in range(k + 1) for q in (q0, q1)]; mesh(nm + n_, vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k)], c)
    fan("f", 0, 360, 0, 1.0, "cream", 0); fan("r1", -112, -36, .56, .90, "red", .02); fan("g", -34, 34, .56, .90, "gr", .02); fan("r2", 36, 112, .56, .90, "red", .02)
    for a in range(-112, 113, 28): fan(f"t{a}", a - 1.5, a + 1.5, .46, .93, "gun", .035)
    Mn = M @ T3(r * .22, 0, 0) @ E(-ang, 0, 0); mesh(nm + "n", [Mn @ V(v) for v in ((0, -r * .055, -r * .22), (0, r * .055, -r * .22), (0, r * .020, r * .80), (0, -r * .020, r * .80))], [(0, 1, 2, 3)], "gun"); turn(nm + "h", B_, [(r * .13, 0), (r * .13, r * .28), (0.0001, r * .32)], "steel", 16)
def ext(M, nm="ex", ang=0.0, pin=0.0, press=0.0, hose=None, det=True):
    """분말소화기(개략): 원점=바닥 가운데, +X=앞(압력계), 손잡이는 +Y로 뻗고 호스는 -Y에서 나온다. hose=노즐 끝 두 점(뒤, 앞; 세계 좌표). 반환 손잡이·핀·노즐 자리"""
    turn(nm + "b", M, [(0, .006), (.060, .004), (.074, .012), (.076, .03), (.076, .355), (.073, .385), (.062, .412), (.042, .430), (.024, .438), (.022, .452)], "red", 40); turn(nm + "bs", M, [(.0775, .0), (.0775, .028), (.076, .030)], "gun", 40); turn(nm + "rg", M, [(.0772, .345), (.0772, .352)], "cream", 40)
    k = 16; mesh(nm + "lb", [M @ V((.0772 * math.cos(a), .0772 * math.sin(a), z)) for a in np.linspace(-.95, .95, k + 1) for z in (.13, .29)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(k)], "cream", True)
    if det:
        for j in range(4): mesh(f"{nm}pi{j}", [M @ V((.0782 * math.cos(a), .0782 * math.sin(a), z)) for a in np.linspace(-.80 + j * .42, -.50 + j * .42, 5) for z in (.215, .270)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(4)], ("red", "mustard", "blue", "gr")[j])
        for j in range(4): mesh(f"{nm}li{j}", [M @ V((.0782 * math.cos(a), .0782 * math.sin(a), z)) for a in np.linspace(-.80, .72 - .25 * (j % 2), 9) for z in (.147 + j * .015, .153 + j * .015)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(8)], "gun")
    turn(nm + "v", M, [(.026, .450), (.026, .462), (.019, .466), (.019, .500), (.0001, .504)], "steel", 20); bx(nm + "vb", M @ T3(0, 0, .487), (.017, .024, .018), "steel", .004)
    a = 7 * press; bx(nm + "l1", M @ T3(0, .062, .497) @ E(2), (.0125, .062, .004), "gun", .003); bx(nm + "l2", M @ T3(0, .012, .520) @ E(17 - 12 * press) @ T3(0, .060, 0), (.0125, .066, .004), "red", .003); bx(nm + "lk", M @ T3(0, .010, .512), (.010, .014, .014), "gun", .003)
    gauge(M @ T3(.026, 0, .486), .021, ang, nm + "g")
    if pin < .99:
        Mp = M @ T3(.10 * pin, .030, .513 + .02 * pin); rod(nm + "pn", Mp @ V((-.022, 0, 0)), Mp @ V((.026, 0, 0)), .0030, "steel"); q = [Mp @ V((.028 + .017 * (1 - math.cos(t)), .017 * math.sin(t) * .5, -.017 * math.sin(t))) for t in np.linspace(0, 6.2832, 15)]; [rod(f"{nm}pr{i}", u, v, .0026, "expl", verts=6) for i, (u, v) in enumerate(zip(q, q[1:]))]
    if hose is None: H_ = [M @ V(p) for p in ((0, -.020, .484), (0, -.055, .480), (.02, -.098, .43), (.03, -.104, .33), (.03, -.098, .22))]; tip = (H_[-1], M @ V((.03, -.094, .12)))
    else: a_, b_ = V(hose[0]), V(hose[1]); o = M @ V((0, -.020, .484)); d_ = (a_ - b_).normalized(); H_ = [o, M @ V((0, -.075, .470)), (o + a_) / 2 + V((0, 0, -.10)) + d_ * .06, a_ + d_ * .05, a_]; tip = (a_, b_)
    tube(nm + "hs", H_, .0085, "gun"); u, v = tip; rod(nm + "n1", u, u.lerp(v, .35), .0115, "gun", .0115, 14); rod(nm + "n2", u.lerp(v, .3), v, .011, "gun", .020, 14)
    return dict(grip=M @ V((0, .070, .507)), pin=M @ V((.045 + .10 * pin, .030, .505)), gauge=M @ V((.030, 0, .486)), tip=V(v), mid=M @ V((.08, 0, .21)))
def corridor(x0=-3.0, x1=9.0, y=1.0, win=(-1.7, 2.6, 6.9), door=(.45, 4.75)):
    """생활관 복도 옆면: 마루 + 아래 칠한 벽 + 문 + 창 + 게시판 + 등"""
    for k in range(9): bx(f"fl{k}", T3((x0 + x1) / 2, y - .10 - k * .30, -.02), ((x1 - x0) / 2, .148, .02), "wood", .004)
    ed = sorted([x0] + [q for c in win for q in (c - .62, c + .62)] + [x1])
    for i in range(0, len(ed), 2): a, b = ed[i], ed[i + 1]; bx(f"wl{i}", T3((a + b) / 2, y + .1, 1.5), ((b - a) / 2, .10, 1.5), "wall", 0)
    for c in win:
        bx(f"wa{c}", T3(c, y + .1, .55), (.62, .10, .55), "wall", 0); bx(f"wb{c}", T3(c, y + .1, 2.75), (.62, .10, .30), "wall", 0)
        for dx in (-.62, 0, .62): bx(f"wf{c}{dx}", T3(c + dx, y + .03, 1.78), (.028, .05, .70), "cream", .004)
        for z in (1.10, 1.95, 2.46): bx(f"wg{c}{z}", T3(c, y + .03, z), (.65, .055, .028), "cream", .004)
        bx(f"ws{c}", T3(c, y - .05, 1.07), (.72, .10, .022), "cream", .004)
    bx("low", T3((x0 + x1) / 2, y - .006, .48), ((x1 - x0) / 2, .008, .48), "teal2", 0); bx("rail", T3((x0 + x1) / 2, y - .02, .97), ((x1 - x0) / 2, .018, .018), "cream", .003); bx("skirt", T3((x0 + x1) / 2, y - .02, .06), ((x1 - x0) / 2, .02, .06), "wood", .003)
    for c in door:
        bx(f"df{c}", T3(c, y - .01, 1.08), (.52, .04, 1.10), "cream", .005); bx(f"dd{c}", T3(c, y - .045, 1.03), (.45, .02, 1.02), "wood", .004); bx(f"dw{c}", T3(c, y - .065, 1.52), (.26, .008, .32), "winl", 0); rod(f"dk{c}", (c + .36, y - .065, 1.0), (c + .36, y - .12, 1.0), .022, "steel")
        for z in (.34, .78): bx(f"dp{c}{z}", T3(c, y - .068, z), (.32, .006, .16), "wood", .004)
    for i in range(6): bx(f"lt{i}", T3(x0 + 1.3 + i * 2.1, y - 1.1, 2.93), (.45, .09, .03), "winl", .004).visible_shadow = False
def bin_(M, nm="bn"):
    turn(nm, M, [(0, .01), (.13, .01), (.17, .36), (.18, .36), (.18, .38), (.16, .38), (.12, .05)], "steel", 24); rn = random.Random(3)
    for k in range(9): nets(f"{nm}p{k}", lambda p, c=np.array(tuple(M @ V((rn.uniform(-.10, .10), rn.uniform(-.10, .10), .37 + rn.uniform(0, .07))))): np.linalg.norm(p - c, axis=-1) - .055 * (.6 + .8 * vn(p / .03 + k)), M.translation + V((-.2, -.2, .28)), M.translation + V((.2, .2, .56)), "paper" if k % 3 else "burnt", .016)
def s_hall():
    """소화기가 놓인 복도(24장: 바늘 살짝 떨림)"""
    corridor(-3, 6, 1.0, (-1.25, 3.4), (1.05,)); bx("st", T3(0, .70, .05), (.17, .17, .05), "red", .008); bx("st2", T3(0, .70, .105), (.13, .13, .008), "gun", .003); bx("sg", T3(0, .985, 1.22), (.15, .008, .11), "red", .003); bx("sgi", T3(0, .975, 1.22), (.13, .004, .09), "cream", 0); turn("sgx", T3(0, .969, 1.18) @ E(90, 0, 0), [(.0001, .004), (.030, .004), (.030, 0)], "red", 18); bx("sgy", T3(0, .967, 1.25), (.012, .003, .03), "red", 0)
    for k in range(2): x = .62 + k * .30
    bx("bt", T3(-.60, .80, .13), (.13, .09, .13), "khaki", .01); rod("mp", (-.42, .93, .02), (-.30, .96, 1.35), .014, "khaki"); nets("mph", lambda p: rbox(p, T3(-.43, .91, .06), (.10, .05, .05), .03) - .03 * vn(p / np.array([.02, .05, .08])), (-.58, .80, -.01), (-.28, 1.0, .17), "cream", .010)
    def b(f, i): q = ext(T3(0, .70, .112) @ E(0, 0, -78), "ex", -46 + 5 * math.sin(6.2832 * f * 3)); return dict(a=dict(g=q["gauge"], hz=V((0, 90000, .72))))
    return dict(cam=((.10, -1.05, .74), (0, .70, .50), 40), n=24, anim=_wrap(b, 24), sun=(1, -1.1, .75))
def s_gauge():
    """압력계 확대: 바늘이 빨강에서 초록 칸으로(44장)"""
    corridor(-3, 6, 1.0, (-1.25, 3.4), (1.05,)); bx("st", T3(0, .70, .05), (.17, .17, .05), "red", .008)
    def b(f, i):
        u = ease((i - 6) / 14); a = -72 * (1 - u) + 4 * math.sin(i * .9) * math.exp(-max(0, i - 16) / 9) + 1.6 * math.sin(i * .7); M = T3(0, .70, .112) @ E(0, 0, -78); q = ext(M, "ex", a); c = q["gauge"]; s = i / 44
        return dict(cam=((c.x + .075 - .04 * s, c.y - .270 + .02 * s, c.z + .040), (c.x + .004, c.y, c.z - .022), 48), a=dict(g=c, gr=c + V((0, -.01, .015)), rd=c + V((-.015, -.01, .004)), hz=V((0, 90000, .64))))
    return dict(cam=((.07, .45, .64), (0, .67, .59), 48), n=44, anim=_wrap(b, 44), sun=(1, -1.1, .75))
def s_carry():
    """소화기를 들고 복도를 걸어 불난 휴지통 쪽으로(42장)"""
    corridor(-3.2, 9.5); bx("wtop", T3(3.15, 1.1, 3.4), (6.35, .10, .40), "wall", 0); [bx(f"fx{k}", T3(3.15, .9 - k * .30, -.02), (6.35, .148, .02), "wood", .004) for k in range(9, 15)]; bin_(T3(4.15, .25, 0)); bx("chr", T3(5.1, .55, .45), (.22, .22, .02), "wood", .005); [rod(f"cl{k}", (5.1 + .19 * (1 if k % 2 else -1), .55 + .19 * (1 if k > 1 else -1), 0), (5.1 + .19 * (1 if k % 2 else -1), .55 + .19 * (1 if k > 1 else -1), .45), .014, "steel") for k in range(4)]; bx("cb", T3(5.30, .55, .78), (.015, .22, .14), "wood", .005)
    def b(f, i):
        ph = i / 13 + .1; x = .2 + i / 13 * 1.24; k = walk(ph, .37, lean=7, arm=.26); k["hr"] = (.05, -.30, .80 + .012 * math.sin(ph * 12.56)); k["gr"] = (.15, 0, -1); k["er"] = (-1, -.2, -.1); k["grip"] = (.4, .85); q = person("s", k, MAN, ("belt",), M=T3(x, -.10, 0), res=.0105); g = q["hr"]; ext(T3(g.x, g.y - .07, g.z - .515) @ E(3 * math.sin(ph * 12.56), 5 * math.sin(ph * 6.28), 0) @ E(0, 0, 0), "ex", 0); u = i / 42
        cx = x + .30 - .05 * u; return dict(cam=((cx + .25, -4.95, 1.15), (cx, 0, 1.03), 44), a=dict(fire=V((4.15, .25, .42)), ex=V((g.x, g.y - .1, g.z - .3)), hz=V((0, 90000, 1.15))))
    return dict(cam=((.6, -4.95, 1.15), (.5, 0, 1.03), 44), n=42, anim=_wrap(b, 42), sun=(1, -1.2, .8))
def s_bin():
    """복도 끝 휴지통(불은 편에서)"""
    corridor(-3.2, 9.5); bin_(T3(4.15, .25, 0)); bx("bch", T3(3.35, .72, .42), (.42, .17, .025), "wood", .008); [bx(f"bcl{k}", T3(3.35 + .34 * (1 if k % 2 else -1), .72 + .10 * (1 if k > 1 else -1), .20), (.02, .02, .20), "steel", .003) for k in range(4)]; [nets(f"cr{k}", lambda p, c=np.array([3.72 + .22 * k, -.12 - .16 * (k % 2), .04]), k=k: np.linalg.norm(p - c, axis=-1) - .05 * (.6 + .8 * vn(p / .03 + k)), (3.6 + .22 * k, -.4, -.02), (3.84 + .22 * k, .05, .13), "paper", .010) for k in (0, 1, 4)]
    def b(f, i): s = math.sin(6.2832 * f); return dict(cam=((4.35 + .06 * s, -2.55, 1.05), (4.05, .2, .72), 43), a=dict(fire=V((4.15, .25, .42)), hz=V((0, 90000, 1.05))))
    return dict(cam=((4.35, -2.55, 1.05), (4.05, .2, .72), 43), n=24, anim=_wrap(b, 24), sun=(1, -1.2, .8))
def s_pin():
    """안전핀 뽑기: 왼손은 손잡이 아래, 오른손이 고리를 당긴다(40장)"""
    corridor(-3, 6, 1.6, (-1.25, 3.4), (1.05,))
    def b(f, i):
        u = ease((i - 12) / 12); M = T3(-.03, -.12, .66) @ E(0, 0, -122); pn = .97 * u + .02 * math.sin(i * 1.4) * (6 < i < 14); q = ext(M, "ex", 0, pn)
        return _pin_body(M, q, i, u)
    return dict(cam=((.42, -1.12, 1.36), (.0, 0, 1.06), 50), n=40, anim=_wrap(b, 40), sun=(1, -1.1, .75))
def _pin_body(M, q, i, u):
    gp, pn = q["grip"], q["pin"]; W_ = T3(-.02, .30, 0) @ E(0, 0, -90); inv = W_.inverted()                        # 사람 앞(+X)이 화면 쪽(-Y)
    hl = inv @ (gp + V((.080, .030, -.040))); hr = inv @ (pn + V((-.115, .020, .020)))
    k = pose(chest=(8, 0, 0), head=(20, 0, -6), hl=hl, hr=hr, el=(-.2, 1, -.8), er=(-.2, -1, -.6), gl=(inv.to_3x3() @ V((-1, -.15, .30))), gr=(inv.to_3x3() @ V((1, -.12, -.12))), pl=(inv.to_3x3() @ V((.1, -.5, -.8))), pr=(inv.to_3x3() @ V((-.1, .3, .9))), grip=(.75, .70)); person("s", k, MAN, ("belt",), M=W_, res=.0085)
    s = i / 40; return dict(cam=((.30 - .10 * s, -1.05, 1.50 - .02 * s), (-.05, 0, 1.17), 48), a=dict(pin=pn, grip=gp, hz=V((0, 90000, 1.5))))
def yard():
    ground(lambda X, Y: (fb(X * .5, Y * .5, 4) - .5) * .22 + (fb(X * 3, Y * 3, 7, 2) - .5) * .05, (-30, 30), (-6, 80), (lambda X, Y: np.where(fb(X * .7, Y * .7, 9) + .10 * np.clip(Y - 2.4, -1, 4) > .60, 1, 0), ["soil", "uni2"]), 300, 260); rn = random.Random(4)
    tufts("tf", [(x, y, 0) for x, y in ((rn.uniform(-6, 8), rn.choice((rn.uniform(1.6, 6), rn.uniform(-2.6, -1.5)))) for _ in range(210))], .22, "grass", 7, 3, (.9, 0)); [stone(rn.uniform(-3, 5), rn.uniform(-2.2, 3), 0, rn.uniform(.04, .10), 60 + k) for k in range(18)]
    bx("bw", T3(-1.5, 12.5, 1.9), (5.4, 2, 1.9), "brickw", .02); bx("br", T3(-1.5, 12.3, 3.95), (5.8, 2.5, .14), "asph", .02); bx("bb", T3(-1.5, 12.45, .3), (5.45, 2, .32), "wall", .02)
    for k in range(6): x = -6.0 + k * 1.75; bx(f"bg{k}", T3(x, 10.45, 2.2), (.46, .05, .62), "winl" if k in (1, 4) else "glass", 0); bx(f"bf{k}", T3(x, 10.48, 2.2), (.54, .04, .70), "cream", .01); bx(f"bm{k}", T3(x, 10.42, 2.2), (.025, .05, .62), "cream", 0)
    for i, (x, y, h) in enumerate(((5.6, 9, 5.5), (7.8, 12, 7), (4.8, 15, 7), (-8.8, 10, 6.5), (10.5, 11, 6.5))): pine(x, y, 0, h, 800 + i, "grass")
    rod("dr", (1.05, .1, 0), (1.05, .1, .56), .29, "rust", verts=26); [rod(f"dq{z}", (1.05, .1, z), (1.05, .1, z + .03), .30, "rust", verts=26) for z in (.17, .36, .53)]; rod("di", (1.05, .1, .555), (1.05, .1, .565), .265, "burnt", verts=26)
    for k in range(7): a = k * .9; rod(f"wd{k}", (1.05 + .10 * math.cos(a), .1 + .1 * math.sin(a), .45), (1.05 + .22 * math.cos(a), .1 + .2 * math.sin(a), .56 + .10 + .03 * (k % 3)), .025, "burnt" if k % 2 else "wood")
def s_aim():
    """바람을 등지고 노즐을 불 쪽으로(0~23 바람만) / 좌우로 쓸기(24~47)"""
    yard()
    def b(f, i):
        sw = 0 if i < 24 else math.sin(6.2832 * (i - 24) / 24); s2 = math.sin(6.2832 * i / 24); d = V((1, -.05 + .30 * sw, -.16)).normalized(); W_ = T3(-.60, 0, 0)
        hr = V((.44, -.12 + .12 * sw, 1.02)); k = pose(pel=(.02, .008 * s2, .90), hip=(6, 0, 4 + 6 * sw), chest=(9, 0, 6 * sw), head=(3, 0, -4), hl=(.20, .24, .86), hr=hr, el=(-.7, .8, -.2), er=(-.6, -1, -.3), gl=(1, 0, -.1), gr=tuple(d), pl=(0, .1, 1), pr=(0, -1, .1), grip=(.8, .8), fl=(.22, .13, .09), fr=(-.20, -.14, .09), tr=(10, 16)); q = person("s", k, MAN, ("belt",), M=W_, res=.0105, wind=2.2 * math.sin(6.2832 * f * 2))
        h = q["hr"]; g = q["hl"]; e = ext(T3(g.x + .02, g.y - .07, g.z - .505) @ E(0, 0, 0), "ex", 0, 1.0, 0 if i < 24 else 1, (h - d * .05, h + d * .16)); t = e["tip"]
        return dict(a=dict(tip=t, to=V((1.05, .1 + .45 * sw, .50)), fire=V((1.05, .1, .58)), hz=V((0, 90000, 1.25)), ex=e["mid"]))
    return dict(cam=((.80, -4.9, 1.30), (.25, 0, .98), 44), n=48, anim=_wrap(b, 48), sun=(1, -.8, .62))
def kitchen():
    bx("ct", T3(0, .15, -.04), (1.6, .42, .04), "steel", .008); bx("cf", T3(0, -.27, -.45), (1.6, .02, .38), "wood", .01); [bx(f"cd{k}", T3(-.96 + k * .64, -.295, -.45), (.29, .012, .33), "wood", .012) for k in range(4)]; [rod(f"ch{k}", (-.80 + k * .64, -.33, -.22), (-.80 + k * .64, -.33, -.34), .010, "steel") for k in range(4)]
    for a in range(-9, 10):
        for c in range(-1, 13): bx(f"tl{a}_{c}", T3(a * .17 + (.085 if c % 2 else 0), .60, .05 + c * .11), (.081, .02, .051), "teal2" if c in (3, 4) and (a + c) % 2 else "cream", .003)
    bx("gs", T3(0, .08, .035), (.36, .27, .035), "gun", .012); [bx(f"gt{k}", T3(0, .08, .078) @ E(0, 0, k * 60), (.155, .008, .008), "steel", .002) for k in range(3)]; rod("bu", (0, .08, .06), (0, .08, .082), .055, "steel", verts=20); [rod(f"kn{k}", (-.2 + k * .4, -.19, .035), (-.2 + k * .4, -.225, .035), .026, "steel") for k in range(2)]
    M = T3(0, .08, .088); turn("pan", M, [(0, .0), (.150, .0), (.185, .055), (.192, .058), (.190, .064), (.180, .060), (.145, .008), (.0001, .008)], "gun", 40); turn("oil", M, [(.0001, .030), (.166, .030)], "mustard", 36); rod("ph", (.17, .05, .135), (.44, -.05, .165), .015, "gun"); rod("ph2", (.26, .015, .145), (.46, -.058, .168), .020, "wood")
    turn("ob", T3(-.60, .28, 0), [(0, .0), (.058, .0), (.060, .02), (.060, .19), (.045, .235), (.020, .27), (.020, .30)], "mustard", 22); turn("obc", T3(-.60, .28, .295), [(.024, 0), (.024, .035), (.0001, .036)], "red", 16); turn("obl", T3(-.60, .28, 0), [(.0615, .07), (.0615, .16)], "cream", 22)
    turn("kt", T3(.66, .34, 0), [(0, 0), (.10, 0), (.115, .05), (.10, .14), (.05, .18), (.0001, .19)], "blue", 24); rod("ks", (.57, .34, .08), (.50, .34, .15), .018, "blue"); bx("brd", T3(-.44, .52, .17) @ E(-12), (.14, .012, .18), "wood", .01)
    for k in range(4): rod(f"ut{k}", (-.24 + k * .16, .56, .92), (-.24 + k * .16, .555, .68), .008, "steel"); turn(f"uh{k}", T3(-.24 + k * .16, .55, .64) @ E(90, 0, 0), [(.0001, .006), (.036, .006), (.036, -.006), (.0001, -.006)], "steel", 16)
    rod("ur", (-.40, .57, .92), (.42, .57, .92), .009, "steel")
def s_pan():
    kitchen()
    def b(f, i): s = math.sin(6.2832 * f); return dict(cam=((.28 + .03 * s, -1.28, .66), (.0, .08, .20), 42), a=dict(oil=V((0, .06, .13)), bot=V((-.60, .24, .16)), hz=V((0, 90000, .66))))
    return dict(cam=((.28, -1.28, .66), (0, .08, .20), 42), n=24, anim=_wrap(b, 24), sun=(1, -.9, .85))
def s_boom():
    """컵에서 쏟아진 물이 기름에 닿자 튀어 오른다(44장, 12장째 닿음)"""
    kitchen(); rn = random.Random(5); dp = [(rn.uniform(0, 6.28), rn.uniform(.25, 1.1), rn.uniform(1.2, 2.7), rn.uniform(.008, .020), rn.randrange(0, 22)) for _ in range(120)]
    def b(f, i):
        a_ = min(1, i / 7); M = T3(.21, .05, .60) @ E(0, -12 - 98 * ease(a_), 0); turn("gl", M, [(.0001, .004), (.040, .004), (.047, .125), (.044, .125), (.037, .01)], "glass", 24)
        if i > 5: z0 = .60 - max(0, i - 22) * .06; z1 = max(.13, .60 - (i - 5) * .085); z0 > z1 and nets("ws", lambda p: np.hypot(p[..., 0] - .055 - .10 * np.clip((p[..., 2] - .30) / .3, 0, 1) ** 2, p[..., 1] - .055) - .017 * (.7 + .6 * vn(np.stack([p[..., 2] / .05 + i * .9, 0 * p[..., 0], 0 * p[..., 0]], -1))) + 1.0 * np.clip(p[..., 2] - z0, 0, 1) + 1.0 * np.clip(z1 - p[..., 2], 0, 1), (-.0, -.01, .11), (.22, .12, .64), "water", .0065)
        if i >= 12:
            for k, (a, v, w, r, t0) in enumerate(dp):
                t = (i - 12 - t0) / 24
                if t > 0: z = .12 + w * t - 2.6 * t * t; z > .0 and ball_(f"d{k}", (.02 + v * t * math.cos(a), .07 + v * t * math.sin(a) * .6, z), r * (1.25 if k % 3 == 0 else 1), "mustard" if k % 3 else "water")
        s = i / 44; return dict(cam=((.26 - .05 * s, -1.36 + .02 * s, .66), (.0, .08, .27), 42), a=dict(oil=V((0, .06, .13)), wat=V((.10, .05, .45)), hz=V((0, 90000, .66))))
    return dict(cam=((.26, -1.36, .66), (0, .08, .27), 42), n=44, anim=_wrap(b, 44), sun=(1, -.9, .85))
SHOTS = dict(hall=s_hall, gauge=s_gauge, carry=s_carry, bin=s_bin, pin=s_pin, aim=s_aim, pan=s_pan, boom=s_boom)
if __name__ == "__main__": main(SHOTS)
