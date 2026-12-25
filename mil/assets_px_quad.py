"""MD143 드론이 제자리에 떠 있는 원리 3D(상표 없는 카메라 드론·개략): 프로펠러 도는 방향, 몸통이 도는 힘, 바람, 기울기 센서, 공기 압력, 위성·아래 카메라.
샷: a(팽이처럼 돌며 균형을 잃음 27) b(위에서: 2개씩 반대 24) c(모두 한쪽 → 몸통이 반대로 46) d(2개를 뒤집자 화살표가 부딪혀 사라지고 멈춤 48) e(대각선 짝 38) f(바람에 밀림 43) g(기울기 센서 54) h(공기 압력으로 높이 46) i(위성+카메라로 자리 50) j(드는 힘=중력, 첫 장면 자리로 50)
색: 주황 = 위에서 볼 때 시계 반대 방향, 파랑 = 시계 방향. 같은 색끼리 대각선. 몸통은 프로펠러와 반대로 돈다
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_quad.py 샷,샷 out/MD143/px3 [장번호]"""
from assets_px_people import *
import assets_px_land as LD
from assets_px_ramen import Grp, tube, lathe, ball
from px_tank_mat import TM
S.M.update({k: c for k, (c, _) in TM.items()}); I4 = Matrix.Identity(4); pi = math.pi
HZ = lambda cam: (lambda a, b: V((a.x + (b.x - a.x) * 9000, a.y + (b.y - a.y) * 9000, a.z)))(V(cam[0]), V(cam[1]))
MOT = ((.25, .40, .035), (.25, -.40, .035), (-.27, .34, .085), (-.27, -.34, .085))              # 앞왼·앞오·뒤왼·뒤오(앞 = +X). 0·3과 1·2가 대각선 짝
RP = .225

# ---------------- 드론 ----------------
def shell(top=True):
    """몸통·팔·눈 감지기·짐벌 카메라·다리"""
    M = T3(0, 0, .03); body = lambda p: smin(rbox(p, M, (.205, .088, .052), .045), rbox(p, M @ T3(.03, 0, .030), (.145, .070, .040), .035), .03)
    seam = lambda p: .0035 * (np.abs(p[..., 2] - .032) < .004) + .003 * (np.abs(p[..., 0] + .07) < .004) * (p[..., 2] > .05)
    if top: nets("bd", lambda p: body(p) + seam(p), (-.23, -.12, -.05), (.23, .12, .12), "xwh", .0062)
    else:
        nets("bd", lambda p: np.maximum(np.maximum(body(p), -(body(p) + .012)), p[..., 2] - .045), (-.23, -.12, -.05), (.23, .12, .12), "xwh", .0060); bx("pcb", T3(0, 0, .030), (.175, .068, .005), "rice2", .002)
        for i, (x, y, a, b, h, c) in enumerate(((-.10, .02, .035, .030, .012, "gun"), (-.11, -.04, .022, .014, .009, "gun"), (.115, .035, .020, .018, .010, "gun"), (.12, -.035, .026, .012, .012, "steel"), (-.03, .048, .018, .010, .008, "steel"), (-.02, -.05, .022, .009, .010, "copper"))): bx(f"ic{i}", T3(x, y, .035 + h), (a, b, h), c, .002); [rod(f"ip{i}{k}{s}", (x - a + (k + .5) * a / 3, y + s * b, .038), (x - a + (k + .5) * a / 3, y + s * (b + .007), .036), .0018, "brass", None, 5) for k in range(6) for s in (-1, 1)]
        for k in range(7): tube(f"tr{k}", [(.045, -.022 + k * .007, .0362), (.075 + .004 * k, -.022 + k * .007, .0362), (.09, -.045 + k * .015, .0362), (.16, -.045 + k * .015, .0362)], .0016, "brass", 4)
    for i, (x, y, z) in enumerate(MOT):
        f, s = x > 0, 1 if y > 0 else -1; a = np.array((.135 if f else -.145, .066 * s, .012 if f else .058)); b = np.array((x, y, z - .035)); mid = (a + b) / 2 + np.array((.012 if f else -.02, 0, .012))
        nets(f"ar{i}", lambda p: smin(cone(p, a, mid, .026, .021), cone(p, mid, b, .021, .024), .012), np.minimum(a, b) - .05, np.maximum(a, b) + .05, "xwh", .0065); rod(f"mt{i}", (x, y, z - .060), (x, y, z - .012), .036, "xgr", .034, 20); rod(f"mu{i}", (x, y, z - .012), (x, y, z), .030, "gun", .026, 20); rod(f"mr{i}", (x, y, z - .040), (x, y, z - .034), .0375, "gun", None, 20)
        if f: nets(f"lg{i}", lambda p: cone(p, b - np.array((0, 0, .02)), b + np.array((.012, 0, -.135)), .017, .012), b - .17, b + .06, "xgr", .007); ball(f"ld{i}", (x + .032, y, z - .055), .010, "red")
        else: ball(f"ld{i}", (x - .034, y, z - .045), .011, "comb")
    for s in (-1, 1):                                                                       # 개구리 눈 같은 앞 감지기
        ball(f"ey{s}", (.178, .058 * s, .083), .026, "xgr", 16, 10); ball(f"el{s}", (.196, .060 * s, .087), .0165, "gun", 14, 8); ball(f"eg{s}", (.209, .062 * s, .093), .0055, "ice", 8, 6)
    bx("gb", T3(.205, 0, -.018), (.018, .050, .014), "xgr", .006); [rod(f"ga{s}", (.215, .046 * s, -.012), (.222, .046 * s, -.060), .008, "xgr") for s in (-1, 1)]; nets("gc", lambda p: rbox(p, T3(.222, 0, -.055), (.028, .034, .030), .014), (.17, -.06, -.11), (.28, .06, 0), "gun", .0055); rod("gl", (.248, 0, -.055), (.262, 0, -.055), .021, "xgr", None, 20); rod("gm", (.258, 0, -.055), (.265, 0, -.055), .015, "ice", None, 16)
    if top: bx("bt", T3(-.10, 0, .096 if False else .0815), (.070, .050, .0035), "xgr", .003); [ball(f"bl{k}", (-.055, -.024 + k * .016, .087), .0045, "rice2" if k < 3 else "xgr", 8, 5) for k in range(4)]; [bx(f"vn{k}", T3(.03 + k * .018, 0, .1015), (.004, .030, .002), "gun", 0) for k in range(4)]
class Quad:
    def __init__(s, top=True, k=1.0):
        s.k = k
        with Grp() as s.b: shell(top)
        s.p = []
        for i, m_ in enumerate(MOT):
            r = {}
            for c in ("xor", "xbl"):
                with Grp() as g:
                    rod(f"hb{i}{c}", (0, 0, 0), (0, 0, .018), .021, "gun", .015, 14); d = 1 if c == "xor" else -1
                    for q in (0, 1):                                                         # 넓게 번진 날개(도는 모습)
                        n = 9; vs = [(rr * math.cos(q * pi + d * a), rr * math.sin(q * pi + d * a), .013 + .016 * (1 - j / n) * (rr / RP)) for rr in (.018, .09, .16, RP) for j, a in enumerate(np.linspace(0, 1.05, n))]; mesh(f"bl{i}{c}{q}", vs, [(e * n + j, e * n + j + 1, (e + 1) * n + j + 1, (e + 1) * n + j) for e in range(3) for j in range(n - 1)], c)
                    tube(f"rg{i}{c}", [(RP * math.cos(a), RP * math.sin(a), .014) for a in np.linspace(0, 2 * pi, 41)], .0042, c, 5)
                r[c] = g
            with Grp() as g2: s.arc(f"aw{i}", .165, .10, .0135, "xor", 1)
            with Grp() as g3: s.arc(f"ab{i}", .165, .10, .0135, "xbl", -1)
            s.p.append((r, {"xor": g2, "xbl": g3}))
    @staticmethod
    def arc(nm, R_, z, w, c, d, a0=0.0, sp=4.3, hd=2.6):
        """한 방향으로 도는 화살표(d=1 시계 반대)"""
        a = np.linspace(0, sp, 26) * d + a0; tube(nm, [(R_ * math.cos(q), R_ * math.sin(q), z) for q in a], w, c, 8); e = a[-1]; t_ = V((-math.sin(e) * d, math.cos(e) * d, 0)); b = V((R_ * math.cos(e), R_ * math.sin(e), z)); rod(nm + "h", b - t_ * w * .5, b + t_ * w * 5.2, w * hd, c, .0005, 12)
    def set(s, M, i, cols=("xor", "xbl", "xbl", "xor"), ar=False, sp=(1, 1, 1, 1), az=1.0):
        """M=자리, i=장 번호, cols=프로펠러마다 색(방향), ar=화살표 보이기, sp=빠르기"""
        M = M @ Matrix.Scale(s.k, 4); s.b.set(M)
        for j, (r, a) in enumerate(s.p):
            d = 1 if cols[j] == "xor" else -1; P_ = M @ T3(*MOT[j])
            for c, g in r.items(): g.show(c == cols[j]); g.set(P_ @ E(0, 0, d * (i * 71 * sp[j] + 40 * j)))
            for c, g in a.items(): g.show(ar and c == cols[j]); g.set(P_ @ E(0, 0, d * (i * 15 + 60 * j)) @ Matrix.Scale(az, 4))
        return lambda *v: M @ V(v)

# ---------------- 들판·조종하는 병사·착륙판 ----------------
def pad(x=0, y=0, k=1.0):
    lathe("pd", T3(x, y, .02) @ Matrix.Scale(k, 4), [(.001, .022), (.62, .022), (.66, .014), (.67, 0)], "xgr", 48); lathe("pd1", T3(x, y, .02) @ Matrix.Scale(k, 4), [(.44, .0245), (.445, .027), (.53, .027), (.535, .0245)], "cream", 48); lathe("pd2", T3(x, y, .02) @ Matrix.Scale(k, 4), [(.001, .027), (.13, .027), (.135, .0245)], "cream", 30)
    for a in range(8): q = a * pi / 4 + .2; rod(f"pg{a}", (x + .60 * k * math.cos(q), y + .60 * k * math.sin(q), .04), (x + .60 * k * math.cos(q), y + .60 * k * math.sin(q), .062), .016, "steel", None, 10)
def field(seed=6, n=420):
    LD.ground(lambda x, y: .10 * (LD.fb(np.asarray(x) * .5, np.asarray(y) * .5, 3) - .5) * np.clip((np.hypot(x, y) - 1.0) / 2, 0, 1), (-60, 60), (-9, 130), "rice2"); rn = random.Random(seed)
    P_ = [(x, y, .0) for x, y in ((rn.uniform(-6, 6), rn.uniform(-3.2, 9)) for _ in range(n)) if math.hypot(x, y) > .78]; LD.tufts("tf", P_[::2], .15, "uni", 7, seed); LD.tufts("tg", P_[1::2], .11, "rice", 7, seed + 1)
    for i, (x, y, h) in enumerate(((-6.5, 13, 5.2), (-4.2, 15, 6.2), (-1.6, 17, 5.6), (1.9, 16, 6.4), (4.4, 14, 5.4), (6.8, 13, 6.0), (.2, 20, 6.6))): LD.pine(x, y, 0, h, 20 + i, "canopy2")
    for i in range(13): rod(f"fp{i}", (-6 + i, 7.5, -.1), (-6 + i, 7.5, .85), .055, "wood"); [rod(f"fr{i}{z}", (-6 + i, 7.5, z), (-5 + i, 7.5, z + .02), .035, "wood") for z in (.38, .70)]
    [S.rock(rn.choice((-1, 1)) * rn.uniform(1.0, 2.6), rn.uniform(-1.2, 4), rn.uniform(.07, .16), 60 + i) for i in range(8)]
def pilot(t, up=0.0, M=None, look=0.0, sh=0.0):
    """조종기를 든 병사. up=놀라 두 손 들기 0~1"""
    w = math.sin(t * 9) * sh; k = pose(chest=(3 - 9 * up, 3 * w, 0), head=(-6 - 8 * up, 4 * w, look), hl=(.32, .13 + .34 * up, 1.10 + .40 * up + .03 * w), hr=(.32, -.13 - .34 * up, 1.10 + .40 * up - .03 * w), el=(-.4, 1, -.6), er=(-.4, -1, -.6), gl=(1, 0, .2), gr=(1, 0, .2)); q = person("p", k, dict(hat="cap"), (), M=M or T3(-.95, 4.9, 0) @ E(0, 0, -82)); m_ = (q["hl"] + q["hr"]) / 2 if up < .4 else q["hr"]
    R_ = T3(*(m_ + V((.01, -.05, .05)))) @ E(-28, 0, 12); bx("rc", R_, (.15, .075, .028), "xgr", .014); bx("rs", R_ @ T3(0, .02, .030), (.075, .040, .004), "screen", .002)
    for s in (-1, 1): rod(f"rt{s}", R_ @ V((s * .11, 0, .025)), R_ @ V((s * .11, 0, .058)), .010, "gun", .014, 10); rod(f"ra{s}", R_ @ V((s * .12, .07, 0)), R_ @ V((s * .15, .21, .05)), .010, "gun", .012, 8)
    return q
def home(x, y, z, k=1.0, c="mustard"):
    """제자리 표시: 떠 있는 점선 고리 + 착륙판까지 점선"""
    for j in range(16): a = np.linspace(0, .24, 5) + j * pi / 8; tube(f"hm{j}", [(x + .62 * k * math.cos(q), y + .62 * k * math.sin(q) , z) for q in a], .016, c, 6)
def bar(nm, a, b, r, c, hd=2.3):
    """굵은 화살표"""
    a, b = V(a), V(b); d = b - a
    if d.length < .05: return
    n = d.normalized(); h = min(d.length * .5, r * 4.2); rod(nm, a, b - n * h, r, c, None, 16); rod(nm + "h", b - n * h, b, r * hd, c, .001, 18)
F = E(0, 0, -90)                                                                            # 앞(카메라)이 화면 앞쪽(-Y)을 보게

# ---------------- 샷 ----------------
CA = ((.0, -3.60, 2.80), (.02, 0, 1.74), 45); HA = 1.50
def posA(t): return T3(.05 * math.sin(t * 7), .05 * math.cos(t * 5), HA + .06 * math.sin(t * 9)) @ E(9 * math.sin(t * 8.5 + .6) + 5, 17 * math.cos(t * 7.3), 0) @ E(0, 0, -90 + 330 * t + 60)
def s_a(n=27):
    """팽이처럼 핑그르르 돌며 균형을 잃는다. 뒤에서 병사가 놀란다"""
    field(); pad(); Q_ = Quad(k=1.12)
    def b(p, i): t = i / 12; P_ = Q_.set(posA(t), i, ("xor",) * 4); q = pilot(t, ease(.3 + t * 2), sh=1, look=8); return dict(a=dict(c=P_(0, 0, .05), head=q["head"], m0=P_(*MOT[0])))
    return loop(n, b, CA, a=dict(hz=HZ(CA)))
CT = ((.0, -2.15, 4.55), (.0, .13, 1.40), 44)
def top_(): field(n=700); pad(); return Quad(k=1.08)
def s_b(n=24):
    """위에서: 프로펠러가 두 개씩 주황·파랑, 화살표가 서로 반대"""
    Q_ = top_()
    def b(p, i): t = i / 12; P_ = Q_.set(T3(0, 0, 1.45 + .02 * math.sin(t * 4)) @ E(2 * math.sin(t * 3), 2 * math.cos(t * 3.7), 0) @ E(0, 0, -90 + 5 * math.sin(t * 2)), i, ar=t > .25, az=1 + .3 * math.exp(-5 * max(0, t - .25)) * math.cos(14 * max(0, t - .25)) * (t > .25)); return dict(a={f"m{j}": P_(MOT[j][0], MOT[j][1], .12) for j in range(4)} | dict(c=P_(0, 0, .05)))
    return loop(n, b, CT, a=dict(hz=HZ(CT)))
def yaw_c(t): u = max(0, t - 1.0); return -min(u, 1.2) ** 2 * 120 - max(0, u - 1.2) * 288       # 위에서 볼 때 시계 방향(프로펠러와 반대)
def s_c(n=46):
    """파란 두 개까지 주황 방향으로 바뀐다 → 몸통이 반대쪽으로 돌기 시작해 점점 빨라진다"""
    Q_ = top_(); g = []
    with Grp() as g_: Quad.arc("by", .78, 0, .034, "red", -1, 0, 4.9, 2.4)
    def b(p, i):
        t = i / 12; al = t > .55; y = yaw_c(t); k = ease((t - 1.0) / .5); w = ease((t - 2.6) / .3)
        P_ = Q_.set(T3(.10 * w * math.sin(t * 11), 0, 1.45) @ E(3 * k * math.sin(t * 9) + 7 * w * math.sin(t * 13), 3 * k * math.cos(t * 9) + 9 * w, 0) @ E(0, 0, -90 + y), i, ("xor",) * 4 if al else ("xor", "xbl", "xbl", "xor"), ar=True, az=1 + .35 * math.exp(-6 * max(0, t - .55)) * (t > .55)); g_.show(k > .02); g_.set(T3(0, 0, 1.40) @ E(0, 0, 30 + y * 1.15) @ Matrix.Scale(max(.05, k) * 1.02, 4)); return dict(a={f"m{j}": P_(MOT[j][0], MOT[j][1], .12) for j in range(4)} | dict(c=P_(0, 0, .05), ar=V((.62, -.62, 1.40))))
    return loop(n, b, CT, a=dict(hz=HZ(CT)))
def s_d(n=48):
    """대각선 두 개를 거꾸로 → 주황·파랑 큰 화살표가 마주 달려와 부딪혀 사라지고 몸통이 딱 멈춘다"""
    Q_ = top_()
    with Grp() as r_: Quad.arc("by", .78, 0, .034, "red", -1, 0, 4.9, 2.4)
    Y0 = -288 * .0
    def yw(t): return -288 * t if t < .9 else -288 * .9 - 288 * .45 * (1 - math.exp(-(t - .9) / .45)) if t < 2.2 else -360 - 7 * math.exp(-5 * (t - 2.2)) * math.cos(22 * (t - 2.2)) * 1.0 + 7 * math.exp(-5 * (t - 2.2))
    end = yw(2.199)
    def b(p, i):
        t = i / 12; two = t > .9; y = yw(t) + (0 if t >= 2.2 else (-360 - end) * ease(t / 2.2)); P_ = Q_.set(T3(0, 0, 1.45) @ E(3 * math.sin(t * 9) * (1 - ease((t - 1.6) / .6)), 0, 0) @ E(0, 0, -90 + y), i, ("xor", "xbl", "xbl", "xor") if two else ("xor",) * 4, ar=True, az=1 + .4 * math.exp(-6 * max(0, t - .9)) * two); r_.show(t < 1.0); r_.set(T3(0, 0, 1.40) @ E(0, 0, 30 + y * 1.15))
        u = in_((t - 1.15) / 1.05)                                                         # 부딪히기까지
        if t > 1.1 and u < 1:
            s_ = .2 + 1.25 * ease((t - 1.1) / .5); a = -pi / 2; L_ = (1 - u) * 2.2 + .22; Quad.arc("k1", .80, 1.40, .036, "xbl", -1, a + L_ + s_, s_, 2.5); Quad.arc("k2", .80, 1.40, .036, "xor", 1, a - L_ - s_, s_, 2.5)
        return dict(a={f"m{j}": P_(MOT[j][0], MOT[j][1], .12) for j in range(4)} | dict(c=P_(0, 0, .05), hit=V((0, -.80, 1.40))))
    return loop(n, b, CT, a=dict(hz=HZ(CT)))
in_ = lambda x: max(0, min(1, x)) ** 1.8
def s_e(n=38):
    """같은 색끼리 이은 두 막대가 가운데에서 X자로 만난다. 끝에 바람이 흔든다"""
    Q_ = top_()
    def b(p, i):
        t = i / 12; w = ease((t - 2.3) / .5); M = T3(.10 * w, 0, 1.45 + .02 * math.sin(t * 4)) @ E(5 * w * math.sin(t * 15), 2 * math.sin(t * 3) + 8 * w, 0) @ E(0, 0, -90 + 4 * math.sin(t * 2)); P_ = Q_.set(M, i, ar=True)
        for c, (a, b_), t0 in (("xor", (0, 3), .35), ("xbl", (1, 2), .95)):
            u = ease((t - t0) / .55)
            if u > .02: A_, B_ = P_(*MOT[a][:2], .135), P_(*MOT[b_][:2], .135); m_ = (A_ + B_) / 2; [rod(f"x{c}{k}", q, q + (m_ - q) * u, .024, c, None, 12) for k, q in enumerate((A_, B_))]; [ball(f"xb{c}{k}", q, .045, c, 14, 9) for k, q in enumerate((A_, B_))]
        if t > 1.5: ball("xc", P_(0, 0, .14), .062 * (1 + .5 * math.exp(-6 * (t - 1.5))), "cream", 16, 10)
        return dict(a={f"m{j}": P_(MOT[j][0], MOT[j][1], .12) for j in range(4)} | dict(c=P_(0, 0, .14)))
    return loop(n, b, CT, a=dict(hz=HZ(CT)))
CF = ((.22, -4.70, 3.15), (.26, 0, 1.80), 45); HM = 1.45; DX, DZ_ = .62, .42                 # 제자리 높이, 바람에 밀린 만큼
def s_f(n=43):
    """옆바람 한 방: 기울고, 떠밀리고, 떠오른다. 제자리 고리에서 벗어난다"""
    field(); pad(); home(0, 0, HM); Q_ = Quad(k=1.08)
    def b(p, i):
        t = i / 12; u = ease((t - .55) / 1.3); g = ease((t - .35) / .35); f = math.sin(t * 13) * g; P_ = Q_.set(T3(DX * u + .03 * f, 0, HM + DZ_ * ease((t - .9) / 1.4) + .02 * f) @ E(4 * f, 26 * g + 3 * f, 0) @ F, i); q = pilot(t, .55 * g, sh=g, look=-10 - 8 * u); return dict(a=dict(c=P_(0, 0, .05), lo=P_(*MOT[0]), hm=V((-.62, 0, HM)), head=q["head"]))
    return loop(n, b, CF, a=dict(hz=HZ(CF)))
CG = ((.60, -1.95, 3.15), (.64, 0, 1.98), 42)
def s_g(n=54):
    """뚜껑을 연 몸통 속 센서가 깜빡이고, 낮아진 쪽 프로펠러가 빨라져 다시 수평"""
    field(); pad(); Q_ = Quad(top=False, k=.92)
    def b(p, i):
        t = i / 12; g = 1 - ease((t - 2.1) / 1.1); w = math.exp(-3 * max(0, t - 3.2)) * math.sin(12 * max(0, t - 3.2)) * (t > 3.2); f = math.sin(t * 12) * g; ry = 24 * g - 4 * w + 2 * f; hot = ease((t - 1.5) / .4) * (1 - ease((t - 3.2) / .4)); P_ = Q_.set(T3(DX + .02 * f, 0, HM + DZ_) @ E(3 * f, ry, 0) @ F, i, sp=(1 + .45 * hot, 1, 1 + .45 * hot, 1))
        M = T3(DX + .02 * f, 0, HM + DZ_) @ E(3 * f, ry, 0) @ F; pl = .5 + .5 * math.sin(t * 9); bx("imu", M @ T3(.035, 0, .046), (.026, .026, .011), "lampo" if pl > .5 else "mustard", .003); [rod(f"iq{k}{s}", M @ V((.014 + k * .014, s * .026, .040)), M @ V((.014 + k * .014, s * .036, .036)), .0022, "brass", None, 5) for k in range(4) for s in (-1, 1)]
        # 수평계: 센서 위에 뜬 고리(늘 수평)와 몸통 따라 기우는 판
        c = M @ V((.035, 0, .16)); tube("lv", [c + V((.105 * math.cos(a), .105 * math.sin(a), 0)) for a in np.linspace(0, 2 * pi, 41)], .0060, "cream", 6); R_ = M.to_3x3(); tube("lt", [c + R_ @ V((.082 * math.cos(a), .082 * math.sin(a), 0)) for a in np.linspace(0, 2 * pi, 41)], .0068, "comb" if abs(ry) > 6 else "rice2", 6); rod("lp", c - R_ @ V((0, .082, 0)), c + R_ @ V((0, .082, 0)), .006, "comb" if abs(ry) > 6 else "rice2")
        if hot > .05:
            for j in (0, 2): a = P_(MOT[j][0], MOT[j][1], .10); bar(f"up{j}", a, a + V((0, 0, .22 * hot + .02 * math.sin(t * 20))), .030, "mustard")
        return dict(a=dict(imu=M @ V((.035, 0, .06)), lo=P_(MOT[0][0], MOT[0][1], .10), lv=c + V((-.10, 0, 0)), c=P_(0, 0, .05)))
    return loop(n, b, CG, a=dict(hz=HZ(CG)))
CHH = ((.40, -5.0, 2.80), (.38, 0, 1.66), 45)
_r = np.random.default_rng(8); AIR = []
while len(AIR) < 190:                                                                       # 공기 알갱이: 아래는 빽빽, 위는 듬성듬성
    x, z = _r.uniform(-.75, 1.65), _r.uniform(.12, 2.75)
    if _r.uniform() < math.exp(-1.15 * z) * 1.1: AIR.append((x, _r.uniform(.35, .75), z, _r.uniform(0, 6.3)))
def gauge(x, y, z, v, r=.20):
    M = T3(x, y, z) @ E(90, 0, 0); lathe("gg", M, [(.001, .03), (r, .03), (r + .012, .045), (r + .035, .045), (r + .04, .0), (r + .03, -.03)], "steel", 36); lathe("gf", M, [(.001, .036), (r - .002, .036)], "cream", 36)
    for k in range(11): a = math.radians(215 - 25 * k); rod(f"gt{k}", M @ V((r * .74 * math.cos(a), r * .74 * math.sin(a), .040)), M @ V((r * .92 * math.cos(a), r * .92 * math.sin(a), .040)), .006 if k % 5 else .010, "gun" if k < 7 else "xbl", None, 5)
    a = math.radians(215 - 250 * v); rod("gn", M @ V((-.04 * math.cos(a), -.04 * math.sin(a), .05)), M @ V((r * .80 * math.cos(a), r * .80 * math.sin(a), .05)), .012, "red", .003, 6); rod("gh", M @ V((0, 0, .036)), M @ V((0, 0, .062)), .022, "gun", None, 12)
def s_h(n=46):
    """너무 높이 뜬 드론: 공기 압력 눈금이 움직이며 제 높이로 내려온다"""
    field(); pad(); home(0, 0, HM); Q_ = Quad(k=1.0); rod("gp", (.98, .02, .0), (.98, .02, .64), .022, "steel", None, 12)
    def b(p, i):
        t = i / 12; u = ease((t - 1.3) / 1.5); w = math.exp(-3 * max(0, t - 2.8)) * math.sin(11 * max(0, t - 2.8)) * (t > 2.8); z = HM + .52 - .52 * u - .05 * w + .015 * math.sin(t * 5); P_ = Q_.set(T3(DX, 0, z) @ E(2 * math.sin(t * 4), 3 * math.sin(t * 3.1), 0) @ F, i)
        for j, (x, y, zz, ph) in enumerate(AIR): ball(f"o{j}", (x + .035 * math.sin(t * 3 + ph), y, zz + .035 * math.cos(t * 2.6 + ph)), .033, "ice" if zz > 1.0 else "blue", 8, 5)
        gauge(.98, -.02, .84, .30 + .38 * u + .03 * w + .012 * math.sin(t * 13)); [tube(f"tg{s}", [(DX + s * .75, -.0, HM + .02), (DX + s * .60, 0, HM + .02)], .014, "mustard") for s in (-1, 1)]; return dict(a=dict(c=P_(0, 0, .05), g=V((.84, -.05, .84)), up=V((-.35, .5, 2.1)), dn=V((-.45, .5, .45)), z=V((DX - .68, 0, HM))))
    return loop(n, b, CHH, a=dict(hz=HZ(CHH)))
CI = ((.20, -4.8, 3.05), (.18, 0, 1.74), 45)
def sat(M):
    """위성: 금박 몸통 + 태양 전지판"""
    bx("sb", M, (.085, .075, .10), "mustard", .012); bx("sb2", M @ T3(0, 0, -.105), (.06, .055, .010), "xwh", .003); lathe("sd", M @ T3(0, 0, -.13) @ E(180, 0, 0), [(.004, 0), (.045, .014), (.075, .045)], "xwh", 24); rod("sr", M @ V((0, 0, -.12)), M @ V((0, 0, -.19)), .006, "gun")
    for s in (-1, 1): rod(f"sj{s}", M @ V((s * .08, 0, 0)), M @ V((s * .15, 0, 0)), .010, "steel"); [bx(f"sp{s}{k}", M @ T3(s * (.215 + k * .125), 0, 0) @ E(18, 0, 0), (.056, .006, .092), "xbl", .002) for k in (0, 1)]; [bx(f"sl{s}{k}", M @ T3(s * (.215 + k * .0625), -.004, 0) @ E(18, 0, 0), (.003, .007, .094), "steel", 0) for k in range(-1, 4)]
def s_i(n=50):
    """위성 신호와 아래 카메라가 켜질 때마다 흔들림이 줄어 착륙판 위 한 점에 딱 선다"""
    field(); pad(); Q_ = Quad(k=1.05)
    with Grp() as gs: sat(Matrix.Scale(1.05, 4))
    def b(p, i):
        t = i / 12; u = ease((t - .8) / 1.2) * .72 + .28 * ease((t - 2.1) / .7); wb = (1 - .55 * ease((t - .9) / .8) - .45 * ease((t - 2.2) / .6)); x = DX * (1 - u) + .10 * wb * math.sin(t * 6.2) ; P_ = Q_.set(T3(x, 0, HM + .03 * wb * math.sin(t * 5)) @ E(4 * wb * math.sin(t * 5), -6 * (ease((t - .8) / .4) - ease((t - 1.8) / .4)) + 7 * wb * math.sin(t * 6.2 + 1), 0) @ F, i); ok = t > 2.95; home(0, 0, HM, 1 + .12 * math.exp(-5 * max(0, t - 2.95)) * ok, "rice" if ok else "mustard")
        S_ = V((-.64 + .04 * t, .3, 2.02)); gs.set(Matrix.Translation(S_) @ E(8, 16 + 3 * math.sin(t), 14)); top = P_(0, 0, .12)
        if t > .35:
            for j in range(9): v = (j / 9 + t * .75) % 1; ball(f"sg{j}", S_ + V((0, 0, -.2)) + (top - S_ - V((0, 0, -.2))) * v, .022, "lampo", 9, 6)
        if t > 1.9:
            o = P_(0, 0, -.03); r = .40; C_ = [(x * .8 + s * r, q * r * .9, .055) for s, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [rod(f"cv{k}", o, c, .0075, "screen", None, 5) for k, c in enumerate(C_)]; tube("cs", C_ + [C_[0]], .011, "screen", 5); v = -1 + 2 * ((t * 1.1) % 1); tube("cl", [(x * .8 - r, v * r * .9, .058), (x * .8 + r, v * r * .9, .058)], .010, "screen", 5)
        q = pilot(t, 0, look=6, M=T3(1.15, 4.9, 0) @ E(0, 0, -98)); return dict(a=dict(c=P_(0, 0, .05), sat=S_, pad=V((x * .8 - .30, -.3, .06)), hm=V((.62, 0, HM))))
    return loop(n, b, CI, a=dict(hz=HZ(CI)))
CJ0 = ((.06, -4.2, 2.70), (.06, 0, 1.62), 45)
def s_j(n=50):
    """드는 힘과 중력 화살표가 같은 길이로 맞고 고요히 뜬다 → 카메라가 첫 장면 자리로 올라간다"""
    field(); pad(); Q_ = Quad(k=1.12)
    def b(p, i):
        t = i / 12; e = ease((t - 2.9) / 1.15); w = math.exp(-1.5 * t) * math.sin(t * 8); on = 1 - ease((t - 2.75) / .3); A0 = posA(0); z = HA + .10 * w; M1 = T3(.0, 0, z) @ E(1.5 * math.sin(t * 2.4), 1.5 * math.cos(t * 2.1), 0) @ F; l_, r_, s_ = M1.decompose(); l2, r2, _ = A0.decompose(); M = Matrix.Translation(l_.lerp(l2, e)) @ r_.slerp(r2, e).to_matrix().to_4x4(); P_ = Q_.set(M, i); c = P_(0, 0, .05)
        if on > .05: a = V((-.0, -.16, z)); up, dn = (.46 + .24 * w) * on * ease(t / .4), .46 * on * ease(t / .4); bar("fu", a + V((0, 0, .17)), a + V((0, 0, .17 + up)), .048, "mustard"); bar("fd", a + V((0, 0, -.16)), a + V((0, 0, -.16 - dn)), .048, "xbl")
        q = pilot(t, .8 * ease((t - .9) / .4) * (1 - ease((t - 2.4) / .4)) + .9 * ease((t - 3.5) / .5), sh=ease((t - .9) / .4), look=4); L_ = lambda a, b_: tuple(x + (y - x) * e for x, y in zip(a, b_)); cm = (L_(CJ0[0], CA[0]), L_(CJ0[1], CA[1]), 45)
        return dict(cam=cm, a=dict(hz=HZ(cm), c=c, up=c + V((.03, -.16, .42)), dn=c + V((.03, -.16, -.42)), head=q["head"]))
    return loop(n, b, CJ0, a={})
SHOTS = dict(a=s_a, b=s_b, c=s_c, d=s_d, e=s_e, f=s_f, g=s_g, h=s_h, i=s_i, j=s_j)
if __name__ == "__main__": main(SHOTS)
