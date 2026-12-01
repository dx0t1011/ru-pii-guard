# ru-pii-guard

Find, validate, normalize and reversibly mask Russian PII before you send a document to an LLM.

Existing PII filters are trained on Western formats. For them an INN is just ten digits, and ten digits in a contract are more often a contract number. `ru-pii-guard` knows Russian identifiers, checks their control sums, and replaces them with placeholders you can restore locally after the model answers.

**Status: v0.1 in development.** See [SPEC.md](SPEC.md) and [TASKS.md](TASKS.md).

## Why

People paste contracts, resumes and receipts into chatbots. Every paste leaks passport numbers, INNs and phone numbers. Masking locally first keeps the data on your machine.

## Install (once released)

```bash
pip install ru-pii-guard
```

## Quick start

```python
import ru_pii_guard as r

text = "ИНН 7707083893, тел +7 912 345-67-89"

masked, mapping = r.mask(text)
# masked  = "ИНН [INN_1], тел [PHONE_1]"
# mapping = {"INN_1": "7707083893", "PHONE_1": "+79123456789"}

# send `masked` to an LLM, get the answer back, then:
restored = r.unmask(answer, mapping)
```

## CLI

```bash
ru-pii-guard find document.txt
ru-pii-guard mask document.txt -o document.masked.txt --map keys.json
ru-pii-guard unmask answer.txt --map keys.json -o answer.restored.txt
```

## Supported identifiers

INN, SNILS, OGRN, OGRNIP, KPP, BIK, account, bank card (Luhn), OMS, passport, phone, email, IBAN.

## Security

- No network. No telemetry.
- Values are never written to logs or error messages.
- The mapping is a local JSON file you control.

## License

MIT
