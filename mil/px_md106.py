"""MD106 방공식별구역(KADIZ) (화풍 v3, 34초) → out/MD106/MD106.mp4 + contact.png
사용: python mil/px_md106.py [--still 초…|--preview 초…]   (3D: mil/assets_px_liner.py·assets_px_map.py → out/px3_md106: big0~4·sml·kr·jeju·south)
흐름: 노을 구름 위 여객기가 빛의 선으로 다가감 → 제주 하늘을 비스듬히 본 입체 지도(영공·방공식별구역 두 겹) → 한반도 전체 지도에 1951년 선 → 2013년 남쪽으로 넓어짐 → 다시 여객기.
선 위치·영공 범위는 개략. 글자는 모두 고정층."""
import math, os, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import px; px.SAFE = True
import assets_px_map as MP
from px_kitb import *
D, T = "out/px3_md106", 34.0; ep = K3.Ep("MD106", T, D); M = lru_cache(None)(lambda n: MP.View(D, n))
D1951, DANN, DEFF, SCAN, OK_ = 12.4, 19.4, 26.6, 8.0, 9.4
OLD = [(121.6, 32.4), (123.5, 32.5), (125.5, 32.5), (126.0, 33.0), (127.3, 33.0), (128.6, 33.8), (130.5, 34.9), (132.4, 36.0)]     # 개략: 1951년 남쪽 선
NEW = [(121.6, 30.2), (123.5, 30.2), (125.3, 30.2), (127.5, 31.8), (129.2, 33.0), (130.5, 33.6), (132.4, 34.9)]                   # 개략: 2013년 남쪽 선
IEODO, MARADO, JEJU = (125.18, 32.12), (126.27, 33.12), (126.55, 33.38); AIR = [(126.55 + .78 * math.cos(math.radians(a)), 33.32 + .50 * math.sin(math.radians(a))) for a in range(0, 361, 6)]
def dens(pts, n=60):
    P = np.array(pts, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.linspace(0, s[-1], n); return np.c_[np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])]
OLDD, NEWD = dens(OLD), dens(NEW)
def curtain(im, v, pts, h, u, t, cols, k=.5):
    """지도 위에 세운 빛의 막: 아래 진하고 위로 옅어지는 디더 + 밝은 밑줄·윗줄 + 흐르는 빛"""
    n = max(2, int(len(pts) * u)); a = np.array(im); prev = None
    for i in range(n): 
        b, q = v.px(*pts[i]), v.px(*pts[i], h)
        if prev:
            qs = [prev[0], b, q, prev[1]]; x0, x1 = max(0, int(min(p[0] for p in qs))), min(W, int(max(p[0] for p in qs)) + 2); y0, y1 = max(0, int(min(p[1] for p in qs))), min(H, int(max(p[1] for p in qs)) + 2)
            if x1 > x0 and y1 > y0:
                m = Image.new("L", (x1 - x0, y1 - y0)); ImageDraw.Draw(m).polygon([(X - x0, Y - y0) for X, Y in qs], fill=255); g = np.asarray(m) > 0; sl = (slice(y0, y1), slice(x0, x1))
                f = np.clip((YS[sl] - min(q[1], prev[1][1])) / max(8, b[1] - q[1]), 0, 1); w = .5 + .5 * math.sin(i * .5 - t * 4); a[sl][g & (f * k * (.7 + .5 * w) + .06 > BT[sl])] = cols[0]
        prev = (b, q)
    im = Image.fromarray(a); d = ImageDraw.Draw(im); B = [v.px(*p) for p in pts[:n]]; U = [v.px(*p, h) for p in pts[:n]]
    d.line([(x + 1, y + 2) for x, y in B], fill=INK, width=3); d.line(B, fill=cols[1], width=2); d.line(U, fill=cols[0], width=1); s = int(t * 14) % 6
    for x, y in B[s::6]: d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=CREAM[2])
    return im
GO, RD, WH = (GOLD[1], K[5]), (L.RED, K[4]), (S[1], CREAM[2])

# ---------------- A) 노을 구름 위 여객기 + 빛의 선 ----------------
HZ = 392
def wall(im, t, x0, k=1.0):
    """하늘에 선 빛의 막: 지평선의 먼 점에서 앞쪽으로 커지는 원근 벽"""
    fx, fy = x0, HZ - 6; nx, ny = x0 - 210, 640; m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon([(fx, fy), (nx, ny), (nx, -40), (fx, fy - 40)], fill=255); g = np.asarray(m) > 0
    u = np.clip((fx - XS) / 210, 0, 1); bot = fy + (ny - fy) * u; f = np.clip(1 - (bot - YS) / (90 + 520 * u), 0, 1); w = .5 + .5 * np.sin(np.log(u + .05) * 16 + t * 3.2); im = put(im, GOLD[1], g & (f * (.20 + .30 * w) * k > BT)); im = put(im, K[5], g & (f * w ** 4 * .55 * k > BT + .1)); d = ImageDraw.Draw(im)
    d.line([(fx, fy + 1), (nx, ny + 1)], fill=INK, width=5); d.line([(fx, fy), (nx, ny)], fill=GOLD[1], width=3); d.line([(fx, fy), (nx, ny)], fill=CREAM[2], width=1); return im
def fly(t, x, y, wx):
    dx = t * 46; im = L.cloudsea(L.sky(HZ, 3, drift=t * 9), HZ, dx, near=False); im = wall(im, t, wx); i = int(round(2 + 2 * math.sin(step(t, 12) * .8))); y = y + 4 * math.sin(t * 1.5); im = L.cloudsea_near(im, HZ, dx) if hasattr(L, "cloudsea_near") else im
    e = ep.anc(f"big{i}"); im = L.streaks(im, x + 330, y + 330, 0, 3, 7, 10 + (t * 60) % 30, 60, int(step(t, 10) * 10), (K[4], K[5])); im = ep.over(im, f"big{i}", x, y)
    if int(t * 3) % 2: d = ImageDraw.Draw(im); q = e["wing"]; d.rectangle([q[0] + x - 2, q[1] + y - 2, q[0] + x + 2, q[1] + y + 2], fill=L.RED); d.point((q[0] + x, q[1] + y), fill=CREAM[2])
    im = L.cloud_row(im, HZ + 118, dx * 1.7, 24, 66, 16, 40, tuple(K[0:5]), 34, 720, 420, .02); return L.dust(im, t, 24, 5, 200, 560, 70, (K[4], K[5], CREAM[1]))
def sa(t): return fly(t, 150 - 128 * out_cubic(seg(t, -.6, 4.8)), -12, 92 + 16 * t)
def sd(t): u = seg(t, 29, T); return fly(t, 22 + 128 * u ** 2, -12, 172 - 80 * u)

# ---------------- B) 제주 하늘: 영공보다 바깥의 구역 ----------------
SML = lru_cache(None)(lambda: ep.crop("sml").resize((58, int(58 * ep.crop("sml").height / ep.crop("sml").width)), Image.NEAREST))
@lru_cache(None)
def small():
    q = ep.crop("sml"); w = 66; a = np.asarray(q); h = int(w * q.height / q.width); r = np.asarray(q.resize((w, h), Image.BOX)); b = np.zeros((h + 2, w + 2, 4), np.uint8); b[1:-1, 1:-1, :3] = r[..., :3]; m = np.zeros((h + 2, w + 2), bool); m[1:-1, 1:-1] = r[..., 3] > 110; o = m.copy()
    for s in ((1, 0), (-1, 0), (0, 1), (0, -1)): o |= np.roll(m, s, (0, 1))
    pal = np.array([INK, K[1], S[1], CREAM[1], CREAM[2], K[3]]); f = b[..., :3].astype(int); b[..., :3] = pal[np.argmin(((f[..., None, :] - pal) ** 2).sum(-1), -1)]; b[o & ~m, :3] = INK; b[..., 3] = o * 255; return Image.fromarray(b)
def jet_ll(t): u = seg(t, 5, 12); return 124.9 + 1.45 * u, 30.9 + 1.55 * u
def sb(t):
    v = M("jeju"); im = v.frame(t, .6); lo, la = jet_ll(t)
    if t >= SCAN - .1:                                                                                       # 레이더 파문: 제주에서 퍼짐
        for r0 in (0, .8, 1.6, 2.4):
            r = (t - SCAN - r0) * 1.15
            if 0 < r < 3.0: d = ImageDraw.Draw(im); c = [v.px(JEJU[0] + r * 1.2 * math.cos(q * .1047), JEJU[1] + r * math.sin(q * .1047), .15) for q in range(61)]; [d.line([c[i], c[i + 1]], fill=(K[5], GOLD[1])[i % 2]) for i in range(60) if (i + int(t * 10)) % 3]
    im = curtain(im, v, NEWD, .85, out_cubic(seg(t, 5.1, 6.3)), t, GO, .42); im = curtain(im, v, AIR, .42, out_cubic(seg(t, 5.6, 6.8)), t, WH, .34)
    x, y = v.px(lo, la); q = small(); sh = np.zeros((H, W), bool); X, Y = int(x) - q.width // 2, int(y) - q.height // 2; a = np.asarray(q)[..., 3] > 0; big_ = Image.new("L", (W, H)); big_.paste(255, (X - 14, Y + 12), Image.fromarray(a)); im = put(im, L.Q[0], (np.asarray(big_) > 0) & (BT < .8)); hx, hy = v.px(lo, la, .7)
    for i in range(9): b = v.px(lo - .10 * i - .14, la - .107 * i - .15, .7); im = L.smoke(im, [(b[0], b[1], 5 - i * .4)], 3 + i, (S[1], CREAM[1], CREAM[2]), .8 - i * .07, 5, t=t)
    im.paste(q, (int(hx) - q.width // 2, int(hy) - q.height // 2), q); return im

# ---------------- C) 한반도 전체 지도 → 남쪽 가까이 ----------------
def band(im, v, u, t):
    P = [v.px(*p) for p in OLDD] + [v.px(*p) for p in NEWD[::-1]]; m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon(P, fill=255); g = (np.asarray(m) > 0) & (XS < W * u); w = np.sin((XS + YS) / 16 - t * 3); return put(im, GOLD[1], g & (.20 + .10 * w > BT))
def beacon(im, v, p, t, c):
    x, y = v.px(*p); d = ImageDraw.Draw(im)
    for k in range(2): r = (t * .8 + k * .5) % 1; d.ellipse([x - 4 - r * 14, y - 2 - r * 8, x + 4 + r * 14, y + 2 + r * 8], outline=c)
    d.ellipse([x - 5, y - 3, x + 5, y + 3], fill=INK); d.ellipse([x - 3, y - 2, x + 3, y + 2], fill=c); d.line([x, y, x, y - 14], fill=INK, width=3); d.line([x, y, x, y - 14], fill=CREAM[2]); d.rectangle([x - 1, y - 17, x + 1, y - 14], fill=c); return im
def sc_(t):
    v = M("kr"); im = v.frame(t, .5); im = curtain(im, v, OLDD, .55, out_cubic(seg(t, D1951, 14.2)), t, RD, .45); return beacon(im, v, IEODO, t, K[4]) if t >= 16.8 else im
def se(t):
    v = M("south"); im = v.frame(t, .5); u = in_out(seg(t, 21.4, 24)); im = band(im, v, u, t) if u > 0 else im; im = curtain(im, v, OLDD, .35, 1, t, (K[2], S[1]), .25)
    if u > 0: im = curtain(im, v, NEWD, .7, u, t, GO, .5)
    im = beacon(im, v, IEODO, t, GOLD[1] if t > 22.6 else K[4]); return beacon(im, v, MARADO, t, CREAM[2]) if t >= 21.8 else im

# ---------------- 카메라·글자 ----------------
def ca(t): u = in_cubic(seg(t, 4.3, 5)); return 180 - 30 * u, 320 + 40 * u, 1.0 + .05 * seg(t, 0, 4.3) + 1.3 * u
def cb(t): return 180, 330, 1.45 - .42 * out_cubic(seg(t, 5, 6)) + .05 * seg(t, 6, 12)
def cc(t): x, y = M("kr").px(*IEODO); u = in_out(seg(t, 16.8, 17.9)); return 180 + (x + 30 - 180) * u, 320 + (y - 30 - 320) * u, 1.12 - .10 * out_cubic(seg(t, 12, 13)) + .9 * u
def ce(t): return 175, 330, 1.25 - .20 * out_cubic(seg(t, DANN, DANN + 1)) + .05 * seg(t, 20.4, 29)
def cd(t): return 180, 320, 1.05 - .05 * seg(t, 29, T)
def oa(h, t):
    if t > 4.7: return
    y = pop(t, 0); title(h, 180, 112 + y, "62년 만에 넓힌 하늘의 선", CREAM[1], 1); v = 66480 * out_cubic(seg(t, .1, 1.6)); r = title(h, 164, 144 + y, "6만6천" if t >= 1.6 else f"{int(v):,}", GOLD[1], 3, w=3); title(h, min(322, r[2] + 18), r[3] - 24, "㎢", CREAM[2], 1)
    if t >= 1.7: title(h, 180, 218, "2013년에 늘어난 넓이(약)", CREAM[1], 1, FB11, 1)
    if t >= 2.6: K3.tag(h, (92 + 16 * t - 30, 430), (40, 446), "방공식별구역 선")
def ob(h, t):
    v = M("jeju")
    if t < 7.6: lines(h, t, 5.2, "영공에 닿기 전", "더 바깥", GOLD[1])
    elif t < 10: lines(h, t, 7.6, "다가오는 항공기를", "미리 식별", GOLD[1])
    elif t < 11.85: lines(h, t, 10, "방공식별구역", "영공은 아님", CREAM[2])
    if t >= 5.9: K3.tag(h, ep.at(t, *v.px(125.75, 30.6, .4)), (196, 446), "방공식별구역")
    if t >= 6.8: K3.tag(h, ep.at(t, *v.px(127.33, 33.3, .3)), (246, 322), "영공")
    lo, la = jet_ll(t); x, y = ep.at(t, *v.px(lo, la, .7)); ok = t >= OK_; d = ImageDraw.Draw(h); r = 40 - int(8 * out_cubic(seg(t, SCAN, OK_)))
    if t >= SCAN: px.brackets(d, [x - r + 6, y - r + 8, x + r - 6, y + r - 8], GOLD[1] if ok else L.RED, 8)
    if t >= 7.0: px.tag(h, (max(18, int(x) - 100), int(y) - 44), "식별 완료" if ok else "누구지?", ramp=GOLD if ok else CREAM)
def oc(h, t):
    if t < 14.6: lines(h, t, D1951, "처음 그은 하늘의 선", "1951년 3월", GOLD[1])
    elif t < 16.8: lines(h, t, 14.6, "1951년 3월, 선을 그은 곳", "미 태평양공군", CREAM[2])
    else: lines(h, t, 17, "1951년 선으로는", "이어도 = 선 밖", K[4])
    if t >= 17: K3.tag(h, ep.at(t, *M("kr").px(*IEODO)), (60, 440), "이어도")
    elif t >= 13.4: K3.tag(h, ep.at(t, *M("kr").px(124.6, 32.5, .2)), (30, 448), "1951년 선(개략)")
def oe(h, t):
    v = M("south"); y = 0
    if t < 21.4: lines(h, t, DANN + .1, "넓힌다고 발표", "2013.12.8", GOLD[1])
    elif t < DEFF: a = 66480 * out_cubic(seg(t, 21.4, 24)); title(h, 180, 112, "늘어난 넓이(약)", CREAM[1], 1); r = title(h, 166, 142, "6만6천" if t >= 24 else f"{int(a):,}", GOLD[1], 2); title(h, r[2] + 16, r[3] - 22, "㎢", CREAM[2], 1)
    else: lines(h, t, DEFF, "넓힌 선 적용", "12월 15일", GOLD[1])
    K3.tag(h, ep.at(t, *v.px(*IEODO)), (44, 420), "이어도")
    if t >= 21.8: K3.tag(h, ep.at(t, *v.px(*MARADO)), (60, 300), "마라도")
    if t >= 24: K3.tag(h, ep.at(t, *v.px(127.5, 31.8, .3)), (136, 450), "비행정보구역 남쪽 끝(개략)")
def od(h, t):
    y = pop(t, 29.1); title(h, 180, 112 + y, "1951년 → 2013년", CREAM[1], 1); r = title(h, 160, 142 + y, str(int(round(62 * out_cubic(seg(t, 29.2, 30.4))))), GOLD[1], 4, w=3); title(h, r[2] + 40, r[3] - 26, "년 만", CREAM[2], 1)
    if t >= 31.6: px.tag(h, (74, 446), "영공"); px.tag(h, (112, 446), "그보다 바깥"); px.tag(h, (184, 446), "방공식별구역", ramp=GOLD)

ep.scenes = [(0, sa, ca, oa), (5.0, sb, cb, ob), (12.0, sc_, cc, oc), (DANN, se, ce, oe), (29.0, sd, cd, od)]
ep.shakes = [(DEFF, 2)]; CAPS = ep.caps; _f = ep.frame
def frame(t): return _f(t)
ep.frame = frame                                                                                 # 여러 프로세스로 나눠 그리려면 이 파일의 frame이어야 함
SFX = [(0.0, "pop_low"), (0.1, "whoosh_rise")] + [(0.1 + i * 0.075, "tick") for i in range(20)] + [(1.6, "clank"), (2.6, "blip"), (4.3, "whoosh_rise"),
       (5.0, "pop_low"), (5.2, "zap"), (SCAN, "radar_ping"), (SCAN + 0.8, "radar_ping"), (OK_, "lock_beep"), (10.0, "blip"),
       (12.0, "pop_low"), (12.4, "whoosh_soft"), (13.0, "hit_crunch"), (14.6, "blip"), (17.0, "blip_soft"), (17.4, "alarm_2tone"),
       (DANN, "pop_low"), (19.8, "hit_crunch"), (21.4, "whoosh_rise")] + [(21.5 + i * 0.12, "tick") for i in range(20)] + \
      [(23.0, "coin_get"), (24.0, "blip"), (DEFF, "hit_crunch"), (29.0, "pop_low")] + [(29.2 + i * 0.1, "tick") for i in range(12)] + [(30.4, "clank"), (31.6, "jingle_up")]
if __name__ == "__main__": ep.run(SFX, "briefing")
