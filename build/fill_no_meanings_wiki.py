"""Fill entries with empty meanings from uz.wiktionary.org without touching existing fields."""
import json, pathlib, re, time, urllib.parse, urllib.request

API = "https://uz.wiktionary.org/w/api.php"
HEADERS = {"User-Agent": "IzohLugatBot/1.0 (https://github.com/abuyahyo/izoh)"}

def fetch_batch(titles):
    params = {
        "action": "query",
        "prop": "revisions",
        "rvprop": "content",
        "rvslots": "main",
        "redirects": "1",
        "format": "json",
        "formatversion": "2",
        "titles": "|".join(titles),
    }
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            if attempt == 2:
                print(f"  [!] Batch xatosi: {e}")
                return {}
            time.sleep(2 * (attempt + 1))
    return {}

def clean_wiki(text: str) -> str:
    # Remove <ref>...</ref> and HTML tags
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", "", text)
    # Remove nested templates {{...}} up to 3 passes
    for _ in range(3):
        text = re.sub(r"\{\{[^{}]*\}\}", "", text)
    # [[link|label]] -> label, [[link]] -> link
    text = re.sub(r"\[\[([^|\]]*\|)?([^\]]+)\]\]", r"\2", text)
    # Bold / italic wiki markup
    text = text.replace("'''", "").replace("''", "")
    # Stray braces / pipes / whitespace
    text = re.sub(r"[{}|]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip(" ,;:-")
    return text

def extract_defs(wikitext: str):
    if not wikitext:
        return []
    # Prefer Uzbek section if page has multiple languages
    uz_m = re.search(r"==\s*(?:\{\{[^}]*uz[^}]*\}\}|O[‘’ʻ']zbekcha|Ўзбекча)\s*==(.*?)(?:\n==[^=]|\Z)", wikitext, flags=re.S | re.I)
    block = uz_m.group(1) if uz_m else wikitext
    defs = []
    for line in block.splitlines():
        s = line.strip()
        if not s.startswith("#") or s.startswith("#:") or s.startswith("#*"):
            continue
        raw = s.lstrip("#").strip()
        if raw.lower().startswith(("{{", "[[turkum", "[[category", "#redirect")):
            c = clean_wiki(raw)
        else:
            c = clean_wiki(raw)
        if not c or len(c) < 3:
            continue
        if any(bad in c.lower() for bad in ("turkum:", "category:", "redirect")):
            continue
        defs.append(c)
        if len(defs) >= 6:
            break
    return defs

def main():
    files = [p for p in sorted(pathlib.Path("data").glob("*.json")) if p.stem not in ("index", "letters")]
    all_data = {}
    targets = []  # (path, rec, query_title)
    for p in files:
        recs = json.loads(p.read_text(encoding="utf-8"))
        all_data[p] = recs
        for r in recs:
            if r.get("meanings"):
                continue
            w = (r.get("word") or "").strip()
            if not w:
                continue
            # Strip homonym roman numeral suffix for wiki lookup
            base = re.sub(r"\s+(i|ii|iii|iv|v)$", "", w, flags=re.I)
            q = base.replace("‘", "ʻ").replace("’", "ʻ")
            targets.append((p, r, q))

    print(f"[*] Jami tekshiriladigan so'zlar: {len(targets)}")
    by_q = {}
    for item in targets:
        by_q.setdefault(item[2], []).append(item)

    unique_q = list(by_q.keys())
    filled = 0
    changed_files = set()
    samples = []

    batch_size = 30
    for i in range(0, len(unique_q), batch_size):
        batch = unique_q[i:i + batch_size]
        res = fetch_batch(batch)
        query = res.get("query") or {}
        norm_map = {x["to"]: x["from"] for x in (query.get("normalized") or [])}
        redir_map = {x["to"]: x["from"] for x in (query.get("redirects") or [])}
        pages = query.get("pages") or []

        for pg in pages:
            if pg.get("missing"):
                continue
            revs = pg.get("revisions") or []
            if not revs:
                continue
            content = ((revs[0].get("slots") or {}).get("main") or {}).get("content") or revs[0].get("content") or ""
            defs = extract_defs(content)
            if not defs:
                continue
            title = pg.get("title") or ""
            orig = redir_map.get(title, title)
            orig = norm_map.get(orig, orig)
            # Match back to target(s)
            matched = by_q.get(orig) or by_q.get(title) or by_q.get(orig.lower()) or []
            for p, r, _ in matched:
                if r.get("meanings"):
                    continue
                r["meanings"] = [{"definition": d, "examples": []} for d in defs]
                filled += 1
                changed_files.add(p)
                if len(samples) < 12:
                    samples.append((r.get("word"), defs[0][:75]))

        done = min(i + batch_size, len(unique_q))
        print(f"  -> {done}/{len(unique_q)} tekshirildi, to'ldirildi: {filled}")
        time.sleep(0.3)

    for p in changed_files:
        p.write_text(json.dumps(all_data[p], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    print(f"\n[+] Jami uz.wiktionary.org dan to'ldirilgan so'zlar: {filled}")
    for w, d in samples:
        print(f"  - {w}: {d}")

if __name__ == "__main__":
    main()
