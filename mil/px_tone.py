"""화면 톤 고르기(사용자 확정 2026-12-25). 밝은 톤 = 맑은 낮: 파란 하늘·흰 구름·초록 산·옅은 그림자. 안 부르면 현재 톤 그대로.
쓰는 법: 편 파일에서 px를 불러온 바로 다음, 장면 함수보다 앞에 두 줄 →  import px_tone; px_tone.day()
- 장면은 평소처럼 L.sky·L.ridge로 그린다. 하늘·산은 낮 그림으로 바뀌고, 나머지 색은 px.limit를 지날 때 한 번에 밝아진다(장면은 꼭 px.limit(장면, n)을 거쳐야 함)
- 간판·자막·숫자는 고정층이라 그대로. 새벽·노을 색표(PP.DAWN·SUNRISE)는 무시한다
- 밤 장면(L.night)·그날의 기록에는 쓰지 않는다"""
import colorsys
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
import px, px_look as L, px_ppl as PP
SKY = ((58, 132, 196), (92, 164, 216), (134, 194, 228), (178, 218, 234), (222, 238, 232), (252, 246, 220))
CLOUD = ((168, 200, 222), (214, 230, 236), (250, 250, 242))
FAR = ((92, 142, 164), (120, 168, 180), (158, 198, 196)); NEAR = ((50, 98, 78), (84, 138, 82), (146, 184, 98))   # 먼 산·가까운 산
KEEP = {c for r in (SKY, CLOUD, FAR, NEAR) for c in r}

@lru_cache(None)
def bright(c):
    if c in KEEP: return c
    h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in c))
    if v < .06: return (22, 26, 38)                                                                  # 외곽선: 새까만 먹 대신 짙은 남색
    k = max(0, .5 - v) * .22; rgb = colorsys.hsv_to_rgb(h, min(1, s * 1.08), min(1, v ** .62 * 1.03))  # 그림자에는 하늘빛을 섞는다
    return tuple(int(255 * min(1, x * (1 - k) + y * k)) for x, y in zip(rgb, (.42, .60, .85)))

def sky(hz, seed=3, sun=(330, None), drift=0.0):
    v = np.clip(L.YS / hz, 0, 1); a = L.steps(.06 + .80 * v ** 1.5, SKY, .5); X = L.XS + drift
    f = lambda dx, dy: L.fbm((X + dx) / 62, (L.YS + dy) / 24, seed, 5) + .10 * np.sin((L.YS + dy) / 38 + 1)
    n = f(0, 0); m = (n > .565) & (v < .96); a[m] = L.steps(np.clip(.55 + (n - f(5, -7)) * 5, 0, 1), CLOUD, .4)[m]; a[L.YS >= hz] = NEAR[0]
    return Image.fromarray(a)

def day():
    if getattr(L, "TONE", "") == "day": return
    if px.memorial(): raise SystemExit("그날의 기록에는 밝은 톤을 쓰지 않는다")
    L.TONE = "day"; ridge, limit, grade, bar = L.ridge, px.limit, PP.grade, px.brand_bar
    L.sky = sky
    L.ridge = lambda im, hz, h, seed, cols, scale=70, trees=0: ridge(im, hz, h, seed, NEAR if tuple(cols[0]) == L.K[0] else FAR if tuple(cols[0]) == L.K[1] else cols, scale, trees)
    PP.grade = lambda im, table: im if table is PP.DAWN or table is PP.SUNRISE else grade(im, table)
    def lim(im, n=18):
        a = np.asarray(im.convert("RGB")); u, inv = np.unique(px._pack(a), return_inverse=True)
        lut = np.array([bright((int(c) >> 16, int(c) >> 8 & 255, int(c) & 255)) for c in u], np.uint8)
        return limit(Image.fromarray(lut[inv.reshape(-1)].reshape(a.shape)), max(n, 56))   # 28색이면 남는 색이 장마다 달라져 모자·얼굴 색이 깜빡인다
    px.limit = lim
    def brand(h):                                                                                    # 흰 구름 위에서도 읽히게 로고 뒤에 어두운 판
        w = int(px.FB11.getlength("밀리도트")); s = px.safe_on(); x = (px.SAFE_R if s else px.W - 5) - w; y = px.SAFE_T if s else 0
        ImageDraw.Draw(h).rectangle([x - 15, y, x + w - 1, y + 13], fill=px.NIGHT[1], outline=px.INK); bar(h)
    px.brand_bar = brand
