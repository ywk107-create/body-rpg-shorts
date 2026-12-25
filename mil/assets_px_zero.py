"""MD133 영점사격 3D: 맑은 낮 사격장(흙 사선·번호 말뚝·표적대·흙둑·나무), 캐릭터형 사수 엎드려쏴, 표적지 가까이, 소총 조준구 가까이.
총·사격장은 개략 그림(특정 부대 시설 아님). 사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_zero.py <샷,…> out/MD133/px3"""
from assets_px_people import *
from assets_px_rifle import k2

def tufts_(x, y, h, seed, n=8):
    rn = random.Random(seed)
    for k in range(n):
        a = rn.uniform(0, 6.28); hh = h * rn.uniform(.5, 1); o = cyl(f"gr{seed}_{k}", (x + rn.uniform(-.2, .2) * h * 1.6, y + rn.uniform(-.2, .2) * h, hh / 2), .030 * h + .006, hh, m("uni"), "Z", None, verts=4, r2=.002); o.rotation_euler = (rn.uniform(-.4, .4), rn.uniform(-.4, .4), a)

def target(x, y, s=1.0, name="tg"):
    """표적지(개략): 나무 다리 + 흰 판 + 눈금 + 가운데 검은 표. -X를 보고 선다"""
    for k in (-1, 1): bx(f"{name}p{k}", T3(x + .05, y + k * .36 * s, .55 * s), (.035 * s, .035 * s, .55 * s), "wood", .008)
    bx(name + "bd", T3(x, y, 1.20 * s), (.03 * s, .46 * s, .46 * s), "cream", .012); bx(name + "c", T3(x - .035 * s, y, 1.20 * s), (.006, .10 * s, .10 * s), "eye", .002)
    for k in range(-3, 4):
        if k: bx(f"{name}v{k}", T3(x - .033 * s, y + k * .12 * s, 1.20 * s), (.002, .003 * s, .40 * s), "web", 0); bx(f"{name}h{k}", T3(x - .033 * s, y, 1.20 * s + k * .12 * s), (.002, .40 * s, .003 * s), "web", 0)
    return V((x - .045 * s, y, 1.20 * s))

def rangefield(tx=9.0, lanes=(0, 2.0, -2.0), ts=1.0, posts=True):
    S.terrain(flat=14, seed=21); a = [target(tx, y, ts, f"tg{i}") for i, y in enumerate(lanes)]
    for y in (-3.0, -1.0, 1.0, 3.0) if posts else ():
        for x in (.8, 3.5, 6.2): rod(f"st{x}{y}", (x, y, 0), (x, y, .34), .035, "cream"); ball_ = cyl(f"sc{x}{y}", (x, y, .34), .045, .04, m("red"), "Z", None, verts=10)
    rn = random.Random(5)
    for i in range(46): x = tx + 2.6 + rn.uniform(-.5, .8); y = -8 + i * .36; S.rock(x, y, rn.uniform(.45, .95), 200 + i, rn.uniform(-.1, .2), "bag")      # 흙둑
    for i in range(70): tufts_(rn.uniform(-4, tx + 1), rn.uniform(-7, 7), rn.uniform(.10, .22), 500 + i)
    for i in range(34):
        x, y = tx + rn.uniform(5, 14), rn.uniform(-16, 16); h = rn.uniform(1.8, 3.4); rod(f"tr{i}", (x, y, 0), (x, y, h * .4), .10, "wood")
        for q in range(3): cyl(f"tl{i}{q}", (x, y, h * (.40 + q * .22)), h * (.30 - q * .07), h * .34, m("uni2" if q % 2 else "uni"), "Z", None, verts=9, r2=.03)
    return a

def shooter(M):
    P_ = pose(pel=(0, 0, .17), hip=(80, 0, 0), chest=(-14, 0, 0), head=(-62, 0, 0), fl=(-.84, .22, .10), fr=(-.84, -.24, .10), kl=(0, 1, 0), kr=(0, -1, 0), tl=(70, 20), tr=(70, 20), hl=(.92, .06, .30), hr=(.66, -.10, .26), el=(0, .6, -1), er=(0, -.8, -1))
    r = person("s", P_, dict(hat="helm", hatc="helm"), ("belt",), M); d = r["hl"] - r["hr"]; m_ = d.to_track_quat("X", "Z").to_matrix().to_4x4(); m_.translation = r["hr"] + V((0, 0, .03)); rifle(m_, "erf")
    mz = m_ @ V((.70, 0, .055)); sight = m_ @ V((.10, 0, .14)); return mz, sight, r

SUN_ = (.75, -.35, .72)
def s_hero():
    rangefield(14.0, (), 1.0, False); mz, sg, r = shooter(T3(0, 0, 0)); bx("mat", T3(.05, 0, .012), (.95, .52, .012), "khaki", .006); rn = random.Random(8)
    for i in range(16):
        x, y = rn.uniform(-15, -8), rn.uniform(-3, 14); h = rn.uniform(1.6, 3.0); rod(f"bt{i}", (x, y, 0), (x, y, h * .4), .10, "wood")
        for q in range(3): cyl(f"bl{i}{q}", (x, y, h * (.40 + q * .22)), h * (.30 - q * .07), h * .34, m("uni2" if q % 2 else "uni"), "Z", None, verts=9, r2=.03)
    for i in range(14): S.rock(-6.5 + rn.uniform(-.4, .4), -4 + i * .9, rn.uniform(.3, .6), 400 + i, rn.uniform(-.1, .15), "bag")
    for i, y in enumerate((-1.1, 1.1)):
        for x in (-1.4, .9): rod(f"st{x}{y}", (x, y, 0), (x, y, .30), .03, "cream"); cyl(f"sc{x}{y}", (x, y, .30), .04, .035, m("red"), "Z", None, verts=10)
    return dict(cam=((3.5, -3.1, 1.30), (.10, 0, .72), 48), sun=(.45, -.8, .7), a=dict(muz=mz, sight=sg, hz=V((-90000, 80000, 1.30))))
def s_side():
    t = rangefield(2.85, (0,), .40, False); mz, sg, r = shooter(T3(0, 0, 0)); bx("mat", T3(.05, 0, .012), (.95, .52, .012), "khaki", .006)
    return dict(cam=((1.35, -19.0, 2.0), (1.35, 0, 1.25), 80), sun=SUN_, a=dict(tg=t[0], muz=mz, sight=sg, hz=V((1.35, 90000, 2.0))))
def s_target():
    S.terrain(flat=14, seed=23); t = target(0, 0, 1.0); rn = random.Random(9)
    for i in range(30): S.rock(2.4 + rn.uniform(-.3, .6), -5 + i * .36, rn.uniform(.4, .8), 300 + i, rn.uniform(-.1, .2), "bag")
    for i in range(60): tufts_(rn.uniform(-2.5, 1.5), rn.uniform(-2.5, 2.5), rn.uniform(.10, .2), 600 + i)
    q = {f"p{i}": t + V((0, dy, dz)) for i, (dy, dz) in enumerate(((0, 0), (.24, 0), (0, .24), (-.24, -.24), (.24, .24)))}
    return dict(cam=((-3.6, 0, 1.45), (0, 0, 1.12), 56), sun=(-.55, -.55, .65), a=dict(c=t, hz=V((90000, 0, 1.45)), **q))
def s_sight():
    k2(); upd_ = bpy.context.view_layer.update; upd_()
    a = dict(front=V((4.06, -.2, 1.10)), rear=V((-.77, -.2, .93)), muz=V((5.35, -.2, .22)), grip=V((-.75, -.2, -.6)), stock=V((-3.7, -.2, -.2)))
    return dict(cam=((.9, -40, 1.0), (.9, 0, .05), 66), sun=(.55, -.6, .65), a=a)
SHOTS = dict(hero=s_hero, side=s_side, target=s_target, sight=s_sight)
if __name__ == "__main__": main(SHOTS)
