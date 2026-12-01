# Evidence-status analysis

This folder contains a secondary analysis of the existing data in this repository. It groups the 216 generated explanations by the **evidence status of the foil each explanation explains** and relates this to the hallucination flags, the faithfulness scores and the participants' expectations from the user study. The analysis underlies the paper *Inventing the Past: Missing Event History and LLM-Hallucinated Explanations in Smart Environments* (Sadeghi and Gobsch, PerCom 2027 Work-in-Progress).

No data in the repository is changed. Hallucination flags and faithfulness scores are used exactly as recorded in `results/selection/2_faithfulness_scores.xlsx`.

## Contents

| File                                            | Content                                                                                   |
|-------------------------------------------------|-------------------------------------------------------------------------------------------|
| `evidence_analysis.py`                          | The analysis script                                                                       |
| `results/evidence_analysis_results.md`          | All result tables (A–H)                                                                   |
| `results/explanations_with_evidence_status.csv` | The 216 explanations with their evidence status and expected-foil match                   |
| `results/model_config_points.csv`               | The 12 model × configuration points (expected-foil match, number of flagged explanations) |

## Running

From the repository root:

```bash
pip install -r requirements.txt
python3 analysis/evidence_status/evidence_analysis.py
```

The script reads `results/selection/2_faithfulness_scores.xlsx` and `results/user_study/study_analysis.xlsx` and writes its output to `analysis/evidence_status/results/`. It needs no API key.

## Idea

A rule fires only when its **trigger event** occurs while its **condition** holds. The LLMs received only a **snapshot**: the current state of all devices, the rules and the occupant's profile, with no record of past events. To explain why the foil did not happen, an explanation has to say why the foil's rule did not fire. There are two situations:

- **Snapshot-explainable (S):** the snapshot shows why the rule did not fire, because the state its trigger changes to, or its condition, does not match the current state.
- **History-dependent (H):** the current state matches both the trigger's target state and the condition, so the reason the rule did not fire lies in the past and is not visible in the snapshot.

"History-dependent" describes the information supplied to the generator, not whether the history was recorded anywhere.

## Classification

Across all 216 explanations, only six combinations of test case and foil occur. Each was classified manually from the rule definitions (`llm_pipeline/data/rules_db.json`) and the test-case snapshots (`llm_pipeline/data/test_cases.json`), without reading any explanation:

| Test case | Foil explained            | Trigger / condition                      | Snapshot                     | Status |
|-----------|---------------------------|------------------------------------------|------------------------------|--------|
| TC1       | Meeting room not occupied | door changes to open / motion clear      | door closed, motion detected | S      |
| TC1       | Rain at lunch             | weather changes to rainy / 11:00–13:00   | rainy, 12:08                 | H      |
| TC2       | Meeting room not occupied | door changes to open / motion clear      | door closed, motion detected | S      |
| TC2       | Rain at lunch             | weather changes to rainy / 11:00–13:00   | rainy, 12:10                 | H      |
| TC3       | Meeting room occupied     | door changes to closed / motion detected | door open, motion clear      | S      |
| TC3       | Meeting room not occupied | door changes to open / motion clear      | door open, motion clear      | H      |

The status belongs to a foil in a test case, not to a rule: *Meeting room not occupied* is S in TC1 and TC2 and H in TC3.

## Expected-foil match

In the user study, participants ranked the rules they thought the occupant most likely expected **before** seeing any explanation. For each generated run, the expected-foil match is the share of the 29 participants whose first-ranked rule equals the foil of that run (sheet `RQ2_2.1_Distribution` in `study_analysis.xlsx`). The same 29 rankings are reused for all runs, so match values are descriptive.

## What the script computes

| Table | Content                                                                                                   |
|-------|-----------------------------------------------------------------------------------------------------------|
| A     | The six classifications with each foil's first-rank percentage                                            |
| B     | Hallucination-flagged explanations by evidence status and prompting strategy                              |
| C     | Zero-shot results per test case, foil and configuration, and totals per configuration for both strategies |
| D     | Zero-shot results by model                                                                                |
| E     | *Meeting room not occupied* as S versus H                                                                 |
| F     | Faithfulness scores by group, a Mann-Whitney U test, few-shot means and mean ratings per criterion        |
| G     | Expected-foil match, share of history-dependent foils and flagged explanations per configuration          |
| H     | The 12 model × configuration points and Spearman's ρ                                                      |

The script stops with an error if an explanation's test case and foil are not among the six classified combinations.

## Main results

|           | Snapshot-explainable | History-dependent |
|-----------|----------------------|-------------------|
| Zero-shot | 0/54 flagged         | 35/54 (65%)       |
| Few-shot  | 0/46                 | 46/62 (74%)       |

- **Constant foil:** in TC2, every explanation of *Rain at lunch* was flagged (20/20) and none of *Meeting room not occupied* (0/16), whichever configuration selected the foil.
- **Same rule:** *Meeting room not occupied* was flagged in 0/51 zero-shot explanations where it was snapshot-explainable and in 14/33 where it was history-dependent.
- **Faithfulness scores:** the 54 snapshot-explainable explanations (none flagged) scored 0.704 on average, close to the 35 flagged ones (0.684).
- **Expectations:** the foils most participants expected were history-dependent in TC2 (79%) and TC3 (83%).
- **Configurations (zero-shot):** expected-foil match was 71.3%, 62.6% and 45.9% for C1, C2 and C3, with 17/36, 13/36 and 5/36 flagged explanations. The pattern stems mainly from TC2 and does not hold for GPT-OSS.

## Limitations

- **Few combinations:** six test case / foil combinations in three test cases; 51 of the 54 zero-shot snapshot-explainable explanations concern one rule.
- **Association, not causation:** foils were not assigned at random; they result from the configurations, which also differ in their inputs.
- **One judge:** flags and scores come from a single LLM judge, reviewed by one author.
- **Reused rankings:** expected-foil match reuses the same 29 rankings for every run.