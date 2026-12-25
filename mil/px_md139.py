"""MD139 노칭 기동 (원리 과학, 픽셀 v3, 36초) → out/MD139/MD139.mp4 + contact.png
사용: python mil/px_md139.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_notch.py → out/px3_md139)
흐름: 노을 산골짜기에서 크게 기울며 꺾는 전투기 → 내려다보는 레이더와 땅 메아리 → 신호판(속도순, 산맥=땅) → 산맥을 도려냄 → 위에서 본 직각 선회(다가가는 몫 100→0%)
→ 봉우리가 홈으로 미끄러짐 → 노치 → 각도가 틀어지면 다시 드러남 → 올려다보는 레이더 → 다른 방향 레이더 → 첫 장면으로(기체가 수평으로 돌아옴, 땅도 0초로 이어짐).
%는 전투기 속도 중 레이더 쪽 몫 = cos(각도). 특정 기종·레이더·지역 아님."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
from PIL import ImageFilter
import px_tank_mat as TK
px.SAFE = True; TK.setup()
D = "out/px3_md139"; ep = Ep("MD139", 36.0, D, colors=40); A = ep.anc
T1, T2, T3, T4, T5, T6, T7, T8, T9, T10, T11, END = 3.0, 6.2, 9.0, 11.8, 15.2, 17.8, 20.8, 23.2, 26.2, 29.2, 32.4, 36.0
F = 15                                                                                          # 3D 장면은 1초에 15장
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * in_out(seg(t, a, b))
fr = lambda n, i, m: f"{n}{int(clamp(i, 0, m - 1)):03d}"
GR = np.array((.78, .74, .80), np.float32)
@lru_cache(260)
def lay(n):
    """도트로 바꾼 3D 층(파일에 저장해 두고 다시 씀)"""
    f, src = f"{D}/{n}_ly.png", f"{D}/{n}_oid.png"
    if os.path.exists(f) and os.path.getmtime(f) > max(os.path.getmtime(src), os.path.getmtime(__file__) if os.environ.get("MIL_RELAY") else 0): return Image.open(f).convert("RGBA")
    land = n[:2] in ("ht", "lt", "tt"); im = L.toon3(D, n, bands=(.40, .74) if land else (.42, .80), hz=None, grime=.06)[0]
    if land:                                                                                    # 노을 색으로 가라앉히고 먼 산은 안개에 묻는다
        a = np.array(im); q = a[..., :3].astype(np.float32); lum = q.mean(-1); hi = lum > 128; q *= GR; q[hi] = q[hi] * (1.16, 1.03, .86); a[..., :3] = np.clip(q, 0, 255)
        al = np.asarray(Image.open(f"{D}/{n}_alb.png").convert("RGB")).astype(int); wa = (np.abs(al - (100, 154, 170)).sum(-1) < 26) & (lum > 60); a[wa, :3] = Q[2]; a[wa & (lum > 118), :3] = Q[3]; a[wa & hi & ((YS * 3 + (XS // 9) * 5) % 17 < 2), :3] = K[5]      # 강: 물빛 + 노을 반짝임
        if n[:2] != "tt":
            hz = A(n)["hz"][1]; v = np.clip(1 - (YS - hz + 4) / 118, 0, 1) ** 1.25; m = (a[..., 3] > 0) & (v > BT * .62 + .10); a[m, :3] = np.where((XS + (BT - .5) * 120 > 270)[..., None], K[3], K[2])[m]; sm = np.asarray(Image.fromarray(np.clip(lum, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))); m2 = m & (sm < 104) & (v > .35); a[m2, :3] = K[1]   # 먼 산은 잔점 없이 큰 덩어리로
        im = Image.fromarray(a)
    g = f"{f}.{os.getpid()}.png"; im.save(g); os.replace(g, f); return im
@lru_cache(None)
def cut(n):
    q = lay(n); bb = q.getbbox(); return q.crop(bb), {k: (v[0] - bb[0], v[1] - bb[1]) for k, v in A(n).items()}
def stick(im, n, x, y, s=1.0):
    """기체 그림의 가운데(c)를 (x, y)에. 반환: 화면 앵커"""
    q, a = cut(n)
    if s != 1: q = q.resize((max(1, round(q.width * s)), max(1, round(q.height * s))), Image.NEAREST)
    ox, oy = round(x - a["c"][0] * s), round(y - a["c"][1] * s); im.paste(q, (ox, oy), q); return {k: (v[0] * s + ox, v[1] * s + oy) for k, v in a.items()}
def shade(im, n, x, y, s=1.0, k=.62):
    """땅에 떨어진 기체 그림자"""
    q, a = cut(n); q = q.resize((max(1, round(q.width * s)), max(1, round(q.height * s))), Image.NEAREST); m = np.zeros((H, W), bool); al = np.asarray(q)[..., 3] > 0; ox, oy = round(x - a["c"][0] * s), round(y - a["c"][1] * s)
    x0, y0, x1, y1 = max(0, ox), max(0, oy), min(W, ox + q.width), min(H, oy + q.height)
    if x1 > x0 and y1 > y0: m[y0:y1, x0:x1] = al[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    return put(im, K[0], m & (BT < k))
def flames(im, a, t, r=5, k=1.0):
    d = np.array(a["tail"]) - np.array(a["nose"]); d = d / max(1, np.hypot(*d))
    for e in ("e0", "e1"): im = fire(im, [(a[e][0] + d[0] * i * r * .95 * k, a[e][1] + d[1] * i * r * .95 * k, r * (1 - i * .10)) for i in range(8)], int(t * 15) % 97)
    return im
def cone(im, p, ang, half, r1, t, r0=8, col=(CREAM[2], Q[3], Q[2]), dens=.16, sp=95, back=False):
    """전파 부채꼴: 옅은 점 + 흘러가는 파면(back=돌아오는 쪽)"""
    r = np.hypot(XS - p[0], YS - p[1]); th = (np.degrees(np.arctan2(YS - p[1], XS - p[0])) - ang + 180) % 360 - 180; m = (np.abs(th) < half) & (r > r0) & (r < r1); e = 1 - .45 * r / max(1, r1)
    if not back: im = put(im, col[2], m & (BT < dens * e)); im = put(im, col[1], m & (np.abs(th) > half - 1.1) & (BT < .55))
    ph = (r + t * sp if back else r - t * sp) % 27; im = put(im, col[1], m & (ph < 3.2) & (BT < .85 * e)); return put(im, col[0], m & (ph < 1.4) & (BT < .85 * e))
def arrow(im, p, q, c, w=5):
    """외곽선 있는 굵은 화살표"""
    L_ = math.hypot(q[0] - p[0], q[1] - p[1])
    if L_ < 5: return im
    ux, uy = (q[0] - p[0]) / L_, (q[1] - p[1]) / L_; hd = min(13, L_ * .55); b = (q[0] - ux * hd, q[1] - uy * hd); d = ImageDraw.Draw(im); hw = w * 1.7; pts = [q, (b[0] - uy * hw, b[1] + ux * hw), (b[0] + uy * hw, b[1] - ux * hw)]
    d.line([p, b], fill=INK, width=w + 4); d.line(pts + [q], fill=INK, width=5); d.line([p, b], fill=c[1], width=w); o = (uy * w * .3, -ux * w * .3); d.line([p[0] + o[0], p[1] + o[1], b[0] + o[0], b[1] + o[1]], fill=c[2], width=max(1, w // 3)); d.polygon(pts, fill=c[1]); d.polygon([q, pts[2], b], fill=c[2]); return im
CA, RA = (S[1], CREAM[1], CREAM[2]), ((110, 30, 26), L.RED, (236, 120, 70))
def lock(im, x, y, t, r=30, c=None): d = ImageDraw.Draw(im); k = 1.5 * math.sin(t * 9); px.brackets(d, [int(x - r - k), int(y - r * .8 - k), int(x + r + k), int(y + r * .8 + k)], c or L.RED, 9, 0); return im

# ---------------- 1·12) 산골짜기를 가르며 꺾는 기체 ----------------
@lru_cache(None)
def far(hz, dr, e=0): im = L.sky(hz + 26, 3, drift=dr); im = L.ridge(im, hz + 36 + e, 60 + e, 5, (K[1], K[2], K[3])); return L.ridge(im, hz + 40 + e, 34 + e // 2, 11, (K[0], K[1], K[2]), 40, 0)
def hero(t, i, j, ex=0.0):
    g = fr("ht", 54 + i, 104); hz = A(g)["hz"][1]; im = far(int(hz), int((t - (END if ex else 0)) * 6), 8).copy(); s = lay(g); im.paste(s, (0, 0), s); n = fr("hj", j, 55); a = A(n); x, y = 152 + 3 * math.sin(t * 1.7), 350 + 4 * math.sin(t * 2.3); dx, dy = x - a["c"][0], y - a["c"][1]
    v = np.array(a["tail"]) - np.array(a["nose"]); v = v / np.hypot(*v); bank = seg(j, 7, 18)
    for w in ("w0", "w1"):                                                                       # 날개 끝에서 이는 하얀 띠(크게 기울수록 짙다)
        p = (a[w][0] + dx, a[w][1] + dy); im = L.contrail(im, p, (p[0] + v[0] * 210, p[1] + v[1] * 210 + 10), 1.5, 6, t, 150, dens=.25 + .6 * bank, u1=.35 + .65 * bank, seed=6 if w == "w0" else 9)
    b = stick(im, n, x, y); im = flames(im, b, t, 6); return L.streaks(im, 250, 330, 176, 46, 8, 130, 300, int(t * 12), (K[3], K[4]))
def open_(t): return hero(t, int(t * F), t * F * 1.0 - 4)
def close_(t): k = int(math.ceil((END - t) * F - .001)); return hero(t, -k, min(k, 45), 1)

# ---------------- 2) 내려다보는 레이더 ----------------
def look(t):
    g = fr("lt", (t - T1) * F, 54); hz = A(g)["hz"][1]; im = far(int(hz), 200 + int(t * 6), 20).copy(); s = lay(g); im.paste(s, (0, 0), s)
    nj = f"lj{int(t * 12) % 12:03d}"; a = A(nj); x, y = 104, 252 + 4 * math.sin(t * 2); no = (x + (a["nose"][0] - a["c"][0]) * .62, y + (a["nose"][1] - a["c"][1]) * .62); u = out_cubic(seg(t, T1 + .2, T1 + 1.0)); G_ = (232, 436)
    ang = math.degrees(math.atan2(G_[1] - no[1], G_[0] - no[0])); im = cone(im, no, ang, 17, 40 + 220 * u, t)
    k = seg(t, T1 + 1.0, T1 + 1.7)
    if k > 0:                                                                                   # 땅 곳곳에서 되돌아오는 굵은 메아리
        d = ImageDraw.Draw(im)
        for q in range(9):
            gx, gy = 176 + (q * 47) % 128, 398 + (q * 31) % 76; r = (t * 46 + q * 17) % 52 + 5; w = 3 if r < 30 else 2; c = (K[5], K[4], K[3])[min(2, int(r / 20))]
            if r < 52 * k + 5: an = math.degrees(math.atan2(no[1] - gy, no[0] - gx)); d.arc([gx - r, gy - r, gx + r, gy + r], an - 42, an + 42, fill=INK, width=w + 2); d.arc([gx - r + 1, gy - r + 1, gx + r - 1, gy + r - 1], an - 40, an + 40, fill=c, width=w)
    lx, ly = 216 - 7 * (t - T1), 386 + 3 * math.sin(t * 2.6); im = shade(im, f"ls{int(t * 12) % 12:03d}", lx - 26, ly + 62, .30); b = stick(im, f"ls{int(t * 12) % 12:03d}", lx, ly, .36); im = flames(im, b, t, 3)
    if k > 0: r = (t * 46) % 34 + 8; ImageDraw.Draw(im).arc([lx - r, ly - r, lx + r, ly + r], 195, 260, fill=CREAM[2], width=1)
    stick(im, nj, x, y, .62); return L.dust(im, t, 20, 5, 300, 600, -30, (E[2], K[3], K[4]))
def look_an(t): return dict(lj=(104, 238), ls=(216 - 7 * (t - T1), 380))

# ---------------- 3·4·7·8) 신호판 ----------------
@lru_cache(60)
def desk(i):
    im = Image.new("RGB", (W, H), K[0]); s = lay(f"sg{i:03d}"); im.paste(s, (0, 0), s); a = np.array(im).astype(np.float32); v = np.clip((YS - 90) / 190, 0, 1)      # 뒷벽은 어둡게 물려서 판과 간판이 먼저 보이게
    rack = np.clip((YS - 262) / 10, 0, 1); o = np.asarray(Image.open(f"{D}/sg{i:03d}_alb.png").convert("RGB")).astype(int); base = np.asarray(Image.open(f"{D}/sg014_alb.png").convert("RGB")).astype(int)
    k = np.where(YS < 262, .34 + .30 * v, 1.0); fg = (np.abs(o - base).sum(-1) > 12) & (i != 14); k = np.where(fg, 1, k); return Image.fromarray((a * k[..., None]).astype(np.uint8))
def sweep(im, t, i):
    """판 위를 훑는 빛줄기 + 깜빡이는 등"""
    a = A(f"sg{i:03d}"); l, r = a["l"], a["r"]; u = (t * .42) % 1; x, y = l[0] + (r[0] - l[0]) * u, l[1] + (r[1] - l[1]) * u; X2, Y2 = x + (-150 * -.28), y - 128; d = ImageDraw.Draw(im)
    for q in range(0, 100, 3): xx, yy = x + (X2 - x) * q / 100, y - 6 + (Y2 - y) * q / 100; d.point([xx, yy], fill=C3["teal"][2]); d.point([xx + 1, yy], fill=CREAM[2] if q % 9 == 0 else C3["teal"][2])
    for q in range(10):
        if int(t * 3 + q * 1.7) % 3 == 0: d.rectangle([14 + q * 36, 112 + (q * 53) % 120, 16 + q * 36, 114 + (q * 53) % 120], fill=(K[4], K[5], O[2])[q % 3])
    return L.dust(im, t, 14, 5, 200, 560, -10, (K[2], K[3], S[1]))
def sgi(t):
    if t < T3: return 0
    if t < T6: return int(clamp((t - T3 - .35) * 12, 0, 14))
    return 15 + int(clamp((t - T6 - .25) * 11, 0, 23))
def table(t):
    i = sgi(t); im = sweep(desk(i).copy(), t, i); a = A(f"sg{i:03d}")
    if T3 + .35 < t < T3 + 1.8:                                                                  # 산맥이 깎여 내려앉으며 날리는 부스러기
        im = L.debris(im, t - T3 - .35, 26, a["zero"][0] + 20, a["zero"][1] - 90, 3, (30, 120), (-170, -10), 150, 1.3, (K[4], E[2], CREAM[1]))
    if t < T3 + 2.8 and int(t * 6) % 6: lock(im, a["jet"][0], a["jet"][1], t, 34, O[2])
    return im

# ---------------- 5·6·9·11) 위에서 본 그림 ----------------
EN = (182, 264)
def hdg(t): return 90 * (1 - (lambda q: q * q * (3 - 2 * q))(clamp((int((t - T4) * F) - 10) / 36)))     # 90=레이더 정면, 0=직각
def wob_(t): u = t - T8; return 30 * math.sin(max(0, u - .35) * 2.9) * min(1, max(0, u - .35) * 1.5)
def ground(i, t): im = lay(fr("tt", i, 139)).convert("RGB"); return im
def share(t):
    if t < T4 + 5.95: return max(0, math.sin(math.radians(hdg(t))))
    return abs(math.sin(math.radians(wob_(t))))
def top(t):
    im = ground((t - T4) * F, t); h = hdg(t); n = fr("tj", round((90 - h) / 3), 31); x, y = 156, 418 + 3 * math.sin(t * 2); s = .92; im = shade(im, n, x - 46, y + 44, .62)
    im = shade(im, f"ek{int(t * 12) % 12:03d}", EN[0] - 40, EN[1] + 60, .42); im = cone(im, (EN[0], EN[1] + 38), 90 + (180 - x) * .12 + 3, 21, 260, t, dens=.13); u = share(t); hx, hy = math.cos(math.radians(h)), -math.sin(math.radians(h))
    if u > .08: im = cone(im, (x, y - 46), -90 + 6, 20, 104, t, 4, (K[5], K[4], K[3]), back=False, sp=60, dens=0)
    stick(im, f"ek{int(t * 12) % 12:03d}", *EN, .60); b = stick(im, n, x, y, s); im = flames(im, b, t, 4)
    k = seg(t, T4 + .5, T4 + .9)
    if k > 0: q = 96; im = arrow(im, (x + hx * 58, y + hy * 58), (x + hx * (58 + 54 * k), y + hy * (58 + 54 * k)), CA, 5)                                          # 나는 방향·빠르기(늘 같은 길이)
    if k > 0 and u > .06: X = x - 74; im = arrow(im, (X, y + 40), (X, y + 40 - 104 * u * k), RA, 7)                                                            # 레이더 쪽 몫
    if t > T5 - .4 and t < T5 + 2.6:                                                                                                                         # 직각 표시
        d = ImageDraw.Draw(im); q = 15; X, Y = x + 5, y - 52; d.line([X, Y, X, Y + q + 8], fill=INK, width=1); [d.line([(X, Y + q - o), (X + q, Y + q - o), (X + q, Y + 2 * q - o)], fill=c, width=w) for o, c, w in ((0, INK, 5), (0, GOLD[1], 3))]
    return im
def wobble(t):
    h = wob_(t); im = ground(92 + (t - T8) * F, t); n = fr("tw", 12 + round(h / 3), 25); x, y = 156, 418 + 3 * math.sin(t * 2); im = shade(im, n, x - 46, y + 44, .62); e = f"ek{int(t * 12) % 12:03d}"
    im = shade(im, e, EN[0] - 40, EN[1] + 60, .42); im = cone(im, (EN[0], EN[1] + 38), 95, 21, 260, t, dens=.13); stick(im, e, *EN, .60); u = share(t); b = stick(im, n, x, y, .92); im = flames(im, b, t, 4)
    if u > .2: im = cone(im, (x, y - 46), -84, 20, 104, t, 4, (K[5], K[4], K[3]), sp=60, dens=0); lock(im, x, y, t, 62)
    return im
def two(t):
    im = ground(62 + (t - T9 - 3.0) * F, t); e = f"ek{int(t * 12) % 12:03d}"; e2 = f"e2{int(t * 12) % 12:03d}"; n = fr("tw", 12, 25); x, y = 92, 404 + 3 * math.sin(t * 2); q = out_cubic(seg(t, T10 + .5, T10 + 1.2)); B = (242 + 130 * (1 - q), 414)
    P = (112, 244); im = shade(im, n, x - 38, y + 40, .48); im = shade(im, e, P[0] - 36, P[1] + 56, .38); im = shade(im, e2, B[0] - 36, B[1] + 44, .38); im = cone(im, (P[0], P[1] + 34), 93, 19, 230, t, dens=.13)
    if q >= 1: im = cone(im, (B[0] - 50, B[1]), 182, 24, 175 * out_cubic(seg(t, T10 + 1.2, T10 + 1.7)), t, dens=.18, col=(CREAM[2], K[5], K[4]))
    stick(im, e, *P, .54); stick(im, e2, *B, .58); b = stick(im, n, x, y, .68); im = flames(im, b, t, 3)
    return lock(im, x, y, t, 50) if t > T10 + 1.6 else im

# ---------------- 10) 올려다보는 레이더 ----------------
def up(t):
    i = int(clamp((t - T9) / 3.1 * 16, 0, 15)); g = f"up{i:03d}"; a = A(g); hz = int(a["hz"][1]); im = L.sky(hz + 6, 7, drift=int(t * 7)).copy(); im = L.ridge(im, hz + 6, 40, 15, (K[1], K[2], K[3])); s = lay(g)
    x, y = 206 + 11 * (t - T9), 268 - 3 * (t - T9) + 3 * math.sin(t * 2.4); f = a["feed"]; an = math.degrees(math.atan2(y - f[1], x - f[0])); u = out_cubic(seg(t, T9 + .2, T9 + .8)); im = cone(im, f, an, 17, 30 + 330 * u, t, dens=.14); im.paste(s, (0, 0), s)
    b = stick(im, f"uj{int(t * 12) % 12:03d}", x, y, .50); im = flames(im, b, t, 3)
    if u >= 1: lock(im, x, y, t, 60)
    return L.meadow(L.dust(im, t, 22, 5, 330, 600), t, 588, 3, t * 7)

# ---------------- 글자(고정층) ----------------
def o1(h, t): px.sign(h, [30, 104, 330, 178], None); d = ImageDraw.Draw(h); px.text(d, (186, 113), "옆으로 꺾었을 뿐인데", INK, FB22, "mt"); px.text(d, (180, 145), "레이더가 놓친다?", L.RED, FB22, "mt")
def o2(h, t):
    lines(h, t, T1 + .1, "위에서 내려다보면", "땅도 메아리", GOLD[1]); a = look_an(t)
    if t > T1 + .5: tag(h, ep.at(t, 60, 236), (22, 292), "레이더")
    if t > T1 + 1.5: tag(h, ep.at(t, 262, 442), (196, 466), "땅에서 온 메아리")
    if t > T1 + 2.0: tag(h, ep.at(t, *a["ls"]), (190, 316), "전투기 메아리")
def o3(h, t):
    a = A("sg000")
    if t < T3:
        lines(h, t, T2 + .1, "메아리를 줄 세운다", "속도 순서로", GOLD[1])
        if t > T2 + .6: tag(h, ep.at(t, a["rid"][0] - 16, a["rid"][1] + 26), (26, 218), "땅")
        if t > T2 + 1.1: tag(h, ep.at(t, *a["jet"]), (236, 206), "전투기 신호")
        if t > T2 + 1.6: tag(h, ep.at(t, *a["zero"]), (40, 452), "땅과 같은 속도"); px.tag(h, (180, 468), "빠르게 다가옴 →")
    else:
        lines(h, t, T3 + .1, "땅과 같은 속도는", "통째로 지움", L.RED if t < T3 + 1.5 else GOLD[1])
        if t > T3 + 1.7: tag(h, ep.at(t, *A("sg014")["jet"]), (214, 206), "전투기만 남음")
def pct(h, t, small, u):
    v = int(round(u * 100)); title(h, 180, 104, small, CREAM[1], 1); title(h, 180, 128, f"{v}%", GOLD[1] if v > 8 else L.RED, 3)
def o5(h, t):
    pct(h, t, "레이더 쪽으로 다가가는 몫", share(t))
    if T4 + .6 < t: tag(h, ep.at(t, 212, 262), (240, 236), "레이더")
    if t > T5 + .5: tag(h, ep.at(t, 258, 418), (196, 452), "빠르기는 그대로")
def o7(h, t):
    a = A(f"sg{sgi(t):03d}")
    if t < T7:
        lines(h, t, T6 + .1, "0에 가까워지면", "빈틈으로 쏙", GOLD[1])
        if t > T6 + .4: tag(h, ep.at(t, *a["jet"]), (222, 214), "전투기 신호")
    else:
        lines(h, t, T7 + .1, "땅을 지운 빈틈", "노치", GOLD[1], sc=3)
        if t > T7 + .6: tag(h, ep.at(t, *a["jet"]), (212, 240), "여기 숨는다")
def o9(h, t):
    u = share(t); pct(h, t, "각도가 틀어지면", u)
    if t > T8 + .4: px.tag(h, (212, 456), "다시 보임" if u > .2 else "안 보임", on=u > .2)
def o10(h, t):
    lines(h, t, T9 + .1, "뒤가 하늘이면", "숨기 어렵다", L.RED)
    if t > T9 + 1.1: px.tag(h, (24, 226), "섞일 땅이 없음")
def o11(h, t):
    lines(h, t, T10 + .1, "옆에서 또 보면", "정면이 된다", GOLD[1])
    if t > T10 + .5: tag(h, ep.at(t, 124, 318), (168, 296), "여기엔 직각")
    if t > T10 + 1.6: tag(h, ep.at(t, 164, 414), (176, 466), "여기엔 정면")
def o12(h, t): px.sign(h, [30, 104, 330, 178], None); d = ImageDraw.Draw(h); px.text(d, (186, 113), "사라진 게 아니라", INK, FB22, "mt"); px.text(d, (180, 145), "땅인 척했을 뿐", L.RED, FB22, "mt")
ep.scenes = [(0, open_, lambda t: (180, 330, z(t, 0, T1, 1.0, 1.08)), o1), (T1, look, lambda t: (180, 330, z(t, T1, T2, 1.10, 1.02)), o2), (T2, table, lambda t: (210, 300, z(t, T2, T3, 1.16, 1.21) - z(t, T3, T4, 0, .05)), o3),
    (T4, top, lambda t: (180, 340, z(t, T4, T6, 1.02, 1.10)), o5), (T6, table, lambda t: (210 - 24 * in_out(seg(t, T6 + .3, T7)), 306 + 20 * in_out(seg(t, T6 + .3, T7)), z(t, T6, T7, 1.17, 1.32) + z(t, T7, T8, 0, .18)), o7),
    (T8, wobble, lambda t: (180, 340, z(t, T8, T9, 1.10, 1.03)), o9), (T9, up, lambda t: (180, 330, z(t, T9, T10, 1.02, 1.08)), o10), (T10, two, lambda t: (180, 340, z(t, T10, T11, 1.05, 1.01)), o11), (T11, close_, lambda t: (180, 330, z(t, T11, END, 1.08, 1.0)), o12)]
SFX = [(0, "whoosh_rise"), (.7, "whoosh_soft"), (1.4, "lock_beep"), (2.1, "buzz_down"), (T1, "whoosh_soft"), (3.6, "radar_ping"), (4.4, "pop_low"), (4.8, "pop_low"), (5.3, "blip_soft"), (T2, "whoosh_rise"), (6.8, "blip"), (7.3, "blip"), (7.8, "tick"), (8.4, "radar_ping"), (T3, "clank"), (9.4, "boom"), (10.7, "coin_get"), (11.3, "blip_soft"),
    (T4, "whoosh_soft"), (12.4, "radar_ping"), *[(12.7 + q * .22, "tick") for q in range(10)], (12.9, "whoosh_rise"), (15.2, "buzz_down"), (16.0, "radar_ping"), (16.9, "blip_soft"), (T6, "whoosh_soft"), (18.6, "blip"), (19.2, "whoosh_rise"), (20.0, "buzz_down"), (T7, "clank"), (21.4, "lock_beep"), (22.4, "blip_soft"),
    (T8, "whoosh_soft"), (24.0, "lock_beep"), (24.6, "buzz_down"), (25.1, "lock_beep"), (25.7, "tick"), (T9, "whoosh_rise"), (27.0, "radar_ping"), (27.5, "lock_beep"), (28.4, "blip"), (T10, "whoosh_soft"), (29.8, "whoosh_rise"), (30.6, "radar_ping"), (31.0, "lock_beep"), (31.7, "blip"), (T11, "whoosh_rise"), (33.4, "whoosh_soft"), (34.4, "radar_ping"), (35.3, "blip_soft")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "lab")
