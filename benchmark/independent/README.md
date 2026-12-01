# Independent corpus

13 hand-written documents with real Russian forms: contracts, résumés, receipts, invoices, IBAN, ОГРНИП, passports written as «серия … номер …», product codes as distractors. Built from `sources.py` by `build.py`, so offsets are exact and the corpus is independent of the synthetic generator.

Rebuild and score:

```bash
python benchmark/independent/build.py
python benchmark/evaluate.py --dataset benchmark/independent/dataset --report benchmark/independent/report.json
```

| Kind | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| account | 1 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| bik | 1 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| card | 1 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| email | 3 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| iban | 1 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| inn | 6 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| kpp | 3 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| ogrn | 2 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| ogrnip | 1 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| oms | 1 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| passport | 3 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| phone | 4 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| snils | 3 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| overall | 30 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
