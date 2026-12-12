# Verification — final package, 12 Dec 2026

Built from `sales-history-auditor` v3 bundle. No new live run, nothing
published, posted, or submitted.

## Checks run on a clean copy of this folder

- `python3 demo.py` → exit 0, `DEMO OK — 6/6 needle classes, verifier
  rejects unverifiable quotes.` (800,727-char synthetic corpus, 9 needles)
- `python3 test_auditor.py` → `ALL TESTS PASS`
- `python3 needle_bench.py` → exit 0, `deterministic_count: 6`,
  `corpus_chars: 800727`; writes `needle-bench-output.json` (gitignored),
  never overwrites the shipped artifact
- Secret scan (key/token/bearer patterns, phone numbers, home paths,
  internal ids, prospect/sender handles) → clean; only the env var name
  `SUBQ_API_KEY` appears, no values
- `demo-video.mp4` ffprobe: h264 1280x720 30fps + aac, duration 75.000 s,
  781,203 bytes, faststart (moov before mdat); frame at 1 s shows
  835,617; frame at 70 s shows end card with contest tags
- X main post 279 chars, alt 250, thread reply 215 — all include
  @subquadratic #BuiltWithSavant #contest (main + alt)

## Changes vs v3 bundle (logic untouched)

- Added: README.md (judge-facing), LICENSE (MIT, NeuGI), demo.py
  (one-command synthetic proof), SUBMISSION.md, X-POST.md (with tag),
  VIDEO-SCRIPT.md, demo-video.mp4, .gitignore, this file, MANIFEST.sha256
- auditor.py: docstring/comments scrubbed of internal references;
  key-file fallback removed (env `SUBQ_API_KEY` only). No logic change —
  diff vs v3 is comments/docstring plus that fallback.
- needle_bench.py: output renamed so re-runs cannot overwrite the
  shipped artifact (that overwrite is how the live needle artifact was
  lost — see below).
- test_auditor.py: tempfile instead of a fixed /tmp path.
- artifacts/: two account identifiers inside quotes replaced with
  `[prospect]` / `[sender account]`; all numbers unchanged. Private
  corpus not included anywhere.

## Known gaps (disclosed in README, not hidden)

1. Only 5 findings on the real corpus — high precision, no recall claim.
2. Private corpus cannot be re-run by third parties; synthetic needle
   corpus is the reproducible proof.
3. Retry variance: 2/4 citations verified vs 5/5 on the final run.
4. A live needle run (233,786 prompt tokens, 6/6) was reported during
   development but its raw artifact was overwritten by a later
   deterministic bench run; the shipped needle artifact contains only
   deterministic results, so the package claims only deterministic 6/6.
5. Video is captioned slides from real numbers/output, silent track —
   no voiceover recording yet.
6. Repo URL placeholder in SUBMISSION.md / X-POST.md until published.
