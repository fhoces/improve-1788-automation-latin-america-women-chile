"""Diagnostics after the frozen result (log/frozen.txt D1 to D7). Never candidates for the level."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
from run_all import run, parse
inp = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else "out"
D = dict(D1=["share_weight=None"], D2=["fit_weight=None"], D3=["glm_link='probit'"], D4=["link_rule='pairs'"], D5=["use_em=False"],
         D8=["isco_digits=4"])  # D8 added at the second check: the row counts of Tables 5 and A2 imply a 4-digit link for Chile
lines = []
for k, sw in D.items():
    r, its, _ = run(inp, parse(sw))
    lines.append(f"{k} ({' '.join(sw)}): " + "; ".join(f"{x.group} share {x.share_high:.3f} mean {x.mean_risk:.4f} n {x.n}" for x in r.itertuples()))
r, its, e = run(inp, parse([]))
import model
fo = model.frey_osborne(os.path.join(inp, "frey_osborne_2013.pdf"))
pairs = model.groups(os.path.join(inp, "isco_soc_crosswalk.xlsx"), fo, 3, "distinct_soc")
e["occ"] = [pairs[g].mean() for g in e.g]
for name, part in (("women", e.female == 1), ("men", e.female == 0)):
    lines.append(f"D7 occupation-based {name}: share {100*np.average(e.occ[part] >= .7, weights=e.sw[part]):.3f} mean {np.average(e.occ[part], weights=e.sw[part]):.4f}")
    lines.append(f"D6 sample {name}: {part.sum()}; predicted p quartiles {np.round(np.percentile(e.p[part], [5,25,50,75,95]),3).tolist()}")
open(os.path.join(out, "diagnostics.txt"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
