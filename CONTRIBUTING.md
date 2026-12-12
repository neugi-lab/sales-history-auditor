# Contributing

Thanks for helping improve this auditor.

## Ground rules

- Reproducibility first: every published number must trace to a raw
  artifact in this repo or to an offline command anyone can rerun.
- Honest scope: label synthetic, live, dry-run, and reported results
  separately. Never round a partial score up.
- No secrets, private corpora, home paths, or personal data in commits,
  issues, or test fixtures. API keys come from the environment only.
- Standard library only for demo and tests, so `python3 demo.py`
  works anywhere with Python 3.10+.

## Before opening a pull request

1. Run the offline demo and the test suite shown in the README.
2. If you change scoring or verification, add a regression test.
3. Update the README numbers only with the artifact that proves them.

## Reporting a wrong finding

Open an issue with the finding, both quoted halves, and the file and
line positions. Quote-level evidence is the whole point of this tool.
