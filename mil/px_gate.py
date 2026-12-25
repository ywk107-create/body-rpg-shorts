"""여러 대화가 동시에 일할 때 컴퓨터가 넘치지 않게 차례를 세운다(메모리 부족으로 렌더가 실패한 적 있음, 2026-12-25).
wait(종류, 자리 수): 자리가 날 때까지 기다렸다가 프로그램이 끝날 때까지 자리를 쥔다(죽으면 저절로 풀림). low(): 최종 렌더에 CPU를 양보"""
import ctypes, os, sys, time
_HELD = {}
def low():
    try: k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p; k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x4000)
    except Exception: pass
def wait(kind, n):
    if kind in _HELD or os.environ.get("MIL_GATE") == "0": return
    try: import msvcrt
    except ImportError: return
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out"); os.makedirs(d, exist_ok=True); said = False
    while True:
        for i in range(n):
            f = open(f"{d}/_gate_{kind}{i}", "a+"); f.seek(0)
            try: msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); _HELD[kind] = f; return
            except OSError: f.close()
        if not said: print(f"차례 기다리는 중({kind}, 동시에 {n}개까지)", flush=True); said = True
        time.sleep(1)
def _cpu(pid):
    """그 프로세스가 쓴 CPU 초(없으면 0)"""
    k = ctypes.windll.kernel32; k.OpenProcess.restype = ctypes.c_void_p; h = k.OpenProcess(0x1000, False, pid)
    if not h: return 0.0
    t = [ctypes.c_ulonglong() for _ in range(4)]; ok = k.GetProcessTimes(ctypes.c_void_p(h), *[ctypes.byref(x) for x in t]); k.CloseHandle(ctypes.c_void_p(h)); return (t[2].value + t[3].value) / 1e7 if ok else 0.0
def watch(mins=3, every=20):
    """멈춘 렌더 감시: 일꾼까지 합쳐 mins분 동안 CPU를 거의 안 쓰면 스스로 실패로 끝낸다(일꾼이 죽어 차례를 영원히 붙잡던 문제, 2026-12-25)"""
    import threading, multiprocessing as mp
    if os.name != "nt" or os.environ.get("MIL_GATE") == "0": return
    def run():
        old, idle = -9.0, 0.0
        while True:
            time.sleep(every); ch = mp.active_children(); now = time.process_time() + sum(_cpu(c.pid) for c in ch)
            idle = idle + every if ch and abs(now - old) < .5 else 0.0; old = now
            if idle >= mins * 60:
                print("멈춘 렌더라 끝냅니다(일꾼이 죽음, 대개 메모리 부족). 코드 문제가 아니니 같은 명령을 다시 돌리면 됩니다", flush=True)
                for c in ch: c.kill()
                os._exit(3)
    threading.Thread(target=run, daemon=True).start()
