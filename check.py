"""자동 검수기 — 렌더 전에 실행 (make.py가 자동 호출). 오류가 있으면 렌더 중단.
python check.py specs.json [ID...]"""
import sys, os, json
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ROOT, f"{ROOT}/engine"]
import hudx, scenes

DUR_MIN, DUR_MAX = 20.0, 30.0
# 제목 키워드 → 있어야 할 부위 (스쿼트인데 팔이 나오는 류의 실수 방지)
REGION_HINTS = {"스쿼트": "leg", "런지": "leg", "레그": "leg", "허벅지": "leg", "squat": "leg",
                "이두": "arm", "컬": "arm", "팔굽혀": "arm", "발목": "ankle", "ankle": "ankle",
                "감기": "nose", "콧": "nose", "수면": "brain", "잠": "brain", "sleep": "brain"}
from library import ENTRY_REGIONS
DANGER = {"illness", "injury", "wound"}

def beat_len(b, entry_dur):
    base = entry_dur if b["scene"] == "entry" else scenes.SCENES[b["scene"]][1]
    return max(base, hudx.read_time(b.get("say", "")) + 0.4)

def check(spec, entry_choice=None, entry_dur=3.5, last_hook=None):
    E, Wn = [], []
    reg = spec.get("region")
    if not reg: E.append("region 없음")
    title = spec["title_ko"] + " " + spec["title_en"].lower()
    for k, r in REGION_HINTS.items():
        if k in title and reg != r: E.append(f"부위 불일치: 제목에 '{k}' → region은 '{r}'이어야 함 (현재 {reg})")
    total = 0.0; prev_hp = 100; drops = 0
    for i, b in enumerate(spec["beats"]):
        sc = b["scene"]
        if sc != "entry" and sc not in scenes.SCENES: E.append(f"비트{i+1}: 없는 장면 '{sc}'"); continue
        if sc != "entry":
            need = scenes.SCENES[sc][3]
            if need and reg not in need: E.append(f"비트{i+1} '{sc}'은 {sorted(need)} 부위용인데 region={reg}")
        elif entry_choice:
            need = ENTRY_REGIONS.get(entry_choice)
            if need and reg not in need: E.append(f"진입연출 '{entry_choice}'은 {sorted(need)} 부위용인데 region={reg}")
        say = b.get("say", "")
        if not say and sc not in ("sheet", "cliff"): Wn.append(f"비트{i+1}: 설명 자막 없음 (무엇이 왜 일어나는지 설명 필요)")
        if len(hudx.wrap(say)) > hudx.MAX_LINES: E.append(f"비트{i+1}: 자막이 3줄 초과 → 줄이기 ({len(say)}자)")
        hp = b.get("hp", prev_hp)
        if hp < prev_hp - 9:
            drops += 1
            if not b.get("status"): Wn.append(f"비트{i+1}: HP가 {prev_hp}→{hp}로 깎이는데 상태이상(status) 표시 없음")
        prev_hp = hp
        total += beat_len(b, entry_dur) + (0.45 if i and sc != "entry" else 0)  # 전환 시간 포함
    if spec["category"] in DANGER and drops == 0: Wn.append("부상/질병 편인데 HP가 깎이는 장면이 없음")
    if spec["category"] == "sleep" and not any("FATIGUE" in b.get("status", []) for b in spec["beats"]): Wn.append("수면 편인데 FATIGUE 상태 표시 없음")
    if not (DUR_MIN <= total <= DUR_MAX): E.append(f"길이 {total:.1f}초 → {DUR_MIN:.0f}~{DUR_MAX:.0f}초 범위 밖 (비트/자막 조정)")
    if not spec.get("sources"): E.append("출처 없음")
    if not spec.get("reality_note"): E.append("실제 설명(reality_note) 없음")
    if spec.get("item") and spec["item"].get("evidence") not in ("S", "A", "B", "C"): E.append("아이템 근거등급 누락")
    if last_hook and spec["beats"][0]["scene"] == last_hook: Wn.append("직전 편과 같은 도입 장면 — 도입 다양화 권장")
    return E, Wn, total

if __name__ == "__main__":
    import selector
    specs = json.load(open(sys.argv[1])); ids = set(sys.argv[2:])
    for s in specs:
        if ids and s["id"] not in ids: continue
        ent, _ = selector.pick_entry(s, [])
        e, w, t = check(s, ent)
        print(f"[{s['id']}] {t:.1f}s 진입={ent}  오류 {len(e)} / 경고 {len(w)}")
        for x in e: print("  ✗", x)
        for x in w: print("  △", x)
