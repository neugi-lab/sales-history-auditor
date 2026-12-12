# Sales History Auditor

![Sales History Auditor](docs/assets/hero.png)


[![CI](https://github.com/neugi-lab/sales-history-auditor/actions/workflows/ci.yml/badge.svg)](https://github.com/neugi-lab/sales-history-auditor/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-black.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-black.svg)](https://www.python.org/)
[![SubQ Savant](https://img.shields.io/badge/SubQ-Savant-black.svg)](https://subq.ai/contextmax)
[![Long context](https://img.shields.io/badge/long%20context-835%2C617%20tokens%20%C2%B7%205%2F5%20citations-black.svg)](#)

[![Demo video poster](docs/demo-poster.jpg)](demo-video.mp4)

**[Watch the demo video](demo-video.mp4)** · [NeuGI](https://neugi.com) · Built for the [SubQ Contextmaxxing](https://subq.ai/contextmax) contest

> **Requirements:** Python 3.10+, standard library only for the offline demo and tests. No install step. A SubQ API key is needed only for a live run on your own corpus, and it is read from the environment, never stored in this repo.


**835,617 prompt tokens. One context. Five contradictions, five verbatim
citations verified 5/5.**

An auditor that packs an entire sales operation's document history into a
single SubQ Savant 1.4 context and finds contradictions whose two halves
were written weeks apart, then refuses to report any finding it cannot
prove with an exact quote from the corpus.

Built for the SubQ Contextmaxxing contest, Document Intelligence track,
by NeuGI (neugi.com).

## Try the proof first (one command, no key, no network)

```bash
python3 demo.py
```

This rebuilds the synthetic needle corpus from code (800,727 characters,
9 planted contradiction needles ~80,000 characters apart, 6 classes),
runs the deterministic layer over it, and shows the citation verifier
rejecting a fabricated quote. Expected ending:

```
DEMO OK — 6/6 needle classes, verifier rejects unverifiable quotes.
```

Full regression suite:

```bash
python3 test_auditor.py && python3 needle_bench.py
```

## The problem

A sales operation accumulates months of operational documents: price
lists, outreach drafts, follow-up rules, board reports, playbooks. The
dangerous contradictions live *between* documents, not inside one: an old
package price still quoted in a draft after prices were locked, a
follow-up scheduled after the one-follow-up rule was set, a scope claim a
later template banned. No single document is wrong on its own; the pair
is. Keyword search finds mentions, not contradictions. Chunked retrieval
(RAG) breaks exactly the long-range pairs that matter, because the two
halves land in different chunks and are never reasoned over together.

## Why long context is the core, not a feature

The auditor packs the whole sales history into ONE SubQ context and asks
for contradictions whose halves may be hundreds of thousands of tokens
apart. A small-context model cannot do this job at any quality: it would
have to guess which chunks to compare, and the pairs it never compares
are precisely the failures this tool exists to catch.

Two layers:

1. **Deterministic floor** (local, no model): price outside the locked
   set, send after opt-out, second follow-up, automatic send without
   approval, maintenance scope conflict, deadline/result promises.
   Findings are classified by document type (a price in competitor
   research is intel; the same price in a draft can reach a prospect).
2. **Model layer** (SubQ Savant 1.4): reasons over the entire corpus at
   once for cross-document contradictions the rules cannot express.

Every model finding must quote the corpus verbatim twice (both halves of
the contradiction). A local verifier drops any finding whose quotes are
not exact substrings of the corpus, so hallucinated citations cannot
survive into the report. Secret-like lines are redacted before any live
call (24 lines in the live run), and the API key is read from the
environment and never printed.

## Official numbers (one version, from raw run artifacts)

| Run | Prompt tokens | Total tokens | Findings | Citations verified |
|---|---|---|---|---|
| Live, real corpus (760 docs, 2,384,957 chars after redacting 24 secret-like lines) | 835,617 | 861,649 | 5 | 5/5, dropped 0 |
| Retry, same corpus | 835,596 | 848,947 | 4 | 2/4, dropped 2 |
| Needle bench, synthetic (800,727 chars, 9 needles, 6 classes) |, (deterministic) |, | 6 | 6/6 classes |

Raw artifacts: `artifacts/live-run-2026-12-12.json`,
`artifacts/live-run-retry-2026-12-12.json`,
`artifacts/needle-bench-2026-12-12.json`. Two account identifiers inside
quotes were replaced with `[prospect]` / `[sender account]` for
publication; no numbers were changed.

Live run detail: HTTP 200, model `subq-savant-1.4`, completion 26,032
tokens (25,629 reasoning), latency 483.57 s, `finish_reason` stop,
streaming, `max_tokens` 100,000, `reasoning_effort` low. The five
verified findings: legacy packages outside the locked price set;
maintenance scope conflict; an old automatic follow-up schedule; a
second-follow-up risk; a 14-day warranty line against the no-promise
rule.

The retry verifying only 2/4 is a feature demonstration, not a failure
to hide: unverifiable quotes never reach the report. That rejection is
the product, an audit you can trust because it shows its evidence, or
stays silent.

Parameter lesson, proven the hard way: SubQ reasoning cannot be disabled
and counts toward `max_tokens`. Default `reasoning_effort` high with
`max_tokens` 32,000 produced an empty answer (32,000 reasoning tokens,
`finish_reason` length). Streaming + `reasoning_effort` low +
`max_tokens` 100,000 is the working configuration, and it is what
`auditor.py` ships.

## Run it on your own documents

```bash
# Deterministic layer only (no key): packs, redacts, checks, writes prompt.txt
python3 auditor.py path/to/doc1.md path/to/doc2.md

# Full live audit with your own SubQ key (never printed)
SUBQ_API_KEY=... python3 auditor.py path/to/*.md
```

Optional env: `SUBQ_BASE_URL`, `SUBQ_MODEL` (gateway routes use a
different model id, e.g. `subquadratic/subq-savant-1.4`).

## Files

| File | What it is |
|---|---|
| `demo.py` | One-command synthetic needle proof (start here) |
| `auditor.py` | Packing, redaction, deterministic checks, Savant call, quote verifier |
| `needle_bench.py` | Needle corpus builder + bench (`--live` for the model run) |
| `test_auditor.py` | Regression suite on synthetic corpora |
| `artifacts/` | Raw run artifacts behind every number above |
| `demo-video.mp4` | 75-second demo video |

## Honest limits

- The private sales corpus is not in this repo; only the raw run
  artifacts ship, so the live numbers are auditable but the exact corpus
  cannot be re-run by third parties. The synthetic needle corpus is
  fully reproducible from code, and `auditor.py` runs on any documents
  you point it at.
- Five findings is a small, high-precision result, not a recall claim.
  One live run is one sample: the retry verified 2/4 citations, the
  final run 5/5. Citation verification bounds the damage, but recall
  across runs is not yet characterised.
- Deterministic precision at scale is imperfect: on the real corpus the
  price check fires thousands of times, mostly competitor intelligence
  rather than draft quotes. Document-type classification separates most
  of it; the deterministic layer is a floor, not the verdict.
- A live needle run (233,786 prompt tokens, 6/6 verified) was reported
  during development, but its raw artifact was overwritten by a later
  deterministic bench run and is **not** in this repo. We therefore
  claim only the deterministic 6/6 you can reproduce yourself.
- Bundle verification on 12 Dec 2026 caught and fixed a real regression:
  a negation guard suppressed the maintenance scope-conflict needle
  (deterministic recall 5/6 from the shipped code). Fixed by scoping
  negation to the governing words, regression tests added, recall back
  to 6/6, that history is why `test_auditor.py` exists.

## License

MIT, see `LICENSE`. Copyright (c) 2026 NeuGI.

## Evidence, visualised

![Sales History Auditor evidence](docs/assets/evidence.png)

![Sales History Auditor pipeline](docs/assets/flow.svg)

Product mark: [logo.svg](docs/assets/logo.svg) · [logo.png](docs/assets/logo.png) · [social preview](docs/assets/social-preview.png)

## Pipeline at a glance

```mermaid
flowchart LR
    A["Sales documents"] --> B["Assemble and redact or scan"]
    B --> C["One Savant context"]
    C --> D["Verbatim citation verifier"]
    D --> E["Verified findings"]
```

## Sibling NeuGI auditors

- [Continuity Auditor](https://github.com/neugi-lab/continuity-auditor): 1,176,021 tokens, 40/40 planted findings, 0 false positives.
- [Squad Brain Audit](https://github.com/neugi-lab/squad-brain-audit): 1,240,892 tokens, canaries 3/3, quote-verified contradictions.
- [Sales History Auditor](https://github.com/neugi-lab/sales-history-auditor): 835,617 tokens, 5 findings, 5/5 citations verified.


## Contributing

Issues and pull requests are welcome. Please keep claims reproducible:
new numbers need a raw artifact or an offline command that regenerates
them. See [CONTRIBUTING.md](CONTRIBUTING.md) and
[SECURITY.md](SECURITY.md). Release history is in
[CHANGELOG.md](CHANGELOG.md).

## Citation

If you use this work, cite the repository:
`https://github.com/neugi-lab/sales-history-auditor` (NeuGI, 2026, MIT).
