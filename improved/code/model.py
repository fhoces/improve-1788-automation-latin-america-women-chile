"""Reading the inputs, the sample, the seven task measures, the fractional GLM with the EM weights of Ibrahim (1990), the shares.
The reading of the Frey and Osborne table and of the BLS crosswalk, and the EM routine, come from the census project's public code
for "Is Technology Widening the Gender Gap?" (github.com/fhoces/improve-1701-gender-gap-automation-risk), itself from the code for
"The Risk of Automation for Jobs in OECD Countries" (improve-575) and "Revisiting the risk of automation" (improve-394)."""
import os, re, sys
import numpy as np, pandas as pd, fitz
from scipy.stats import norm

LINKS = dict(logit=(lambda e: 1 / (1 + np.exp(-e)), lambda e: np.exp(-e) / (1 + np.exp(-e)) ** 2), probit=(norm.cdf, norm.pdf))


def need(path):
    if not os.path.exists(path):
        sys.exit("STOP, input missing: " + os.path.basename(path))
    return path


def frey_osborne(path):
    t = "\n".join(p.get_text() for p in fitz.open(need(path))); t = t[t.index("Computerisable"):]
    fo = pd.DataFrame(re.findall(r"(?m)^\s*(\d{1,3})\.\s+(0?\.?\d*\.?\d*)\s+(?:[01]\s+)?(\d\d-\d{4})", t), columns=["rank", "p", "soc"])
    fo["p"] = fo.p.astype(float); fo["rank"] = fo["rank"].astype(int)
    if list(fo["rank"]) != list(range(1, 703)) or fo.soc.duplicated().any() or not fo.p.is_monotonic_increasing:
        sys.exit("STOP: the printed list of 702 probabilities was not read completely")
    return fo


def groups(cw_path, fo, digits, rule):
    """Probabilities linked to each ISCO-08 group of the given number of digits (C2)."""
    c = pd.read_excel(need(cw_path), dtype=str)
    c = pd.DataFrame(dict(soc=c["occ_code"].str.strip(), i4=c["ISCO-08 Code"].str.strip()))
    c = c[c.i4.str.fullmatch(r"\d{4}")]
    c["g"] = c.i4.str[:digits]
    c = c.merge(fo[["soc", "p"]], on="soc")                       # SOC codes outside the 702 drop here
    c = c.drop_duplicates(["g", "soc"] if rule == "distinct_soc" else ["g", "i4", "soc"])
    return {k: g.p.values for k, g in c.groupby("g")}


def read_piaac(path, measures):
    keep = set("C_D05 AGE_R GENDER_R ISIC1C ISCO08_C YRSQUAL SPFWT0".split()) | {v for m in measures.values() for v in m}
    d = pd.read_csv(need(path), sep=None, engine="python", usecols=lambda v: v.upper() in keep, dtype=str)
    d.columns = d.columns.str.upper()
    miss = keep - set(d.columns)
    if miss:
        sys.exit("STOP, columns missing in the survey file: " + " ".join(sorted(miss)))
    return d


def num(s):
    return pd.to_numeric(s, errors="coerce")


def sample(d, S, measures):
    """Sample of C1 and the coded items of C4. Returns the frame with an 'isco' column and the items as numbers."""
    age = num(d.AGE_R)
    keep = (d.C_D05 == "1") & age.between(S["age_min"], S["age_max"]) & ~d.ISIC1C.isin(S["drop_isic"])
    keep &= d.ISCO08_C.str.fullmatch(r"[1-9]\d{3}").fillna(False) & num(d.YRSQUAL).between(0, 30)
    e = d[keep].copy()
    e["age"] = num(e.AGE_R); e["yrs"] = num(e.YRSQUAL); e["sw"] = num(e.SPFWT0); e["female"] = (e.GENDER_R == "2").astype(int)
    for m, items in measures.items():
        for v in items:
            x = num(e[v]).where(lambda s: s.between(1, 5))
            if S["computer_skip"] and v.startswith("G_Q05"):
                x = x.mask(e[v] == "V", 1.0)
            if S["computer_skip"] and v == "G_Q06":
                x = x.mask(e[v] == "V", 0.0)
            e[v] = x
    for m, items in measures.items():
        e = e[e[items].notna().any(axis=1)]
    return e


def wstd(x, w):
    ok = x.notna(); m = np.average(x[ok], weights=w[ok]); s = np.sqrt(np.average((x[ok] - m) ** 2, weights=w[ok]))
    return (x - m) / s


def task_measures(e, measures):
    """C5: items standardized with the survey weight over the country sample, mean of the worker's items, standardized again."""
    for m, items in measures.items():
        z = pd.concat([wstd(e[v], e.sw) for v in items], axis=1).mean(axis=1, skipna=True)
        e[m] = wstd(z, e.sw)
    return e


def design(e, S, measures):
    cols = list(measures) ; X = e[cols].copy()
    X["edu_high"] = (e.yrs > S["edu_cut"]).astype(float)
    for lo, hi in S["age_groups"][1:]:
        X[f"age_{lo}_{hi}"] = e.age.between(lo, hi).astype(float)
    X["const"] = 1.0
    return X


def em(X, xi, pairs, sw, link, tol, use_em=True):
    """Fractional GLM fitted in rounds. A worker's duplicate lines enter through their weighted mean (the quasi-likelihood score is
    linear in y, so this equals the fit on the duplicated data with weights survey weight x duplicate weight). Weight of a duplicate:
    standard normal density of (predicted probability - its probability), divided by the worker's sum (eq. 2 of the paper)."""
    J = np.array([len(pairs[i]) for i in xi]); idx = np.repeat(np.arange(len(xi)), J); y = np.concatenate([pairs[i] for i in xi])
    F, f = LINKS[link]; k = np.abs(X).max(axis=0); k[k == 0] = 1; Z = X / k; b = np.zeros(X.shape[1]); w = 1 / J[idx]
    for it in range(1, 501):
        t = np.bincount(idx, w * y)
        for _ in range(200):
            e = Z @ b; m = np.clip(F(e), 1e-12, 1 - 1e-12); d = f(e); v = m * (1 - m)
            s = np.linalg.solve(Z.T @ (Z * (sw * d * d / v)[:, None]), Z.T @ (sw * d * (t - m) / v)); b = b + s
            if np.abs(s).max() < 1e-10: break
        else: sys.exit("STOP: the model did not converge")
        if not use_em:
            return dict(p=F(Z @ b), it=0)
        pr = F(Z @ b)[idx]
        q = -.5 * (pr - y) ** 2; q = q - np.maximum.reduceat(q, np.r_[0, np.cumsum(J)[:-1]])[idx]
        q = np.exp(q); nw = q / np.bincount(idx, q)[idx]; c = np.abs(nw - w).max(); w = nw
        if c < tol: return dict(p=F(Z @ b), it=it)
    sys.exit("STOP: the weights did not converge")
