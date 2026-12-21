import json
import pathlib
import re

DATA_DIR = pathlib.Path(__file__).resolve().parent.parent / "data"

LANG_MAP = {
    "a": "arabcha",
    "ar": "arabcha",
    "f": "forscha",
    "fors": "forscha",
    "f-t": "fors-tojikcha",
    "t": "tojikcha",
    "toj": "tojikcha",
    "r": "ruscha",
    "rus": "ruscha",
    "l": "lotincha",
    "lot": "lotincha",
    "yu": "yunoncha",
    "yun": "yunoncha",
    "ing": "inglizcha",
    "nem": "nemischa",
    "fr": "fransuzcha",
    "it": "italyancha",
    "isp": "ispancha",
    "tur": "turkcha",
    "turk": "turkcha",
    "gol": "gollandcha",
    "pol": "polyakcha",
    "xit": "xitoycha",
    "yap": "yaponcha",
    "san": "sanskritcha",
    "mon": "mongolcha",
}

FULL_LANGS = set(LANG_MAP.values())
ABBR_RE = re.compile(
    r'(?<![A-Za-zÀ-ÿ‘’\'\u0600-\u06FF])('
    + '|'.join(sorted(LANG_MAP.keys(), key=len, reverse=True))
    + r')\s*[\.•]\s*',
    re.IGNORECASE,
)
FULL_LANG_DOT_RE = re.compile(
    r'\b(' + '|'.join(sorted(FULL_LANGS, key=len, reverse=True)) + r')\.\s*',
    re.IGNORECASE,
)
ARABIC_RE = re.compile(r'[\u0600-\u06FF]')


def clean_etym(raw: str) -> str:
    if not raw or not raw.strip():
        return ""
    s = raw.strip()

    # 1. Remove actual HTML tags only (e.g. <b>, </b>, <i>), NOT lone "<"
    s = re.sub(r'</?[A-Za-z][A-Za-z0-9]*\b[^>]*>', ' ', s)

    # 2. Remove trailing Wiktionary category tags (Turkum:...)
    s = re.sub(r'\s*Turkum:.*$', '', s, flags=re.IGNORECASE)

    # 3. Clean stray leading pipes/backslashes/prefix like "b - \f."
    s = re.sub(r'^[\s\|\\]+', '', s)
    s = re.sub(r'^[A-Z\'‘’]{2,}\s+[a-z]\s*-\s*[\\\|]*', '', s)

    # 4. Expand language abbreviations and drop dots after full language names
    s = ABBR_RE.sub(lambda m: LANG_MAP.get(m.group(1).lower(), m.group(0)) + " ", s)
    s = FULL_LANG_DOT_RE.sub(lambda m: m.group(1).lower() + " ", s)

    # 5. Clean OCR-corrupted Arabic pseudo-tokens; keep real Arabic, "<", and "+"
    if " — " in s:
        head, tail = s.split(" — ", 1)
        if not ARABIC_RE.search(head):
            head = re.sub(r'[\^_■•\|\\~]+', ' ', head)
            tokens = []
            for tok in head.split():
                if tok in ("<", "+", "→", "←"):
                    tokens.append(tok)
                    continue
                if re.fullmatch(r'[^A-Za-z\u0600-\u06FF]+', tok):
                    continue
                if re.search(r'[A-Z][a-z]+[A-Z]|^[a-z]{1,2},$', tok) and tok.lower() not in FULL_LANGS:
                    continue
                tokens.append(tok)
            head = ' '.join(tokens)
        else:
            head = re.sub(r'[■•\|\\]+', ' ', head)
        s = (head.strip() + " — " + tail.strip()).strip()
    else:
        if not ARABIC_RE.search(s):
            # Strip obvious OCR-corrupted Arabic pseudo-tokens containing ^, _, ■, •, |, \, ~
            s = re.sub(r'\S*[\^_■•\|\\~]\S*', ' ', s)

    # 6. Normalize spaces & trailing punctuation
    s = re.sub(r'\s{2,}', ' ', s)
    s = re.sub(r'\s+([,;:.])', r'\1', s)
    s = s.strip(" .;-|")

    if not re.search(r'[A-Za-z\u0600-\u06FF]', s):
        return ""
    return s


def main():
    changed = 0
    cleared = 0
    check_words = {"abbreviatura", "adabiyotshunos", "abadul-obod", "abakus", "abjad", "abro‘", "abro‘kamon", "adib", "alaloqibat"}
    checked = []

    for p in sorted(DATA_DIR.glob("*.json")):
        if p.stem in ("index", "letters"):
            continue
        recs = json.loads(p.read_text(encoding="utf-8"))
        file_changed = False
        for r in recs:
            old = r.get("etymology")
            if not old:
                continue
            new = clean_etym(old)
            if r.get("word") in check_words:
                checked.append((r.get("word"), old, new))
            if new != old:
                if new:
                    r["etymology"] = new
                else:
                    r.pop("etymology", None)
                    cleared += 1
                changed += 1
                file_changed = True
        if file_changed:
            p.write_text(
                json.dumps(recs, ensure_ascii=False, separators=(",", ":")),
                encoding="utf-8",
            )

    print(f"Yangilangan etimologiyalar: {changed}")
    print(f"Bo'sh qolib o'chirilgan axlatlar: {cleared}")
    print("\nTekshirilgan namunalar:")
    for w, old, new in checked:
        print(f"  {w}: {new}")


if __name__ == "__main__":
    main()
