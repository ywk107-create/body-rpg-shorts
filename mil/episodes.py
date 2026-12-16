"""군사 채널 예시 2편: M01 미사일 방어 시뮬레이션 / W01 K9 자주포 해부
python mil/episodes.py [M01|W01|all]   (3D 샷은 먼저 assets_bpy.py로 out/shots 에 렌더)"""
import sys, os, json, math, random, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, f"{ROOT}/mil", f"{ROOT}/audio"]
from PIL import Image, ImageDraw
import ui, fx as FX, look
from ui import W, H, S, INK, CREAM, GOLD, RED, HUD, CYAN
from mix import mix

FPS = 30; SHOTS = f"{ROOT}/out/shots"
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease(p): p = clamp(p); return p * p * (3 - 2 * p)
def eout(p): p = clamp(p); return 1 - (1 - p) ** 3

class Shot:
    def __init__(self, name):
        d = f"{SHOTS}/{name}"; self.files = sorted(f for f in os.listdir(d) if f.endswith(".png"))
        self.anch = json.load(open(f"{d}/anchors.json")); self.d = d; self.cache = {}
        self.pal = None  # 포스터라이즈 모드 (ui.shot_palette 로 고정 팔레트 모드 전환 가능)
    def at(self, t):
        i = min(len(self.files) - 1, int(t * 15))  # 3D는 15fps → 픽셀아트 리듬
        k = (i, look.ON)
        if k not in self.cache:
            im = Image.open(f"{self.d}/{self.files[i]}").convert("RGBA")
            self.cache[k] = ui.pixelize(look.shot(im) if look.ON else im, pal=self.pal)
        return self.cache[k], self.anch[i]

def comp(bg, shot_img, dy=0):
    bg.paste(shot_img, (0, dy), shot_img); return bg

def shake(im, t, amp=3):
    r = random.Random(int(t * 100)); return im.transform(im.size, Image.AFFINE, (1, 0, r.randint(-amp, amp), 0, 1, r.randint(-amp, amp)), fillcolor=INK)

# ======================= M01 미사일 방어 =======================
LAUNCH = ui.geo(126.0, 39.4); TARGET = ui.geo(127.4, 36.7); RADAR = ui.geo(127.3, 35.9); SAT = (232, 70)

def m_hook(t):
    sh = SH["tel"]; img, a = sh.at(t)
    im = comp(ui.bg_night(t), img, -100); d = ImageDraw.Draw(im)
    if t > 2.2:
        tx, ty = a["tail"]; ty -= 100
        ui.smoke(d, (tx, ty + 6), t - 2.2, 1, 14, (110, 116, 120), up=0.4)
        r = 6 + random.Random(int(t * 30)).randint(0, 4)
        d.ellipse([tx - r, ty - r / 2, tx + r, ty + r * 2.2], fill=(240, 130, 40)); d.ellipse([tx - r / 2, ty, tx + r / 2, ty + r], fill=(250, 230, 150))
        im = ui.bloom(im, 230, 6, 1.0); d = ImageDraw.Draw(im)
        if int(t * 4) % 2: ui.chip(d, (60, 96), "! 탄도미사일 발사 탐지", RED)
    im = ui.title_card(im, 1, "미사일이 날아오면?", eout(t / 0.4))
    if 2.2 <= t < 2.5: im = shake(im, t)
    return im

def m_map(t):
    im = ui.korea_map(t); d = ImageDraw.Draw(im)
    if int(t * 4) % 2: d.ellipse([LAUNCH[0] - 5, LAUNCH[1] - 5, LAUNCH[0] + 5, LAUNCH[1] + 5], outline=RED, width=2)
    d.rectangle([LAUNCH[0] - 2, LAUNCH[1] - 2, LAUNCH[0] + 2, LAUNCH[1] + 2], fill=RED)
    ui.radar_fan(d, RADAR, 220, 320, 120, (t * 0.8) % 1)
    d.rectangle([SAT[0] - 8, SAT[1] - 3, SAT[0] + 8, SAT[1] + 3], fill=CYAN); d.rectangle([SAT[0] - 2, SAT[1] - 6, SAT[0] + 2, SAT[1] + 6], fill=CREAM)
    if t > 0.6:
        for k in range(0, 40, 3):  # 위성 감지 빔
            u = k / 40; d.point((SAT[0] + (LAUNCH[0] - SAT[0]) * u, SAT[1] + (LAUNCH[1] - SAT[1]) * u), fill=CYAN)
        ui.chip(d, (150, 92), "열 감지", CYAN)
    tip = ui.dotted_arc(d, LAUNCH, TARGET, 40, eout(t / 3.5) * 0.55, RED)
    d.ellipse([tip[0] - 3, tip[1] - 3, tip[0] + 3, tip[1] + 3], fill=GOLD)
    ui.ktext(d, (LAUNCH[0] - 30, LAUNCH[1] - 22), "발사", RED, ui.FB11)
    ui.ktext(d, (RADAR[0] - 40, RADAR[1] + 8), "조기경보 레이더", HUD, ui.FB11)
    return ui.title_card(im, 2, "탐지", eout(t / 0.3))

def m_side(t):
    im = ui.grad((14, 16, 30), (40, 44, 78)); d = ImageDraw.Draw(im)
    for y in range(80, 320, 30): d.line([30, y, W - 10, y], fill=(30, 34, 58))
    d.line([30, 70, 30, 320], fill=CREAM); ui.ktext(d, (8, 64), "고도", CREAM, ui.FB11)
    ui.mountains(d, 320, (46, 52, 32), 7, 16)
    p0, p1 = (40, 318), (250, 318)
    prog = eout(t / 3.2)
    segs = [(0.0, 0.25, GOLD, "상승"), (0.25, 0.75, CYAN, "중간"), (0.75, 1.0, RED, "종말")]
    for a0, a1, col, lab in segs:
        n = 40
        for i in range(n):
            u = a0 + (a1 - a0) * i / n
            if u > prog: break
            x = p0[0] + (p1[0] - p0[0]) * u; y = p0[1] - math.sin(u * math.pi) * 190
            if i % 2 == 0: d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=col)
        um = (a0 + a1) / 2
        if prog > um: ui.chip(d, (p0[0] + (p1[0] - p0[0]) * um - 20, p0[1] - math.sin(um * math.pi) * 190 - 26), lab + " 단계", col)
    u = prog; x = p0[0] + (p1[0] - p0[0]) * u; y = p0[1] - math.sin(u * math.pi) * 190
    ang = math.atan2(-math.cos(u * math.pi) * 190 * math.pi, (p1[0] - p0[0]))
    d.line([x, y, x - math.cos(ang) * 10, y + math.sin(ang) * 10 * -1], fill=CREAM, width=3)
    if prog > 0.75 and int(t * 6) % 2: d.rectangle([p1[0] - 34, p1[1] - 60, p1[0] + 6, p1[1] - 2], outline=RED)
    return ui.title_card(im, 3, "궤적", eout(t / 0.3))

def m_calc(t):
    im = ui.korea_map(t, dim=True); d = ImageDraw.Draw(im)
    ui.dotted_arc(d, LAUNCH, TARGET, 40, 0.75, (130, 30, 26))
    r = 14 + 3 * math.sin(t * 6)
    d.ellipse([TARGET[0] - r * 1.4, TARGET[1] - r, TARGET[0] + r * 1.4, TARGET[1] + r], outline=RED, width=2)
    ui.ktext(d, (TARGET[0] - 46, TARGET[1] + 18), "예상 낙하 지역(예시)", RED, ui.F11)
    d.rectangle([12, 250, 150, 340], fill=ui.INK); d.rectangle([12, 250, 150, 340], outline=HUD)
    ui.ktext(d, (18, 254), "요격 수단 선택", HUD, ui.FB11)
    opts = ["L-SAM", "PAC-3", "천궁-II"]; sel = min(2, int(t * 2.2)) if t < 1.6 else 2
    for i, o in enumerate(opts):
        y = 274 + i * 20; on = i == sel
        if on: d.rectangle([16, y - 2, 146, y + 14], fill=(46, 90, 50))
        ui.ktext(d, (24, y), ("▶ " if on else "  ") + o, CREAM if on else (110, 116, 120), ui.FB11)
    if t > 1.6: ui.chip(d, (160, 300), "LOCK", RED if int(t * 6) % 2 else GOLD)
    pw = int(clamp(t / 1.5) * 118); d.rectangle([20, 326, 20 + pw, 332], fill=GOLD)
    return ui.title_card(im, 4, "계산", eout(t / 0.3))

def m_vls(t):
    sh = SH["vls"]; img, a = sh.at(t)
    im = comp(ui.bg_night(t), img, -90); d = ImageDraw.Draw(im)
    if 0.75 < t < 1.6: ui.smoke(d, (a["tail"][0], 60), t - 0.75, 3, 10, (210, 212, 206), up=-0.2)
    if a.get("ign"):
        tx, ty = a["tail"]; ty -= 90; r = 5 + random.Random(int(t * 30)).randint(0, 3)
        d.ellipse([tx - r, ty - 2, tx + r, ty + r * 3], fill=(240, 130, 40)); d.ellipse([tx - r / 2, ty, tx + r / 2, ty + r * 1.5], fill=(250, 230, 150))
        ui.smoke(d, (tx, ty + 14), t - 1.4, 5, 12, (160, 166, 168), up=0.6)
        im = ui.bloom(im, 230, 6, 1.0); d = ImageDraw.Draw(im)
    if 0.8 < t < 1.4: ui.chip(d, (140, 120), "① 사출 (콜드 런치)", CYAN)
    if t >= 1.4: ui.chip(d, (150, 120), "② 공중 점화", GOLD)
    return ui.title_card(im, 5, "요격 발사", eout(t / 0.3))

def m_hit(t):
    im = ui.grad((14, 16, 30), (70, 66, 112)); d = ImageDraw.Draw(im)
    ui.mountains(d, 330, (30, 34, 50), 9, 20)
    T = 1.8; u = clamp(t / T); hx, hy = 150, 170
    if t < T:
        ex, ey = 20 + (hx - 20) * u, 40 + (hy - 40) * u; ix, iy = 230 + (hx - 230) * u, 330 + (hy - 330) * u
        for k in range(1, 12):  # 꼬리
            d.point((ex - (hx - 20) / 60 * k, ey - (hy - 40) / 60 * k), fill=RED); d.point((ix - (hx - 230) / 60 * k, iy - (hy - 330) / 60 * k), fill=GOLD)
        d.line([ex, ey, ex - 8, ey - 8], fill=CREAM, width=3); d.line([ix, iy, ix + 5, iy + 10], fill=CREAM, width=3)
        ui.ktext(d, (ex + 6, ey - 4), "탄두", RED, ui.FB11); ui.ktext(d, (ix + 8, iy), "요격탄", GOLD, ui.FB11)
    else:
        im = ui.flash(im, (hx, hy), 26, min(0.34, (t - T) * 0.5)); d = ImageDraw.Draw(im)
        rnd = random.Random(4)
        for k in range(30):
            a_ = rnd.uniform(0, 6.28); rr = (t - T) * rnd.uniform(40, 110)
            d.rectangle([hx + math.cos(a_) * rr, hy + math.sin(a_) * rr + (t - T) ** 2 * 30, hx + math.cos(a_) * rr + 2, hy + math.sin(a_) * rr + 2 + (t - T) ** 2 * 30], fill=GOLD if k % 3 else CREAM)
        ui.chip(d, (70, 250), "직격 파괴  HIT-TO-KILL", GOLD)
    if T <= t < T + 0.3: im = shake(im, t, 4)
    return ui.title_card(im, 6, "요격", eout(t / 0.3))

def m_sum(t):
    im = ui.bg_grid(); d = ImageDraw.Draw(im)
    steps = [("발사", RED), ("위성·레이더 탐지", CYAN), ("궤적·낙하지점 계산", HUD), ("요격탄 발사", GOLD), ("직격 요격", GOLD)]
    for i, (s, col) in enumerate(steps):
        p = clamp((t - 0.2 - i * 0.45) / 0.3); y = 110 + i * 44
        if p <= 0: continue
        x = int(-200 + 224 * eout(p))
        d.rectangle([x, y, x + 220, y + 30], fill=INK); d.rectangle([x, y, x + 6, y + 30], fill=col)
        ui.ktext(d, (x + 14, y + 9), f"{i + 1}. {s}", CREAM, ui.FB11)
        if i < len(steps) - 1: d.line([x + 20, y + 31, x + 20, y + 43], fill=(110, 116, 120), width=2)
    ui.chip(d, (170, 92), "SIMULATION", (110, 116, 120))
    ui.ktext(d, (12, 334), "※ 공개 자료 기반 일반 개념도", (152, 162, 100), ui.F11)
    return ui.title_card(im, 7, "단 몇 분", eout(t / 0.3))

M01 = dict(id="M01", series="방어망 시뮬레이션", sub="탄도미사일 요격", title="북한 미사일이 날아오면 몇 분 안에 무슨 일이?",
    beats=[
        (m_hook, 3.4, "북한이 탄도미사일을 쐈다. 떨어지기까지 남은 시간은 단 몇 분.", "몇 분", "warning", [(2.2, "launch_roar"), (0.0, "alarm_2tone")], "flash",
         lambda: dict(grade="night", camera=dict(dolly=(1.0, 1.08), dolly_t=3.4, punch=[(2.2, 0.15)], shake=[(2.2, 4)], center=(120, 230)),
                      particles=[dict(type="dust", at=2.2, xy=(SH["tel"].anch[33]["tail"][0], 300), n=26), dict(type="embers", at=2.3, xy=(SH["tel"].anch[33]["tail"][0], 280), n=14)])),
        (m_map, 0, "발사 순간, 위성과 조기경보 레이더가 불꽃의 열과 궤적을 잡아내요.", "조기경보 레이더", "stealth", [(0.3, "radar_ping"), (1.3, "radar_ping"), (2.3, "radar_ping")], "push"),
        (m_side, 0, "미사일은 높이 솟았다가 포물선을 그리며 떨어져요. 노리는 건 마지막 종말 단계.", "종말 단계", "stealth", [(0.2, "whoosh_rise")], "dither"),
        (m_calc, 0, "컴퓨터가 떨어질 곳을 계산하고, 요격할 무기를 고릅니다.", "계산", "battle", [(0.4, "blip"), (0.9, "blip"), (1.6, "lock_beep")], "push"),
        (m_vls, 3.0, "천궁-II는 발사통에서 먼저 튀어나온 뒤, 공중에서 점화해요.", "공중에서 점화", "battle", [(0.8, "zap"), (1.4, "launch_roar")], "flash",
         dict(grade="night", weather="snow", slowmo=(1.25, 1.75, 0.25), camera=dict(punch=[(1.4, 0.1)]))),
        (m_hit, 0, "그리고 날아오는 미사일에 직접 부딪쳐 파괴. 직격 방식이에요.", "직격", "battle", [(1.8, "boom")], "dither",
         dict(slowmo=(1.6, 2.2, 0.25), camera=dict(punch=[(1.8, 0.22)], center=(150, 175)),
              particles=[dict(type="shockring", at=1.8, xy=(150, 170)), dict(type="sparks", at=1.8, xy=(150, 170), n=50), dict(type="debris", at=1.85, xy=(150, 170), n=24)])),
        (m_sum, 0, "발사부터 요격까지, 이 모든 게 단 몇 분 안에 벌어집니다.", "단 몇 분", "clear", [(0.3, "blip"), (0.75, "blip"), (1.2, "blip"), (1.65, "blip"), (2.1, "jingle_up")], "iris"),
    ],
    sources=["국방부 국방백서(한국형미사일방어 KAMD)", "방위사업청·LIG넥스원 천궁-II(M-SAM) 공개 자료", "국방일보"],
    note="공개 자료 기반 일반 개념도입니다. 실제 탐지·요격 절차와 시간은 상황에 따라 다르며, 특정 작전 내용을 다루지 않습니다.")

# ======================= W01 K9 자주포 =======================
FIRE = (1.3, 2.0, 2.7)

def k_hook(t):
    sh = SH["k9_hook"]; img, a = sh.at(t)
    im = comp(ui.bg_dawn(t), img, -90); d = ImageDraw.Draw(im)
    mx, my = a["muzzle"]; my -= 90; fired = sum(1 for f in FIRE if t >= f)
    for f in FIRE:
        if t >= f: ui.smoke(d, (mx, my), t - f, int(f * 10), 8, (176, 160, 122), up=-0.3)
    for f in FIRE: im = ui.flash(im, (mx, my), 12, t - f)
    d = ImageDraw.Draw(im)
    for i in range(3):  # 탄 카운터
        x = 200 + i * 20; on = i < fired
        d.rectangle([x, 92, x + 14, 116], fill=INK); d.rectangle([x + 3, 98, x + 11, 113], fill=GOLD if on else (62, 70, 40)); d.polygon([(x + 3, 98), (x + 11, 98), (x + 7, 93)], fill=GOLD if on else (62, 70, 40))
    ui.ktext(d, (196, 120), f"{fired}/3 발", CREAM, ui.FB11)
    if t > FIRE[0]: ui.gauge(d, 228, 300, 22, clamp((t - FIRE[0]) / 15 * 5.5), f"{min(15, t - FIRE[0]):.1f}s", "STOPWATCH", GOLD)
    im = ui.title_card(im, 1, "15초에 3발?", eout(t / 0.4))
    for f in FIRE:
        if f <= t < f + 0.15: im = shake(im, t, 3)
    return im

def k_cut(t):
    sh = SH["k9_cut"]; img, a = sh.at(t)
    im = comp(ui.bg_grid(), img, -110); d = ImageDraw.Draw(im)
    off = lambda p: (p[0], p[1] - 110)
    items = [("rack", (8, 110), "포탄 랙", 1), ("tray", (262, 110), "장전 트레이", 2), ("breech", (262, 300), "약실", 3), ("charge", (8, 300), "장약", 4)]
    for i, (k, xy, s, n) in enumerate(items):
        if t > 0.8 + i * 0.4: ui.callout(d, off(a[k]), xy, s, GOLD if n != 4 else CYAN, n)
    ui.chip(d, (160, 92), "절개도 CUTAWAY", CYAN)
    return ui.title_card(im, 2, "포탑 내부", eout(t / 0.3))

def k_load(t):
    sh = SH["k9_load"]; img, a = sh.at(t)
    im = comp(ui.bg_grid(), img, -100); d = ImageDraw.Draw(im)
    sx, sy = a["shell"]; sy -= 100
    if t < 2.0: ui.callout(d, (sx, sy), (12, 290), "포탄: 자동", GOLD)
    ui.callout(d, (a["tray"][0] + 40, a["tray"][1] - 100), (262, 110), "장약: 승무원", CYAN)
    p = clamp(t / 2.1); d.rectangle([20, 320, 250, 330], fill=INK); d.rectangle([22, 322, 22 + int(226 * p), 328], fill=GOLD if p < 1 else HUD)
    ui.ktext(d, (20, 304), "장전 " + ("완료" if p >= 1 else f"{int(p * 100)}%"), CREAM, ui.FB11)
    return ui.title_card(im, 3, "반자동 장전", eout(t / 0.3))

def k_fcs(t):
    im = Image.new("RGB", (W, H), (10, 22, 12)); d = ImageDraw.Draw(im)
    d.rectangle([10, 86, 260, 340], outline=HUD, width=2)
    for x in range(20, 260, 20): d.line([x, 90, x, 336], fill=(20, 46, 24))
    for y in range(96, 336, 20): d.line([12, y, 258, y], fill=(20, 46, 24))
    own, tgt = (60, 300), (200, 140)
    d.rectangle([own[0] - 4, own[1] - 4, own[0] + 4, own[1] + 4], fill=HUD); ui.ktext(d, (own[0] - 10, own[1] + 8), "K9", HUD, ui.FB11)
    p = eout(t / 1.2)
    d.line([own, (own[0] + (tgt[0] - own[0]) * p, own[1] + (tgt[1] - own[1]) * p)], fill=HUD)
    if t > 1.0:
        c = RED if int(t * 6) % 2 else GOLD
        d.line([tgt[0] - 10, tgt[1], tgt[0] + 10, tgt[1]], fill=c, width=2); d.line([tgt[0], tgt[1] - 10, tgt[0], tgt[1] + 10], fill=c, width=2)
        d.ellipse([tgt[0] - 7, tgt[1] - 7, tgt[0] + 7, tgt[1] + 7], outline=c)
    lines = ["FIRE MISSION", "현재 위치 확인 ..OK", "표적 좌표 수신 ..OK", "방위각·고각 계산 ..OK", "사격 준비 완료"]
    for i, s in enumerate(lines):
        if t > 0.3 + i * 0.45: ui.ktext(d, (18, 96 + i * 14), s, GOLD if i == 4 else HUD, ui.F11, None)
    ui.gauge(d, 216, 290, 26, clamp(t / 2.4) * 0.7, "AZ", "방위각", HUD)
    ui.timer(d, min(t * 6, 30), "", HUD)
    return ui.title_card(im, 4, "사격통제", eout(t / 0.3))

def k_mrsi(t):
    im = ui.bg_dawn(t); d = ImageDraw.Draw(im)
    d.rectangle([0, 300, W, H], fill=(62, 70, 40)); d.line([0, 300, W, 300], fill=(124, 136, 78))
    k9, tg = (30, 296), (238, 298)
    d.rectangle([k9[0] - 10, k9[1] - 6, k9[0] + 10, k9[1]], fill=(46, 52, 32)); d.line([k9[0] + 4, k9[1] - 5, k9[0] + 16, k9[1] - 12], fill=(46, 52, 32), width=2)
    LAND = 3.0
    shells = [(0.2, 190, "1발 고각", GOLD), (1.0, 140, "2발", CYAN), (1.8, 60, "3발 저각", RED)]
    for st, hgt, lab, col in shells:
        if t < st: continue
        u = clamp((t - st) / (LAND - st))
        ui.dotted_arc(d, k9, tg, hgt, u, col, 4, 2)
        x = k9[0] + (tg[0] - k9[0]) * u; y = k9[1] + (tg[1] - k9[1]) * u - math.sin(u * math.pi) * hgt
        if u < 1: d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=CREAM)
        if t - st < 0.6: ui.ktext(d, (k9[0] + 18, k9[1] - 40 - shells.index((st, hgt, lab, col)) * 16), lab, col, ui.FB11)
        if 0 <= t - st < 0.3: im = ui.flash(im, (k9[0] + 16, k9[1] - 12), 5, t - st); d = ImageDraw.Draw(im)
    if t >= LAND:
        im = ui.flash(im, tg, 22, min(0.34, (t - LAND) * 0.6)); d = ImageDraw.Draw(im)
        ui.chip(d, (90, 200), "동시 탄착  MRSI", GOLD)
    if LAND <= t < LAND + 0.3: im = shake(im, t, 4)
    return ui.title_card(im, 5, "동시 탄착", eout(t / 0.3))

def k_scoot(t):
    sh = SH["k9_scoot"]; img, a = sh.at(t)
    im = comp(ui.bg_dawn(t), img, -80); d = ImageDraw.Draw(im)
    ui.smoke(d, (a["turret"][0] - 40, 200), t, 7, 14, (138, 122, 92), up=-0.4)
    ox, oy = sh.anch[0]["turret"]; oy -= 80  # 처음 있던 자리
    if t > 1.2:
        tip = ui.dotted_arc(d, (-20, 90), (ox, oy + 20), 50, clamp((t - 1.2) / 1.0), RED)
    if t > 2.2:
        im = ui.flash(im, (ox, oy + 20), 18, min(0.34, (t - 2.2) * 0.6)); d = ImageDraw.Draw(im)
        ui.ktext(d, (ox - 20, oy + 44), "빈 자리", RED, ui.FB11)
    ui.chip(d, (140, 96), "SHOOT & SCOOT", GOLD)
    return ui.title_card(im, 6, "쏘고 빠지기", eout(t / 0.3))

def k_spec(t):
    im = ui.bg_grid(); d = ImageDraw.Draw(im)
    d.rectangle([14, 96, 256, 340], fill=INK); d.rectangle([14, 96, 256, 340], outline=GOLD)
    ui.ktext(d, (24, 104), "K9 자주포 제원 (공개)", GOLD, ui.FB11)
    rows = [("사거리", "40km 이상", 0.85), ("급속사격", "15초 3발", 0.9), ("최대 발사속도", "분당 6발", 0.7), ("정지 후 초탄", "30초 이내", 0.8), ("승무원", "5명", 0.4)]
    for i, (k, v, f) in enumerate(rows):
        y = 132 + i * 40; p = eout((t - 0.2 - i * 0.25) / 0.5)
        ui.ktext(d, (24, y), k, CREAM, ui.FB11); ui.ktext(d, (180, y), v, GOLD, ui.FB11)
        for s in range(12):
            on = s < int(12 * f * p); d.rectangle([24 + s * 18, y + 16, 38 + s * 18, y + 24], fill=GOLD if on else (46, 52, 32))
    return ui.title_card(im, 7, "K9 썬더", eout(t / 0.3))

W01 = dict(id="W01", series="병기 해부", sub="K9 자주포", title="K9 자주포는 어떻게 15초에 3발을 쏠까?",
    beats=[
        (k_hook, 3.4, "K9 자주포는 15초 만에 3발을 쏜다. 어떻게 가능할까?", "15초", "battle", [(1.3, "boom"), (2.0, "boom"), (2.7, "boom")], "flash",
         lambda: dict(grade="dawn", slowmo=(2.65, 3.1, 0.25),
                      camera=dict(punch=[(f, 0.1) for f in FIRE], center=(150, 200)),
                      particles=[p for f in FIRE for p in (dict(type="shockring", at=f, xy=(SH["k9_hook"].anch[int(f * 15)]["muzzle"][0], SH["k9_hook"].anch[int(f * 15)]["muzzle"][1] - 90)),
                                                           dict(type="dust", at=f, xy=(SH["k9_hook"].anch[int(f * 15)]["turret"][0] + 20, 300), n=12))])),
        (k_cut, 3.0, "비밀은 포탑 안. 포탄을 자동으로 옮기는 장전 장치가 있어요.", "장전 장치", "stealth", [(0.2, "whoosh_rise"), (0.8, "blip"), (1.2, "blip"), (1.6, "blip"), (2.0, "blip")], "dither",
         dict(camera=dict(dolly=(1.0, 1.06), dolly_t=4.0))),
        (k_load, 3.0, "포탄은 기계가 밀어 넣고, 장약은 승무원이 넣는 반자동 방식이에요.", "반자동", "stealth", [(1.9, "hit_crunch"), (2.1, "lock_beep")], "push"),
        (k_fcs, 0, "사격통제장치가 위치와 각도를 계산해, 멈춘 뒤 30초 안에 첫 발을 쏴요.", "30초 안에", "battle", [(0.3, "blip"), (0.75, "blip"), (1.2, "blip"), (1.65, "blip"), (2.1, "lock_beep")], "flash",
         dict(grade="crt")),
        (k_mrsi, 3.4, "각도를 바꿔 쏘면 3발이 같은 순간에 떨어지게 할 수도 있어요.", "같은 순간", "battle", [(0.2, "boom"), (1.0, "boom"), (1.8, "boom"), (3.0, "boom")], "push",
         dict(weather="fog", camera=dict(punch=[(3.0, 0.2)], center=(200, 280)),
              particles=[dict(type="shockring", at=3.0, xy=(238, 298)), dict(type="debris", at=3.0, xy=(238, 296), n=30), dict(type="dust", at=3.0, xy=(238, 300), n=20)])),
        (k_scoot, 3.0, "쏘고 바로 자리를 옮겨서, 적의 반격 사격을 피해요.", "자리를 옮겨", "battle", [(0.1, "whoosh_rise"), (2.2, "boom")], "dither",
         lambda: dict(grade="dawn", camera=dict(dolly=(1.0, 1.08), dolly_t=4.0),
                      particles=[dict(type="dust", at=0.0, xy=(SH["k9_scoot"].anch[0]["turret"][0] - 20, 240), n=24), dict(type="debris", at=2.2, xy=(SH["k9_scoot"].anch[0]["turret"][0], SH["k9_scoot"].anch[0]["turret"][1] - 60), n=20)])),
        (k_spec, 0, "여러 나라가 도입한 K-방산 대표 무기, K9 자주포.", "K-방산", "levelup", [(0.3, "blip"), (0.55, "blip"), (0.8, "blip"), (1.05, "blip"), (1.3, "jingle_up")], "iris"),
    ],
    sources=["한화에어로스페이스 K9 자주포 제품 소개", "방위사업청 공개 자료", "국방일보"],
    note="공개된 제원·외형만 사용한 단순화 그래픽입니다. 내부 구조는 원리 설명용 개념도입니다.")

# ======================= 조립 =======================
def transition(kind, a, b, p):
    if kind == "flash":
        return Image.blend(a if p < 0.5 else b, Image.new("RGB", (W, H), CREAM), 1 - abs(p - 0.5) * 2)
    if kind == "push":
        o = int(ease(p) * W); im = Image.new("RGB", (W, H)); im.paste(a, (-o, 0)); im.paste(b, (W - o, 0))
        d = ImageDraw.Draw(im); r = random.Random(int(p * 10))
        for _ in range(int(20 * math.sin(p * math.pi))): y = r.randint(40, 440); x = r.randint(0, W); d.line([x, y, x + 40, y], fill=CREAM)
        return im
    if kind == "iris":
        src = a if p < 0.5 else b; r = int((1 - ease(p * 2)) * 300 if p < 0.5 else ease(p * 2 - 1) * 300) // 8 * 8
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r], fill=255)
        out = Image.new("RGB", (W, H), INK); out.paste(src, (0, 0), m); return out
    import numpy as np
    A, B = np.asarray(a), np.asarray(b); q = ease(p)
    M = (np.tile(ui.BAYER + 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W] < q)[..., None]
    return Image.fromarray(np.where(M, B, A).astype(np.uint8))

LABEL_COL = {"gold": GOLD, "red": RED, "cyan": CYAN, "hud": HUD, "cream": CREAM}
def labels(d, items, lt):
    """대본 라벨: UI층에 그림 (카메라·색보정 영향 없음). to가 있으면 지시선 콜아웃"""
    for lb in items:
        if not lb.get("t", 0) <= lt < lb.get("until", 999): continue
        col = LABEL_COL[lb.get("color", "gold")]
        if lb.get("to"): ui.callout(d, lb["to"], lb["at"], lb["text"], col, lb.get("num"))
        else: ui.chip(d, lb["at"], (f"{lb['num']} " if lb.get("num") else "") + lb["text"], col)

def overlay(im, ep, beat, lt):
    d = ImageDraw.Draw(im); ui.series_tag(d, ep["series"], ep["sub"])
    if len(beat) > 8: labels(d, beat[8], lt)
    return ui.caption(im, beat[2], lt, beat[3], pop=ep["series"] != "그날의 기록")

def inv_map(a, sm):
    if not sm or a < sm[0]: return a
    if a < sm[1]: return sm[0] + (a - sm[0]) / sm[2]
    return a + FX.slowmo_extra(sm)

def render(ep):
    ui.HI["on"] = True  # 하단 자막은 최종 해상도에서 갈무리14로
    look.ON = ep.get("look") == "hq"; G = look.grade if look.ON else (lambda x: x)
    od = f"{ROOT}/out/{ep['id']}"; os.makedirs(od, exist_ok=True)
    fxs = [(b[7]() if callable(b[7]) else b[7]) if len(b) > 7 else {} for b in ep["beats"]]
    base = [max(b[1], ui.read_time(b[2]) + 0.3) for b in ep["beats"]]
    durs = [base[i] + FX.slowmo_extra(fxs[i].get("slowmo")) for i in range(len(base))]
    def frame(i, lt, rec=True):
        b = ep["beats"][i]; f = fxs[i]; st = FX.slowmo_map(lt, f.get("slowmo"))
        ui.DEFER["on"] = True; ui.DEFER["last"] = None; ui.REC["on"] = rec; ui.REC["ops"] = []
        im = b[0](st)
        if any(o[0] is not im for o in ui.REC["ops"]):  # 글자 찍은 그림을 다른 그림에 합성한 장면 → 이 프레임만 예전처럼 저해상도 글자
            ui.REC["on"] = False; im = b[0](st); ui.REC["on"] = rec
        sc = ui.REC["ops"]; ui.REC["ops"] = []; ui.DEFER["on"] = False
        im = ui.vignette(G(FX.apply(im, f, lt, st)), 0.35); ops = ui.rec_ops(sc, FX.CAM["last"])
        if ui.DEFER["last"]: im = ui.title_card(im, *ui.DEFER["last"])
        ui.HI["ops"] = []; im = overlay(im, ep, b, lt); ui.REC["on"] = False
        return im, ops + ui.rec_ops(ui.REC["ops"]) + ui.HI["ops"]  # 화면 글자·자막은 확대 후 그림(ui.hitext)
    TR = 0.35; files, segs, fx, t0, thumbs = [], [], [], 0.0, []
    for i, b in enumerate(ep["beats"]):
        dur = durs[i]; tn = int(TR * FPS) if i else 0
        if i: A, Aops = frame(i - 1, durs[i - 1] - 0.01, rec=False); B = G(FX.apply(b[0](0), fxs[i], 0, 0))
        path = f"{od}/b{i}.mp4"
        pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W*S}x{H*S}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-f", "mp4", path + ".tmp"], stdin=subprocess.PIPE)
        n = tn + int(round(dur * FPS))
        for k in range(n):
            if k < tn: fr, ops = transition(b[6], A, B, k / tn), (Aops if k / tn < 0.5 and b[6] == "dither" else [])
            else: fr, ops = frame(i, (k - tn) / FPS)
            big = ui.hitext(fr.resize((W * S, H * S), Image.NEAREST), ops)
            if k == n - int(0.4 * FPS): thumbs.append(big.resize((W, H), Image.LANCZOS))
            pr.stdin.write(big.tobytes())
        pr.stdin.close(); assert pr.wait() == 0
        os.replace(path + ".tmp", path); files.append(path)
        sm = fxs[i].get("slowmo")
        segs.append((t0, t0 + n / FPS, b[4])); fx += [(t0 + tn / FPS + inv_map(a, sm), s) for a, s in b[5]]; t0 += n / FPS
    open(f"{od}/list.txt", "w").write("".join(f"file '{f}'\n" for f in files))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{od}/list.txt", "-c", "copy", f"{od}/silent.mp4"], check=True)
    mix(segs, fx, t0, f"{od}/audio.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{od}/silent.mp4", "-i", f"{od}/audio.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", f"{od}/{ep['id']}.mp4"], check=True)
    for f in files + [f"{od}/list.txt", f"{od}/silent.mp4", f"{od}/audio.wav"]: os.remove(f)
    cols = 6 if len(thumbs) > 8 else 4; rows = (len(thumbs) + cols - 1) // cols  # 비트 수에 맞춰 칸 수 조정
    sh = Image.new("RGB", (cols * 280 + 10, rows * 490 + 10), INK)
    for k, im in enumerate(thumbs): sh.paste(im, (10 + (k % cols) * 280, 10 + (k // cols) * 490))
    sh.save(f"{od}/contact.png")
    script = "\n".join(f"{i + 1}. {b[2]}" for i, b in enumerate(ep["beats"]))
    tags = " ".join(ep.get("tags") or ["#K방산", "#국방", "#밀리터리", "#픽셀아트", "#shorts"])
    text = ep.get("upload_text") or (f"[제목] {ep['title']}\n\n[설명]\n{ep['title']}\n{tags}\n\n"
        f"[고정댓글]\n📌 {ep['note']}\n출처: {' / '.join(ep['sources'])}\n\n[자막]\n{script}\n")
    open(f"{od}/upload.txt", "w", encoding="utf-8").write(text + f"\n[길이] {t0:.1f}s\n")
    return f"{od}/{ep['id']}.mp4", t0

SH = {}
if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    for nm in ("tel", "vls", "k9_hook", "k9_cut", "k9_load", "k9_scoot"): SH[nm] = Shot(nm)
    for ep in (M01, W01):
        if which in ("all", ep["id"]):
            p, dur = render(ep); print(f"✓ {ep['id']} {dur:.1f}s → {p}")
