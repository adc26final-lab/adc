#!/usr/bin/env python3
"""jy.html(자주 틀리는 문장 카드)의 데이터 jy_cards.json에 새 틀린 문장을 더한다.

사용: python3 tools/jy_add.py 새행.json [--date 2026-12-06]
새행.json = 행 목록. 행마다
  {"case":"6-2 Caldarini","round":"영 2회","time":"0:35.1","said":"내가 한 말",
   "en":"쉬운 영어 (★ 문장이면 앞에 ★)","ko":"한글 번역","why":"이유","type":"문법"}
- 음성인식 오류로 보이는 행(type 받아쓰기 · why에 '인식 오류')은 넣지 않는다.
- 쉬운 영어가 같은 카드가 이미 있으면 새 카드를 만들지 않고 '내가 했던 말'만 더한다.
- 카드 id는 쉬운 영어로 만든 해시라서, 앱의 복습 기록이 그대로 이어진다.
"""
import hashlib, json, re, sys, datetime, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "jy_cards.json")

def norm(en):
    t = en.replace("★", " ").lower()
    t = re.sub(r"[^a-z0-9' ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()

def cid(en):
    return "h" + hashlib.md5(norm(en).encode()).hexdigest()[:10]

def load():
    if os.path.exists(PATH):
        return json.load(open(PATH, encoding="utf-8"))
    return {"updated": "", "cards": []}

def merge(data, rows, date):
    by = {c["id"]: c for c in data["cards"]}
    added = merged = skipped = 0
    for r in rows:
        why, ty = r.get("why", ""), r.get("type", "")
        if ty == "받아쓰기" or "인식 오류" in why:
            skipped += 1
            continue
        en, ko = r["en"].strip(), r["ko"].strip()
        k = cid(en)
        w = {"said": r["said"], "why": why, "type": ty, "round": r.get("round", ""),
             "case": r["case"], "time": r.get("time", ""), "date": r.get("date", date)}
        if k in by:
            c = by[k]
            if not any(x["said"] == w["said"] and x["case"] == w["case"] for x in c["wrong"]):
                c["wrong"].insert(0, w)
                merged += 1
            if r["case"] not in c["cases"]:
                c["cases"].insert(0, r["case"])
            c["star"] = c["star"] or "★" in en
            c["seen"] = date
        else:
            c = {"id": k, "en": en, "ko": ko, "star": "★" in en, "cases": [r["case"]],
                 "wrong": [w], "added": date, "seen": date}
            data["cards"].insert(0, c)
            by[k] = c
            added += 1
    data["updated"] = date
    return added, merged, skipped

if __name__ == "__main__":
    args = sys.argv[1:]
    date = datetime.date.today().isoformat()
    if "--date" in args:
        i = args.index("--date"); date = args[i + 1]; del args[i:i + 2]
    rows = json.load(open(args[0], encoding="utf-8"))
    data = load()
    a, m, s = merge(data, rows, date)
    json.dump(data, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"새 카드 {a}장 · 기존 카드에 내가 한 말 {m}개 추가 · 인식 오류로 뺀 행 {s}개 · 전체 {len(data['cards'])}장")
