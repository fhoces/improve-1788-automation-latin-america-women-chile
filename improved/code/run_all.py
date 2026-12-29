"""Share of Chilean women and men at high risk of automation, task-based method of section 4 of the paper.
Usage: python3 code/run_all.py <inputs folder> [<out folder>] [key=value ...]   (key=value overrides a switch of settings.py)"""
import os, sys, ast
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model
from settings import S as S0, MEASURES


def run(inp, S, survey="piaac/prgchlp1.csv"):
    fo = model.frey_osborne(os.path.join(inp, "frey_osborne_2013.pdf"))
    if S["shuffle_seed"] is not None:
        fo = fo.assign(p=np.random.default_rng(S["shuffle_seed"]).permutation(fo.p.values))
    pairs = model.groups(os.path.join(inp, "isco_soc_crosswalk.xlsx"), fo, S["isco_digits"], S["link_rule"])
    d = model.read_piaac(os.path.join(inp, survey), MEASURES)
    e = model.sample(d, S, MEASURES)
    e["g"] = e.ISCO08_C.str[:S["isco_digits"]]
    e = e[e.g.isin(pairs.keys())].copy()                      # a worker whose group has no probability drops (C2)
    e = model.task_measures(e, MEASURES)
    X = model.design(e, S, MEASURES)
    e["p"] = np.nan
    parts = [e.female == 1, e.female == 0] if S["by_sex"] else [e.female >= 0]
    its = []
    for part in parts:
        sw = e.sw[part].values if S["fit_weight"] else np.ones(part.sum())
        r = model.em(X[part].values, e.g[part].values, pairs, sw, S["glm_link"], S["tol"], S["use_em"])
        e.loc[part, "p"] = r["p"]; its.append(r["it"])
    rows = []
    for name, part in (("women", e.female == 1), ("men", e.female == 0)):
        w = e.sw[part] if S["share_weight"] else pd.Series(1.0, index=e.index[part])
        p = e.p[part]
        rows.append(dict(group=name, n=int(part.sum()), share_high=100 * np.average(p >= S["cut"], weights=w),
                         mean_risk=np.average(p, weights=w)))
    return pd.DataFrame(rows), its, e


def parse(args):
    S = dict(S0)
    for a in args:
        k, v = a.split("=", 1)
        if k not in S: sys.exit("STOP: unknown switch " + k)
        S[k] = ast.literal_eval(v)
    return S


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    inp = sys.argv[1]; rest = sys.argv[2:]
    out = rest.pop(0) if rest and "=" not in rest[0] else "out"
    S = parse(rest)
    res, its, e = run(inp, S)
    os.makedirs(out, exist_ok=True)
    res.to_csv(os.path.join(out, "results.tsv"), sep="\t", index=False, float_format="%.4f")
    print(res.to_string(index=False, float_format=lambda x: f"{x:.4f}")); print("EM rounds:", its)
