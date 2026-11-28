"""에피소드 명세서 → 연출 자동 선택 + P1 시트 누적 + 업로드 텍스트 생성"""
import json, sys, os
from library import ENTRIES, TRANSITIONS, CATEGORIES, SFX, EVIDENCE, STATS, ENTRY_REGIONS

HIST = os.path.join(os.path.dirname(__file__), "state_history.json")
SHEET = os.path.join(os.path.dirname(__file__), "state_p1_sheet.json")

def load(p, d):
    return json.load(open(p)) if os.path.exists(p) else d

def pick_entry(spec, history):
    cat = CATEGORIES[spec["category"]]
    recent = [h["entry"] for h in history[-3:]]
    scores = {}
    for k, e in ENTRIES.items():
        s = 0
        s += 3 * len(e["struct"] & set(spec["struct"]))
        s += 2 * len(e["event"] & set(spec["events"]))
        s += (3 if k == cat["prefer"][0] else 2) if k in cat["prefer"] else 0
        need = ENTRY_REGIONS.get(k)
        if spec.get("region") and need is not None: s += 4 if spec["region"] in need else -20  # 부위 안 맞으면 사실상 제외
        s -= 4 if k in recent else 0          # 최근 3편 중복 감점
        s -= 6 if history and history[-1]["entry"] == k else 0  # 직전 편과 동일 금지급
        scores[k] = s
    best = max(scores, key=scores.get)
    return best, scores

def auto_bgm(spec):
    """컷 역할(role) + 사건 태그로 BGM 자동 지정 — 사람이 고르지 않음"""
    ev = set(spec["events"]); out = []
    for cut in spec["cuts"]:
        role = cut.get("role", "conflict")
        if role == "hook":       b = "warning" if spec["category"] in {"illness", "injury", "wound"} else "daily"
        elif role == "entry":    b = "heal" if "sleep" in ev else "stealth"
        elif role == "conflict": b = "boss" if spec.get("series") else ("battle" if ev & {"invade", "damage", "growth"} else "stealth")
        elif role == "recovery": b = "heal"
        elif role == "result":   b = "levelup" if ("growth" in ev or spec["category"] in {"exercise", "supplement", "diet", "sleep"}) else "clear"
        elif role == "cliff":    b = "boss"
        else:                    b = "daily"
        out.append(b)
    return out

def pick_transitions(spec):
    out = []
    for cut in spec["cuts"][1:]:
        need = cut.get("change")
        cand = [k for k, t in TRANSITIONS.items() if need in t["use"]]
        out.append(cand[0] if cand else "dither")
    return out

def apply_sheet(sheet, spec):
    for k, v in spec.get("stat_delta", {}).items():
        sheet[k] = sheet.get(k, 10) + v
    sheet["episodes"] = sheet.get("episodes", 0) + 1
    return sheet

def pinned_comment(spec):
    lines = [f"📌 {spec['title_ko']}"]
    if spec.get("item"):
        it = spec["item"]
        lines.append(f"아이템: {it['name']} | 근거 등급 {it['evidence']} ({EVIDENCE[it['evidence']]})")
    lines.append("실제로는: " + spec["reality_note"])
    lines.append("출처: " + " / ".join(spec["sources"]))
    lines.append("※ 교육용 콘텐츠이며 진단·치료를 대신하지 않습니다.")
    return "\n".join(lines)

def plan(spec, history, sheet):
    entry, scores = pick_entry(spec, history)
    trans = pick_transitions(spec)
    sheet = apply_sheet(dict(sheet), spec)
    series = f" [{spec['series']['part']}/{spec['series']['of']}]" if spec.get("series") else ""
    return dict(
        id=spec["id"], title=spec["title_ko"] + series, cover_color=CATEGORIES[spec["category"]]["color"],
        entry=entry, entry_name=ENTRIES[entry]["name"], entry_ready=ENTRIES[entry]["built"],
        transitions=trans, bgm=auto_bgm(spec), compare=spec.get("compare"), loop=True,
        sfx=[SFX[s] for s in spec.get("sfx", [])], sheet_after=sheet,
        captions={"ko": spec["title_ko"], "en": spec["title_en"]},
        pinned=pinned_comment(spec), top_scores=sorted(scores.items(), key=lambda x: -x[1])[:3],
    )

if __name__ == "__main__":
    if sys.argv[1] == "--catalog":
        for k, e in ENTRIES.items(): print(f"{k:11s} {e['name']:8s} struct={sorted(e['struct'])} event={sorted(e['event'])} {e['sec']}s")
        sys.exit()
    specs = json.load(open(sys.argv[1]))
    history, sheet = [], {s: 10 for s in STATS}
    for spec in specs:
        p = plan(spec, history, sheet)
        history.append({"id": p["id"], "entry": p["entry"]}); sheet = p["sheet_after"]
        print(f"\n■ {p['title']}  (커버 {p['cover_color']})")
        print(f"  진입: {p['entry_name']}{'' if p['entry_ready'] else ' (제작 예정)'}   후보: {p['top_scores']}")
        print(f"  BGM(자동): {' → '.join(p['bgm'])}")
        print(f"  전환: {' → '.join(p['transitions'])}   비교화면: {p['compare'] or '-'}   루프: O")
        print(f"  P1 시트: " + " ".join(f"{k}{sheet[k]}" for k in STATS))
        print("  고정댓글:\n    " + p["pinned"].replace("\n", "\n    "))
    # 미리보기 전용: 상태 파일은 make.py --commit 에서만 기록
