# Synthetic Risk Baseline Report

## Data Quality

- Rows: **24**
- Missing required columns: none
- Duplicate IDs: none
- Invalid numeric cells: none
- Label distribution: `{'benign': 12, 'risk': 12}`
- Split distribution: `{'test': 8, 'train': 16}`

Missing cells by column:

| Column | Missing |
| --- | ---: |
| id | 0 |
| split | 0 |
| language | 0 |
| label | 0 |
| note | 0 |
| account_age_days | 0 |
| message_count | 0 |
| has_external_link | 0 |
| verified | 0 |

## Lexicon Overlap Audit

- Positive-labeled rows: **12**
- Rows with at least one synthetic term hit: **9**
- Note-text overlap rate: **75.0%**
- Term hits: `bulk-template`×3, `promo-link`×3, `重复推广`×2, `external-channel`×2, `suspicious-offer`×2, `外部链接`×1, `批量营销`×1, `可疑优惠`×1

> 词表与备注文本的重合比例，不是模型召回率、线上拦截率或处罚准确率。

## Baseline Comparison

| Model | Support | TP | FP | TN | FN | Precision | Recall | F1 | FPR | Accuracy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Explainable rule | 8 | 3 | 0 | 4 | 1 | 100.0% | 75.0% | 85.7% | 0.0% | 87.5% |
| Bernoulli NB | 8 | 4 | 1 | 3 | 0 | 80.0% | 100.0% | 88.9% | 25.0% | 87.5% |

## Boundaries

- All records and terms are synthetic and only demonstrate the workflow.
- The rule threshold and NB model are toy baselines, not production policy or model performance claims.
- Lexicon overlap is computed against notes and must not be reported as model recall.
- Real use requires time-based validation, label-definition checks, threshold tuning, and leakage analysis.
