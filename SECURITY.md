# Security

## Handling your corpus and key

- The live audit sends your whole corpus to the SubQ API in one
  request. Send only data you are allowed to send.
- The API key is read from the `SUBQ_API_KEY` environment variable.
  It is never printed, stored, or committed by this code.
- Secret-pattern scanning and redaction reduce accidental exposure,
  but they are a safety net, not a guarantee. Review sensitive
  corpora before a live run.

## Reporting a vulnerability

Please open a GitHub issue without including any real credential or
private corpus text. Describe the pattern or code path instead. If a
credential was ever committed anywhere, rotate it first, then report.
