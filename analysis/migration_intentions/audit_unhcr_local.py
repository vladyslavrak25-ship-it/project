"""Local-only descriptive audit of UNHCR IDP R4 household data.
Run only in an environment allowed by the data provider. Do not publish outputs
without disclosure and licence review. No network, no record-level output.
"""
import argparse
import csv
import json
import math
from pathlib import Path

FACTORS = ["q21", "q22", "q23", "q27", "q29", "resp_educ_level"]
OUTCOME = "q52a"
REGION = "region_current"
WEIGHT = "weight"

def valid_weight(s):
    try:
        w = float(s)
        return w if math.isfinite(w) and w > 0 else None
    except (ValueError, TypeError):
        return None

def summarize(rows, yes, no, minimum):
    # Denominator: only explicitly mapped yes/no, valid positive weight.
    valid = [(r[OUTCOME], valid_weight(r[WEIGHT])) for r in rows]
    valid = [(v,w) for v,w in valid if (v in yes or v in no) and w is not None]
    ny = sum(v in yes for v,w in valid)
    nn = len(valid) - ny
    # Complementary suppression: both categories must meet threshold.
    if min(ny, nn) < minimum:
        return {"status": "suppressed"}
    return {"status": "descriptive", "n_eligible": len(rows),
            "n_valid": len(valid), "n_yes": ny,
            "weighted_yes_pct": round(100*sum(w for v,w in valid if v in yes)/sum(w for v,w in valid), 3)}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("household_csv", type=Path)
    p.add_argument("--yes", nargs="+", required=True, help="Exact verified codes/labels for plan to move")
    p.add_argument("--no", nargs="+", required=True, help="Exact verified codes/labels for no plan")
    p.add_argument("--region", required=True, help="Exact verified code/label for Kyiv CITY, not oblast")
    p.add_argument("--output", type=Path, required=True, help="Private output directory outside the public repo")
    p.add_argument("--min-cell", type=int, default=10)
    a = p.parse_args()
    if a.min_cell < 10 or set(a.yes) & set(a.no):
        p.error("Disjoint outcome codes and minimum cell >=10 required")
    with a.household_csv.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        required = {OUTCOME, REGION, WEIGHT, *FACTORS}
        missing = required - set(reader.fieldnames or [])
        if missing:
            p.error("Missing columns: " + ", ".join(sorted(missing)))
        rows = [{k: (r[k] or "").strip() for k in required} for r in reader]
    city = [r for r in rows if r[REGION] == a.region]
    if not city:
        p.error("No matching region: verify codebook and whether Kyiv city is separately identified")
    if not any(r[OUTCOME] in set(a.yes+a.no) for r in rows):
        p.error("No matching outcome codes; verify codebook")
    result = {"scope": "IDP households, not all Kyiv residents",
              "outcome": "q52a: plans/decision to move elsewhere within 6 months",
              "all_households": summarize(rows, set(a.yes), set(a.no), a.min_cell),
              "kyiv_idp_households": summarize(city, set(a.yes), set(a.no), a.min_cell),
              "notes": "Exploratory only; no design-based SE, causal claims or automatic publication"}
    a.output.mkdir(parents=True, exist_ok=True)
    (a.output/"unhcr_r4_private_summary.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Private aggregate summary written. Review disclosure and licence before sharing.")

if __name__ == "__main__":
    main()
