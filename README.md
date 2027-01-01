# Изоҳ — Ўзбек тилининг изоҳли луғати

Ўзбек тилидаги **47 998 та** сўзнинг маъносини излаш ва ўрганиш учун мўлжалланган, интернетсиз ҳам ишлайдиган енгил веб-илова (SPA / PWA).

**[Очиш → abuyahyo.github.io/izoh](https://abuyahyo.github.io/izoh/)**

![Izoh dictionary app home screen](docs/images/preview.png)

## Имкониятлар
- **Лотин ва кирилл қидирув** — иккала ёзувда ҳам қидириш ва ўқиш; турли апостроф белгилари (`'`, `‘`, `’`, `ʻ`) автоматик нормаллаштирилади.
- **Бой луғат мақолалари** — рақамланган маънолар, омонимлар учун юқори индекс (`kustᴵᴵ`), ажратилган соҳа/туркум белгилари (`kitobiy`, `matematika`, `fizika`, `sifat ko‘chma`), алоҳида курсив адабий мисоллар ва манбалар, очилиб-ёпиладиган **Иборалар**, синоним/антонимлар ҳамда арабча RTL матнли этимологиялар.
- **Тасодифий сўз** — 47 998 та сўз ичидан тасодифий сўзни очиш тугмаси.
- **Мослашувчан созламалар** — ёруғ ва қоронғи зумрад мавзулар, матн ўлчамини ўзгартириш ва лотин/кирилл ёзувини алмаштириш.
- **Офлайн ишлаш (PWA)** — `sw.js` (Service Worker) ва `manifest.json` орқали қурилмага ўрнатиб, интернетсиз фойдаланиш.
- **Фреймворкларсиз** — тоза HTML, CSS ва JavaScript, тезкор юкланиш.

## Маълумотларни тозалаш

- **2 419** та такрорий сўз бирлаштирилди ва метамаълумотлари сақланди.
- **5 954** та изоҳ ичига ёпишиб қолган адабий мисоллар алоҳида мисол блокларига ажратилди.
- **3 491** та `..` OCR кўп нуқталари (`…`) ва **892** та этимологиядаги `..` хатолари тузатилди.
- **3 232** та қисқартирилган соҳа ва сўз туркуми белгилари тўлиқ шаклига очилди (`mat.` → `matematika`, `kt.` → `kitobiy`, `sft.` → `sifat` ва ҳ.к.).
- **2 553** та `part_of_speech` қиймати тартибга солинди (`ol` → `olmosh`, `sn` → `son`, `ab` → `qisqartma so‘z`, тушунарсиз `ys` олиб ташланди).
- **89** та `q.` ҳаволали сўз асосий изоҳлари билан тўлдирилди, **80** та сохта `[персонаж]` этимология ва **324** та `inglotincha` → `inglizcha` хатолари тозаланди.
- Бўш қолган **298** та сўз алоҳида `build/empty_words_todo.txt` рўйхатига ажратилган.

## Лойиҳа тузилиши

| Файл / папка | Вазифаси |
| --- | --- |
| `index.html` | Асосий веб-саҳифа ва inline логотип |
| `app.js` | Қидирув, роутер, лотин/кирилл ва интерфейс мантиқи |
| `style.css` | Зумрад ва олтин мавзу, ёруғ/қоронғи режим |
| `sw.js` | Офлайн кэшлаш (Service Worker) |
| `manifest.json` | PWA созламалари |
| `data/` | 28 та ҳарф бўйича JSON маълумотлар, `index.json`, `letters.json` ва `tags_index.json` |
| `build/` | 20+ Python ETL скриптлари (PDF/Wiktionary парсинг, тозалаш, дедупликация, `build_tags.py`, `make_icons.py`, `build_sw.py`) |
| `icons/` | Рамкасиз `izohli / lug‘at` PNG иконкалари |
| `Izohli_Lugat_5jild.pdf` | Манба PDF (5 жилдли изоҳли луғат) |

## Ишга тушириш

    git clone https://github.com/abuyahyo/izoh.git
    cd izoh
    python3 -m http.server 8000

## Тестлар ва CI

Ҳарфлар бўйича JSON файллар, қидирув индекси ва README’даги сўзлар сони мослигини текшириш:

```bash
node --check app.js
node --test tests/data-integrity.test.mjs
```

GitHub Actions шу текширувларни pull request ва `main`’га push пайтида бажаради.

## Манбалар

- Асосий манба: `Izohli_Lugat_5jild.pdf` (5 жилдли ўзбек тилининг изоҳли луғати).
- Етишмаётган айрим сўзлар: [uz.wiktionary.org](https://uz.wiktionary.org/).

## Ҳисса қўшиш

Сўзларда ёки иловада хатолик топсангиз, [Issues](https://github.com/abuyahyo/izoh/issues) бўлимида хабар қолдиринг.

## English

# Izoh — Explanatory Dictionary of the Uzbek Language

An offline-first single-page web application (PWA) for searching and reading **47,998 cleaned Uzbek dictionary entries**.

**[Live Demo → abuyahyo.github.io/izoh](https://abuyahyo.github.io/izoh/)**

![Izoh dictionary app home screen](docs/images/preview.png)

### Key Features

- **Dual-script search & reading** in both Latin and Cyrillic Uzbek with apostrophe normalization (`'`, `‘`, `’`, `ʻ`)
- **Structured entries** with numbered meanings, superscript homonyms, highlighted domain/POS labels, separated literary examples with citations, collapsible idioms, synonyms/antonyms, and RTL Arabic-aware etymologies
- **Random word discovery**, **light/dark emerald themes**, and **adjustable font size**
- **Offline PWA support** via Service Worker (`sw.js`) and `manifest.json`
- **Zero frameworks** — lightweight vanilla HTML, CSS, and JavaScript

### Local Usage

    git clone https://github.com/abuyahyo/izoh.git
    cd izoh
    python3 -m http.server 8000

### Tests and CI
```bash
node --check app.js
node --test tests/data-integrity.test.mjs
```
GitHub Actions runs these checks on pull requests and pushes to `main`.
