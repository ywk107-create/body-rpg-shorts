"""3D 기본 틀: 이 파일을 assets_px_<주제>.py로 복사해 장면을 바꾼다(설명은 mil/V3_GUIDE.md). 사람 1명 + 땅·나무·울타리·소품, 연속 장면 1개·정지 장면 1개.
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_template.py a,b out/px3_template [장 번호,…]   (장 번호를 주면 연속 장면은 그 장만)"""
from assets_px_people import *
import assets_px_land as LD

HZ = lambda cam: (lambda a, b: V((a.x + (b.x - a.x) * 9000, a.y + (b.y - a.y) * 9000, a.z)))(V(cam[0]), V(cam[1]))      # 지평선 점: 앵커 hz로 꼭 넣는다
class Grp:
    """한 번 만들어 장마다 행렬로 옮기는 덩이: with Grp() as g: …  →  g.set(행렬), g.show(False)"""
    def __enter__(s): s.b = set(bpy.data.objects); return s
    def __exit__(s, *e):
        bpy.context.view_layer.update(); s.o = [(o, o.matrix_world.copy()) for o in bpy.data.objects if o not in s.b]
        for o, _ in s.o: o["keep_"] = 1                                                                 # loop()가 지우지 않게
    def set(s, M):
        for o, w in s.o: o.matrix_world = M @ w
    def show(s, on=True):
        for o, _ in s.o: o.hide_render = not on

def canteen(name, M):
    """수통(소품 예): 주름진 천 싸개 + 목 + 뚜껑. 덩어리는 nets(부피 함수), 작은 부품은 rod·bx"""
    c = np.array(tuple(M.translation)); k = M.to_3x3().col[0].length
    nets(name, lambda p: rbox(p, M, (.10, .055, .12), .05) * k - .010 * k * vn(p / (.05 * k)) - .003 * k * np.sin(loc(p, M)[..., 2] / .012), c - .3 * k, c + .3 * k, "uni2", .008 * k)
    W = lambda *v: M @ V(v); rod(name + "n", W(0, 0, .11), W(0, 0, .155), .030 * k, "steel", None, 16); rod(name + "c", W(0, 0, .150), W(0, 0, .185), .038 * k, "gun", None, 16)
    bx(name + "s", M @ T3(0, -.058, .02), (.020, .006, .10), "web", .003); rod(name + "b", W(0, -.066, .055), W(0, -.074, .055), .013 * k, "steel", None, 12)
def field(seed=4):
    S.terrain(flat=26, seed=seed); rn = random.Random(seed)
    LD.tufts("tf", [(x, y, .02) for x, y in ((rn.uniform(-9, 2.6), rn.uniform(-4, 4)) for _ in range(130)) if abs(y) > .55 or x < -1], .17, "uni", 8, seed)
    for i, (x, y, h) in enumerate(((-11, -5.5, 6), (-13, -2.4, 7), (-12, 2.6, 6.4), (-10.5, 5.8, 5.6))): LD.pine(x, y, 0, h, 20 + i)
    for i in range(9): rod(f"fp{i}", (-4, -4 + i, -.1), (-4, -4 + i, .85), .055, "wood"); [rod(f"fr{i}{z}", (-4, -4 + i, z), (-4, -3 + i, z + .02), .035, "wood") for z in (.38, .70)]
    [S.rock(rn.uniform(-3, .8), rn.choice((-1, 1)) * rn.uniform(1.0, 2.4), rn.uniform(.08, .18), 60 + i) for i in range(7)]

CA = ((7.4, 0, 1.55), (0, 0, 1.02), 62)                 # 위치·바라볼 점·렌즈. 카메라가 +X쪽이면 화면 오른쪽 = +Y, 병사의 오른손 = 화면 왼쪽
def s_a(n=16):
    """사람 1명이 수통을 들어 보인다(끊김 없이 되풀이). build(p, i): p = 0~1"""
    field()
    with Grp() as g: canteen("ct", Matrix.Identity(4))
    def build(p, i):
        u = .5 - .5 * math.cos(2 * math.pi * p); q = person("s", pose(head=(-2, 4 * math.sin(2 * math.pi * p), 0), hr=(.34, -.26, 1.10 + .22 * u), er=(-.4, -1, -.6), gr=(1, 0, .3)), dict(hat="cap"), ("belt",))
        g.set(Matrix.Translation(q["hr"] + V((.03, 0, .13))) @ E(0, 0, 90 + 14 * math.sin(2 * math.pi * p)) @ Matrix.Scale(1.15, 4)); return dict(a=dict(can=q["hr"] + V((0, 0, .15)), head=q["head"]))    # 장마다 바뀌는 앵커는 dict(a=…)로
    return loop(n, build, CA, a=dict(hz=HZ(CA)))
CB = ((5.0, -.5, 1.20), (0, 0, .80), 70)     # 간판이 위를 덮으므로 바라볼 점을 물건보다 높게
def s_b():
    """정지 장면: 바위 위 소품 확대"""
    field(7); LD.stone(0, 0, .12, .42, 3); M = T3(.02, 0, .70) @ E(0, 0, 70) @ Matrix.Scale(1.9, 4); canteen("ct", M); return dict(cam=CB, a=dict(hz=HZ(CB), cap=M @ V((0, 0, .17)), body=M @ V((0, -.06, -.03))))
SHOTS = dict(a=s_a, b=s_b)
if __name__ == "__main__": main(SHOTS)
