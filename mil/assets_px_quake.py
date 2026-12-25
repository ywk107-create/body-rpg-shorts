"""MD85 지진 대피 3D: 흔들리는 교실(cls 0~79장: 등·책이 흔들리고 물건이 떨어짐, calm 24장 반복: 멈춘 교실)·책상 밑에서 머리 감싸기(under 60장, 뒤로 갈수록 잦아듦)·가스 잠그기(gas)·전깃불 끄기(light)·문 열기(door)·계단 내려가기(stair)·운동장으로 걷기(field).
사람은 캐릭터형, 다치거나 겁에 질린 묘사 없음. 교실·부엌·건물은 개략(특정 장소 아님).
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_quake.py <샷> out/px3_md85 [장 번호,…]"""
from assets_px_room import *
import assets_px_exting as XT, assets_px_dsd as DS
KID = [dict(top="mustard", bot="denim", boot="red", hat="hair", cargo=False, cuff=.95, size=.72), dict(top="teal", bot="khaki", boot="boot", hat="hair", hair="wood", cargo=False, cuff=.95, size=.70), dict(top="red", bot="denim", boot="teal", hat="hair", cargo=False, cuff=.95, size=.74), dict(top="blue", bot="khaki", boot="boot", hat="hair", hair="wood", cargo=False, cuff=.95, size=.71)]
MOM = dict(top="teal", bot="denim", boot="boot", hat="hair", hair="wood", cargo=False, cuff=.95); DAD = dict(top="mustard", bot="denim", boot="wood", hat="hair", cargo=False, cuff=.95)
FACE_ = E(0, 0, -90)                                                             # 카메라(-Y) 쪽을 본다
def desk(k, x, y, rz=0, h=.74, w=.36, d=.25):
    M = T3(x, y, 0) @ E(0, 0, rz); bx(f"dt{k}", M @ T3(0, 0, h), (w, d, .022), "wood", .008); bx(f"dtr{k}", M @ T3(0, 0, h - .09), (w - .03, d - .03, .05), "steel", .005); bx(f"dte{k}", M @ T3(0, -d - .002, h), (w, .006, .024), "mustard", .002)
    for a in (-1, 1):
        for b_ in (-1, 1): rod(f"dl{k}{a}{b_}", M @ V((a * (w - .04), b_ * (d - .04), 0)), M @ V((a * (w - .04), b_ * (d - .04), h - .03)), .017, "steel", verts=8); rod(f"df{k}{a}{b_}", M @ V((a * (w - .04), b_ * (d - .04), 0)), M @ V((a * (w - .04), b_ * (d - .04), .035)), .024, "gun", verts=8)
        rod(f"dc{k}{a}", M @ V((a * (w - .04), -d + .04, .16)), M @ V((a * (w - .04), d - .04, .16)), .012, "steel", verts=6)
    return M
def chair(k, x, y, rz=0):
    M = T3(x, y, 0) @ E(0, 0, rz); bx(f"hs{k}", M @ T3(0, 0, .42), (.19, .18, .015), "wood", .01); bx(f"hb{k}", M @ T3(0, .19, .70), (.19, .012, .09), "wood", .01); [rod(f"hl{k}{a}{b_}", M @ V((a * .16, b_ * .16, 0)), M @ V((a * .16, b_ * .16 + (.03 if b_ > 0 else 0), .42 if b_ < 0 else .76)), .013, "steel", verts=6) for a in (-1, 1) for b_ in (-1, 1)]
def book(n, M, c, s=1.0): bx(n, M, (.030 * s, .085 * s, .12 * s), c, .003); bx(n + "p", M @ T3(0, -.004 * s, 0), (.024 * s, .084 * s, .114 * s), "paper", 0)
BC = ("red", "blue", "mustard", "teal", "cream", "rust", "denim", "uni")
def classroom():
    """창 두 개 + 칠판 + 책장 + 게시판"""
    shell((-2.55, 2.55), y=2.6, x0=-4.2, x1=4.2, zh=3.3, z=1.72, w=.95, h=.78); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name[:2] in ("lw", "lc", "lb") and "." in o.name and o.name[2] in "-1"]
    bx("bbf", T3(0, 2.55, 1.78), (1.36, .035, .66), "wood", .01); bx("bb", T3(0, 2.52, 1.78), (1.28, .02, .58), "teal2", 0); bx("bbt", T3(0, 2.47, 1.10), (1.3, .07, .02), "wood", .005); [bx(f"bch{k}", T3(-.6 + k * .22, 2.45, 1.13), (.05, .012, .012), ("snow", "mustard", "red")[k % 3], .003) for k in range(4)]
    for a, b_, c_ in ((-.95, 2.05, .5), (-.95, 1.9, .34), (.5, 2.08, .42), (.5, 1.92, .55), (.5, 1.76, .3)): bx(f"bl{a}{b_}", T3(a + c_ / 2, 2.497, b_), (c_ / 2, .003, .012), "snow", 0)
    for z in (.02, .46, .90): bx(f"sh{z}", T3(-2.55, 2.36, z), (.86, .18, .018), "wood", .004)
    for x in (-3.41, -2.55, -1.69): bx(f"sv{x}", T3(x, 2.36, .46), (.018, .18, .46), "wood", .004)
    bx("sbk", T3(-2.55, 2.53, .46), (.86, .01, .46), "khaki", 0); rn = random.Random(5)
    for r, z in enumerate((.04, .48)):
        x = -3.36
        while x < -1.78:
            w = rn.uniform(.018, .034); h = rn.uniform(.12, .175)
            if abs(x + 2.55) > .05: bx(f"sb{r}{x:.2f}", T3(x + w, 2.34, z + h) @ E(0, rn.choice((0, 0, 0, 5)), 0), (w * .92, .11, h), rn.choice(BC), .003)
            x += 2 * w + .002
    bx("cab", T3(2.75, 2.34, .42), (.72, .20, .42), "cream", .012); [bx(f"cabd{k}", T3(2.40 + k * .70, 2.13, .42), (.33, .012, .37), "khaki", .01) for k in (0, 1)]; [rod(f"cabk{k}", (2.64 + k * .22, 2.11, .5), (2.64 + k * .22, 2.08, .5), .018, "steel") for k in (0, 1)]
def lamps(a, c="helm"):
    """줄에 매달린 전등 둘(a = 흔들린 각도)"""
    for j, x in enumerate((-.98, .98)):
        M = T3(x, 1.0, 3.3) @ E(a * .4, a * (1 if j else .86), 0); rod(f"lw{j}", M @ V((0, 0, 0)), M @ V((0, 0, -.62)), .010, "gun"); rod(f"lc{j}", M @ V((0, 0, -.82)), M @ V((0, 0, -.62)), .25, "teal", .07, 22); rod(f"lb{j}", M @ V((0, 0, -.86)), M @ V((0, 0, -.76)), .08, "winl", verts=14)
def plant(M):
    rod("ptp", M @ V((0, 0, 0)), M @ V((0, 0, .20)), .09, "rust", .12, 18)
    for k in range(9): a = k * 2.4; q = M @ V((.17 * math.cos(a), .17 * math.sin(a), .42 + .05 * (k % 3))); rod(f"ptl{k}", M @ V((0, 0, .18)), q, .012, "grass", .035, 6)
def fallbook(k, i, i0, x, y, sx, z0, c):
    """책상 위에서 밀리다가 안쪽으로 떨어져 바닥에 눕는 책"""
    p = ease((i - i0 + 14) / 14); u = max(0, (i - i0) / 12); z = max(.030, z0 - 4.9 * u * u); g = min(1, u / .39); wob = 6 * math.sin(i * 1.7) * p * (u <= 0)
    M = T3(x + sx * (.10 * p + .22 * g), y - .16 * g, z) @ E(0, sx * (150 * g if g < 1 else 180), 12 * k + wob + 30 * g); bx(f"fb{k}", M, (.125, .095, .026), c, .004); bx(f"fbp{k}", M @ T3(.004, 0, 0), (.122, .090, .020), "paper", 0); bx(f"fbc{k}", M @ T3(0, -.092, 0), (.125, .004, .026), c, 0)
FB_ = ((-.80, .12, 1, .795, "red", 20), (1.00, .10, -1, .795, "mustard", 36), (-.82, .14, 1, .848, "blue", 54))
SHK = lambda i: math.sin(i * 2.1) + .6 * math.sin(i * 3.7 + 1)
def kids_class(i, q):
    s = SHK(i) * q; s2 = math.sin(i * 6.2832 / 24)
    P = pose(pel=(0, .012 * s, .91), hip=(2, 2.2 * s, 0), chest=(4, -2 * s, 6), head=(0, 0, 18 * math.sin(i * .16) if q else 3 * s2), hl=(.30, .30 + .02 * s, 1.02) if q else (.05, .27, .84), hr=(.30, -.30 + .02 * s, 1.04) if q else (.05, -.27, .84), el=(-.4, 1, -.2), er=(-.4, -1, -.2), gl=(.6, .3, -.2) if q else (0, 0, -1), gr=(.6, -.3, -.2) if q else (0, 0, -1), fl=(.03, .16, .09), fr=(-.02, -.16, .09))
    return P
def s_cls(q=1.0, n=80):
    classroom(); chair("a", -.95, .62, 8); chair("b", 1.15, .66, -6); desk("a", -.95, .22, 2); desk("b", 1.15, .22, -2); bx("nb", T3(1.28, .26, .768) @ E(0, 0, 12), (.11, .08, .006), "paper", 0); [rod(f"pc{k}", (1.28 + k * .02, .16, .775), (1.36 + k * .02, .26, .775), .007, c, verts=6) for k, c in enumerate(("red", "mustard"))]
    def b(f, i):
        g = SHK(i) * q; lamps(17 * q * math.sin(i * .62) if q else 1.2 * math.sin(6.2832 * f)); plant(T3(2.95, 2.30, .84) @ E(0, 3.5 * g, 0)); person("k0", kids_class(i, q), KID[0], (), M=T3(.10, -.42, 0) @ FACE_ @ E(0, 0, -8), res=.0105)
        for k, (x, y, sx, z0, c, i0) in enumerate(FB_): fallbook(k, i if q else 0, i0 if q else 99, x, y, sx, z0, c)
        return dict(a=dict(head=V((.10, -.45, 1.1)), dk=V((-.95, -.03, .5)), hz=V((0, 90000, 1.25))))
    return loop(n, b, ((.12, -4.15, 1.42), (.02, .5, 1.36), 33), sun=(.75, -.62, .70), amb=.26)
def s_calm(): return s_cls(0.0, 24)
def s_under():
    """책상 밑: 한 아이는 방석, 한 아이는 책으로 머리를 감싼다"""
    classroom(); desk("a", -.50, 0, 0, .98, .46, .34); desk("b", .50, .04, 0, .98, .46, .34); chair("a", -1.25, .72, 30); chair("b", 1.3, .8, -24); [book(f"fl{k}", T3(x, y, .032) @ E(90, 0, r) @ E(0, 90, 0), c) for k, (x, y, r, c) in enumerate(((-.95, -.75, 20, "red"), (.05, -.72, 65, "mustard"), (.98, -.66, -30, "blue")))]
    def b(f, i):
        q = ease(1 - (i - 30) / 16) if i > 30 else 1.0; g = SHK(i) * q; lamps(17 * q * math.sin(i * .62) + 2 * (1 - q) * math.sin(i * .30)); u = ease(i / 7)
        for j, (x, y) in enumerate(((-.50, -.02), (.50, .02))):
            Mk = T3(x + .008 * g * (1 if j else -1), y - .34 * (1 - u), 0) @ FACE_ @ E(0, 0, (7, -8)[j]); lk = 0 if i < 46 else (12, -12)[j] * ease((i - 46) / 8)
            k = person(f"u{j}", pose(pel=(0, 0, .16), hip=(14, 0, 0), chest=(16, 1.5 * g, 0), head=(8 - 6 * (1 - q), 0, lk), hl=(.20, .26, .93), hr=(.20, -.26, .93), el=(.2, 1, -.1), er=(.2, -1, -.1), gl=(-.1, -.6, .8), gr=(-.1, .6, .8), fl=(.34, .15, .06), fr=(.34, -.15, .06), kl=(.6, .5, 1), kr=(.6, -.5, 1), grip=.6), dict(KID[j + 1], anchor="pel", size=.60), (), M=Mk, res=.0100)
            h = (k["hl"] + k["hr"]) / 2; C = Matrix.Translation(V((x, h.y + .05, .775 - .03 * (1 - q)))) @ E(9, 0, (3, -4)[j] + 1.5 * g)
            if j == 0: sheet("cus", C, (.235, .19, .038), "mustard", 3, .006)
            else: bx("bkc", C @ E(0, 0, 0), (.20, .145, .012), "blue", .005); bx("bkp", C @ T3(0, 0, -.018), (.19, .138, .010), "paper", .002)
        return dict(a=dict(h0=V((-.50, -.2, .78)), h1=V((.50, -.2, .78)), hz=V((0, 90000, .62))))
    return loop(60, b, ((.04, -3.3, .72), (.01, 0, .66), 43), sun=(.75, -.62, .62), amb=.28)
def s_gas():
    """가스 중간 밸브를 잠그는 장갑손"""
    XT.kitchen(); rod("gp0", (.48, .555, .10), (.48, .555, .74), .022, "mustard", verts=14); rod("gp1", (.48, .555, .06), (.48, .30, .06), .018, "mustard", verts=12); rod("gp2", (.48, .30, .06), (.32, .18, .05), .018, "mustard", verts=12); rod("gvb", (.48, .515, .42), (.48, .595, .42), .050, "steel", verts=20); rod("gvh", (.48, .545, .355), (.48, .545, .485), .034, "steel", verts=16)
    def b(f, i):
        a = 90 * ease((i - 9) / 11); M = T3(.48, .50, .42) @ E(0, a, 0); rod("gk0", M @ V((0, .03, 0)), M @ V((0, -.03, 0)), .030, "red", verts=16); bx("gk1", M @ T3(0, -.022, .058), (.017, .012, .088), "red", .006)
        T = M @ V((.02, -.05, .105)); e = 1 - ease(i / 8); H_ = T + V((.16, -.10, -.10)) * e; M0 = T3(.96, .20, -.52) @ E(0, 0, 180)
        person("g", reachp(M0, MOM, H_, dict(gr=(1, 0, .3), er=(0, -.3, -1))), dict(MOM, reach=1, size=1.05), (), M=M0, res=.0105)
        return dict(a=dict(v=V((.48, .47, .42)), hz=V((0, 90000, .5))))
    return loop(26, b, ((.04, -1.55, .62), (.27, .4, .36), 40), sun=(-.55, -.85, .75), amb=.26)
def reachp(M0, w, hr, extra=None):
    I = M0.inverted(); return pose(**{**dict(pel=(0, 0, .92), hip=(2, 0, 0), chest=(6, 0, 8), head=(-4, 0, 0), hl=(.05, .27, .84), hr=tuple(I @ V(hr)), er=(-.2, -1, -.6), gr=(1, 0, .1), fl=(0, .13, .09), fr=(0, -.13, .09)), **(extra or {})})
def s_light():
    """벽 스위치를 눌러 불을 끈다(16장째부터 꺼진 등)"""
    shell((-1.2,), y=1.2, x0=-3.2, x1=3.2, zh=3.1, z=1.7, w=.72, h=.62); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name in ("lw-1.6", "lc-1.6", "lb-1.6", "lw1.4", "lc1.4", "lb1.4")]
    bx("sof", T3(-1.3, .72, .30), (.85, .36, .16), "teal", .07); bx("sofb", T3(-1.3, 1.02, .62), (.85, .12, .34), "teal", .07); [bx(f"sofa{s}", T3(-1.3 + s * .88, .72, .42), (.12, .38, .26), "teal", .06) for s in (-1, 1)]; [bx(f"sofp{s}", T3(-1.3 + s * .45, .80, .56) @ E(-18, 0, s * 9), (.20, .06, .18), "mustard" if s > 0 else "cream", .05) for s in (-1, 1)]
    bx("pic", T3(1.55, 1.17, 1.95), (.34, .02, .24), "wood", .01); bx("pic2", T3(1.55, 1.145, 1.95), (.29, .006, .19), "blue", 0); rod("pic3", (1.64, 1.136, 2.02), (1.64, 1.142, 2.02), .05, "winl", verts=16); mesh("pic4", [(1.27, 1.136, 1.77), (1.83, 1.136, 1.77), (1.66, 1.136, 1.96), (1.52, 1.136, 1.86), (1.41, 1.136, 1.98)], [(0, 1, 2, 3, 4)], "grass"); bx("swp", T3(.52, 1.185, 1.0), (.085, .016, .125), "snow", .01); plant(T3(2.35, .85, .0) @ Matrix.Scale(1.7, 4))
    def b(f, i):
        on = i < 15; bx("swk", T3(.52, 1.165, 1.0) @ E(9 if on else -9, 0, 0), (.052, .010, .085), "cream", .005); rod("lw", (-.35, .35, 3.1), (-.35, .35, 2.72), .010, "gun"); rod("lc", (-.35, .35, 2.52), (-.35, .35, 2.72), .27, "cream", .08, 24); rod("lb", (-.35, .35, 2.47), (-.35, .35, 2.56), .10, "winl" if on else "steel", verts=16)
        u = ease((i - 3) / 9) - .5 * ease((i - 18) / 8); M0 = T3(.98, .74, 0) @ E(0, 0, 100); T_ = V((.55, 1.12, 1.0)) * u + V((.62, .62, .72)) * (1 - u); person("d", reachp(M0, DAD, (0, 0, 0), dict(hl=tuple(M0.inverted() @ T_), hr=tuple(M0.inverted() @ V((1.25, .72, .52))), el=(-.2, 1, -.6), gl=(1, 0, .2), gr=(0, 0, -1), head=(-2, 0, 12))), dict(DAD, reach=1), (), M=M0, res=.0105)
        return dict(a=dict(sw=V((.52, 1.15, 1.0)), lamp=V((-.35, .35, 2.5)), hz=V((0, 90000, 1.3))))
    return loop(28, b, ((-.35, -3.25, 1.45), (.10, .9, 1.42), 33), sun=(.62, -.72, .70), amb=.26)
def s_door():
    """현관문을 활짝 열어 나갈 길을 만든다(밖은 밝은 마당)"""
    for x, w in ((-1.95, 1.33), (1.95, 1.33)): bx(f"dw{x}", T3(x, 1.0, 2.3), (w, .10, 2.3), "cream", 0); bx(f"dlow{x}", T3(x, .89, .45), (w, .012, .45), "teal2", 0); bx(f"drl{x}", T3(x, .875, .92), (w, .02, .022), "wood", .004); bx(f"dsk{x}", T3(x, .875, .06), (w, .02, .06), "wood", .004)
    bx("dwu", T3(0, 1.0, 3.45), (.62, .10, 1.15), "cream", 0); [bx(f"dfr{s}", T3(s * .65, .95, 1.15), (.05, .17, 1.17), "wood", .008) for s in (-1, 1)]; bx("dfu", T3(0, .95, 2.32), (.70, .17, .05), "wood", .008); rn = random.Random(2)
    for i in range(-9, 10): bx(f"dfl{i}", T3(i * .30, -1.4, -.02), (.146, 2.3, .02), "wood", .004)
    bx("mat", T3(0, .10, .012), (.52, .30, .012), "uni", .01); [sheet(f"sho{k}", T3(-1.35 + k * .17, .55, .055), (.055, .13, .05), ("red", "red", "blue", "blue")[k], k, .004) for k in range(4)]; bx("shc", T3(1.45, .66, .48), (.42, .20, .48), "wood", .012); [bx(f"shd{k}", T3(1.24 + k * .42, .45, .48), (.195, .012, .43), "khaki", .01) for k in (0, 1)]; plant(T3(1.45, .66, .96)); bx("umb", T3(-1.05, .74, .22), (.12, .12, .22), "steel", .02); [rod(f"umr{k}", (-1.09 + k * .08, .74, .2), (-1.12 + k * .12, .76, .86), .026, c, .012) for k, c in enumerate(("blue", "red"))]
    ground(lambda X, Y: X * 0 - .05, (-14, 14), (1.1, 40), "grass", 60, 60); bx("path", T3(0, 7, -.035), (.95, 6, .02), "cream", 0); [LD_pine(x, y, h, k) for k, (x, y, h) in enumerate(((-1.5, 9, 4.0), (1.35, 10.5, 4.6), (-5, 14, 6), (5.6, 15, 6.4)))]; [bx(f"fen{k}", T3(-6 + k * .6, 12.5, .5), (.22, .04, .55), "snow", .01) for k in range(21) if abs(-6 + k * .6) > 1.2]
    def b(f, i):
        a = 104 * ease((i - 6) / 16); M = T3(-.60, .98, 0) @ E(0, 0, a); bx("dd", M @ T3(.60, 0, 1.14), (.595, .026, 1.13), "teal", .008); [bx(f"ddp{z}", M @ T3(.60, s * .030, z), (.42, .006, .38), "teal2", .008) for z in (.62, 1.62) for s in (-1, 1)]; rod("ddk", M @ V((1.08, -.09, 1.06)), M @ V((1.08, .09, 1.06)), .022, "mustard"); rod("ddl", M @ V((1.08, -.085, 1.06)), M @ V((.95, -.085, 1.06)), .016, "mustard")
        T = M @ V((1.02, -.10, 1.08)); u = 1 - .75 * ease((i - 15) / 7); st = ease((i - 6) / 14); M0 = T3(.42, .28 + .20 * st, 0) @ E(0, 0, 96 + 12 * st); R0 = M0 @ V((.42, .02, 1.12)); person("m", reachp(M0, MOM, T * u + R0 * (1 - u), dict(head=(-2, 0, 0), fl=(.10 * st, .13, .09))), dict(MOM, reach=1, size=.94), (), M=M0, res=.0105)
        return dict(a=dict(out=V((0, 3, 1.1)), hz=V((0, 90000, 1.4))))
    return loop(34, b, ((-.10, -3.7, 1.52), (.02, 1.0, 1.24), 34), sun=(.70, -.60, .72), amb=.26)
def LD_pine(x, y, h, k): pine(x, y, 0, h, 700 + k)
def s_stair():
    """비상계단을 걸어 내려가는 가족(48장, 계단 두 칸 = 한 걸음 주기). 옆에는 멈춘 승강기"""
    N_, RUN, RISE = 8, .30, .165; P0 = V((-2.35, .55, 0)); W_ = .72
    for j in range(N_ + 1): x = -1.5 + j * RUN; z = (N_ - j) * RISE; bx(f"st{j}", T3(x, .3, (z - 3) / 2), (RUN / 2, W_, (z + 3) / 2), "wall", .006); bx(f"sn{j}", T3(x + RUN / 2 - .025, .3, z + .003), (.022, W_ - .01, .006), "mustard", 0)
    top = N_ * RISE; bx("lnd", T3(-2.95, .3, (top - 3) / 2), (1.30, W_, (top + 3) / 2), "wall", .006); bx("flr", T3(3.05, .3, -1.5), (2.0, 1.1, 1.5), "wall", 0)
    bx("bk", T3(0, 1.12, 2.4), (6, .10, 3.4), "cream", 0)
    for q, (a, b_) in enumerate((((-1.5, top), (.9, 0)),)):
        for k in range(13): x = a[0] + (b_[0] - a[0]) * k / 12; z = a[1] + (b_[1] - a[1]) * k / 12; rod(f"rb{k}", (x, -.36, z), (x, -.36, z + .82), .014, "steel", verts=6)
        rod("rh", (a[0], -.36, a[1] + .84), (b_[0], -.36, .84), .030, "wood"); rod("rh2", (a[0] - 1.6, -.36, a[1] + .84), (a[0], -.36, a[1] + .84), .030, "wood"); [rod(f"rc{k}", (a[0] - 1.5 + k * .3, -.36, a[1]), (a[0] - 1.5 + k * .3, -.36, a[1] + .82), .014, "steel", verts=6) for k in range(5)]
        mesh("strp", [(a[0], 1.01, a[1] + .95), (b_[0], 1.01, .95), (b_[0], 1.01, 1.03), (a[0], 1.01, a[1] + 1.03)], [(0, 1, 2, 3)], "teal2")
    bx("elf", T3(2.05, .985, 1.10), (.66, .05, 1.14), "steel", .01); [bx(f"eld{s}", T3(2.05 + s * .275, .93, 1.05), (.268, .02, 1.04), "asph", .006) for s in (-1, 1)]; bx("elp", T3(1.22, .99, 1.15), (.06, .02, .12), "steel", .005); [rod(f"elb{k}", (1.22, .97, 1.10 + k * .09), (1.22, .955, 1.10 + k * .09), .020, "winl", verts=12) for k in (0, 1)]; bx("win", T3(.95, 1.03, 3.0), (.62, .04, .55), "glass", 0); [bx(f"wnf{k}", T3(.95 + dx, 1.0, 3.0 + dz), (hx, .05, hz_), "wood", .004) for k, (dx, dz, hx, hz_) in enumerate(((0, .56, .67, .04), (0, -.56, .67, .04), (-.63, 0, .04, .58), (.63, 0, .04, .58), (0, 0, .02, .55)))]
    sl = -RISE / RUN
    def b(f, i):
        for j, (o, w, ph) in enumerate(((0, DAD, 0), (-.85, dict(KID[0], size=.74), .45), (-1.7, MOM, .2))):
            x = -.05 + o + 2 * RUN * (i / 24); ph_ = (i / 24 + ph) % 1; z = (N_ * RISE + sl * (x + 1.5 - .15)) if x > -1.5 else top; z = max(0, min(top, z)); kk = walk(ph_, .15, .08, 0, sl * .55 if -1.4 < x < .8 else 0, .14); person(f"s{j}", kk, dict(w), (), M=T3(x, .28, z + .04), res=.0105)
        return dict(a=dict(el=V((2.05, .92, 1.2)), hz=V((0, 90000, 1.7))))
    return loop(48, b, ((.75, -7.4, 2.0), (.42, .5, 1.12), 33), sun=(.62, -.80, .66), amb=.27)
def s_field():
    """건물에서 멀어져 넓은 운동장으로(24장 반복 걷기, 카메라 쪽으로 걸어온다). 뒤로 학교, 담장은 멀리"""
    ground(lambda X, Y: (fb(X * .4, Y * .4, 4) - .5) * .05, (-40, 40), (-8, 90), (lambda X, Y: np.where(Y > 21 + 1.5 * fb(X * .3, Y * .3, 3), 1, np.where(fb(X * .9, Y * .9, 9) > .80, 2, 0)), ["khaki", "grass", "rust"]), 260, 260); DS.school(T3(-1.5, 34, 0) @ E(0, 0, 0), .92, 1)
    for x0 in (-1, 1): [mesh(f"ln{x0}{k}", [(x0 * (1.9 + 1.25 * k) - .05, -8, .035), (x0 * (1.9 + 1.25 * k) + .05, -8, .035), (x0 * (1.9 + 1.25 * k) + .05, 20, .035), (x0 * (1.9 + 1.25 * k) - .05, 20, .035)], [(0, 1, 2, 3)], "snow") for k in range(3)]
    [pine(x, y, 0, h, 60 + k) for k, (x, y, h) in enumerate(((-12, 24, 7), (12.5, 25, 7.5), (-16, 30, 9), (17, 29, 9), (9.5, 27, 5.5), (-9.5, 26, 5)))]
    for x in (-8.6, 8.8): [rod(f"gp{x}{s}", (x + s * 1.3, 15, 0), (x + s * 1.3, 15, 1.9), .06, "snow") for s in (-1, 1)]; rod(f"gb{x}", (x - 1.3, 15, 1.9), (x + 1.3, 15, 1.9), .06, "snow"); [rod(f"gn{x}{k}", (x - 1.3 + k * .325, 15, 1.9), (x - 1.3 + k * .325, 16, 0), .010, "cream", verts=4) for k in range(9)]; [rod(f"gm{x}{k}", (x - 1.3, 15 + k * .25, 1.9 - k * .475), (x + 1.3, 15 + k * .25, 1.9 - k * .475), .010, "cream", verts=4) for k in range(4)]
    [LD_ball(x, y, c) for x, y, c in ((2.6, 1.2, "red"), (-2.9, 4.5, "mustard"))]
    G_ = ((-.95, .1, 0, MOM, .30), (.0, -.35, .35, KID[0], .24), (.95, .15, .6, DAD, .30), (-.55, 2.2, .2, KID[1], .24), (.60, 2.4, .8, KID[2], .24), (-1.7, 3.6, .5, KID[3], .24), (1.75, 3.9, .1, dict(KID[0], top="uni", hat="cap", hatc="blue"), .24))
    def b(f, i):
        for j, (x, y, ph, w, st) in enumerate(G_): cached((j, i), T3(x, y, 0) @ FACE_, lambda: person(f"w{j}", walk((f + ph) % 1, st, .10, 3, 0, .24, 0, True), dict(w), ("daypack",) if j in (3, 6) else (), res=.0105))
        return dict(a=dict(sc=V((-1.5, 28, 9)), hz=V((0, 90000, 1.7))))
    return loop(24, b, ((-.35, -5.0, 1.95), (.0, 3.2, 1.72), 29), sun=(.80, -.60, .60), amb=.25)
def LD_ball(x, y, c): bpy.ops.mesh.primitive_uv_sphere_add(radius=.16, location=(x, y, .17), segments=20, ring_count=12); o = bpy.context.object; o.name = f"ball{x}"; o.data.materials.append(m(c)); bpy.ops.object.shade_smooth()
if __name__ == "__main__": main(dict(cls=s_cls, calm=s_calm, under=s_under, gas=s_gas, light=s_light, door=s_door, stair=s_stair, field=s_field))
