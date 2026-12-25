"""3D 사람 부품(assets_px_people.py)과 짝인 2D 쪽: 옷·피부 재질 색표(PM)와 도트 변환. Blender 쪽도 PM만 가져다 쓴다(PIL 없이 불러와도 됨).
seq(폴더, 샷, i) = i번째 장 RGBA(캐시) / t3 = toon3 결과 전체 / grade(im, 표) = 시간대 색 바꾸기(새벽·밤·눈)"""
# 이름: (3D 재질색, 도트 3단(px_look 색 이름 또는 RGB))
PM = dict(skind=((.92, .62, .44), ((158, 96, 70), (222, 156, 112), (250, 206, 160))), eye=((.30, .0, .45), ("INK", "INK", (26, 26, 32))),   # 캐릭터형 사람(assets_px_doll)
          skin=((.80, .50, .36), ((96, 58, 44), (166, 110, 74), (226, 172, 122))), hair=((.02, .015, .012), ("INK", (30, 26, 28), (62, 52, 50))), uni=((.22, .27, .10), ("O0", "O1", "O2")),
          uni2=((.16, .21, .07), ((30, 36, 28), (70, 78, 44), (132, 130, 72))), boot=((.045, .030, .022), ("INK", (44, 34, 32), (104, 78, 56))), web=((.09, .10, .05), ((24, 28, 22), (56, 62, 40), (120, 116, 70))),
          glove=((.05, .055, .045), ("INK", "K1", (86, 90, 82))), helm=((.13, .16, .06), ((26, 32, 28), (62, 70, 42), (122, 122, 70))), lens=((.90, .55, .05), ("E1", "K4", "CREAM2")), gun=((.012, .014, .018), ("INK", (32, 36, 42), (92, 98, 102))),
          red=((.62, .07, .04), ((88, 28, 26), (178, 54, 36), (232, 116, 72))), blue=((.06, .20, .42), ((24, 40, 62), (48, 88, 122), (126, 170, 186))), mustard=((.72, .42, .04), ((108, 70, 30), (196, 138, 44), (246, 200, 104))),
          teal=((.05, .30, .26), ((18, 46, 48), (42, 98, 92), (122, 172, 144))), denim=((.08, .11, .20), ((22, 28, 42), (50, 62, 86), (104, 118, 134))), khaki=((.42, .33, .19), ("E1", "E2", (206, 170, 112))), cream=((.75, .70, .58), ("S1", "CREAM1", "CREAM2")),
          canopy=((.26, .33, .13), ((44, 52, 34), (100, 110, 58), (182, 172, 98))), canopy2=((.20, .25, .09), ((34, 42, 32), (82, 92, 50), (156, 150, 84))), wood=((.30, .16, .07), ((58, 38, 32), (120, 78, 50), (190, 134, 80))), snow=((.93, .95, 1.0), ((84, 100, 124), (168, 184, 196), (240, 240, 228))),
          muscle=((.70, .10, .08), ((92, 24, 30), (176, 54, 48), (238, 128, 92))), muscle2=((.85, .28, .20), ((132, 42, 42), (212, 92, 70), (250, 182, 130))), bone=((.86, .78, .62), ((128, 104, 84), (206, 184, 142), (250, 238, 204))), glass=((.30, .55, .62), ("K1", (88, 130, 140), (214, 232, 222))), paper=((.86, .80, .62), ((132, 112, 82), (208, 190, 146), (244, 232, 196))),
          wall=((.52, .50, .44), ((52, 54, 62), (110, 106, 100), (190, 174, 140))), blanket=((.28, .30, .24), ((40, 44, 44), (92, 96, 82), (158, 154, 122))), winl=((1.0, .78, .22), ((236, 170, 84), (250, 208, 122), (255, 238, 186))), ice=((.55, .78, .92), ((58, 96, 130), (132, 180, 204), (226, 242, 244))), salt=((.95, .90, .82), ((140, 132, 136), (212, 204, 190), (252, 248, 236))),
          asph=((.10, .10, .12), ((26, 30, 42), (48, 54, 68), (92, 98, 108))), rust=((.45, .16, .04), ((70, 32, 28), (142, 70, 38), (206, 120, 58))), brickw=((.40, .17, .12), ((58, 34, 38), (112, 62, 54), (170, 106, 82))), water=((.10, .34, .50), ((20, 44, 66), (50, 104, 134), (150, 206, 214))),
          screen=((.45, .85, .95), ((120, 200, 220), (180, 232, 240), (232, 250, 248))))

def setup():
    import px_look as L
    base = dict(INK=L.INK, S1=L.S[1], CREAM1=L.CREAM[1], CREAM2=L.CREAM[2], **{f"{n}{i}": c for n, r in (("K", L.K), ("E", L.E), ("O", L.O)) for i, c in enumerate(r)})
    for n, (c, r) in PM.items(): L.MATC[n] = c; L.RAMP[n] = tuple(base[q] if isinstance(q, str) else q for q in r)
    return L

from functools import lru_cache
@lru_cache(220)
def t3(D, n, hz=None, grime=.06, bands=(.40, .80)): return setup().toon3(D, n, bands=bands, hz=hz, grime=grime)
@lru_cache(240)
def seq(D, n, i=None, hz=None, **k):
    """i번째 장 RGBA. 프로세스마다 다시 계산하지 않게 <샷>_tn.png로 저장해 두고, 3D가 새로 나오면 다시 만든다(색표 PM을 바꿨으면 *_tn*.png를 지울 것)"""
    import os; from PIL import Image
    n = n if i is None else f"{n}{i:03d}"
    if k: return t3(D, n, hz, **k)[0]
    f = f"{D}/{n}_tn{'' if hz is None else hz}.png"; src = f"{D}/{n}_oid.png"
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(src): return Image.open(f).convert("RGBA")
    im = t3(D, n, hz)[0]; q = f"{f}.{os.getpid()}.png"; im.save(q); 
    try: os.replace(q, f)
    except OSError: os.path.exists(q) and os.remove(q)
    return im

def grade(im, table):
    """색표 {옛 색: 새 색}으로 한 번에 바꾼다(시간대 바꾸기)"""
    import numpy as np; from PIL import Image
    a = np.array(im); c = (a[..., 0].astype(int) << 16) | (a[..., 1].astype(int) << 8) | a[..., 2]; o = a.copy()
    for s, d in table.items(): o[c == ((s[0] << 16) | (s[1] << 8) | s[2]), :3] = d
    return Image.fromarray(o)

@lru_cache(12)
def land(D, n, names=("grass", "uni", "uni2", "khaki", "soil"), hz=None, k=.62, row=0.0):
    """하늘·언덕에서 본 땅: 원근에 맞춘 얼룩·고랑 결을 밭마다 얹고 먼 곳은 안개에 묻는다 → RGBA"""
    import json, numpy as np; from PIL import Image
    L = setup(); hz = hz or json.load(open(f"{D}/{n}_anchors.json"))["hz"][1]; im, cls, s = t3(D, n, hz); a = np.array(im); z = np.clip(L.YS - hz, 2, None); X = (L.XS - 180) / z; w = 1100 / z
    v = L.fbm(X * 26 + 40, w * 2.2, 12) * .6 + L.fbm(X * 90 + 9, w * 9, 5) * .4 + (.10 * np.sin((X * 3.1 + w * .55) * 26) if row else 0); ink = (a[..., :3] == L.INK).all(-1)
    for q in names: m = (cls == q) & (a[..., 3] > 0) & ~ink; a[m, :3] = L.steps(np.clip(s + (v - .5) * 1.7 - .06, 0, 1), L.RAMP[q], k)[m]
    f = (a[..., 3] > 0) & (np.clip(1 - (L.YS - hz) / 46, 0, 1) * .85 > L.BT); a[f, :3] = np.where((L.fbm(X * 30, w, 3) > .5)[f][:, None], L.K[3], L.K[2]); a[L.YS < hz + 1, 3] = 0; return Image.fromarray(a)

DAWN = {(17, 22, 29): (24, 28, 46), (34, 44, 54): (46, 56, 82), (70, 66, 72): (92, 88, 114), (136, 84, 62): (168, 108, 106), (206, 128, 62): (230, 154, 104), (246, 196, 104): (252, 214, 146)}   # 해 뜰 때: 보랏빛 하늘 + 살구색 해
def tissue(t, seed=6, cols=((26, 14, 20), (48, 20, 28), (74, 28, 34), (104, 40, 40))):
    """몸속 배경: 천천히 흐르는 어두운 살결"""
    from PIL import Image
    L = setup(); v = L.fbm((L.XS + t * 9) / 46, (L.YS - t * 5) / 20, seed) * .9 + .25 * (L.flow(t * 14, 26, 26, 31) - .5) + .10 * (L.XS / 360) - .12; return Image.fromarray(L.steps(v, cols, .5))
def ball(im, x, y, r, c, ink=(10, 11, 9)):
    """작은 입체 알갱이(해 쪽 밝음). c=어두움·중간·밝음"""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=ink); d.ellipse([x - r, y - r, x + r, y + r], fill=c[0]); d.ellipse([x - r * .5, y - r, x + r, y + r * .5], fill=c[1]); d.ellipse([x + r * .05, y - r * .75, x + r * .75, y - r * .05], fill=c[2])

SNOWY = {(17, 22, 29): (26, 34, 56), (34, 44, 54): (46, 62, 92), (70, 66, 72): (92, 108, 140), (136, 84, 62): (146, 138, 160), (206, 128, 62): (214, 164, 150), (246, 196, 104): (246, 214, 182), (36, 29, 29): (40, 42, 58), (84, 62, 46): (120, 136, 160), (146, 102, 62): (214, 222, 226)}   # 눈 오는 새벽: 푸른 눈 + 옅은 분홍 하늘(흙색 → 눈색)
def snowfall(im, t, n=120, seed=2, near=16, wind=-22, cols=((168, 184, 196), (240, 240, 228), (252, 252, 246))):
    """함박눈 3겹(멀수록 작고 느림)"""
    import random, math
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); rn = random.Random(seed)
    for k in range(n + near):
        z = k >= n; v = rn.uniform(28, 60) if not z else rn.uniform(110, 160); x = (rn.uniform(0, 400) + wind * t * (v / 50) + 7 * math.sin(t * 1.5 + k)) % 380 - 10; y = (rn.uniform(0, 680) + v * t) % 680 - 20; r = (0, 0, 1)[k % 3] if not z else rn.choice((2, 2, 3))
        d.point((x, y), fill=cols[k % 2]) if r == 0 else d.ellipse([x - r, y - r, x + r, y + r], fill=cols[2 if z else 1])
    return im

def seafill(im, lay, hz, t, dx=0.0, sun=318, foam=9, swell=1.0, cols=((236, 240, 226), (176, 204, 200))):
    """3D 층(lay)의 물 자리(water 재질)를 살아 움직이는 바다로 바꾸고, 뭍과 닿는 곳에 밀려오는 거품을 친다. im=하늘까지 그린 배경"""
    import math, numpy as np
    L = setup(); a = np.asarray(lay); w = np.zeros(a.shape[:2], bool)
    for c in L.RAMP["water"]: w |= (a[..., :3] == c).all(-1) & (a[..., 3] > 0)
    im.paste(lay, (0, 0), lay); im = L.ocean(im, hz, t, dx, 70, sun, swell, w); land = (a[..., 3] > 0) & ~w; n = L.fbm((L.XS + t * 6 + dx) / 22, L.YS / 9, 6, 3); R_ = foam * (.75 + .45 * math.sin(t * 1.5)); near = np.zeros_like(w)
    for k in range(1, int(foam * 1.8)): near |= np.roll(land, -k, 0) & (k < R_ * (.4 + 1.3 * n))
    m = w & near & (L.YS > hz + 14); im = L.put(im, cols[1], m); return L.put(im, cols[0], m & (n + (L.BT - .5) * .5 > .46))
SUNRISE = {(17, 22, 29): (28, 34, 58), (34, 44, 54): (54, 70, 102), (70, 66, 72): (112, 108, 136), (136, 84, 62): (190, 128, 122), (206, 128, 62): (244, 176, 122), (246, 196, 104): (255, 226, 168), (36, 29, 29): (74, 62, 72), (84, 62, 46): (146, 120, 104), (146, 102, 62): (218, 186, 142),
           (12, 26, 36): (24, 48, 72), (24, 50, 62): (40, 80, 104), (54, 92, 98): (86, 134, 148), (150, 178, 168): (190, 214, 204)}   # 동해 해돋이: 모래색 땅 + 맑은 청록 바다
def road(im, pts, u, w=5, c=((150, 104, 26), (232, 176, 48), (255, 232, 150)), sh=4):
    """지도 위 길: 그림자 → 외곽선 → 몸 → 윗면 빛. pts=화면 좌표, u=0~1 이어진 정도 → (그림, 끝점)"""
    import numpy as np
    from PIL import ImageDraw
    P = np.array(pts, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.linspace(0, s[-1] * max(.001, min(1, u)), max(2, int(s[-1] / 3))); X, Y = np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1]); d = ImageDraw.Draw(im); L_ = list(zip(X, Y))
    for dy, ww, cc in ((sh, w + 1, (14, 18, 24)), (0, w + 3, (10, 11, 9)), (0, w, c[1])): d.line([(x, y + dy) for x, y in L_], fill=cc, width=ww, joint="curve")
    d.line([(x, y - w // 4) for x, y in L_], fill=c[2], width=max(1, w // 3)); return im, (X[-1], Y[-1])
def pin(im, x, y, c, h=16, k=1.0):
    """지도 핀(입체 공 + 기둥 + 그림자). k=0~1 솟아오름"""
    from PIL import ImageDraw
    if k <= 0: return
    d = ImageDraw.Draw(im); H_ = h * k; d.ellipse([x - 5, y - 2, x + 3, y + 2], fill=(14, 18, 24)); d.line([x, y, x, y - H_], fill=(10, 11, 9), width=3); d.line([x, y, x, y - H_], fill=(236, 230, 206), width=1); ball(im, x, y - H_, 4, c)
