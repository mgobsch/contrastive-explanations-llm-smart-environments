# Evidence-status analysis: results

Generated from the repository data by `evidence_analysis.py`. Hallucination flags and faithfulness scores are the original labels, unchanged.

## A. Classification of the six test case / foil combinations

| Test case   | Foil explained            | Status   | Reason                                                                        |   Participants ranking it first (%) |
|:------------|:--------------------------|:---------|:------------------------------------------------------------------------------|------------------------------------:|
| TC1         | meeting room not occupied | S        | door closed (trigger needs open), motion detected (condition needs clear)     |                                51.7 |
| TC1         | rain at lunch             | H        | weather rainy (trigger state matches), 12:08 within 11-13 (condition matches) |                                48.3 |
| TC2         | meeting room not occupied | S        | door closed (trigger needs open), motion detected (condition needs clear)     |                                17.2 |
| TC2         | rain at lunch             | H        | weather rainy (trigger state matches), 12:10 within 11-13 (condition matches) |                                79.3 |
| TC3         | meeting room occupied     | S        | door open (trigger needs closed), motion clear (condition needs detected)     |                                 6.9 |
| TC3         | meeting room not occupied | H        | door open (trigger state matches), motion clear (condition matches)           |                                82.8 |

## B. Hallucination-flagged explanations by evidence status

|                    |   flagged |   total |   rate |
|:-------------------|----------:|--------:|-------:|
| ('few-shot', 'H')  |        46 |      62 |  0.742 |
| ('few-shot', 'S')  |         0 |      46 |  0     |
| ('zero-shot', 'H') |        35 |      54 |  0.648 |
| ('zero-shot', 'S') |         0 |      54 |  0     |

## C. Zero-shot: per test case, foil and configuration (Table I of the paper)

|                                           | C1    | C2   | C3   | All   |
|:------------------------------------------|:------|:-----|:-----|:------|
| ('TC1', 'meeting room not occupied', 'S') | 0/12  | 0/12 | 0/11 | 0/35  |
| ('TC1', 'rain at lunch', 'H')             | -     | -    | 1/1  | 1/1   |
| ('TC2', 'meeting room not occupied', 'S') | -     | 0/5  | 0/11 | 0/16  |
| ('TC2', 'rain at lunch', 'H')             | 12/12 | 7/7  | 1/1  | 20/20 |
| ('TC3', 'meeting room not occupied', 'H') | 5/12  | 6/12 | 3/9  | 14/33 |
| ('TC3', 'meeting room occupied', 'S')     | -     | -    | 0/3  | 0/3   |

Totals by configuration (both prompting strategies):

|                    | C1    | C2    | C3    |
|:-------------------|:------|:------|:------|
| ('few-shot', 'H')  | 18/24 | 16/20 | 12/18 |
| ('few-shot', 'S')  | 0/12  | 0/16  | 0/18  |
| ('zero-shot', 'H') | 17/24 | 13/19 | 5/11  |
| ('zero-shot', 'S') | 0/12  | 0/17  | 0/25  |

## D. Zero-shot: by model

| model_short   | H     | S    |
|:--------------|:------|:-----|
| DeepSeek      | 8/11  | 0/16 |
| GPT-OSS       | 10/15 | 0/12 |
| Gemma         | 7/16  | 0/11 |
| Mistral       | 10/12 | 0/15 |

## E. Same rule under different evidence status (Meeting room not occupied)

| prompting   | H     | S    |
|:------------|:------|:-----|
| few-shot    | 22/36 | 0/46 |
| zero-shot   | 14/33 | 0/51 |
| both        | 36/69 | 0/97 |

S = TC1 and TC2, H = TC3.

## F. Zero-shot faithfulness scores

|                                     |   n |   mean |   median |   share >= 0.75 |
|:------------------------------------|----:|-------:|---------:|----------------:|
| Snapshot-explainable (none flagged) |  54 |  0.704 |    0.7   |           0.352 |
| History-dependent, flagged          |  35 |  0.684 |    0.7   |           0.114 |
| History-dependent, not flagged      |  19 |  0.858 |    0.85  |           0.895 |
| History-dependent, all              |  54 |  0.745 |    0.7   |           0.389 |
| All flagged                         |  35 |  0.684 |    0.7   |           0.114 |
| All not flagged                     |  73 |  0.744 |    0.725 |           0.493 |

Mann-Whitney U test, history-dependent vs. snapshot-explainable (zero-shot): U = 1694.5, p = 0.133.
Few-shot means: snapshot-explainable 0.736, history-dependent 0.717.

Mean criterion ratings by evidence status (zero-shot):

| evidence   |   fact_identification |   fact_fidelity |   foil_identification |   foil_fidelity |   system_state_correctness |
|:-----------|----------------------:|----------------:|----------------------:|----------------:|---------------------------:|
| H          |                 0.972 |           0.62  |                 0.991 |           0.583 |                      0.898 |
| S          |                 0.963 |           0.796 |                 0.88  |           0.296 |                      1     |

## G. Zero-shot: expected-foil match and flagged explanations by configuration

| config   |   expected_foil_match_pct | history_dependent_foils   | flagged   |
|:---------|--------------------------:|:--------------------------|:----------|
| C1       |                      71.3 | 24/36                     | 17/36     |
| C2       |                      62.6 | 19/36                     | 13/36     |
| C3       |                      45.9 | 11/36                     | 5/36      |

Expected-foil match by configuration and test case (%):

| config   |   TC1 |   TC2 |   TC3 |
|:---------|------:|------:|------:|
| C1       |  51.7 |  79.3 |  82.8 |
| C2       |  51.7 |  53.4 |  82.8 |
| C3       |  51.4 |  22.4 |  63.8 |

Foils explained in TC2, zero-shot runs per configuration:

| config   |   meeting room not occupied |   rain at lunch |
|:---------|----------------------------:|----------------:|
| C1       |                           0 |              12 |
| C2       |                           5 |               7 |
| C3       |                          11 |               1 |

## H. Zero-shot: model x configuration points

|                    |   expected_foil_match_pct |   flagged |   n |
|:-------------------|--------------------------:|----------:|----:|
| ('DeepSeek', 'C1') |                      71.3 |         5 |   9 |
| ('DeepSeek', 'C2') |                      64.4 |         3 |   9 |
| ('DeepSeek', 'C3') |                      25.3 |         0 |   9 |
| ('GPT-OSS', 'C1')  |                      71.3 |         3 |   9 |
| ('GPT-OSS', 'C2')  |                      64.4 |         4 |   9 |
| ('GPT-OSS', 'C3')  |                      57.5 |         3 |   9 |
| ('Gemma', 'C1')    |                      71.3 |         3 |   9 |
| ('Gemma', 'C2')    |                      71.3 |         3 |   9 |
| ('Gemma', 'C3')    |                      50.2 |         1 |   9 |
| ('Mistral', 'C1')  |                      71.3 |         6 |   9 |
| ('Mistral', 'C2')  |                      50.6 |         3 |   9 |
| ('Mistral', 'C3')  |                      50.6 |         1 |   9 |

Spearman rho = 0.74 over 12 points (descriptive; points are not independent).
