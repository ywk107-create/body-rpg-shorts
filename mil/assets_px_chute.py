"""MD118 낙하산 3D: 엎드린 강하병(펄럭임 반복)·펴지는 낙하산(68장)·매달린 강하병·들판. 특정 장비가 아닌 개략 형상, 표식 없음.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_chute.py <dive|dside|open|drop|wide|far|field> out/MD118/px3 [장 번호,…]"""
from assets_px_people import *
import assets_px_people as Q
JUMP = dict(hat="jump", hatc="helm", hand="glove", bot="uni", top="uni", hem=.05); GEAR = ("harness", "chute", "belt", "reserve", "goggle"); PRONE = T3(-.95, 0, 0) @ E(0, 90, 0)
def dive_pose(f, k=1.0, wide=0):
    s = lambda a, p=0: k * math.sin(6.2832 * (f * a) + p)
    P = dict(chest=(-13, 0, 0), hip=(-8, 0, 0), head=(-44, 3 * s(1), 2 * s(1, 1)), hl=(-.12 + .035 * s(2), .60, 1.62 + .03 * s(1, 2)), hr=(-.12 + .035 * s(2, 1.7), -.60, 1.62 + .03 * s(1, .4)), el=(-.4, .9, -.35), er=(-.4, -.9, -.35), fl=(-.40 + .035 * s(2, .8), .30, .27 + .02 * s(1)), fr=(-.40 + .035 * s(2, 2.6), -.30, .27 + .02 * s(1, 3)), kl=(1, .5, 0), kr=(1, -.5, 0), tl=(35, 0), tr=(35, 0), gl=(-.1, .35, 1), gr=(-.1, -.35, 1), pl=(-1, 0, 0), pr=(-1, 0, 0), thumb=(0, 0), grip=.12)
    if wide: P.update(head=(-64, 3 * s(1), 2 * s(1, 1)), hl=(-.16 + .035 * s(2), .80, 1.56 + .03 * s(1, 2)), hr=(-.20 + .035 * s(2, 1.7), -.80, 1.56 + .03 * s(1, .4)))
    return pose(**P)
def s_dive():
    def b(f, i): q = person("d", dive_pose(f, 1.0, 1), JUMP, GEAR, M=E(0, 0, 0) @ E(3 * math.sin(6.2832 * f), 4) @ PRONE, res=.010, wind=.5 * math.sin(6.2832 * f * 3)); return dict(a=dict(head=q["head"], belly=q["pel"], hand=q["hr"]))
    return loop(16, b, ((4.3, -1.5, .7), (.1, 0, -.04), 37))
def s_dside():
    def b(f, i): q = person("d", dive_pose(f), JUMP, GEAR, M=E(0, -2) @ PRONE, res=.010, wind=.5 * math.sin(6.2832 * f * 3)); return dict(a=dict(chest=q["chest"], belly=q["pel"], knee=q["kneR"], head=q["head"]))
    return loop(16, b, ((.25, -5.6, -.75), (.0, 0, -.62), 52))

def canopy(u, apex, Rm=2.5, H=1.75, kind=0, ph=0.0, axis=None, n=24, rr=11, seed=3, name="cp", lines=None, lr=.011, tilt=(0, 0), L=3.5):
    """u=0 길게 풀린 천 → 1 활짝(1 넘으면 넘침). lines=[줄이 모이는 점 2개]. kind 1 = 네모에 가까운 넓은 덮개"""
    M = T3(*apex) @ E(*tilt); rn = np.random.default_rng(seed); sub = 5; e3 = lambda x: x * x * (3 - 2 * x); skirt = []
    def pt(s, th, g):                                                          # s=0 꼭대기 → 1 자락, g=솔기에서 떨어진 정도 0~1
        us = min(1.0, max(0, u * 1.75 - .75 * s)); e = e3(us) + max(0, u - 1) * s; a = R(4 + (92 if kind == 0 else 84) * s); rf = Rm * math.sin(a) * (1 - .10 * (1 - g) * s ** .7) * (1 + (.12 * math.cos(4 * th) * s ** 2 if kind else 0)); zf = H * math.cos(a) + (-.22 * s * (.5 - .5 * math.cos(4 * th)) if kind else 0)
        w = (1 - e) * (.5 + .5 * s); q = float(vn(np.array([math.cos(th) * 2.4 + 5, math.sin(th) * 2.4 + 5, s * 5 + ph * 3 + 3]))) - .5; rs = .07 + .16 * s + .22 * q; brea = .05 * math.sin(ph * 6.2832 * 2 + th * 2) * s ** 3 * min(1, u) + .04 * math.sin(ph * 6.2832 * 3 + th * 5) * s ** 4
        r = max(.02, rs * (1 - e) + rf * e + brea + .35 * w * q * min(1, u * 3)); z = -L * s * (1 - e3(min(1, u))) + (zf - H) * e3(min(1, u)); sw = (1 - min(1, u)) * .20 * math.sin(s * 5 - ph * 12.566); return M @ V((r * math.cos(th) + sw, r * math.sin(th), z))
    for p in range(n):
        vs, fs = [], []
        for i in range(rr + 1):
            for j in range(sub + 1): g = math.sin(math.pi * j / sub); vs.append(pt(i / rr, 6.2832 * (p + j / sub) / n, g))
        for i in range(rr):
            for j in range(sub): a = i * (sub + 1) + j; fs.append((a, a + 1, a + sub + 2, a + sub + 1))
        o = mesh(f"{name}{p}", vs, fs, "canopy" if p % 2 else "canopy2", True); skirt.append(vs[rr * (sub + 1)])
    if lines:
        for p in range(n): q = lines[0] if skirt[p].y > V(apex).y else lines[1]; rod(f"{name}l{p}", skirt[p], q, lr, "web", verts=4)
    return dict(top=M @ V((0, 0, 0)), skL=min(skirt, key=lambda v: v.x), skR=max(skirt, key=lambda v: v.x), skirt=skirt)

def hang_pose(f=0.0, k=1.0):
    s = lambda a, p=0: k * math.sin(6.2832 * f * a + p)
    return pose(chest=(-2, 0, 0), hip=(4, 0, 0), head=(6 + 4 * s(1), 0, 8 * s(1, 1)), hl=(.12, .50, 1.80), hr=(.12, -.50, 1.80), el=(.3, 1, -.1), er=(.3, -1, -.1), gl=(-.1, 0, 1), gr=(-.1, 0, 1), pl=(0, 1, 0), pr=(0, -1, 0), thumb=(0, 0), grip=.95, fl=(.10 + .03 * s(1), .075, .12), fr=(.05 + .03 * s(1, .6), -.075, .10), tl=(24, 4), tr=(24, 4), kl=(1, 0, 0), kr=(1, 0, 0))
def lerpose(a, b, u):
    o = {}
    for k in a: x, y = a[k], b[k]; o[k] = tuple(p + (q - p) * u for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * u
    return o
def trooper(M, f, k=1.0, res=.012, gear=("harness", "belt", "reserve", "goggle"), p=None, back=0.0):
    q = person("t", p or hang_pose(f, k), JUMP, gear, M=M, res=res, wind=.3 * math.sin(6.2832 * f)); r = []
    for s, h in ((1, "shoL"), (-1, "shoR")): a = q[h] + (M.to_3x3() @ V((-.02, -s * .05, .04))); b = (M @ V((0, s * .17, 2.05))).lerp(q["Mc"] @ V((-.30, s * .10, .30)) + V((0, 0, .25)), back); h_ = q["hl" if s > 0 else "hr"]; g_ = (q["Mc"] @ V((-.10, s * .10, .33))).lerp(h_, 1 - back); rod(f"ris{s}", q["Mc"] @ V((-.10, s * .10, .33)) if back > .5 else a, g_, .018, "khaki"); rod(f"rit{s}", g_, b, .018, "khaki"); r.append(b)
    return q, r
def s_open():
    """0~20장: 천이 풀려 길게 뻗음 → 20~52장: 꼭대기부터 부풀어 활짝 → 넘쳤다 숨쉬듯 흔들림(12장/초 슬로 모션)"""
    def b(f, i):
        tu = ease((i - 6) / 26); st = ease(i / 18); u = 0 if i < 14 else float(np.interp(i, (14, 24, 34, 44, 50, 56, 67), (0, .16, .42, .80, 1.08, .97, 1.0))); ph = i / 20
        body = T3(0, 0, -.2 * 0) @ E(0, 90 * (1 - tu)) @ T3(0, 0, -1.15); q, r = trooper(body, i / 24, 1, .012, ("harness", "belt", "reserve", "goggle", "chute") if i < 8 else ("harness", "belt", "reserve", "goggle"), lerpose({**dive_pose(i / 16), "grip": .5}, hang_pose(i / 24), ease((i - 10) / 18)), 1 - ease((i - 8) / 18))
        c = (r[0] + r[1]) / 2; H = 1.75; top = 2.5 + 3.5 * (1 - ease(u * 1.1)) + H * ease(u * 1.1); up = V((-.22 * (1 - tu), 0, 1)).normalized(); ap = c + up * (.55 + (top - .55) * st); cp = canopy(max(0, u), ap, ph=ph, lines=r, tilt=(0, -12 * (1 - tu)), lr=.012, L=.3 + 3.2 * st)
        z = ease((i - 2) / 40); cam = tuple(V((2.3, -5.4, .3)).lerp(V((5.0, -13.0, -.9)), z)); tg = tuple(V((-.1, 0, .25)).lerp(V((0, 0, 1.75)), z)); return dict(cam=(cam, tg, 44 - 6.0 * z), a=dict(sk=cp["skR"], skl=cp["skL"], top=cp["top"], body=q["chest"]))
    return loop(68, b, ((5.0, -13.0, -.9), (0, 0, 1.75), 38))
def hang(kind, n, cam, Rm=2.5, sway=4.0, ln=2.5, res=.012, lr=.011, **k):
    def b(f, i):
        a = sway * math.sin(6.2832 * f); piv = T3(0, 0, 4) @ E(a * .3, a) @ T3(0, 0, -4); q, r = trooper(piv @ T3(0, 0, -1.15) @ E(0, 0, 0), f, 1, res); H = 1.75 if not kind else 1.5; cp = canopy(1.0, piv @ V((0, 0, .9 + ln + H)), Rm, H, kind, f, lines=r, tilt=(a * .3, a, 0), lr=lr); old = {f"o{j}": piv @ V((2.5 * math.cos(j * .3927), 2.5 * math.sin(j * .3927), .9 + ln + .1)) for j in range(16)}
        return dict(a=dict(sk=cp["skR"], skl=cp["skL"], top=cp["top"], body=q["chest"], foot=q["ankR"], **old))
    return loop(n, b, cam, **k)
def plots(seed=5):
    """하늘에서 내려다본 들판: 밭 조각(고랑)·논둑·나무 덤불·숲"""
    rn = random.Random(seed); S.terrain(0.01, seed).scale = (9, 9, 1.0)
    y = -40
    while y < 420:
        h = rn.uniform(13, 24) * (1 + (y + 40) / 260); x = -260 + rn.uniform(0, 20)
        while x < 260:
            w = rn.uniform(18, 42) * (1 + (y + 40) / 400); c = rn.choice(("grass", "uni2", "soil", "khaki", "uni", "grass"))
            if c != "soil":
                n = int(w / 1.6); vs, fs = [], []
                for i in range(n + 1): X = x + .8 + (w - 1.6) * i / n; zz = .55 + .16 * (i % 2); vs += [(X + (y * .12), y + .8, zz), (X + ((y + h) * .12), y + h - .8, zz)]
                fs = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]; mesh(f"pl{x:.0f}_{y:.0f}", vs, fs, c)
            if rn.random() < .75:
                for q in range(rn.randrange(4, 14)): S.rock(x + (y * .12) + rn.uniform(0, w), y + rn.uniform(-.8, .8), rn.uniform(1.0, 2.8), int(x * 7 + y * 13 + q) % 99999, .4, "grass")
            x += w
        y += h
def s_field(): plots(); return dict(cam=((0, -75, 30), (0, 60, 9.0), 34), a=dict(hz=V((0, 90000, 30))))
def s_field2(): plots(9); return dict(cam=((0, -60, 13), (0, 60, 3.0), 34), a=dict(hz=V((0, 90000, 13))))
SHOTS = dict(field2=s_field2, dive=s_dive, dside=s_dside, open=s_open, field=s_field, drop=lambda: hang(0, 24, ((4.4, -13.4, .2), (0, 0, 1.75), 38)), wide=lambda: hang(1, 24, ((5.2, -14.6, -1.0), (0, 0, 1.8), 38), 2.5 * 1.13, 1.3), far=lambda: hang(0, 12, ((6, -44, 3), (0, 0, 2), 43), res=.03, lr=.03))
if __name__ == "__main__": main(SHOTS)
