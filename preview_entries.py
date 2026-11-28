import os
import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),"engine"))
from PIL import Image
import entries2 as E
names = list(E.ENTRY_FUNCS)
cols = 4
sh = Image.new("RGB", (cols*190+10, len(names)*330+10), (20,18,28))
for r, n in enumerate(names):
    f, dur = E.ENTRY_FUNCS[n]
    for c in range(cols):
        t = dur * (c + 0.5) / cols
        sh.paste(f(t), (10 + c*190, 10 + r*330))
sh.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),"out","entries_preview.png")); print("ok")
