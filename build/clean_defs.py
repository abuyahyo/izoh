import json
import pathlib
import re

DATA_DIR = pathlib.Path(__file__).resolve().parent.parent / "data"

CORE_POS = {
    "ot": "ot",
    "sft": "sifat",
    "fl": "fe'l",
    "rvsh": "ravish",
    "yukl": "yuklama",
    "ko'm": "ko'makchi",
    "bog'l": "bog'lovchi",
    "mod": "modal so'z",
    "son": "son",
    "olm": "olmosh",
    "und": "undov",
    "tax": "taqlid",
}

CORE_POS_RE = re.compile(
    r'^(' + '|'.join(sorted(CORE_POS.keys(), key=len, reverse=True)) + r')\.\s+(?=[A-Z‘’\'\"(])',
)


def norm_ws(s: str) -> str:
    if not s:
        return s
    # Collapse newlines and repeated spaces
    s = re.sub(r'\s*\n\s*', ' ', s)
    s = re.sub(r'[ \t]{2,}', ' ', s)
    return s.strip()


def main():
    nl_cleaned = 0
    pos_moved = 0
    samples = []

    for p in sorted(DATA_DIR.glob("*.json")):
        if p.stem in ("index", "letters"):
            continue
        recs = json.loads(p.read_text(encoding="utf-8"))
        file_changed = False

        for r in recs:
            meanings = r.get("meanings") or []
            for idx, m in enumerate(meanings):
                old_d = m.get("definition") or ""
                new_d = norm_ws(old_d)

                # Move leading core POS abbreviation into part_of_speech (only from first meaning if empty)
                if idx == 0 and not r.get("url") and not (r.get("part_of_speech") or "").strip():
                    pm = CORE_POS_RE.match(new_d)
                    if pm:
                        pos_val = CORE_POS[pm.group(1)]
                        r["part_of_speech"] = pos_val
                        new_d = new_d[pm.end():].strip()
                        pos_moved += 1
                        if len(samples) < 5:
                            samples.append((r.get("word"), pos_val, new_d[:90]))
                        file_changed = True

                if new_d != old_d:
                    m["definition"] = new_d
                    if "\n" in old_d:
                        nl_cleaned += 1
                    file_changed = True

                for ex in (m.get("examples") or []):
                    for k in ("text", "source"):
                        old_v = ex.get(k) or ""
                        new_v = norm_ws(old_v)
                        if new_v != old_v:
                            ex[k] = new_v
                            if "\n" in old_v:
                                nl_cleaned += 1
                            file_changed = True

        if file_changed:
            p.write_text(
                json.dumps(recs, ensure_ascii=False, separators=(",", ":")),
                encoding="utf-8",
            )

    print(f"Tozalangan qator uzilishli (\\n) maydonlar: {nl_cleaned}")
    print(f"part_of_speech ga ko'chirilgan so'z turkumlari: {pos_moved}")
    for w, pos, d in samples:
        print(f"  - {w} [{pos}]: {d}")


if __name__ == "__main__":
    main()
