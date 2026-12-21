import json
import pathlib
from collections import defaultdict

DATA_DIR = pathlib.Path(__file__).resolve().parent.parent / "data"


def norm_word(w: str) -> str:
    return (w or "").strip().lower().translate(str.maketrans({
        "ъ": "'", "ʻ": "'", "’": "'", "‘": "'", "`": "'",
    }))


def is_acronym(rec: dict) -> bool:
    w = (rec.get("word") or "").strip()
    pos = (rec.get("part_of_speech") or "").strip().lower()
    return pos == "ab" or (len(w) >= 2 and w.isupper() and any(c.isalpha() for c in w))


def primary_score(rec: dict) -> tuple:
    w = (rec.get("word") or "").strip()
    meanings = rec.get("meanings") or []
    ex_count = sum(len(m.get("examples") or []) for m in meanings)
    idioms_count = len(rec.get("idioms") or [])
    return (
        1 if rec.get("url") else 0,
        1 if "‘" in w else 0,
        0 if "ъ" in w else 1,
        idioms_count,
        len(meanings),
        ex_count,
    )


def merge_list_unique(base: list, extra: list) -> list:
    seen = {str(x).strip().lower() for x in base if str(x).strip()}
    out = list(base)
    for x in extra:
        key = str(x).strip().lower()
        if key and key not in seen:
            out.append(x)
            seen.add(key)
    return out


def merge_into(primary: dict, secondary: dict) -> dict:
    # Copy etymology if missing
    if not (primary.get("etymology") or "").strip() and (secondary.get("etymology") or "").strip():
        primary["etymology"] = secondary["etymology"].strip()
    # Copy part_of_speech if missing
    if not (primary.get("part_of_speech") or "").strip() and (secondary.get("part_of_speech") or "").strip():
        primary["part_of_speech"] = secondary["part_of_speech"].strip()
    # Merge synonyms & antonyms
    for field in ("synonyms", "antonyms"):
        sec_vals = secondary.get(field) or []
        if sec_vals:
            primary[field] = merge_list_unique(primary.get(field) or [], sec_vals)
    # Copy idioms if primary has none
    if not primary.get("idioms") and secondary.get("idioms"):
        primary["idioms"] = secondary["idioms"]
    return primary


def main():
    letter_files = [
        p for p in sorted(DATA_DIR.glob("*.json"))
        if p.stem not in ("index", "letters")
    ]
    by_letter = {}
    groups = defaultdict(list)

    for p in letter_files:
        recs = json.loads(p.read_text(encoding="utf-8"))
        by_letter[p.stem] = recs
        for idx, rec in enumerate(recs):
            groups[norm_word(rec.get("word"))].append((p.stem, idx, rec))

    to_remove = defaultdict(set)
    merged_count = 0
    kept_acronyms = 0
    etym_copied = 0
    syn_ant_copied = 0

    for key, items in groups.items():
        if len(items) < 2:
            continue
        # Keep acronym + regular word pairs separate when both have url
        if all(it[2].get("url") for it in items):
            acr_flags = {is_acronym(it[2]) for it in items}
            if len(acr_flags) > 1:
                kept_acronyms += 1
                continue

        items_sorted = sorted(items, key=lambda it: primary_score(it[2]), reverse=True)
        p_stem, p_idx, primary = items_sorted[0]
        old_etym = bool((primary.get("etymology") or "").strip())
        old_sa = bool(primary.get("synonyms") or primary.get("antonyms"))

        for s_stem, s_idx, secondary in items_sorted[1:]:
            merge_into(primary, secondary)
            to_remove[s_stem].add(s_idx)
            merged_count += 1

        if not old_etym and (primary.get("etymology") or "").strip():
            etym_copied += 1
        if not old_sa and (primary.get("synonyms") or primary.get("antonyms")):
            syn_ant_copied += 1

    index = []
    manifest = []
    for p in letter_files:
        stem = p.stem
        removed = to_remove.get(stem, set())
        recs = [r for i, r in enumerate(by_letter[stem]) if i not in removed]
        recs.sort(key=lambda r: (r.get("word") or "").casefold())
        p.write_text(
            json.dumps(recs, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )
        letter = stem.replace("_", "'")
        manifest.append({"letter": letter, "file": p.name, "count": len(recs)})
        index.extend([r.get("word") or "" for r in recs])

    index.sort(key=lambda x: x.casefold())
    (DATA_DIR / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    (DATA_DIR / "letters.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Birlashtirilgan dublikatlar: {merged_count}")
    print(f"Saqlab qolingan qisqartma juftliklari (ab): {kept_acronyms}")
    print(f"Ko'chirilgan etimologiyalar: {etym_copied}")
    print(f"Ko'chirilgan sinonim/antonimlar: {syn_ant_copied}")
    print(f"Yangi jami so'zlar soni: {len(index)}")


if __name__ == "__main__":
    main()
