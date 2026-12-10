#!/usr/bin/env python3
"""Exploratory negative-result meta-analysis; no market/holdout access or orders.

Read only seven published metadata/summary CSV ledgers at an explicit project root.
Historical replay is not prospective validation. Predict continuous validation Sharpe,
not a binary pass (the historical positive class is empty). No fit on validation
outcomes of the evaluated round. No model tuning or trading signals.
"""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

# Fixed before reading evaluation output; not selected from fitted scores.
ALPHA = 1.0
FEATURES = ("d_sharpe", "d_ci_low", "d_dd", "abs_d_beta", "d_stress",
            "d_cost", "d_avg_turnover", "d_top2", "d_active_fraction")
FILES = ("candidate_registry.csv", "next/round2_registry.csv",
         "round3/registry.csv", "next/matrix_900.csv", "round3/matrix.csv",
         "round2/outputs/all900/results.csv", "round3/outputs/results.csv")


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def require(test, message):
    if not test:
        raise ValueError(message)


def finite(x, name):
    try:
        y = float(x)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"Missing or invalid {name}: {x!r}") from exc
    require(math.isfinite(y), f"Nonfinite {name}: {x!r}")
    return y


def unique(rows, key, label):
    out = {}
    for row in rows:
        k = key(row)
        require(k not in out, f"Duplicate {label}: {k}")
        out[k] = row
    return out


def locate(root):
    p = Path(root)
    if (p / "project-openai-alpha" / FILES[0]).is_file():
        p /= "project-openai-alpha"
    require(all((p / name).is_file() for name in FILES),
            f"Expected all seven published CSVs under {p}")
    return p


def features(row):
    def x(k):
        return finite(row.get(k), f"{row['test_id']} {k}")
    n = x("d_n")
    require(n > 0 and 0 <= x("d_active_n") <= n,
            f"Invalid discovery observations {row['test_id']}")
    return [x("d_sharpe"), x("d_ci_low"), x("d_dd"), abs(x("d_beta")),
            x("d_stress"), x("d_cost"), x("d_avg_turnover"), x("d_top2"),
            x("d_active_n") / n]


def load(root):
    root = locate(root)
    content = {p: read_csv(root / p) for p in FILES}
    manifests = {p: hashlib.sha256((root / p).read_bytes()).hexdigest()
                 for p in FILES}
    regs = unique(sum((content[p] for p in FILES[:3]), []),
                  lambda x: x["factor_id"], "factor ID")
    matrix = unique(sum((content[p] for p in FILES[3:5]), []),
                    lambda x: x["test_id"], "matrix test")
    r2 = unique(content[FILES[5]], lambda x: x["test_id"], "R2 test")
    r3 = unique(content[FILES[6]], lambda x: (x["test_id"], x["lag_hours"]),
                "R3 scenario")
    require(len(regs) == 90 and len(matrix) == 1350, "Unexpected registry size")
    require(len(r2) == 900 and len(r3) == 900, "Unexpected result ledger size")
    require(set(lag for _, lag in r3) == {"24", "72"}, "Unexpected lag")
    r3_24 = {i: r for (i, lag), r in r3.items() if lag == "24"}
    r3_72 = {i: r for (i, lag), r in r3.items() if lag == "72"}
    require(len(r3_24) == 450 and set(r3_24) == set(r3_72), "Unpaired R3 lags")
    require(not (set(r2) & set(r3_24)), "Duplicate primary test IDs")
    prim = {**r2, **r3_24}
    require(set(prim) == set(matrix), "Results do not match registered matrix")
    rows = []
    for i, raw in sorted(prim.items()):
        m = matrix[i]
        fid = m["factor_id"]
        num = int(fid.removeprefix("C"))
        rnd = (num - 1) // 30 + 1
        family = regs[fid]["family"]
        require(rnd in (1, 2, 3) and family, "Invalid registered factor/family")
        require(int(m["horizon_hours"]) == int(raw["horizon"]),
                f"Horizon mismatch {i}")
        require(m.get("universe") or m.get("universe_id"), f"Missing universe {i}")
        require((m.get("universe") or m.get("universe_id")) == raw["universe"],
                f"Universe mismatch {i}")
        require(raw["d_status"] == "OK", f"Discovery not OK {i}")
        require(raw["v_status"] in ("OK", "DEGRADED", "INCONCLUSIVE"),
                f"Unexpected validation status {i}")
        require(raw["stage_candidate"] == "False", f"Nonzero/unknown stage {i}")
        row = {**raw, "round": rnd, "factor_id": fid, "family": family}
        features(row)  # fail closed if feature data not explicitly available
        if raw["v_status"] == "OK":
            finite(raw["v_sharpe"], "validation Sharpe")
            finite(raw["v_net"], "validation net")
        if rnd == 3:
            row["lag72"] = r3_72[i]  # audit only; never a model feature
        rows.append(row)
    require(Counter(x["round"] for x in rows) == {1:450, 2:450, 3:450},
            "Unexpected per-round counts")
    require(set(Counter(x["factor_id"] for x in rows).values()) == {15},
            "Expected exactly 15 configurations per factor")
    require(len({(x["round"], x["family"]) for x in rows}) == 15,
            "Expected five broad families in each round")
    require(Counter(x["v_status"] for x in rows) == {"OK":729,"DEGRADED":621},
            "Unexpected historical validation statuses")
    return rows, manifests


def family_key(r):
    return r["round"], r["family"]


def fit_ridge(train):
    """Equal total training weight per registered factor definition among valid rows.
    Standardization and coefficients are estimated on training rows only.
    Objective: weighted mean squared error + ALPHA * ||coefficients||^2.
    """
    t = [r for r in train if r["v_status"] == "OK"]
    require(bool(t), "No valid training rows")
    counts = Counter(r["factor_id"] for r in t)
    w = np.array([1.0 / counts[r["factor_id"]] for r in t])
    w /= w.sum()
    X = np.array([features(r) for r in t])
    y = np.array([finite(r["v_sharpe"], "training target") for r in t])
    mu = w @ X
    sd = np.sqrt(w @ ((X - mu) ** 2))
    sd = np.where(sd > 1e-12, sd, 1.0)
    z = (X - mu) / sd
    ymean = float(w @ y)
    A = z.T @ (w[:, None] * z) + ALPHA * np.eye(z.shape[1])
    b = z.T @ (w * (y - ymean))
    coef = np.linalg.solve(A, b)
    return mu, sd, ymean, coef, len(t), len(counts)


def model_predict(model, row):
    mu, sd, ym, coef, *_ = model
    return float(ym + ((np.array(features(row)) - mu) / sd) @ coef)


def average_rank(vals):
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    ranks = [0.0] * len(vals)
    start = 0
    while start < len(vals):
        end = start + 1
        while end < len(vals) and vals[order[end]] == vals[order[start]]:
            end += 1
        for j in order[start:end]:
            ranks[j] = (start + end - 1) / 2.0
        start = end
    return ranks


def spearman(x, y):
    if len(x) < 2:
        return None
    X, Y = np.array(average_rank(x)), np.array(average_rank(y))
    X -= X.mean()
    Y -= Y.mean()
    denom = np.linalg.norm(X) * np.linalg.norm(Y)
    return float(X @ Y / denom) if denom > 0 else None


def outcome(rows):
    good = [r for r in rows if r["v_status"] == "OK"]
    status = Counter(r["v_status"] for r in rows)
    positive_net = sum(finite(r["v_net"], "v_net") > 0 for r in good)
    positive_sharpe = sum(finite(r["v_sharpe"], "v_sharpe") > 0 for r in good)
    factor_targets = defaultdict(list)
    for r in good:
        factor_targets[r["factor_id"]].append(float(r["v_sharpe"]))
    factor_means = [float(np.mean(v)) for v in factor_targets.values()]
    return {"registered": len(rows), "valid": len(good),
            "degraded": status["DEGRADED"], "inconclusive": status["INCONCLUSIVE"],
            "validation_coverage": len(good) / len(rows),
            "mean_valid_v_sharpe": float(np.mean([float(r["v_sharpe"]) for r in good])) if good else None,
            "factor_balanced_mean_valid_v_sharpe": float(np.mean(factor_means)) if factor_means else None,
            "factor_definitions_registered": len({r["factor_id"] for r in rows}),
            "factor_definitions_with_valid_rows": len(factor_means),
            "positive_validation_net_count": positive_net,
            "positive_validation_sharpe_count": positive_sharpe,
            "positive_net_fraction_registered": positive_net / len(rows),
            "positive_net_fraction_valid": positive_net / len(good) if good else None,
            "stage_candidate_count": sum(r["stage_candidate"] == "True" for r in rows)}


def evaluate(rows, upto, target):
    train = [r for r in rows if r["round"] <= upto]
    test = [r for r in rows if r["round"] == target]
    require(upto < target and train and test, "Invalid forward-round split")
    model = fit_ridge(train)
    def rank_groups(group_key):
        groups = defaultdict(list)
        for r in test:
            groups[r[group_key]].append(r)
        family = []
        # Score all registered rows before inspecting validation availability.
        for f, group in sorted(groups.items()):
            scores = [model_predict(model, r) for r in group]
            baseline = [float(r["d_sharpe"]) for r in group]
            family.append({group_key: f, "ridge_score": float(np.mean(scores)),
                           "baseline_score": float(np.mean(baseline))})
        n_top = max(1, math.ceil(0.2 * len(family)))
        def ranked(method):
            ordered = sorted(family, key=lambda x: (-x[method + "_score"], x[group_key]))
            # Ranking is fixed before evaluated-round outcomes are summarized.
            top_names = [f[group_key] for f in ordered[:n_top]]
            selected = [r for r in test if r[group_key] in top_names]
            ordered = [dict(f, **outcome(groups[f[group_key]])) for f in ordered]
            corrable = [f for f in ordered if f["mean_valid_v_sharpe"] is not None]
            return {"ranked_groups": [dict(f, rank=i+1) for i,f in enumerate(ordered)],
                    "top_groups": top_names, "top_fraction": n_top/len(family),
                    "top_outcomes": outcome(selected),
                    "spearman_group_rank_vs_mean_valid_v_sharpe": spearman(
                        [f[method + "_score"] for f in corrable],
                        [f["mean_valid_v_sharpe"] for f in corrable]),
                    "rank_correlation_n_groups": len(corrable)}
        return {"grouping_key": group_key, "groups": len(groups),
                "ridge": ranked("ridge"), "baseline": ranked("baseline")}
    primary = rank_groups("factor_id")
    require(primary["groups"]==30 and
            all(primary[m]["top_outcomes"]["registered"]==90 for m in ("ridge","baseline")),
            "Expected 30 held-round factors, top 6 = 90 configurations")
    sensitivity = rank_groups("family")
    return {"training_rounds": list(range(1, upto+1)), "evaluation_round": target,
            "training_registered": len(train), "training_valid": model[4],
            "training_factor_count": model[5],
            "fixed_feature_names": list(FEATURES), "ridge_alpha": ALPHA,
            "coefficients_standardized": dict(zip(FEATURES, map(float, model[3]))),
            "reference_all_families": outcome(test),
            "primary_factor_definition_ranking": primary,
            "secondary_broad_mechanism_ranking": sensitivity}

def gate_audit(rows):
    """Overlapping, marginal counts only among complete paired primary rows.
    R3 stress-lag requirement audited separately; not silently added as new gates.
    """
    good = [r for r in rows if r["d_status"] == r["v_status"] == "OK"]
    rules = {
        "min_active_n_both_ge_30": lambda r: min(float(r["d_active_n"]),float(r["v_active_n"])) >= 30,
        "both_net_gt_0": lambda r: min(float(r["d_net"]),float(r["v_net"])) > 0,
        "both_ci_low_gt_0": lambda r: min(float(r["d_ci_low"]),float(r["v_ci_low"])) > 0,
        "both_q_le_0_10": lambda r: max(float(r["d_q"]),float(r["v_q"])) <= .1,
        "full_dd_le_0_20": lambda r: float(r["full_dd"]) <= .20,
        "v_dd_le_0_15": lambda r: float(r["v_dd"]) <= .15,
        "abs_v_beta_le_0_20": lambda r: abs(float(r["v_beta"])) <= .20,
        "v_stress_gt_0": lambda r: float(r["v_stress"]) > 0,
        "v_top2_le_0_40": lambda r: float(r["v_top2"]) <= .4,
        "negative_years_le_1": lambda r: float(r["negative_years"]) <= 1,
    }
    result = {k: sum(func(r) for r in good) for k,func in rules.items()}
    no_q = [r["test_id"] for r in good if all(f(r) for k,f in rules.items() if k != "both_q_le_0_10")]
    lag = [r["lag72"] for r in rows if r["round"] == 3]
    stress_pass = sum(all(x[k+"_status"]=="OK" and int(x[k+"_active_n"])>=30
                          and float(x[k+"_net"])>0 for k in ("d","v")) for x in lag)
    return {"registered_primary":len(rows), "complete_paired_primary":len(good),
            "primary_degraded_or_inconclusive":len(rows)-len(good),
            "marginal_primary_gate_pass_count":result,
            "marginal_primary_gate_fail_count":{k:len(good)-v for k,v in result.items()},
            "primary_all_gates_except_q_pass_count":len(no_q),
            "primary_all_gates_except_q_ids":no_q,
            "both_raw_p_lt_0_05_count":sum(max(float(r["d_p"]),float(r["v_p"]))<.05 for r in good),
            "round3_paired_72h_requirement_pass_count":stress_pass,
            "round3_registered_stress_scenarios":len(lag),
            "note":"Counts overlap. R2 primary gates only for conjunction; R3 has an additional registered lag requirement. No relaxation suggested."}


def self_test():
    # Exact tie ranks and monotonic rank correlation.
    assert average_rank([3,1,1,2]) == [3,0.5,0.5,2]
    assert abs(spearman([1,2,3],[3,1,2])+0.5) < 1e-12
    assert spearman([1,1],[2,3]) is None
    s = {"round":1,"family":"x","factor_id":"C00","test_id":"toy","stage_candidate":"False",
         "d_n":"100","d_active_n":"50","d_sharpe":"1","d_ci_low":".1",
         "d_dd":".2","d_beta":"-.1","d_stress":".25","d_cost":".05",
         "d_avg_turnover":"1","d_top2":".3","v_status":"OK","v_sharpe":"2","v_net":".2"}
    bad = {**s, "v_status":"DEGRADED", "v_sharpe":"999", "v_net":"999"}
    assert features(s) == features(bad)
    assert fit_ridge([s,bad])[4] == 1
    assert outcome([s,bad])["positive_net_fraction_registered"] == 0.5
    a = fit_ridge([s])
    assert model_predict(a, bad) == 2.0
    print("self-test: PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="repository or project root with seven CSVs")
    parser.add_argument("--out", type=Path, help="write JSON report to this path")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        if not args.root:
            return
    if args.root is None or args.out is None:
        parser.error("--root and --out required for analysis")
    rows, hashes = load(args.root)
    report = {"schema_version":"1.0", "status":"EXPLORATORY_HISTORICAL_META_ANALYSIS",
              "model_scope":"Researcher-level prioritization only; not stock or crypto selection, no signals",
              "input_sha256":hashes, "numpy_version":np.__version__,
              "registered": len(rows), "unique_factors":len({r["factor_id"] for r in rows}),
              "broad_round_families":len({family_key(r) for r in rows}),
              "stage_candidates":0, "holdout_read":False,
              "all_primary_outcome":outcome(rows),
              "round_outcomes":{str(k):outcome([r for r in rows if r["round"]==k]) for k in (1,2,3)},
              "gate_audit":gate_audit(rows),
              "forward_round_evaluations":[evaluate(rows,1,2),evaluate(rows,2,3)],
              "limitations":[
                  "Historical rounds are adaptively constructed; original market dates overlap. Forward-round split is not prospective time validation.",
                  "Rows within and across families, horizons, universes and market samples are dependent; effective independent N is unknown.",
                  "All primary stage labels are zero, so success-class prediction is unidentifiable; continuous validation Sharpe is a proxy only.",
                  "Validation DEGRADATION means missing/unusable evidence. Model is trained on complete pairs, but evaluation selection ranks every registered row. Report valid and total denominators; informative censoring may bias conditional metrics.",
                  "Thirty registered factor definitions and five broad mechanism families per evaluation round; both are dependent. Spearman coefficients descriptive, no IID standard errors, no statistical significance claims.",
                  "The published CSV contains both discovery and validation columns; target values are preloaded for integrity checks only. Fitting sees earlier-round valid targets only. All evaluated-round ranks use discovery fields; outcomes are summarized after fixing ranks.",
                  "No hyperparameter, feature selection or strategy retuning; no sealed holdout, market or account data read.",
                  "Round 3 is a new positioning input scope and assumed lag; round-shift scores not directly comparable as causal effects.",
                  "Stage gate arithmetic is descriptive; cumulative FDR across adaptive runs is not preregistered ex ante FDR control."
              ]}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False)+"\n", encoding="utf-8")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
