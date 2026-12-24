"""MD106 여객기 3D(화풍 v3, 노을) — 쌍발 여객기 일반형(항공사 표시 없음). 1단위=1m, 앞이 +X.
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_liner.py <big0~4,far,sml> out/px3_md106"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from assets_px_lib import *
def liner():
    r = empty("L", (0, 0, 0)); RD = 2.95; rad = lambda x: RD * min(1, max(.02, (31 - x) / 7.5) ** .5) if x > 23.5 else RD if x > -14 else RD * max(.12, 1 - ((-14 - x) / 17) ** 1.5 * .88); ax = lambda x: 0 if x > -14 else ((-14 - x) / 17) ** 1.4 * 1.9
    xs = [31, 30.6, 29.8, 28.5, 27, 25, 23.5]; n = 28
    def skin(name, xs, c, a0, a1):
        v = [(x, rad(x) * math.cos(R(a0 + (a1 - a0) * j / n)), ax(x) + rad(x) * math.sin(R(a0 + (a1 - a0) * j / n))) for x in xs for j in range(n + 1)]; o = mesh(name, v, [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(len(xs) - 1) for j in range(n)], m(c), r)
        for p in o.data.polygons: p.use_smooth = True
    for i, sec in enumerate((xs, [23.5, 12], [12, 0], [0, -14], [-14, -17, -20, -23, -26, -29, -31])): skin(f"up{i}", sec, "white", -28, 208); skin(f"dn{i}", sec, "steel", 208, 332)
    for s in (-1, 1):
        for i in range(44):
            x = 22 - i * .82
            if abs(x - 12) > .6 and abs(x) > .6: box(f"w{s}{i}", (x, s * RD * .985, .62), (.36, .14, .52), m("burnt"), r, bevel=0)
        for x in (24.2, 12, -13, 0): box(f"dr{s}{x}", (x, s * rad(x) * .99, .1), (1.05, .12, 2.0), m("steel"), r, bevel=0)
        for k in range(3): o = box(f"ck{s}{k}", (27.6 - k * .75, s * (.75 + k * .72), 1.45 - k * .10), (.75, .62, .75), m("burnt"), r, rot=(0, R(35), s * R(52 + k * 12)), bevel=0)
        slab(f"wg{s}", [(9.5, s * 2.2, -1.5), (-3.5, s * 2.2, -1.5), (-5.0, s * 10, -1.0), (-12.5, s * 30, .9), (-10.2, s * 30, .9)], .55, "steel", r); slab(f"fl{s}", [(-1.8, s * 3, -1.14), (-3.4, s * 3, -1.14), (-4.9, s * 10, -.66), (-3.4, s * 10, -.62)], .3, "dark", r); slab(f"ai{s}", [(-9.6, s * 20, .3), (-10.6, s * 20, .3), (-12.4, s * 28, 1.0), (-11.6, s * 28, 1.0)], .3, "dark", r)
        fin(f"wl{s}", [(-10.2, .8), (-12.5, .8), (-13.6, 3.2), (-12.7, 3.2)], s * 30, .25, "navy", r); slab(f"st{s}", [(-23.5, s * .8, 1.9), (-28, s * .8, 1.9), (-31, s * 10, 2.6), (-29, s * 10, 2.6)], .35, "steel", r)
        lathe(f"en{s}", [(9.6, 1.55), (9.9, 1.75), (9.2, 1.95), (6, 2.0), (3.6, 1.55), (3.0, 1.2)], "steel", r, y=s * 9.4, z=-3.3); lathe(f"ei{s}", [(9.95, 1.5), (9.5, 1.45)], "burnt", r, y=s * 9.4, z=-3.3); lathe(f"ec{s}", [(10.4, .05), (9.6, .55)], "white", r, y=s * 9.4, z=-3.3, n=12); lathe(f"er{s}", [(9.95, 1.62), (10.05, 1.7), (9.6, 1.9)], "white", r, y=s * 9.4, z=-3.3, caps=False); lathe(f"en2{s}", [(3.1, 1.1), (1.0, .6)], "copper", r, y=s * 9.4, z=-3.3)
        fin(f"py{s}", [(8, -1.6), (2, -1.6), (0, -.8), (5, -.8)], s * 9.4, .5, "dark", r)
    fin("tail", [(-18.5, 2.6), (-23, 5.2), (-28.6, 12.6), (-31.8, 12.6), (-29.6, 2.4)], 0, .5, "navy", r); fin("tailg", [(-22.6, 5.0), (-23.6, 5.7), (-30.4, 5.7), (-30.2, 5.0)], 0, .56, "copper", r); box("strp", (0, 0, -.55), (48, RD * 2.004, .30), m("navy"), r, bevel=0); return r
def shot(yaw, pit, roll, cam, lens):
    r = liner(); r.rotation_euler = (R(roll), R(pit), R(yaw)); upd(); W3 = lambda *v: r.matrix_world @ Vector(v); return dict(cam=(cam, (0, 0, 1.0), lens), a=dict(nose=W3(31, 0, 0), tail=W3(-31, 0, 3), eng=W3(3, -9.4, -3.3), eng2=W3(3, 9.4, -3.3), wing=W3(-12, -30, 1), wing2=W3(-12, 30, 1)))
sun((1, -.55, .42))
main({**{f"big{i}": (lambda q=q: shot(214, -3, q, (0, -118, -8), 44)) for i, q in enumerate((-9, -6, -3, 0, 3))}, "far": lambda: shot(232, -3, -8, (0, -118, -8), 34), "sml": lambda: shot(62, 0, 0, (0, -200, 150), 40)})
