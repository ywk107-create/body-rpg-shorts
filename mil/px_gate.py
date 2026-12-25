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
