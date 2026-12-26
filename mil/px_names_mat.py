"""MD149 무기 이름 유래의 재질 색표(검은 표범). Blender 쪽과 도트 쪽이 함께 쓴다. 이름: (3D 재질색, 도트 3단)"""
import px_gen_mat as G
NM = dict(pblk=((.055, .055, .10), ((12, 12, 15), (24, 24, 30), (62, 66, 80))), pspt=((.02, .02, .05), ((9, 9, 12), (14, 14, 18), (38, 40, 50))))
def setup():
    L = G.setup()
    for n, (c, r) in NM.items(): L.MATC[n] = c; L.RAMP[n] = r
    return L
