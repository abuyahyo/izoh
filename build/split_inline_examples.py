"""Safely split literary examples glued into meanings[].definition."""
import json, pathlib, re

ABBRS = {
    "ayn.", "kt.", "esk.", "bol.", "q.", "mas.", "din.", "huq.", "tib.",
    "fiz.", "kim.", "bot.", "zool.", "biol.", "geog.", "harb.", "siyos.",
    "iqt.", "ad.", "tlsh.", "mus.", "sport.", "qur.", "q.x.", "tex.",
    "s.t.", "t.", "sh.k.", "b.", "h.k.", "ot.", "sft.", "fl.", "rvsh.",
    "ko'chma", "ko‘chma", "koʻchma", "kam", "qo'll.", "qo‘ll.", "folkl.",
    "badiiy.", "maxs.", "mat.", "geol.", "anat.", "psix.", "fals.", "ped.",
}

CIT_RE = re.compile(r"((?:Sh|Ch|O['‘’ʻ]|G['‘’ʻ]|[A-Z])\.\s*[A-Z][a-zA-Z’‘'ʻ]+,\s+[A-Z][^.;]{2,60}?)\.(?=\s|$)")

def split_def_and_examples(text: str):
    if not text or len(text) < 80:
        return None
    m_first = CIT_RE.search(text)
    if not m_first:
        return None

    # Find end of definition: first sentence boundary (. / ! / ?) before the first citation,
    # skipping dictionary abbreviations.
    prefix = text[:m_first.start()]
    cut = -1
    for m in re.finditer(r'([.!?…])\s+', prefix):
        end_pos = m.end()
        before = prefix[:m.start() + 1]
        last_tok = before.rsplit(None, 1)[-1].lower() if before.strip() else ""
        # Skip single-letter initials like "H." or "M." and known dictionary abbreviations
        if last_tok in ABBRS or re.fullmatch(r'[a-z]\.', last_tok) or re.fullmatch(r'\d+\.', last_tok):
            continue
        # Ensure definition is not absurdly short unless it's "ayn. word."
        if len(before.strip()) >= 8:
            cut = end_pos
            break

    if cut == -1:
        return None

    definition = text[:cut].strip()
    rest = text[cut:].strip()
    if len(definition) < 4 or len(rest) < 15:
        return None

    # Split rest into individual examples ending with Author, Book.
    examples = []
    pos = 0
    for cm in CIT_RE.finditer(rest):
        quote = rest[pos:cm.start()].strip().rstrip(" .")
        author = cm.group(1).strip()
        if quote:
            # Strip existing leading dash before author if present
            quote = re.sub(r'\s*[—–-]\s*$', '', quote)
            examples.append(f"{quote} — {author}")
        else:
            examples.append(f"— {author}")
        pos = cm.end()

    # Keep any trailing sentence without citation attached to last example
    tail = rest[pos:].strip()
    if tail:
        if examples:
            examples[-1] = examples[-1] + " " + tail
        else:
            return None

    if not examples:
        return None

    return definition, examples

def main():
    fixed = 0
    samples = []
    files = [p for p in sorted(pathlib.Path("data").glob("*.json")) if p.stem not in ("index", "letters")]
    for p in files:
        recs = json.loads(p.read_text(encoding="utf-8"))
        changed = False
        for r in recs:
            for m in (r.get("meanings") or []):
                if m.get("examples"):
                    continue
                d = m.get("definition")
                if not isinstance(d, str):
                    continue
                res = split_def_and_examples(d)
                if not res:
                    continue
                new_def, exs = res
                m["definition"] = new_def
                m["examples"] = exs
                fixed += 1
                changed = True
                if len(samples) < 8:
                    samples.append((r.get("word"), new_def, exs[0][:85], len(exs)))
        if changed:
            p.write_text(json.dumps(recs, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    print(f"[+] Ajratilgan izohlar: {fixed}")
    for w, d, ex0, cnt in samples:
        print(f"\n  [{w}] ({cnt} misol)")
        print(f"    Ta'rif: {d[:80]}")
        print(f"    Misol1: {ex0}")

if __name__ == "__main__":
    main()
