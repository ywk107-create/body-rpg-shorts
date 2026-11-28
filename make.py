"""명세서(비트 구조) → 완성 에피소드. 렌더 전에 check.py 자동 검수.
사용:  python make.py specs.json [ID ...] [--commit] [--force]
  --commit : 업로드 확정 후 이력/P1 시트 반영    --force : 검수 오류 무시(비권장)
출력:  out/<ID>/<ID>.mp4, contact.png, upload.txt, check.txt
"""
import sys, os, json, math, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ROOT, f"{ROOT}/engine", f"{ROOT}/audio"]
from PIL import Image, ImageDraw
import lib, anim, entry, entries2 as E2, extras as X, scenes, hudx
from anim import ease, dither, INK
import selector, check
from library import CATEGORIES
from mix import mix
if not os.path.exists(f"{ROOT}/audio/bgm/daily.wav"):  # 음원은 저장소에 안 올림 → 첫 실행 시 합성
    subprocess.run([sys.executable, f"{ROOT}/audio/synth.py"], check=True)

FPS = 30; W, H, S = lib.W, lib.H, lib.S
DANGER = {"illness", "injury", "wound"}
HEROES = {"virus": entry.hero_virus, "rod": entry.hero_rod, "cluster": entry.hero_cluster, "none": lambda *a: None}
entry.label = lambda *a, **k: None

def entry_fn(name, spec):
    hero = HEROES.get(spec.get("hero", "none"), HEROES["none"]); reg = spec.get("region")
    if name == "tunnel": return (lambda t: entry.frame(dict(entry.ROUTES[0], hero=hero), 0, t)), 3.5
    f, d = E2.ENTRY_FUNCS[name]
    if name == "mag_zoom": return (lambda t: f(min(t, d), hero, region=reg)), d
    return (lambda t: f(min(t, d), hero)), d

# ---------- 자동 BGM / 효과음 ----------
def beat_bgm(spec, b):
    sc = b["scene"]; role = "entry" if sc == "entry" else scenes.SCENES[sc][2]; cat = spec["category"]
    if role == "hook": return "warning" if cat in DANGER else ("stealth" if cat == "sleep" else "daily")
    if role == "entry": return "heal" if cat == "sleep" else "stealth"
    if role == "conflict": return "stealth" if sc in ("hypnogram", "tired_day") else ("boss" if spec.get("series") else "battle")
    if role == "recovery": return "heal"
    if role == "result": return ("clear" if cat in DANGER else "levelup") if sc == "result" else "daily"
    return "boss"

SFX_BY_SCENE = {"hook_sneeze": [(1.7, "hit_crunch")], "hook_ankle_trip": [(1.4, "hit_crunch")],
                "hook_gym_squat": [(0.9, "blip"), (2.7, "blip")], "hook_bed_night": [(0.2, "blip")],
                "entry": [(0.4, "whoosh_rise"), (1.0, "zap")], "invade": [(1.1, "zap"), (1.5, "zap")],
                "battle": [(1.0, "hit_crunch"), (1.6, "hit_crunch"), (2.2, "pop_8bit"), (2.6, "pop_8bit")],
                "microtear": [(0.4, "hit_crunch"), (0.75, "hit_crunch"), (1.1, "hit_crunch")], "rebuild": [(0.8, "jingle_up")],
                "inflame": [(0.5, "buzz_down")], "hypnogram": [(1.0, "alarm_2tone")], "tired_day": [(0.3, "buzz_down"), (1.0, "buzz_down"), (1.7, "buzz_down")],
                "brain_clean": [(0.3, "pop_8bit")], "regen": [(0.3, "pop_8bit")], "item": [(0.3, "coin_get")],
                "sheet": [(0.7, "jingle_up")], "cliff": [(0.0, "alarm_2tone")], "compare": [(0.0, "zap")]}

def trans_for(prev, b):
    if b["scene"] == "entry": return None, 0
    if prev["scene"] == "entry": return "dither", 0.4
    if b["scene"] in ("result", "sheet", "cliff"): return "iris", 0.6
    if b.get("time") and b.get("time") != prev.get("time"): return "push", 0.5
    return "dither", 0.35
TRANS = {"push": anim.t_push, "iris": anim.t_iris, "dither": lambda a, b, p: dither(a, b, ease(p))}

def overlay(img, spec, b, lt, prev_hp, cap_t):
    sc = b["scene"]
    if sc in ("sheet", "cliff"): return hudx.caption(img, b.get("say", ""), cap_t, b.get("hl"))
    st = b.get("status", []); hp = hudx.hp_now(b.get("hp", prev_hp), prev_hp, lt)
    img = hudx.status_fx(img, st, hp, lt)
    d = ImageDraw.Draw(img)
    hudx.hud(d, hp, prev_hp, lt, st)
    anim.timeb(d, b.get("time", "NOW"))
    return hudx.caption(img, b.get("say", ""), cap_t, b.get("hl"))

def render(spec, plan, before, after):
    od = f"{ROOT}/out/{spec['id']}"; os.makedirs(od, exist_ok=True)
    ef, edur = entry_fn(plan["entry"], spec)
    ctx = dict(region=spec.get("region"), before=before, after=after, title_en=spec["title_en"], series=spec.get("series"),
               next_en=spec.get("next_en"), item=spec.get("item"), compare=spec.get("compare"), banner=spec.get("banner", "CLEARED!"),
               regen_base=spec.get("regen_base", "tissue"))
    beats = spec["beats"]; fns, durs = [], []
    for b in beats:
        if b["scene"] == "entry": fns.append(ef)
        else: f = scenes.SCENES[b["scene"]][0]; fns.append((lambda f: lambda t: f(t, ctx))(f))
        durs.append(check.beat_len(b, edur))
    files, segs, fx, t0, thumbs = [], [], [], 0.0, []
    first = None; prev_hp = 100
    for i, b in enumerate(beats):
        dur = durs[i]; fn = fns[i]
        tname, tdur = trans_for(beats[i - 1], b) if i else (None, 0)
        if tname:
            pb = beats[i - 1]; pph = beats[i - 2].get("hp", 100) if i > 1 else 100
            a = overlay(fns[i - 1](durs[i - 1] - 1 / FPS), spec, pb, durs[i - 1], pph, 99)
            bimg = fns[i](0)
        path = f"{od}/b{i}.mp4"; tmp = path + ".tmp.mp4"
        pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W*S}x{H*S}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-f", "mp4", tmp], stdin=subprocess.PIPE)
        n = int(round((dur + tdur) * FPS)); tn = int(tdur * FPS)
        last = i == len(beats) - 1; loopn = int(0.4 * FPS) if last else 0
        for k in range(n):
            lt = max(0, (k - tn) / FPS)
            if k < tn: frame = TRANS[tname](a, bimg, k / tn)
            else: frame = overlay(fn(lt), spec, b, lt, prev_hp, lt)
            if first is None: first = frame.copy()
            if last and k >= n - loopn: frame = X.loop_tail(frame, first, (k - (n - loopn)) / loopn)
            if k == n - int(0.5 * FPS): thumbs.append(frame.copy())  # 자막 다 나온 뒤
            pr.stdin.write(frame.resize((W * S, H * S), Image.NEAREST).tobytes())
        pr.stdin.close()
        if pr.wait() != 0: raise SystemExit(f"ffmpeg 실패: 비트 {i}")
        os.replace(tmp, path); files.append(path)
        segs.append((t0, t0 + dur + tdur, beat_bgm(spec, b)))
        sfx = list(SFX_BY_SCENE.get(b["scene"], []))
        if b.get("hp", prev_hp) < prev_hp - 9 and not b["scene"].startswith("hook"): sfx.append((0.05, "hit_crunch"))
        fx += [(t0 + tdur + a2, s) for a2, s in sfx]
        t0 += dur + tdur; prev_hp = b.get("hp", prev_hp)
    open(f"{od}/list.txt", "w").write("".join(f"file '{f}'\n" for f in files))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{od}/list.txt", "-c", "copy", f"{od}/silent.mp4"], check=True)
    mix(segs, fx, t0, f"{od}/audio.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{od}/silent.mp4", "-i", f"{od}/audio.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", f"{od}/{spec['id']}.mp4"], check=True)
    for f in files + [f"{od}/list.txt", f"{od}/silent.mp4", f"{od}/audio.wav"]: os.remove(f)
    cols = 4; rows = (len(thumbs) + cols - 1) // cols
    sh = Image.new("RGB", (cols * 190 + 10, rows * 330 + 10), INK)
    for k, im in enumerate(thumbs): sh.paste(im, (10 + (k % cols) * 190, 10 + (k // cols) * 330))
    sh.save(f"{od}/contact.png")
    cat = CATEGORIES[spec["category"]]
    script = "\n".join(f"{k+1}. {b.get('say','')}" for k, b in enumerate(beats))
    pinned_en = f"📌 {spec['title_en']}\nThe real science: {spec.get('reality_note_en', '')}\nSources: {' / '.join(spec['sources'])}\nFor education only - not medical advice."
    open(f"{od}/upload.txt", "w").write(
        f"[Title] {spec['title_en']}\n\n[Caption]\n{spec['title_en']} 🎮 #bodyRPG #science #pixelart #health #{cat['en']} #shorts\n\n"
        f"[Pinned comment]\n{pinned_en}\n\n[Script]\n{script}\n\n"
        f"[KO 참고] {plan['title']}\n{plan['pinned']}\n\n[meta] entry={plan['entry']} length={t0:.1f}s cover={cat['color']}\n")
    return f"{od}/{spec['id']}.mp4", t0

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    commit, force = "--commit" in sys.argv, "--force" in sys.argv
    specs = json.load(open(args[0])); ids = set(args[1:])
    history = selector.load(selector.HIST, []); sheet = selector.load(selector.SHEET, {s: 10 for s in X.STATS})
    for spec in specs:
        if ids and spec["id"] not in ids: continue
        spec.setdefault("cuts", [{"role": "hook"}])
        plan = selector.plan(spec, history, sheet)
        _, edur = entry_fn(plan["entry"], spec)
        last_hook = history[-1].get("hook") if history else None
        errs, warns, est = check.check(spec, plan["entry"], edur, last_hook)
        os.makedirs(f"{ROOT}/out/{spec['id']}", exist_ok=True)
        open(f"{ROOT}/out/{spec['id']}/check.txt", "w").write("\n".join(["오류:"] + errs + ["경고:"] + warns))
        if errs and not force:
            print(f"✗ {spec['id']} 검수 오류로 렌더 중단:"); [print("   -", e) for e in errs]; continue
        for w in warns: print(f"  △ {spec['id']}: {w}")
        before, after = dict(sheet), plan["sheet_after"]
        path, dur = render(spec, plan, before, after)
        print(f"✓ {spec['id']} {dur:.1f}s 진입={plan['entry']} → {path}")
        rec = {"id": spec["id"], "entry": plan["entry"], "hook": spec["beats"][0]["scene"]}
        history = history + [rec]; sheet = after
    if commit:
        json.dump(history, open(selector.HIST, "w"), ensure_ascii=False, indent=1)
        json.dump(sheet, open(selector.SHEET, "w"), ensure_ascii=False, indent=1)
