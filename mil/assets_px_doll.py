"""캐릭터형 사람(사용자 확정 2026-12-25): 약 2.6등신, 큰 둥근 머리·목 없음·짧은 팔다리·장갑손·점 눈.
assets_px_people.person()이 자동으로 이 몸을 쓴다(예전 자세·옷·장구 인자 그대로, 반환값도 같은 이름). MIL_DOLL=0이면 옛 몸.
- 자세는 사람 치수(키 1.75m)로 적힌 것을 몸에 맞게 줄여 옮긴다: 손 = 어깨 기준, 발 = 엉덩이 기준. 손에 든 물건은 반환값 hl·hr에 붙일 것(절대 좌표로 놓으면 손과 어긋난다)
- w["anchor"]: feet(선 자세, 발이 땅에) / pel(앉기·엎드리기, 엉덩이 자리 고정, 다리는 짧아 뜬다). 안 적으면 엉덩이 높이로 고른다
- w["size"]: 키 배율(기본 1 = 약 1.7m). 좁은 차 안은 .8 안팎
- w["headk"]: 머리 크기(기본 1, 그날의 기록은 .84로 자동)
- w["nape"]: 뒷머리 끝 높이(기본 -.085, 뒷모습이 크게 나오면 -.19로 목덜미까지)
- w["reach"]=1: hl·hr를 M 안의 실제 자리로 보고 손을 뻗는다(놓인 총·낙하산 줄을 잡을 때, 어깨에서 약 .5m까지)
- w["face"]: dot(점 눈, 기본) / none(그날의 기록: 눈 없음). 파일 전체는 assets_px_doll.FACE = "none" """
import math, os, sys
import numpy as np
import assets_px_people as Q
from assets_px_people import V, Matrix, bpy, T3, E, bend, cone, ell, rbox, loc, smin, vn, nets, bx
MEM = ("1950", "jangjin", "jipyeong", "nak", "truce", "wship")   # 그날의 기록 3D 파일: 눈을 그리지 않는다
FACE = os.environ.get("MIL_FACE") or ("none" if any(os.path.basename(sys.argv[0]) == f"assets_px_{q}.py" for q in MEM) else "dot"); U0 = 1.34

_HC = {}                                                                   # 한 번 만든 머리(모양이 같으면 다시 계산하지 않고 옮겨 쓴다)
def doll(name, k, w=None, gear=(), M=None, res=.010, puff=0.0, cut=(), **_):
    w = {**Q.SOLDIER, **(w or {})}; M = M or Matrix.Identity(4); U = U0 * w.get("size", 1); face = w.get("face", FACE); hk = w.get("headk", .84 if face == "none" else 1); o0 = set(bpy.data.objects); res = max(.009, min(res, .014)); pf = 1 + min(puff, .25)
    skin = "skind" if w["hand"] == "skin" else w["hand"]; n3 = lambda v: np.array(tuple(v))
    # 사람 치수 자세 → 캐릭터 관절
    Ph = T3(*k["pel"]) @ E(k["hip"][1], k["hip"][0], k["hip"][2]); Ch = Ph @ T3(0, 0, .13) @ E(k["chest"][1], k["chest"][0], k["chest"][2]); Rh = (Ch @ E(k["head"][1], k["head"][0], k["head"][2])).to_3x3()
    hf = [Ph @ V((0, s * .088, -.015)) for s in (1, -1)]; sf = [Ch @ V((0, s * .185, .335)) for s in (1, -1)]; ft, hn = [V(k["fl"]), V(k["fr"])], [V(k["hl"]), V(k["hr"])]
    low = min(q.z for q in ft); anc = w.get("anchor") or ("feet" if k["pel"][2] - low > .62 else "pel"); pz = V((k["pel"][0] / U, k["pel"][1] / U, 0)); fr = [(ft[i] - hf[i]) * .36 for i in (0, 1)]
    hy = [Ph.to_3x3() @ V((0, s * .088, -.02)) for s in (1, -1)]; pz.z = (.078 + (low - .09) / U - min((hy[i] + fr[i]).z for i in (0, 1))) if anc == "feet" else max(.135, (k["pel"][2] - .10) / U + .125)
    Mp = Matrix.Translation(pz) @ Ph.to_3x3().to_4x4(); Mb = Mp @ T3(0, 0, .06) @ (Ph.to_3x3().inverted() @ Ch.to_3x3()).to_4x4(); hip = [pz + q for q in hy]; ank = [hip[i] + fr[i] for i in (0, 1)]
    sho = [Mb @ V((0, s * .135, .195)) for s in (1, -1)]; ha = []
    for i in (0, 1): r = (hn[i] / U - sho[i]) if w.get("reach") else (hn[i] - sf[i]) * .70; r *= min(1, .375 / max(r.length, 1e-6)); ha.append(sho[i] + r)
    kne = [bend(hip[i], ank[i], .160, .160, k["kl" if i == 0 else "kr"])[0] for i in (0, 1)]; elb = [bend(sho[i], ha[i], .190, .190, k["el" if i == 0 else "er"])[0] for i in (0, 1)]
    up = (Mb.to_3x3() @ V((0, 0, 1))); hc_ = Mb @ V((.004, 0, .268)) + (Rh @ V((.012, 0, 1))) * .150 * hk + up * (.098 * hk + .012 * (hk < 1)); hc_.z = max(hc_.z, .235 * hk); Mh = Matrix.Translation(hc_) @ Rh.to_4x4() @ Matrix.Scale(hk, 4)
    b = lambda *v: np.array(Mb @ V(v)); pp = lambda *v: np.array(Mp @ V(v)); L = lambda p: loc(p, Mb)
    def bb(ps, r): a = np.array([tuple(q) for q in ps]); return a.min(0) - r, a.max(0) + r
    # 다리·신발
    if "legs" not in cut:
        def legs(p):
            d = cone(p, pp(0, .05, .02), pp(0, -.05, .02), .136 * pf, .136 * pf)
            for i in (0, 1): d = smin(d, smin(cone(p, n3(hip[i]), n3(kne[i]), .106, .096), cone(p, n3(kne[i]), n3(ank[i] + (kne[i] - ank[i]) * .30), .096, .092), .02), .045)
            return d - .004 * vn(p / .055)
        nets(name + "_leg", legs, *bb([*hip, *kne, *ank], .2), w["bot"], res)
        if w.get("cargo", True) and w["bot"] in ("uni", "uni2"):
            for i, s in enumerate((1, -1)): c = hip[i].lerp(kne[i], .75) + Mp.to_3x3() @ V((0, s * .088, 0)); nets(f"{name}_cg{s}", lambda p, c=c: rbox(p, Matrix.Translation(c) @ Mp.to_3x3().to_4x4(), (.045, .024, .046), .014), *bb([c], .08), w["bot"], .009)
    for i in (0, 1):
        if f"boot{i}" in cut: continue
        tp, tn = k["tl" if i == 0 else "tr"]; F = Matrix.Translation(ank[i]) @ E(0, 0, (1, -1)[i] * tn) @ E(0, tp * .8, 0)
        nets(f"{name}_bt{i}", lambda p, F=F, i=i: np.maximum(smin(ell(p, F @ T3(.045, 0, -.005), (.125, .084, .070)), cone(p, np.array(F @ V((-.012, 0, 0))), n3(ank[i] + (kne[i] - ank[i]) * .34), .078, .094), .03), -.058 - loc(p, F)[..., 2]), *bb([F @ V((.05, 0, 0)), ank[i], kne[i]], .17), w["boot"], .009)
        nets(f"{name}_sl{i}", lambda p, F=F: np.maximum(ell(p, F @ T3(.045, 0, -.055), (.137, .092, .06)), np.abs(loc(p, F)[..., 2] + .062) - .014), *bb([F @ V((.05, 0, -.05))], .18), w.get("sole", "gun"), .009)
        nets(f"{name}_lc{i}", lambda p, F=F: np.maximum(ell(p, F @ T3(.045, 0, -.005), (.131, .090, .076)), np.maximum(np.abs(loc(p, F)[..., 1]) - .034, np.maximum(.045 - loc(p, F)[..., 0], np.maximum(np.abs(np.abs(loc(p, F)[..., 0] - .072) - .013) - .005, -loc(p, F)[..., 2])))), *bb([F @ V((.08, 0, .04))], .08), "khaki", .006)
    # 몸통·팔·손
    body = lambda p, g=0.: smin(cone(p, b(0, .045, .01), b(0, -.045, .01), .150 * pf + g, .150 * pf + g), cone(p, b(0, .06, .175), b(0, -.06, .175), .122 * pf + g, .122 * pf + g), .08); on = lambda p, g, c: np.maximum(body(p, g), c)
    if "top" not in cut:
        def top(p):
            d = np.maximum(body(p) - .007 * vn(L(p) / np.array([.07, .07, .045])), -.092 - L(p)[..., 2])
            for i in (0, 1): d = smin(d, smin(cone(p, n3(sho[i]), n3(elb[i]), .080 * pf, .074 * pf), cone(p, n3(elb[i]), n3(ha[i].lerp(elb[i], .24)), .074 * pf, .071 * pf), .02) - .005 * vn(p / .04), .035)
            return d
        nets(name + "_top", top, *bb([*sho, *ha, *elb, Mb @ V((0, 0, -.08))], .2), w["top"], res)
        for i in (0, 1): d = (ha[i] - elb[i]).normalized(); c = ha[i].lerp(elb[i], .24); nets(f"{name}_cf{i}", lambda p, c=c, d=d: np.maximum(np.linalg.norm((p - n3(c)) - ((p - n3(c)) @ n3(d))[..., None] * n3(d), axis=-1) - .080 * pf, np.abs((p - n3(c)) @ n3(d)) - .014), *bb([c], .11), w["top"], .008)
        nets(name + "_col", lambda p: np.maximum(np.abs(np.hypot(L(p)[..., 0], L(p)[..., 1]) - .115) - .022, np.abs(L(p)[..., 2] - .288) - .028) - .008, *bb([Mb @ V((0, 0, .285))], .18), w.get("scarf", "cream") if "scarf" in gear else w["top"], .009)
        if not {"vest", "harness"} & set(gear):
            nets(name + "_plk", lambda p: on(p, .009, np.maximum(np.maximum(np.abs(L(p)[..., 1]) - .010, .02 - L(p)[..., 0]), -.085 - L(p)[..., 2])), *bb([Mb @ V((0, 0, .08))], .24), w["top"], .009)
            for s in (1, -1): nets(f"{name}_pk{s}", lambda p, s=s: on(p, .012, np.maximum(np.maximum(np.abs(L(p)[..., 1] - s * .070) - .035, np.abs(L(p)[..., 2] - .148) - .036), .02 - L(p)[..., 0])), *bb([Mb @ V((.1, s * .07, .148))], .12), w["top"], .008)
    for i in (0, 1):
        if f"hand{i}" in cut: continue
        s = (1, -1)[i]; d = (ha[i] - elb[i]).normalized(); th = Mb.to_3x3() @ V((.5, -s * .8, .5)); th = (th - d * th.dot(d)); th = th.normalized() if th.length > 1e-4 else V((0, 0, 1)); c = ha[i] + d * .012
        nets(f"{name}_hd{i}", lambda p, c=c, d=d, th=th: smin(cone(p, n3(c - d * .02), n3(c + d * .028), .058, .054), cone(p, n3(c + th * .03), n3(c + th * .064 + d * .022), .024, .022), .012), *bb([c], .14), skin, .007)
    # 장구
    Bt = bb([Mb @ V((0, 0, .05)), Mb @ V((0, 0, .2))], .24); g_ = set(gear)
    if "vest" in g_:
        nets(name + "_vst", lambda p: on(p, .022, np.maximum(np.abs(L(p)[..., 2] - .125) - .110, np.abs(L(p)[..., 1]) - .128) - .003 * (np.sin(L(p)[..., 2] / .008) > .3)), *Bt, "web", .009)
        for j, y in enumerate((-.08, 0, .08)): nets(f"{name}_mg{j}", lambda p, y=y: rbox(p, Mb @ T3(.158, y, .070), (.026, .033, .050), .012), *bb([Mb @ V((.158, y, .07))], .1), "uni2", .008)
    if "belt" in g_:
        nets(name + "_blt", lambda p: on(p, .016, np.abs(L(p)[..., 2] + .035) - .022), *Bt, "web", .009); bx(name + "_bkl", Mb @ T3(.166 * pf, 0, -.035), (.008, .024, .019), "steel")
        for s in (1, -1): nets(f"{name}_pc{s}", lambda p, s=s: rbox(p, Mb @ T3(.115, s * .120, -.045) @ E(0, 0, s * 46), (.028, .036, .040), .012), *bb([Mb @ V((.115, s * .12, -.045))], .1), "web", .008)
    if "harness" in g_:
        for s in (1, -1): nets(f"{name}_hs{s}", lambda p, s=s: on(p, .017, np.maximum(np.abs(L(p)[..., 1] - s * .085) - .017, -.08 - L(p)[..., 2])), *Bt, "khaki", .009)
        for z in (.11, -.04): nets(f"{name}_hc{z}", lambda p, z=z: on(p, .019, np.abs(L(p)[..., 2] - z) - .017), *Bt, "khaki", .009)
        bx(name + "_hb", Mb @ T3(.148, 0, .11), (.010, .024, .020), "steel")
    if "reserve" in g_: nets(name + "_rsv", lambda p: rbox(p, Mb @ T3(.185, 0, .015), (.050, .110, .058), .028), *bb([Mb @ V((.185, 0, .015))], .15), "web", .009); bx(name + "_rh", Mb @ T3(.240, -.04, .015), (.006, .034, .010), "red")
    if "chute" in g_: nets(name + "_cht", lambda p: rbox(p, Mb @ T3(-.215, 0, .11), (.070, .135, .160), .045) - .006 * vn(L(p) / .05), *bb([Mb @ V((-.215, 0, .11))], .25), "web", .010)
    if g_ & {"pack", "daypack"}:
        big_ = "pack" in g_; c = w.get("pack", "uni2" if big_ else "blue"); h = (.095, .150, .175) if big_ else (.080, .130, .150); x = -.14 - h[0]
        nets(name + "_pck", lambda p: smin(rbox(p, Mb @ T3(x, 0, .12), h, .06), rbox(p, Mb @ T3(x - h[0], 0, .05), (.04, h[1] * .7, h[2] * .46), .035), .012) - .006 * vn(L(p) / .06), *bb([Mb @ V((x, 0, .12))], .27), c, .010)
        if big_: nets(name + "_rol", lambda p: cone(p, b(x, .16, .335), b(x, -.16, .335), .058, .058), *bb([Mb @ V((x, .16, .33)), Mb @ V((x, -.16, .33))], .1), w.get("roll", "khaki"), .010)
        for s in (1, -1): nets(f"{name}_str{s}", lambda p, s=s: np.maximum(np.maximum(body(p, .018), -body(p, -.01)), np.maximum(np.abs(L(p)[..., 1] - s * .100) - .017, .01 - L(p)[..., 2])), *Bt, "web" if big_ else w.get("strap", "gun"), .009)
    # 머리: 둥근 얼굴 + 점 눈(빛점)
    Mhw, hcw, oh, ky = Mh, hc_, set(bpy.data.objects), (w["hat"], w["hatc"], w["top"], face, hk, "goggle" in g_, w.get("hair", "hair"), w.get("nape")); Mh, hc_ = Matrix.Scale(hk, 4), V((0, 0, 0))
    if "head" not in cut and ky in _HC:
        for sfx, vs, fs, sm, c in _HC[ky]: o = Q.mesh(name + sfx, vs, fs, c); o.data.polygons.foreach_set("use_smooth", sm)
    elif "head" not in cut:
        hd = lambda p, g=0.: smin(ell(p, Mh @ T3(0, 0, .02), (.232 + g, .238 + g, .215 + g)), ell(p, Mh @ T3(.012, 0, -.065), (.208 + g, .214 + g, .155 + g)), .06); q = lambda p: loc(p, Mh); B = bb([hc_], .38); hat = w["hat"]; hc = w["hatc"]
        spot = lambda y, z, ry, rz, g: (lambda p: np.maximum(hd(p, g), np.sqrt(((q(p)[..., 1] - y) / ry) ** 2 + ((q(p)[..., 2] - z) / rz) ** 2) * .02 - .02 + 9 * (q(p)[..., 0] < 0)))
        nets(name + "_face", hd, *B, "skind", .009)
        for s in (1, -1): nets(f"{name}_ear{s}", lambda p, s=s: ell(p, Mh @ T3(-.01, s * .235, -.03), (.036, .024, .046)), *bb([Mh @ V((-.01, s * .235, -.03))], .06), "skind", .007)
        if face != "none" and "goggle" not in g_:
            for s in (1, -1):
                nets(f"{name}_eye{s}", spot(s * .084, -.055, .023, .035, .006), *bb([Mh @ V((.21, s * .084, -.055))], .07), "eye", .005); nets(f"{name}_gl{s}", spot(s * .084 - .007, -.041, .0085, .010, .010), *bb([Mh @ V((.21, s * .084, -.04))], .04), "cream", .004)
        hr = w.get("hair", "hair")
        if hat in ("helm", "jump"): nets(name + "_hair", lambda p: np.maximum(np.maximum(hd(p, .013) - .005 * vn(q(p) / np.array([.04, .025, .04])), -.090 - q(p)[..., 2]), q(p)[..., 0] + .035), *B, hr, .008)
        if hat not in ("helm", "jump"): nets(name + "_hair", lambda p: np.maximum(hd(p, .014) - .005 * vn(q(p) / np.array([.04, .025, .04])), np.where(q(p)[..., 0] > .05, .068 + .012 * np.sin(q(p)[..., 1] / .022) * (hat == "hair") - q(p)[..., 2], -.085 + (w.get("nape", -.085) + .085) * np.clip((-.02 - q(p)[..., 0]) / .12, 0, 1) - q(p)[..., 2])), *B, hr, .008)
        if hat == "bun": nets(name + "_bun", lambda p: smin(ell(p, Mh @ T3(-.265, 0, .05), (.070, .072, .070)), cone(p, np.array(Mh @ V((-.27, 0, .02))), np.array(Mh @ V((-.30, 0, -.16))), .050, .024), .03), *bb([Mh @ V((-.27, 0, -.02))], .2), hr, .009)
        if hat in ("helm", "jump"):
            edge = lambda p: np.where(q(p)[..., 0] > .09, .035, np.where(q(p)[..., 0] > -.06, -.035 + (q(p)[..., 0] + .06) * .46, -.075)) - q(p)[..., 2]; sh_ = lambda p, g: ell(p, Mh @ T3(-.006, 0, .02), (.268 + g, .272 + g, .262 + g))
            nets(name + "_helm", lambda p: np.maximum(sh_(p, 0.) - .004 * vn(q(p) / .035), edge(p)), *B, hc, .009); nets(name + "_rim", lambda p: np.maximum(sh_(p, .012), np.abs(edge(p) + .008) - .013), *B, "web", .008)
            if hat == "helm": bx(name + "_mt", Mh @ T3(.252, 0, .135) @ E(0, -32), (.012, .034, .026), "gun"); nets(name + "_bnd", lambda p: np.maximum(sh_(p, .007), np.abs(edge(p) + .052) - .010), *B, "web", .008)
            for s in (1, -1): nets(f"{name}_cst{s}", lambda p, s=s: np.maximum(hd(p, .010), np.maximum(np.abs(q(p)[..., 0] - .035 - .25 * (-.03 - q(p)[..., 2])) - .012, np.maximum(q(p)[..., 2], .06 - s * q(p)[..., 1]))), *B, "web", .008)
        if hat in ("cap", "bun"): nets(name + "_cap", lambda p: np.maximum(hd(p, .020), .058 - q(p)[..., 2]), *B, hc, .009); nets(name + "_bil", lambda p: np.maximum(np.maximum(np.hypot((q(p)[..., 0] - .19) / 1.05, q(p)[..., 1]) - .175, .17 - q(p)[..., 0]), np.abs(q(p)[..., 2] - .070 + 1.0 * q(p)[..., 1] ** 2 + .16 * (q(p)[..., 0] - .2)) - .012), *bb([Mh @ V((.25, 0, .07))], .24), hc, .008)
        if hat == "bucket": nets(name + "_buk", lambda p: np.minimum(np.maximum(hd(p, .036), .06 - q(p)[..., 2]), np.maximum(np.abs(np.hypot(q(p)[..., 0], q(p)[..., 1]) - .305) - .062, np.abs(q(p)[..., 2] - .062 + .55 * (np.hypot(q(p)[..., 0], q(p)[..., 1]) - .26)) - .012)), *bb([hc_], .42), hc, .009); nets(name + "_bkb", lambda p: np.maximum(hd(p, .042), np.abs(q(p)[..., 2] - .092) - .013), *B, w["top"], .009)
        if hat == "beanie": nets(name + "_bean", lambda p: np.minimum(np.maximum(hd(p, .030) - .005 * (np.sin(np.arctan2(q(p)[..., 1], q(p)[..., 0]) * 30) > 0), .055 - q(p)[..., 2]), np.maximum(hd(p, .044), np.abs(q(p)[..., 2] - .062) - .026)), *B, hc, .008); nets(name + "_pom", lambda p: ell(p, Mh @ T3(0, 0, .285), (.055, .055, .050)) - .010 * vn(p / .018), *B, "cream", .009)
        if "goggle" in g_:
            nets(name + "_gog", lambda p: np.maximum(hd(p, .034), np.maximum(np.maximum(np.abs(q(p)[..., 2] + .045) - .062, np.abs(q(p)[..., 1]) - .165), .03 - q(p)[..., 0])), *B, "gun", .008); nets(name + "_len", lambda p: np.maximum(hd(p, .040), np.maximum(np.maximum(np.abs(q(p)[..., 2] + .045) - .044, np.abs(q(p)[..., 1]) - .145), .03 - q(p)[..., 0])), *B, "lens", .008); nets(name + "_gst", lambda p: np.maximum(hd(p, .026), np.maximum(np.abs(q(p)[..., 2] + .04) - .018, q(p)[..., 0] - .04)), *B, "web", .009)
    S_ = M @ Matrix.Scale(U, 4); new = [o for o in bpy.data.objects if o not in o0]; hs_ = [o for o in new if o not in oh]; bpy.context.view_layer.update()
    if "head" not in cut and ky not in _HC: _HC[ky] = [(o.name.split(".")[0][len(name):], [tuple(o.matrix_world @ v.co) for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons], [p.use_smooth for p in o.data.polygons], next((c for c in Q.S.M if o.data.materials[0] == Q.m(c)), "gun")) for o in hs_]
    Mh, hc_ = Mhw, hcw; HM = Matrix.Translation(hcw) @ Rh.to_4x4()
    for o in new: o.matrix_world = S_ @ (HM @ o.matrix_world if o in hs_ else o.matrix_world)
    W = lambda v: S_ @ V(v); fr3 = lambda A: Matrix.Translation(S_ @ A.translation) @ (S_.to_3x3().normalized() @ A.to_3x3()).to_4x4(); grip = [ha[i] + (ha[i] - elb[i]).normalized() * .035 for i in (0, 1)]
    return dict(obj=new, hl=W(grip[0]), hr=W(grip[1]), head=W(hc_), top=W(Mh @ V((0, 0, .25))), chest=W(Mb @ V((0, 0, .12))), shoL=W(sho[0]), shoR=W(sho[1]), pel=W(pz), kneL=W(kne[0]), kneR=W(kne[1]), hipL=W(hip[0]), hipR=W(hip[1]), Mc=fr3(Mb), Mh=fr3(Mh), elbL=W(elb[0]), elbR=W(elb[1]), ankL=W(ank[0]), ankR=W(ank[1]), U=U)

def arm(q, how="aim", name="rf", up=.03, tilt=0.0, k=1.0):
    """q(person 반환값)의 손·등에 소총을 붙인다. aim=오른손→왼손 방향으로 겨눔·앞에 들기 / up=오른손에 쥐고 총구를 위로 / back=등에 멤(배낭이 없을 때)"""
    if how == "aim": A_ = (q["hl"] - q["hr"]).to_track_quat("X", "Z").to_matrix().to_4x4(); A_.translation = q["hr"] + V((0, 0, up))
    elif how == "up": A_ = q["Mc"].to_3x3().to_4x4() @ E(0, -90 + tilt, 0); A_.translation = q["hr"]
    else: A_ = q["Mc"] @ T3(-.24, 0, .10) @ E(38, 0, 0) @ E(0, -90, 0)
    return Q.rifle(A_ @ Matrix.Scale(k, 4), name)

def reach(k, M=None, hl=None, hr=None, size=1):
    """손이 세계 좌표 hl·hr에 오도록 자세 k의 손 자리를 거꾸로 구한다(어깨에서 약 .54*size m까지 닿음). person(이름, reach(pose(...), M, hl=점), …, M=M)"""
    k = dict(k); q = Q_J(k, M or Matrix.Identity(4), U0 * size)
    for i, (n, t) in enumerate((("hl", hl), ("hr", hr))):
        if t is None: continue
        r = q[2] @ V(t) - q[0][i]; r = r * max(0, (r.length - .035) / max(r.length, 1e-6)); k[n] = tuple(q[1][i] + r / .70)
    return k
def Q_J(k, M, U):
    """몸의 어깨(캐릭터 좌표)·사람 치수 어깨·세계→캐릭터 행렬. doll()의 관절 계산과 같다"""
    Ph = T3(*k["pel"]) @ E(k["hip"][1], k["hip"][0], k["hip"][2]); Ch = Ph @ T3(0, 0, .13) @ E(k["chest"][1], k["chest"][0], k["chest"][2]); hf = [Ph @ V((0, s * .088, -.015)) for s in (1, -1)]; sf = [Ch @ V((0, s * .185, .335)) for s in (1, -1)]; ft = [V(k["fl"]), V(k["fr"])]; low = min(q.z for q in ft); pz = V((k["pel"][0] / U, k["pel"][1] / U, 0)); hy = [Ph.to_3x3() @ V((0, s * .088, -.02)) for s in (1, -1)]
    pz.z = (.078 + (low - .09) / U - min((hy[i] + (ft[i] - hf[i]) * .36).z for i in (0, 1))) if k["pel"][2] - low > .62 else max(.135, (k["pel"][2] - .10) / U + .125)
    Mb = Matrix.Translation(pz) @ Ph.to_3x3().to_4x4() @ T3(0, 0, .06) @ (Ph.to_3x3().inverted() @ Ch.to_3x3()).to_4x4(); return [Mb @ V((0, s * .135, .195)) for s in (1, -1)], sf, (M @ Matrix.Scale(U, 4)).inverted()

def s_test():
    """자세 확인용: 걷기·총 들기·손 흔들기 / 앉기·엎드려쏴·뒷모습"""
    from assets_px_people import S, person, walk, pose, rifle
    S.terrain(); Y = lambda x, y, r: T3(x, y, 0) @ E(0, 0, r)
    person("a", walk(.02, load=.3), dict(hat="cap", hatc="uni2"), ("pack", "belt"), Y(0, 1.05, -34)); g2 = pose(hl=(.42, .06, 1.24), hr=(.22, -.16, 1.08), el=(-.2, 1, -.6), er=(-.4, -1, -.4), head=(6, 0, 4)); q = person("b", g2, dict(hat="helm", hatc="helm"), ("vest", "belt"), Y(0, 0, -12)); d = (q["hl"] - q["hr"]); m_ = d.to_track_quat("X", "Z").to_matrix().to_4x4(); m_.translation = q["hr"] + V((.05, 0, .02)); rifle(m_, "brf")
    person("c", pose(hl=(.12, .30, .95), hr=(.12, -.46, 1.72), er=(0, -1, -.6), head=(-4, 5, 0), fl=(.10, .11, .09), fr=(-.08, -.11, .09)), dict(top="red", bot="denim", boot="khaki", hat="bucket", hatc="cream", cargo=False), ("daypack",), Y(0, -1.05, 22))
    bx("seat", T3(3.0, .95, .22), (.24, .30, .22), "wood", .02); person("d", pose(pel=(0, 0, .54), hip=(6, 0, 0), chest=(10, 0, 0), head=(14, 0, 0), fl=(.46, .12, .09), fr=(.44, -.12, .09), hl=(.36, .08, .95), hr=(.36, -.08, .95), gl=(1, 0, .2), gr=(1, 0, .2)), dict(hat="hair", top="khaki"), (), Y(3.0, .95, -20))
    P_ = pose(pel=(0, 0, .17), hip=(80, 0, 0), chest=(-14, 0, 0), head=(-62, 0, 0), fl=(-.84, .22, .10), fr=(-.84, -.24, .10), kl=(0, 1, 0), kr=(0, -1, 0), tl=(70, 20), tr=(70, 20), hl=(.92, .06, .30), hr=(.66, -.10, .26), el=(0, .6, -1), er=(0, -.8, -1)); r = person("e", P_, dict(hat="helm", hatc="helm"), ("belt",), Y(2.7, -.15, -62)); d = r["hl"] - r["hr"]; m_ = d.to_track_quat("X", "Z").to_matrix().to_4x4(); m_.translation = r["hr"] + V((0, 0, .03)); rifle(m_, "erf")
    person("f", walk(.55), dict(top="teal", bot="gun", hat="bun", hatc="mustard", boot="khaki", cargo=False), ("daypack", "scarf"), Y(2.9, -1.05, 150))
    return dict(cam=((11.5, 0, 2.6), (1.3, 0, .72), 74), a=dict(hz=V((-90000, 0, 2.6))))
if __name__ == "__main__": Q.main(dict(test=s_test))
