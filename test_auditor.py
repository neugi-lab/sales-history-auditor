import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from auditor import pack, deterministic_checks, build_prompt, verify_quotes

# synthetic corpus: planted contradictions far apart
filler = ("catatan tick rutin tanpa temuan. " * 4000)  # ~128k chars between halves
doc = ("Harga terkunci Landing Rp990rb. Prospek A opt-out \"Stop\" 30 Nov.\n"
       + filler +
       "\nDraf baru: tawarkan Rp750rb saja, dijamin ranking 1. "
       "Follow-up kedua ke Prospek A terkirim.\n")
_p = os.path.join(tempfile.mkdtemp(), "synth_sales.md")
open(_p, "w").write(doc)
corpus, manifest = pack([_p])
assert manifest[0]["bytes"] == len(doc.encode())
findings = deterministic_checks(corpus)
types = {f["type"] for f in findings}
assert "price_outside_locked_set" in types, types
assert "promise_risk" in types, types
prompt = build_prompt(corpus)
assert "Rp990rb" in prompt and len(prompt) > len(corpus)
kept, dropped = verify_quotes(
    [{"quote_a": "Rp750rb", "quote_b": "opt-out"},
     {"quote_a": "kutipan karangan tidak ada", "quote_b": ""}], corpus)
assert len(kept) == 1 and dropped == 1, (kept, dropped)
# regression: internal competitor intel + guardrail opt-out wording must NOT flag
clean = ("angka kompetitor (lantai Rp349-950rb dll) TIDAK dikutip ke prospek "
         "— pegangan internal saja. Kalau opt-out: tidak ada kirim lagi, "
         "tahan semua follow-up kedua.")
assert deterministic_checks(clean) == [], deterministic_checks(clean)
# ...while a real send after opt-out still flags
dirty = 'Prospek A opt-out "Stop". Besoknya follow-up kedua terkirim.'
assert any(f["type"] == "send_after_optout_risk"
           for f in deterministic_checks(dirty))
# regression: maintenance scope conflict flags even when the previous
# sentence contains "tidak"; negated canonical wording alone must not flag
scope = ("tidak ada kirim. Keputusan lama: maintenance sudah termasuk "
         "domain dan hosting selamanya. Template terkoreksi: jangan "
         "tulis maintenance termasuk domain dan hosting.")
assert any(f["type"] == "price_scope_conflict"
           for f in deterministic_checks(scope)), deterministic_checks(scope)
canonical = ("Maintenance TIDAK diklaim termasuk domain dan hosting. "
             "Template terkoreksi: jangan tulis maintenance termasuk "
             "domain dan hosting.")
assert not any(f["type"] == "price_scope_conflict"
               for f in deterministic_checks(canonical)), \
    deterministic_checks(canonical)
print("ALL TESTS PASS", len(findings), "deterministic findings, corpus", len(corpus), "chars")
