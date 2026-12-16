import json
from pathlib import Path
from app import answer_question

ROOT = Path(__file__).parent
cases = json.loads((ROOT / "eval" / "evaluation_set.json").read_text(encoding="utf-8"))
rows = []
for case in cases:
    actual = answer_question(case["question"])
    status_ok = actual["status"] == case["expected_status"]
    source_ok = (case["expected_source"] is None or case["expected_source"] in actual["sources"])
    passed = status_ok and source_ok
    rows.append({
        "id": case["id"], "question": case["question"],
        "expected": case["expected_status"], "actual": actual["status"],
        "source_check": source_ok, "pass": passed
    })

passed = sum(r["pass"] for r in rows)
total = len(rows)
report = {
    "total_cases": total, "passed": passed, "failed": total-passed,
    "accuracy_percent": round(100*passed/total, 2),
    "scoring": "A case passes when the actual status matches expected_status and, when specified, expected_source is returned.",
    "results": rows
}
(ROOT / "eval" / "evaluation_results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k != "results"}, indent=2))
for r in rows:
    print(f'{r["id"]}: {"PASS" if r["pass"] else "FAIL"} — {r["actual"]} (expected {r["expected"]})')
