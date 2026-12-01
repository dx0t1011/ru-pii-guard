# Changelog

## 0.1.0 — 2026-12-01

- Added local detection, normalization and structural or checksum validation for 13 identifier types. Customer account verification accepts a BIK.
- Added reversible masking with exact display-format restoration, irreversible redaction and a UTF-8 CLI.
- Added a reproducible 250-document synthetic benchmark, per-kind metrics and Python 3.9–3.13 CI.
- Fixed passport detection when the series and number are separated by «номер», «№», «N» or a comma.
- Added product-code distractors (артикул, штрихкод, SKU, код товара) so they are not read as INN.
- Added an independent hand-written corpus of real Russian forms with its own metrics report.
