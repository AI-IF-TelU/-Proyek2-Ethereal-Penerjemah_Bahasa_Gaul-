# Evaluation: valid

Examples: 190

| Method | BLEU | chrF++ | BERTScore P | BERTScore R | BERTScore F1 | Exact match |
|---|---:|---:|---:|---:|---:|---:|
| dictionary | 34.282946 | 65.353719 | 0.838376 | 0.838440 | 0.838280 | 0.000000 |
| base | 10.780524 | 42.934285 | 0.782238 | 0.793418 | 0.787421 | 0.000000 |
| tuned | 53.418941 | 75.848789 | 0.920647 | 0.918682 | 0.919552 | 0.089474 |

BLEU/chrF++ use 0–100; BERTScore and exact match use 0–1 (BERTScore can be negative).

## Human review

Reviewed: 190; pending: 0.
All examples have explicit human error codes.

| Code | Definition | Reviewed occurrences |
|---|---|---:|
| E1 | Slang unchanged | 55 |
| E2 | Meaning shift | 32 |
| E3 | Overformal | 0 |
| E4 | Entity changed | 8 |
| E5 | Code-switching | 79 |
| E6 | Ambiguity | 2 |
| E7 | Grammar | 73 |
| E8 | Hallucination | 3 |
| OK | No error identified | 50 |

Validation review may inform v2 rationale. Test results must not select or tune models.
