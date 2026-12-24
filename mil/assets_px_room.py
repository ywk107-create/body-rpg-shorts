"""실내 공용 부품 + MD125 군대 24시 3D: 새벽 생활관(wake)·낮밤 두 바퀴 도는 12시간 시계 → 24시간 문자판(dial)·넘어가는 플립 시계(flip)·옛 군함(ship)·시간대 지구본(globe). 생활관·군함은 특정 부대·함정이 아닌 개략.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_room.py <샷> out/px3_md125 [장 번호,…]"""
from assets_px_land import *
NOCAP = dict(hat="hair")
def txt(s, M, size, c, th=.012, name=None):
    """3D 글자(블렌더 기본 글꼴). M 원점=글자 가운데, 글자는 M의 X 오른쪽·Z 위, -Y를 본다"""
    cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.size = size; cu.extrude = th; cu.align_x = "CENTER"; cu.align_y = "CENTER"; o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o, do_unlink=True); o = add(name or f"tx{s}{M.translation.x:.2f}", me, c); o.matrix_world = M @ E(90, 0, 0); return o
def sheet(name, M, h, c, seed=0, k=.012):
    """천(이불·매트리스): 주름진 상자"""
    c0 = M.translation; r = max(h) * 1.5; return nets(name, lambda p: rbox(p, M, h, min(h) * .75) - k * 2 * (np.abs(vn(loc(p, M) / np.array([.16, .07, .1]) + seed) - .5) * 1.4) - k * vn(p / .045 + seed), c0 - V((r, r, r)), c0 + V((r, r, r)), c, .020)
def bed(x, y, seed=0, made=True, col="blanket"):
    """철제 침대: 머리맡이 벽(+y) 쪽"""
    for sx in (-.44, .44):
        for sy, h in ((-.98, .62), (.98, .92)): rod(f"bl{x}{sx}{sy}", (x + sx, y + sy, 0), (x + sx, y + sy, h), .024, "steel")
        bx(f"bs{x}{sx}", T3(x + sx, y, .33), (.022, .98, .035), "steel")
    for sy, h in ((-.98, .62), (.98, .92)):
        for q in (h, h - .20): rod(f"bh{x}{sy}{q}", (x - .44, y + sy, q), (x + .44, y + sy, q), .020, "steel")
        for q in range(4): rod(f"bv{x}{sy}{q}", (x - .27 + q * .18, y + sy, .36), (x - .27 + q * .18, y + sy, h), .011, "steel")
    sheet(f"mt{x}", T3(x, y, .43), (.42, .94, .075), "cream", seed); sheet(f"pw{x}", T3(x, y + .70, .555) @ E(6, 0, 3), (.27, .17, .055), "paper", seed + 3)
    if made: sheet(f"bk{x}", T3(x, y - .22, .505), (.445, .70, .045), col, seed + 5, .010); sheet(f"bf{x}", T3(x, y - .72, .60), (.30, .19, .075), col, seed + 9, .008)
def locker(x, y, i=0, rz=0):
    """관물대: 위 선반(접은 옷·모자) + 문 + 서랍"""
    M = T3(x, y, 0) @ E(0, 0, rz); bx(f"lk{i}", M @ T3(0, .27, 1.0), (.46, .02, 1.0), "wood"); [bx(f"ls{i}{s}", M @ T3(s * .45, 0, 1.0), (.018, .28, 1.0), "wood") for s in (-1, 1)]; [bx(f"lh{i}{z}", M @ T3(0, 0, z), (.45, .28, .016), "wood") for z in (.05, .62, 1.38, 1.70, 1.99)]
    bx(f"ld{i}", M @ T3(0, -.27, .33), (.43, .014, .27), "khaki"); bx(f"lg{i}", M @ T3(.0, -.295, .50), (.09, .012, .012), "steel")
    for k, (dx, z, c, h) in enumerate(((-.22, 1.40, "uni", .10), (.20, 1.40, "uni2", .13), (-.20, 1.72, "blanket", .12), (.22, 1.72, "uni", .07))): sheet(f"lc{i}{k}", M @ T3(dx, -.02, z + h), (.18, .20, h * .85), c, i * 7 + k, .008)
    rod(f"lr{i}", M @ V((-.43, 0, 1.33)), M @ V((.43, 0, 1.33)), .012, "steel")
    for k in range(4): nets(f"lu{i}{k}", lambda p, k=k: rbox(p, M @ T3(-.30 + k * .19, 0, 1.02), (.055, .17, .27), .05) - .018 * vn(p / np.array([.05, .05, .2]) + k), M @ T3(-.30 + k * .19, 0, 1.0).translation - V((.3, .3, .4)), M @ T3(-.30 + k * .19, 0, 1.0).translation + V((.3, .3, .4)), ("uni", "uni2", "uni", "gun")[k], .020)
    for s in (-1, 1): nets(f"lb{i}{s}", lambda p, s=s: np.minimum(rbox(p, M @ T3(s * .07 + .16, -.06, .685), (.045, .13, .035), .03), rbox(p, M @ T3(s * .07 + .16, .03, .76), (.042, .055, .10), .03)), M.translation + V((-.5, -.5, .6)), M.translation + V((.5, .5, .95)), "boot", .016)
def frame_win(x, y, z, w=.85, h=.72):
    """벽 창틀(유리는 비워 하늘이 보임)"""
    for s in (-1, 1): bx(f"fw{x}{s}", T3(x + s * w, y, z), (.045, .07, h + .045), "cream"); bx(f"fh{x}{s}", T3(x, y, z + s * h), (w + .045, .07, .045), "cream")
    bx(f"fm{x}", T3(x, y, z), (.025, .04, h), "cream"); bx(f"fn{x}", T3(x, y, z + .22), (w, .035, .02), "cream"); bx(f"fs{x}", T3(x, y - .12, z - h - .05), (w + .10, .15, .03), "wood")
def shell(wins, y=2.6, x0=-4.2, x1=4.2, zh=3.6, z=1.55, w=.85, h=.72, left=True):
    """마루 + 창 뚫린 뒷벽 + 왼벽"""
    rn = random.Random(4)
    for i in range(int((x1 - x0) / .20) + 1): bx(f"fl{i}", T3(x0 + i * .20, y - 3.6, -.02 + rn.uniform(-.003, .003)), (.097, 3.7, .02), "wood", .003)
    ed = sorted([x0] + [q for c in wins for q in (c - w, c + w)] + [x1])
    for i in range(0, len(ed), 2): a, b = ed[i], ed[i + 1]; b > a and bx(f"wl{i}", T3((a + b) / 2, y + .08, zh / 2), ((b - a) / 2, .08, zh / 2), "wall", 0)
    for c in wins: bx(f"wd{c}", T3(c, y + .08, (z - h) / 2), (w, .08, (z - h) / 2), "wall", 0); bx(f"wu{c}", T3(c, y + .08, (z + h + zh) / 2), (w, .08, (zh - z - h) / 2), "wall", 0); frame_win(c, y - .02, z, w, h)
    bx("skirt", T3((x0 + x1) / 2, y - .02, .07), ((x1 - x0) / 2, .025, .07), "wood"); bx("rail", T3((x0 + x1) / 2, y - .015, .80 if z - h > .85 else .72), ((x1 - x0) / 2, .02, .02), "khaki")
    for i in range(6): bx(f"cb{i}", T3(0, y - .6 - i * 1.1, zh - .06), (x1 + .2, .06, .09), "wood")        # 천장 들보 + 줄에 매단 전등갓
    bx("ceil", T3(0, y - 3.4, zh + .06), (x1 + .2, 3.6, .05), "wall", 0).visible_shadow = False
    for x in (-1.6, 1.4): rod(f"lw{x}", (x, .6, zh), (x, .6, zh - .55), .010, "gun"); rod(f"lc{x}", (x, .6, zh - .72), (x, .6, zh - .55), .24, "helm", .07, 20); rod(f"lb{x}", (x, .6, zh - .76), (x, .6, zh - .68), .07, "winl", verts=12)
    if left: bx("wL", T3(x0 - .08, y - 3.4, zh / 2), (.08, 3.5, zh / 2), "wall", 0)
def clock(M, s4, flap=None, nm="ck"):
    """플립 시계(폭 1.0). s4='0600', flap=(다음 글자, 0~1 넘어간 정도)"""
    bx(nm + "b", M @ T3(0, .10, .27), (.56, .12, .27), "gun", .03); bx(nm + "f", M @ T3(0, -.025, .27), (.50, .012, .215), "uni2", .01); bx(nm + "st", M @ T3(0, .08, -.02), (.42, .16, .025), "wood", .01)
    for s in (-1, 1): rod(f"{nm}k{s}", M @ V((s * .555, .10, .27)), M @ V((s * .61, .10, .27)), .035, "steel")
    nx, u = flap or (s4, 0)
    for k in range(4):
        x = -.375 + k * .25 + (-.012 if k < 2 else .012); C = M @ T3(x, -.045, .27); same = s4[k] == nx[k]; v = 0 if same else clampf(u * 1.7 - k * .22)
        for up in (1, -1): bx(f"{nm}p{k}{up}", C @ T3(0, 0, up * .094), (.112, .010, .088), "paper", .006)
        def half(ch, M_, up, n):
            o = txt(ch, M_, .34, "gun", .004, n); me = o.data; import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=(0, .004 * up, 0), plane_no=(0, up, 0), clear_inner=True); bm.to_mesh(me); bm.free(); return o
        top, bot = (nx[k] if v > 0 else s4[k]), (nx[k] if v >= 1 else s4[k]); half(top, C @ T3(0, -.012, 0), 1, f"{nm}t{k}"); half(bot, C @ T3(0, -.012, 0), -1, f"{nm}u{k}")
        if 0 < v < 1:                                                                      # 넘어가는 판: 가운데 축을 돌아 내려온다
            a = 180 * v; F = C @ T3(0, -.022, 0) @ E(a, 0, 0); bx(f"{nm}q{k}", F @ T3(0, 0, .094), (.112, .006, .088), "paper", .004)
            if a < 90: half(s4[k], F @ T3(0, -.009, 0), 1, f"{nm}v{k}")
            else: half(nx[k], C @ T3(0, -.022, 0) @ E(a - 180, 0, 0) @ T3(0, -.009, 0), -1, f"{nm}v{k}")
        bx(f"{nm}ax{k}", C @ T3(0, -.018, 0), (.118, .004, .004), "gun", 0); [rod(f"{nm}r{k}{s}", C @ V((s * .118, -.02, 0)), C @ V((s * .126, -.02, 0)), .018, "steel") for s in (-1, 1)]
def clampf(x): return max(0.0, min(1.0, x))
def s_wake():
    """새벽 생활관: 침대에 걸터앉은 병사가 기지개를 켠다(32장 반복)"""
    shell((-1.55, 1.35)); [bed(x, 1.35, i, i != 1, "blanket") for i, x in enumerate((-2.75, -.95, .85, 2.6))]; locker(-3.75, .2, 0, 90); locker(-3.75, -.9, 1, 90); sheet("bk", T3(-.98, 1.15, .53) @ E(0, 0, 14), (.46, .55, .06), "blanket", 8, .022)
    bx("tb", T3(-.35, -1.95, .60), (.80, .30, .025), "wood"); [rod(f"tl{k}", (-.35 + sx * .72, -1.95 + sy * .24, 0), (-.35 + sx * .72, -1.95 + sy * .24, .59), .025, "wood") for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]; clock(T3(-.42, -1.98, .67) @ E(0, 0, -7) @ Matrix.Scale(.62, 4), "0600"); [nets(f"bt{s}", lambda p, s=s: np.minimum(rbox(p, T3(-.75 + s * .09, -.35, .045), (.042, .13, .04), .03), rbox(p, T3(-.75 + s * .09, -.27, .13), (.04, .055, .10), .03)), (-1.1, -.6, -.02), (-.4, 0, .3), "boot", .013) for s in (-1, 1)]
    cup = T3(.16, -2.08, .625); rod("cu", cup @ V((0, 0, 0)), cup @ V((0, 0, .11)), .042, "blue", .048, 16)
    def b(f, i):
        u = ease((i - 2) / 8) * (1 - ease((i - 20) / 9)); s = math.sin(6.2832 * f); lp = lambda a, c: tuple(p + (q - p) * u for p, q in zip(a, c))
        q = person("s", pose(pel=(0, 0, .56), hip=(4 - 6 * u, 0, 0), chest=(14 - 22 * u, 2 * u, 0), head=(16 - 26 * u, 4 * u, -8), fl=(.44, .13, .07), fr=(.42, -.14, .07), kl=(1, .15, 1), kr=(1, -.15, 1), hl=lp((.36, .13, .70), (-.02, .40, 1.72)), hr=lp((.36, -.13, .70), (.02, -.36, 1.76)), el=lp((-.6, 1, -.2), (-.4, 1, .3)), er=lp((-.6, -1, -.2), (-.4, -1, .3)), gl=lp((1, 0, -.4), (0, .2, 1)), gr=lp((1, 0, -.4), (0, -.2, 1)), grip=.35 + .5 * u, tl=(0, 10), tr=(0, 12)), dict(hat="hair", top="cream", bot="uni", boot="boot"), (), M=T3(-.92, .10, 0) @ E(0, 0, -66), res=.0100)
        return dict(cam=((.02 - .05 * s, -4.15, 1.42), (-.62, .3, 1.16), 40), a=dict(ck=V((-.42, -2.0, .85)), win=V((1.35, 2.6, 1.55)), hz=V((0, 90000, .4)), head=q["head"]))
    return loop(32, b, ((.02, -4.15, 1.42), (-.62, .3, 1.16), 40), sun=V((.42, -.62, .60)).normalized(), amb=.22)
def dial_face(M, n24, nm, R_=1.0):
    vs = []; rod(nm + "rim", M @ V((0, .02, 0)), M @ V((0, .14, 0)), R_ * 1.10, "wood", verts=64); rod(nm + "fc", M @ V((0, 0, 0)), M @ V((0, .05, 0)), R_, "paper", verts=64)
    for k in range(48): a, c = [6.2832 * q / 48 for q in (k, k + 1)]; rod(f"{nm}rg{k}", M @ V((R_ * 1.05 * math.sin(a), -.03, R_ * 1.05 * math.cos(a))), M @ V((R_ * 1.05 * math.sin(c), -.03, R_ * 1.05 * math.cos(c))), .055 * R_, "steel", verts=10)
    N = 24 if n24 else 12
    for k in range(N):
        a = 6.2832 * k / N; big_ = k % (N // 4) == 0; r0 = (.80 if big_ else .88) * R_; bx(f"{nm}tk{k}", M @ E(0, math.degrees(a), 0) @ T3(0, -.012, (r0 + .96 * R_) / 2), (.016 * R_ if big_ else .008 * R_, .012, (.96 * R_ - r0) / 2), "red" if big_ else "gun", 0)
        if (n24 and k % 3 == 0) or not n24: s = f"{k:02d}" if n24 else str(k or 12); txt(s, M @ T3(.66 * R_ * math.sin(a), -.015, .66 * R_ * math.cos(a)), (.20 if n24 else .24) * R_, "gun", .008, f"{nm}n{k}")
def s_dial():
    """0~31장: 12시간 문자판을 시침이 하루 두 바퀴 / 32~75장: 24시간 문자판을 한 바퀴"""
    dial_face(T3(0, 0, 1.45), False, "a"); dial_face(T3(0, 0, 1.45), True, "b"); A_ = [o for o in bpy.data.objects if o.name.startswith("a") and o.name[1:3] in ("ri", "fc", "rg", "tk") or o.name.startswith("an")]; B_ = [o for o in bpy.data.objects if o.name.startswith("b") and o.name[1:3] in ("ri", "fc", "rg", "tk") or o.name.startswith("bn")]
    for i in range(14): bx(f"pn{i}", T3(-2.6 + i * .40, .35, .6), (.192, .05, 3.2), "wood", .008)
    bx("sf", T3(0, -.1, .10), (2.8, .5, .05), "wood"); [bx(f"bo{k}", T3(-1.35 + k * .15, .02, .34 + .03 * (k % 3)) @ E(0, 3 * (k % 2)), (.055, .15, .19 + .03 * (k % 3)), ("red", "teal", "mustard", "denim")[k % 4]) for k in range(4)]; rod("cu", (1.25, -.1, .15), (1.25, -.1, .38), .09, "blue", .10, 18); nets("hel", lambda p: np.maximum(np.linalg.norm((p - np.array([.75, -.05, .16])) / np.array([1.15, 1, .95]), axis=-1) - .24 - .006 * vn(p / .03), .15 - p[..., 2]), (.4, -.4, .1), (1.1, .3, .5), "helm", .014)
    def b(f, i):
        one = i < 32; h = 24 * i / 31 if one else 24 * (i - 32) / 43; a = 360 * h / (12 if one else 24)
        for o in A_: o.hide_render = not one
        for o in B_: o.hide_render = one
        M = T3(0, -.06, 1.45) @ E(0, a, 0); bx("hd", M @ T3(0, 0, .24), (.030, .012, .32), "gun", .004); bx("hp", M @ T3(0, 0, .56) @ E(0, 45), (.055, .012, .055), "red", .004); rod("hc", (0, -.09, 1.45), (0, -.02, 1.45), .07, "steel", verts=16)
        if not one: k = int(h); [bx(f"arc{q}", T3(0, -.02, 1.45) @ E(0, 15 * (q + .5), 0) @ T3(0, 0, .905), (.105, .008, .030), "mustard" if 6 <= q < 18 else "blue", 0) for q in range(min(24, k))]
        return dict(cam=((.55 - .5 * i / 76, -5.2, 1.75), (0, 0, 1.42), 46), a=dict(c=V((0, 0, 1.45)), tip=M @ V((0, 0, .5)), one=T3(0, 0, 1.45) @ E(0, 15, 0) @ V((0, -.1, .9)), th=T3(0, 0, 1.45) @ E(0, 195, 0) @ V((0, -.1, .9)), hz=V((0, 90000, 1.75))))
    return loop(76, b, ((.55, -5.2, 1.75), (0, 0, 1.42), 46), sun=V((.75, -.75, .55)).normalized())
FL = ("0600", "1800", "1300", "2130", "2359", "0000")
def s_flip():
    """책상 위 플립 시계: 12장마다 다음 시각으로 넘어간다(60장)"""
    for i in range(7): bx(f"tp{i}", T3(-2.4 + i * .8, .2, -.06), (.399, 1.5, .03), "wood", .008)
    bx("wl", T3(0, 1.75, 1.3), (4, .06, 1.6), "wall", 0); bx("wr", T3(0, 1.68, .75), (4, .03, .03), "khaki"); [bx(f"bk{k}", T3(-1.05 + (k % 2) * .02, .55, .02 + k * .085) @ E(0, 0, (-6, 4, -2, 7)[k]), (.34, .25, .040), ("denim", "red", "teal", "mustard")[k]) for k in range(4)]; nets("hel", lambda p: np.maximum(np.linalg.norm((p - np.array([1.05, .60, .02])) / np.array([1.15, 1, .95]), axis=-1) - .30 - .006 * vn(p / .03), -p[..., 2] - .02), (.6, .1, -.04), (1.5, 1.1, .5), "helm", .016)
    rod("cu", (.42, -.52, -.03), (.42, -.52, .20), .085, "blue", .095, 20); rod("cf", (.42, -.52, .17), (.42, -.52, .185), .086, "burnt", verts=20); bx("nb", T3(-.26, -.78, -.01) @ E(0, 0, 18), (.20, .27, .016), "paper"); [bx(f"nl{k}", T3(-.26, -.78, .009) @ E(0, 0, 18) @ T3(0, .16 - k * .06, 0), (.14, .006, .002), "blue", 0) for k in range(6)]; rod("pn", (-.02, -1.0, .025), (.08, -.56, .025), .014, "mustard", .012)
    def b(f, i): k, r = divmod(i, 12); clock(T3(0, 0, .02) @ E(0, 0, -5), FL[k], (FL[k + 1], ease(r / 10.5) if r else 0)); return dict(a=dict(hh=V((-.25, -.05, .48)), mm=V((.27, -.05, .48)), hz=V((0, 90000, .75))))
    return loop(60, b, ((.30, -3.05, .92), (.02, 0, .34), 45), sun=V((.62, -.70, .62)).normalized())
def s_ship():
    """옛 군함(개략): 굴뚝 두 개·돛대·함교, 물 위에 뜬 채 옆으로 지나간다(배만 따로 렌더, 물은 편에서)"""
    LQ = 9.0
    def hull(p):
        u = np.clip(p[..., 0] / LQ, -1, 1); w = .95 * np.clip(1 - np.abs(u) ** 3.2, 0, 1) ** .7; fl = .72 + .28 * np.clip((p[..., 2] + .3) / 1.6, 0, 1); top = .95 + .75 * np.clip((p[..., 0] - 4.2) / .25, 0, 1) + .25 * np.clip(u, 0, 1) ** 3
        return np.maximum(np.maximum(np.abs(p[..., 1]) - w * fl, p[..., 2] - top), np.maximum(-.9 - p[..., 2], np.abs(p[..., 0] - .10 * p[..., 2]) - LQ)) * .8
    nets("hull", hull, (-9.4, -1.2, -.9), (9.6, 1.2, 2.2), "steel", .07); bx("dk", T3(-2, 0, .97), (6.3, .80, .03), "wood"); bx("dk2", T3(6.0, 0, 1.75), (1.7, .55, .03), "wood"); bx("h1", T3(-.4, 0, 1.35), (4.3, .52, .40), "steel"); bx("h2", T3(3.1, 0, 2.05), (.95, .62, .50), "cream"); bx("h3", T3(3.15, 0, 2.80), (.70, .55, .28), "steel"); [bx(f"w{k}", T3(2.45 + k * .30, -.63, 2.22), (.09, .03, .09), "gun", 0) for k in range(6)]; [bx(f"v{k}", T3(2.65 + k * .25, -.57, 2.86), (.08, .02, .09), "gun", 0) for k in range(5)]
    for k, x in enumerate((1.05, -1.25)): rod(f"fn{k}", (x, 0, 1.6), (x - .22, 0, 3.75), .40, "steel", .36, 20); rod(f"fc{k}", (x - .205, 0, 3.55), (x - .24, 0, 3.85), .39, "gun", .39, 20); rod(f"fb{k}", (x - .12, 0, 2.7), (x - .14, 0, 2.95), .40, "cream", .40, 20)
    rod("m1", (3.35, 0, 3.0), (3.05, 0, 6.2), .06, "wood", .03); rod("m2", (-3.6, 0, 1.6), (-3.85, 0, 5.5), .06, "wood", .03); [rod(f"ya{k}", (3.15, -s, z), (3.15, s, z), .025, "wood") for k, (z, s) in enumerate(((5.3, .8), (4.7, .6)))]; rod("nest", (3.2, 0, 4.0), (3.18, 0, 4.35), .24, "steel", .27, 14)
    for k, (a, c) in enumerate((((3.05, 0, 6.1), (8.6, 0, 1.9)), ((3.05, 0, 6.1), (-3.85, 0, 5.4)), ((-3.85, 0, 5.4), (-8.6, 0, 1.0)), ((3.1, 0, 5.4), (1.0, -.7, 1.8)))): rod(f"rg{k}", a, c, .013, "gun", verts=4)
    for k in range(2): x = -.9 - k * 1.9; nets(f"lb{k}", lambda p, x=x: np.maximum(np.linalg.norm((p - np.array([x, -.82, 1.95])) / np.array([3.6, 1.0, .9]), axis=-1) - .20, p[..., 2] - 2.0), (x - .8, -1.1, 1.7), (x + .8, -.5, 2.1), "cream", .03); [rod(f"dv{k}{s}", (x + s * .5, -.6, 1.4), (x + s * .5, -.85, 2.35), .03, "gun") for s in (-1, 1)]
    for k in range(26): x = -8.0 + k * .48; z = 1.0; x < 4.1 and rod(f"st{k}", (x, -.80, z), (x, -.80, z + .32), .012, "cream", verts=4)
    rod("rl", (-8.0, -.80, 1.31), (4.1, -.80, 1.31), .012, "cream", verts=4); [rod(f"po{k}", (-6.5 + k * 1.05, -.90, .35), (-6.5 + k * 1.05, -.97, .35), .10, "gun", verts=12) for k in range(13)]
    def b(f, i): a = 6.2832 * f; return dict(cam=((12.0, -19.0, 3.4 + .10 * math.sin(a)), (.2, 0, 2.55 + .10 * math.sin(a)), 31), a=dict(hz=V((0, 90000, 3.4)), wl=V((0, -1, 0)), bow=V((9.0, 0, 0)), stern=V((-9, 0, 0)), f0=V((.83, 0, 3.9)), f1=V((-1.49, 0, 3.9))))
    return loop(12, b, ((12.0, -19.0, 3.4), (.2, 0, 2.55), 31))
LET = "ZABCDEFGHIKLMYXWVUTSRQPON"
def zone(k): return "Z" if k == 0 else "ABCDEFGHIKLM"[k - 1] if k > 0 else "NOPQRSTUVWXY"[-k - 1]
def sph(lon, lat, r): a, b = math.radians(lon), math.radians(lat); return V((r * math.cos(b) * math.sin(a), -r * math.cos(b) * math.cos(a), r * math.sin(b)))
def asia(Rg, th=.035):
    """실제 해안선(동아시아 112~145E·26~50N)을 지구본 위에 두께 있게 얹는다"""
    import assets_px_map as MP
    n = 300; M_ = MP.raster(112, 26, 145, 50, n, n); lo = 112 + (np.arange(n) + .5) * 33 / n; la = 26 + (np.arange(n) + .5) * 24 / n; idx = -np.ones((n + 1, n + 1), int); vs, fs = [], []
    def vid(i, j):
        if idx[j, i] < 0: idx[j, i] = len(vs); vs.append(sph(112 + i * 33 / n, 26 + j * 24 / n, Rg + th))
        return idx[j, i]
    for j in range(n):
        for i in range(n):
            if M_[j, i]: fs.append((vid(i, j), vid(i + 1, j), vid(i + 1, j + 1), vid(i, j + 1)))
    return mesh("asia", vs, fs, "cream", True)
def globe_base(Rg):
    rod("ax1", (0, 0, -Rg - .22), (0, 0, -Rg), .04, "steel"); rod("ax2", (0, 0, Rg), (0, 0, Rg + .16), .04, "steel"); rod("bs", (0, 0, -Rg - .62), (0, 0, -Rg - .50), .55, "wood", .50, 32); rod("bn", (0, 0, -Rg - .5), (0, 0, -Rg - .2), .07, "steel")
    p = [V(((Rg + .12) * math.sin(a), .0, (Rg + .12) * math.cos(a))) for a in np.linspace(0, math.pi, 25)]; [rod(f"am{k}", a, c, .035, "steel") for k, (a, c) in enumerate(zip(p, p[1:]))]
def s_globe():
    """24조각 시간대 지구본: 영국 그리니치(0도, Z)에서 돌아 동경 135도(I) 앞에 선다(66장)"""
    Rg = 1.0; piv = bpy.data.objects.new("piv", None); bpy.context.collection.objects.link(piv); piv["keep_"] = 1; ob0 = set(bpy.data.objects)
    for k in range(-11, 13):
        vs, fs = [], []; la = np.linspace(-90, 90, 31); lo = np.linspace(k * 15 - 7.35, k * 15 + 7.35, 7)
        for a in la:
            for q in lo: vs.append(sph(q, a, Rg))
        for j in range(30):
            for i in range(6): p = j * 7 + i; fs.append((p, p + 1, p + 8, p + 7))
        mesh(f"zn{k}", vs, fs, "red" if k == 0 else "mustard" if k == 9 else ("teal", "blue")[k % 2], True); s = zone(k); X = sph(k * 15, 6, Rg + .012); rz = k * 15; txt(s, T3(*X) @ E(0, 0, rz) @ E(6, 0, 0), .20 if k in (0, 9) else .15, "cream", .014, f"zt{k}")
    bpy.ops.mesh.primitive_uv_sphere_add(radius=Rg * .985, segments=48, ring_count=24); o = bpy.context.object; o.name = "core"; o.data.materials.append(m("cream")); asia(Rg)
    for a in (-60, -30, 0, 30, 60): p = [sph(q, a, Rg + .003) for q in np.linspace(0, 360, 61)]; [rod(f"pl{a}{k}", x, y, .006, "cream", verts=4) for k, (x, y) in enumerate(zip(p, p[1:]))]
    for o in set(bpy.data.objects) - ob0: o.parent = piv
    globe_base(Rg)
    for i in range(9): bx(f"tp{i}", T3(-3.2 + i * .8, .6, -Rg - .66), (.395, 2.2, .04), "wood", .008)
    bx("wl", T3(0, 2.9, 1.0), (6, .06, 3.0), "wall", 0); [bx(f"bk{k}", T3(1.45, .9, -Rg - .55 + k * .14) @ E(0, 0, (-8, 5, -3)[k]), (.52, .36, .065), ("denim", "red", "khaki")[k]) for k in range(3)]; bx("shf", T3(0, 2.7, 1.9), (6, .25, .05), "wood"); [bx(f"bs{k}", T3(-2.6 + k * .27, 2.65, 2.32 + .06 * (k % 3)), (.11, .17, .36 + .06 * (k % 3)), ("teal", "red", "mustard", "denim", "khaki")[k % 5]) for k in range(20)]
    def b(f, i): u = ease((i - 26) / 22); lon = 6 - 12 * (i / 26) * (1 - u) + (128 - 6) * u; piv.rotation_euler = (R(30 * u), 0, R(-lon)); bpy.context.view_layer.update(); M_ = piv.matrix_world; return dict(a=dict(z=M_ @ sph(0, 22, Rg), i=M_ @ sph(135, 6, Rg), kr=M_ @ sph(127.6, 36.5, Rg + .03), hz=V((0, 90000, .5))))
    return loop(66, b, ((.0, -5.3, .55), (.0, 0, .02), 50), sun=V((.80, -.75, .60)).normalized())
SHOTS = dict(wake=s_wake, dial=s_dial, flip=s_flip, ship=s_ship, globe=s_globe)
if __name__ == "__main__": main(SHOTS)
