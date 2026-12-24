"""MD110 1951 지평리 전투 (화풍 v3, 35초, 그날의 기록 = 차분한 추모 톤) → out/MD110/MD110.mp4 + contact.png
사용: python mil/px_md110.py [--still 초…|--preview 초…]   (3D: mil/assets_px_jipyeong.py + assets_px_map.py jpy → out/px3_md110)
흐름: 등불 켜진 눈 덮인 분지 마을(밤) → 실제 해안선 지도 → 눈 참호의 병사들 → 하늘에서 본 분지(사방의 화살표 → 원형 진지) → 밤낮이 바뀌는 참호 → 눈길 전차 행렬 → 등성이를 넘어 물러나는 행렬 → 해 뜨는 분지 → 기념관 → 추모돌 → 다시 밤의 마을.
지형·진지·화살표는 개략. 폭발 과장 없음, 글자는 고정층."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import px; px.SAFE = True
import assets_px_map as MP
from px_kitb import *
D, T = "out/px3_md110", 35.0; ep = K3.Ep("MD110", T, D, 20); A = ep.anc; M = lru_cache(None)(lambda n: MP.View(D, n)); FOG = (150, 146, 142); JP, SE, YJ = (127.63, 37.47), (126.98, 37.57), (127.49, 37.49); FOE = (186, 76, 60)
def s_vil(t): im = outdoor(ep, "vil", t, 9, night=True, water=False, moon=(286, 74, 13)); im = lamps(ep, im, "vil", t); im = mist(im, 262, 24, t, .45, (84, 96, 116), (130, 142, 158)); im = L.smoke(im, [(74 + 5 * math.sin(i + t) + i * 3, 408 - i * 13 - (t * 10) % 13, 3 + i * 1.3) for i in range(7)], 4, (K[1], K[2], S[1], S[1]), .5, 8, t=t); return snow(im, t)
def s_map(t): v = M("jpy"); im = v.frame(t, .45); return snow(tone(pin(im, v, JP, t, CREAM[2], 20)), t, 70)
def flare(im, x, y, t, k=1.0):
    """낙하산 조명탄: 천천히 내려오며 땅을 비춘다"""
    im = L.light_splash(im, YS > -1, x, y, 26, (196, 176, 140), CREAM[2], .8); d = ImageDraw.Draw(im); d.arc([x - 9, y - 30, x + 9, y - 14], 180, 360, fill=CREAM[1], width=2); d.line([x - 9, y - 22, x, y], fill=S[1]); d.line([x + 9, y - 22, x, y], fill=S[1]); d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=CREAM[2]); return im
def s_tr(t): im = outdoor(ep, "tr", t, 12, water=False); im = tone(im); return snow(im, t, 150, -24, big=1)
def s_top(t):
    im = outdoor(ep, "top", t, 12, water=False, cl=False); e = A("top"); im = tone(im); d = ImageDraw.Draw(im); R_ = [e[f"r{i}"] for i in range(24)]; u2 = out_cubic(seg(t, 10.7, 12.0))
    if t < 10.75 or u2 < 1 or True:
        for i in range(8):
            a, b = np.array(e[f"e{i}"]), np.array(R_[int(round(i * 3 + 1.15)) % 24]); a = b + (a - b) * min(1, 175 / max(1, np.linalg.norm(a - b))); u = out_cubic(seg(t, 8.1 + i * .16, 9.3 + i * .16)); b2 = a + (b - a) * (.80 + .04 * math.sin(t * 3 + i)); im = arrow(im, [a, (a + b2) / 2 + np.array([6 * math.sin(i), 4]), b2], u, FOE, 7)
    if t > 10.6:
        d = ImageDraw.Draw(im); n = int(24 * u2); p = [tuple(R_[i % 24]) for i in range(n + 1)]
        if len(p) > 1: d.line([(x, y + 3) for x, y in p], fill=INK, width=8, joint="curve"); d.line(p, fill=INK, width=8, joint="curve"); d.line(p, fill=(150, 146, 120), width=5, joint="curve"); d.line([(x, y - 1) for x, y in p], fill=CREAM[2], width=2, joint="curve")
    return snow(im, t, 90)
def s_hold(t):
    """사흘 밤낮: 밤(조명탄)과 낮이 바뀐다"""
    q = (t - 13.2) / 2.8 * 3; u = clamp(.5 + 1.3 * math.cos(2 * math.pi * q)); a = tone(outdoor(ep, "tr", t, 12, water=False)); b = outdoor(ep, "tr", t, 12, night=True, water=False, moon=(60, 150, 8)); x, y = 250 - 14 * (q % 1), 196 + 60 * (q % 1); b = flare(b, x, y, t); im = daynight(a, b, u); return snow(im, t, 150, -30, big=1)
def s_tank(t): i = int(clamp((t - 16.0) / 2.8) * 31); im = tone(outdoor(ep, f"tank{i:03d}", t, 14, water=False)); x, y = A(f"tank{i:03d}")["tk"]; im = L.dust(im, t, 46, 6, int(y) - 14, int(y) + 34, 30, ((200, 206, 210), CREAM[2], (140, 152, 168))); im = L.smoke(im, [(x - 86 - k * 12, y - 34 - k * 3 - 3 * math.sin(t * 5 + k), 4 + k * 1.7) for k in range(5)], 4, (K[1], K[2], S[1], S[1]), .55, 8, t=t); return snow(im, t, 110)
def s_far(t): n = f"far{int(t * 8) % 8:03d}"; im = tone(outdoor(ep, n, t, 15, water=False)); im = L.dust(im, t, 60, 8, 330, 560, -40, ((200, 206, 210), CREAM[2], (140, 152, 168))); return snow(im, t, 170, -44)
def s_dawn(t): im = outdoor(ep, "vil", t, 9, water=False, sun=300); im = tone(im, WARM); im = mist(im, 262, 26, t, .58, (182, 160, 140), (232, 214, 184)); im = L.smoke(im, [(74 + 5 * math.sin(i + t) + i * 3, 408 - i * 13 - (t * 10) % 13, 3 + i * 1.5) for i in range(9)], 4, (K[2], S[1], CREAM[1], CREAM[1]), .6, 8, t=t); return snow(im, t, 40)
def s_turn(t):
    """전환점: 위에서 본 분지에서 화살표가 북쪽으로 물러난다"""
    im = tone(outdoor(ep, "top", t, 12, water=False, cl=False), WARM); e = A("top"); u = in_out(seg(t, 24.4, 26.4)); g = tuple(int(FOE[i] + ((112, 110, 108)[i] - FOE[i]) * u) for i in range(3)); c = np.array(e["c"])
    for i, dx in enumerate((-96, -34, 34, 96)): a = np.array([c[0] + dx * .8, c[1] - 74 - abs(dx) * .10]); b = a + np.array([dx * .22, -20 - 88 * u]); im = arrow(im, [a, (a + b) / 2, b], 1, g, 7)
    d = ImageDraw.Draw(im); p = [tuple(e[f"r{i % 24}"]) for i in range(25)]; d.line(p, fill=INK, width=7, joint="curve"); d.line(p, fill=CREAM[2] if int(t * 2) % 2 else (214, 200, 160), width=3, joint="curve"); return snow(im, t, 50)
def s_mus(t): im = tone(outdoor(ep, "mus", t, 16, water=False, sun=310), WARM); return snow(im, t, 46, -10)
def s_smem(t): im = tone(outdoor(ep, "smem", t, 17, water=False, sun=300), WARM); return snow(im, t, 110, -8, big=1)

def zoom(z0, z1, a, b, cx=180, cy=330, dx=0): return lambda t: (cx + dx * (seg(t, a, b) - .5), cy, z0 + (z1 - z0) * in_out(seg(t, a, b)))
def c_map(t): u = in_out(seg(t, 3.4, 5.4)); x, y = M("jpy").px(*JP); return 180 + (x - 180) * .8 * u, 330 + (y - 330) * .8 * u, 1.10 + .55 * u
memo = lambda h, t, t0, a, b, c=CREAM[2]: lines(h, t, t0, a, b, c)
def o_vil(h, t): title(h, 180, 112, "사방이 포위된 마을", CREAM[1], 1); title(h, 180, 142, "사흘", CREAM[2], 3, w=3)
def o_map(h, t): memo(h, t, 2.7, "1951년 2월 13일", "양평 지평리"); v = M("jpy"); K3.tag(h, ep.at(t, *v.px(*JP, .15)), (40, 440), "지평리(위치 표시)"); K3.tag(h, ep.at(t, *v.px(*SE, .15)), (30, 236), "서울") if t < 3.9 else 0
def o_tr(h, t):
    title(h, 180, 112, "누가 지켰나", CREAM[1], 1); e = A("tr")
    for k, (n, s_, at) in enumerate((("s0", "미 23연대", (24, 446)), ("s1", "프랑스대대", (120, 420)), ("s2", "한국군도 함께", (196, 446)))):
        if t > 5.7 + k * .55: x, y = ep.at(t, *e[n]); K3.tag(h, (x, y + 40), at, s_)
    title(h, 180, 142, "세 나라 병사들", CREAM[2], 2)
def o_ring(h, t):
    if t < 10.6: title(h, 180, 112, "사방에서 다가온 중공군", CREAM[1], 1); r = title(h, 160, 142, "4", K[4], 3, w=3); title(h, r[2] + 44, r[3] - 26, "배 이상", CREAM[1], 1)
    else: memo(h, t, 10.7, "마을을 둥글게 감싼", "원형 진지")
    px.tag(h, (18, 446), "개략도")
def o_hold(h, t): n = 1 + min(2, int((t - 13.2) / 2.8 * 3)); title(h, 180, 112, "밤마다 조명탄 아래에서", CREAM[1], 1); r = title(h, 156, 142, str(n), CREAM[2], 3, w=3); title(h, r[2] + 42, r[3] - 26, "일째", CREAM[1], 1)
def o_tank(h, t): memo(h, t, 16.1, "기병연대 전차가 포위를 뚫다", "2월 15일")
def o_far(h, t): memo(h, t, 18.9, "중공군은", "북으로 물러나다", CREAM[1])
def o_dawn(h, t): memo(h, t, 21.5, "중공군에 맞서 미군이 거둔", "첫 전술적 성공") if False else (title(h, 180, 112, "중공군에 맞서 미군이 거둔", CREAM[1], 1), title(h, 180, 142, "첫 성공", CREAM[2], 2), title(h, 180, 190, "(전술적 성공)", CREAM[1], 1))
def o_turn(h, t): memo(h, t, 24.3, "전쟁의 흐름을 바꾼", "전환점"); px.tag(h, (18, 446), "개략도")
def o_mus(h, t): memo(h, t, 27.1, "경기 양평 지평리, 지금", "전투 기념관")
def o_smem(h, t): memo(h, t, 30.5, "사흘을 버틴 모든 이를", "기억합니다")
def o_end(h, t): memo(h, t, 32.9, "1951. 2. 13 ~ 15", "지평리 전투")
ep.scenes = [(0, s_vil, zoom(1.12, 1.03, 0, 2.6), o_vil), (2.6, s_map, c_map, o_map), (5.4, s_tr, zoom(1.0, 1.08, 5.4, 8), o_tr), (8.0, s_top, zoom(1.0, 1.08, 8, 13.2), o_ring), (13.2, s_hold, zoom(1.08, 1.02, 13.2, 16), o_hold), (16.0, s_tank, zoom(1.02, 1.08, 16, 18.8), o_tank),
             (18.8, s_far, zoom(1.10, 1.02, 18.8, 21.4), o_far), (21.4, s_dawn, zoom(1.02, 1.12, 21.4, 24.2), o_dawn), (24.2, s_turn, zoom(1.08, 1.0, 24.2, 27), o_turn), (27.0, s_mus, zoom(1.0, 1.12, 27, 30.4), o_mus), (30.4, s_smem, zoom(1.0, 1.05, 30.4, 32.8), o_smem), (32.8, s_vil, zoom(1.03, 1.12, 32.8, T), o_end)]
ep.blend = .3; CAPS = ep.caps; _f = ep.frame
def frame(t): return _f(t)
ep.frame = frame
SFX = [(0.0, "whoosh_soft"), (1.6, "blip_soft"), (2.8, "blip_soft"), (5.2, "whoosh_soft"), (5.4, "pop_low"), (5.8, "blip_soft"), (6.4, "blip_soft"), (7.0, "blip_soft")] + [(8.0 + k * 0.22, "tick") for k in range(8)] + [(10.6, "whoosh_soft"), (11.6, "blip_soft"), (12.0, "blip_soft"), (13.2, "whoosh_soft"), (14.13, "blip_soft"), (15.07, "blip_soft"), (15.8, "whoosh_soft")] + \
      [(16.2 + k * 0.4, "clank") for k in range(5)] + [(18.2, "blip_soft"), (18.8, "whoosh_soft"), (21.2, "whoosh_soft"), (21.4, "blip_soft"), (24.2, "blip_soft"), (26.8, "whoosh_soft"), (28.4, "blip_soft"), (30.4, "blip_soft"), (32.8, "whoosh_soft")]
if __name__ == "__main__": ep.run(SFX, "heal2")
