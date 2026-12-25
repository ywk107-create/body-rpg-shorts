"""편 기본 틀: px_mdNN.py로 복사하면 편 번호·폴더 이름이 파일 이름에서 저절로 정해진다(설명은 mil/V3_GUIDE.md). 대본은 mil/specs/TEMPLATE.json을 MDNN.json으로 복사.
사용: python -X utf8 mil/px_mdNN.py --look 초 …(글자까지 넣은 정지 그림 → look.png) | --labels(글자 자리 전 구간 검사) | --preview 초 …(무음·멈춤 검사 포함) | --video 초 …(완성 mp4 점검 → video.png)
본 렌더는 직접 돌리지 말고 python -X utf8 mil/px_finish.py MDNN"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()                          # 밝은 톤. 노을·밤·그날의 기록이면 이 줄을 지운다
from px_kit3 import *
import px_ppl as PP; PP.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/px3_{ID.lower()}"; T = 6.0; BGM = "march"      # 바로 앞 편과 다른 곡
ep = Ep(ID, T, D, colors=56); A = ep.anc
@lru_cache(None)
def have(n, i):
    """--look에서만: 아직 안 뽑은 장이면 가장 가까운 장으로 대신한다(본 렌더에서는 빠진 장이 있으면 그대로 멈춘다)"""
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))   # 처음 빠르고 끝까지 조금씩 움직이는 줌
fr = lambda t, t0, n, fps=12: max(0, min(n - 1, int((t - t0) * fps)))                                   # 한 번만 재생하는 장 번호(되풀이는 int(t*12) % n)
@lru_cache(None)
def backdrop(hz, seed=5): im = L.sky(hz, seed).copy(); return L.ridge(im, hz, 40, 15, (K[1], K[2], K[3]))
def lay(n, i=None):
    """하늘·산 + 3D 한 장. n=샷 이름, i=장 번호(정지 장면은 None)"""
    q = n if i is None else K0(n, i); hz = max(60, min(560, int(A(q)["hz"][1]))) if "hz" in A(q) else None; im = backdrop(hz or 330).copy(); s = PP.seq(D, n, i if i is None else have(n, i), hz); im.paste(s, (0, 0), s); return im
def air(im, t): return L.dust(im, t, 26, 5, 250, 600, -20, (K[5], CREAM[1], E[2]))

# ---------------- 장면 그림: f(t) → 360x640 ----------------
def s1(t): return air(lay("a", int(t * 12) % 16), t)
def s2(t): return air(lay("b"), t)
# ---------------- 글자(고정층): f(h, t) ----------------
def card(h, t, no, t0, small, large, c=INK):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); px.text(d, (180, 150 + k), large, c, FB22, "mt")
def o1(h, t):
    card(h, t, 1, -1, "첫 간판 12자까지", "숫자나 질문?", L.RED)                                             # 첫 간판은 0초부터 다 보이게 t0=-1
    if t > 1.0: tag(h, ep.at(t, *A(K0("a", int(t * 12) % 16))["can"]), (40, 214), "수통")                 # ep.at = 그림 좌표 → 카메라 움직인 뒤 화면 좌표
def o2(h, t):
    card(h, t, 2, 3.1, "원리 한 줄", "대비 숫자", GOLD[0])
    if t > 3.8: tag(h, ep.at(t, *A("b")["cap"]), (226, 214), "뚜껑")
ep.scenes = [(0, s1, lambda t: (182, 330, z(t, 0, 3, 1.10, 1.02)), o1), (3, s2, lambda t: (182, 335, z(t, 3, T, 1.0, 1.08)), o2)]   # (시작초, 그림, 카메라(가운데 x, y, 배율≥1), 글자)
ep.shakes = [(3.05, 3)]                                                                               # (초, 흔들 장 수 1~3)
SFX = [(0, "whoosh_rise"), (.3, "pop_low"), (1.0, "blip_soft"), (2.0, "tick"), (3.0, "whoosh_soft"), (3.1, "pop_low"), (3.8, "blip"), (5.0, "coin_get")]
def frame(t):
    out = ep.frame(t); return px.dissolve(out, ep.frame(0), seg(t, T - .3, T)) if t > T - .3 else out     # 끝 → 첫 화면

# ---------------- 점검 도구(그대로 둔다) ----------------
def _look(t):
    try: return px.safe_view(frame(t)).resize((W, H), 0)
    except Exception as e: return f"{t}초: {type(e).__name__} {str(e)[:160]}"
def _lab(k):
    r = []; bl = Image.new("RGB", (W, H), (90, 90, 90))
    for i in range(k, int(T * 30), 4):
        try: px.overlay(bl.copy(), i / 30, ep.sc(i / 30)[3])
        except Exception as e: r.append(f"{i / 30:.2f}초 {str(e)[:120]}")
    return r
def _sheet(R, f, c=6):
    [print(r) for r in R if isinstance(r, str)]; R = [r for r in R if not isinstance(r, str)]; os.makedirs(f"out/{ID}", exist_ok=True)
    if R: s = Image.new("RGB", (366 * min(c, len(R)), 646 * -(-len(R) // c))); [s.paste(r, (i % c * 366, i // c * 646)) for i, r in enumerate(R)]; s.save(f"out/{ID}/{f}"); print(f"out/{ID}/{f}")
def _video(ts):
    import subprocess as sp
    v = f"out/{ID}/{ID}.mp4"; go = lambda *a: ["ffmpeg", "-loglevel", "error", *a, "-vf", "scale=360:640:flags=neighbor", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]; n = W * H * 3
    _sheet([Image.frombytes("RGB", (W, H), sp.run(go("-ss", str(t), "-i", v, "-frames:v", "1"), capture_output=True).stdout) for t in ts], "video.png"); p = sp.Popen(go("-i", v), stdout=sp.PIPE); B, F, k = [], [], 0
    while len(b := p.stdout.read(n)) == n:
        B = (B + [np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.int16)])[-3:]; k += 1
        if len(B) == 3: F.append((float(((np.abs(B[1] - B[0]).max(-1) > 40) & (np.abs(B[2] - B[0]).max(-1) < 12)).mean() * 100), round((k - 2) / 30, 2)))
        if min(B[-1][:, 0].max(), B[-1][:, -1].max(), B[-1][0].max(), B[-1][-1].max()) < 14: print("화면 끝이 검다:", round((k - 1) / 30, 2), "초")
    print("깜빡임 % 큰 순서(4 넘으면 그 순간을 연속 프레임으로 볼 것):", [(round(a, 1), t) for a, t in sorted(F, reverse=True)[:6]])
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor as Pool
    a = sys.argv; ts = [float(x) for x in a[2:]]
    if "--look" in a:
        with Pool(3) as p: _sheet(list(p.map(_look, ts)), "look.png")
    elif "--labels" in a:
        with Pool(4) as p: R = sum(p.map(_lab, range(4)), [])
        print(f"글자 문제 {len(R)}곳", *R[:12], sep="\n")
    elif "--video" in a: _video(ts)
    else: px.render_video(frame, T, f"out/{ID}", ID, SFX, (), bgm=BGM, only=ts if "--preview" in a else None); print("done", ID)
