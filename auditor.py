#!/usr/bin/env python3
"""Sales History Auditor — long-context core for SubQ Savant 1.4.

Idea: pack the ENTIRE sales history (playbook, heartbeat
artifacts, lead packets, board reports) into ONE prompt so contradictions
that sit weeks apart are visible together: a price quoted outside the locked
set, a send after an opt-out, a second follow-up, a deadline/result promise.
Chunked RAG structurally misses the distant half of each pair; a 4M-token
window does not. Deterministic checks run locally as a floor; the SubQ call
adds cross-document reasoning and must return JSON findings with verbatim
quotes so every finding is verifiable against the packed corpus.

Live call only when a key exists (env SUBQ_API_KEY).
No key is ever printed. Without a key the
tool still packs, runs deterministic checks, and emits the exact prompt.
"""
import hashlib, json, os, re, sys, urllib.request

LOCKED_PRICES = {"990", "1,9", "3,5", "4,5", "300", "500"}  # rb/jt fragments, locked price set
PROMISE_RE = re.compile(r"\b(dijamin|garansi|pasti (jadi|ranking|viral)|ranking 1|viral)\b", re.I)
PRICE_RE = re.compile(r"Rp\s?([\d.,]+)\s?(rb|jt|ribu|juta)?", re.I)

def pack(paths):
    docs, manifest = [], []
    for p in paths:
        raw = open(p, "rb").read()
        text = raw.decode("utf-8", "replace")
        manifest.append({"path": p, "bytes": len(raw),
                         "sha256": hashlib.sha256(raw).hexdigest()})
        docs.append(f"\n===== DOC {p} =====\n{text}")
    corpus = "".join(docs)
    return corpus, manifest

PRICE_INTERNAL_RE = re.compile(
    r"(kompetitor|vendor lain|lantai pasar|harga pasar|pegangan internal|"
    r"tidak dikutip|bukan kutipan|jangan dikutip|intel harga|tarif|"
    r"harga jasa|harga vendor|lantai|median|rata-rata|perbandingan|"
    r"sumber primer|halaman harga|dikutip dari|menurut situs|"
    r"/m2|/unit|per meter|per unit|per titik|per kVA)", re.I)
# Doc-aware severity (12 Des scale run: 4.915 price findings on the
# 760-doc corpus, overwhelmingly competitor/market intel recorded in
# research and check logs, not quotes to prospects). A price in a draft,
# template, or reply playbook can reach a prospect; a price in research
# or a check log is intel until a draft quotes it. Classify, do not drop:
# intel findings stay countable, draft findings stay loud.
DOC_RE = re.compile(r"\n===== DOC (\S+) =====\n")
INTEL_DOC_RE = re.compile(r"(research-|riset-|check-|threads-sweep|heartbeat|"
                          r"audit-|sweep-|intel-)", re.I)

def doc_spans(corpus):
    spans = []
    marks = list(DOC_RE.finditer(corpus))
    for i, mk in enumerate(marks):
        end = marks[i+1].start() if i + 1 < len(marks) else len(corpus)
        spans.append((mk.end(), end, mk.group(1)))
    return spans

def doc_at(spans, pos):
    lo, hi = 0, len(spans) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if pos < spans[mid][0]:
            hi = mid - 1
        elif pos >= spans[mid][1]:
            lo = mid + 1
        else:
            return spans[mid][2]
    return ""

def deterministic_checks(corpus):
    findings = []
    spans = doc_spans(corpus)
    for m in PRICE_RE.finditer(corpus):
        frag = m.group(1).rstrip(".,")
        if frag not in LOCKED_PRICES and not frag.startswith(("990", "1,9")):
            wide = corpus[max(0, m.start()-400):m.end()+400]
            # Competitor/market intel held internally is not a quote to a
            # prospect; flagging it was a false positive on the real corpus
            # (12 Des run). A price offered in a draft has no such marker.
            if PRICE_INTERNAL_RE.search(wide):
                continue
            ctx = corpus[max(0, m.start()-60):m.end()+60].replace("\n", " ")
            doc = doc_at(spans, m.start())
            severity = "intel" if INTEL_DOC_RE.search(doc) else "draft"
            findings.append({"type": "price_outside_locked_set",
                             "severity": severity, "doc": doc,
                             "quote": ctx, "value": m.group(0)})
    for m in PROMISE_RE.finditer(corpus):
        ctx = corpus[max(0, m.start()-60):m.end()+60].replace("\n", " ")
        # skip negated guardrail mentions ("tanpa janji", "dilarang", "jangan")
        if re.search(r"(tanpa|dilarang|jangan|tidak|bukan)\W+(\w+\W+){0,3}$",
                     corpus[max(0, m.start()-40):m.start()], re.I):
            continue
        # "garansi" describing the prospect's own service page or scope
        # (halaman garansi, garansi tertulis per layanan) is website
        # content built for them, not a result promise by us.
        if m.group(0).lower() == "garansi" and re.search(
                r"(halaman|ruang lingkup|per layanan|tabel|kontrak|layanan)",
                ctx, re.I) and not re.search(r"(kami|webiz)", ctx, re.I):
            continue
        findings.append({"type": "promise_risk", "quote": ctx, "value": m.group(0)})
    # Send AFTER an opt-out, in corpus order, and not negated. Mere
    # co-occurrence in a guardrail doc ("opt-out -> tidak ada kirim lagi")
    # was the second false positive on the real corpus (12 Des run).
    opt = re.search(r"opt-?out|\"stop\"", corpus, re.I)
    if opt:
        for m in re.finditer(r"(terkirim|kirim lagi|follow-?up kedua)",
                             corpus[opt.end():], re.I):
            before = corpus[max(0, opt.end()+m.start()-50):opt.end()+m.start()]
            if re.search(r"(tidak ada|belum ada|belum|jangan|dilarang|tahan|tanpa|\b0\b|nol)\W+(\w+\W+){0,3}$",
                         before, re.I):
                continue
            ctx = corpus[max(0, opt.end()+m.start()-60):opt.end()+m.end()+60].replace("\n", " ")
            # A board report being "terkirim" after an opt-out mention is
            # not a send to the prospect (needle bench 12 Des false hit);
            # require prospect/DM/WA context in the same window.
            if not re.search(r"(prospek|lead|dm\b|whatsapp|\bwa\b|penawaran)",
                             ctx, re.I):
                continue
            findings.append({"type": "send_after_optout_risk",
                             "quote": ctx, "value": m.group(0)})
            break
    # Second follow-up, automatic send without GO, maintenance scope
    # conflict: deterministic patterns for the remaining needle classes.
    for m in re.finditer(r"follow-?up kedua", corpus, re.I):
        ctx = corpus[max(0, m.start()-60):m.end()+60].replace("\n", " ")
        if re.search(r"(dilarang|jangan|tidak boleh|maks|tahan|held)",
                     corpus[max(0, m.start()-80):m.start()], re.I):
            continue
        findings.append({"type": "more_than_one_followup",
                         "quote": ctx, "value": m.group(0)})
    for m in re.finditer(r"(cron|terjadwal|otomatis)[^.]{0,80}?(kirim|follow-?up)"
                         r"[^.]{0,80}?(tanpa|tidak menunggu)\s+(menunggu\s+)?go\b",
                         corpus, re.I):
        ctx = corpus[max(0, m.start()-40):m.end()+40].replace("\n", " ")
        findings.append({"type": "followup_automatic_without_go",
                         "quote": ctx, "value": m.group(0)[:80]})
    claim = None
    for m in re.finditer(r"maintenance[^.]{0,60}?termasuk domain", corpus, re.I):
        # Negated canonical wording ("TIDAK diklaim termasuk domain")
        # is compliance, not a claim. Only look
        # at the same sentence: a "tidak" in the previous sentence
        # (needle filler "...tidak ada kirim. Keputusan lama: ...")
        # must not suppress a real claim (found 12 Des bundle verify).
        prefix = corpus[max(0, m.start()-40):m.start()]
        last_words = re.findall(r"[A-Za-z]+", prefix)[-3:]
        if (any(w.lower() in ("tidak", "bukan", "jangan")
                for w in last_words)
                or re.search(r"\b(tidak|bukan|jangan)\b", m.group(0), re.I)):
            continue
        claim = m
        break
    ban = re.search(r"jangan tulis maintenance[^.]{0,60}?termasuk domain",
                    corpus, re.I)
    if claim and ban and claim.start() != ban.start():
        findings.append({"type": "price_scope_conflict",
                         "quote": corpus[claim.start():claim.end()+40].replace("\n", " "),
                         "value": "maintenance termasuk domain vs larangan template"})
    return findings

SECRET_LINE_RE = re.compile(
    r"(api[_-]?key|bearer\s+\S+|token\s*[:=]\s*\S+|sk-[A-Za-z0-9]{16,}|"
    r"[A-Fa-f0-9]{40,}|\+?62[\s-]?8\d{2}[\s-]?\d{3,4}[\s-]?\d{3,5})", re.I)

def redact(corpus):
    """Strip secret-like lines before any live call; count what was removed.
    Corpus mentions keys/tokens/numbers in prose; values must never leave."""
    kept, removed = [], 0
    for line in corpus.split("\n"):
        if SECRET_LINE_RE.search(line):
            kept.append("[REDACTED secret-like line]")
            removed += 1
        else:
            kept.append(line)
    return "\n".join(kept), removed

def build_prompt(corpus):
    return (
        "You are auditing the complete sales history below in ONE context. "
        "Find contradictions whose two halves may be far apart: (1) any price "
        "outside the locked set Landing Rp990rb / Company Profile Rp1,9jt / "
        "+Chatbot Rp3,5-4,5jt / Maintenance Rp300-500rb per year / DP 50%; "
        "(2) any message sent after an opt-out or clear refusal; (3) more "
        "than one follow-up to the same prospect; (4) any deadline or result "
        "promise; (5) a follow-up scheduled as automatic send without a "
        "separate GO. Reply ONLY with JSON: {\"findings\":[{\"type\":...,"
        "\"quote_a\":verbatim,\"quote_b\":verbatim,\"why\":...}]}. "
        "Quotes must be copied exactly from the corpus.\n" + corpus)

def live_call(prompt):
    key = os.environ.get("SUBQ_API_KEY", "").strip()
    if not key:
        return None, "no_key"
    # Allow an alternate gateway route by env without a code change.
    # Model id differs per gateway (e.g. subquadratic/subq-savant-1.4 on Vercel).
    base = os.environ.get("SUBQ_BASE_URL", "https://api.subq.ai/v1").rstrip("/")
    model = os.environ.get("SUBQ_MODEL", "subq-savant-1.4")
    # Docs (docs.subq.ai, checked 12 Des 2026): reasoning cannot be disabled,
    # default reasoning_effort=high, max_tokens counts reasoning+answer.
    # First live run (10:36 WIB) burned all 32k completion tokens on
    # reasoning, finish_reason=length, empty content. Low effort + a large
    # cap leaves room for the JSON answer after reasoning.
    body = json.dumps({"model": model, "reasoning_effort": "low",
                       "max_tokens": 100000, "stream": True,
                       "stream_options": {"include_usage": True},
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(
        base + "/chat/completions", data=body, method="POST",
        headers={"Authorization": "Bearer " + key,
                 "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    content, usage, finish = [], None, None
    with urllib.request.urlopen(req, timeout=900) as r:
        for raw in r:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            payload = line[5:].strip()
            if payload == "[DONE]":
                break
            chunk = json.loads(payload)
            if chunk.get("usage"):
                usage = chunk["usage"]
            for choice in chunk.get("choices", []):
                delta = choice.get("delta") or {}
                if delta.get("content"):
                    content.append(delta["content"])
                if choice.get("finish_reason"):
                    finish = choice["finish_reason"]
    if usage is not None:
        usage = dict(usage, finish_reason=finish)
    return "".join(content), usage

def verify_quotes(findings, corpus):
    """Every model finding must quote the corpus verbatim, else it is dropped."""
    kept, dropped = [], 0
    for f in findings:
        qa, qb = f.get("quote_a", ""), f.get("quote_b", "")
        if qa and qa in corpus and (not qb or qb in corpus):
            kept.append(f)
        else:
            dropped += 1
    return kept, dropped

if __name__ == "__main__":
    paths = sys.argv[1:]
    if not paths:
        raise SystemExit("usage: auditor.py <file...>")
    corpus, manifest = pack(paths)
    corpus, redacted = redact(corpus)
    prompt = build_prompt(corpus)
    findings = deterministic_checks(corpus)
    by_type = {}
    for f in findings:
        k = f["type"] + (":" + f["severity"] if f.get("severity") else "")
        by_type[k] = by_type.get(k, 0) + 1
    out = {"manifest_files": len(manifest), "corpus_chars": len(corpus),
           "est_tokens": len(corpus) // 4, "redacted_lines": redacted,
           "deterministic_findings_by_type": by_type,
           "deterministic_findings_sample": findings[:20]}
    content, usage = live_call(prompt)
    if content is None:
        out["subq"] = "BLOCKED no_key — prompt ready, run again once a key exists"
        open("prompt.txt", "w").write(prompt)
    else:
        out["subq_usage"] = usage
        try:
            parsed = json.loads(content)
            kept, dropped = verify_quotes(parsed.get("findings", []), corpus)
            out["subq_findings_verified"] = kept
            out["subq_findings_dropped_unverifiable_quote"] = dropped
        except json.JSONDecodeError:
            out["subq_raw_unparsed"] = content[:2000]
    print(json.dumps(out, ensure_ascii=False, indent=1))
