#!/usr/bin/env python3
"""One-command public demo — synthetic needle corpus, no key, no network.

Plants 9 contradiction needles (~80,000 characters apart) in an
800,727-character synthetic sales corpus, runs the deterministic layer,
and shows the citation verifier dropping a fabricated quote. This is the
same needle corpus behind the shipped needle-bench artifact; the private
sales corpus behind the 835,617-token live run is not included.
"""
import sys
sys.path.insert(0, ".")
from auditor import deterministic_checks, verify_quotes
from needle_bench import build_corpus, NEEDLES

corpus, positions = build_corpus()
print(f"Synthetic corpus : {len(corpus):,} characters")
print(f"Planted needles  : {len(NEEDLES)} across 6 contradiction classes, "
      f"~80,000 chars apart")
for kind, pos in positions:
    print(f"  needle @ {pos:>7,}  {kind}")

findings = deterministic_checks(corpus)
classes = sorted({f["type"] for f in findings})
print(f"\nDeterministic layer found {len(findings)} findings, "
      f"{len(classes)}/6 classes:")
for f in findings:
    print(f"  [{f['type']}] {f.get('value', '')}")

# The verifier is the product: a fabricated quote never reaches a report.
kept, dropped = verify_quotes(
    [{"quote_a": "Rp750rb", "quote_b": "opt-out"},
     {"quote_a": "this quote was never in the corpus", "quote_b": ""}],
    corpus)
print(f"\nCitation verifier: kept {len(kept)}, dropped {dropped} "
      f"(fabricated quote rejected)")

assert len(classes) == 6, classes
assert dropped == 1
print("\nDEMO OK — 6/6 needle classes, verifier rejects unverifiable quotes.")
print("Live run on the real corpus: 835,617 prompt tokens, 5 findings, "
      "5/5 citations verified (artifacts/live-run-2026-12-12.json).")
