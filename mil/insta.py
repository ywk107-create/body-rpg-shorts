"""인스타 릴스 업로드·예약 (Instagram API with Instagram Login, 공식 API)
  python mil/insta.py setup                         토큰 확인 + 계정 ID 저장 (처음 한 번)
  python mil/insta.py post MD08                     지금 바로 올리기
  python mil/insta.py plan 2026-12-08 19:00 MD01 MD02 ...   하루 1편씩 예약 (같은 시각)
  python mil/insta.py list                          예약표 보기
  python mil/insta.py due                           예약 시각이 지난 편 올리기 (작업 스케줄러가 30분마다 실행)

인스타 API엔 예약 발행 기능이 없어서, 예약표(../milidot_out/insta_schedule.csv)를 이 스크립트가 보고 시각이 되면 올린다.
→ 예약 시각에 PC가 켜져 있어야 함(꺼져 있었으면 다음에 켜졌을 때 올라감).
영상은 공개 URL이 필요해서 올리는 순간 GitHub ywk107-create/insta-cards 의 posts/<ID>/ 에 mp4·cover.jpg 를 push 한다.
토큰 파일 ../milidot_out/insta.json = {"access_token": "..."} (GitHub에 절대 올리지 않음). 50일 지나면 자동 갱신."""
import os, sys, json, time, csv, subprocess, datetime as dt
import requests
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.normpath(f"{HERE}/../../milidot_out")
CFG, SCHED, CARDS = f"{OUT}/insta.json", f"{OUT}/insta_schedule.csv", f"{OUT}/_insta-cards"
API = "https://graph.instagram.com/v27.0"; REPO = "ywk107-create/insta-cards"; HANDLE = "mili__dot"

def epdir(sid):
    """완성 편 폴더: episodes/<ID>_<부제> (옛 이름 episodes/<ID>도 허용)"""
    import glob
    m = glob.glob(f"{OUT}/episodes/{sid}_*") + glob.glob(f"{OUT}/episodes/{sid}")
    if not m: sys.exit(f"{sid} 폴더 없음: {OUT}/episodes/{sid}_*")
    return m[0]

def cfg():
    if not os.path.isfile(CFG): sys.exit(f"토큰 파일 없음: {CFG} 에 {{\"access_token\": \"...\"}} 저장 (설명: mil/INSTA.md)")
    return json.load(open(CFG, encoding="utf-8"))

def save(c): json.dump(c, open(CFG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def call(method, path, **params):
    c = cfg(); r = requests.request(method, f"{API}/{path}", params={**params, "access_token": c["access_token"]}, timeout=60)
    j = r.json()
    if "error" in j: raise SystemExit(f"API 오류 {path}: {j['error'].get('message')}")
    return j

def refresh(c):
    """장기 토큰은 60일 → 50일 지나면 갱신(만료되면 앱 대시보드에서 새로 발급해야 함)"""
    if time.time() - c.get("saved_at", 0) < 50 * 86400: return c
    j = requests.get("https://graph.instagram.com/refresh_access_token",
                     params={"grant_type": "ig_refresh_token", "access_token": c["access_token"]}, timeout=30).json()
    if "access_token" not in j: raise SystemExit(f"토큰 갱신 실패: {j}")
    c.update(access_token=j["access_token"], saved_at=time.time()); save(c); print("토큰 갱신됨"); return c

def setup():
    c = cfg(); c.setdefault("saved_at", time.time()); save(c)
    me = call("GET", "me", fields="user_id,username")
    if me.get("username") != HANDLE: print(f"⚠ 연결된 계정이 {me.get('username')} (예상: {HANDLE})")
    c.update(user_id=me["user_id"], username=me.get("username")); save(c)
    lim = call("GET", f"{me['user_id']}/content_publishing_limit", fields="quota_usage,config")
    print(f"✓ @{me.get('username')} 연결됨 (ID {me['user_id']}), 24시간 게시 사용량: {lim.get('data', [{}])[0]}")

def caption(sid):
    """upload.txt의 [인스타 캡션] 부분 그대로"""
    t = open(f"{epdir(sid)}/upload.txt", encoding="utf-8").read()
    cap = t.split("[인스타 캡션]\n", 1)[1].split("\n\n[고정댓글]", 1)[0].strip()
    return cap.replace("#shorts", "#reels")[:2200]

def host(sid):
    """mp4(앞부분 moov로 재포장)·cover.jpg를 insta-cards에 push → 공개 URL"""
    src = epdir(sid)
    if not os.path.isdir(f"{CARDS}/.git"):
        subprocess.run(["git", "clone", "--depth", "1", f"https://github.com/{REPO}", CARDS], check=True)
    subprocess.run(["git", "-C", CARDS, "pull", "-q", "--rebase"], check=True)
    d = f"{CARDS}/posts/milidot_{sid}"; os.makedirs(d, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{src}/{sid}.mp4", "-c", "copy", "-movflags", "+faststart", f"{d}/reel.mp4"], check=True)
    Image.open(f"{src}/thumb.png").convert("RGB").save(f"{d}/cover.jpg", quality=90)
    subprocess.run(["git", "-C", CARDS, "add", "-A", "posts"], check=True)
    subprocess.run(["git", "-C", CARDS, "commit", "-q", "-m", f"reel: milidot {sid}"])  # 이미 올렸으면 변경 없음 → 실패해도 무시
    subprocess.run(["git", "-C", CARDS, "push", "-q"], check=True)
    base = f"https://raw.githubusercontent.com/{REPO}/main/posts/milidot_{sid}"
    for _ in range(20):  # raw 주소가 열릴 때까지
        if requests.head(f"{base}/reel.mp4", timeout=30).status_code == 200: break
        time.sleep(15)
    return f"{base}/reel.mp4", f"{base}/cover.jpg"

def post(sid):
    c = refresh(cfg())
    if "user_id" not in c: setup(); c = cfg()
    video, cover = host(sid); uid = c["user_id"]
    box = call("POST", f"{uid}/media", media_type="REELS", video_url=video, cover_url=cover, caption=caption(sid), share_to_feed="true")["id"]
    for _ in range(30):  # 인스타가 영상 처리 끝낼 때까지(보통 1~3분)
        st = call("GET", box, fields="status_code,status")
        if st["status_code"] == "FINISHED": break
        if st["status_code"] in ("ERROR", "EXPIRED"): raise SystemExit(f"{sid} 영상 처리 실패: {st}")
        time.sleep(20)
    else: raise SystemExit(f"{sid} 영상 처리 시간 초과")
    mid = call("POST", f"{uid}/media_publish", creation_id=box)["id"]
    link = call("GET", mid, fields="permalink").get("permalink", "")
    print(f"✓ {sid} 게시 완료 {link}"); return mid, link

# ---------- 예약표 ----------
COLS = ["id", "when", "status", "link"]
def rows():
    if not os.path.isfile(SCHED): return []
    return list(csv.DictReader(open(SCHED, encoding="utf-8-sig")))

def write(rs):
    with open(SCHED, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(rs)

def plan(day, hhmm, ids):
    rs = [r for r in rows() if r["id"] not in ids or r["status"] == "게시"]
    t = dt.datetime.fromisoformat(f"{day} {hhmm}")
    for k, sid in enumerate(ids):
        if not os.path.isfile(f"{epdir(sid)}/{sid}.mp4"): sys.exit(f"{sid} 영상 없음")
        rs.append(dict(id=sid, when=(t + dt.timedelta(days=k)).strftime("%Y-%m-%d %H:%M"), status="예약", link=""))
    write(sorted(rs, key=lambda r: r["when"])); show()

def show():
    for r in rows(): print(f"{r['when']}  {r['id']:5s} {r['status']} {r['link']}")

def due():
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    for r in rows():
        if r["status"] == "예약" and r["when"] <= now:
            rs = rows(); x = next(q for q in rs if q["id"] == r["id"] and q["status"] == "예약")
            try: _, x["link"] = post(r["id"]); x["status"] = "게시"
            except SystemExit as e: x["status"] = "예약"; x["link"] = f"실패: {e}"[:200]; print(e)
            write(rs); break  # 한 번에 1편만(밀린 편은 다음 실행에서)

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = sys.argv[1:]
    if not a: print(__doc__)
    elif a[0] == "setup": setup()
    elif a[0] == "post": [post(s) for s in a[1:]]
    elif a[0] == "plan": plan(a[1], a[2], a[3:])
    elif a[0] == "list": show()
    elif a[0] == "due": due()
