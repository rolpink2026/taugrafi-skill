#!/usr/bin/env python3
"""Pencarian untuk tim pencari fakta: Google (SearchApi.io) dengan cadangan Bing.

Pakai:
  python3 serp.py "tarif retribusi pantai gunungkidul 2026"          # Google, cadangan Bing otomatis
  python3 serp.py "..." --mesin bing                                 # paksa Bing
  python3 serp.py "pantai drini" --gambar                            # cari gambar (REFERENSI saja)
  python3 serp.py "..." --json hasil.json --num 10 --gl id --hl id

Urutan:
  1. Google lewat SearchApi.io: AI Overview + sumbernya, answer box, knowledge graph,
     People Also Ask, hasil organik bertanggal.
  2. Kalau SearchApi menolak (kuota habis 429/402, kunci 401/403, error JSON), otomatis Bing:
     - web:    https://www.bing.com/search?q=...&setmkt=id-ID
     - gambar: https://www.bing.com/images/async?q=...&first=1&count=35&setmkt=id-ID&mmasync=1
  3. Hasil Bing diperiksa relevansinya (kata kueri harus muncul di judul/cuplikan). Bing sering
     mengenali server cloud sebagai bot lalu memberi halaman kosong atau hasil acak; kalau begitu
     skrip berkata terus terang dan menyarankan WebSearch/browser, bukan memakai hasil sampah.
     Dari komputer atau server sendiri, Bing biasanya normal.

Kunci SearchApi: di sesi cloud simpan sebagai network secret host www.searchapi.io (proxy
menyisipkan; jalankan dengan SEARCHAPI_KEY=proxy-injected). Di komputer sendiri: export SEARCHAPI_KEY=...

GAMBAR dari pencarian (Google/Bing) hampir semuanya berhak cipta orang lain: pakai hanya sebagai
REFERENSI (melihat rupa tempat, bahan prompt AI), jangan dipasang di video. Foto untuk video:
Wikimedia Commons (commons.py) atau gambar AI.
"""
import argparse, html, json, os, re, sys, urllib.error, urllib.parse, urllib.request

API = "https://www.searchapi.io/api/v1/search"
BROWSER_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
JUNK = re.compile(r"(googletagmanager|gstatic\.com|google\.com/(url|goto)|doubleclick|\.(png|jpe?g|gif|webp|svg)(\?|$))", re.I)

class QuotaError(Exception): pass

# ------------------------------------------------------------------ Google via SearchApi
def call(params):
    key = os.environ.get("SEARCHAPI_KEY", "dummy-key-injected-by-proxy")
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params),
                                 headers={"Authorization": f"Bearer {key}", "User-Agent": "fact-team/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: d = json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read()[:300].decode("utf-8", "ignore")
        raise QuotaError(f"SearchApi HTTP {e.code}: {body}")
    if isinstance(d, dict) and d.get("error"):
        raise QuotaError(f"SearchApi error: {d['error']}")
    return d

def google(q, num=10, gl="id", hl="id", images=False):
    if images:
        return call(dict(engine="google_images", q=q, gl=gl, hl=hl))
    d = call(dict(engine="google", q=q, num=num, gl=gl, hl=hl))
    ao = d.get("ai_overview") or {}
    if ao.get("page_token") and not ao.get("text_blocks"):
        try: d["ai_overview"] = call(dict(engine="google_ai_overview", page_token=ao["page_token"]))
        except Exception as e: d["ai_overview_error"] = str(e)
    return d

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None

def real_url(u, domain=""):
    """google.com/goto -> URL sumber asli. Gagal -> kembalikan '(domain) cari judulnya', bukan URL Google."""
    if not u: return ""
    if "google.com/goto" not in u and "google.com/url" not in u: return u
    for attempt in range(2):
        try:
            urllib.request.build_opener(_NoRedirect).open(urllib.request.Request(u, headers={"User-Agent": BROWSER_UA}), timeout=15)
        except urllib.error.HTTPError as e:
            loc = e.headers.get("Location")
            if e.code in (301, 302, 303, 307, 308) and loc and not JUNK.search(loc): return loc
        except Exception: pass
    m = re.search(r"[?&](?:url|q)=(https?[^&]+)", u)
    if m: return urllib.parse.unquote(m.group(1))
    return f"(tautan Google tak terurai; buka situs {domain or '?'} dan cari judulnya)"

def text_blocks(blocks, depth=0):
    out = []
    for b in blocks or []:
        s = b.get("answer") or b.get("snippet") or b.get("text") or ""
        if s: out.append("  " * depth + "- " + s)
        for k in ("items", "list", "text_blocks"):
            if isinstance(b.get(k), list): out += text_blocks(b[k], depth + 1)
    return out

def summarize_google(d):
    L = []; ao = d.get("ai_overview") or {}
    if ao:
        L.append("## AI OVERVIEW (petunjuk, wajib cek sumber)")
        L += text_blocks(ao.get("text_blocks")) or [ao.get("markdown", "")[:1500]]
        seen = set()
        for r in (ao.get("reference_links") or ao.get("references") or [])[:10]:
            url = real_url(r.get("link") or r.get("url", ""), r.get("source", ""))
            if JUNK.search(url) or url in seen: continue
            seen.add(url); L.append(f"  [sumber] {r.get('title','')} ({r.get('source','')}) — {url}")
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
    L.append("## HASIL ORGANIK (Google)")
    for r in (d.get("organic_results") or [])[:10]:
        when = r.get("date") or (r.get("displayed_link", "") if "lalu" in r.get("displayed_link", "") else "?")
        src = r.get("source") or r.get("domain", "")
        L.append(f"- [{when}] {r.get('title')} ({src})\n    {r.get('snippet','')}\n    {real_url(r.get('link'), src)}")
    return "\n".join(L)

def summarize_google_images(d):
    L = ["## GAMBAR (Google) — REFERENSI SAJA, jangan dipasang di video"]
    for r in (d.get("images") or [])[:20]:
        o = r.get("original") or {}; s = r.get("source") or {}
        L.append(f"- {r.get('title','')} | {o.get('link') or r.get('original','')} | halaman: {s.get('link') or r.get('link','')}")
    return "\n".join(L)

# ------------------------------------------------------------------ Bing (cadangan)
def bing_get(url):
    req = urllib.request.Request(url, headers={"User-Agent": BROWSER_UA, "Accept": "text/html,*/*",
                                               "Accept-Language": "id-ID,id;q=0.9,en;q=0.6"})
    with urllib.request.urlopen(req, timeout=30) as r: return r.read().decode("utf-8", "ignore")

def relevant(q, texts):
    words = [w for w in re.findall(r"\w{4,}", q.lower()) if w not in ("2024", "2025", "2026", "2027")]
    if not words: return True
    hit = sum(1 for t in texts if sum(w in t.lower() for w in words) >= max(1, len(words) // 2))
    return hit >= max(1, len(texts) // 3)

def bing_real(u):
    """bing.com/ck/a?...&u=a1<base64url> -> URL asli."""
    m = re.search(r"[?&]u=a1([^&]+)", u or "")
    if not m: return u
    import base64
    b = m.group(1); b += "=" * (-len(b) % 4)
    try: return base64.urlsafe_b64decode(b).decode("utf-8", "ignore")
    except Exception: return u

def bing_web(q, mkt="id-ID", count=10):
    h = bing_get("https://www.bing.com/search?" + urllib.parse.urlencode(dict(q=q, setmkt=mkt, setlang=mkt.split("-")[0], count=count)))
    res = []
    for blk in re.findall(r'<li class="b_algo"[^>]*>(.*?)</li>', h, re.S):
        m = re.search(r'<h2[^>]*>\s*<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', blk, re.S)
        if not m: continue
        sn = re.search(r'<p[^>]*>(.*?)</p>', blk, re.S)
        res.append(dict(link=bing_real(html.unescape(m.group(1))), title=html.unescape(re.sub("<[^>]+>", "", m.group(2))),
                        snippet=html.unescape(re.sub("<[^>]+>", "", sn.group(1))) if sn else ""))
    return res

def bing_images(q, mkt="id-ID", count=35):
    url = "https://www.bing.com/images/async?" + urllib.parse.urlencode(dict(q=q, first=1, count=count, setmkt=mkt, mmasync=1))
    h = bing_get(url); res = []
    for m in re.findall(r'class="iusc"[^>]*\sm="([^"]+)"', h):
        try: j = json.loads(html.unescape(m))
        except Exception: continue
        res.append(dict(title=j.get("t", ""), image=j.get("murl", ""), page=j.get("purl", "")))
    return res

def summarize_bing(q, res, images=False):
    if not res:
        return ("## BING: tidak ada hasil.\nBing kemungkinan menganggap server ini bot (umum di server cloud). "
                "Pakai WebSearch/browser, atau jalankan skrip ini dari komputer/server sendiri.")
    texts = [r.get("title", "") + " " + r.get("snippet", "") for r in res]
    warn = "" if relevant(q, texts) else ("\n!! PERINGATAN: hasil Bing tidak nyambung dengan kueri (kemungkinan dibatasi sebagai bot). "
                                          "JANGAN dipakai; pakai WebSearch/browser.\n")
    if images:
        L = ["## GAMBAR (Bing) — REFERENSI SAJA, jangan dipasang di video" + warn]
        L += [f"- {r['title']} | {r['image']} | halaman: {r['page']}" for r in res[:20]]
    else:
        L = ["## HASIL ORGANIK (Bing, cadangan)" + warn]
        L += [f"- {r['title']}\n    {r['snippet'][:220]}\n    {r['link']}" for r in res[:10]]
    return "\n".join(L)

# ------------------------------------------------------------------ main
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("q"); ap.add_argument("--num", type=int, default=10)
    ap.add_argument("--gl", default="id"); ap.add_argument("--hl", default="id"); ap.add_argument("--json")
    ap.add_argument("--mesin", choices=["auto", "google", "bing"], default="auto"); ap.add_argument("--gambar", action="store_true")
    a = ap.parse_args(); mkt = f"{a.hl}-{a.gl.upper()}"
    out = None; raw = None
    if a.mesin in ("auto", "google"):
        try:
            raw = google(a.q, a.num, a.gl, a.hl, images=a.gambar)
            out = summarize_google_images(raw) if a.gambar else summarize_google(raw)
        except QuotaError as e:
            print(f"[info] Google/SearchApi tidak bisa dipakai: {e}", file=sys.stderr)
            if a.mesin == "google": sys.exit(1)
            print("[info] beralih ke Bing (cadangan)", file=sys.stderr)
    if out is None:
        try:
            raw = bing_images(a.q, mkt) if a.gambar else bing_web(a.q, mkt, a.num)
            out = summarize_bing(a.q, raw, a.gambar)
        except Exception as e:
            out = f"## BING gagal: {e}\nPakai WebSearch/browser (lihat references/tim-riset.md)."
    if a.json: json.dump(raw, open(a.json, "w"), ensure_ascii=False, indent=1)
    print(out)
