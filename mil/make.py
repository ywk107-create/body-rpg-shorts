"""밀리도트 대본 → 완성 쇼츠. 렌더 전에 check.py 자동 검수 (오류 있으면 그 편은 렌더 안 함).
사용:  python mil/make.py [대본.json | 폴더 ...] [--check] [--force]
  인자 없으면 mil/specs/ 전체 (이름이 _로 시작하는 파일 제외)
  --check : 검수만    --force : 검수 오류 무시(비권장)
출력:  out/<ID>/<ID>.mp4, contact.png(확인은 이것 1장만), upload.txt, check.txt
대본 형식은 mil/check.py 맨 위, 장면 목록은 python mil/scenes.py"""
import sys, os, subprocess, shutil, glob
sys.stdout.reconfigure(encoding="utf-8")  # 파이프 출력 시 cp949 오류 방지
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, f"{ROOT}/audio"]
if not os.path.exists(f"{ROOT}/audio/sfx/whoosh_soft.wav"):  # 음원은 저장소에 없음 → 첫 실행(또는 곡 추가 뒤) 합성
    subprocess.run([sys.executable, f"{ROOT}/audio/synth.py"], check=True)
import episodes as EP, scenes as SC, check as CK, thumb as TH, ui

# 시리즈별 기본 BGM 후보 (비트에 bgm을 적으면 그게 우선). 편 번호로 돌려서 같은 시리즈도 이웃 편끼리 곡이 다르게
STEALTH = ["stealth", "stealth2", "stealth3"]; DAILY = ["daily", "daily2", "daily3"]
SERIES_BGM = {"병기 해부": STEALTH, "원리 과학": STEALTH, "그날의 기록": ["heal", "heal2", "heal3"], "군대 공감 원리": DAILY,
              "방어망 시뮬레이션": ["battle", "battle2"], "최전방 지도": STEALTH, "비교·랭킹": DAILY}
# 자주 쓰는 효과음은 편마다 변형을 돌려 씀(대본엔 기본 이름 그대로)
SFX_ALT = {"blip": ["blip", "blip_soft", "tick"], "pop_8bit": ["pop_8bit", "pop_low"], "whoosh_rise": ["whoosh_rise", "whoosh_soft"]}

def epnum(spec):
    d = "".join(c for c in spec["id"] if c.isdigit()); return int(d) if d else 0

def pick(opts, k): return opts[k % len(opts)]

def to_episode(spec):
    """JSON 대본 → episodes.render 가 쓰는 비트 튜플 (fn, 최소길이, 자막, 강조, bgm, sfx, 전환, fx, 라벨)"""
    memorial = spec["series"] == CK.MEMORIAL; n = len(spec["beats"]); beats = []; k = epnum(spec)
    bgm0 = pick(SERIES_BGM[spec["series"]], k)
    for i, b in enumerate(spec["beats"]):
        f = dict(b.get("fx") or {})
        if memorial: f.setdefault("grade", "archive")
        else: f = auto_fx(f, b, i)
        beats.append((SC.frame_fn(b["scene"], b.get("args"), b.get("title"), i + 1), b.get("dur", 0), b.get("caption", ""), b.get("hl"),
                      b.get("bgm", bgm0), [(t, pick(SFX_ALT[x], k) if x in SFX_ALT else x) for t, x in b.get("sfx", [])],
                      b.get("trans", "iris" if i == n - 1 else "dither"), f, b.get("labels", [])))
    return dict(id=spec["id"], series=spec["series"], sub=spec["sub"], title=spec["title"], beats=beats,
                sources=spec["sources"], note=spec["note"], tags=spec.get("tags"), upload_text=upload_text(spec), look=spec.get("look"))

IMPACT = {"boom", "hit_crunch"}

def auto_fx(f, b, i):
    """시청 유지용 자동 연출(그날의 기록 제외). 대본에 "auto_fx": false 면 끔
    - 첫 비트: 강조어가 다 찍히는 순간 펀치 줌
    - boom·hit_crunch 효과음: 그 순간 흔들림, 비트의 첫 번째엔 화면 번쩍"""
    if b.get("auto_fx") is False: return f
    cam = {k: list(v) if isinstance(v, list) else v for k, v in (f.get("camera") or {}).items()}
    if i == 0 and b.get("hl"):
        t = ui.hl_t(ui.wrap(b.get("caption", "")), b["hl"])
        if t >= 0: cam.setdefault("punch", []).append((t, 0.12))
    hits = sorted(t for t, s in b.get("sfx", []) if s in IMPACT)
    if hits:
        cam.setdefault("shake", []).extend((t, 3) for t in hits)
        f = {**f, "flash": f.get("flash", []) + hits[:1]}
    return {**f, "camera": cam} if cam else f

DISCLAIMER = "※ 공개 자료만 사용합니다. 이 채널은 개인 채널이며 군 공식 채널이 아닙니다."

def upload_text(spec):
    """업로드용 글 묶음: 유튜브 제목·설명 / 인스타 캡션 / 고정댓글 / 자막 원고"""
    p = spec.get("post") or {}; tags = " ".join(spec.get("tags") or [])
    src = "\n".join(f"- {s}" for s in spec["sources"])
    script = "\n".join(f"{i + 1}. {b.get('caption', '')}" for i, b in enumerate(spec["beats"]))
    q = p.get("question", "")
    return (f"[유튜브 제목]\n{p.get('yt_title', spec['title'])}\n\n"
            f"[유튜브 설명]\n{p.get('body', '')}\n\n{q}\n\n출처\n{src}\n\n{DISCLAIMER}\n{tags}\n\n"
            f"[인스타 캡션]\n{p.get('insta', p.get('body', ''))}\n\n{q}\n\n{tags}\n\n"
            f"[고정댓글]\n📌 {spec['note']}\n출처: {' / '.join(spec['sources'])}\n\n"
            f"[자막 원고]\n{script}\n")

def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    only_check, force = "--check" in argv, "--force" in argv
    files = CK.spec_files(args or [f"{HERE}/specs"])
    if not files: raise SystemExit("대본 없음")
    done, failed = [], []
    for p in files:
        spec = CK.load(p); sid = spec.get("id", os.path.basename(p))
        mp4 = f"{ROOT}/out/{sid}/{sid}.mp4"
        if p not in args and not only_check and os.path.isfile(mp4) and os.path.getmtime(mp4) > os.path.getmtime(p):
            print(f"· {sid} 최신 → 건너뜀 (다시 하려면 파일을 직접 지정)"); continue
        errs, warns, est = CK.check(spec)
        od = f"{ROOT}/out/{sid}"; os.makedirs(od, exist_ok=True)
        with open(f"{od}/check.txt", "w", encoding="utf-8") as f: f.write("\n".join([f"예상 길이 {est:.1f}s", "오류:"] + errs + ["경고:"] + warns))
        for w in warns: print(f"  △ {sid}: {w}")
        if errs and not force:
            print(f"✗ {sid} 검수 오류 → 렌더 안 함"); [print("   -", e) for e in errs]; failed.append(sid); continue
        if only_check: print(f"✓ {sid} 검수 통과 ({est:.1f}s)"); continue
        for b in spec["beats"]:  # 필요한 3D 샷만 로드
            for s in SC.SCENES[b["scene"]][1]:
                if s not in EP.SH: EP.SH[s] = EP.Shot(s)
        path, dur = EP.render(to_episode(spec)); done.append(sid)
        print(f"✓ {sid} {dur:.1f}s → {path}"); TH.make(spec)
        eps = f"{ROOT}/../milidot_out/episodes"  # 업로드용 폴더로 자동 복사: episodes/<ID>_<부제>
        pub = f"{eps}/{sid}_{spec['sub'].replace(' ', '_')}"
        if os.path.isdir(eps):
            for old in glob.glob(f"{eps}/{sid}") + glob.glob(f"{eps}/{sid}_*"):  # 부제가 바뀌었으면 옛 폴더 이름 갱신
                if os.path.normpath(old) != os.path.normpath(pub) and not os.path.exists(pub): os.rename(old, pub)
            os.makedirs(pub, exist_ok=True)
            for f in (path, f"{od}/upload.txt", f"{od}/contact.png", f"{od}/thumb.png"):
                if os.path.isfile(f): shutil.copy2(f, pub)
    print(f"\n완료 {len(done)} / 실패 {len(failed)}" + (f"  {failed}" if failed else ""))
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
