# Legal notes / Правовая информация

> This is not legal advice. It records what the software does and does not do, so users and the author can reason about their own obligations. Laws change; check the current text before relying on anything here.

## What the package does

`ru-pii-guard` is a local Python library and CLI. It reads text that the caller already has, finds Russian identifiers with regular expressions and check digits, and replaces them with placeholders. It can restore the placeholders from a mapping file the caller controls.

## What the package does **not** do

- It does not access, collect, scrape or download personal data. There is no network code.
- It does not store personal data. The only output that can contain identifiers is a mapping file the caller explicitly asks for and keeps locally.
- It does not transmit personal data anywhere.
- It does not connect to government systems, registries or databases.
- It is not a service: there is no server, account, telemetry or database.

## Russian law that users should consider

- **152-ФЗ «О персональных данных».** Anonymisation (обезличивание) is itself a form of processing and needs a lawful basis. Masking identifiers in a text is a technical protection measure; it is not automatically statutory anonymisation under 152-ФЗ, and the operator remains responsible for the processing.
- **ст. 272.1 УК РФ** (introduced by 421-ФЗ of 30.11.2024). Criminal liability applies to unlawful use, transfer, collection or storage of computer information containing personal data obtained through unauthorised access or another unlawful route, and to running resources intended for unlawful storage or distribution of such data. This package does the opposite: it helps reduce exposure before text leaves the machine.
- **ст. 13.11 КоАП РФ.** Administrative liability applies to processing personal data without a legal ground or for incompatible purposes. The author of a library is not the operator of the user's data; the user who processes data decides the purposes and means.
- **Cross-border transfer.** Sending masked text to a foreign LLM may still be a cross-border transfer of personal data if the text remains personal data. That decision and its consequences belong to the operator, not to this library.
- **Government data.** The package has no access to government systems. If you obtained data through official access, your agency's rules and your own authority still apply.

## Data in this repository

Every identifier in tests, examples and benchmark corpora is fictitious (`example.ru`, `example.org`, `+7 912 345-67-89`, passport `45 12 345678`) or an openly published legal-entity requisite. No real person's personal data is included.

## Author's position

The author publishes a defensive, local, open-source tool under the MIT licence "as is", without warranty. The author is not an operator of any user's personal data, does not receive it, and cannot control how the tool is used. If you need legal certainty for a specific processing operation, consult a lawyer.
