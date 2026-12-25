"""MD84 오두산통일전망대 (픽셀 v3, 32초, 밝은 톤) → out/MD84/MD84.mp4 + contact.png
사용: python mil/px_md84.py [--preview 초 초 …]   (3D = mil/assets_px_odu.py → out/px3_md84)
흐름: 전망 마당에서 강 건너를 보는 가족(약 2km) → 실제 지형 위로 두 강이 만나는 곳 → 해발 118m 전망대 → 망원경 렌즈 속으로 → 개풍군 들판과 송악산 → 앞마당(2024년부터 무료) → 첫 장면으로 이어짐
사실·출처는 mil/specs/MD84.json. 건물·마을은 개략, 군 시설·경계 시설은 그리지 않음. 글자는 모두 고정층."""
import math, os, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
import px_tone; px_tone.day()                                                   # 밝은 톤(사용자 확정 2026-12-25)
import px_ppl as PP, px_kit3 as K3, assets_px_odu as G
from px import W, H, INK, CREAM, GOLD, FB11, FB22, text, big, sign, seg, in_out, in_cubic, out_cubic, out_back, clamp
L = PP.setup(); px.SAFE = True; XS, YS, BT, K, S = L.XS, L.YS, L.BT, L.K, L.S
T, D = 32.0, "out/px3_md84"; ep = K3.Ep("MD84", T, D, 26); pop = K3.pop
B0, C0, D0, E0, F0, G0, H0 = 4.4, 8.7, 12.8, 15.7, 19.3, 22.6, 27.4
@lru_cache(24)
def lay(n, gr=.05, bands=(.38, .74)):
    """3D 한 장 → (물을 뚫은 그림, 물 자리, 수평선 y)"""
    im, cls, _ = L.toon3(D, n, bands=bands, grime=gr); a = np.array(im); sea = (cls == "dark") & (a[..., 3] > 0); a[sea, 3] = 0; hz = ep.anc(n).get("hz"); return Image.fromarray(a), sea, int(clamp(hz[1], -40, H)) if hz else 0
back = lru_cache(32)(lambda hz, drift: L.sky(hz, 3, drift=drift))
def scape(n, t, clouds=4, birds=0, sea=True):
    """맑은 하늘 + 흐르는 강물 + 3D 층"""
    q, s, hz = lay(n); im = back(max(60, hz), int(t * clouds)).copy()
    if sea and s.any(): im = L.ocean(im, hz, t * .6, dx=t * 2, sun=-900, swell=.8, mask=s)
    return im, q, s, hz
def gulls(im, t, n, y0, seed=3):
    d = ImageDraw.Draw(im); rn = np.random.RandomState(seed)
    for k in range(n):
        x = (rn.uniform(0, 420) + t * rn.uniform(14, 26)) % 420 - 30; y = y0 + rn.uniform(-30, 30) + 5 * math.sin(t * .9 + k); s = rn.uniform(.6, 1.1); f = 4 * s * math.sin(t * 7 + k * 2)
        for o, c in ((1, INK), (0, CREAM[2])): d.line([x - 7 * s, y - f + o, x - 2 * s, y + o, x + 2 * s, y + o, x + 7 * s, y - f + o], fill=c, width=2)
    return im
# ---------------- 장면 ----------------
def s_terr(t):
    im, q, s, hz = scape(f"terr{int(t * 12) % 24:03d}", t); gulls(im, t, 5, hz - 34); im.paste(q, (0, 0), q); return im
air = lru_cache(6)(lambda i: G.Air(D, i))
def ai(t): return int(clamp((t - B0) * 30, 0, G.NA - 2)) // 2 * 2
def s_air(t): return air(ai(t)).world(t)
def c_air(t):
    """사이 장면은 앞 장을 확대·이동해 초당 30장으로 잇는다"""
    i = clamp((t - B0) * 30, 0, G.NA - 2); v = air(ai(t)); w = G.air(i); x, y = v.px(*w["at"]); x0, y0 = v.px(*v.at); return 180 + x - x0, 320 + y - y0, max(1.0, v.span / w["span"]) + .01
def s_tel(t): im, q, s, hz = scape(f"tel{int((t - D0) * 12) % 16:03d}", t, sea=False); im.paste(q, (0, 0), q); return im
def lens(t): return ep.anc(f"tel{int((t - D0) * 12) % 16:03d}")["lens"][:2]
def c_tel(t): u = in_cubic(seg(t, D0 + 1.2, E0)); x, y = lens(E0 - .05); return 180 + (x - 180) * min(1, u * 3), 320 + (y - 320) * min(1, u * 3), 1 + .05 * seg(t, D0, D0 + 1.2) + 13 * u
def eyepiece(im, t, t0):
    """망원경 속 둥근 시야: 검은 통 + 렌즈 테두리 + 안쪽 물빛 반사. 들어갈 때 활짝 열린다"""
    r = 158 * (.35 + .65 * out_cubic(seg(t, t0, t0 + .45))) + 1.5 * math.sin(t * 2); cx, cy = 178 + 1.5 * math.sin(t * 1.3), 322 + 1.5 * math.sin(t * 1.7); a = np.array(im); q = np.hypot(XS - cx, YS - cy) + (BT - .5) * 2; ang = np.arctan2(YS - cy, XS - cx)
    e = q > r - 9 * BT - 3; a[e] = (a[e] * .55).astype(np.uint8); o = q > r; a[o] = (12, 15, 20); g = o & (q < r + 5); a[g] = (46, 54, 62); g = o & (q < r + 5) & (np.abs(ang + .9) < .7); a[g] = (150, 164, 170); g = (q > r + 13) & (q < r + 15); a[g] = (30, 36, 43); g = o & (q > r + 24) & (np.sin(ang * 60) > .55) & (q < r + 29); a[g] = (38, 45, 52)
    g = (np.abs(q - r + 15) < 2) & (np.abs(ang + 2.3) < .5) & (BT > .35); a[g] = CREAM[2]; return Image.fromarray(a)
def s_vill(t):
    im, q, s, hz = scape(f"vill{int(clamp((t - E0) * 15, 0, G.NV - 1)):03d}", t); im.paste(q, (0, 0), q); a = np.array(im); return eyepiece(Image.fromarray(a), t, E0 - .2)
def s_song(t):
    n = f"song{int(clamp((t - F0) * 15, 0, G.NS - 1)):03d}"; im, q, s, hz = scape(n, t, 8); a = np.array(q); d = np.clip((YS - 330) / 170, 0, 1); far = (a[..., 3] > 0) & (BT * .9 + .06 > .42 + d); a[far, :3] = (a[far, :3] * .45 + np.array([150, 184, 206]) * .55).astype(np.uint8); q = Image.fromarray(a); im.paste(q, (0, 0), q); return eyepiece(im, t, -9)
def s_plaza(t): im, q, s, hz = scape(f"plaza{int((t - G0) * 24) % 24:03d}", t, sea=False); gulls(im, t, 3, 236, 5); im.paste(q, (0, 0), q); return im
# ---------------- 글자(고정층) ----------------
def card(h, t, t0, small, large, unit=None, y1=188, sc=2, x=(50, 310)):
    y = pop(t, t0); d = sign(h, [x[0], 104 + y, x[1], y1 + y], small)
    if sc == 1: text(d, (180, 138 + y), large, INK, FB22, "mt"); return
    b = big(h, (180 - (0 if not unit else 6 * len(unit)), 156 + y), large, GOLD[1], scale=sc); unit and text(ImageDraw.Draw(h), (b[2] + 6, b[3] - 24), unit, INK, FB22)
def lab(h, t, x, y, s, dx, dy): x, y = ep.at(t, x, y); K3.tag(h, (x, y), (int(clamp(x + dx, 18, 274 - 12 * len(s))), int(clamp(y + dy, 196, 462))), s)
def o_a(h, t): card(h, t, -1, "강 건너 저기가 북한?", "약 2", "km")
def o_b(h, t):
    card(h, t, B0, "경기 파주 오두산 앞", "두 강이 만난다", y1=180, sc=1); v = air(ai(t))
    if t > B0 + .7: lab(h, t, *v.px(126.700, 37.742), "한강", 30, 34)
    if t > B0 + 1.3: lab(h, t, *v.px(126.695, 37.803), "임진강", 28, -44)
    if t > B0 + 2.2: lab(h, t, *v.px(*G.O, .05), "전망대", -110, 40)
def o_c(h, t):
    if t < C0 + 2.1: card(h, t, C0, "오두산 높이(해발)", str(max(1, int(118 * out_cubic(seg(t, C0, C0 + .9)) + .01))), "m")
    else: card(h, t, C0 + 2.1, "통일전망대 문 연 날", "1992. 9. 8.", y1=180, sc=1)
def o_d(h, t): t < E0 - .5 and card(h, t, D0, "망원경을 대면", "뭐가 보일까?", y1=180, sc=1)
def o_e(h, t): card(h, t, E0 + .3, "강 건너 북쪽", "황해북도 개풍군", y1=180, sc=1)
def o_f(h, t):
    card(h, t, F0, "더 멀리 북쪽엔", "개성 송악산", y1=180, sc=1); p = ep.anc(f"song{int(clamp((t - F0) * 15, 0, G.NS - 1)):03d}")["top"]; t > F0 + .5 and lab(h, t, p[0], p[1], "송악산", -96, -40)
def o_g(h, t):
    if t < G0 + 2.2: card(h, t, G0, "2024년부터 입장료", "무료")
    else: card(h, t, G0 + 2.2, "무료화 뒤 한 해 방문객", str(max(1, int(50 * out_cubic(seg(t, G0 + 2.2, G0 + 3.1)) + .01))), "만 명 넘어", x=(30, 330))
def o_h(h, t): card(h, t, H0, "강 건너 약 2km", "직접 본 적 있나요?", y1=180, sc=1)
Z = lambda a, b, z0, z1, p=(180, 320): (lambda t: (*p, z0 + (z1 - z0) * in_out(seg(t, a, b))))
ep.scenes = [(0, s_terr, Z(0, B0, 1.0, 1.10, (170, 300)), o_a), (B0, s_air, c_air, o_b), (C0, s_air, c_air, o_c), (D0, s_tel, c_tel, o_d), (E0, s_vill, Z(E0, F0, 1.0, 1.03), o_e), (F0, s_song, Z(F0, G0, 1.03, 1.0), o_f), (G0, s_plaza, Z(G0, H0, 1.0, 1.08, (180, 360)), o_g), (H0, s_terr, Z(H0, T, 1.10, 1.0, (170, 300)), o_h)]
frame = ep.frame
SFX = [(0.0, "whoosh_soft"), (.25, "pop_low"), (1.0, "blip"), (2.4, "blip_soft"), (B0, "whoosh_rise"), (B0 + .7, "blip"), (B0 + 1.3, "blip"), (B0 + 2.2, "coin_get"), (C0, "whoosh_rise")] + [(C0 + .1 + i * .1, "tick") for i in range(9)] + [(C0 + 1.0, "lock_beep"), (C0 + 2.1, "pop_low"), (C0 + 3.0, "blip"), (D0, "pop_low"), (D0 + .8, "clank"), (E0 - 1.1, "whoosh_rise"), (E0, "clank"), (E0 + .3, "pop_low"), (E0 + 1.6, "blip_soft"), (F0, "clank"), (F0 + .5, "coin_get"), (F0 + 2.0, "blip_soft"), (G0, "whoosh_soft"), (G0 + .2, "coin_get"), (G0 + 2.2, "pop_low")] + [(G0 + 2.3 + i * .1, "tick") for i in range(8)] + [(G0 + 3.2, "lock_beep"), (H0, "pop_low"), (H0 + 1.2, "blip"), (H0 + 2.6, "blip_soft")]
if __name__ == "__main__": ep.run(SFX, "horizon")
