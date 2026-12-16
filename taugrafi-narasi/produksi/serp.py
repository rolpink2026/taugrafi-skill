#!/usr/bin/env python3
"""Cari di Google (SERP + AI Overview) lewat SearchApi.io — untuk tim pencari fakta.

Pakai:
  python3 serp.py "tarif retribusi pantai gunungkidul 2026"            # ringkasan teks
  python3 serp.py "jam buka pantai drini" --json hasil.json             # simpan mentah
  python3 serp.py "..." --num 10 --gl id --hl id

Kunci API:
  - Di sesi cloud Claude: simpan kunci sebagai network secret untuk host www.searchapi.io
    (header Authorization: Bearer). Proxy menyisipkannya otomatis; skrip ini cukup mengirim
    token dummy.
  - Di komputer sendiri: export SEARCHAPI_KEY=...

Yang dicetak: AI Overview (teks + sumber yang dikutip), answer box, knowledge graph,
People Also Ask (pertanyaan yang sering dicari orang = bahan hook), dan 10 hasil organik
(judul, tanggal, domain, cuplikan, URL). AI Overview hanya PETUNJUK: buka sumber aslinya.
"""
import argparse, json, os, sys, urllib.parse, urllib.request

API = "https://www.searchapi.io/api/v1/search"

def call(params):
    key = os.environ.get("SEARCHAPI_KEY", "dummy-key-injected-by-proxy")
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params),
                                 headers={"Authorization": f"Bearer {key}", "User-Agent": "fact-team/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def google(q, num=10, gl="id", hl="id"):
    d = call(dict(engine="google", q=q, num=num, gl=gl, hl=hl))
    ao = d.get("ai_overview") or {}
    if ao.get("page_token") and not ao.get("text_blocks"):
        try: d["ai_overview"] = call(dict(engine="google_ai_overview", page_token=ao["page_token"]))
        except Exception as e: d["ai_overview_error"] = str(e)
    return d

def text_blocks(blocks, depth=0):
    out = []
    for b in blocks or []:
        s = b.get("answer") or b.get("snippet") or b.get("text") or ""
        if s: out.append("  " * depth + "- " + s)
        for k in ("items", "list", "text_blocks"):
            if isinstance(b.get(k), list): out += text_blocks(b[k], depth + 1)
    return out

def summarize(d):
    L = []
    ao = d.get("ai_overview") or {}
    if ao:
        L.append("## AI OVERVIEW (petunjuk, wajib cek sumber)")
        L += text_blocks(ao.get("text_blocks")) or [ao.get("markdown", "")[:1500]]
        refs = ao.get("reference_links") or ao.get("references") or []
        for r in refs[:8]: L.append(f"  [sumber] {r.get('title','')} — {r.get('link') or r.get('url','')}")
    ab = d.get("answer_box")
    if ab: L += ["## ANSWER BOX", f"- {ab.get('title','')}: {ab.get('answer') or ab.get('snippet','')} ({ab.get('link','')})"]
    kg = d.get("knowledge_graph")
    if kg:
        L.append("## KNOWLEDGE GRAPH")
        for k, v in kg.items():
            if isinstance(v, (str, int, float)) and k not in ("kgmid",): L.append(f"- {k}: {v}")
    paa = d.get("related_questions") or []
    if paa:
        L.append("## PEOPLE ALSO ASK (bahan hook & beat)")
        for q in paa[:8]: L.append(f"- {q.get('question')} → {(q.get('answer') or q.get('snippet') or '')[:200]}")
    L.append("## HASIL ORGANIK")
    for r in (d.get("organic_results") or [])[:10]:
        L.append(f"- [{r.get('date','?')}] {r.get('title')} ({r.get('domain') or urllib.parse.urlparse(r.get('link','')).netloc})\n    {r.get('snippet','')}\n    {r.get('link')}")
    return "\n".join(L)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("q"); ap.add_argument("--num", type=int, default=10)
    ap.add_argument("--gl", default="id"); ap.add_argument("--hl", default="id"); ap.add_argument("--json")
    a = ap.parse_args()
    try: d = google(a.q, a.num, a.gl, a.hl)
    except urllib.error.HTTPError as e:
        sys.exit(f"SearchApi gagal ({e.code}). 401/403 = kunci belum tersimpan untuk host www.searchapi.io. "
                 "Tanpa kunci: pakai alat pencarian web lain atau browser, lihat references/tim-riset.md.")
    if a.json: json.dump(d, open(a.json, "w"), ensure_ascii=False, indent=1)
    print(summarize(d))
