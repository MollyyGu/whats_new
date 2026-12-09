# Results

## Dataset

| Group | Pairs | Sentences in updated version | Repeated | New | Changed |
|---|---|---|---|---|---|
| New sentence added | 10 | 50 | 38 | 12 | 0 |
| Reworded text + new sentence | 10 | 48 | 38 | 10 | 0 |
| Changed detail (time, place, number) | 10 | 40 | 28 | 0 | 12 |

## New sentence added

| Method | Precision | Recall | F1 | TP | FP | FN | 3-way acc. |
|---|---|---|---|---|---|---|---|
| Exact sentence match (baseline) | 1.00 | 1.00 | 1.00 | 12 | 0 | 0 | 1.00 |
| Word overlap only (Dice >= 0.5) | 1.00 | 1.00 | 1.00 | 12 | 0 | 0 | 1.00 |
| What's New? (overlap + detail check) | 1.00 | 1.00 | 1.00 | 12 | 0 | 0 | 1.00 |

## Reworded text + new sentence

| Method | Precision | Recall | F1 | TP | FP | FN | 3-way acc. |
|---|---|---|---|---|---|---|---|
| Exact sentence match (baseline) | 0.21 | 1.00 | 0.34 | 10 | 38 | 0 | 0.21 |
| Word overlap only (Dice >= 0.5) | 0.91 | 1.00 | 0.95 | 10 | 1 | 0 | 0.98 |
| What's New? (overlap + detail check) | 0.91 | 1.00 | 0.95 | 10 | 1 | 0 | 0.98 |

## Changed detail (time, place, number)

| Method | Precision | Recall | F1 | TP | FP | FN | 3-way acc. |
|---|---|---|---|---|---|---|---|
| Exact sentence match (baseline) | 1.00 | 1.00 | 1.00 | 12 | 0 | 0 | 0.70 |
| Word overlap only (Dice >= 0.5) | 1.00 | 0.08 | 0.15 | 1 | 0 | 11 | 0.70 |
| What's New? (overlap + detail check) | 1.00 | 0.67 | 0.80 | 8 | 0 | 4 | 0.88 |

## All 30 pairs

| Method | Precision | Recall | F1 | TP | FP | FN | 3-way acc. |
|---|---|---|---|---|---|---|---|
| Exact sentence match (baseline) | 0.47 | 1.00 | 0.64 | 34 | 38 | 0 | 0.64 |
| Word overlap only (Dice >= 0.5) | 0.96 | 0.68 | 0.79 | 23 | 1 | 11 | 0.91 |
| What's New? (overlap + detail check) | 0.97 | 0.88 | 0.92 | 30 | 1 | 4 | 0.96 |
