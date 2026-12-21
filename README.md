# Изоҳ — Ўзбек тилининг изоҳли луғати

Ўзбек тилидаги **50 228 сўз**нинг маъносини излаш ва ўрганиш учун мўлжалланган, интернетсиз ҳам ишлайдиган веб-илова (SPA / PWA).

**[Очиш → abuyahyo.github.io/izoh](https://abuyahyo.github.io/izoh/)**

## Имкониятлар

- **Тезкор қидирув** — 50 228 сўз ичидан керакли сўз ва унинг изоҳини топиш.
- **Офлайн ишлаш** — `sw.js` (Service Worker) ва `manifest.json` ёрдамида браузерга ўрнатиб, интернетсиз фойдаланиш.
- **Енгил интерфейс** — алоҳида фреймворкларсиз, тез юкланадиган оддий тузилиш.

## Лойиҳа тузилиши

| Файл / папка | Вазифаси |
| --- | --- |
| `index.html` | Асосий веб-саҳифа |
| `app.js` | Қидирув ва интерфейс мантиқи |
| `style.css` | Саҳифа безаги ва мослашувчан дизайн |
| `sw.js` | Офлайн кэшлаш (Service Worker) |
| `manifest.json` | PWA созламалари |
| `data/` | Луғат маълумотлари |
| `build/` | Маълумотларни йиғиш / қайта ишлаш скриптлари |
| `icons/` | Илова иконкалари |
| `Izohli_Lugat_5jild.pdf` | Манба PDF материал (5 жилдли изоҳли луғат) |

## Ишга тушириш

```bash
git clone https://github.com/abuyahyo/izoh.git
cd izoh
# Локал сервер орқали очиш тавсия этилади (masalan: npx serve .)
```

## Манба

Сўзлар ва изоҳлар репозиторийдаги `Izohli_Lugat_5jild.pdf` (5 жилдли ўзбек тилининг изоҳли луғати) асосида тайёрланган.

## Ҳисса қўшиш

Сўзларда ёки иловада хатолик топсангиз, [Issues](https://github.com/abuyahyo/izoh/issues) бўлимида хабар қолдиринг.

## English

# Izoh — Explanatory Dictionary of the Uzbek Language

An offline-capable single-page web application (PWA) for searching and exploring **50,228 Uzbek words** and their definitions.

**[Live Demo → abuyahyo.github.io/izoh](https://abuyahyo.github.io/izoh/)**

### Features

- Search across 50,228 Uzbek dictionary entries
- Offline support via Service Worker (`sw.js`) and PWA manifest (`manifest.json`)
- Lightweight vanilla HTML, CSS, and JavaScript architecture

### Local Usage

```bash
git clone https://github.com/abuyahyo/izoh.git
cd izoh
# Serve the directory locally (for example: npx serve .)
```
