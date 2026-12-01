#!/usr/bin/env python3
"""
Evidence-status analysis: groups the 216 generated explanations by the evidence status of the foil
they explain and relates it to hallucination flags, faithfulness scores and participants' expectations.

Re-analyses existing data from the public repository
  https://github.com/mgobsch/contrastive-explanations-llm-smart-environments
No labels or scores are changed; the script only regroups and counts them.

Usage (from anywhere):
  python3 analysis/evidence_status/evidence_analysis.py [repository-root] [output-directory]
Both arguments are optional: the repository root defaults to two folders above this script,
and the output directory defaults to the results/ folder next to this script.

Inputs (relative to the repository root):
  results/selection/2_faithfulness_scores.xlsx   216 explanations with judge scores and hallucination flags
  results/user_study/study_analysis.xlsx          participants' first-ranked rules (sheet RQ2_2.1_Distribution)

Outputs (in the output directory):
  evidence_analysis_results.md        all result tables in readable form
  explanations_with_evidence_status.csv   one row per explanation, with the added evidence status
  model_config_points.csv             the 12 model x configuration points (foil match, flagged count)
"""
import sys, os
import pandas as pd
from scipy import stats

# --------------------------------------------------------------------------
# 1. Evidence-status classification (assigned manually, see the explanation file).
#    Key: (test case, foil explained)  ->  (S or H, short reason)
#    S = snapshot-explainable: trigger state or condition of the foil rule does not match the snapshot
#    H = history-dependent:    both match, so non-execution can only be explained by past events
# --------------------------------------------------------------------------
EVIDENCE = {
    ("TC1", "meeting room not occupied"): ("S", "door closed (trigger needs open), motion detected (condition needs clear)"),
    ("TC1", "rain at lunch"):             ("H", "weather rainy (trigger state matches), 12:08 within 11-13 (condition matches)"),
    ("TC2", "meeting room not occupied"): ("S", "door closed (trigger needs open), motion detected (condition needs clear)"),
    ("TC2", "rain at lunch"):             ("H", "weather rainy (trigger state matches), 12:10 within 11-13 (condition matches)"),
    ("TC3", "meeting room occupied"):     ("S", "door open (trigger needs closed), motion clear (condition needs detected)"),
    ("TC3", "meeting room not occupied"): ("H", "door open (trigger state matches), motion clear (condition matches)"),
}

# Mapping from the short rule names in the user-study analysis file to the foil names used above
STUDY_RULE_NAMES = {"notoccupied": "meeting room not occupied", "rain": "rain at lunch",
                    "occupied": "meeting room occupied", "sunny": "sunny at lunch",
                    "danger": "danger", "closing": "closing time"}

MODEL_NAMES = {"deepseek-v4-flash-0731": "DeepSeek", "gemma-4-31b-it": "Gemma",
               "mistral-medium-3.5-128b": "Mistral", "openai-gpt-oss-120b": "GPT-OSS"}

STRATEGY = {"P1": "zero-shot", "P2": "few-shot"}


def frac(series):
    """'k/n' string for a 0/1 series."""
    return f"{int(series.sum())}/{len(series)}"


def md_table(df, index=True):
    return df.to_markdown(index=index)


def main(repo, out):
    os.makedirs(out, exist_ok=True)
    d = pd.read_excel(os.path.join(repo, "results/selection/2_faithfulness_scores.xlsx"), "Results")
    study = pd.read_excel(os.path.join(repo, "results/user_study/study_analysis.xlsx"), "RQ2_2.1_Distribution")

    # ---- 2. Attach evidence status to every explanation ------------------
    d["foil"] = d["foil_llm"].str.strip().str.lower()
    keys = list(zip(d["test_case_id"], d["foil"]))
    missing = sorted(set(k for k in keys if k not in EVIDENCE))
    if missing:
        raise SystemExit(f"Unclassified test case/foil combinations: {missing}")
    d["evidence"] = [EVIDENCE[k][0] for k in keys]
    d["flagged"] = (d["hallucination"].str.strip().str.lower() == "yes").astype(int)
    d["prompting"] = d["strategy"].map(STRATEGY)
    d["model_short"] = d["model"].map(MODEL_NAMES)
    d["faith"] = d["faithfulness_final_score_weighted"]

    # ---- 3. Expected-foil match per run ----------------------------------
    study["foil"] = study["Rule"].map(STUDY_RULE_NAMES)
    first = {(s, f): p for (s, f), p in zip(zip(study["Situation"], study["foil"]), study["% 1st"])}
    d["expected_match_pct"] = [first.get(k, 0.0) for k in keys]

    z = d[d["prompting"] == "zero-shot"]
    lines = ["# Evidence-status analysis: results", "",
             f"Generated from the repository data by `evidence_analysis.py`. "
             "Hallucination flags and faithfulness scores are the original labels, unchanged.", ""]

    # Table A: classification
    lines += ["## A. Classification of the six test case / foil combinations", ""]
    a = pd.DataFrame([{"Test case": k[0], "Foil explained": k[1], "Status": v[0], "Reason": v[1],
                       "Participants ranking it first (%)": first.get(k, 0.0)} for k, v in EVIDENCE.items()])
    lines += [md_table(a, index=False), ""]

    # Table B: main result by prompting strategy
    lines += ["## B. Hallucination-flagged explanations by evidence status", ""]
    b = d.groupby(["prompting", "evidence"])["flagged"].agg(flagged="sum", total="size")
    b["rate"] = (b["flagged"] / b["total"]).round(3)
    lines += [md_table(b), ""]

    # Table C: per test case, foil and configuration (zero-shot) = Table I of the paper
    lines += ["## C. Zero-shot: per test case, foil and configuration (Table I of the paper)", ""]
    c = z.groupby(["test_case_id", "foil", "evidence", "config"])["flagged"].apply(frac).unstack("config").fillna("-")
    c["All"] = z.groupby(["test_case_id", "foil", "evidence"])["flagged"].apply(frac)
    lines += [md_table(c), ""]
    c2 = d.groupby(["prompting", "evidence", "config"])["flagged"].apply(frac).unstack("config")
    lines += ["Totals by configuration (both prompting strategies):", "", md_table(c2), ""]

    # Table D: by model (zero-shot)
    lines += ["## D. Zero-shot: by model", ""]
    dm = z.groupby(["model_short", "evidence"])["flagged"].apply(frac).unstack("evidence")
    lines += [md_table(dm), ""]

    # Table E: same rule, different evidence status
    lines += ["## E. Same rule under different evidence status (Meeting room not occupied)", ""]
    mr = d[d["foil"] == "meeting room not occupied"]
    e = mr.groupby(["prompting", "evidence"])["flagged"].apply(frac).unstack("evidence")
    e.loc["both"] = [frac(mr[mr.evidence == s]["flagged"]) for s in e.columns]
    lines += [md_table(e), "", "S = TC1 and TC2, H = TC3.", ""]

    # Table F: faithfulness scores (zero-shot)
    lines += ["## F. Zero-shot faithfulness scores", ""]
    groups = {
        "Snapshot-explainable (none flagged)": z[z.evidence == "S"]["faith"],
        "History-dependent, flagged": z[(z.evidence == "H") & (z.flagged == 1)]["faith"],
        "History-dependent, not flagged": z[(z.evidence == "H") & (z.flagged == 0)]["faith"],
        "History-dependent, all": z[z.evidence == "H"]["faith"],
        "All flagged": z[z.flagged == 1]["faith"],
        "All not flagged": z[z.flagged == 0]["faith"],
    }
    f = pd.DataFrame({k: {"n": len(v), "mean": round(v.mean(), 3), "median": round(v.median(), 3),
                          "share >= 0.75": round((v >= 0.75).mean(), 3)} for k, v in groups.items()}).T
    lines += [md_table(f), ""]
    u = stats.mannwhitneyu(z[z.evidence == "H"]["faith"], z[z.evidence == "S"]["faith"])
    fs = d[d.prompting == "few-shot"].groupby("evidence")["faith"].mean().round(3)
    lines += [f"Mann-Whitney U test, history-dependent vs. snapshot-explainable (zero-shot): U = {u.statistic:.1f}, p = {u.pvalue:.3f}.",
              f"Few-shot means: snapshot-explainable {fs['S']}, history-dependent {fs['H']}.", ""]
    crit = ["fact_identification", "fact_fidelity", "foil_identification", "foil_fidelity", "system_state_correctness"]
    lines += ["Mean criterion ratings by evidence status (zero-shot):", "",
              md_table(z.groupby("evidence")[crit].mean().round(3)), ""]

    # Table G: expected-foil match by configuration (zero-shot)
    lines += ["## G. Zero-shot: expected-foil match and flagged explanations by configuration", ""]
    g = z.groupby("config").agg(expected_foil_match_pct=("expected_match_pct", "mean"),
                                history_dependent_foils=("evidence", lambda s: f"{(s == 'H').sum()}/{len(s)}"),
                                flagged=("flagged", frac))
    g["expected_foil_match_pct"] = g["expected_foil_match_pct"].round(1)
    lines += [md_table(g), ""]
    gt = z.groupby(["config", "test_case_id"])["expected_match_pct"].mean().round(1).unstack()
    lines += ["Expected-foil match by configuration and test case (%):", "", md_table(gt), ""]
    tc2 = z[z.test_case_id == "TC2"].groupby(["config", "foil"]).size().unstack(fill_value=0)
    lines += ["Foils explained in TC2, zero-shot runs per configuration:", "", md_table(tc2), ""]

    # Table H: 12 model x configuration points (zero-shot)
    lines += ["## H. Zero-shot: model x configuration points", ""]
    h = z.groupby(["model_short", "config"]).agg(expected_foil_match_pct=("expected_match_pct", "mean"),
                                                 flagged=("flagged", "sum"), n=("flagged", "size")).round(1)
    rho = stats.spearmanr(h["expected_foil_match_pct"], h["flagged"])
    lines += [md_table(h), "", f"Spearman rho = {rho.statistic:.2f} over 12 points (descriptive; points are not independent).", ""]

    # Write outputs
    with open(os.path.join(out, "evidence_analysis_results.md"), "w") as fh:
        fh.write("\n".join(lines))
    cols = ["test_case_id", "foil_llm", "evidence", "config", "strategy", "prompting", "model", "trial",
            "hallucination", "flagged", "faith", "expected_match_pct", "llm_explanation"]
    d[cols].to_csv(os.path.join(out, "explanations_with_evidence_status.csv"), index=False)
    h.reset_index().to_csv(os.path.join(out, "model_config_points.csv"), index=False)
    print(f"Wrote results to {os.path.abspath(out)}")


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    repo = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "..")
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "results")
    main(repo, out)
