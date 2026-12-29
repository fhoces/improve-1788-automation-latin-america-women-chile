"""Checks against the printed values (Table 3, Chile) and the planted errors that must fail.
Usage: python3 test/check.py <inputs folder> [<out folder>]   Printed targets live here only, never in code/."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
from run_all import run, parse

# Table 3, row Chile. Panel B shares (percent), panel A means; Table 1 counts. The text of section 5 prints 21% and 18%.
TARGET = dict(women=dict(share=21.024, text=21, mean=0.573, n=1446), men=dict(share=18.086, text=18, mean=0.571, n=1233))


def match(ours, printed, digits_value, nd):
    within = abs(ours - printed) <= 0.04 * abs(printed) and (ours > 0) == (printed > 0)
    return within and round(ours, nd) == round(digits_value, nd)


def judge(res):
    out = {}
    for g in ("women", "men"):
        r = res[res.group == g].iloc[0]; t = TARGET[g]
        out[g] = dict(share=r.share_high, ok=match(r.share_high, t["share"], t["text"], 0),
                      mean=r.mean_risk, mean_ok=match(r.mean_risk, t["mean"], t["mean"], 2), n=r.n)
    return out


if __name__ == "__main__":
    inp = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else "out"
    lines = []
    res, its, _ = run(inp, parse([]))
    j = judge(res); main_ok = j["women"]["ok"] and j["men"]["ok"]
    lines.append(f"EM rounds women, men: {its}")
    for g in ("women", "men"):
        t = TARGET[g]
        lines.append(f"MAIN share high risk {g}: ours {j[g]['share']:.3f} printed {t['share']} (text {t['text']}%): "
                     + ("passed" if j[g]["ok"] else "failed"))
    for g in ("women", "men"):
        t = TARGET[g]
        lines.append(f"side mean risk {g}: ours {j[g]['mean']:.4f} printed {t['mean']}: " + ("passed" if j[g]["mean_ok"] else "failed"))
    gap = j["women"]["share"] - j["men"]["share"]
    lines.append(f"side gap women minus men: ours {gap:.3f} printed 2.938: " + ("passed (same direction)" if gap > 0 else "failed"))
    for g in ("women", "men"):
        lines.append(f"gate N {g}: ours {j[g]['n']} printed {TARGET[g]['n']}: " + ("passed" if j[g]["n"] == TARGET[g]["n"] else "failed"))
    lines.append("RUNNER-UP (Chile, Table 3 panel B): " + ("MATCH" if main_ok else "MISS"))
    tests = dict(T1=["shuffle_seed=1788"], T2=["isco_digits=1"], T3=["by_sex=False"],
                 T4=["drop_isic=[]", "age_min=0", "age_max=200"])
    for name, sw in tests.items():
        r, _, _ = run(inp, parse(sw)); jj = judge(r); passed = jj["women"]["ok"] and jj["men"]["ok"]
        lines.append(f"{name} ({' '.join(sw)}): women {jj['women']['share']:.3f}, men {jj['men']['share']:.3f}; must fail: "
                     + ("failed as it must" if not passed else "PASSED (weakens the check)"))
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "checks.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
