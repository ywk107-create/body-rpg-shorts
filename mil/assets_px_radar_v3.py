"""MD107 대포병탐지레이더-II 화풍 v3 장면: 기존 모형(assets_px_radar.build_radar)에 v3 재질을 입혀 노을 언덕에 놓고, 판 속 모듈·날아가는 포탄·들판·K9 자주포(아군 포병)를 더한다.
공개 사진 수준 단순화, 실제 제원·내부 구조·배치 아님. 사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_radar_v3.py <샷,…> out/px3_md107"""
from assets_px_lib import *
import assets_px_radar as RD
import assets_bpy as AB
def by(c, *a, **k):
    """옛 모형의 색 → v3 재질 이름"""
    r, g, b = c[:3]; return m("glass" if b > g * 1.3 and b > .1 else "brick" if g > b * 1.6 else "conc" if r < .36 and r > .2 else "steel" if r > .3 else "dark")
RD.mat = by
def radar(up=1.0):
    k = RD.build_radar(up); r = k["root"]
    for s in (-1, 1):
        for i in range(3): box(f"jc{s}{i}", (2.0 - i * .75, s * 1.25, 1.65), (.5, .07, .35), m("dark"), r, bevel=.02)
        rod(f"rl{s}", (-4.4, s * 1.28, 1.5), (0, s * 1.28, 1.5), .03, "steel", r); cyl(f"mr{s}", (4.6, s * 1.5, 2.6), .10, .34, m("dark"), "Z", r, verts=8)
    for i in range(5): box(f"ld{i}", (.05, -1.27, 1.55 + i * .28), (.42, .05, .04), m("steel"), r, bevel=0)
    rod("ant", (2.0, .9, 2.9), (2.2, .9, 5.8), .025, "dark", r); rod("ant2", (.4, .9, 2.9), (.3, .9, 5.0), .025, "dark", r); tube("cab", [(-.6, -1.2, 1.4), (-.8, -1.8, .3), (-1.4, -2.3, .06), (-3.4, -2.6, .05), (-6, -3.4, .05)], .05, "burnt", r); return k
def tuft(seed, n, x0, x1, y0, y1, h=.45):
    rn = random.Random(seed); [SC.grass(rn.uniform(x0, x1), rn.uniform(y0, y1), h * rn.uniform(.7, 1.3), seed * 100 + i, 8) for i in range(n)]; [SC.rock(rn.uniform(x0, x1), rn.uniform(y0, y1), rn.uniform(.12, .4), seed * 50 + i) for i in range(n // 2)]
KV = lambda k, *n: {q: k[q].matrix_world.translation.copy() for q in n}
def s_hill():
    k = radar(); SC.terrain(flat=6, seed=8); tuft(3, 16, -9, 5, -7.5, -3); return dict(cam=((-9.8, -10.6, 1.7), (-.35, 0, 3.0), 30), a={**KV(k, "face", "top", "cab", "shelter"), "hz": Vector((9000 * .67, 9000 * .74, 1.7))})
def s_face():
    """레이더 판 가까이(면이 정면에 가깝게)"""
    k = radar(); SC.terrain(flat=6, seed=8); return dict(cam=((-13.2, -4.6, 2.6), (-3.3, 0, 3.0), 50), a={**KV(k, "face", "top"), "hz": Vector((9000, 3900, 2.6))})
def s_mod(i, n=16):
    """판 앞면을 벗기면 나오는 송수신 모듈: 바둑판처럼 빼곡 + 몇 개가 앞으로 빠져나옴(i=단계)"""
    e = i / (n - 1); e = e * e * (3 - 2 * e); N = 9; root = empty("p", (0, 0, 0)); box("bk", (0, .62, 0), (5.7, .3, 5.7), m("brick"), root, bevel=.05); [box(f"fr{s}{a}", (s * 2.78 if a else 0, .2, 0 if a else s * 2.78), (.18, 1.1, 5.7) if a else (5.7, 1.1, .18), m("brick"), root, bevel=.02) for s in (-1, 1) for a in (0, 1)]
    with Proto() as z:
        box("mb", (0, 0, 0), (.50, .62, .50), m("steel"), bevel=.02); box("mf", (0, -.33, 0), (.44, .05, .44), m("sec"), bevel=0); box("me", (0, -.37, .07), (.26, .03, .07), m("copper"), bevel=0); box("me2", (0, -.37, -.07), (.26, .03, .07), m("copper"), bevel=0); [box(f"mh{q}", (.255, -.14 + q * .13, 0), (.02, .05, .42), m("dark"), bevel=0) for q in range(4)]; [cyl(f"mc{q}", (-.12 + q * .24, .36, 0), .05, .12, m("copper"), "Y", verts=8) for q in range(2)]
    a = {}
    for ix in range(N):
        for iz in range(N):
            x, zz = -2.4 + ix * .6, -2.4 + iz * .6; out = {(5, 5): 2.6, (6, 3): 1.9, (3, 6): 1.5, (2, 3): 1.1}.get((ix, iz), 0) * e; z.at((x, -out, zz)); a[f"m{ix}{iz}"] = Vector((x, -out - .38, zz))
    skin = 1 - e                                                                                                      # 앞 덮개판이 옆으로 밀려남
    for q in range(6): box(f"sk{q}", (-2.35 + q * .94 + 7.5 * e, -.52, 0), (.92, .06, 5.55), m("conc"), root, bevel=.01)
    return dict(cam=((-4.6, -10.5, 2.6), (.1, 0, 0), 33), a=a)
def s_row():
    """판을 위에서 본 듯 눕혀 자른 단면: 모듈 9개가 한 줄. 전파가 위로 나간다"""
    box("bk", (0, .6, -.95), (6.3, 2.0, .26), m("brick"), bevel=.04); box("cd", (0, .6, -1.45), (6.3, 1.9, .7), m("dark"), bevel=.05); a = {}
    for i in range(9): x = -2.6 + i * .65; box(f"b{i}", (x, .4, -.45), (.50, 1.5, .72), m("steel"), bevel=.02); box(f"f{i}", (x, .4, -.05), (.44, 1.4, .07), m("sec"), bevel=0); box(f"e{i}", (x, -.36, -.45), (.32, .02, .46), m("glass"), bevel=0); cyl(f"a{i}", (x, -.1, .10), .07, .26, m("copper"), verts=10); cyl(f"c{i}", (x, -.2, -.86), .05, .2, m("copper"), verts=8); a[f"a{i}"] = Vector((x, -.1, .25))
    for s in (-1, 1): box(f"sd{s}", (s * 3.15, .6, -.62), (.12, 2.0, 1.2), m("brick"), bevel=.02)
    tube("bus", [(-3.0, -.42, -1.28), (3.0, -.42, -1.28)], .05, "copper"); return dict(cam=((.6, -11, 3.2), (0, 0, 1.75), 37), a=a)
def s_shell(i, s=1.0):
    """포탄(개략): 뾰족한 앞, 구리 띠"""
    r = empty("sh", (0, 0, 0)); lathe("s1", [(2.3, .02), (1.7, .20), (.9, .40), (.2, .49)], "brick", r, n=24); lathe("s0", [(2.42, .03), (2.0, .12)], "sec", r, n=16); lathe("s2", [(.2, .49), (-1.3, .50)], "brick", r, n=24); lathe("s3", [(-1.3, .515), (-1.55, .515)], "copper", r, n=24, caps=False); lathe("s4", [(-1.55, .49), (-2.0, .42)], "steel", r, n=24)
    for q in range(3): a = R(120 * q + i * 24); box(f"mk{q}", (-.4, math.cos(a) * .49, math.sin(a) * .49), (.9, .16, .04), m("expl"), r, rot=(a - R(90), 0, 0), bevel=0)
    upd(); return dict(cam=((2.2, -9, 1.2), (0, 0, 0), 38 * s), a=dict(nose=Vector((2.4, 0, 0)), tail=Vector((-2.0, 0, 0)), c=Vector((0, 0, 0))))
def gun(x, y, z, k=1.0, rot=0.0):
    """쏜 포(정체 모를 견인포 실루엣, 개략)"""
    r = empty("gn", (0, 0, 0)); [cyl(f"gw{s}", (0, s * .9, .6), .6, .22, m("burnt"), "Y", r, verts=16) for s in (-1, 1)]; box("gs", (.2, 0, 1.1), (.10, 1.7, 1.2), m("brick"), r); rod("gb", (-.8, 0, 1.0), (3.6, 0, 3.6), .11, "dark", r, r2=.08); [rod(f"gt{s}", (0, s * .3, .6), (-3.0, s * 1.2, .08), .09, "brick", r) for s in (-1, 1)]; r.location = (x, y, z); r.scale = (k,) * 3; r.rotation_euler[2] = rot; upd(); return r
def s_valley():
    """옆에서 본 넓은 들판: 왼쪽 산 너머에 쏜 포, 오른쪽 언덕에 레이더(크기 과장)"""
    n = 240; xs = np.linspace(-42, 42, n); ys = np.linspace(-14, 60, n); X, Y = np.meshgrid(xs, ys, indexing="ij"); f = lambda X, Y: 8.6 * np.exp(-((X + 4.6) / 3.7) ** 2) * (1 + .25 * np.sin(Y * .35)) * np.clip((Y + 4) / 5, 0, 1) + 2.2 * np.exp(-((X - 10) / 6) ** 2) + (SC.noise2(X * .5 + 40, Y * .5 + 40, 5) - .5) * 1.4 + (SC.noise2(X * 1.6 + 40, Y * 1.6 + 40, 6) - .5) * .5
    Z = f(X, Y); i = np.arange(n * n).reshape(n, n); o = mesh("land", np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist(), m("bag")); o.data.materials.append(m("brick")); o.data.materials.append(m("rock")); zq = Z[:-1, :-1].reshape(-1) + (SC.noise2(X * .9 + 40, Y * .9 + 40, 8)[:-1, :-1].reshape(-1) - .5) * 3; o.data.polygons.foreach_set("material_index", np.where(zq > 7.0, 2, np.where(zq < 3.4, 1, 0)).tolist()); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    h = lambda x, y: float(f(np.array([[x]]), np.array([[y]]))[0, 0]); k = radar(); k["root"].scale = (.62,) * 3; k["root"].location = (8.4, -1, h(8.4, -1) + .1); upd(); gun(-12.4, 0, h(-12.4, 0) + .1, .95); rn = random.Random(4)
    with Proto() as z: [cyl(f"pi{q}", (0, 0, .5 + q * .55), .75 - q * .17, .9, m("grass" if q % 2 else "brick"), verts=8, r2=.05) for q in range(4)]
    for q in range(90): x, y = rn.uniform(-26, 26), rn.uniform(3, 34); (abs(x - 8) > 5 or y > 6) and z.at((x, y, h(x, y) - .1), rn.uniform(0, 6), rn.uniform(.5, 1.0))
    return dict(cam=((-2.5, -42, 9), (-2.5, 0, 9.5), 31), a=dict(gun=Vector((-9.4, 0, h(-12.4, 0) + 3.6)), gun0=Vector((-12.4, 0, h(-12.4, 0) + 1)), face=k["face"].matrix_world.translation.copy(), hz=Vector((0, 9000, 9)), imp=Vector((14, -1, h(14, -1)))))
def s_k9():
    AB.camo = lambda *a, **k: m("brick"); old = AB.mat; AB.mat = by; k = AB.build_k9(); AB.mat = old; SC.terrain(flat=6, seed=5); tuft(5, 14, 2, 12, -9, -5); return dict(cam=((16.5, -13.0, 1.7), (3.0, 0, 3.3), 29), a={**KV(k, "muzzle", "tur"), "hz": Vector((-9000 * .72, 9000 * .69, 1.7))})
def s_range():
    """1칸 = 1km 들판을 비스듬히 내려다봄: 레이더 자리에서 40·60km 고리를 투영할 점"""
    n = 300; xs = np.linspace(-75, 75, n); ys = np.linspace(-12, 110, n); X, Y = np.meshgrid(xs, ys, indexing="ij"); fb = sum(SC.noise2(X * .07 * 2 ** q + 40, Y * .07 * 2 ** q + 40, 3 + q) / 2 ** (q + 1) for q in range(5)); Z = np.clip(fb - .42, 0, 1) * 26 * np.clip(np.hypot(X, Y) / 26, .12, 1); i = np.arange(n * n).reshape(n, n); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    o = mesh("land", np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), q.tolist(), m("brick")); [o.data.materials.append(m(c)) for c in ("grass", "rock", "glass")]; hh = Z[:-1, :-1].reshape(-1); rv = (np.abs(X + 8 * np.sin(Y / 11) - 14) < 1.5)[:-1, :-1].reshape(-1) & (hh < 4.5); o.data.polygons.foreach_set("material_index", np.where(rv, 3, np.where(hh > 7.5, 2, np.where(hh > 2.6, 1, 0))).tolist()); o.data.update()
    k = radar(); k["root"].scale = (.9,) * 3; k["root"].rotation_euler[2] = R(-62); k["root"].location = (0, 1, .3); upd(); a = {f"{r}_{j}": Vector((r * math.sin(R(-66 + j * 6)), r * math.cos(R(-66 + j * 6)), 2.2)) for r in (40, 60) for j in range(23)}; a.update(hz=Vector((0, 9000, 40)), c=Vector((0, 0, 1)), top=Vector((0, 0, 6))); return dict(cam=((0, -34, 40), (0, 26, 4), 27), a=a)
SHOTS = {"hill": s_hill, "face": s_face, "row": s_row, "valley": s_valley, "k9": s_k9, "range": s_range, **{f"mod{i:02d}": (lambda q=i: s_mod(q)) for i in range(16)}, **{f"sh{i}": (lambda q=i: s_shell(q)) for i in range(5)}, "shs": lambda: s_shell(0, .28)}
if __name__ == "__main__": main(SHOTS, 40)
