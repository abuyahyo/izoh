"""Fill completely empty entries in data/*.json using uz.wiktionary.org batch API."""
import json
import pathlib
import re
import time
import urllib.parse
import urllib.request

DATA_DIR = pathlib.Path(__file__).resolve().parent.parent / "data"
API = "https://uz.wiktionary.org/w/api.php"
HEADERS = {"User-Agent": "IzohDictBot/1.0 (https://github.com/abuyahyo/izoh)"}

# Cyrillic -> Latin map matching app.js
CYR_MAP = {
    'ё':'yo','Ё':'Yo','ю':'yu','Ю':'Yu','я':'ya','Я':'Ya',
    'ч':'ch','Ч':'Ch','ш':'sh','Ш':'Sh','ў':"o'",'Ў':"O'",
    'ғ':"g'",'Ғ':"G'",'а':'a','А':'A','б':'b','Б':'B','в':'v','В':'V',
    'г':'g','Г':'G','д':'d','Д':'D','е':'e','Е':'E','ж':'j','Ж':'J',
    'з':'z','З':'Z','и':'i','И':'I','й':'y','Й':'Y','к':'k','К':'K',
    'қ':'q','Қ':'Q','л':'l','Л':'L','м':'m','М':'M','н':'n','Н':'N',
    'о':'o','О':'O','п':'p','П':'P','р':'r','Р':'R','с':'s','С':'S',
    'т':'t','Т':'T','у':'u','У':'U','ф':'f','Ф':'F','х':'x','Х':'X',
    'ҳ':'h','Ҳ':'H','ц':'s','Ц':'S','щ':'shch','Щ':'Shch','ъ':"'",
    'ь':'','ы':'i','Ы':'I','э':'e','Э':'E','\u02bb':"'",
}
CYR_RE = re.compile(r'[Ѐ-ӿ]')

def cyr_to_lat(s: str) -> str:
    if not s or not CYR_RE.search(s):
        return s
    return ''.join(CYR_MAP.get(ch, ch) for ch in s)

def strip_wikitext(s: str) -> str:
    # [[target|display]] -> display, [[word]] -> word
    s = re.sub(r'\[\[[^\]|]+\|([^\]]+)\]\]', r'\1', s)
    s = re.sub(r'\[\[([^\]]+)\]\]', r'\1', s)
    # Remove templates {{...}}
    for _ in range(3):
        s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    # Remove HTML tags & comments
    s = re.sub(r'<!--.*?-->', '', s, flags=re.DOTALL)
    s = re.sub(r'<[^>]+>', '', s)
    # Remove wiki bold/italic quotes
    s = re.sub(r"'{2,}", '', s)
    # Normalize spaces
    s = re.sub(r'\s+', ' ', s).strip(" ;:,")
    return s

def extract_definition(wikitext: str) -> str:
    if not wikitext or wikitext.strip().upper().startswith("#REDIRECT") or "YO'NALTIRISH" in wikitext[:40].upper():
        return ""
    # Try === Maʼnosi === / == Ma'nosi == / === Ma'no === section first
    m = re.search(r'={2,4}\s*Ma[ʼ‘’\']?nos?i\s*={2,4}\s*(.*?)(?:\n={2,4}\s|\Z)', wikitext, re.DOTALL | re.IGNORECASE)
    if m:
        block = m.group(1).strip()
        lines = []
        for ln in block.splitlines():
            ln = ln.strip()
            if not ln or ln.startswith(("{{", "[[Turkum:", "*", ":")):
                continue
            # Strip leading # numbering
            ln = re.sub(r'^#+\s*', '', ln)
            clean = strip_wikitext(ln)
            if len(clean) >= 3:
                lines.append(clean)
            if len(lines) >= 2:
                break
        if lines:
            return cyr_to_lat(' '.join(lines))

    # Fallback: check <!-- WORD q. target. --> style cross-reference comment
    cm = re.search(r'<!--\s*[A-ZЎҚҒҲ\'‘’ʻ\-]+\s+q\.\s*([^.>]+)\.?-->', wikitext)
    if cm:
        return cyr_to_lat("q. " + cm.group(1).strip() + ".")
    return ""

def fetch_batch(titles: list) -> dict:
    params = urllib.parse.urlencode({
        "action": "query",
        "prop": "revisions",
        "rvprop": "content",
        "redirects": "1",
        "format": "json",
        "titles": "|".join(titles),
    })
    for attempt in range(3):
        try:
            req = urllib.request.Request(f"{API}?{params}", headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            break
        except Exception as e:
            if attempt == 2:
                raise
            time.sleep(1.5)
    pages = data.get("query", {}).get("pages", {})
    out = {}
    for pg in pages.values():
        if "missing" in pg:
            continue
        title = pg.get("title", "").lower()
        revs = pg.get("revisions") or []
        if revs and "*" in revs[0]:
            out[title] = revs[0]["*"]
    return out

def main():
    by_file = {}
    targets = []  # (stem, idx, word, lookup_title)

    for p in sorted(DATA_DIR.glob("*.json")):
        if p.stem in ("index", "letters"):
            continue
        recs = json.loads(p.read_text(encoding="utf-8"))
        by_file[p.stem] = (p, recs)
        for idx, r in enumerate(recs):
            ms = r.get("meanings") or []
            if ms and any((m.get("definition") or "").strip() for m in ms):
                continue
            et = (r.get("etymology") or "").strip()
            if et or r.get("idioms") or r.get("synonyms") or r.get("antonyms"):
                continue
            w = (r.get("word") or "").strip()
            if not w:
                continue
            # Normalize apostrophes for Wiktionary lookup
            lookup = w.replace("‘", "ʻ").replace("’", "ʻ").replace("'", "ʻ").lower()
            targets.append((p.stem, idx, w, lookup))

    print(f"[*] Tekshiriladigan bo'sh yozuvlar: {len(targets)}")
    found_map = {}
    batch_size = 30
    titles_all = list({t[3] for t in targets})

    for i in range(0, len(titles_all), batch_size):
        batch = titles_all[i:i + batch_size]
        try:
            res = fetch_batch(batch)
            found_map.update(res)
            print(f"  [{i + len(batch)}/{len(titles_all)}] +{len(res)} topildi", flush=True)
        except Exception as e:
            print(f"  [!] Batch {i}: xato {e} (davom etyapmiz)", flush=True)
        time.sleep(0.3)

    filled = 0
    changed_files = set()
    samples = []

    for stem, idx, w, lookup in targets:
        wt = found_map.get(lookup) or found_map.get(w.lower())
        if not wt:
            continue
        defn = extract_definition(wt)
        if not defn:
            continue
        p, recs = by_file[stem]
        recs[idx]["meanings"] = [{"definition": defn, "examples": []}]
        filled += 1
        changed_files.add(stem)
        if len(samples) < 8:
            samples.append((w, defn[:90]))

    for stem in changed_files:
        p, recs = by_file[stem]
        p.write_text(json.dumps(recs, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    print(f"[+] uz.wiktionary.org dan to'ldirilgan so'zlar: {filled} / {len(targets)}")
    print(f"[+] Hali bo'sh qolganlar: {len(targets) - filled}")
    print("\nNamuna to'ldirilgan so'zlar:")
    for w, d in samples:
        print(f"  - {w}: {d}")

if __name__ == "__main__":
    main()
