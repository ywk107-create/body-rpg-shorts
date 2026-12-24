"""MD117 1953 정전협정 (화풍 v3, 35초, 그날의 기록 = 차분한 추모 톤) → out/MD117/MD117.mp4 + contact.png
사용: python mil/px_md117.py [--still 초…|--preview 초…]   (3D: mil/assets_px_truce.py + assets_px_map.py pm → out/px3_md117)
흐름: 등불 켜진 회담장(2년 17일) → 실제 해안선 지도의 개성 → 판문점으로 → 들판의 천막과 목조 건물 → 마주 앉은 회담장(159차례) → 등불 아래 서류 → 갈림길에 선 사람들 → 세 권의 협정문 → 서명하는 손 → 포성이 번쩍이는 밤 능선(12시간) → 밤 10시 조용해진 능선 → 여름 들판의 철조망 → 해 뜨는 능선.
실존 인물·국기·부대 표시 없음. 폭발 과장 없음, 글자는 고정층."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import px; px.SAFE = True
import assets_px_map as MP
from px_kitb import *
D, T, HIT = "out/px3_md117", 35.0, 26.6; ep = K3.Ep("MD117", T, D, 20); A = ep.anc; M = lru_cache(None)(lambda n: MP.View(D, n)); FOG = (150, 146, 142); KS, PM_, SE = (126.555, 37.97), (126.677, 37.956), (126.98, 37.57)
@lru_cache(None)
def inside(n):
    q, mk, cls, lit = ep.spr(n, grime=.10); im = Image.new("RGB", (W, H), (26, 24, 30)); im.paste(q, (0, 0), q); return im
def indoor(n, t, motes=26, k=1.0):
    """등불이 흔들리는 실내: 불빛 번짐 + 떠다니는 먼지"""
    im = glowlamp(inside(n).copy(), n, t, k); return L.dust(im, t, motes, 4, 120, 560, -5, ((214, 178, 122), (150, 112, 78)))
_GL = {}
def glowlamp(im, n, t, k):
    if n not in _GL:
        from scipy.ndimage import distance_transform_edt as edt
        q, mk, cls, _ = ep.spr(n, grime=.10); w = (cls == "winl") & mk; _GL[n] = (w, edt(~w))
    w, e = _GL[n]; r = 64 if n in ("desk", "docs", "sign") else 30; g = np.clip(1 - e / r, 0, 1) * k * (.50 + .05 * math.sin(t * 5.3) + .03 * math.sin(t * 11)); a = np.array(im).astype(np.int16); m = (g > BT * .9 + .05) & ~w; a[m] = np.clip(a[m] * 1.18 + (26, 14, 0), 0, 255); m = (g > BT * .9 + .24) & ~w; a[m] = np.clip(a[m] * 1.08 + (16, 8, 0), 0, 255); return Image.fromarray(a.astype(np.uint8))
def steam(im, x, y, t, s=1.0): return L.smoke(im, [(x + 4 * math.sin(i * .9 + t * 1.3), y - ((t * 14 + i * 9) % 60) * s, (2.5 + ((t * 14 + i * 9) % 60) * .07) * s) for i in range(6)], 3, (S[1], CREAM[1], CREAM[1], CREAM[2]), .34, 7, t=t)
def s_open(t): return indoor("empty", t, 34)
def s_map(t):
    v = M("pm"); im = v.frame(t, .4); im = pin(im, v, KS, t, CREAM[2], 20)
    if t > 5.4: u = out_cubic(seg(t, 5.5, 6.3)); im = arrow(im, [v.px(KS[0] + (PM_[0] - KS[0]) * i / 8, KS[1] + (PM_[1] - KS[1]) * i / 8, .5 * math.sin(math.pi * i / 8)) for i in range(9)], u, GOLD[1], 5, head=8); im = pin(im, v, PM_, t, GOLD[1], 20) if t > 6.1 else im
    return tone(im, {})
def s_tents(t): im = tone(outdoor(ep, "tents", t, 9, water=False, sun=300), WARM); im = mist(im, 306, 20, t, .55, (182, 160, 140), (232, 214, 184), keep=front(ep, "tents", ("canopy", "canopy2", "cream", "blanket", "winl"))); return L.dust(im, t, 24, 4, 380, 620, -14, ((182, 160, 120), (132, 130, 72)))
def s_hall(t): return indoor("hall", t, 34)
def s_desk(t): im = indoor("desk", t, 30); return im
def s_fork(t): im = tone(outdoor(ep, "fork", t, 11, water=False)); im = mist(im, 292, 20, t, .60, FOG, keep=front(ep, "fork", ("cream", "wood"))); return L.dust(im, t, 26, 4, 380, 620, -16, ((150, 134, 104), (132, 130, 72)))
def s_docs(t): return indoor("docs", t, 30)
def s_sign(t):
    i = int(clamp((t - 20.2) / 2.5) * 23); n = f"sign{i:03d}"; im = indoor(n, t, 26); d = ImageDraw.Draw(im); p = [A(f"sign{k:03d}")["nib"] for k in range(i + 1)]
    if len(p) > 1: d.line([(x, y + 1) for x, y in p], fill=(26, 34, 58), width=2, joint="curve")
    return im
FL = [(20.0 + 0, "f0")] + [(23.15, "f0"), (23.55, "f1"), (24.0, "f2"), (24.5, "f0"), (24.85, "f1"), (25.3, "f0"), (25.65, "f2"), (26.1, "f1")]
def s_ridge(t):
    """포성이 번쩍이는 먼 산 → 밤 10시에 멎고 별과 반딧불만"""
    im = outdoor(ep, "ridge", t, 21, night=True, water=False, moon=(286, 150, 12)); e = A("ridge"); q, mk, cls, _ = ep.spr("ridge", grime=.07); keep = front(ep, "ridge", ("bag",)); far = (YS < 300) & ~keep & (np.hypot(XS - 286, YS - 150) > 15)
    for a0, n in FL:
        a = t - a0
        if 0 <= a < .42 and t < HIT: x, y = e[n]; k = (1 - a / .42) * (1 if a > .04 else .6); g = np.clip(1 - np.hypot((XS - x) / 1.5, YS - y) / 74, 0, 1) * k; im = put(im, (112, 92, 88), (g > BT * .8 + .08) & far); im = put(im, (176, 138, 104), (g > BT * .8 + .38) & far); im = put(im, (224, 196, 148), (g > BT * .7 + .66) & far)
    u = seg(t, HIT + .3, HIT + 1.6); d = ImageDraw.Draw(im)
    for i in range(int(16 * u)):                                                                          # 조용해진 풀숲의 반딧불
        x = (31 + i * 53 + 14 * math.sin(t * .7 + i)) % W; y = 400 + (i * 47) % 190 + 9 * math.sin(t * .9 + i * 2)
        if math.sin(t * 2.2 + i * 1.9) > -.2: d.point([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)], fill=(122, 132, 78)); d.point((x, y), fill=(232, 224, 150))
    return mist(im, 300, 26, t, .50, (52, 62, 80), (84, 96, 116), 6, keep=keep)
def s_wire(t):
    b = int(round(1.2 * math.sin(t * 1.7))); im = tone(outdoor(ep, "wire", t, 13, water=False, sun=300), WARM); im = mist(im, 296, 22, t, .60, (182, 160, 140), (232, 214, 184), keep=front(ep, "wire", ("wood", "rust"))); d = ImageDraw.Draw(im); rn = random.Random(5)
    for i in range(9): x = (rn.uniform(0, 400) + 22 * math.sin(t * .8 + i) + t * 9) % 380 - 10; y = 360 + rn.uniform(0, 220) + 12 * math.sin(t * 1.6 + i * 2); w = (3, 1)[int(t * 8 + i) % 2]; d.line([x - w, y - w, x, y, x + w, y - w], fill=(CREAM[2], (232, 206, 130))[i % 2])      # 나비
    return L.dust(im, t, 24, 4, 330, 620, -12, ((232, 206, 160), CREAM[1]))
def s_mem(t): im = tone(outdoor(ep, "ridge", t, 21, water=False, sun=300), WARM); im = mist(im, 300, 30, t, .80, (182, 160, 140), (232, 214, 184), 7, keep=front(ep, "ridge", ("bag",))); im = gulls(im, t, 4, 170); return L.dust(im, t, 20, 4, 330, 620, -10, ((232, 206, 160), CREAM[1]))

def zoom(z0, z1, a, b, cx=180, cy=330, dx=0): return lambda t: (cx + dx * (seg(t, a, b) - .5), cy, z0 + (z1 - z0) * in_out(seg(t, a, b)))
def c_map(t): x, y = M("pm").px(126.62, 37.963); u = in_out(seg(t, 3.0, 5.4)); return 180 + (x - 180) * .85 * u, 330 + (y - 330) * .85 * u, 1.10 + .95 * u
memo = lambda h, t, t0, a, b, c=CREAM[2]: lines(h, t, t0, a, b, c)
def o_open(h, t): title(h, 180, 112, "총성을 멈추는 데", CREAM[1], 1); title(h, 180, 142, "2년 17일", CREAM[2], 2) if t < .4 else title(h, 180, 142, f"2년 {int(round(1 + 16 * out_cubic(seg(t, .4, 1.4))))}일", CREAM[2], 2)
def o_map(h, t):
    v = M("pm"); memo(h, t, 2.7, "1951년 7월 10일 회담 시작", "개성") if t < 5.4 else memo(h, t, 5.5, "그해 10월, 회담장은", "판문점")
    K3.tag(h, ep.at(t, *v.px(*KS, .2)), (30, 440), "개성"); K3.tag(h, ep.at(t, *v.px(*PM_, .2)), (224, 440), "판문점") if t > 6.1 else 0; K3.tag(h, ep.at(t, *v.px(*SE, .2)), (232, 420), "서울") if t < 3.6 else 0
def o_tents(h, t): title(h, 180, 112, "그해 10월, 회담장은", CREAM[1], 1); title(h, 180, 142, "판문점", CREAM[2], 2)
def o_hall(h, t): title(h, 180, 112, "본회의만", CREAM[1], 1); r = title(h, 156, 142, str(int(round(159 * out_cubic(seg(t, 8.4, 10.3))))), CREAM[2], 3, w=3); title(h, r[2] + 32, r[3] - 26, "차례", CREAM[1], 1)
def o_desk(h, t): memo(h, t, 11.1, "가장 오래 맞선 쟁점", "포로 송환")
def o_fork(h, t):
    memo(h, t, 14.1, "포로가 갈 곳을", "스스로?"); e = A("fork")
    if t > 15.2: K3.tag(h, ep.at(t, *e["sl"]), (30, 420), "돌아간다")
    if t > 15.8: K3.tag(h, ep.at(t, *e["sr"]), (232, 420), "남는다")
def o_docs(h, t):
    memo(h, t, 17.1, "협정문은", "세 언어"); e = A("docs")
    for k, (n, s_, at) in enumerate((("d0", "영어", (24, 446)), ("d1", "한국어", (136, 446)), ("d2", "중국어", (244, 446)))):
        if t > 17.4 + k * .4: x, y = ep.at(t, *e[n]); K3.tag(h, (min(292, max(20, x)), y + 30), at, s_)
def o_sign(h, t): memo(h, t, 20.1, "1953년 7월 27일, 서명", "오전 10시")
def o_wait(h, t):
    if t < HIT: n = int(round(12 * seg(t, 23.1, 25.8))); title(h, 180, 112, "총성이 멎기까지", CREAM[1], 1); r = title(h, 156, 142, str(n), CREAM[2], 3, w=3); title(h, r[2] + 46, r[3] - 26, "시간 뒤", CREAM[1], 1)
    else: memo(h, t, HIT, "정전이 시작됐다", "밤 10시")
def o_wire(h, t): memo(h, t, 29.5, "싸움을 멈춘 협정", "정전")
def o_mem(h, t): memo(h, t, 32.5, "그날까지 지킨 모든 이를", "기억합니다")
ep.scenes = [(0, s_open, zoom(1.0, 1.10, 0, 2.6), o_open), (2.6, s_map, c_map, o_map), (6.8, s_tents, zoom(1.10, 1.02, 6.8, 8.2), o_tents), (8.2, s_hall, zoom(1.10, 1.0, 8.2, 11), o_hall), (11.0, s_desk, zoom(1.0, 1.12, 11, 14), o_desk), (14.0, s_fork, zoom(1.10, 1.0, 14, 17), o_fork),
             (17.0, s_docs, zoom(1.0, 1.08, 17, 20), o_docs), (20.0, s_sign, zoom(1.04, 1.14, 20, 23), o_sign), (23.0, s_ridge, zoom(1.0, 1.08, 23, 29.4), o_wait), (29.4, s_wire, zoom(1.10, 1.02, 29.4, 32.4), o_wire), (32.4, s_mem, zoom(1.0, 1.06, 32.4, T), o_mem)]
ep.blend = .3; CAPS = ep.caps; _f = ep.frame
def frame(t): return _f(t)
ep.frame = frame
SFX = [(0.0, "whoosh_soft")] + [(0.4 + k * 0.1, "tick") for k in range(10)] + [(1.4, "blip_soft"), (2.6, "blip_soft"), (5.2, "whoosh_soft"), (5.4, "blip_soft"), (6.8, "whoosh_soft"), (7.6, "clank"), (8.0, "whoosh_soft"), (8.2, "blip_soft")] + [(8.4 + k * 0.2, "tick") for k in range(10)] + [(10.4, "blip_soft"), (11.0, "blip_soft"), (12.4, "whoosh_soft"),
       (14.0, "blip_soft"), (15.2, "blip_soft"), (15.8, "blip_soft"), (17.0, "whoosh_soft"), (17.4, "whoosh_soft"), (17.8, "whoosh_soft"), (19.8, "whoosh_soft"), (20.0, "blip_soft"), (20.4, "blip_soft"), (21.3, "whoosh_soft")] + \
      [(23.0 + k * 0.25, "tick") for k in range(11)] + [(HIT, "clank"), (HIT + 0.05, "pop_low"), (29.2, "whoosh_soft"), (29.4, "blip_soft"), (30.4, "blip_soft"), (32.4, "blip_soft")]
if __name__ == "__main__": ep.run(SFX, "requiem")
