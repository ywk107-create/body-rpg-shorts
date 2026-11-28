import os
"""라이브러리 쇼케이스: 진입 8종 + 추가 요소 4종, BGM/효과음 자동 믹스"""
import sys, os, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),"engine")); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),"audio"))
from PIL import Image, ImageDraw
import lib, entry, entries2 as E, extras as X
from lib import text, tw, box, W, H, S
from mix import mix

FPS = 30; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),"out")
def tag(im, n, s):
    d = ImageDraw.Draw(im); lab = "%02d %s" % (n, s)
    box(d, 4, 4, tw(lab) + 12, 15); text(d, 10, 8, lab, lib.GOLD); return im

nose = entry.ROUTES[0]
before = {k: 10 for k in X.STATS}; after = dict(before, STR=12, END=11, IMM=12, VIT=9)
SCENES = [  # (이름, 길이, 프레임함수, bgm, [(상대시각, sfx)])
    ("TUNNEL", 3.5, lambda t: entry.frame(nose, 0, t), "stealth", [(0.7, "whoosh_rise"), (1.1, "zap")]),
    ("CANYON", 3.2, lambda t: E.canyon(t), "battle", [(0.5, "whoosh_rise"), (2.9, "hit_crunch")]),
    ("LAYER DROP", 3.0, lambda t: E.layer_drop(t), "stealth", [(0.1, "whoosh_rise"), (2.4, "hit_crunch")]),
    ("MAG ZOOM", 3.2, lambda t: E.mag_zoom(t), "daily", [(0.8, "zap"), (1.6, "zap"), (2.4, "zap")]),
    ("SCAN", 2.8, lambda t: E.scan(t), "warning", [(0.0, "blip"), (1.6, "alarm_2tone")]),
    ("IMPACT", 2.2, lambda t: E.impact(t), "boss", [(0.7, "hit_crunch"), (0.85, "buzz_down")]),
    ("BODY MAP", 3.3, lambda t: E.body_map(t), "daily", [(2.6, "pop_8bit")]),
    ("EEG RAIL", 3.6, lambda t: E.eeg_rail(t), "heal", []),
    ("SPLIT VS", 2.0, lambda t: X.split(E.mag_zoom(2.6 + t * 0.3), E.mag_zoom(0.9 + t * 0.3), "PROTEIN", "NO PROTEIN", t), "battle", [(0.0, "zap")]),
    ("ITEM CARD", 2.2, lambda t: X.item_card(E.body_map(1.2), t, "MAGNESIUM", [("REC +1 IF DEFICIENT", 1), ("GI UPSET HIGH DOSE", -1)], "8H", "C"), "daily", [(0.3, "coin_get")]),
    ("P1 SHEET", 2.6, lambda t: X.stat_sheet(t, before, after), "levelup", [(0.7, "jingle_up")]),
    ("TO BE CONTINUED", 2.4, lambda t: X.continued(t, 1, 2, "LIGAMENT REPAIR"), "boss", [(0.0, "alarm_2tone")]),
]

def render_scene(i, name, dur, fn):
    path = f"{OUT}/demo_{i:02d}.mp4"; tmp = path + ".tmp.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W*S}x{H*S}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-f", "mp4", tmp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(int(round(dur * FPS))):
        pr.stdin.write(tag(fn(k / FPS), i + 1, name).resize((W * S, H * S), Image.NEAREST).tobytes())
    pr.stdin.close()
    if pr.wait() == 0: os.replace(tmp, path)
    return path

if __name__ == "__main__":
    files, segs, fx, t0 = [], [], [], 0.0
    for i, (name, dur, fn, bgm, sfx) in enumerate(SCENES):
        files.append(render_scene(i, name, dur, fn))
        segs.append((t0, t0 + dur, bgm)); fx += [(t0 + a, s) for a, s in sfx]; t0 += dur
    open(f"{OUT}/demo_list.txt", "w").write("".join(f"file '{f}'\n" for f in files))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/demo_list.txt", "-c", "copy", f"{OUT}/demo_silent.mp4"], check=True)
    mix(segs, fx, t0, f"{OUT}/demo_audio.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/demo_silent.mp4", "-i", f"{OUT}/demo_audio.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", f"{OUT}/bodyrpg_library_demo.mp4"], check=True)
    print("total", t0)
