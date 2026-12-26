"""편 마무리 한 번에: 본 렌더 → 업로드 글 → 썸네일 → 멈춤·무음 검사 → 폴더 정리. 편마다 결과 한 줄.
완성본은 out/<ID>/ 한 곳: 맨 위엔 올릴 파일 4개(mp4·thumb.png·upload.txt·contact.png)만, 미리보기·기록은 out/<ID>/작업/으로 옮긴다.
사용: python mil/px_finish.py MD114 [MD104 …]   (여러 편은 차례로. 백그라운드로 돌리고 그동안 다음 편 3D를 준비)
      python mil/px_finish.py --check MD114 …    (렌더 없이 검사만)
여러 대화가 함께 돌려도 본 렌더는 컴퓨터 전체에서 동시에 2편까지만(out/_slot0·1 잠금, 프로세스가 죽으면 저절로 풀림). 자세한 출력은 out/<ID>/작업/finish.log(실패하면 out/<ID>/finish.log)"""
import glob, json, msvcrt, os, subprocess, sys, time
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); os.chdir(R); sys.path.insert(0, "mil")

def slot():
    while True:
        for i in (0, 1):
            f = open(f"out/_slot{i}", "a+"); f.seek(0)
            try: msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); return f
            except OSError: f.close()
        time.sleep(3)

def tidy(q):
    """올릴 파일 4개와 하위 폴더만 남기고 나머지 낱개 파일은 작업/으로. 3D 재료는 out 밖 px3/<ID>/"""
    od = f"out/{q}"; keep = {f"{q}.mp4", "thumb.png", "upload.txt", "contact.png"}
    for n in os.listdir(od):
        if n not in keep and os.path.isfile(f"{od}/{n}"):
            os.makedirs(f"{od}/작업", exist_ok=True)
            try: os.replace(f"{od}/{n}", f"{od}/작업/{n}")
            except PermissionError: pass  # 다른 창에서 열어 둔 파일은 다음에

def index():
    """out/_목록.txt: 번호로 제목 찾기"""
    s = [json.load(open(f, encoding="utf-8")) for f in glob.glob("mil/specs/MD*.json")]
    s = sorted((x for x in s if os.path.exists(f"out/{x['id']}/{x['id']}.mp4")), key=lambda x: int(x["id"][2:]))
    open("out/_목록.txt", "w", encoding="utf-8-sig").write("".join(f"{x['id']}  {x['sub']}  |  {x['title']}\n" for x in s))

def one(q, render):
    import px
    t0 = time.time(); od = f"out/{q}"; spec = f"mil/specs/{q}.json"
    if render:
        os.makedirs(od, exist_ok=True)
        with open(f"{od}/finish.log", "w", encoding="utf-8") as log:
            for cmd in ([f"mil/px_{q.lower()}.py"], ["-c", f"import sys; sys.path.insert(0, 'mil'); import px; px.publish('{spec}')"], ["mil/px_thumb.py", q]):
                if subprocess.run([sys.executable, "-X", "utf8", *cmd], stdout=log, stderr=log).returncode:
                    log.flush(); return f"{q} 실패({cmd[0]}): " + " / ".join(open(log.name, encoding="utf-8", errors="replace").read().strip().splitlines()[-2:])[-400:]
        if os.path.getmtime(f"{od}/{q}.mp4") < t0: return f"{q} 실패: 새 mp4가 만들어지지 않았다"
    bad = px.check_motion(f"{od}/{q}.mp4")
    bad += [f"{n} 없음" for n in ("thumb.png", "upload.txt", "contact.png") if not os.path.exists(f"{od}/{n}")]
    if render and not bad: tidy(q); index()
    return f"{q} {'불합격: ' + ', '.join(bad) if bad else '합격'} ({time.time() - t0:.0f}초) → 그림은 {od}/contact.png로 확인"

if __name__ == "__main__":
    ids = [a.upper() for a in sys.argv[1:] if a != "--check"]; render = "--check" not in sys.argv; ok = True
    for q in ids:
        s = slot() if render else None
        try: r = one(q, render)
        except Exception as e: r = f"{q} 실패: {e}"
        finally: s and s.close()
        ok &= " 합격 " in r; print(r, flush=True)
    sys.exit(not ok)
