"""병기 해부 범용 장면 — 제목·라벨·콜아웃은 전부 대본 args에서 받는다(다음 병기 편에서도 재사용).
kit.py 규칙: f(t, a) → 270x480 RGB, 본문 95~345. 3D 샷은 args.shot 으로 고른다(out/shots/<샷> 필요).
arms   : 3D 샷 + 배경·위치·확대, 사격(fire: 포구 화염·연기·흔들림), 앵커 콜아웃, 발수 카운터, 스톱워치, 칩
susp   : 궤도 차량 측면 도식(인암 유기압 현수장치). pose 키프레임(앞뒤 숙이기·높이), ground=flat|bump|ridge
hpunit : 유기압 장치 단면(기체=스프링, 기름=힘 전달). 바퀴가 튀면 피스톤이 기체를 누른다
cycle  : 단계 목록에 강조가 차례로 돈다(장전 순서 등). who=auto|crew 색 구분
specs  : 공개 제원 카드 + 막대"""
import math, os
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, HUD, CYAN, F11, FB11, FB22
from kit import clamp, eout, ease, col, center_text
import episodes as EP

OL = [(34, 40, 22), (52, 60, 32), (78, 88, 48), (104, 116, 64), (140, 150, 90)]
GAS, OIL = (110, 200, 230), (214, 150, 56)

def shot(name):
    if name not in EP.SH:
        if not os.path.isfile(f"{EP.SHOTS}/{name}/anchors.json"): raise FileNotFoundError(f"3D 샷 없음: out/shots/{name} (assets_*.py로 먼저 렌더)")
        EP.SH[name] = EP.Shot(name)
    return EP.SH[name]

def bg(kind, t):
    if kind == "night": return ui.bg_night(t)
    if kind == "grid": return ui.bg_grid()
    if kind == "day": im = ui.grad((96, 140, 190), (196, 210, 200)); ui.mountains(ImageDraw.Draw(im), 250, (110, 124, 120), 3, 30); return im
    return ui.bg_dawn(t)

def keyval(keys, t, n):
    """[[t, v1, v2..]] 키프레임 → 부드럽게 보간한 n개 값"""
    if not keys: return [0] * n
    if t <= keys[0][0]: return list(keys[0][1:1 + n])
    for k0, k1 in zip(keys, keys[1:]):
        if t <= k1[0]:
            p = ease((t - k0[0]) / max(1e-6, k1[0] - k0[0])); return [k0[i] + (k1[i] - k0[i]) * p for i in range(1, n + 1)]
    return list(keys[-1][1:1 + n])

# ---------------- 3D 샷 ----------------
def arms(t, a):
    """args: shot(필수), bg=dawn|night|day|grid, dy(세로 이동, 기본 -60), dx, zoom[z0,z1](중심 center[x,y], 샷 좌표), zoom_t[t0,t1],
       speed(재생 배속), t0(샷 시작 시각), hold(이 시각에 정지), fire[초..](포구 화염, anchor=muzzle), smoke(연기 계속),
       callouts[{anchor|xy, text, at[x,y], t, until, color, num}], count{times, of, unit}, stopwatch{t0, max, label}, chip{text, at, color, blink}"""
    sh = shot(a["shot"]); st = a.get("t0", 0) + t * a.get("speed", 1.0)
    if "hold" in a: st = min(st, a["hold"])
    img, an = sh.at(max(0, st))
    dx, dy = a.get("dx", 0), a.get("dy", -60)
    zs = a.get("zoom")
    if zs:
        zt = a.get("zoom_t", [0, 2.5]); z = zs[0] + (zs[1] - zs[0]) * ease((t - zt[0]) / max(1e-6, zt[1] - zt[0]))
        cx, cy = a.get("center", [135, 240])
    else: z, cx, cy = 1.0, 135, 240
    def P(p):  # 샷 좌표 → 화면 좌표
        return ((p[0] - cx) * z + 135 + dx, (p[1] - cy) * z + 240 + dy)
    im = bg(a.get("bg", "dawn"), t)
    if z != 1.0:
        w, h = int(W * z), int(H * z); big = img.resize((w, h), Image.NEAREST)
        ox, oy = P((0, 0)); im.paste(big, (int(ox), int(oy)), big)
    else: im.paste(img, (int(dx), int(dy)), img)
    d = ImageDraw.Draw(im)
    fires = a.get("fire", []); mz = P(an["muzzle"]) if "muzzle" in an else None
    if mz:
        for i, f in enumerate(fires):
            if t >= f: ui.smoke(d, mz, t - f, i + 7, 8, (176, 160, 122), up=-0.3)
        if a.get("smoke"): ui.smoke(d, mz, (t % 1.6), 3, 6, (150, 140, 112), up=-0.6)
        for f in fires: im = ui.flash(im, mz, 12 * z ** 0.5, t - f)
        d = ImageDraw.Draw(im)
    for c in a.get("callouts", []):
        if not (c.get("t", 0.5) <= t < c.get("until", 99)): continue
        p = P(an[c["anchor"]]) if "anchor" in c else tuple(c["xy"])
        ui.callout(d, p, tuple(c["at"]), c["text"], col(c.get("color", "gold")), c.get("num"))
    cn = a.get("count")
    if cn:
        n = cn.get("of", 3); fired = sum(1 for f in cn.get("times", fires) if t >= f); x0 = W - 16 - n * 20
        for i in range(n):
            x = x0 + i * 20; c = GOLD if i < fired else (62, 70, 40)
            d.rectangle([x, 100, x + 14, 124], fill=INK); d.rectangle([x + 3, 106, x + 11, 121], fill=c); d.polygon([(x + 3, 106), (x + 11, 106), (x + 7, 101)], fill=c)
        ui.ktext(d, (x0, 128), f"{fired}/{n} {cn.get('unit', '발')}", CREAM, FB11)
    sw = a.get("stopwatch")
    if sw and t >= sw.get("t0", 0):
        s = min(sw.get("max", 99), t - sw.get("t0", 0)) * sw.get("scale", 1.0)
        ui.gauge(d, sw.get("x", 44), sw.get("y", 128), 22, clamp(s / sw.get("max_show", 15)), f"{s:.1f}s", sw.get("label", "STOPWATCH"), GOLD)
    ch = a.get("chip")
    if ch and t >= ch.get("t", 0) and (not ch.get("blink") or int(t * 4) % 2 or t > ch.get("t", 0) + 1.2):
        ui.chip(d, tuple(ch.get("at", [70, 320])), ch["text"], col(ch.get("color", "cyan")))
    for f in fires:
        if f <= t < f + 0.15: im = EP.shake(im, t, 3)
    return im

# ---------------- 현수장치 측면 도식 ----------------
def rot(p, c, ang):
    s, k = math.sin(ang), math.cos(ang); x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * k - y * s, c[1] + x * s + y * k)

def ground_fn(a, t):
    g = a.get("ground", "flat"); GY = 300
    if g == "bump":
        sp = a.get("bump_speed", 70); x0 = 300 - ((t * sp) % 420); hgt = a.get("bump_h", 16)
        return lambda x: GY - hgt * max(0, math.cos(clamp(abs(x - x0) / 26, 0, 1) * math.pi / 2)) ** 2
    if g == "ridge":  # 차체 앞 둔덕(앞쪽에 그려 차체 아래를 가림) → 내리막
        def f(x):
            if x < 136: return GY
            if x < 160: return GY - 34 * ease((x - 136) / 24)
            if x < 196: return GY - 34
            return GY - 34 + 80 * ease((x - 196) / 74)
        return f
    return lambda x: GY

def susp(t, a):
    """args: pose[[t, pitch°(+=앞 숙임), lift(px, +=높이 올림)]], ground=flat|bump|ridge, bump_speed, bump_h, x(차체 중심, 기본 135),
       kind=tank|spg|ifv, gun(포 각도°, +=위), gauge(true면 각 바퀴 기체 압축 막대), aim(포 방향 점선, aim_t·aim_len), bg=grid|day
       ridge: 앞 둔덕이 차체 아래를 가림(차체를 숨기고 포만 내밀기)"""
    im = bg(a.get("bg", "grid"), t); d = ImageDraw.Draw(im); g = ground_fn(a, t)
    gpts = [(x, g(x)) for x in range(0, W + 3, 3)]
    d.polygon(gpts + [(W, H), (0, H)], fill=(58, 52, 36)); d.line(gpts, fill=(150, 130, 84), width=2)
    pitch, lift = keyval(a.get("pose"), t, 2); ang = math.radians(pitch)
    L, cx = a.get("len", 190 if a.get("ground") != "ridge" else 130), a.get("x", 135 if a.get("ground") != "ridge" else 70)
    R, ARM = 9, 30; base = 300 - 2 * R - 12 - lift  # 차체 바닥 높이(지면 300 기준)
    c = (cx, base - 14)
    hull = [(cx - L / 2, base - 30), (cx + L / 2 - 14, base - 30), (cx + L / 2, base - 14), (cx + L / 2 - 10, base), (cx - L / 2 + 6, base), (cx - L / 2, base - 10)]
    hull = [rot(p, c, ang) for p in hull]
    nw = 6; pivots = [rot((cx - L / 2 + 26 + i * (L - 52) / (nw - 1), base - 4), c, ang) for i in range(nw)]
    wheels, comp = [], []
    for px, py in pivots:  # 트레일링 암: 피벗에서 뒤쪽(왼쪽)으로 길이 ARM, 바퀴가 땅에 닿도록 각도 결정
        best = None
        for k in range(0, 91, 3):
            aa = math.radians(k); wx, wy = px - ARM * math.cos(aa), py + ARM * math.sin(aa)
            if wy + R >= g(wx) - 0.5: best = (wx, wy, k); break
        if best is None: aa = math.radians(90); best = (px, py + ARM, 90)
        wx, wy, k = best; wy = min(wy, g(wx) - R); wheels.append((wx, wy)); comp.append(clamp(1 - k / 70))
    # 궤도
    lo = [(wx, wy + R) for wx, wy in wheels]; sp_ = rot((cx + L / 2 - 6, base - 10), c, ang); id_ = rot((cx - L / 2 + 6, base - 10), c, ang)
    d.line([id_] + [(lo[0][0] - 4, lo[0][1] - 2)] + lo + [(lo[-1][0] + 4, lo[-1][1] - 2), sp_], fill=(70, 66, 56), width=5)
    d.line([id_, sp_], fill=(70, 66, 56), width=4)
    for p in (sp_, id_): d.ellipse([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], fill=OL[1], outline=INK)
    for (px, py), (wx, wy), k in zip(pivots, wheels, comp):
        d.line([px, py, wx, wy], fill=INK, width=5); cc = tuple(int(GAS[i] * (0.45 + 0.55 * k)) for i in range(3))
        d.line([px, py, wx, wy], fill=cc if a.get("gauge") else OL[3], width=3)
        d.ellipse([wx - R, wy - R, wx + R, wy + R], fill=OL[2], outline=INK); d.ellipse([wx - 3, wy - 3, wx + 3, wy + 3], fill=OL[4])
    d.polygon(hull, fill=OL[2], outline=INK); d.line([hull[0], hull[1]], fill=OL[4], width=1)
    kind = a.get("kind", "tank"); gun = math.radians(a.get("gun", 0)) - ang
    if kind != "ifv":
        tw = 70 if kind == "tank" else 84; th = 22 if kind == "tank" else 34
        tc = (cx - 6, base - 30)
        tur = [rot(p, c, ang) for p in [(tc[0] - tw / 2, tc[1]), (tc[0] - tw / 2 + 6, tc[1] - th), (tc[0] + tw / 2 - 8, tc[1] - th), (tc[0] + tw / 2, tc[1] - 6), (tc[0] + tw / 2, tc[1])]]
        trun = rot((tc[0] + tw / 2 - 4, tc[1] - th * 0.55), c, ang); gl = 96 if kind == "tank" else 100
        muz = (trun[0] + gl * math.cos(-gun), trun[1] + gl * math.sin(-gun))
        d.line([trun, muz], fill=INK, width=6); d.line([trun, muz], fill=OL[3], width=4)
        d.polygon(tur, fill=OL[3], outline=INK)
    else:
        muz = None
    for i, k in enumerate(comp):
        if a.get("gauge"):
            x = 30 + i * 36; d.rectangle([x, 330, x + 22, 338], fill=INK); d.rectangle([x + 1, 331, x + 1 + int(20 * k), 337], fill=GAS if k < 0.6 else GOLD)
    if a.get("ground") == "ridge":  # 앞 둔덕을 차체 위에 다시 그림
        fp_ = [(x, g(x)) for x in range(136, W + 3, 3)]
        d.polygon(fp_ + [(W, H), (136, H)], fill=(70, 62, 40)); d.line(fp_, fill=(170, 150, 96), width=2)
    if a.get("aim") and muz is not None and t >= a.get("aim_t", 0.6):
        n = int(clamp((t - a.get("aim_t", 0.6)) / 0.5) * a.get("aim_len", 80))
        for k in range(0, n, 6):
            x, y = muz[0] + k * math.cos(-gun), muz[1] + k * math.sin(-gun); d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=GOLD)
    return im

# ---------------- 유기압 장치 단면 ----------------
def hpunit(t, a):
    """args: period(초, 바퀴가 튀는 주기), gas_text, oil_text, arm_text, top, show[gas,oil,arm](차례로 강조), step(강조 간격)"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im)
    per = a.get("period", 1.6); ph = (t % per) / per; push = max(0, math.sin(ph * math.pi * 2)) ** 1.5  # 0~1
    x0, x1 = 92, 178; top, bot = 112, 262
    d.rectangle([x0 - 6, top - 6, x1 + 6, bot + 6], fill=(90, 96, 100), outline=INK, width=2)
    fp = 186 - push * 30  # 떠 있는 피스톤(기체/기름 경계)
    d.rectangle([x0, top, x1, fp], fill=tuple(int(c * (0.7 + 0.3 * push)) for c in GAS))
    for k in range(int(6 + push * 10)):  # 기체 분자: 눌리면 촘촘
        r = (k * 37 + int(t * 7)) % 997; gx = x0 + 8 + r % (x1 - x0 - 16); gy = top + 6 + (r * 13) % max(8, int(fp - top - 12))
        d.rectangle([gx, gy, gx + 2, gy + 2], fill=CREAM)
    d.rectangle([x0, fp, x1, fp + 8], fill=(60, 64, 68), outline=INK)
    rod_top = 250 - push * 30
    d.rectangle([x0, fp + 8, x1, rod_top], fill=OIL)
    d.rectangle([x0 + 4, rod_top, x1 - 4, rod_top + 10], fill=(70, 74, 78), outline=INK)
    wy = 318 - push * 30  # 바퀴(아래 땅이 솟으면 바퀴·막대가 위로)
    d.rectangle([60, 340, 210, 345], fill=(58, 52, 36))
    if push > 0.05: d.polygon([(66, 341), (108, 340 - push * 30), (162, 340 - push * 30), (204, 341)], fill=(110, 96, 64))
    d.rectangle([128, rod_top + 10, 142, wy - 18], fill=(150, 156, 160), outline=INK)
    d.ellipse([112, wy - 22, 158, wy + 22], fill=OL[2], outline=INK, width=2); d.ellipse([128, wy - 6, 142, wy + 6], fill=OL[4])
    if push > 0.3: ui.ktext(d, (182, 124), "꾹", GOLD, FB22)
    items = [("gas", (8, 130), a.get("gas_text", "질소 가스 = 스프링"), CYAN, ((x0 + x1) / 2, top + 30)),
             ("oil", (262, 200), a.get("oil_text", "기름 = 힘 전달"), GOLD, ((x0 + x1) / 2, (fp + rod_top) / 2)),
             ("arm", (8, 280), a.get("arm_text", "바퀴 쪽"), CREAM, (135, bot + 20))]
    show = a.get("show", ["gas", "oil", "arm"]); stp = a.get("step", 0.6)
    for i, (k, lxy, s, cc, anc) in enumerate(items):
        if k in show and t > 0.3 + show.index(k) * stp: ui.callout(d, anc, lxy, s, cc, show.index(k) + 1)
    if a.get("top"): center_text(d, 96, a["top"], CREAM, FB11)
    return im

# ---------------- 단계 순환 ----------------
def cycle(t, a):
    """args: steps[{text, who:auto|crew|none, sub}], period(한 단계 초, 기본 0.7), start(강조 시작 초), legend{auto, crew}, top, loop"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im); st = a["steps"]; n = len(st); per = a.get("period", 0.7)
    k = int(max(0, t - a.get("start", 0.4)) / per); cur = k % n if a.get("loop", True) else min(k, n - 1)
    gap = min(36, 206 / n); y0 = 112 + (206 - gap * n) / 2
    if a.get("top"): center_text(d, 96, a["top"], CREAM, FB11)
    for i, s in enumerate(st):
        y = y0 + i * gap; c = {"crew": CYAN, "none": CREAM}.get(s.get("who"), GOLD)
        on = i == cur and t >= a.get("start", 0.4); done = (k >= n and not a.get("loop", True)) or i < cur
        d.rectangle([28, y, 242, y + gap - 8], fill=INK, outline=c if on else (62, 70, 40), width=2 if on else 1)
        d.rectangle([28, y, 34, y + gap - 8], fill=c)
        ui.ktext(d, (42, y + (gap - 8) / 2 - 7), f"{i + 1}. {s['text']}", c if on else (CREAM if done or not t >= a.get('start', 0.4) else (150, 150, 130)), FB11)
        if s.get("sub"): ui.ktext(d, (238 - F11.getlength(s["sub"]), y + (gap - 8) / 2 - 7), s["sub"], c, F11)
        if on: d.polygon([(16, y + gap / 2 - 10), (24, y + gap / 2 - 4), (16, y + gap / 2 + 2)], fill=c)
    lg = a.get("legend")
    if lg:
        yy = y0 + n * gap + 4
        d.rectangle([28, yy + 3, 36, yy + 11], fill=GOLD); ui.ktext(d, (40, yy), lg.get("auto", "자동"), CREAM, F11)
        d.rectangle([140, yy + 3, 148, yy + 11], fill=CYAN); ui.ktext(d, (152, yy), lg.get("crew", "승무원"), CREAM, F11)
    return im

# ---------------- 제원 카드 ----------------
def specs(t, a):
    """args: title, rows[{k, v, f(0~1 막대, 생략 시 막대 없음), color, hi}], foot(출처·기준), gap(행 등장 간격)"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im); rows = a["rows"]
    d.rectangle([14, 96, 256, 340], fill=INK); d.rectangle([14, 96, 256, 340], outline=GOLD)
    ui.ktext(d, (24, 104), a.get("title", "제원 (공개)"), GOLD, FB11)
    gap = min(46, 200 / len(rows))
    for i, r in enumerate(rows):
        tt = t - 0.3 - i * a.get("gap", 0.35)
        if tt < 0: continue
        y = 128 + i * gap; c = col(r.get("color", "gold"))
        ui.ktext(d, (24, y), r["k"], CREAM, F11); ui.ktext(d, (246 - FB11.getlength(r["v"]), y), r["v"], c, FB11)
        if "f" in r:
            d.rectangle([24, y + 16, 246, y + 22], fill=(40, 44, 30)); d.rectangle([24, y + 16, 24 + int(222 * r["f"] * eout(tt / 0.6)), y + 22], fill=c)
        if r.get("hi") and int(t * 4) % 2: d.rectangle([20, y - 4, 250, y + 25], outline=c)
    if a.get("foot"): ui.ktext(d, (24, 322), a["foot"], (150, 150, 130), F11)
    return im

KIT = {
    "arms": (arms, [], set(), "3D 장비 샷(args.shot). args: bg=dawn|night|day|grid, dy, dx, zoom[z0,z1]+center+zoom_t, speed, t0, hold, fire[초](포구 화염), smoke, callouts[{anchor|xy,text,at,t,until,color,num}], count{times,of,unit}, stopwatch{t0,max,max_show,label,x,y}, chip{text,at,color,t,blink}"),
    "susp": (susp, [], set(), "궤도 차량 측면 도식(유기압 현수장치). args: pose[[t,pitch°(+앞 숙임),lift]], ground=flat|bump|ridge(앞 둔덕이 차체를 가림), bump_speed, bump_h, kind=tank|spg|ifv, gun°, gauge(바퀴별 압축 막대), aim(포 방향 점선)+aim_t+aim_len, bg"),
    "hpunit": (hpunit, [], set(), "유기압 장치 단면: 바퀴가 튀면 피스톤이 기체를 누름. args: period, gas_text, oil_text, arm_text, show[gas,oil,arm], step, top"),
    "cycle": (cycle, [], set(), "단계 목록 강조 순환(장전 순서 등). args: steps[{text,who:auto|crew|none,sub}], period, start, loop, legend{auto,crew}, top"),
    "specs": (specs, [], set(), "공개 제원 카드. args: title, rows[{k,v,f,color,hi}], foot, gap"),
}
