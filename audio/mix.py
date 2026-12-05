"""BGM/효과음 자동 믹서
- 같은 곡이 이어지는 컷들은 하나로 합쳐 끊김 없이 계속 재생 (컷마다 처음부터 다시 시작하지 않음)
- 곡이 바뀔 때만 겹쳐서 교차페이드, 영상 끝은 페이드아웃
- 효과음이 날 때 BGM을 살짝 낮춤(덕킹)"""
import numpy as np, wave, os
SR = 44100
D = os.path.dirname(os.path.abspath(__file__))
STINGERS = {"clear", "levelup"}

def load(path):
    with wave.open(path) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32767.0

def runs(segments):
    """연속된 같은 곡 구간 합치기: [(start, end, bgm)]"""
    out = []
    for s, e, name in sorted(segments):
        if out and out[-1][2] == name and abs(out[-1][1] - s) < 0.05: out[-1] = (out[-1][0], e, name)
        else: out.append((s, e, name))
    return out

def mix(segments, sfx_events, total, out_path, xfade=0.8, duck=0.45, tail=1.2):
    """segments: [(start, end, bgm)]  sfx_events: [(time, sfx)]"""
    N = int(total * SR); bg = np.zeros(N); fx = np.zeros(N); f = int(xfade * SR)
    rs = runs(segments)
    for i, (s, e, name) in enumerate(rs):
        src = load(f"{D}/bgm/{name}.wav")
        a = max(0, int(s * SR) - (f // 2 if i else 0)); b = min(N, int(e * SR) + (f // 2 if i < len(rs) - 1 else 0))
        n = b - a
        seg = src[:n] if name in STINGERS else np.tile(src, n // len(src) + 1)[:n]
        seg = np.pad(seg, (0, n - len(seg))).copy()
        if i and n > f: seg[:f] *= np.linspace(0, 1, f)                    # 앞 곡과 겹치며 들어옴
        if i < len(rs) - 1 and n > f: seg[-f:] *= np.linspace(1, 0, f)     # 다음 곡과 겹치며 나감
        bg[a:b] += seg * 0.6
    k = min(N, int(tail * SR)); bg[N - k:] *= np.linspace(1, 0, k)         # 영상 끝 페이드아웃
    env = np.ones(N)
    for t, name in sfx_events:
        src = load(f"{D}/sfx/{name}.wav"); a = int(t * SR); b = min(N, a + len(src))
        if a >= N: continue
        fx[a:b] += src[:b - a] * 0.9
        da, db = max(0, a - int(0.03 * SR)), min(N, b + int(0.15 * SR))
        env[da:db] = np.minimum(env[da:db], duck)
    k = int(0.04 * SR); env = np.convolve(env, np.ones(k) / k, mode="same")  # 부드러운 덕킹
    out = np.tanh((bg * env + fx) * 1.1) * 0.9
    with wave.open(out_path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())
    return out_path
