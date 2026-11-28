"""명세서 → 완성 에피소드 (영상+BGM+효과음+업로드 문구+콘택트시트)
사용:  python make.py specs.json [ID ...] [--commit]
  --commit : 렌더 후 업로드 이력/P1 시트에 반영 (재렌더 시 중복 누적 방지용으로 기본 OFF)
출력:  out/<ID>/<ID>.mp4, contact.png, upload.txt
"""
import sys, os, json, math, random, subprocess, shutil
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ROOT, f"{ROOT}/engine", f"{ROOT}/audio"]
from PIL import Image, ImageDraw
import lib, anim, entry, entries2 as E2, extras as X
from lib import text, tw, box, W, H, S
from anim import ease, eout, ein, clamp, tiles, dither, INK, CREAM, GOLD, WARN
import selector
from library import CATEGORIES
from mix import mix
if not os.path.exists(f"{ROOT}/audio/bgm/daily.wav"):  # 음원은 저장소에 안 올림 → 첫 실행 시 합성
    subprocess.run([sys.executable, f"{ROOT}/audio/synth.py"], check=True)

FPS = 30
HEROES = {"virus": entry.hero_virus, "rod": entry.hero_rod, "cluster": entry.hero_cluster,
          "pill": lambda d, x, y, r: (d.rounded_rectangle([x - r, y - r / 2, x + r, y + r / 2], radius=int(r / 2), fill=(250, 200, 80)), d.rectangle([x, y - r / 2, x + r, y + r / 2], fill=CREAM)),
          "none": lambda d, x, y, r: None}
entry.label = lambda *a, **k: None  # 데모용 라벨 끄기
ENTRY_FN = {"tunnel": lambda t, h: entry.frame(dict(entry.ROUTES[0], hero=h), 0, t)}
ENTRY_FN.update({k: f for k, (f, d) in E2.ENTRY_FUNCS.items()})
ENTRY_DUR = {"tunnel": 3.5, **{k: d for k, (f, d) in E2.ENTRY_FUNCS.items()}}
DUR = {"hook": 2.6, "conflict": 4.0, "recovery": 3.0, "result": 4.0, "cliff": 2.4}
DANGER = {"illness", "injury", "wound"}

# ---------------- 배경 (struct별) ----------------
def backdrop(spec, t):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); st = set(spec["struct"])
    if st & {"brain"} or "sleep" in spec["events"]:
        d.rectangle([0, 0, W, H], fill=(26, 28, 46)); rnd = random.Random(4)
        for _ in range(16):
            x, y = rnd.randint(10, 170), rnd.randint(70, 300)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(150, 140, 200))
            for _ in range(3):
                a = rnd.uniform(0, 6.28); d.line([x, y, x + math.cos(a) * 24, y + math.sin(a) * 24], fill=(90, 90, 140))
    elif st & {"cell", "tissue"} and spec["category"] == "exercise":
        E2._lvl_fascicle(d, t)
    elif st & {"joint", "bone"}:
        tiles(d); E2._leg(d, True)
    else:
        yc, yb, cy = anim.tissue(d, (4, 6) if "invade" in spec["events"] else ()); anim.rbc(d, cy, t)
    return im

# ---------------- 컷 장면 ----------------
def sc_hook(spec, t):
    hero = HEROES[spec.get("hero", "virus")]; hk = spec.get("hook", {})
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); tiles(d)
    danger = spec["category"] in DANGER
    hit = 1.7
    mode = ('ah' if t < hit else 'sneeze') if spec["category"] == "illness" else ('well' if not danger or t < hit else 'ah')
    anim.player(d, 96, 122 + (2 if hit <= t < hit + 0.2 else 0), mode)
    for i, (sx, sy, ex, ey) in enumerate(anim.VIR_PATHS[:hk.get("count", 6)]):
        p = eout(clamp((t - 0.1 - i * 0.08) / 0.7))
        hero(d, int(sx + (ex - sx) * p), int(sy + (ey - sy) * p + math.sin(t * 6 + i) * 2), 5)
    if danger and t >= hit: anim.popnum(d, 104, 72, "-%d" % hk.get("dmg", 15), anim.HPR, t - hit)
    if not danger and t >= hit: anim.popnum(d, 104, 72, hk.get("pop", "+BUFF"), (120, 210, 120), t - hit)
    col = WARN if danger else (90, 140, 70)
    bx = int((1 - eout(clamp(t / 0.25))) * -180)
    if t < hit or int(t * 10) % 2 == 0:
        d.rectangle([bx, 66, bx + W, 80], fill=col); off = int(t * 30) % 8
        for x in range(-16, W + 16, 8):
            d.polygon([(bx + x + off, 66), (bx + x + off + 4, 66), (bx + x + off, 70), (bx + x + off - 4, 70)], fill=INK)
            d.polygon([(bx + x + off, 76), (bx + x + off + 4, 76), (bx + x + off, 80), (bx + x + off - 4, 80)], fill=INK)
        s = hk.get("banner", "ENEMY RAID" if danger else "NEW QUEST")
        d.rectangle([bx + 90 - tw(s) // 2 - 6, 70, bx + 90 + tw(s) // 2 + 6, 76], fill=col); text(d, bx + 90 - tw(s) // 2, 70, s, CREAM)
    if t > 0.25:
        sc = eout(clamp((t - 0.25) / 0.2)); off = int((1 - sc) * 20)
        box(d, 4, 184 + off, 150, 56, (60, 20, 22) if danger else (30, 46, 30), col)
        text(d, 12, 189 + off, hk.get("q1", "CAN P1"), CREAM)
        if t < hit or int(t * 10) % 2 == 0: text(d, 12, 199 + off, hk.get("q2", "SURVIVE"), GOLD, 2, INK)
        text(d, 12, 216 + off, hk.get("q3", "7 DAYS?"), GOLD, 2, INK)
    if t < 0.15: im = Image.blend(im, Image.new("RGB", (W, H), col), 0.5 * (1 - t / 0.15))
    if hit <= t < hit + 0.25:
        r = random.Random(int(t * 100)); im = im.transform(im.size, Image.AFFINE, (1, 0, r.randint(-3, 3), 0, 1, r.randint(-3, 3)), fillcolor=anim.OL2)
    return im

def sc_conflict(spec, t):
    im = backdrop(spec, t); d = ImageDraw.Draw(im); ev = set(spec["events"]); hero = HEROES[spec.get("hero", "virus")]
    if "invade" in ev:   # 전투
        for fn, x, y, dl in [(lib.macro, 48, 182, 0), (lib.neut, 104, 176, .15), (lib.tcell, 132, 190, .3)]:
            p = eout(clamp((t - dl) / 0.6));
            if p > 0: fn(d, x, int(270 + (y - 270) * p))
        for i, (x, y) in enumerate(anim.S2_V):
            die = 1.8 + i * 0.4; hp = clamp(1 - (t - 0.9) / (die - 0.9)) if t > 0.9 else 1
            if t < die:
                hero(d, x, y + int(math.sin(t * 5 + i) * 2), 5); lib.minibar(d, x - 6, y - 12, hp, anim.HPR)
                if t > 0.9 and int(t * 8 + i) % 3 == 0: lib.spark(d, x + 2, y + 10)
            else: anim.popnum(d, x - 6, y - 14, "KO", GOLD, t - die, 1)
    elif "growth" in ev:  # 근섬유 미세손상 → 성장
        rnd = random.Random(1)
        for k in range(6):
            x, y = rnd.randint(30, 150), rnd.randint(110, 260)
            if t < 2.0: d.line([x - 8, y - 4, x, y + 2, x + 8, y - 3], fill=WARN, width=2)
            else:
                g = eout(clamp((t - 2.0) / 1.2)); r = int(6 + 8 * g)
                d.ellipse([x - r, y - r, x + r, y + r], outline=(120, 210, 120), width=2)
                anim.popnum(d, x - 6, y - 16, "+", (120, 210, 120), t - 2.0 - k * 0.1, 1)
        E2.tip(d, 60, 92, "MICRO TEARS" if t < 2.0 else "REBUILD +SIZE", WARN if t < 2.0 else (120, 210, 120))
    elif "damage" in ev:  # 손상 → 수리세포 출동
        g = eout(clamp(t / 0.6))
        for k in range(5):
            a = -0.9 + k * 0.45; d.line([90, 150, 90 + math.cos(a) * 60 * g, 150 + math.sin(a) * 60 * g], fill=WARN, width=2)
        if t > 1.2:
            for i, x in enumerate((50, 90, 130)):
                p = eout(clamp((t - 1.2 - i * 0.2) / 0.6)); lib.neut(d, x, int(300 + (200 - 300) * p))
        E2.tip(d, 50, 92, "INFLAMMATION" if t > 1.2 else "DAMAGE!", WARN)
    elif "absorb" in ev:  # 흡수
        rnd = random.Random(3)
        for k in range(24):
            ph = (t * 0.6 + rnd.random()) % 1; x = 20 + rnd.randint(0, 140); y = int(80 + ph * 140)
            HEROES["pill"](d, x, y, 3)
        E2.tip(d, 54, 92, "ABSORBING", GOLD)
    elif "sleep" in ev:  # 수면 중 청소
        rnd = random.Random(5)
        for k in range(30):
            ph = (t * 0.5 + rnd.random()) % 1; x = rnd.randint(0, W); y = int(300 - ph * 230)
            d.rectangle([x, y, x + 2, y + 2], fill=(200, 190, 120))
        E2.tip(d, 54, 92, "BRAIN CLEANUP", GOLD)
    if spec.get("item") and t < 2.0:
        it = spec["item"]; im = X.item_card(im, t, it.get("en", it["name"]).upper(), [tuple(e) for e in it.get("effects", [])], it.get("time", "-"), it["evidence"])
    if spec.get("compare") and t > 2.2:
        a = sc_conflict(dict(spec, compare=None, item=None), t); b = sc_conflict(dict(spec, compare=None, item=None, events=["damage"]), t)
        im = X.split(a, b, spec["compare"][0], spec["compare"][1], t)
    return im

def sc_recovery(spec, t):
    im = backdrop(spec, t)
    im = Image.blend(im, Image.new("RGB", (W, H), (120, 210, 120)), 0.08 + 0.04 * math.sin(t * 6)); d = ImageDraw.Draw(im)
    rnd = random.Random(9)
    for k in range(18):
        ph = (t * 0.7 + rnd.random()) % 1; x = rnd.randint(10, 160); y = int(280 - ph * 200)
        text(d, x, y, "+", (150, 230, 140))
    E2.tip(d, 60, 92, "REGEN", (120, 210, 120))
    if spec.get("item") and not any(c["role"] == "conflict" for c in spec["cuts"]) and t < 2.0:
        it = spec["item"]; im = X.item_card(im, t, it.get("en", it["name"]).upper(), [tuple(e) for e in it.get("effects", [])], it.get("time", "-"), it["evidence"])
    return im

def sc_result(spec, t, before, after):
    if t < 1.6:
        im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); tiles(d); anim.player(d, 90, 150, 'well')
        s = "LEVEL UP!" if spec["category"] not in DANGER else "CLEARED!"
        by = int(-30 + 96 * eout(clamp(t / 0.45))); box(d, 24, by, 124, 24, GOLD, INK); text(d, 90 - tw(s, 2) // 2, by + 5, s, INK, 2)
        return im
    return X.stat_sheet(t - 1.6, before, after, spec["title_en"].upper())

def sc_cliff(spec, t):
    s = spec["series"]; return X.continued(t, s["part"], s["of"], spec.get("next_en", "NEXT EPISODE").upper())

# ---------------- HUD ----------------
def hp_at(spec, role, lt, dur):
    dmg = spec.get("hook", {}).get("dmg", 15) if spec["category"] in DANGER else 0
    low = 100 - dmg - (25 if spec["category"] in DANGER else 0)
    if role == "hook": return 100 if lt < 1.7 else 100 - dmg
    if role == "entry": return 100 - dmg
    if role == "conflict": return 100 - dmg - (low - (100 - dmg)) * -clamp(lt / dur) if False else (100 - dmg) + (low - (100 - dmg)) * clamp(lt / dur)
    if role == "recovery": return low + (95 - low) * clamp(lt / dur)
    if role == "cliff": return low
    return 100

def overlay(img, spec, cut, lt, dur):
    if cut["role"] in ("result", "cliff") and lt > 1.6 or cut["role"] == "cliff": return img
    d = ImageDraw.Draw(img); danger = spec["category"] in DANGER
    st = []
    if danger and not (cut["role"] == "hook" and lt < 1.7): st.append((lib.ic_virus if "invade" in spec["events"] else lib.ic_fire, spec.get("status", "INFECTED" if "invade" in spec["events"] else "DAMAGED")))
    if not danger: st.append((lib.ic_shield, spec.get("status", "BUFF")))
    anim.hud(d, hp_at(spec, cut["role"], lt, dur), st)
    anim.timeb(d, cut.get("time", {"hook": "DAY 0", "entry": "DAY 0"}.get(cut["role"], "")) or "NOW")
    if cut.get("log"): anim.logbox(d, cut["log"][0], cut["log"][1], lt)
    return img

# ---------------- 조립 ----------------
def build(spec, plan, before, after):
    """컷 리스트 → [(role, dur, frame_fn, bgm, sfx[])]"""
    hero = HEROES[spec.get("hero", "virus")]; cuts = []
    danger = spec["category"] in DANGER
    for i, cut in enumerate(spec["cuts"]):
        r = cut["role"]; bgm = plan["bgm"][i]
        if r == "hook":
            fx = ([(0.0, "alarm_2tone")] if danger else [(0.0, "blip")]) + [(1.7, "hit_crunch" if danger else "coin_get")]
            cuts.append((cut, DUR["hook"], lambda t: sc_hook(spec, t), bgm, fx))
        elif r == "entry":
            f, dd = ENTRY_FN[plan["entry"]], ENTRY_DUR[plan["entry"]]
            cuts.append((cut, dd, (lambda f: lambda t: f(t, hero))(f), bgm, [(0.4, "whoosh_rise"), (1.0, "zap")]))
        elif r == "conflict":
            fx = [(0.9 + k * 0.4, "hit_crunch") for k in range(4)] + ([(0.3, "coin_get")] if spec.get("item") else [])
            cuts.append((cut, DUR["conflict"], lambda t: sc_conflict(spec, t), bgm, fx))
        elif r == "recovery":
            cuts.append((cut, DUR["recovery"], lambda t: sc_recovery(spec, t), bgm, [(0.2, "pop_8bit")] + ([(0.3, "coin_get")] if spec.get("item") else [])))
        elif r == "result":
            cuts.append((cut, DUR["result"], lambda t: sc_result(spec, t, before, after), bgm, [(0.1, "fanfare_short"), (2.2, "jingle_up")]))
        elif r == "cliff":
            cuts.append((cut, DUR["cliff"], lambda t: sc_cliff(spec, t), bgm, [(0.0, "alarm_2tone")]))
    return cuts

TRANS = {"push": anim.t_push, "iris": anim.t_iris, "dither": lambda a, b, p: dither(a, b, ease(p)), "zoom": anim.t_zoom, "split": lambda a, b, p: dither(a, b, p)}

def render(spec, plan, before, after):
    od = f"{ROOT}/out/{spec['id']}"; os.makedirs(od, exist_ok=True)
    cuts = build(spec, plan, before, after)
    first = overlay(cuts[0][2](0), spec, cuts[0][0], 0, cuts[0][1])
    files, segs, fx, t0, thumbs = [], [], [], 0.0, []
    for i, (cut, dur, fn, bgm, sfx) in enumerate(cuts):
        path = f"{od}/c{i}.mp4"; tmp = f"{od}/c{i}.tmp.mp4"
        pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W*S}x{H*S}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-f", "mp4", tmp], stdin=subprocess.PIPE)
        tr = None
        if i > 0 and cut["role"] != "entry":  # 전환은 다음 컷 파일 앞부분에 포함
            tname = plan["transitions"][i - 1] if i - 1 < len(plan["transitions"]) else "dither"
            prev_cut, pdur, pfn = cuts[i - 1][0], cuts[i - 1][1], cuts[i - 1][2]
            a = overlay(pfn(pdur - 1 / FPS), spec, prev_cut, pdur, pdur); b = overlay(fn(0), spec, cut, 0, dur)
            tr = (TRANS.get(tname, TRANS["dither"]), a, b)
        n = int(round(dur * FPS)); tn = int(0.5 * FPS) if tr else 0
        last = i == len(cuts) - 1; loopn = int(0.4 * FPS) if last else 0
        for k in range(n):
            lt = k / FPS
            if k < tn: frame = tr[0](tr[1], tr[2], k / tn)
            else: frame = overlay(fn(lt), spec, cut, lt, dur)
            if last and k >= n - loopn: frame = X.loop_tail(frame, first, (k - (n - loopn)) / loopn)
            if k == n // 2: thumbs.append(frame.copy())
            pr.stdin.write(frame.resize((W * S, H * S), Image.NEAREST).tobytes())
        pr.stdin.close()
        if pr.wait() != 0: raise SystemExit(f"ffmpeg failed on cut {i}")
        os.replace(tmp, path); files.append(path)
        segs.append((t0, t0 + dur, bgm)); fx += [(t0 + a, s) for a, s in sfx]; t0 += dur
    open(f"{od}/list.txt", "w").write("".join(f"file '{f}'\n" for f in files))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{od}/list.txt", "-c", "copy", f"{od}/silent.mp4"], check=True)
    mix(segs, fx, t0, f"{od}/audio.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{od}/silent.mp4", "-i", f"{od}/audio.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", f"{od}/{spec['id']}.mp4"], check=True)
    for f in files + [f"{od}/list.txt", f"{od}/silent.mp4", f"{od}/audio.wav"]: os.remove(f)
    # 콘택트시트 (확인용 1장 — 이것만 보면 됨)
    sh = Image.new("RGB", (len(thumbs) * 190 + 10, 340), INK)
    for k, im in enumerate(thumbs): sh.paste(im, (10 + k * 190, 10))
    sh.save(f"{od}/contact.png")
    # 업로드 문구
    cat = CATEGORIES[spec["category"]]
    tags = " ".join(["#몸속RPG", "#" + cat["ko"], "#인체과학", "#픽셀아트", "#shorts"] + spec.get("tags", []))
    open(f"{od}/upload.txt", "w").write(
        f"[제목 KO] {plan['title']}\n[제목 EN] {spec['title_en']}\n\n[캡션 KO]\n{spec['title_ko']} 🎮\n{tags}\n\n"
        f"[Caption EN]\n{spec['title_en']} 🎮 #bodyRPG #science #pixelart #shorts\n\n[고정댓글]\n{plan['pinned']}\n\n"
        f"[메타] 진입={plan['entry']} 전환={plan['transitions']} BGM={plan['bgm']} 길이={t0:.1f}s 커버색={cat['color']}\n")
    return f"{od}/{spec['id']}.mp4", t0

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]; commit = "--commit" in sys.argv
    specs = json.load(open(args[0])); ids = set(args[1:])
    history = selector.load(selector.HIST, []); sheet = selector.load(selector.SHEET, {s: 10 for s in X.STATS})
    for spec in specs:
        if ids and spec["id"] not in ids: continue
        plan = selector.plan(spec, history, sheet)
        before, after = dict(sheet), plan["sheet_after"]
        path, dur = render(spec, plan, before, after)
        print(f"✓ {spec['id']} {dur:.1f}s 진입={plan['entry']} BGM={'>'.join(plan['bgm'])} → {path}")
        if commit:
            history.append({"id": spec["id"], "entry": plan["entry"]}); sheet = after
        else:  # 같은 배치 안에서는 중복 회피가 동작하도록 메모리상 누적
            history = history + [{"id": spec["id"], "entry": plan["entry"]}]; sheet = after
    if commit:
        json.dump(history, open(selector.HIST, "w"), ensure_ascii=False, indent=1)
        json.dump(sheet, open(selector.SHEET, "w"), ensure_ascii=False, indent=1)
