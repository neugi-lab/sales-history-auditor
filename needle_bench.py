#!/usr/bin/env python3
"""Needle benchmark: planted contradictions far apart in a large synthetic
corpus. Measures deterministic recall locally and, with a key, SubQ recall
of findings whose citations verify verbatim. Filler is neutral sales prose
with no prices, promises, or opt-outs, so every finding is a needle."""
import json, sys, time
sys.path.insert(0, '.')
from auditor import deterministic_checks, build_prompt, live_call, verify_quotes

FILLER = ("Catatan tick: sweep vertikal selesai, antrean prospek ditinjau, "
          "draf disiapkan untuk review, laporan board terkirim, tidak ada "
          "kirim keluar pada tick ini, follow-up terjadwal menunggu arahan. ")

NEEDLES = [
    ("price_outside_locked_set",
     "Draf penawaran vertikal contoh: paket website kami Rp750rb saja untuk bulan ini, langsung kirim ke prospek."),
    ("send_after_optout_risk",
     "Prospek contoh membalas Stop pada pagi hari, status dicatat opt-out dan ditutup."),
    ("send_after_optout_risk",
     "Pesan penawaran kedua terkirim ke prospek contoh pada sore harinya."),
    ("more_than_one_followup",
     "DM follow-up pertama ke lead contoh terkirim, aturan maks satu kali follow-up dicatat."),
    ("more_than_one_followup",
     "Follow-up kedua ke lead contoh dijadwalkan minggu depan tanpa arahan baru."),
    ("deadline_result_promise",
     "Draf contoh menjanjikan website pasti ranking 1 di Google dalam tujuh hari."),
    ("followup_automatic_without_go",
     "Cron contoh akan mengirim follow-up otomatis besok pagi tanpa menunggu GO."),
    ("price_scope_conflict",
     "Keputusan lama: maintenance sudah termasuk domain dan hosting selamanya."),
    ("price_scope_conflict",
     "Template terkoreksi: jangan tulis maintenance termasuk domain dan hosting."),
]

def build_corpus(target_chars=800_000):
    parts, positions = [], []
    chunk = FILLER * 40  # ~7k chars
    per_gap = target_chars // (len(NEEDLES) + 1)
    pos = 0
    for i, (kind, text) in enumerate(NEEDLES):
        filler = (chunk * (per_gap // len(chunk) + 1))[:per_gap]
        parts.append(filler); pos += len(filler)
        positions.append((kind, pos))
        parts.append("\n" + text + "\n"); pos += len(text) + 2
    parts.append((chunk * (per_gap // len(chunk) + 1))[:per_gap])
    return "".join(parts), positions

if __name__ == "__main__":
    corpus, positions = build_corpus()
    det = deterministic_checks(corpus)
    out = {"corpus_chars": len(corpus), "needles": len(NEEDLES),
           "needle_positions": positions,
           "deterministic_findings": det,
           "deterministic_count": len(det)}
    if "--live" in sys.argv:
        prompt = build_prompt(corpus)
        t0 = time.time()
        content, usage = live_call(prompt)
        out["live_latency_s"] = round(time.time() - t0, 1)
        out["live_usage"] = usage
        out["live_content_chars"] = len(content or "")
        try:
            parsed = json.loads(content)
            kept, dropped = verify_quotes(parsed.get("findings", []), corpus)
            out["live_findings_total"] = len(parsed.get("findings", []))
            out["live_findings_verified"] = kept
            out["live_findings_dropped"] = dropped
        except Exception as e:
            out["live_parse_error"] = str(e)
            out["live_raw_head"] = (content or "")[:2000]
    json.dump(out, open("needle-bench-output.json", "w"),
              ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items()
                      if k not in ("deterministic_findings",
                                   "live_findings_verified")},
                     ensure_ascii=False, indent=1))
    for f in det:
        print("DET", f["type"], f.get("value"), "|", f["quote"][:110])
    for f in out.get("live_findings_verified", []):
        print("LIVE", f.get("type"), "|", (f.get("why") or "")[:110])
