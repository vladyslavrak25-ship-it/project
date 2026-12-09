"""LIWS 2022, unweighted descriptive associations, not causal effects.
Input: original two Excel files from https://zenodo.org/records/16050391.
Use only with access and processing rights. No individual records emitted.
"""
import argparse
from pathlib import Path
import pandas as pd

p = argparse.ArgumentParser()
p.add_argument("wave1", type=Path)
p.add_argument("wave2", type=Path)
p.add_argument("output", type=Path)
a = p.parse_args()
w1 = pd.read_excel(a.wave1, usecols=["idnmbr", "agea", "region"])
w2 = pd.read_excel(a.wave2)
x = w1.merge(w2, on="idnmbr", validate="one_to_one")
x = x[pd.to_numeric(x.agea, errors="coerce").between(18, 120)].copy()
stay = "Permanently lived in this settlement and did not move anywhere else"
move = {
    "Moved to another settlement and have not returned home yet",
    "You are currently abroad",
    "Moved to another settlement for a certain period of time, but have returned home",
    "Moved abroad for a certain period of time but have returned home",
    "Moved abroad for a certain period of time and have already returned to Ukraine, but to another place (not home)",
}
x = x[x.chngplr.isin(move | {stay})].copy()
x["moved"] = x.chngplr.isin(move)
rows = []
for variable in ["expdi", "exple", "expdmh", "expsfm", "expldh", "expinj"]:
    groups = []
    for group in ["Marked", "Not marked"]:
        g = x[x[variable].eq(group)]
        n, y = len(g), int(g.moved.sum())
        groups.append({"variable": variable, "group": group, "n": n, "moved": y})
    if all(min(g["moved"], g["n"] - g["moved"]) >= 10 for g in groups):
        rows.extend(groups)
a.output.parent.mkdir(parents=True, exist_ok=True)
pd.DataFrame(rows).to_csv(a.output, index=False)
