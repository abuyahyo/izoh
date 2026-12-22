import json, pathlib, re

GROUPS = {
    "grammatik": [
        "ot", "fe’l", "sifat", "ravish", "son", "olmosh", "atoqli ot",
        "ko‘makchi", "bog‘lovchi", "undov", "modal so‘z", "yuklama",
        "qisqartma so‘z", "taqlid so‘z", "tasviriy so‘z", "kirish so‘z",
        "grammatika", "yordamchi fe’l", "gumon olmoshi", "zidlov bog‘lovchisi",
    ],
    "uslubiy": [
        "sheva", "eskirgan", "kitobiy", "so‘zlashuv tilida",
        "bolalar nutqida", "kam qo‘llanadi", "ko‘chma", "folklor",
        "poetik", "maxsus", "aynan", "salbiy", "so‘kish", "yuqori uslub",
    ],
    "soha": [
        "botanika", "tibbiyot", "huquqshunoslik", "tarixiy", "etnografiya",
        "diniy", "texnika", "kimyo", "fizika", "matematika", "iqtisodiyot",
        "musiqa", "adabiyotshunoslik", "biologiya", "zoologiya", "anatomiya",
        "fiziologiya", "farmatsevtika", "geografiya", "geologiya",
        "geometriya", "astronomiya", "psixologiya", "pedagogika", "falsafa",
        "tilshunoslik", "mifologiya", "arxitektura", "qurilish", "harbiy",
        "san’at", "siyosiy", "dengizchilik", "aviatsiya", "agronomiya",
        "qishloq xo‘jaligi", "sport", "poligrafiya", "binokorlik", "moliya",
    ],
}

ALIASES = {
    "so‘zlashuv tili": "so‘zlashuv tilida",
    "kam qoʻllanadi": "kam qo‘llanadi",
    "kam qo‘llaniladi": "kam qo‘llanadi",
    "ko'chma": "ko‘chma",
    "koʻchma": "ko‘chma",
    "huquq": "huquqshunoslik",
    "tibbiy": "tibbiyot",
    "din": "diniy",
    "iqtisod": "iqtisodiyot",
    "adabiyot": "adabiyotshunoslik",
    "san'at": "san’at",
    "sanʼat": "san’at",
    "so'kish": "so‘kish",
    "yordamchi fe'l": "yordamchi fe’l",
    "fe'l": "fe’l",
    "feʼl": "fe’l",
}

ETYM_LANGS = [
    "arabcha", "forscha", "lotincha", "yunoncha", "fransuzcha",
    "ruscha", "inglizcha", "nemischa", "italyancha", "gollandcha", "polyakcha", "ispancha",
    "xitoycha", "tojikcha", "yaponcha", "portugalcha", "turkcha",
]

ALL_TAGS = [t for lst in GROUPS.values() for t in lst]
SORTED_PREFIXES = sorted(set(ALL_TAGS) | set(ALIASES.keys()), key=len, reverse=True)

def norm_tag(t):
    t = (t or "").strip().lower()
    return ALIASES.get(t, t)

def extract_leading_tags(d):
    out = []
    cur = re.sub(r"^(?:\d+\.\s*|\([^)]+\)\s*)+", "", (d or "").strip())
    for _ in range(3):
        low = cur.lower()
        found = None
        for p in SORTED_PREFIXES:
            if low.startswith(p + " "):
                found = p
                break
        if not found:
            break
        out.append(norm_tag(found))
        cur = cur[len(found):].lstrip()
    return out

tag_words = {t: set() for t in ALL_TAGS}
etym_words = {t: set() for t in ETYM_LANGS}
lugat_words = {"sinonimlar": set(), "antonimlar": set(), "iboralar": set()}

for p in sorted(pathlib.Path("data").glob("*.json")):
    if p.stem in ("index", "letters", "tags_index"):
        continue
    for r in json.loads(p.read_text(encoding="utf-8")):
        w = r.get("word")
        if not w:
            continue
        pos = norm_tag(r.get("part_of_speech"))
        if pos in tag_words:
            tag_words[pos].add(w)
        for m in (r.get("meanings") or []):
            for t in extract_leading_tags(m.get("definition")):
                if t in tag_words:
                    tag_words[t].add(w)
        et = (r.get("etymology") or "").strip().lower()
        if et and not et.startswith("qarang:"):
            me = re.match(r"^([a-z‘’ʻ'g]+cha)\b", et)
            if me and me.group(1) in etym_words:
                etym_words[me.group(1)].add(w)
        if r.get("synonyms"):
            lugat_words["sinonimlar"].add(w)
        if r.get("antonyms"):
            lugat_words["antonimlar"].add(w)
        if r.get("idioms"):
            lugat_words["iboralar"].add(w)

all_merged = {}
all_merged.update(tag_words)
all_merged.update(etym_words)
all_merged.update(lugat_words)
out = {
    "groups": {
        **{g: [t for t in lst if tag_words[t]] for g, lst in GROUPS.items()},
        "etym": [t for t in ETYM_LANGS if etym_words[t]],
        "lugat": [t for t in ("sinonimlar", "antonimlar", "iboralar") if lugat_words[t]],
    },
    "tags": {
        t: sorted(ws, key=lambda s: s.lower())
        for t, ws in all_merged.items()
        if ws
    },
}

out_p = pathlib.Path("data/tags_index.json")
out_p.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
kb = out_p.stat().st_size / 1024
print(f"[+] data/tags_index.json yozildi ({kb:.1f} KB)")
for g, lst in out["groups"].items():
    print(f"  {g}: {len(lst)} ta teg, {sum(len(out['tags'][t]) for t in lst)} ta bog‘lanish")
