# Demo video script — Sales History Auditor (75 s)

File: `demo-video.mp4` (1280x720, captions burned in, silent track —
read the voice lines over it or post as-is; every number is on screen).
Rule: big numbers in the first second, real artifacts only, no private
corpus content, no faked live wait (the 483.57 s latency is shown as a
number, not simulated).

| Time | On screen | Voice / caption |
|---|---|---|
| 0:00-0:06 | **835,617** prompt tokens. One context. 5 contradictions, 5/5 citations verified. | "Eight hundred thirty-five thousand tokens of sales history. One context. Five contradictions nobody caught — every citation proven verbatim." |
| 0:06-0:16 | Problem: price list vs draft, rule vs schedule — pairs written weeks apart | "Months of price lists, drafts and follow-up rules. The dangerous errors live between documents. Search finds mentions. It never finds the pair." |
| 0:16-0:28 | Chunked retrieval diagram vs one context | "Chunked retrieval never compares the two halves. So we stopped chunking: the whole history goes into one SubQ Savant context." |
| 0:28-0:42 | `python3 demo.py` output: 800,727 chars, 9 needles, 6/6 classes | "Proof you can run: nine planted contradictions, eighty thousand characters apart. Six of six classes found, one command, no key." |
| 0:42-0:54 | Verifier: retry run 4 offered, 2 verified, 2 dropped | "Every finding must quote the corpus verbatim — or the verifier drops it. On the retry run, two quotes were not exact. They never reached the report. That rejection is the product." |
| 0:54-1:06 | The five verified findings, listed | "Legacy prices outside the locked set. A maintenance scope conflict. An automatic follow-up. A second follow-up. A warranty line against the no-promise rule." |
| 1:06-1:15 | End card: Sales History Auditor, NeuGI, @subquadratic #BuiltWithSavant #contest | "Sales History Auditor. Long context is not the feature — it is the only way the two halves ever meet. Built with Savant." |

Production notes: frames rendered from the shipped numbers and the real
`demo.py` output; artifact JSON values match `artifacts/` exactly.
