"""25편(K9 vs PzH2000)·26편(K-방산 수출 지도) 그림. 모두 단순화한 개념도(실제 비율·국경 아님).
f(t, a) → 270x480 RGB"""
import math
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD, F11, FB11, FB22
from kit import clamp, ease, eout, col, projector, lerp_view

GRAY = (110, 116, 120); DIM = (150, 150, 130); DARK = (14, 20, 26)

def ctext(d, y, s, c=CREAM, f=FB11, x=W / 2): ui.ktext(d, (x - f.getlength(s) / 2, y), s, c, f)

# ---------------- 자주포 옆모습(픽셀 실루엣) ----------------
def spg(d, x, y, c, s=1.0, wheels=6, gun=1.0, turret=1.0, flip=False):
    """x=차체 중심, y=궤도 바닥. 오른쪽을 봄(flip이면 왼쪽)"""
    f = -1 if flip else 1
    def P(px, py): return (x + px * s * f, y - py * s)
    def poly(pts, fill): d.polygon([P(*p) for p in pts], fill=fill, outline=INK)
    dark = tuple(int(v * 0.55) for v in c); mid = tuple(int(v * 0.8) for v in c)
    poly([(-46, 2), (46, 2), (52, 10), (46, 16), (-46, 16), (-50, 10)], (40, 42, 36))       # 궤도
    for i in range(wheels):
        wx = -38 + i * 76 / (wheels - 1); cx, cy = P(wx, 8); r = 5 * s
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(70, 72, 64), outline=INK)
    poly([(-50, 16), (52, 16), (58, 24), (50, 30), (-50, 30), (-52, 22)], mid)               # 차체
    tw = 26 * turret; tc = -14   # 포탑은 뒤쪽, 크고 높게(자주포)
    poly([(tc - tw - 6, 30), (tc + tw, 30), (tc + tw + 8, 40), (tc + tw + 4, 54), (tc - tw - 6, 54)], c)  # 포탑
    poly([(tc - tw - 6, 30), (tc - tw - 6, 54), (tc - tw - 12, 52), (tc - tw - 12, 32)], dark)  # 뒤 탄약 칸
    gl = 74 * gun; bx0 = tc + tw + 6
    poly([(bx0, 44), (bx0 + gl, 46), (bx0 + gl, 49), (bx0, 49)], mid)                         # 포신
    poly([(bx0 + gl - 7, 44), (bx0 + gl + 2, 44), (bx0 + gl + 2, 51), (bx0 + gl - 7, 51)], dark)  # 포구 제퇴기
    poly([(tc - 6, 54), (tc + 6, 54), (tc + 6, 58), (tc - 6, 58)], dark)                                       # 해치

def unit_bg():
    im = ui.bg_grid(); return im, ImageDraw.Draw(im)

def versus(t, a):
    """args: left/right{name, sub, color, wheels, gun, turret}, rows[{k, l, r, lf, rf(0~1), hi}], top, foot, gap, start"""
    im, d = unit_bg(); L, R = a.get("left", {}), a.get("right", {})
    lc, rc = col(L.get("color", "gold")), col(R.get("color", "cyan")); rows = a.get("rows", [])
    big = not rows
    if a.get("top"): ctext(d, 100, a["top"], DIM, F11)
    sy = 240 if big else 172; sc = 0.48
    sl = eout(t / 0.5); off = (1 - sl) * 140
    for side, U, c, cx in ((0, L, lc, (64 if big else 60) - off), (1, R, rc, (206 if big else 210) + off)):
        if big:
            spg(d, cx, sy, c, 0.68, U.get("wheels", 6), U.get("gun", 1.0), U.get("turret", 1.0), flip=side == 1)
        else:
            spg(d, cx, sy, c, sc, U.get("wheels", 6), U.get("gun", 1.0), U.get("turret", 1.0), flip=side == 1)
        ny = sy + (14 if big else 6)
        ctext(d, ny, U.get("name", ""), c, FB11, cx)
        if U.get("sub"): ctext(d, ny + 15, U["sub"], DIM, F11, cx)
    if t > 0.4:
        p = eout((t - 0.4) / 0.3); vs = "VS"; fy = 140 if big else 124
        w = FB22.getlength(vs); ui.ktext(d, (135 - w / 2, fy - (1 - p) * 20), vs, RED if int(t * 3) % 2 else GOLD, FB22)
    gap = a.get("gap", 0.45); y0 = 214; rh = min(30, 118 / max(1, len(rows)))
    for i, r in enumerate(rows):
        tt = t - a.get("start", 0.6) - i * gap
        if tt < 0: continue
        y = y0 + i * rh; p = eout(tt / 0.5)
        ctext(d, y, r["k"], CREAM, F11)
        ui.ktext(d, (14, y), r.get("l", ""), lc, FB11); ui.ktext(d, (256 - FB11.getlength(r.get("r", "")), y), r.get("r", ""), rc, FB11)
        by = y + 15
        d.rectangle([14, by, 256, by + 5], fill=(40, 44, 30))
        if "lf" in r: d.rectangle([134 - int(118 * r["lf"] * p), by, 134, by + 5], fill=lc)
        if "rf" in r: d.rectangle([136, by, 136 + int(118 * r["rf"] * p), by + 5], fill=rc)
        d.line([135, by - 2, 135, by + 7], fill=CREAM)
        if r.get("hi") and int(t * 4) % 2: d.rectangle([10, y - 4, 260, by + 9], outline=GOLD)
    if a.get("foot"): ctext(d, 330, a["foot"], DIM, F11)
    return im

# ---------------- 연사 타임라인 ----------------
def shell(d, x, y, c):
    d.rectangle([x - 4, y - 4, x + 4, y + 9], fill=c, outline=INK); d.polygon([(x - 4, y - 4), (x, y - 12), (x + 4, y - 4)], fill=c, outline=INK)
    d.rectangle([x - 4, y + 6, x + 4, y + 9], fill=(200, 140, 60), outline=INK)

def burst(t, a):
    """args: rows[{label, shots[초], color, note}], span(눈금 끝 초, 기본 15), speed(화면 1초당 실제 초, 기본 3), t0, top, foot, mark(세로 점선 초)"""
    im, d = unit_bg(); span = a.get("span", 15); sp = a.get("speed", 3.0)
    now = max(0, t - a.get("t0", 0.4)) * sp
    x0, x1 = 30, 246
    def X(s): return x0 + (x1 - x0) * s / span
    if a.get("top"): ctext(d, 102, a["top"], GOLD, FB11)
    rows = a["rows"]; rh = 210 / len(rows)
    for i, r in enumerate(rows):
        y = 140 + i * rh; c = col(r.get("color", "gold"))
        ui.ktext(d, (x0, y - 10), r["label"], c, FB11)
        ay = y + 34; d.line([x0, ay, x1, ay], fill=DIM)
        for s in range(0, span + 1, 5):
            d.line([X(s), ay - 3, X(s), ay + 3], fill=DIM); ui.ktext(d, (X(s) - 6, ay + 6), f"{s}초", DIM, F11)
        n = 0
        for s in r["shots"]:
            if now >= s:
                n += 1; pop = clamp((now - s) / (0.3 * sp)); shell(d, X(s), ay - 12 - (1 - pop) * 6, c)
                if now - s < 0.25 * sp: d.ellipse([X(s) - 7, ay - 20, X(s) + 7, ay - 6], outline=CREAM)
        cur = min(now, span); d.rectangle([X(cur) - 1, ay - 22, X(cur) + 1, ay + 2], fill=RED)
        txt = f"{n}발"; ui.ktext(d, (x1 - FB11.getlength(txt), y - 10), txt, c, FB11)
        if r.get("note") and n >= len(r["shots"]): ui.ktext(d, (x0, ay + 22), r["note"], CREAM, F11)
    ts = f"{min(now, span):4.1f}초"; ctext(d, 120, ts, RED, FB11)
    if a.get("foot"): ctext(d, 330, a["foot"], DIM, F11)
    return im

# ---------------- 단순화한 픽셀 세계지도 ----------------
# 대략적인 해안선(경도, 위도) 손그림. 국경·작은 섬은 생략, 실제 지도 아님
LAND = [
 # 유라시아(스페인에서 시작해 지중해→아라비아→인도→동남아→동아시아→북극해→스칸디나비아→발트→북해→프랑스)
 [(-9,43),(-9,37),(-6,36),(-2,36.7),(0,38.7),(3,42),(3.5,43.3),(7,43.5),(9,44.4),(12,44),(12.5,41.5),(16,38),(15.6,38),(18.5,40.2),(17,41),(13.5,43.5),(12.3,45.3),(13.7,45.6),(19,42),(20,39.6),(23,36.5),(24,38),(23,40.5),(26,40.8),(26.5,38),(28,36.7),(32,36.2),(36,36.6),(35.8,34.5),(35,32.5),(34.3,31.2),(32.5,30),(34.5,29.5),(35,28),(39,22),(42,16),(43.3,12.7),(45,12.8),(52,15.5),(55,17),(58.5,20.5),(59.8,22.5),(56.4,26.4),(54,24.2),(51.5,24.5),(51,26),(48.5,28.5),(48,30),(50,30.2),(52,27.8),(56.5,27),(58,25.6),(62,25.2),(66.5,25.3),(68.5,23.5),(70,22.5),(72.8,21),(73,17),(74.5,14),(76,10),(77.5,8),(78.3,9),(80,10),(80.3,13.5),(80,15.5),(82.3,17),(86.5,20),(87,21.5),(89,22),(90.5,22.5),(92,21.5),(94.3,18),(94,16),(97.5,16.5),(98,13),(98.5,9),(100.3,6),(103,1.3),(104,1.4),(103.5,4),(103,5.5),(101,7),(100.2,8.3),(99.3,9.5),(100,13),(101,12.6),(102.5,12),(103,11),(104.8,8.6),(106.5,9.5),(109,11.5),(109.2,13.5),(108,16),(106,18.5),(106.5,20),(108,21.6),(110,21),(111,21.5),(114,22.3),(117,23.5),(119.5,25.5),(120,26.5),(121.5,28.5),(122,30),(121,31),(120.5,33),(119,35),(120.5,36.2),(122.5,37),(121,37.7),(119,37.2),(118,38),(117.5,39),(119,39.3),(121,40.8),(122,40.5),(121.3,39),(122.5,39.6),(124.3,39.9),(125.2,37.7),(126.6,37),(126.3,35),(126.5,34.4),(127.5,34.7),(129.3,35.3),(129.5,36.5),(128.4,38.5),(127.5,39.8),(129.7,41),(130.7,42.3),(132,43.2),(135.5,43.8),(138,46.5),(140.4,48.5),(140.5,52),(141.4,53),(137,54),(135,54.8),(137.5,56.5),(141,58.5),(147,59.3),(152,59),(160,61),(170,62),(180,66),(180,72),(140,72.5),(130,71),(113,73.5),(105,77.5),(100,76),(88,75.5),(80,73),(72,72.8),(70,66.5),(66,69),(60,69.5),(55,68),(44,68.5),(44,66),(40,66.5),(40,64.5),(37,64.6),(35,66),(41,67.5),(33,69.3),(28,71),(24,71),(19,70),(15,68.5),(13,66.5),(11,64),(5,62),(5,59),(7,58),(10.5,59),(11,58.8),(12.8,55.4),(14,55.5),(16,56.2),(17,58),(19,60),(17.5,62.5),(22,65.8),(25,65),(21.5,62.5),(21.5,60.5),(23,59.9),(30,60),(28,59.5),(23.7,58.5),(24,57),(22.5,57.7),(21,57),(21,55),(18,54.8),(14,54),(11,54),(10,54.5),(10,56),(10.5,57.7),(8,57),(8.5,55),(8.7,54),(7,53.5),(5,53),(4,51.5),(2,51),(1.5,50),(-1,49.5),(-1.5,48.7),(-4.5,48.5),(-4,47.7),(-2,47),(-1.2,46),(-1.5,43.5)],
 # 아프리카
 [(-17,21),(-16,12),(-13,8),(-8,4.5),(-2,5),(5,6),(9,4),(9.5,1),(12,-5),(13,-12),(12,-17),(15,-27),(18,-34.5),(20,-35),(26,-34),(31,-29),(33,-26),(35.5,-24),(35,-20),(40,-16),(40.5,-10),(39,-5),(41,-1),(44,2),(51,11.5),(43.5,11.5),(43,13),(39,16),(37,20),(35,24),(33,28),(32.5,30),(29,31),(25,32),(20,32),(19,30.5),(15,32),(11,33.5),(10,37),(3,37),(-2,35.5),(-6,36),(-10,30),(-13,27.5)],
 [(49.3,-12),(50.5,-15.5),(47,-25),(44,-25),(43.3,-21.5),(44.5,-16.2)],                       # 마다가스카르
 [(-5,50),(1.5,51),(1.7,52.7),(0,53.5),(-1.5,55),(-2,56),(-1.8,57.6),(-3.5,58.6),(-5,58.6),(-6.2,57),(-5.5,55.5),(-3,54.5),(-3,53.3),(-4.5,52.8),(-5.2,51.8),(-3,51.4)],  # 브리튼
 [(-6,52),(-6,54),(-7.5,55.3),(-10,54),(-10,51.8)],                                            # 아일랜드
 [(-22,64),(-14,64.5),(-14,66),(-22,66.4)],                                                    # 아이슬란드
 [(130,31),(132,33.8),(135,33.5),(137,34.5),(140,35),(141,38),(141.5,41.4),(140,40.5),(139,38),(136.8,37.2),(133,35.5),(130.8,34),(129.6,33.5)],  # 혼슈·규슈
 [(140,42),(141.5,42.6),(143.3,42),(145.5,43.3),(142,45.4),(140,43.3)],                        # 홋카이도
 [(142,46),(143.5,49),(143,54.3),(142,52),(141.8,48)],                                         # 사할린
 [(120.2,22.5),(121,22),(122,25),(121.5,25.3),(120,23.5)],                                     # 타이완
 [(79.8,8),(80.2,6),(81.8,6.5),(80.2,9.8)],                                                    # 스리랑카
 [(95.3,5.6),(98,4),(104,-2),(106,-6),(104.5,-5.9),(101,-2),(98.5,1),(95.3,3.7)],              # 수마트라
 [(105,-6.8),(108,-6.3),(112,-6.8),(114.5,-7.7),(114,-8.6),(108,-7.8),(105.5,-7)],             # 자와
 [(109,1.5),(110,-2),(111,-3),(116,-4),(116.5,-1),(118,1),(119,5),(117,7),(115.5,5),(113,3.2),(111,1.6)],  # 보르네오
 [(119,-5.5),(120.5,-5.6),(120.5,-2.5),(123,-1),(125,1.5),(120.8,1),(119.5,0),(118.8,-3)],     # 술라웨시
 [(131,-1),(135,-3.3),(138,-1.5),(141,-2.6),(145,-4),(147.5,-6),(150,-10.5),(147,-10),(144,-8),(141,-9),(138.5,-8.4),(137.5,-5),(134,-4),(132,-2.5)],  # 뉴기니
 [(120,18.5),(122.2,18.5),(122,16),(124,13.8),(123,13),(121,13.8),(120.5,14.5),(120,16)],      # 루손
 [(122,11),(125,11),(125,10),(122.5,10)],                                                      # 비사야
 [(122,7),(125,5.6),(126.5,7),(125.5,9.6),(123.5,8.6)],                                        # 민다나오
 [(113.5,-22),(114,-26),(115,-34),(117.8,-35),(123.5,-34),(126,-32),(131,-31.5),(134,-32.5),(135.7,-34.8),(138,-34.8),(138,-33),(139,-35.5),(140,-37.8),(143.5,-38.8),(146,-39),(150,-37.5),(151,-34),(153,-31.5),(153.5,-28),(153,-25),(151,-23),(149,-21),(146,-18.8),(145.5,-15),(143.5,-14),(142.5,-10.7),(141.5,-13),(141.5,-17),(140,-17.5),(137,-15.8),(136.5,-12),(132.5,-11.5),(130,-13),(129.5,-15),(127,-14),(125,-15),(122,-17.8),(121,-19.5),(117,-20.7)],  # 호주
 [(145,-40.7),(148.3,-40.9),(148,-43.2),(146.8,-43.6),(145.3,-42)],                            # 태즈메이니아
 [(172.7,-34.5),(178.5,-37.7),(175,-41.5),(166.5,-46),(170.8,-45.9),(174.2,-41.5),(174,-39)],  # 뉴질랜드
]
WATER = [
 [(28,41.2),(31,41.1),(35,42),(38,41),(41.5,41.5),(41.7,42.5),(39.5,44),(37.5,45),(35,45.2),(33.5,44.5),(32.5,45.5),(30.5,46.5),(29.7,45.3),(28.5,43.5),(28,42)],  # 흑해
 [(47,44.5),(50,46.5),(53,47),(53,45),(51,44),(52.8,41.5),(53,39.5),(54,37.5),(51,36.7),(49,37.5),(49.5,40.5),(47.5,42.5)],  # 카스피해
]
SEA = (18, 34, 52); SEA2 = (22, 40, 60); LANDC = (70, 86, 58); LANDS = (40, 50, 34)

def world(view, cell=3):
    """view → 픽셀 지도 이미지(본문 영역), projector 반환"""
    pr, _ = projector(view)
    sw, sh = W // cell + 1, H // cell + 1
    m = Image.new("RGB", (sw, sh), SEA); md = ImageDraw.Draw(m)
    for y in range(sh):
        if y % 6 == 0: md.line([0, y, sw, y], fill=SEA2)
    for off, c in ((1, LANDS), (0, LANDC)):
        for poly in LAND: md.polygon([(pr(*p)[0] / cell + off, pr(*p)[1] / cell + off) for p in poly], fill=c)
        for poly in WATER: md.polygon([(pr(*p)[0] / cell, pr(*p)[1] / cell) for p in poly], fill=SEA)
    return m.resize((sw * cell, sh * cell), Image.NEAREST).crop((0, 0, W, H)), pr

def exportmap(t, a):
    """args: view[서,남,동,북], from+zoom[t0,t1](줌), home[경,위]+home_text, pins[{name, ll[경,위], t, text, color, at[dx,dy], arc}],
    count{t, text, color}, top, foot, legend[[색, 글]], cell"""
    view = a.get("view", [-20, -45, 165, 72])
    if a.get("from"):
        z0, z1 = a.get("zoom", [0.2, 1.4]); view = lerp_view(a["from"], view, ease((t - z0) / (z1 - z0)))
    im, pr = world(view, a.get("cell", 3)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 92], fill=DARK); d.rectangle([0, 346, W, H], fill=DARK)
    home = a.get("home", [127.5, 36.5]); hx, hy = pr(*home)
    for p in a.get("pins", []):
        tt = t - p.get("t", 0.5)
        if tt < 0: continue
        c = col(p.get("color", "gold")); x, y = pr(*p["ll"])
        if p.get("arc", True):
            ht = min(60, math.hypot(x - hx, y - hy) * 0.3)
            ui.dotted_arc(d, (hx, hy), (x, y), ht, clamp(tt / 0.6), col=c, width=1)
        if tt > 0.5:
            pp = clamp((tt - 0.5) / 0.25); r = 2 + 2 * pp
            d.rectangle([x - r, y - r, x + r, y + r], fill=c, outline=INK)
            if tt < 1.2: rr = 4 + (tt - 0.5) * 20; d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=c)
            dx, dy = p.get("at", [6, -6]); s = p.get("name", "")
            if s:
                tx = clamp(x + dx if dx >= 0 else x + dx - FB11.getlength(s), 2, W - FB11.getlength(s) - 2)
                ui.ktext(d, (tx, y + dy - 6), s, c, FB11)
                if p.get("text"):
                    tw = F11.getlength(p["text"]); tx2 = clamp(x + dx if dx >= 0 else x + dx - tw, 2, W - tw - 2)
                    ui.ktext(d, (tx2, y + dy + 7), p["text"], CREAM, F11)
    d.rectangle([hx - 3, hy - 3, hx + 3, hy + 3], fill=RED, outline=INK)
    if a.get("home_text"): ui.ktext(d, (hx + 5, hy + 2), a["home_text"], RED, FB11)
    if a.get("top"): ctext(d, 100, a["top"], GOLD, FB11)
    c = a.get("count")
    if c and t > c.get("t", 0):
        ui.chip(d, (10, 318), c["text"], col(c.get("color", "gold")))
    if a.get("legend"):
        y = 322
        for cc, s in a["legend"][::-1]:
            w = F11.getlength(s); d.rectangle([258 - w - 12, y + 3, 258 - w - 6, y + 9], fill=col(cc)); ui.ktext(d, (258 - w, y), s, CREAM, F11); y -= 14
    if a.get("foot"): ui.ktext(d, (10, 336), a["foot"], DIM, F11)
    return im

KIT = {
    "versus": (versus, [], set(), "두 장비 맞대결 카드: 픽셀 측면 실루엣 2대 + VS + 좌우 막대 비교. args: left/right{name,sub,color,wheels,gun,turret}, rows[{k,l,r,lf,rf,hi}](없으면 큰 VS 인트로), top, foot, gap, start"),
    "burst": (burst, [], set(), "연사 타임라인: 시간이 흐르며 탄이 찍힘. args: rows[{label,shots[초],color,note}], span, speed(화면 1초당 실제 초), t0, top, foot"),
    "exportmap": (exportmap, [], set(), "단순화 픽셀 세계지도 + 한국에서 뻗는 점선·핀. args: view[서,남,동,북], from+zoom, home+home_text, pins[{name,ll[경,위],t,text,color,at[dx,dy],arc}], count{t,text,color}, top, foot, legend[[색,글]], cell"),
}
