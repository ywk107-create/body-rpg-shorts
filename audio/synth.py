"""칩튠 합성기: 사각파(리드/화음) + 삼각파(베이스) + 노이즈(드럼). 모든 곡/효과음 자체 제작 → 저작권 100% 소유
python synth.py  → audio/bgm/*.wav, audio/sfx/*.wav 생성"""
import numpy as np, wave, os, random

SR = 44100
OUT = os.path.dirname(os.path.abspath(__file__))

def midi(n): return 440.0 * 2 ** ((n - 69) / 12)

def pulse(f, n, duty=0.5):
    ph = (np.arange(n) * f / SR) % 1.0
    return np.where(ph < duty, 1.0, -1.0)

def tri(f, n):
    ph = (np.arange(n) * f / SR) % 1.0
    return 4 * np.abs(ph - 0.5) - 1

def noise(n, seed=0, step=1):
    r = np.random.default_rng(seed).uniform(-1, 1, n // step + 1)
    return np.repeat(r, step)[:n]

def env(n, a=0.005, d=0.08, s=0.6, r=0.03):
    e = np.ones(n) * s
    A, D, R = int(a * SR), int(d * SR), int(r * SR)
    A = min(A, n); e[:A] = np.linspace(0, 1, A)
    D2 = min(D, max(0, n - A)); e[A:A + D2] = np.linspace(1, s, D2)
    if R < n: e[-R:] *= np.linspace(1, 0, R)
    return e

SCALES = {"major": [0, 2, 4, 5, 7, 9, 11], "minor": [0, 2, 3, 5, 7, 8, 10], "phryg": [0, 1, 3, 5, 7, 8, 10]}

def chord(root, scale, deg):
    sc = SCALES[scale]
    return [root + sc[(deg + k) % 7] + 12 * ((deg + k) // 7) for k in (0, 2, 4)]

def scale_notes(root, scale, lo, hi):
    out = []
    for o in range(-3, 4):
        for s in SCALES[scale]:
            n = root + s + 12 * o
            if lo <= n <= hi: out.append(n)
    return sorted(out)

def place(buf, sig, start):
    end = min(len(buf), start + len(sig))
    if start < len(buf): buf[start:end] += sig[:end - start]

def kick(n=int(0.12 * SR)):
    f = np.linspace(150, 45, n); ph = np.cumsum(f) / SR
    return np.sin(2 * np.pi * ph) * np.linspace(1, 0, n) ** 2

def snare(seed): n = int(0.11 * SR); return noise(n, seed, 3) * np.linspace(1, 0, n) ** 2 * 0.7
def hat(seed): n = int(0.03 * SR); x = noise(n, seed); return np.diff(x, prepend=0) * np.linspace(1, 0, n) * 0.35

def track(bpm, root, scale, prog, bars=8, seed=1, lead_rhythm=(2, 2, 4, 2, 2, 4), lead_oct=12, duty=0.25,
          arp=True, arp_rate=2, bass="root8", drums="basic", lead_on=True, pad=False, vol=(0.22, 0.09, 0.30, 0.5)):
    rnd = random.Random(seed)
    step = 60 / bpm / 4; spb = int(step * SR * 16)
    N = spb * bars
    L, A, B, D = (np.zeros(N) for _ in range(4))
    pool = scale_notes(root + lead_oct, scale, root + lead_oct - 3, root + lead_oct + 14)
    motif = None
    for bar in range(bars):
        ch = chord(root, scale, prog[bar % len(prog)]); b0 = bar * spb
        # --- lead: 2마디 모티프 반복 + 변주
        if lead_on:
            if bar % 4 == 0 or motif is None:
                motif = []; cur = rnd.choice([n for n in pool if (n - root) % 12 in [(c - root) % 12 for c in ch]] or pool)
                pos = 0
                for ln in lead_rhythm:
                    motif.append((pos, ln, cur)); pos += ln
                    i = pool.index(cur) if cur in pool else 0
                    cur = pool[max(0, min(len(pool) - 1, i + rnd.choice([-2, -1, 1, 1, 2, 0])))]
            shift = 0 if bar % 2 == 0 else rnd.choice([0, 0, 2, -1])
            for pos, ln, n in motif:
                if pos >= 16: break
                if bar % 4 == 3 and pos >= 8:
                    n = ch[0] + lead_oct
                idx = pool.index(n) if n in pool else 0
                n = pool[max(0, min(len(pool) - 1, idx + shift))]
                ns = int(ln * step * SR)
                place(L, pulse(midi(n), ns, duty) * env(ns, d=0.1, s=0.5), b0 + int(pos * step * SR))
        # --- arp / pad
        if pad:
            ns = spb
            sig = sum(tri(midi(c + 12), ns) for c in ch) / 3 * env(ns, a=0.15, d=0.3, s=0.8, r=0.2)
            place(A, sig * 1.6, b0)
        if arp:
            for k in range(0, 16, arp_rate):
                n = ch[k // arp_rate % 3] + 12; ns = int(arp_rate * step * SR)
                place(A, pulse(midi(n), ns, 0.125) * env(ns, d=0.05, s=0.3), b0 + int(k * step * SR))
        # --- bass
        for k in range(16):
            n = ch[0] - 12; play = False; ln = 2
            if bass == "root8": play = k % 2 == 0
            elif bass == "walk": play = k % 4 == 0; ln = 4; n = (ch[0] - 12) + [0, 3, 5, 7][k // 4] * (1 if scale == "major" else 1)
            elif bass == "oct": play = k % 2 == 0; n = ch[0] - 12 + (12 if k % 4 == 2 else 0)
            elif bass == "long": play = k == 0; ln = 16
            if play:
                ns = int(ln * step * SR); place(B, tri(midi(n), ns) * env(ns, d=0.1, s=0.8), b0 + int(k * step * SR))
        # --- drums
        for k in range(16):
            t0 = b0 + int(k * step * SR)
            if drums == "basic":
                if k in (0, 8): place(D, kick(), t0)
                if k in (4, 12): place(D, snare(k + bar), t0)
                if k % 2 == 0: place(D, hat(k), t0)
            elif drums == "drive":
                if k % 4 == 0 or k == 10: place(D, kick(), t0)
                if k in (4, 12): place(D, snare(k + bar), t0)
                place(D, hat(k + bar) * (1 if k % 2 == 0 else 0.5), t0)
            elif drums == "hats":
                if k % 4 == 2: place(D, hat(k), t0)
                if k == 0 and bar % 2 == 0: place(D, kick() * 0.6, t0)
            elif drums == "heavy":
                if k % 2 == 0: place(D, kick(), t0)
                if k in (4, 12): place(D, snare(k), t0)
    mix = L * vol[0] + A * vol[1] + B * vol[2] + D * vol[3]
    return mix

def soft(x, k):
    """간단한 저역 통과(이동 평균 k칸): 사각파의 날카로움을 깎는다"""
    return np.convolve(x, np.ones(k) / k, "same") if k > 1 else x

def song(bpm, root, scale, A, B, seed=1, bars=20, lead=(3, 3, 2, 4, 4), duty=0.25, drums="basic", bass="pulse", arp=2, pad=True, lead_oct=12, echo=0.32, soften=5, vol=(0.17, 0.06, 0.28, 0.42, 0.10), ping=0):
    """긴 곡(2026-12-24): 도입 2마디(베이스·드럼) → A 8마디 → B 6마디(화음 바뀌고 가락 한 옥타브 위·3도 화음) → A 4마디. 34초 영상에서 반복이 거의 안 들리게 40초 이상으로.
    가락은 강박에 화음 구성음만, 나머지는 옆 음으로 이동. echo = 가락 메아리 세기, ping = 몇 마디마다 레이더 음"""
    rn = random.Random(seed); st = 60 / bpm / 4; spb = int(st * 16 * SR); N = spb * bars; L, C, Q, D, P = (np.zeros(N) for _ in range(5)); at = lambda bar, k: bar * spb + int(k * st * SR)
    pool = scale_notes(root + lead_oct, scale, root + lead_oct - 5, root + lead_oct + 12); mot = {}
    def motif(tag, ch):
        if tag not in mot:
            seq, i, pos = [], None, 0
            for ln in lead:
                tones = [j for j, n in enumerate(pool) if (n - root) % 12 in {(c - root) % 12 for c in ch}]
                if i is None: i = rn.choice(tones[1:-1] or tones)
                elif pos % 8 == 0: i = min(tones, key=lambda j: abs(j - i))
                else: i = max(0, min(len(pool) - 1, i + rn.choice((-2, -1, -1, 1, 1, 2))))
                seq.append((pos, ln, i)); pos += ln
            mot[tag] = seq
        return mot[tag]
    for bar in range(bars):
        sec = "I" if bar < 2 else "A" if bar < 10 else "B" if bar < 16 else "A2"; prog = B if sec == "B" else A; ch = chord(root, scale, prog[(bar - (10 if sec == "B" else 2)) % len(prog)]); last = bar in (9, 15, bars - 1)
        if sec != "I" and lead:
            tones = [j for j, n in enumerate(pool) if (n - root) % 12 in {(c - root) % 12 for c in ch}]
            for pos, ln, i in motif(sec[0] + str(bar % 2), ch):
                if last and pos >= 8: break
                if pos % 8 == 0: i = min(tones, key=lambda j: abs(j - i))
                n = int(ln * st * SR * .94); oc = 12 if sec == "B" else 0; place(L, pulse(midi(pool[i] + oc), n, duty) * env(n, d=0.12, s=0.45, r=0.05), at(bar, pos))
                if sec == "B" and i >= 2: place(L, pulse(midi(pool[i - 2] + oc), n, .5) * env(n, d=0.12, s=0.35, r=0.05) * .45, at(bar, pos))
        if arp and sec != "I":
            for k in range(0, 16, arp): n = int(arp * st * SR); place(C, pulse(midi((ch + [ch[0] + 12])[(k // arp) % 4] + 12), n, 0.125) * env(n, d=0.05, s=0.25), at(bar, k))
        if pad: place(P, sum(tri(midi(c), spb) + tri(midi(c) * 1.004, spb) for c in ch) / 6 * env(spb, a=0.12, d=0.3, s=0.85, r=0.12), at(bar, 0))
        pat = dict(pulse=[(k, 2, 0) for k in range(0, 16, 2)], drive=[(k, 1, 12 if k % 8 == 6 else 0) for k in range(16) if k % 4 != 3], long=[(0, 14, 0)], step=[(0, 3, 0), (3, 3, 0), (6, 2, 7), (8, 3, 0), (11, 3, 0), (14, 2, 12)], half=[(0, 6, 0), (8, 6, 0)])[bass]
        for k, ln, o in pat: n = int(ln * st * SR * .95); place(Q, tri(midi(ch[0] - 12 + o), n) * env(n, d=0.1, s=0.8), at(bar, k))
        for k in range(16):
            t0 = at(bar, k); acc = 1.0 if k % 4 == 0 else .6
            if drums in ("basic", "march", "drive") and k in ((0, 8) if drums != "drive" else (0, 4, 8, 12)): place(D, kick(), t0)
            if drums in ("basic", "drive") and k in (4, 12) and sec != "I": place(D, snare(k + bar), t0)
            if drums == "march" and k in (0, 3, 4, 6, 8, 11, 12, 14, 15): place(D, snare(k + bar) * (.8 if k in (4, 12) else .32), t0)
            if drums in ("basic", "drive", "hats") and k % 2 == 0: place(D, hat(k + bar) * acc, t0)
            if drums == "hats" and k == 0 and bar % 2 == 0: place(D, kick() * .7, t0)
            if last and drums in ("basic", "drive", "march") and k >= 12: place(D, snare(k) * (.4 + .15 * (k - 12)), t0)                      # 마디 끝 채우기
        if ping and bar % ping == 0: n = int(1.2 * SR); place(L, tri(midi(root + 36), n) * np.exp(-np.linspace(0, 8, n)) * .9, at(bar, 0))
    L = soft(L, soften); dl = int(3 * st * SR); wet = L.copy()
    for k in range(1, 4): wet += np.roll(L, dl * k) * echo ** k                                                                    # 메아리는 끝→처음으로 넘어가 이음매가 없다
    return wet * vol[0] + soft(C, 3) * vol[1] + Q * vol[2] + D * vol[3] + P * vol[4] * 3

def stinger(notes, durs, duty=0.25, hold_chord=None, hold=0.8):
    parts = []
    for n, dsec in zip(notes, durs):
        ns = int(dsec * SR); parts.append(pulse(midi(n), ns, duty) * env(ns, d=0.06, s=0.6) * 0.35)
    sig = np.concatenate(parts)
    if hold_chord:
        ns = int(hold * SR)
        h = sum(pulse(midi(n), ns, 0.25) for n in hold_chord) / len(hold_chord) * env(ns, a=0.01, d=0.2, s=0.7, r=0.4) * 0.35
        h += tri(midi(hold_chord[0] - 12), ns) * env(ns, r=0.4) * 0.3
        sig = np.concatenate([sig, h])
    return sig

def siren_bgm():
    """공습경보 파상음(5초 오름·3초 내림) ×2 = 16초 + 같은 길이(120bpm 8마디) 긴장 반주 → 끊김 없이 반복"""
    n = 16 * SR; t = np.arange(n) / SR % 8
    k = np.where(t < 5, t / 5, 1 - (t - 5) / 3); f = 300 + 380 * np.sin(k * np.pi / 2) ** 2
    ph = np.cumsum(f) / SR % 1
    wail = (4 * np.abs(ph - 0.5) - 1) * 0.7 + np.where(ph < 0.5, 1.0, -1.0) * 0.3
    return wail * 0.32 + track(120, 50, "phryg", [0, 1, 0, 1], seed=7, lead_on=False, arp=False, drums="drive", bass="root8", vol=(0, 0, 0.30, 0.45))

BGM = {
    "siren":   siren_bgm,
    "daily":   lambda: track(110, 60, "major", [0, 4, 5, 3], seed=3, drums="basic", bass="root8"),
    "warning": lambda: track(140, 62, "phryg", [0, 1, 0, 1], seed=7, lead_rhythm=(1, 1, 2, 1, 1, 2, 4, 4), duty=0.5, drums="drive", bass="root8"),
    "stealth": lambda: track(96, 57, "minor", [0, 3, 0, 4], seed=11, lead_rhythm=(4, 2, 6, 4), arp=False, bass="walk", drums="hats", vol=(0.16, 0.09, 0.34, 0.5)),
    "battle":  lambda: track(160, 64, "minor", [0, 5, 6, 0], seed=5, lead_rhythm=(2, 2, 2, 2, 4, 2, 2), arp_rate=1, drums="drive", bass="oct"),
    "boss":    lambda: track(150, 48, "phryg", [0, 1, 0, 4], seed=9, lead_rhythm=(4, 4, 2, 2, 4), lead_oct=24, duty=0.5, drums="heavy", bass="oct", vol=(0.2, 0.08, 0.36, 0.55)),
    "heal":    lambda: track(72, 65, "major", [0, 2, 3, 0], seed=13, lead_rhythm=(8, 4, 4), arp_rate=4, pad=True, bass="long", drums="none", vol=(0.12, 0.08, 0.22, 0)),
    # 변주곡: 같은 시리즈도 편마다 다른 곡(mil/make.py SERIES_BGM이 편 번호로 돌림)
    "stealth2": lambda: track(88, 52, "minor", [0, 5, 3, 4], seed=21, lead_rhythm=(6, 2, 4, 4), arp=False, bass="walk", drums="hats", vol=(0.15, 0.09, 0.34, 0.5)),
    "stealth3": lambda: track(104, 55, "phryg", [0, 1, 3, 1], seed=31, lead_rhythm=(4, 4, 8), arp_rate=4, bass="long", drums="hats", vol=(0.14, 0.08, 0.32, 0.45)),
    "daily2":  lambda: track(118, 62, "major", [0, 3, 4, 0], seed=17, lead_rhythm=(2, 2, 2, 2, 4, 4), drums="basic", bass="oct"),
    "daily3":  lambda: track(100, 57, "major", [5, 3, 0, 4], seed=23, lead_rhythm=(4, 2, 2, 4, 4), duty=0.125, drums="basic", bass="root8"),
    "heal2":   lambda: track(66, 60, "major", [0, 5, 3, 4], seed=19, lead_rhythm=(8, 8), arp_rate=4, pad=True, bass="long", drums="none", vol=(0.10, 0.08, 0.22, 0)),
    "heal3":   lambda: track(70, 57, "minor", [0, 5, 2, 6], seed=29, lead_rhythm=(8, 4, 4), arp_rate=4, pad=True, bass="long", drums="none", vol=(0.11, 0.08, 0.22, 0)),
    "battle2": lambda: track(150, 59, "minor", [0, 3, 4, 0], seed=27, lead_rhythm=(2, 2, 4, 2, 2, 4), arp_rate=1, drums="drive", bass="oct"),
    # 긴 곡 8개(2026-12-24, song()): 픽셀 편은 이쪽을 먼저 쓴다
    "march":    lambda: song(112, 55, "minor", [0, 5, 3, 4], [5, 6, 0, 4], seed=41, lead=(3, 1, 4, 3, 1, 4), drums="march", bass="half", arp=0),
    "recon":    lambda: song(92, 52, "minor", [0, 0, 5, 4], [3, 5, 0, 4], seed=47, bars=20, lead=(6, 2, 8), drums="hats", bass="step", arp=4, ping=4, echo=0.42),
    "hangar":   lambda: song(124, 50, "minor", [0, 5, 6, 0], [3, 5, 6, 4], seed=53, bars=22, lead=(3, 3, 2, 3, 3, 2), drums="drive", bass="drive"),
    "horizon":  lambda: song(128, 57, "major", [0, 4, 5, 3], [3, 4, 5, 4], seed=59, bars=24, lead=(4, 2, 2, 4, 4), drums="basic", bass="pulse"),
    "ocean":    lambda: song(88, 50, "minor", [0, 6, 5, 6], [2, 6, 3, 4], seed=61, bars=18, lead=(8, 4, 4), drums="hats", bass="long", arp=2, echo=0.45),
    "lab":      lambda: song(106, 60, "major", [0, 5, 3, 4], [5, 3, 0, 4], seed=67, bars=20, lead=(2, 2, 4, 2, 2, 4), duty=0.125, drums="basic", bass="step"),
    "briefing": lambda: song(100, 53, "minor", [0, 3, 5, 4], [5, 3, 6, 4], seed=71, bars=20, lead=(4, 4, 3, 3, 2), duty=0.5, soften=9, drums="basic", bass="half", ping=8),
    "requiem":  lambda: song(62, 57, "minor", [0, 5, 2, 6], [3, 0, 5, 4], seed=73, bars=18, lead=(8, 4, 4), duty=0.5, soften=13, drums="none", bass="long", arp=4, echo=0.5, vol=(0.10, 0.04, 0.22, 0, 0.13)),
    "clear":   lambda: stinger([60, 64, 67, 72, 67, 72], [0.1, 0.1, 0.1, 0.25, 0.1, 0.15], hold_chord=[72, 76, 79], hold=1.1),
    "levelup": lambda: stinger([72, 76, 79, 84], [0.07, 0.07, 0.07, 0.07], hold_chord=[84, 88], hold=0.5),
}

def sweep(f0, f1, dur, duty=0.5, kind="pulse"):
    n = int(dur * SR); f = np.geomspace(f0, f1, n); ph = np.cumsum(f) / SR % 1
    return np.where(ph < duty, 1.0, -1.0) if kind == "pulse" else 4 * np.abs(ph - 0.5) - 1

SFX = {
    "whoosh_rise": lambda: noise(int(0.5 * SR), 1, 1) * np.linspace(0, 1, int(0.5 * SR)) ** 2 * 0.4 + sweep(200, 1200, 0.5, 0.5) * np.linspace(0, 0.15, int(0.5 * SR)),
    "zap":        lambda: sweep(1800, 200, 0.18, 0.25) * np.linspace(0.4, 0, int(0.18 * SR)),
    "hit_crunch": lambda: np.concatenate([kick(int(0.15 * SR)) * 0.8]) + np.pad(noise(int(0.08 * SR), 4, 4) * np.linspace(0.6, 0, int(0.08 * SR)), (0, int(0.07 * SR))),
    "pop_8bit":   lambda: sweep(300, 1400, 0.09, 0.5) * np.linspace(0.4, 0, int(0.09 * SR)),
    "jingle_up":  lambda: stinger([76, 79, 84], [0.08, 0.08, 0.2]),
    "buzz_down":  lambda: sweep(500, 90, 0.45, 0.5) * np.linspace(0.35, 0, int(0.45 * SR)),
    "coin_get":   lambda: stinger([83, 88], [0.07, 0.25], duty=0.5),
    "alarm_2tone": lambda: np.concatenate([pulse(midi(n), int(0.15 * SR), 0.5) * 0.3 for n in (81, 76, 81, 76)]),
    "blip":       lambda: pulse(midi(84), int(0.025 * SR), 0.5) * 0.15,
    # 변형: make.py SFX_ALT가 편 번호로 돌림(같은 소리 반복 피로 줄이기)
    "blip_soft":  lambda: tri(midi(79), int(0.04 * SR)) * np.linspace(0.35, 0, int(0.04 * SR)),
    "tick":       lambda: noise(int(0.012 * SR), 5, 2) * np.linspace(0.5, 0, int(0.012 * SR)) + pulse(midi(96), int(0.012 * SR), 0.5) * 0.08,
    "pop_low":    lambda: sweep(160, 700, 0.1, 0.5) * np.linspace(0.4, 0, int(0.1 * SR)),
    "whoosh_soft": lambda: noise(int(0.45 * SR), 3, 2) * np.sin(np.linspace(0, np.pi, int(0.45 * SR))) * 0.35,
    "fanfare_short": lambda: stinger([67, 72, 76, 79], [0.06, 0.06, 0.06, 0.3]),
    # 군사 채널용
    "boom": lambda: (lambda n: (np.sin(2 * np.pi * np.cumsum(np.geomspace(90, 30, n)) / SR) * 0.9 + noise(n, 7, 6) * 0.7) * np.exp(-np.linspace(0, 6, n)))(int(0.9 * SR)),
    "launch_roar": lambda: (lambda n: noise(n, 9, 3) * np.concatenate([np.linspace(0, 1, n // 5), np.ones(n - n // 5 - n // 3), np.linspace(1, 0, n // 3)]) * 0.6
                            + sweep(80, 220, n / SR, 0.5) * 0.15)(int(1.6 * SR)),
    "radar_ping": lambda: tri(midi(93), int(0.35 * SR)) * np.exp(-np.linspace(0, 7, int(0.35 * SR))) * 0.5,
    "lock_beep": lambda: np.concatenate([pulse(midi(88), int(0.06 * SR), 0.5) * 0.3, np.zeros(int(0.03 * SR))] * 3 + [pulse(midi(95), int(0.25 * SR), 0.5) * 0.3]),
}

def save(sig, path):
    sig = np.tanh(sig * 1.2)
    sig = sig / max(1e-6, np.abs(sig).max()) * 0.85
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((sig * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    os.makedirs(f"{OUT}/bgm", exist_ok=True); os.makedirs(f"{OUT}/sfx", exist_ok=True)
    for k, f in BGM.items(): save(f(), f"{OUT}/bgm/{k}.wav")
    for k, f in SFX.items(): save(f(), f"{OUT}/sfx/{k}.wav")
    print("done")
