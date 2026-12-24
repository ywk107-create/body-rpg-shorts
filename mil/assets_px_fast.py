"""3D 부품을 bpy.ops 없이 바로 만드는 빠른 판(부품 수백 개 장면이 수십 배 빨라짐). assets_px_lib를 쓰는 파일 맨 위에서
  from assets_px_lib import *; import assets_px_fast as F; F.use(globals())      → box·cyl·ball·torus·rod가 빠른 판으로 바뀐다(인자 같음)"""
import math, bpy
from mathutils import Vector
import assets_px_lib as LB
def mt(c):
    if isinstance(c, bpy.types.Material): return c
    return LB.m(c) if isinstance(c, str) else LB.mat(c)
def link(name, v, f, c, loc=(0, 0, 0), rot=(0, 0, 0), par=None, smooth=None):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(mt(c)); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if smooth: me.polygons.foreach_set("use_smooth", [len(p) == 4 for p in f] if smooth == "side" else [True] * len(f))
    o.location = loc; o.rotation_euler = rot; o.parent = par; return o
def box(name, loc, size, rgb, parent=None, rot=(0, 0, 0), bevel=0.03):
    x, y, z = (q / 2 for q in size); o = link(name, [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], rgb, loc, rot, parent)
    if bevel: q = o.modifiers.new("b", "BEVEL"); q.width = min(bevel, min(size) * .3); q.segments = 2
    return o
def cyl(name, loc, r, depth, rgb, axis="Z", parent=None, verts=24, r2=None):
    n = verts; r2 = r if r2 is None else r2; v = [(q * math.cos(6.28318 * i / n), q * math.sin(6.28318 * i / n), z) for q, z in ((r, -depth / 2), (r2, depth / 2)) for i in range(n)]
    return link(name, v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], rgb, loc, {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis], parent, "side")
def ball(name, loc, r, c, par=None, scale=(1, 1, 1), rot=(0, 0, 0), seg=20):
    k = max(3, seg // 2); q = lambda j, i: 1 + j * seg + i % seg
    v = [(0, 0, r)] + [(r * math.sin(math.pi * j / k) * math.cos(6.28318 * i / seg), r * math.sin(math.pi * j / k) * math.sin(6.28318 * i / seg), r * math.cos(math.pi * j / k)) for j in range(1, k) for i in range(seg)] + [(0, 0, -r)]
    f = [(0, q(0, i), q(0, i + 1)) for i in range(seg)] + [(q(j, i), q(j + 1, i), q(j + 1, i + 1), q(j, i + 1)) for j in range(k - 2) for i in range(seg)] + [(len(v) - 1, q(k - 2, i + 1), q(k - 2, i)) for i in range(seg)]; o = link(name, v, f, c, loc, rot, par, True); o.scale = scale; return o
def torus(name, loc, r, w, c, par=None, rot=(0, 0, 0), scale=(1, 1, 1)):
    n, k = 28, 8; v = [((r + w * math.cos(6.28318 * j / k)) * math.cos(6.28318 * i / n), (r + w * math.cos(6.28318 * j / k)) * math.sin(6.28318 * i / n), w * math.sin(6.28318 * j / k)) for i in range(n) for j in range(k)]
    o = link(name, v, [(i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)], c, loc, rot, par, True); o.scale = scale; return o
def rod(name, p, q, r, c, par=None, r2=None, verts=10):
    p, q = Vector(p), Vector(q); o = cyl(name, tuple((p + q) / 2), r, (q - p).length, c, "Z", par, verts, r2); o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler(); return o
def use(g):
    for n, f in (("box", box), ("cyl", cyl), ("ball", ball), ("torus", torus), ("rod", rod)): g[n] = f
