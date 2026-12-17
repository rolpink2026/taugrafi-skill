import json, sys, time, urllib.request, urllib.parse, re, os
UA = "LewatSiniAjahVideoTool/0.1 (one-off photo lookup)"
out = sys.argv[1]; queries = sys.argv[2:]
res = {}
for q in queries:
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", generator="search", gsrsearch=q, gsrnamespace=6, gsrlimit=8, prop="imageinfo", iiprop="url|extmetadata|size", iiurlwidth=800, format="json"))
    d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30))
    items = []
    for p in (d.get("query", {}).get("pages", {}) or {}).values():
        ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
        lic = m.get("LicenseShortName", {}).get("value", "")
        art = re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "")).strip()
        if not p["title"].lower().endswith((".jpg", ".jpeg", ".png")): continue
        items.append(dict(title=p["title"], thumb=ii.get("thumburl"), w=ii["width"], h=ii["height"], lic=lic, artist=art[:60]))
    res[q] = items
    print(f"== {q}")
    for i, it in enumerate(items): print(f"  [{i}] {it['title'][:70]} | {it['w']}x{it['h']} | {it['lic']} | {it['artist']}")
    time.sleep(3)
json.dump(res, open(out, "w"), indent=1)
