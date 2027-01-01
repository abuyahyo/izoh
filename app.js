const ARAB_WORDS = new Set();
const normArabKey = s => String(s || '').trim().toLowerCase().replace(/[‘’ʻʼ`´]/g, "'").replace(/\s+/g, ' ');
fetch('data/arab_words.json').then(r => r.ok ? r.json() : []).then(arr => {
  if (Array.isArray(arr)) arr.forEach(w => ARAB_WORDS.add(w));
}).catch(() => {});
// Izoh — O'zbek tilining izohli lug'ati (SPA)
'use strict';

const DATA = 'data/';

let INDEX = [];
let INDEX_LOWER = [];
let LETTER_CACHE = {};
let LOADING_LETTER = {};

const MULTI_PREFIXES = ["Sh", "Ch", "SH", "CH", "sh", "ch"];
const APOST_PREFIXES = ["O'", "G'", "O‘", "G‘", "o'", "g'", "o‘", "g‘"];

function letterOf(word) {
  const nw = normSearch(word);
  if (!nw) return '?';
  for (const p of APOST_PREFIXES) {
    if (nw.startsWith(p)) return p[0].toUpperCase() + "'";
  }
  for (const p of MULTI_PREFIXES) {
    if (nw.startsWith(p)) return p[0].toUpperCase() + p[1].toLowerCase();
  }
  return nw[0].toUpperCase();
}

function letterToFile(letter) {
  return DATA + letter.replace("'", "_") + '.json';
}

// === Data ===
async function loadIndex() {
  if (INDEX.length) return;
  const r = await fetch(DATA + 'index.json');
  INDEX = await r.json();
  INDEX_LOWER = INDEX.map(w => normSearch(w));
}

async function loadLetter(letter) {
  if (LETTER_CACHE[letter]) return LETTER_CACHE[letter];
  if (LOADING_LETTER[letter]) return LOADING_LETTER[letter];
  LOADING_LETTER[letter] = fetch(letterToFile(letter))
    .then(r => r.json())
    .then(data => { LETTER_CACHE[letter] = data; delete LOADING_LETTER[letter]; return data; });
  return LOADING_LETTER[letter];
}

function normSearch(s) {
  return cyrToLat(s || '').replace(/[\u2018\u2019\u02bb\u02bc`]/g, "'").toLocaleLowerCase('uz');
}

async function findWord(word) {
  const w = cyrToLat(word);
  const letter = letterOf(w);
  const recs = await loadLetter(letter);
  const wLower = normSearch(w);
  return recs.find(r => normSearch(r.word) === wLower) || null;
}

// === Script toggle ===
let SCRIPT = 'lotin'; // 'lotin' or 'kiril'

function getScript() { return SCRIPT; }

// === Latin -> Cyrillic (reverse map) ===
const LAT_CYR_MAP = {
  'ye': 'е', 'Ye': 'Е', 'YE': 'Е',
  'shch':'щ', 'Shch':'Щ', 'yo':'ё', 'Yo':'Ё',
  'yu':'ю', 'Yu':'Ю', 'ya':'я', 'Ya':'Я',
  'ch':'ч', 'Ch':'Ч', 'sh':'ш', 'Sh':'Ш',
  'yo\'':'йў', 'Yo\'':'Йў', 'YO\'':'ЙЎ',
  'o\'':'ў', 'O\'':'Ў', 'g\'':'ғ', 'G\'':'Ғ',
  'a':'а','A':'А','b':'б','B':'Б','d':'д','D':'Д',
  'e':'е','E':'Е','f':'ф','F':'Ф','g':'г','G':'Г',
  'h':'ҳ','H':'Ҳ','i':'и','I':'И','j':'ж','J':'Ж',
  'k':'к','K':'К','l':'л','L':'Л','m':'м','M':'М',
  'n':'н','N':'Н','o':'о','O':'О','p':'п','P':'П',
  'q':'қ','Q':'Қ','r':'р','R':'Р','s':'с','S':'С',
  't':'т','T':'Т','u':'у','U':'У','v':'в','V':'В',
  'x':'х','X':'Х','y':'й','Y':'Й','z':'з','Z':'З',
  '’':'ъ',"'":'ъ',
};

// Multi-char keys sorted by length desc for greedy matching
const LAT_CYR_KEYS = Object.keys(LAT_CYR_MAP)
  .filter(k => k.length > 1 || (k.length === 1 && k !== k.toLowerCase()))
  .sort((a, b) => b.length - a.length);
const LAT_CYR_SINGLE = Object.fromEntries(
  Object.entries(LAT_CYR_MAP).filter(([k]) => k.length === 1 && k === k.toLowerCase())
);

function latToCyr(s) {
  if (!s) return '';
  const romans = [];
  s = s.replace(/\b(XXI|XX|XIX|XVIII|XVII|XVI|XV|XIV|XIII|XII|XI|IX|VIII|VII|VI|IV|III|II)\b/g, m => {
    romans.push(m);
    return `\x00R${romans.length - 1}\x00`;
  });
  // Apostrophe variants: normalize to simple '
  s = s.replace(/[ʻʼ‘’]/g, "'");
  // Match multi-char sequences first (case-insensitive for some)
  let out = '', i = 0;
  while (i < s.length) {
    let matched = false;
    for (const key of LAT_CYR_KEYS) {
      if (s.slice(i, i + key.length) === key) {
        let ch = LAT_CYR_MAP[key];
        if ((key === 'e' || key === 'E') && (i === 0 || /[\s(\[«"“„—–.,;:!?\-]/.test(s[i - 1]))) {
          ch = key === 'E' ? 'Э' : 'э';
        }
        out += ch;
        i += key.length;
        matched = true;
        break;
      }
    }
    if (matched) continue;
    const ch = s[i];
    let mapped = LAT_CYR_MAP[ch] || ch;
    if ((ch === 'e' || ch === 'E') && (i === 0 || !/[A-Za-z0-9]/.test(s[i - 1]))) {
      mapped = ch === 'E' ? 'Э' : 'э';
    }
    out += mapped;
    i++;
  }
  if (romans.length) {
    out = out.replace(/\x00[РR](\d+)\x00/g, (_, idx) => romans[Number(idx)]);
  }
  return out;
}

// === Cyrillic -> Latin (O'zbek alifbosi) ===
const CYR_MAP = {
  // multi-char first (di-graphs)
  'ё':'yo','Ё':'Yo','ю':'yu','Ю':'Yu','я':'ya','Я':'Ya',
  'ч':'ch','Ч':'Ch','ш':'sh','Ш':'Sh','ў':"o'","Ў":"O'",
  'ғ':"g'","Ғ":"G'",
  // single chars
  'а':'a','А':'A','б':'b','Б':'B','в':'v','В':'V','г':'g','Г':'G',
  'д':'d','Д':'D','е':'e','Е':'E','ж':'j','Ж':'J','з':'z','З':'Z',
  'и':'i','И':'I','й':'y','Й':'Y','к':'k','К':'K','қ':'q','Қ':'Q',
  'л':'l','Л':'L','м':'m','М':'M','н':'n','Н':'N','о':'o','О':'O',
  'п':'p','П':'P','р':'r','Р':'R','с':'s','С':'S','т':'t','Т':'T',
  'у':'u','У':'U','ф':'f','Ф':'F','х':'x','Х':'X','ҳ':'h','Ҳ':'H',
  'ц':'s','Ц':'S','щ':'shch','Щ':'Shch','ъ':"'",'ь':'','ы':'i','Ы':'I',
  'э':'e','Э':'E','ʼ':"'",
};
const CYR_RE = /[Ѐ-ӿʼ]/;

function cyrToLat(s) {
  if (!s || !CYR_RE.test(s)) return s;
  let out = '';
  for (const ch of s) {
    out += (ch in CYR_MAP) ? CYR_MAP[ch] : ch;
  }
  return out;
}

// Expand etymology abbreviations (Latin forms, after Cyrillic->Latin conversion)
const ETYM_ABBR = [
  ['arab.', 'arabcha '], ['a.', 'arabcha '],
  ['fors.', 'forscha '], ['fars.', 'forscha '], ['f.', 'forscha '],
  ['ingliz.', 'inglizcha '], ['ing.', 'inglizcha '],
  ['rus.', 'ruscha '],
  ['lotin.', 'lotincha '], ['lot.', 'lotincha '], ['l.', 'lotincha '],
  ['yunon.', 'yunoncha '], ['yun.', 'yunoncha '],
  ['nemis.', 'nemischa '], ['nem.', 'nemischa '],
  ['fransuz.', 'fransuzcha '], ['fr.', 'fransuzcha '],
  ['italyan.', 'italyancha '], ['ital.', 'italyancha '], ['it.', 'italyancha '],
  ['ispan.', 'ispancha '], ['isp.', 'ispancha '],
  ['portugal.', 'portugalcha '], ['port.', 'portugalcha '],
  ['golland.', 'gollandcha '], ['gol.', 'gollandcha '],
  ['turk.', 'turkcha '],
  ['xitoy.', 'xitoycha '], ['xit.', 'xitoycha '],
  ['yapon.', 'yaponcha '], ['yap.', 'yaponcha '],
  ['sanskrit.', 'sanskritcha '], ['sansk.', 'sanskritcha '],
  ['yevrey.', 'yevreyche '], ['yevr.', 'yevreyche '],
  ['shved.', 'shvedcha '],
  ['polyak.', 'polyakcha '], ['poly.', 'polyakcha '],
  ['chex.', 'chexcha '],
  ['slavyan.', 'slavyancha '], ['slav.', 'slavyancha '],
  ['aramey.', 'arameycha '], ['aram.', 'arameycha '],
  ['norveg.', 'norvegcha '], ['norv.', 'norvegcha '],
  ['dat.', 'datcha '],
  ['majar.', 'majarcha '], ['venger.', 'majarcha '],
  ['mongol.', 'mongolcha '], ['mong.', 'mongolcha '],
  ['pers.', 'perscha '],
  ['tojik.', 'tojikcha '], ['toj.', 'tojikcha '],
  ['qadimgi ', 'qad. '],
  ['somon.', 'somoniy '],
];
function expandEtym(s) {
  if (!s) return '';
  // First convert any remaining Cyrillic to Latin
  s = cyrToLat(s);
  // Sort by length desc to match longer abbrs first
  const sorted = [...ETYM_ABBR].sort((a, b) => b[0].length - a[0].length);
  for (const [abbr, full] of sorted) {
    const escaped = abbr.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    s = s.replace(new RegExp(`(^|[\\s;,(])${escaped}`, 'g'), '$1' + full);
  }
  return s;
}

// === Utils ===
function esc(s) {
  return String(s == null ? '' : s)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

// Split italic-marker prefixes ("aynan ", "ay. ", "kam ishl. " etc.) from definition
const DEF_MARKERS = ['aynan ', 'ay. ', 'kam ishl. ', 'q. ', 'qar. '];
const EXTRA_MARKERS = [
  'kam qo‘llanadi ', 'kam qo‘llaniladi ', 'so‘zlashuv tilida ', 'bolalar nutqida ', 'qishloq xo‘jaligi ',
  'adabiyotshunoslik ', 'huquqshunoslik ', 'farmatsevtika ',
  'tilshunoslik ', 'astronomiya ', 'arxitektura ', 'etnografiya ',
  'dengizchilik ', 'taqlid so‘z ', 'tasviriy so‘z ', 'kirish so‘z ', 'huquq ', 'iqtisodiyot ', 'fiziologiya ', 'psixologiya ',
  'pedagogika ', 'matematika ', 'geometriya ', 'geografiya ',
  'geologiya ', 'anatomiya ', 'biologiya ', 'agronomiya ',
  'mifologiya ', 'grammatika ', 'bog‘lovchi ', 'ko‘makchi ',
  'aviatsiya ', 'botanika ', 'zoologiya ', 'tibbiyot ', 'tibbiy ',
  'eskirgan ', 'kitobiy ', 'qurilish ', 'tarixiy ',
  'siyosiy ', 'texnika ', 'falsafa ', 'folklor ', 'poligrafiya ', 'salbiy ', 'sport ', 'poetik ',
  'ko‘chma ', "ko'chma ", 'koʻchma ', 'fizika ',
  'musiqa ', 'san’at ', 'harbiy ', 'maxsus ',
  'ravish ', 'olmosh ', 'yuklama ', 'kimyo ',
  'diniy ', 'sheva ', 'aynan ', 'sifat ',
  'fe’l ', 'undov ', 'ot ','yuqori uslub ', 'yordamchi fe’l ', 'gumon olmoshi ', 'zidlov bog‘lovchisi ', 'binokorlik ', 'moliya ', 'so‘kish '];
const ALL_MARKERS = [...new Set([...DEF_MARKERS, ...EXTRA_MARKERS])].sort((a, b) => b.length - a.length);

let INDEX_MAP = null;
function lookupExactWord(raw) {
  if (!INDEX.length) return null;
  if (!INDEX_MAP) {
    INDEX_MAP = new Map();
    for (const w of INDEX) {
      INDEX_MAP.set(normSearch(w), w);
    }
  }
  const key = normSearch(raw);
  return INDEX_MAP.get(key) || null;
}

function formatDefBody(marker, rest) {
  const escRest = esc(toScript(rest));
  const isQ = marker && /(?:^|[,\s])(q\.|aynan)$/i.test(marker.trim());
  if (isQ) {
    const m = rest.match(/^(\s*)([^\s.,;:()0-9]+(?:\s+[ivxIVX]+)?)/);
    if (m) {
      const exact = lookupExactWord(m[2].trim());
      if (exact) {
        const pre = esc(toScript(m[1]));
        const linked = `<a class="xref-link" href="#/word/${encodeURIComponent(exact)}">${esc(toScript(m[2]))}</a>`;
        const tail = esc(toScript(rest.slice(m[0].length)));
        return pre + linked + tail;
      }
    }
  }
  // "<Word> [I/II] fe’lining orttirma/majhul/o‘zlik/birgalik nisbati"
  const nisbatM = rest.match(/^(\s*)([^\s.,;:()0-9]+(?:\s+[ivxIVX]+)?)(\s+fe[\u2018\u2019\u02bb\u02bc']lining\s+(?:orttirma|majhul|o[\u2018\u2019\u02bb\u02bc']zlik|birgalik)\s+nisbati)/i);
  if (nisbatM) {
    const rawTarget = nisbatM[2].trim();
    const exact = lookupExactWord(rawTarget) || (/moq$/i.test(rawTarget) ? lookupExactWord(rawTarget.replace(/moq$/i, '')) : null);
    if (exact) {
      return esc(toScript(nisbatM[1]))
        + `<a class="xref-link" href="#/word/${encodeURIComponent(exact)}">${esc(toScript(nisbatM[2]))}</a>`
        + esc(toScript(rest.slice(nisbatM[1].length + nisbatM[2].length)));
    }
  }
  // Inline (q. word)
  const rawRest = rest;
  let out = '';
  let last = 0;
  const re = /\bq\.\s+([^\s.,;:()0-9]+(?:\s+[ivxIVX]+)?)(\s+\d+(?:-\d+)?)?/g;
  let mm;
  while ((mm = re.exec(rawRest)) !== null) {
    const exact = lookupExactWord(mm[1].trim());
    if (!exact) continue;
    out += esc(toScript(rawRest.slice(last, mm.index)));
    out += `<span class="marker">${esc(toScript('qarang: '))}</span>`;
    out += `<a class="xref-link" href="#/word/${encodeURIComponent(exact)}">${esc(toScript(mm[1]))}</a>${mm[2] ? esc(toScript(mm[2])) : ''}`;
    last = re.lastIndex;
  }
  if (!last) return escRest;
  return out + esc(toScript(rawRest.slice(last)));
}

function splitDefMarker(def) {
  let rest = def;
  const found = [];
  for (let i = 0; i < 3; i++) {
    let hit = false;
    for (const m of ALL_MARKERS) {
      const mTrim = m.trim();
      if (rest.startsWith(m)) {
        found.push(mTrim);
        rest = rest.slice(m.length);
        hit = true;
        break;
      }
      if (rest.startsWith(mTrim + ', ')) {
        found.push(mTrim + ',');
        rest = rest.slice(mTrim.length + 2);
        hit = true;
        break;
      }
    }
    if (!hit) break;
  }
  return { marker: found.join(' '), rest };
}

// === Renderers ===
function renderHome() {
  const title = toScript('Izoh');
  const sub = toScript('O‘zbek tilining izohli lug‘ati');
  const meta = toScript('47 998 so‘z · oflayn ishlaydi');
  const hint = toScript('Qidirish uchun yuqoridagi maydonga so‘z yozing');
  return `
    <section class="home-editorial">
      <h1 class="home-title">${esc(title)}</h1>
      <div class="home-rule" aria-hidden="true"></div>
      <p class="home-sub">${esc(sub)}</p>
      <p class="home-meta">${esc(meta)}</p>
      <p class="home-hint">${esc(hint)}</p>
      <div class="home-actions">
        <a class="home-action-btn" href="#/tags">${esc(tagTx("Bo‘limlar"))}</a>
        <button class="home-action-btn" type="button" onclick="document.getElementById('random-btn')?.click()">${esc(tagTx("Tasodifiy so‘z"))}</button>
      </div>
    </section>
  `;
}

function renderNotFound(word) {
  return `
    <div class="not-found">
      <div class="nf-rule" aria-hidden="true">—</div>
      <h1>${esc(toScript('Topilmadi'))}</h1>
      <p><strong>${esc(toScript(word))}</strong> ${esc(toScript('so‘zi lug‘atda mavjud emas.'))}</p>
      <p style="margin-top:24px;"><a class="xref-link" href="#/">${esc(toScript('Bosh sahifa'))}</a></p>
    </div>
  `;
}

function normUzLat(s) {
  if (!s) return '';
  return String(s)
    .replace(/([ogOG])['ʻʼ’]/g, '$1\u2018')
    .replace(/([A-Za-z])['ʼ]([A-Za-z])/g, '$1\u2019$2');
}

function toScript(s) {
  if (SCRIPT !== 'kiril') return normUzLat(s);
  const romans = [];
  const masked = String(s ?? '')
    .replace(/(^|[\s,(\[])([A-Z][a-z]?)(?=\s*[—–-]\s*[a-z‘’'ʻ`ʼ]+\s+element)/g, (_, pre, sym) => {
      romans.push(sym);
      return `${pre}\uE000${romans.length - 1}\uE001`;
    })
    .replace(/(^|[\s(\[])(I{1,3}|IV|V)(?=[\s.,;:)\]]|$)/g, (_, pre, r) => {
    romans.push(r);
    return `${pre}\uE000${romans.length - 1}\uE001`;
  });
  return latToCyr(masked).replace(/\uE000(\d+)\uE001/g, (_, i) => romans[+i]);
}

function fmtHeadwordHtml(word) {
  const raw = String(word || '');
  const m = raw.match(/^(.*?)\s+(i|ii|iii|iv|v|I|II|III|IV|V)$/);
  if (!m) return esc(toScript(raw));
  return `${esc(toScript(m[1]))}<sup class="homonym">${m[2].toUpperCase()}</sup>`;
}

function renderWord(rec) {
  const wd = toScript(rec.word);

  const meanings = rec.meanings || [];
  const multi = meanings.length > 1;
  const fmtExamples = (list) => {
    if (!Array.isArray(list) || !list.length) return '';
    return `<ul class="examples">${list.filter(ex => ex && ex.text).map(ex =>
      `<li><span class="ex-text">${esc(toScript(ex.text))}</span>${ex.source ? `<span class="ex-source"> — ${esc(toScript(ex.source))}</span>` : ''}</li>`
    ).join('')}</ul>`;
  };

  const meaningsHtml = meanings.map((m, i) => {
    const def = (m.definition || '').replace(/^\s*\d+\.\s*/, '');
    const { marker, rest } = splitDefMarker(def);
    return `<div class="meaning">
      ${multi ? `<span class="meaning-num">${i + 1}</span>` : ''}
      <div class="meaning-body">
        <p class="meaning-def">${marker ? `<span class="marker">${esc(toScript(marker.trim().replace(/(^|\s)(?:aynan|ay\.|q\.|qar\.)$/i, '$1Qarang:')))}</span> ` : ''}${formatDefBody(marker, rest)}</p>
        ${fmtExamples(m.examples)}
      </div>
    </div>`;
  }).join('');

  const idioms = rec.idioms || [];
  const idiomsHtml = idioms.length ? `
    <details class="idioms"${idioms.length <= 8 ? ' open' : ''}>
      <summary class="idioms-title">${esc(toScript('Iboralar'))} <span class="idioms-count">(${idioms.length})</span></summary>
      <div class="idioms-list">
        ${idioms.map(id => {
          const idDef = (id.definition || '').trim();
          const { marker: idM, rest: idRest } = idDef ? splitDefMarker(idDef) : { marker: '', rest: '' };
          return `<div class="idiom">
            <p class="idiom-def"><b>${esc(toScript(id.phrase || ''))}</b>${idDef ? ` — ${idM ? `<span class="marker">${esc(toScript(idM.trimEnd().replace(/(^|\s)(?:aynan|ay\.|q\.|qar\.)$/i, '$1Qarang:') + ' ' ))}</span>` : ''}${formatDefBody(idM, idRest)}` : ''}</p>
            ${fmtExamples(id.examples)}
          </div>`;
        }).join('')}
      </div>
    </details>
  ` : '';

  const pos = rec.part_of_speech ? toScript(rec.part_of_speech) : '';
  const formatEtymHtml = (raw) => {
    const expanded = expandEtym(raw || '');
    if (!expanded) return '';
    const EURO_RE = /^(lotincha|yunoncha|fransuzcha|inglizcha|nemischa|italyancha|gollandcha|polyakcha|ispancha|portugalcha)\b/i;
    const OTHER_RE = /^(arabcha|forscha|fors-tojikcha|ruscha|turkcha|tojikcha|sanskritcha|mongolcha|xitoycha|yaponcha)\b/i;
    const parts = expanded.split(/(\s*[+<—–;]\s*)/);
    let inEuro = false;
    let afterDash = false;
    let converted = '';
    for (let i = 0; i < parts.length; i++) {
      const seg = parts[i];
      if (i % 2 === 1) {
        if (seg.includes('—') || seg.includes('–')) afterDash = true;
        else if (seg.includes('+') || seg.includes('<')) afterDash = false;
        converted += seg;
        continue;
      }
      const tr = seg.trim();
      if (EURO_RE.test(tr)) {
        inEuro = true;
        afterDash = false;
        const m = seg.match(/^(\s*)([A-Za-z-]+)(.*)$/);
        if (m) {
          converted += m[1] + toScript(m[2]) + m[3];
        } else {
          converted += seg;
        }
      } else if (OTHER_RE.test(tr)) {
        inEuro = false;
        afterDash = false;
        converted += toScript(seg);
      } else if (inEuro && !afterDash) {
        converted += seg;
      } else {
        converted += toScript(seg);
      }
    }
    let html = esc(converted);
    html = html.replace(/\s*&lt;\s*/g, ` <span class="etym-sep" style="color:var(--muted);font-style:normal;">←</span> `);
    html = html.replace(/[\u0600-\u06FF]+(?:\s+[\u0600-\u06FF]+)*/g, '<bdi dir="rtl" lang="ar" class="etym-ar">$&</bdi>');
    html = html.replace(/(?<![\p{L}])(fors-tojikcha|форс-тожикча|arabcha|арабча|forscha|форсча|lotincha|лотинча|yunoncha|юнонча|ruscha|русча|turkcha|туркча|inglizcha|инглизча|nemischa|немисча|fransuzcha|франсузча|italyancha|италянча|gollandcha|голландча|polyakcha|полякча|ispancha|испанча|portugalcha|португалча|tojikcha|тожикча|sanskritcha|санскритча|mongolcha|монголча|xitoycha|хитойча|yaponcha|японча)(?![\p{L}])/giu, '<span class="etym-lang">$1</span>');
    return html;
  };
  const etymRaw = rec.etymology ? expandEtym(rec.etymology) : '';
  const etymBody = etymRaw ? formatEtymHtml(rec.etymology) : '';
  const etymLabel = esc(toScript('Kelib chiqishi'));
  const etymHtml = etymBody ? (
    etymRaw.length > 220
      ? `<details class="etymology etym-long"><summary class="etym-label">${etymLabel} <span class="etym-more">· ${esc(toScript('batafsil'))}</span></summary><p class="etym-body">${etymBody}</p></details>`
      : `<div class="etymology"><span class="etym-label">${etymLabel}:</span> <span class="etym-body">${etymBody}</span></div>`
  ) : '';
  const fmtLinkedList = v => {
    const arr = Array.isArray(v) ? v : (v ? String(v).split(',') : []);
    return arr.map(raw => {
      const s = String(raw || '').trim();
      if (!s) return '';
      const clean = s.replace(/\.+$/, '').trim();
      const exact = lookupExactWord(clean);
      return exact ? `<a class="xref-link" href="#/word/${encodeURIComponent(exact)}">${esc(toScript(clean))}</a>` : esc(toScript(clean));
    }).filter(Boolean).join(', ');
  };
  const synonyms = fmtLinkedList(rec.synonyms);
  const antonyms = fmtLinkedList(rec.antonyms);
  const isArabEtym = /arabcha|арабча/i.test(etymRaw);
  const arabWord = String(rec.word || '').replace(/\s+(?:i|ii|iii|iv|v)$/i, '').trim();
  const arabLinkHtml = (isArabEtym && arabWord && ARAB_WORDS.has(normArabKey(arabWord)))
    ? `<div class="arab-cross-link"><a class="xref-link arab-head-link" href="https://abuyahyo.github.io/arab/#q=${encodeURIComponent(arabWord)}" target="_blank" rel="noopener">${esc(toScript('Arabda'))} ↗</a></div>`
    : '';

  return `
    <article class="word-page">
      <div class="word-head-row"><h1>${fmtHeadwordHtml(rec.word)}</h1>${arabLinkHtml}</div>
      ${pos ? `<p class="pos">${esc(pos)}</p>` : ''}
      ${etymHtml}
      ${meaningsHtml || ((!idiomsHtml && !synonyms && !antonyms && !etymHtml) ? `<p style="color:var(--muted);">${esc(toScript('Bu so‘z uchun izoh hali kiritilmagan.'))}</p>` : '')}
      ${idiomsHtml}${synonyms ? `<div class="synonyms"><b>${esc(toScript('Sinonimlari:'))}</b> ${synonyms}</div>` : ''}
      ${antonyms ? `<div class="antonyms"><b>${esc(toScript('Antonimlari:'))}</b> ${antonyms}</div>` : ''}
    </article>
  `;
}



async function resolveInlineXref(rec, view) {
  const meanings = rec && rec.meanings;
  if (!Array.isArray(meanings) || meanings.length !== 1) return;
  const def = (meanings[0].definition || '').replace(/^\s*\d+\.\s*/, '');
  const { marker, rest } = splitDefMarker(def);
  const mk = (marker || '').trim().toLowerCase();
  let targetRaw = '';
  if (/(?:^|[\s,])(?:aynan|q\.)$/i.test(mk)) {
    targetRaw = (rest || '').split(/[;,]/)[0].replace(/[.?!]+$/, '').trim();
  } else {
    const fm = def.match(/^([A-Za-z‘’'ʻʼ\-]+)\s+fe[‘’'ʻʼ]lining\b/i);
    if (fm) {
      targetRaw = fm[1];
    } else {
      const om = def.match(/^([A-Za-z‘’'ʻʼ\-]{3,}?)(?:ga|ka|qa)\s+oid\b/i);
      if (om) targetRaw = om[1];
    }
  }
  targetRaw = targetRaw.replace(/\s+\d+(?:[-–]\d+)?$/, '').trim();
  if (!targetRaw) return;

  const article = view.querySelector('.word-page');
  if (!article) return;
  article.dataset.word = rec.word;

  const visited = new Set([rec.word.toLowerCase()]);
  const chain = [];
  let curRaw = targetRaw;
  let targetRec = null;

  for (let depth = 0; depth < 3; depth++) {
    let exact = lookupExactWord(curRaw);
    if (!exact && /moq$/i.test(curRaw)) {
      exact = lookupExactWord(curRaw.replace(/moq$/i, ''));
    }
    exact = exact || curRaw;
    if (visited.has(exact.toLowerCase())) break;
    visited.add(exact.toLowerCase());
    let found = await findWord(exact);
    if ((!found || !Array.isArray(found.meanings) || !found.meanings.length) && /moq$/i.test(curRaw)) {
      const stemFound = await findWord(curRaw.replace(/moq$/i, ''));
      if (stemFound && Array.isArray(stemFound.meanings) && stemFound.meanings.length) {
        found = stemFound;
      }
    }
    if (!found || !Array.isArray(found.meanings) || !found.meanings.length) break;
    targetRec = found;
    chain.push(found.word);
    if (found.meanings.length === 1) {
      const d2 = (found.meanings[0].definition || '').replace(/^\s*\d+\.\s*/, '');
      const sp2 = splitDefMarker(d2);
      const mk2 = (sp2.marker || '').trim().toLowerCase();
      if (/(?:^|[\s,])(?:aynan|q\.)$/i.test(mk2)) {
        const nextRaw = (sp2.rest || '').split(/[;,]/)[0].replace(/[.?!]+$/, '').trim();
        if (nextRaw) { curRaw = nextRaw; continue; }
      }
      const fm2 = d2.match(/^([A-Za-z‘’'ʻʼ\-]+)\s+fe[‘’'ʻʼ]lining\b/i);
      if (fm2) { curRaw = fm2[1]; continue; }
      const om2 = d2.match(/^([A-Za-z‘’'ʻʼ\-]{3,}?)(?:ga|ka|qa)\s+oid\b/i);
      if (om2) { curRaw = om2[1]; continue; }
    }
    break;
  }

  if (!targetRec) return;
  if (!view.contains(article) || article.dataset.word !== rec.word) return;

  const firstMeaning = article.querySelector('.meaning');
  if (firstMeaning) firstMeaning.classList.add('xref-source-line');

  const tPos = targetRec.part_of_speech ? toScript(targetRec.part_of_speech) : '';
  const tMeanings = targetRec.meanings || [];
  const tMulti = tMeanings.length > 1;
  const fmtEx = (list) => {
    if (!Array.isArray(list) || !list.length) return '';
    return `<ul class="examples">${list.filter(ex => ex && ex.text).map(ex =>
      `<li><span class="ex-text">${esc(toScript(ex.text))}</span>${ex.source ? `<span class="ex-source"> — ${esc(toScript(ex.source))}</span>` : ''}</li>`
    ).join('')}</ul>`;
  };
  const bodyHtml = tMeanings.map((m, i) => {
    const d = (m.definition || '').replace(/^\s*\d+\.\s*/, '');
    const sp = splitDefMarker(d);
    const mLabel = sp.marker ? sp.marker.trim().replace(/(^|\s)(?:aynan|ay\.|q\.|qar\.)$/i, '$1Qarang:') : '';
    return `<div class="meaning">
      ${tMulti ? `<span class="meaning-num">${i + 1}</span>` : ''}
      <div class="meaning-body">
        <p class="meaning-def">${mLabel ? `<span class="marker">${esc(toScript(mLabel))}</span> ` : ''}${formatDefBody(sp.marker, sp.rest)}</p>
        ${fmtEx(m.examples)}
      </div>
    </div>`;
  }).join('');

  const trailHtml = chain.length > 1
    ? `<span class="xref-trail">${chain.slice(0, -1).map(w => fmtHeadwordHtml(w)).join(' → ')} → </span>`
    : `<span class="xref-trail">${esc(toScript('Asosiy so‘z:'))} </span>`;

  const box = document.createElement('div');
  box.className = 'xref-resolved';
  box.innerHTML = `<a class="xref-resolved-head" href="#/word/${encodeURIComponent(targetRec.word)}"><span class="xref-head-left"><span class="xref-arrow-in">↳</span> ${trailHtml}<span class="xref-head-word">${fmtHeadwordHtml(targetRec.word)}</span>${tPos ? ` <span class="xref-resolved-pos">${esc(tPos)}</span>` : ''}</span><span class="xref-head-go" aria-hidden="true">→</span></a><div class="xref-resolved-body">${bodyHtml}</div>`;

  if (firstMeaning && firstMeaning.nextSibling) {
    article.insertBefore(box, firstMeaning.nextSibling);
  } else {
    article.appendChild(box);
  }
}

// === Tags / Categories Browser ===
let TAGS_INDEX = null;
const TAG_PAGE_SIZE = 100;
const TAG_GROUP_LABELS = {
  grammatik: 'Grammatik',
  uslubiy: 'Uslubiy / nutqiy',
  soha: 'Soha belgilari',
  lugat: 'Lug‘at tarkibi',
  etym: 'Kelib chiqishi',
};

function formatTagWord(w) {
  const m = String(w || '').match(/^(.+?)\s+(i{1,3}|iv|v)$/i);
  if (!m) return esc(tagTx(w));
  return `${esc(tagTx(m[1]))}<sup class="homonym">${m[2].toUpperCase()}</sup>`;
}

function tagTx(s) {
  return SCRIPT === 'kiril' ? latToCyr(s) : s;
}

async function loadTagsIndex() {
  if (TAGS_INDEX) return TAGS_INDEX;
  const res = await fetch('data/tags_index.json');
  if (!res.ok) throw new Error("Bo'limlar indeksi yuklanmadi");
  TAGS_INDEX = await res.json();
  return TAGS_INDEX;
}

function renderTagsPage(data) {
  const groups = ['etym', 'grammatik', 'uslubiy', 'soha', 'lugat'];
  const blocks = groups.map(g => {
    const list = (data.groups && data.groups[g]) || [];
    const chips = list.map(t => {
      const cnt = (data.tags[t] || []).length;
      const fmtCnt = cnt.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
      return `<a class="tag-chip" href="#/tag/${encodeURIComponent(t)}"><span>${esc(tagTx(t))}</span><span class="tag-count">${fmtCnt}</span></a>`;
    }).join('');
    return `<section class="tags-group"><h2 class="tags-group-title">${esc(tagTx(TAG_GROUP_LABELS[g]))}</h2><div class="tags-grid">${chips}</div></section>`;
  }).join('');
  return `<div class="tags-page">
    <div class="tags-head">
      <h1 class="tags-title">${esc(tagTx("Bo‘limlar"))}</h1>
      <p class="tags-sub">${esc(tagTx("So‘zlarni grammatik, uslubiy yoki soha belgisi bo‘yicha ko‘ring."))}</p>
    </div>
    ${blocks}
  </div>`;
}

let TAG_SCROLL_OBSERVER = null;

function formatTagWordsSlice(slice) {
  return slice.map(w => `<a class="tag-word" href="#/word/${encodeURIComponent(w)}"><span>${formatTagWord(w)}</span></a>`).join('');
}

function mountTagFeed(words, query) {
  if (TAG_SCROLL_OBSERVER) {
    TAG_SCROLL_OBSERVER.disconnect();
    TAG_SCROLL_OBSERVER = null;
  }
  const norm = s => (s || '').toLowerCase().replace(/[‘’ʻ`ʼ']/g, '');
  const qn = norm(query);
  const filtered = qn ? words.filter(w => norm(w).includes(qn)) : words;
  const fmtCnt = filtered.length.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
  const countEl = document.getElementById('tag-count');
  const wordsEl = document.getElementById('tag-words');
  const sentinel = document.getElementById('tag-sentinel');
  if (countEl) countEl.textContent = `${fmtCnt} ${tagTx("ta so‘z")}`;
  if (!wordsEl) return;

  if (!filtered.length) {
    wordsEl.innerHTML = `<p class="tags-sub">${esc(tagTx("Hech narsa topilmadi."))}</p>`;
    if (sentinel) sentinel.style.display = 'none';
    return;
  }

  let loaded = 0;
  function appendMore() {
    if (loaded >= filtered.length) {
      if (sentinel) sentinel.style.display = 'none';
      if (TAG_SCROLL_OBSERVER) {
        TAG_SCROLL_OBSERVER.disconnect();
        TAG_SCROLL_OBSERVER = null;
      }
      return;
    }
    const next = filtered.slice(loaded, loaded + TAG_PAGE_SIZE);
    loaded += next.length;
    wordsEl.insertAdjacentHTML('beforeend', formatTagWordsSlice(next));
    if (sentinel) sentinel.style.display = loaded < filtered.length ? 'block' : 'none';
  }

  wordsEl.innerHTML = '';
  appendMore();

  if (loaded < filtered.length && sentinel && 'IntersectionObserver' in window) {
    TAG_SCROLL_OBSERVER = new IntersectionObserver(entries => {
      if (entries.some(e => e.isIntersecting)) appendMore();
    }, { rootMargin: '400px' });
    TAG_SCROLL_OBSERVER.observe(sentinel);
  } else if (loaded < filtered.length) {
    wordsEl.insertAdjacentHTML('beforeend', formatTagWordsSlice(filtered.slice(loaded)));
    loaded = filtered.length;
    if (sentinel) sentinel.style.display = 'none';
  }
}

function setupTagsBtn() {
  const btn = document.getElementById('tags-btn');
  if (!btn) return;
  btn.addEventListener('click', () => {
    location.hash = '#/tags';
  });
}

// === Router ===
async function route() {
  const hash = location.hash || '#/';
  const view = document.getElementById('view');
  view.innerHTML = '<p class="loading">Yuklanmoqda…</p>';

  try {
    if (hash === '#/' || hash === '') {
      view.innerHTML = renderHome();
      document.title = "Izoh — O‘zbek tilining izohli lug‘ati";
      window.scrollTo(0, 0);
      return;
    }

    if (hash === '#/tags') {
      const data = await loadTagsIndex();
      view.innerHTML = renderTagsPage(data);
      document.title = tagTx("Bo‘limlar") + " — Izoh";
      window.scrollTo(0, 0);
      return;
    }

    if (hash.startsWith('#/tag/')) {
      const raw = hash.slice(6);
      const [encTag] = raw.split('?');
      const tag = decodeURIComponent(encTag);
      const data = await loadTagsIndex();
      const words = (data.tags && data.tags[tag]) || null;
      if (!words) {
        view.innerHTML = renderTagsPage(data);
        return;
      }
      const capTag = (s) => s ? s.charAt(0).toUpperCase() + s.slice(1) : s;
      const getLetter = (w) => {
        const t = toScript(String(w || '').trim());
        return t ? t.charAt(0).toUpperCase() : '';
      };
      const letters = [...new Set(words.map(getLetter).filter(Boolean))].sort((a, b) => a.localeCompare(b));
      let activeLetter = '';
      const alphaHtml = letters.length > 1
        ? `<div class="tag-alpha" id="tag-alpha" role="navigation" aria-label="${esc(tagTx("Alifbo bo‘yicha"))}">
            <button type="button" class="tag-alpha-btn is-active" data-letter="">${esc(tagTx("Hammasi"))}</button>
            ${letters.map(l => `<button type="button" class="tag-alpha-btn" data-letter="${esc(l)}">${esc(l)}</button>`).join('')}
          </div>`
        : '';
      view.innerHTML = `<div class="tags-page tag-detail-page">
        <div class="tags-head tag-detail-head">
          <a class="tags-back" href="#/tags">${esc(tagTx("← Barcha bo‘limlar"))}</a>
          <div class="tag-title-row">
            <h1 class="tags-title">${esc(capTag(tagTx(tag)))}</h1>
            <span class="tags-sub tag-inline-count" id="tag-count"></span>
          </div>
        </div>
        <div class="tag-controls">
          <input id="tag-filter" class="tag-filter tag-filter-compact" type="search" placeholder="${esc(tagTx("Bo‘limda filtrlash…"))}" autocomplete="off">
          ${alphaHtml}
        </div>
        <div class="tag-words tag-words-index" id="tag-words"></div>
        <div id="tag-sentinel" style="height:1px"></div>
      </div>`;
      document.title = `${capTag(tagTx(tag))} — Izoh`;
      const input = document.getElementById('tag-filter');
      const applyFilter = () => {
        const subset = activeLetter ? words.filter(w => getLetter(w) === activeLetter) : words;
        mountTagFeed(subset, input ? input.value : '');
      };
      applyFilter();
      if (input) input.addEventListener('input', applyFilter);
      const alphaEl = document.getElementById('tag-alpha');
      if (alphaEl) {
        alphaEl.addEventListener('click', (ev) => {
          const btn = ev.target.closest('.tag-alpha-btn');
          if (!btn) return;
          const next = btn.dataset.letter || '';
          activeLetter = (next && next === activeLetter) ? '' : next;
          alphaEl.querySelectorAll('.tag-alpha-btn').forEach(b => {
            b.classList.toggle('is-active', (b.dataset.letter || '') === activeLetter);
          });
          applyFilter();
        });
      }
      window.scrollTo(0, 0);
      return;
    }

    if (hash.startsWith('#/word/')) {
      const w = decodeURIComponent(hash.slice(7));
      const rec = await findWord(w);
      if (!rec) {
        view.innerHTML = renderNotFound(w);
        document.title = `${w} — topilmadi — Izoh`;
        return;
      }
      view.innerHTML = renderWord(rec);
      resolveInlineXref(rec, view);
      document.title = `${rec.word} — Izoh`;
      window.scrollTo(0, 0);
      return;
    }

    view.innerHTML = renderHome();
  } catch (e) {
    view.innerHTML = `<p class="loading">Xato: ${esc(e.message)}</p>`;
  }
}

// === Search / autocomplete ===
function setupSearch() {
  const input = document.getElementById('search');
  const list = document.getElementById('suggestions');
  const btn = document.getElementById('search-btn');
  let activeIdx = -1;
  let currentSuggestions = [];

  function hide() {
    list.hidden = true;
    list.innerHTML = '';
    activeIdx = -1;
  }

  function show(matches) {
    if (!matches.length) { hide(); return; }
    currentSuggestions = matches;
    list.innerHTML = matches.map((w, i) =>
      `<li data-word="${esc(w)}" data-idx="${i}">${fmtHeadwordHtml(w)}</li>`
    ).join('');
    list.hidden = false;
    activeIdx = -1;
  }

  function search(query) {
    if (!INDEX.length) return [];
    const q = normSearch(query.trim());
    if (!q) return [];
    const exact = [];
    const prefix = [];
    const contains = [];
    for (let i = 0; i < INDEX_LOWER.length; i++) {
      const lw = INDEX_LOWER[i];
      if (lw === q) exact.push(INDEX[i]);
      else if (lw.startsWith(q)) {
        if (prefix.length < 20) prefix.push(INDEX[i]);
      } else if (lw.includes(q) && contains.length < 10) {
        contains.push(INDEX[i]);
      }
    }
    return [...exact, ...prefix, ...contains].slice(0, 20);
  }

  input.addEventListener('input', e => show(search(e.target.value)));
  input.addEventListener('focus', e => {
    if (e.target.value) show(search(e.target.value));
  });

  input.addEventListener('keydown', e => {
    if (list.hidden) {
      if (e.key === 'Enter' && input.value.trim()) {
        const matches = search(input.value);
        if (matches.length) go(matches[0]);
      }
      return;
    }
    const items = list.querySelectorAll('li');
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      activeIdx = (activeIdx + 1) % items.length;
      updateActive(items);
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      activeIdx = (activeIdx - 1 + items.length) % items.length;
      updateActive(items);
    } else if (e.key === 'Enter') {
      e.preventDefault();
      if (activeIdx >= 0) go(currentSuggestions[activeIdx]);
      else if (currentSuggestions.length) go(currentSuggestions[0]);
    } else if (e.key === 'Escape') {
      hide();
      input.blur();
    }
  });

  function updateActive(items) {
    items.forEach((li, i) => li.classList.toggle('active', i === activeIdx));
    if (activeIdx >= 0) items[activeIdx].scrollIntoView({ block: 'nearest' });
  }

  list.addEventListener('mousedown', e => {
    const li = e.target.closest('li');
    if (li && li.dataset.word) {
      e.preventDefault();
      go(li.dataset.word);
    }
  });

  btn.addEventListener('click', () => {
    const matches = search(input.value);
    if (matches.length) go(matches[0]);
  });

  document.addEventListener('click', e => {
    if (!e.target.closest('.search-wrap')) hide();
  });

  function go(word) {
    input.value = '';
    hide();
    input.blur();
    location.hash = '#/word/' + encodeURIComponent(word);
  }
}

// === Service Worker (PWA) ===
function setupSW() {
  if (!('serviceWorker' in navigator)) return;
  // Auto-reload when a new SW takes control (after deploy)
  let reloading = false;
  navigator.serviceWorker.addEventListener('controllerchange', () => {
    if (reloading) return;
    reloading = true;
    location.reload();
  });
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('sw.js').then(reg => {
      // If an update is found, ask it to activate immediately
      reg.addEventListener('updatefound', () => {
        const nw = reg.installing;
        if (!nw) return;
        nw.addEventListener('statechange', () => {
          if (nw.state === 'installed' && navigator.serviceWorker.controller) {
            nw.postMessage('skipWaiting');
          }
        });
      });
    }).catch(err => console.warn('SW register failed:', err));
  });
}

// === Settings panel ===
function setupSettings() {
  const btn = document.getElementById('settings-btn');
  const panel = document.getElementById('settings-panel');
  if (!btn || !panel) return;

  // Toggle panel
  btn.addEventListener('click', (e) => {
    e.stopPropagation();
    const isOpen = !panel.hidden;
    panel.hidden = isOpen;
    btn.classList.toggle('active', !isOpen);
  });

  // Close on outside click
  document.addEventListener('click', (e) => {
    if (panel.hidden) return;
    const wrap = document.querySelector('.settings-wrap');
    if (wrap && !wrap.contains(e.target)) {
      panel.hidden = true;
      btn.classList.remove('active');
    }
  });
}

// === Theme (tungi/tongi rejim) ===
function setupTheme() {
  const btn = document.getElementById('theme-toggle');
  if (!btn) return;
  const mq = window.matchMedia('(prefers-color-scheme: dark)');
  mq.addEventListener('change', e => {
    if (localStorage.getItem('theme') !== 'light' && localStorage.getItem('theme') !== 'dark') {
      document.documentElement.setAttribute('data-theme', 'light');
    }
  });
  btn.addEventListener('click', () => {
    const next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    try { localStorage.setItem('theme', next); } catch (e) {}
  });
}

// === Script toggle ===
function setupScript() {
  const btn = document.getElementById('script-toggle');
  const label = document.getElementById('script-label');
  const indicator = document.getElementById('scr-indicator');
  if (!btn) return;

  function apply() {
    document.documentElement.setAttribute('data-script', SCRIPT);
    const isKiril = SCRIPT === 'kiril';
    if (label) label.textContent = isKiril ? 'Kirill' : 'Lotin';
    if (indicator) indicator.textContent = isKiril ? 'Ў' : "O'";
    const logoText = document.querySelector('.logo-text');
    if (logoText) logoText.innerHTML = isKiril ? 'Ўзбек тилининг<br>изоҳли луғати' : 'O‘zbek tilining<br>izohli lug‘ati';
    const searchEl = document.getElementById('search');
    if (searchEl) searchEl.placeholder = isKiril ? 'Сўзларни қидиринг (лотин ёки кирилл)…' : 'So‘zlarni qidiring (lotin yoki kirill)…';
    route();
  }

  try {
    const saved = localStorage.getItem('script');
    if (saved === 'kiril' || saved === 'lotin') SCRIPT = saved;
  } catch (e) {}

  document.documentElement.setAttribute('data-script', SCRIPT);
  apply();

  btn.addEventListener('click', () => {
    SCRIPT = SCRIPT === 'kiril' ? 'lotin' : 'kiril';
    try { localStorage.setItem('script', SCRIPT); } catch (e) {}
    apply();
  });
}

// === Font size ===
const SIZES = ['small', 'medium', 'large'];
const SIZE_LABELS = { small: 'Kichik', medium: "O'rtacha", large: 'Katta' };
let FONT_SIZE = 'medium';

function setupSize() {
  const dec = document.getElementById('size-dec');
  const inc = document.getElementById('size-inc');
  const label = document.getElementById('size-label');
  if (!dec || !inc) return;

  try {
    const saved = localStorage.getItem('fontSize');
    if (SIZES.includes(saved)) FONT_SIZE = saved;
  } catch (e) {}

  function apply() {
    document.documentElement.setAttribute('data-font-size', FONT_SIZE);
    if (label) label.textContent = SIZE_LABELS[FONT_SIZE] || FONT_SIZE;
  }

  apply();

  dec.addEventListener('click', () => {
    const idx = SIZES.indexOf(FONT_SIZE);
    if (idx > 0) {
      FONT_SIZE = SIZES[idx - 1];
      try { localStorage.setItem('fontSize', FONT_SIZE); } catch (e) {}
      apply();
    }
  });

  inc.addEventListener('click', () => {
    const idx = SIZES.indexOf(FONT_SIZE);
    if (idx < SIZES.length - 1) {
      FONT_SIZE = SIZES[idx + 1];
      try { localStorage.setItem('fontSize', FONT_SIZE); } catch (e) {}
      apply();
    }
  });
}

// === Random word ===
function setupRandom() {
  const btn = document.getElementById('random-btn');
  if (!btn) return;
  btn.addEventListener('click', () => {
    if (!INDEX.length) return;
    const word = INDEX[Math.floor(Math.random() * INDEX.length)];
    location.hash = '#/word/' + encodeURIComponent(word);
  });
}

// === Init ===
async function init() {
  setupTheme();
  setupScript();
  setupSize();
  setupSettings();
  setupSearch();
  setupRandom();
  setupTagsBtn();
  setupSW();
  await loadIndex();
  window.addEventListener('hashchange', route);
  route();
}

init();
