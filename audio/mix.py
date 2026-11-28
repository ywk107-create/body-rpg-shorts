"""BGM/효과음 자동 믹서: 컷별 BGM 교차페이드 + 효과음 시 BGM 덕킹"""
import numpy as np, wave, os
SR = 44100
D = os.path.dirname(os.path.abspath(__file__))
STINGERS = {"clear", "levelup"}

def load(path):
    with wave.open(path) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32767.0

def mix(segments, sfx_events, total, out_path, xfade=0.12, duck=0.45):
    """segments: [(start, end, bgm)]  sfx_events: [(time, sfx)]"""
    N = int(total * SR); bg = np.zeros(N); fx = np.zeros(N)
    for s, e, name in segments:
        src = load(f"{D}/bgm/{name}.wav"); a, b = int(s * SR), min(N, int(e * SR))
        n = b - a
        seg = src[:n] if name in STINGERS else np.tile(src, n // len(src) + 1)[:n]
        seg = np.pad(seg, (0, n - len(seg)))
        f = int(xfade * SR)
        if n > 2 * f: seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        bg[a:b] += seg * 0.6
    env = np.ones(N)
    for t, name in sfx_events:
        src = load(f"{D}/sfx/{name}.wav"); a = int(t * SR); b = min(N, a + len(src))
        fx[a:b] += src[:b - a] * 0.9
        da, db = max(0, a - int(0.03 * SR)), min(N, b + int(0.15 * SR))
        env[da:db] = np.minimum(env[da:db], duck)
    k = int(0.04 * SR); env = np.convolve(env, np.ones(k) / k, mode="same")  # 부드러운 덕킹
    out = np.tanh((bg * env + fx) * 1.1) * 0.9
    with wave.open(out_path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())
    return out_path
