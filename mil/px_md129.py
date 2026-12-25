"""MD129 훈련기에 무기를 4.5톤? T-50에서 태어난 경공격기 FA-50 (병기 해부, 픽셀 v3 재제작, 34초) → out/MD129/MD129.mp4 + contact.png
사용: python mil/px_md129.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_fa50_v3.py → out/MD129/px3)
흐름: 노을 구름 위를 나는 무장한 FA-50(기울기 5단계) → 등불 켜진 새벽 활주로의 기체(뼈대 = T-50) → 활주로에서 떠오름(2002.8 첫 비행)
→ 정비고: 장비를 하나씩 비춤 → 기수 단면(덮개를 걷고 안테나가 고개를 돌림, 12단계) → 기관포·경보수신기 → 야간투시·데이터링크
→ 수레의 JDAM이 날개 아래로 철컥 → 무장 게이지 약 4.5t → 새벽 활주로 연표(2011·2013·2014) → 하늘에 나란히 T-50 / FA-50 + 질문.
사실은 대본 sources에서 2곳 이상 일치한 것만. 기체는 공개 사진 수준 단순화, 무장·기수 속은 개략 그림."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
px.SAFE = True
D = "out/MD129/px3"; ep = Ep("MD129", 34.0, D); A = ep.anc
@lru_cache(None)
def sky_(hz, seed): return L.sky(hz, seed).copy()
def flame(im, x, y, t, k=1.0, ang=180.0):
    a = math.radians(ang); return fire(im, [(x + math.cos(a) * 7 * q * k, y + math.sin(a) * 7 * q * k, max(1.5, (6.5 - .75 * q) * k)) for q in range(8)], 3, 7, t=t * 4)
def clouds(im, t, v=60): return L.cloudsea(im, 452, t * v, seed=40, bob=5 * math.sin(t * .8))
# ---------------- 비행 ----------------
def fly(t):
    r = 2 + 2 * math.sin(t * 1.5 - .6); i = int(clamp(round(r), 0, 4)); n = f"fly{i}"; a = A(n); dx, dy = -4 + 5 * math.sin(t * 1.1), 14 + 7 * math.sin(t * 1.7); im = clouds(sky_(452, 3).copy(), t); tx, ty = a["tail"]; p = a["nose"]; an = math.degrees(math.atan2(ty - p[1], tx - p[0]))
    im = flame(im, tx + dx, ty + dy, t, 1.0, an); im = ep.over(im, n, dx, dy); x, y = a["tip"]; im = L.contrail(im, (x + dx, y + dy), (x + dx - 220, y + dy + 60), 2, 9, t, 300, .7, 0, 1, 7, (K[4], K[5], CREAM[1], CREAM[2]), .8)
    im = L.streaks(im, p[0] + 60, p[1] - 10, an, 26, 10, 60, 420, int(t * 15), (K[4], K[5], CREAM[1])); return L.cloud_row(im, 575, t * 260, 25, 60, 16, 40, (K[0], K[1], K[2], K[3], K[4]), 34, 720, 420, .02)
# ---------------- 새벽 활주로 ----------------
HR = A("rwy")["hz"][1] + 1
@lru_cache(None)
def rwy0():
    im = L.sky(HR, 9).copy(); im = L.ridge(im, HR, 60, 5, (K[1], K[2], K[3])); im = L.ridge(im, HR, 26, 11, (K[0], K[1], K[2]), 40, 40); im = ep.over(im, "rwy", hz=HR); dl = ep.spr("rwyF"); im = L.firelight(im, dl[0], dl[3], .7)
    g = (YS > HR) & (np.asarray(im).astype(int).sum(-1) < 100); u = np.maximum(YS - HR, 0); n = L.fbm(XS / 46, YS / 7, 12); n2 = L.fbm(XS / 9, YS / 3, 5)          # 아스팔트 결 + 노을 반사 + 타이어 자국
    im = put(im, L.steps(np.clip(.34 + (n - .5) * 1.1 + (n2 - .5) * .5 + .30 * np.exp(-u / 60), 0, 1), (K[0], K[1], K[2], S[1]), .5), g); w = np.exp(-((XS - 250 + u * .35) / (60 + u * .25)) ** 2) * np.exp(-u / 150)
    im = put(im, L.steps(np.clip(w * 1.1 + (n - .5) * .5, 0, 1), (K[2], K[3], K[4], K[5]), .5), g & (w * 1.15 + (n - .5) * 1.5 > .42 + BT * .25)); im = put(im, K[0], g & (np.abs(XS - 120 - u * .9 - 5 * np.sin(u / 30)) < 3 + u * .02) & (BT < .6))
    x = 330 - 150 * np.sin(np.clip(u / 250, 0, 1.25) * 1.45) ** 1.0; v = np.abs(XS - x); lw = 1.2 + u * .018; return put(put(im, INK, (u > 26) & (v < lw + 1.2) & g), GOLD[1], (u > 26) & (v < lw) & (n2 > .33))
def lamps(im, t):
    m = ep.mask("rwy", hz=HR) & (ep.spr("rwy", hz=HR)[2] == "lamp"); im = put(im, CREAM[2], m); g = np.zeros((H, W), bool)
    for k in (1, 2): g |= shifted(m, k, 0) | shifted(m, -k, 0) | shifted(m, 0, k) | shifted(m, 0, -k)
    return put(im, K[5], g & ~m & (BT < .45 + .25 * math.sin(t * 5)))
def runway(t):
    im = lamps(rwy0().copy(), t); g = A("taxi")["wh"]; k = YS - g[1] + 26; sm = ep.mask("taxi")[np.clip(g[1] - 8 - k * 2.6, 0, H - 1).astype(int), np.clip(XS + k * .9, 0, W - 1).astype(int)] & (k > 0); im = put(im, K[0], sm & (BT < .92)); im = put(im, INK, sm & (BT < .35)); im = ep.over(im, "taxi", hz=None); m = ep.mask("taxi") & (ep.spr("taxi")[2] == "glass"); q = (XS + YS - t * 90) % 170; im = put(im, CREAM[2], m & (q < 5)); im = put(im, Q[3], m & (q > 8) & (q < 18)); im = L.streaks(im, 350, 330, 180, 20, 3, 10, 200, int(t * 8), (K[4], K[5]))
    s = L.flow(t * 40, 50, 9, 6); im = put(im, S[1], (YS > HR + 14) & (YS < HR + 90) & (s * (1 - np.abs(YS - HR - 50) / 44) > .40 + BT * .3)); return L.meadow(L.dust(im, t, 26, 5, 200, 600, -30, (K[4], K[5], CREAM[1])), t, 566, 5, t * 8, 170)
def takeoff(t, t0=5.6, dur=2.8):
    f = (t - t0) / dur; i = int(clamp(f * 1.5) * 4.99); n = f"up{i}"; im = lamps(rwy0().copy(), t); a = A(n); e = in_cubic(clamp(f * 1.15)); x = -96 + 150 * f; y = 60 - 40 * f - 110 * e; g = 440; w = 120 * (1 - .5 * e)
    im = put(im, K[0], (((XS - 180 - x) / w) ** 2 + ((YS - g) / (15 - 6 * e)) ** 2 < 1) & (BT < .7 - .4 * e)); tx, ty = a["tail"]; im = L.smoke(im, [(tx + x - 14 * k, 432 - 4 * k + 5 * math.sin(k + t * 9), 7 + 2.4 * k) for k in range(8)], 5, (K[0], K[1], S[1], K[3]), .75 * (1 - e), 12, t=t * 5); im = flame(im, tx + x, ty + y, t, 1.2, 172); im = ep.over(im, n, x, y); im = L.streaks(im, 350, 330 + y * .3, 178, 26, 9, 20, 360, int(t * 15), (K[4], K[5], CREAM[1])); return L.meadow(im, t, 560, 5, t * 200)
# ---------------- 정비고 ----------------
@lru_cache(None)
def shed(n, k=.5): im = ep.over(Image.new("RGB", (W, H), K[0]), n, grime=.05); dl = ep.spr(n + "F", grime=.05); return L.firelight(im, dl[0], dl[3], k)
HG = A("hg")
def spot(im, m, x, y, r, t): d = ImageDraw.Draw(im); im = L.light_splash(im, m, x, y, r, K[5], CREAM[2], .45 + .2 * math.sin(t * 7)); d = ImageDraw.Draw(im); q = r * (.8 + .12 * math.sin(t * 6)); px.brackets(d, [x - q, y - q, x + q, y + q], GOLD[1], 7, 0); return im
def shine(im, m, t): w = (XS + YS * .6 - t * 120) % 330; return put(im, CREAM[2], m & (w < 22) & (BT < .42 - w / 70))
def hangar(t):
    im = shed("hg").copy(); m = ep.mask("hg", grime=.05); im = shine(im, m & (ep.spr("hg", grime=.05)[2] == "rock"), t); L_ = [(8.7, "nose"), (9.4, "gun"), (10.1, "bomb"), (10.6, "dl")] if t < 11.2 else [(14.1, "gun"), (15.4, "rwr")] if t < 16.8 else [(16.9, "nvg"), (18.2, "dl")]
    on = [q for q in L_ if t > q[0]]
    if on: x, y = HG[on[-1][1]]; im = spot(im, m, x, y, 26, t)
    if t > 18.2:                                                                              # 데이터링크: 등에서 퍼지는 전파
        x, y = HG["dl"]; d = ImageDraw.Draw(im); [d.arc([x - r, y - r, x + r, y + r], 200, 340, fill=(CREAM[2], GOLD[1], GOLD[0], K[3])[min(3, int(r // 36))], width=2) for r in [(t * 90 + k * 36) % 144 for k in range(4)]]
    if 14.4 < t < 15.4 and int(t * 14) % 2: x, y = HG["gun"]; px.star(ImageDraw.Draw(im), x + 12, y, 9)
    if 15.4 < t < 16.8: x, y = HG["rwr"]; d = ImageDraw.Draw(im); [d.arc([x - 4 - r, y - r, x - 4 + r, y + r], 130, 230, fill=(L.RED, K[4], K[3])[min(2, int(r // 26))], width=2) for r in [80 - (t * 90 + k * 27) % 80 for k in range(3)]]
    return L.dust(im, t * 1.5, 40, 5, 140, 560, 10, (K[4], K[5], CREAM[1]))
# ---------------- 기수 속 레이더 ----------------
def nose(t):
    n = f"nose{int((t - 11.2) * 6) % 12:02d}"; a = A(n); im = shed("back", .45).copy(); im = put(im, K[0], (BT < .35) & (YS > 0)); dy = 12 + 3 * math.sin(t * 1.4); x, y = a["dish"]; vx, vy = a["dir"][0] - x, a["dir"][1] - y; an = math.degrees(math.atan2(vy, max(8, vx))); y += dy
    im = ep.over(im, n, 0, dy, grime=.05); s, m, cls, _ = ep.spr(n, grime=.05); r = np.hypot(XS - x, YS - y); q = np.degrees(np.arctan2(YS - y, XS - x)) - an; f = (np.abs(q) < 20) & (r > 14) & (XS > x); e = 1 - np.abs(q) / 20; im = put(im, Q[2], f & (e * .42 * (1 - r / 420) > BT)); ph = (r - t * 120) % 36; im = put(im, Q[3], f & (ph < 4) & (e * 1.1 > BT)); im = put(im, CREAM[2], f & (ph < 1.6) & (e * 1.3 > BT)); return L.dust(im, t * 1.5, 34, 5, 140, 560, 10, (K[4], Q[3], CREAM[1]))
# ---------------- JDAM ----------------
def wing(t):
    im = shed("wing").copy(); u = in_out(seg(t, 20.0, 21.0)); h = 0 if u >= 1 else (1 - u) * 118; b = 2.5 * math.sin((t - 21) * 40) * math.exp(-(t - 21) * 7) if t > 21 else 0; im = ep.over(im, "cart", 0, 0, grime=.05) if True else im; im = ep.over(im, "jd", 0, h + b, grime=.05); x, y = A("wing")["pyl"]
    if 0 < u < 1: d = ImageDraw.Draw(im); [d.line([x + q * 20, y, x + q * 20, y + h + 8], fill=S[2] if int(t * 30) % 2 else S[1]) for q in (-1, 1)]
    if 21 < t < 21.5: px.star(ImageDraw.Draw(im), x, y + 6, 12 if t < 21.12 else 7); im = L.debris(im, t - 21, 24, x, y + 8, 4, (40, 130), (0, 360), 200, .5, (CREAM[2], K[5], K[4]))
    if t > 21.3: im = shine(im, ep.mask("jd", 0, 0, grime=.05), t)
    return L.dust(im, t * 1.5, 40, 5, 140, 560, 10, (K[4], K[5], CREAM[1]))
def under(t):
    """무장 총량: 아래에서 본 비행 + 게이지는 글자층"""
    im = fly(t); return im
# ---------------- 연표·마지막 ----------------
def years(t): return takeoff(t, 25.2, 2.8) if t < 28.0 else runway(t)
def pair(t):
    im = clouds(sky_(452, 3).copy(), t); f = t - 31
    for n, x, y, k in (("t50", -58, -56, 0), ("f50", 40, 62, 1)):
        x += 5 * math.sin(t * 1.3 + k * 2) - 40 * (1 - out_cubic(min(1, f / .7))) * (1 if k else -1); y += 5 * math.sin(t * 1.7 + k); a = A(n); tx, ty = a["tail"]; p = a["nose"]; im = flame(im, tx + x, ty + y, t, .7, math.degrees(math.atan2(ty - p[1], tx - p[0]))); im = ep.over(im, n, x, y)
    im = L.streaks(im, 340, 300, 190, 40, 9, 40, 400, int(t * 15), (K[4], K[5], CREAM[1])); return L.cloud_row(im, 575, t * 260, 25, 60, 16, 40, (K[0], K[1], K[2], K[3], K[4]), 34, 720, 420, .02)

z = lambda t, a, b, z0, z1, d=.8: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))
def hcam(t):
    P = [(8.4, 180, 340, 1.05), (8.7, *HG["nose"], 1.35), (9.4, *HG["gun"], 1.35), (10.1, *HG["bomb"], 1.35), (10.6, *HG["dl"], 1.3)] if t < 11.2 else [(14.0, *HG["gun"], 1.7), (15.4, *HG["rwr"], 1.7)] if t < 16.8 else [(16.8, *HG["nvg"], 1.7), (18.2, *HG["dl"], 1.35)]
    i = max([k for k, q in enumerate(P) if t >= q[0]] or [0]); a, b = P[max(0, i - 1)], P[i]; u = in_out(seg(t, b[0], b[0] + .45)) if i else 1; cx, cy, zz = (a[k] + (b[k] - a[k]) * u for k in (1, 2, 3)); return cx, cy + 10, zz + .03 * math.sin(t * 1.2)
ep.scenes = [(0, fly, lambda t: (180, 335, z(t, 0, 2.8, 1.25, 1.08))), (2.8, runway, lambda t: (180, 345, z(t, 2.8, 5.6, 1.35, 1.08))), (5.6, takeoff, lambda t: (180, 340, z(t, 5.6, 8.4, 1.15, 1.05))), (8.4, hangar, hcam), (11.2, nose, lambda t: (190, 335, z(t, 11.2, 14, 1.5, 1.08))), (14.0, hangar, hcam), (19.6, wing, lambda t: (190, 345, z(t, 19.6, 22.4, 1.3, 1.12))),
    (22.4, under, lambda t: (180, 345, z(t, 22.4, 25.2, 1.45, 1.2))), (25.2, years, lambda t: (180, 340, z(t, 25.2, 28, 1.15, 1.05) if t < 28 else z(t, 28, 31, 1.3, 1.08))), (31, pair, lambda t: (180, 335, z(t, 31, 34, 1.25, 1.05)))]
# ---------------- 글자(고정층) ----------------
def o1(h, t): d = px.sign(h, [34, 104, 326, 190], None); px.text(d, (190, 115), "훈련기에 무기를", INK, FB22, "mt"); b = px.big(h, (170, 164), f"{4.5 * out_cubic(seg(t, .1, 1.1)):.1f}", GOLD[1], scale=2); d = ImageDraw.Draw(h); px.text(d, (b[2] + 8, 152), "톤?", INK, FB22, "lt"); px.text(d, (b[0] - 12, 152), "약", INK, FB22, "rt")
def o2(h, t):
    lines(h, t, 3.0, "뼈대는 초음속 고등훈련기", "T-50", GOLD[1], sc=3)
    if t > 4: tag(h, ep.at(t, *A("taxi")["cock"]), (204, 236), "앞뒤 2인승")
def o3(h, t): lines(h, t, 5.8, "T-50 첫 비행", "2002년 8월", GOLD[1])
def o4(h, t):
    if t < 11.2:
        lines(h, t, 8.6, "같은 몸체에", "하나씩", GOLD[1]); L_ = [(8.7, "nose", "레이더"), (9.4, "gun", "기관포"), (10.1, "bomb", "정밀유도폭탄"), (10.6, "dl", "데이터링크")]
    elif t < 16.8: lines(h, t, 14.2, "달아 준 장비", "기관포" if t < 15.4 else "경보수신기", GOLD[1]); L_ = [(14.4, "gun", "20mm 기관포"), (15.7, "rwr", "레이더 경보수신기")]
    else: lines(h, t, 17.0, "달아 준 장비", "야간투시장비" if t < 18.2 else "데이터링크", GOLD[1]); L_ = [(17.2, "nvg", "조종석")]
    on = [q for q in L_ if t > q[0] + .25]
    if on: tag(h, ep.at(t, *HG[on[-1][1]]), (36, 446), on[-1][2])
def o5(h, t):
    lines(h, t, 11.4, "코끝 안에는", "레이더", GOLD[1])
    if t > 12.2: a = A("nose00"); tag(h, ep.at(t, a["dish"][0], a["dish"][1] + 30), (30, 452), "고개를 돌리는 안테나(개략)")
def o6(h, t):
    lines(h, t, 19.8, "날개 아래엔 정밀유도폭탄", "JDAM", GOLD[1], sc=3)
    if t > 21.3: x, y = A("wing")["pyl"]; tag(h, ep.at(t, x + 20, y + 14), (196, 446), "철컥")
def o7(h, t):
    v = 4.5 * out_cubic(seg(t, 22.6, 24.0)); k = pop(t, 22.5); title(h, 180, 110 + k, "무장은 최대 약", CREAM[2], 1); title(h, 180, 138 + k, f"{v:.1f}톤", GOLD[1], 3, w=3); d = ImageDraw.Draw(h); d.rectangle([50, 456, 290, 474], fill=INK, outline=CREAM[1]); n = 18
    for q in range(n): x = 54 + q * 13; d.rectangle([x, 460, x + 10, 470], fill=(GOLD[1] if q < 12 else K[4] if q < 15 else L.RED) if q < v / 4.5 * n else K[1])
def o8(h, t):
    if t < 26.6: lines(h, t, 25.4, "FA-50 첫 비행", "2011년", GOLD[1])
    elif t < 28: lines(h, t, 26.6, "FA-50 1호기", "2013년", GOLD[1])
    else:
        lines(h, t, 28.2, "낡은 F-5 대신 전력화", "2014년", GOLD[1])
def o9(h, t):
    k = pop(t, 31.2)
    if t > 31.2: d = px.sign(h, [34, 104 + k, 326, 170 + k], None); px.text(d, (185, 126 + k), "구별할 수 있나요?", INK, FB22, "mt")
    if t > 31.8:
        for n, x, y, q, s in (("t50", -58, -56, (196, 226), "T-50 훈련기"), ("f50", 40, 62, (40, 452), "FA-50 경공격기")): p = A(n)["cock" if n == "t50" else "bomb"]; tag(h, ep.at(t, p[0] + x, p[1] + y), q, s)
ep.scenes = [(*q, o) for q, o in zip(ep.scenes, (o1, o2, o3, o4, o5, o4, o6, o7, o8, o9))]; ep.shakes = [(21.0, 2)]
SFX = [(0, "launch_roar")] + [(.1 + i * .11, "tick") for i in range(9)] + [(1.2, "coin_get"), (2.0, "whoosh_soft"), (2.8, "whoosh_soft"), (3.0, "pop_low"), (4, "blip"), (4.9, "blip_soft"), (5.6, "launch_roar"), (5.8, "pop_low"), (7.2, "whoosh_rise"), (8.4, "clank"), (8.7, "blip"), (9.4, "blip"), (10.1, "blip"), (10.6, "blip"), (11.2, "whoosh_rise"), (11.4, "pop_low"), (12.2, "radar_ping"), (13.2, "radar_ping"), (14, "whoosh_soft"), (14.2, "pop_low"), (14.4, "hit_crunch"), (14.8, "hit_crunch"), (15.4, "lock_beep"), (16.1, "alarm_2tone"), (16.8, "whoosh_soft"), (17, "pop_low"), (17.6, "blip_soft"), (18.2, "pop_low"), (18.4, "radar_ping"), (19.1, "blip"), (19.6, "whoosh_soft"), (19.8, "pop_low"), (20.1, "buzz_down"), (21, "hit_crunch"), (21.02, "clank"), (21.8, "blip_soft"), (22.4, "launch_roar")] + [(22.6 + i * .12, "tick") for i in range(11)] + [(24, "coin_get"), (25.2, "launch_roar"), (25.4, "pop_low"), (26.6, "pop_low"), (27.4, "whoosh_rise"), (28, "whoosh_soft"), (28.2, "pop_low"), (29.2, "clank"), (30.2, "blip_soft"), (31, "whoosh_rise"), (31.2, "pop_low"), (31.8, "blip"), (32.6, "whoosh_soft"), (33.4, "blip_soft")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "horizon")
