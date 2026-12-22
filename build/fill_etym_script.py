"""Add verified Arabic/Persian original script from en.wiktionary.org to arabcha/forscha etymologies."""
import json, pathlib, re, time, urllib.parse, urllib.request

API = "https://en.wiktionary.org/w/api.php"
HEADERS = {"User-Agent": "IzohLugatBot/1.0 (https://github.com/abuyahyo/izoh)"}

AR_RE = re.compile(r'[\u0600-\u06FF]')
TPL_RE = re.compile(r'\{\{(?:bor|der|inh|lbor|ubor|l|m)\+?\|(?:uz\|)?(ar|fa|ota|pal|peo|chg)\|([^|}\]]+)')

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
            with urllib.request.urlopen(req, timeout=25) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            if attempt == 2:
                print(f"  [!] Batch хатоси: {e}")
                return {}
            time.sleep(2 * (attempt + 1))
    return {}

def main():
    files = [p for p in sorted(pathlib.Path("data").glob("*.json")) if p.stem not in ("index", "letters")]
    all_data = {}
    by_q = {}

    for p in files:
        recs = json.loads(p.read_text(encoding="utf-8"))
        all_data[p] = recs
        for r in recs:
            et = (r.get("etymology") or "").strip()
            el = et.lower()
            if not et or ("arabcha" not in el and "forscha" not in el) or AR_RE.search(et):
                continue
            base = re.sub(r"\s+(i|ii|iii|iv|v)$", "", r.get("word") or "", flags=re.I)
            q = base.replace("‘", "ʻ").replace("’", "ʻ").replace("'", "ʻ")
            if q:
                by_q.setdefault(q, []).append((p, r))

    unique_q = list(by_q.keys())
    print(f"[*] Текшириладиган arabcha/forscha сўзлар: {len(unique_q)}")

    added = 0
    changed_files = set()
    samples = []
    batch_size = 45

    for i in range(0, len(unique_q), batch_size):
        batch = unique_q[i:i + batch_size]
        res = fetch_batch(batch)
        query = res.get("query") or {}
        norm_map = {x["to"]: x["from"] for x in (query.get("normalized") or [])}
        redir_map = {x["to"]: x["from"] for x in (query.get("redirects") or [])}

        for pg in (query.get("pages") or []):
            if pg.get("missing"):
                continue
            revs = pg.get("revisions") or []
            if not revs:
                continue
            txt = ((revs[0].get("slots") or {}).get("main") or {}).get("content") or ""
            uz = re.search(r'==Uzbek==(.*?)(?:\n==[^=]|\Z)', txt, flags=re.S)
            if not uz:
                continue
            et_sec = re.search(r'===Etymology[^=]*===(.*?)(?:\n===|\Z)', uz.group(1), flags=re.S)
            block = et_sec.group(1) if et_sec else uz.group(1)
            m = TPL_RE.search(block)
            if not m:
                continue
            script_word = m.group(2).strip()
            if not AR_RE.search(script_word) or len(script_word) > 40:
                continue

            title = pg.get("title") or ""
            orig = redir_map.get(title, title)
            orig = norm_map.get(orig, orig)
            matched = by_q.get(orig) or by_q.get(title) or by_q.get(orig.lower()) or []
            for p, r in matched:
                et = r.get("etymology") or ""
                if AR_RE.search(et):
                    continue
                new_et = re.sub(r'\b(arabcha|forscha)\b', rf'\1 {script_word}', et, count=1, flags=re.I)
                if new_et != et:
                    r["etymology"] = new_et
                    added += 1
                    changed_files.add(p)
                    if len(samples) < 12:
                        samples.append((r.get("word"), new_et[:70]))

        done = min(i + batch_size, len(unique_q))
        if done % 225 == 0 or done == len(unique_q):
            print(f"  -> {done}/{len(unique_q)} текширилди, қўшилди: {added}")
        time.sleep(0.25)

    for p in changed_files:
        p.write_text(json.dumps(all_data[p], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    print(f"\n[+] Жами арабча/форсча асл ёзув қўшилган сўзлар: {added}")
    for w, et in samples:
        print(f"  - {w}: {et}")

if __name__ == "__main__":
    main()
