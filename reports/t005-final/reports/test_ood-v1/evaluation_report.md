# Evaluation: test_ood

Examples: 100

| Method | BLEU | chrF++ | BERTScore P | BERTScore R | BERTScore F1 | Exact match |
|---|---:|---:|---:|---:|---:|---:|
| dictionary | 14.683044 | 39.453180 | 0.761132 | 0.754702 | 0.757789 | 0.000000 |
| base | 15.998889 | 40.626704 | 0.801747 | 0.798200 | 0.799556 | 0.000000 |
| tuned | 19.892117 | 44.254527 | 0.831165 | 0.814276 | 0.822472 | 0.000000 |

BLEU/chrF++ use 0–100; BERTScore and exact match use 0–1 (BERTScore can be negative).

## Human review

Reviewed: 0; pending: 100.
Review pending; no automatic semantic labels are assigned.

| Code | Definition | Reviewed occurrences |
|---|---|---:|
| E1 | Slang unchanged | 0 |
| E2 | Meaning shift | 0 |
| E3 | Overformal | 0 |
| E4 | Entity changed | 0 |
| E5 | Code-switching | 0 |
| E6 | Ambiguity | 0 |
| E7 | Grammar | 0 |
| E8 | Hallucination | 0 |
| OK | No error identified | 0 |

Validation review may inform v2 rationale. Test results must not select or tune models.
