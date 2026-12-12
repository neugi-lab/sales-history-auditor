# Contest submission — Sales History Auditor

Status: prepared, NOT submitted. Publication, posting, and submission are
gated by the project owner. Deadline 16 Dec 2026, 14:59 WIB.

## Entry fields (copy-ready)

**Title:** Sales History Auditor — 835,617 tokens of sales history in one
context, every finding proven verbatim

**Category:** Document Intelligence

**One-liner:** Packs an entire sales operation's document history into a
single SubQ Savant 1.4 context, finds contradictions whose two halves
were written weeks apart, and drops any finding it cannot prove with an
exact quote from the corpus.

**Problem:** Sales operations accumulate months of price lists, outreach
drafts, follow-up rules, and playbooks. The dangerous contradictions
live between documents: an old package price still quoted after prices
were locked, a follow-up scheduled after the one-follow-up rule, a scope
claim a later template banned. Keyword search finds mentions, not
contradictions. Chunked retrieval (RAG) structurally breaks the
long-range pairs that matter — the two halves land in different chunks
and are never reasoned over together.

**How it uses Savant / long context:** The whole history (760 documents,
2,384,957 characters after redacting 24 secret-like lines) goes into ONE
`subq-savant-1.4` prompt — 835,617 prompt tokens, 861,649 total. A
deterministic local layer runs first as a floor (locked-price, opt-out,
second follow-up, automatic send, scope conflict, promise checks,
classified by document type). The model layer then reasons over the
entire corpus at once. Every model finding must quote the corpus
verbatim twice; a local verifier drops findings whose quotes are not
exact substrings. Working configuration, learned the hard way:
streaming, `reasoning_effort` low, `max_tokens` 100,000 (reasoning
counts toward the cap; the default burned 32,000 tokens and returned
empty).

**Results (from raw artifacts in `artifacts/`):**

- Live run, real corpus: 835,617 prompt tokens, 5 findings, citations
  verified 5/5, dropped 0, HTTP 200, latency 483.57 s.
- Retry, same corpus: 835,596 prompt tokens, 4 findings, verified 2,
  dropped 2 — unverifiable quotes never reached the report.
- Synthetic needle bench, reproducible from code in one command
  (`python3 demo.py`): 800,727 characters, 9 needles ~80,000 characters
  apart, 6/6 contradiction classes.

**Why it could not be built on a small context:** the contradiction
pairs sit hundreds of thousands of tokens apart. Any chunking strategy
must guess which chunks to compare, and the pairs it never compares are
exactly the failures this tool exists to catch.

**Links (fill at publish time):**

- Repo: https://github.com/neugi-lab/sales-history-auditor
- Demo video: `demo-video.mp4` in repo (75 s)
- X post: see `X-POST.md` (not yet posted)

## Honest limits (also in README)

Private corpus not included (artifacts only; synthetic needle corpus
fully reproducible). Five findings is high precision, not a recall
claim; retry variance 2/4 vs 5/5 is disclosed, not hidden. A reported
live needle run's raw artifact was overwritten and is not claimed.

## Pre-submit checklist (owner-gated)

- [x] Create public repo under neugi-lab, push this folder
- [x] Fill repo URL above and in X-POST.md
- [ ] Post X-POST.md main post with demo-video.mp4 attached
- [ ] Submit entry form before 16 Dec 2026, 14:59 WIB
