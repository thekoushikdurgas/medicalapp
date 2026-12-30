# Localization

## Languages

Initial localization readiness: English and Bengali.

## Implementation rules

- Keep user-visible strings in translation resources, not scattered inline.
- Use stable translation keys.
- Use locale-aware date, number and currency formatting.
- Preserve canonical numeric values in APIs; formatting is presentation-only.
- Avoid concatenating sentence fragments that cannot be translated naturally.
- Support Bengali font rendering and line wrapping.
- Ensure tables, buttons and navigation remain usable with longer translated labels.

## Domain terminology

Maintain a reviewed glossary for medicine, batch, expiry, invoice, challan, credit note, advance and ledger terminology. Financial/legal labels should be reviewed by a qualified bilingual domain reviewer before release.
