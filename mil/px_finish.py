"""편 마무리 한 번에: 본 렌더 → 배포 복사 → 썸네일 → 멈춤·무음 검사 → 두 폴더 파일 대조. 편마다 결과 한 줄.
사용: python mil/px_finish.py MD114 [MD104 …]   (여러 편은 차례로. 백그라운드로 돌리고 그동안 다음 편 3D를 준비)
      python mil/px_finish.py --check MD114 …    (렌더 없이 검사·대조만)
여러 대화가 함께 돌려도 본 렌더는 컴퓨터 전체에서 동시에 2편까지만(out/_slot0·1 잠금, 프로세스가 죽으면 저절로 풀림). 자세한 출력은 out/<ID>/finish.log"""
import glob, hashlib, msvcrt, os, subprocess, sys, time
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); os.chdir(R); sys.path.insert(0, "mil")

def slot():
    while True:
        for i in (0, 1):
            f = open(f"out/_slot{i}", "a+"); f.seek(0)
            try: msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); return f
            except OSError: f.close()
        time.sleep(3)

def one(q, render):
    import px
    t0 = time.time(); od = f"out/{q}"; spec = f"mil/specs/{q}.json"
    if render:
        with open(f"{od}/finish.log", "w", encoding="utf-8") as log:
            for cmd in ([f"mil/px_{q.lower()}.py"], ["-c", f"import sys; sys.path.insert(0, 'mil'); import px; px.publish('{spec}')"], ["mil/px_thumb.py", q]):
                if subprocess.run([sys.executable, "-X", "utf8", *cmd], stdout=log, stderr=log).returncode:
                    log.flush(); return f"{q} 실패({cmd[0]}): " + " / ".join(open(log.name, encoding="utf-8", errors="replace").read().strip().splitlines()[-2:])[-400:]
        if os.path.getmtime(f"{od}/{q}.mp4") < t0: return f"{q} 실패: 새 mp4가 만들어지지 않았다"
    bad = px.check_motion(f"{od}/{q}.mp4"); pub = glob.glob(f"../milidot_out/episodes/{q}_*")
    if len(pub) != 1: return f"{q} 실패: 배포 폴더 {len(pub)}개"
    h = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest() if os.path.exists(p) else p
    bad += [f"{n} 다름" for n in (f"{q}.mp4", "thumb.png", "upload.txt") if h(f"{od}/{n}") != h(f"{pub[0]}/{n}")]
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
