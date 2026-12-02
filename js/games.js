// ===== Game round types =====
// Each type: html(R) -> markup inside the game card
//            bind(card, R, api) -> wire up controls (api.check() to grade, api.setAnswer(v) for choice types)
//            check(card, R, tries, answer) -> { ok, hint, msg }
//            choice: true  -> no "check" button; tapping an option grades it

const fmt = (n) => n.toLocaleString('en-US');
const PLACES = [
  { v: 100000, name: 'מאות אלפים', color: '#7c5cd6' },
  { v: 10000, name: 'עשרות אלפים', color: '#f05478' },
  { v: 1000, name: 'אלפים', color: '#ff8a3d' },
  { v: 100, name: 'מאות', color: '#22a6b3' },
  { v: 10, name: 'עשרות', color: '#3cb371' },
  { v: 1, name: 'אחדות', color: '#e0a800' }
];
const GEM = { 'א': 1, 'ב': 2, 'ג': 3, 'ד': 4, 'ה': 5, 'ו': 6, 'ז': 7, 'ח': 8, 'ט': 9, 'י': 10, 'כ': 20, 'ל': 30, 'מ': 40, 'נ': 50, 'ס': 60, 'ע': 70, 'פ': 80, 'צ': 90, 'ק': 100, 'ר': 200, 'ש': 300, 'ת': 400,
  'ך': 20, 'ם': 40, 'ן': 50, 'ף': 80, 'ץ': 90 };
const gemValue = (w) => [...w].reduce((s, ch) => s + (GEM[ch] || 0), 0);
function gemWrite(n) { // standard writing, big -> small, with טו / טז
  let s = '';
  while (n >= 400) { s += 'ת'; n -= 400; }
  for (const [ch, v] of [['ש', 300], ['ר', 200], ['ק', 100]]) if (n >= v) { s += ch; n -= v; }
  if (n === 15) return s + 'טו';
  if (n === 16) return s + 'טז';
  for (const [ch, v] of [['צ', 90], ['פ', 80], ['ע', 70], ['ס', 60], ['נ', 50], ['מ', 40], ['ל', 30], ['כ', 20], ['י', 10]]) if (n >= v) { s += ch; n -= v; break; }
  const ones = ['', 'א', 'ב', 'ג', 'ד', 'ה', 'ו', 'ז', 'ח', 'ט'];
  return s + ones[n];
}
const LIGHT = { blue: '#3a6fc4', orange: '#ff8a3d', red: '#f05478', yellow: '#ffc83c', green: '#3cb371', purple: '#7c5cd6' };
const LIGHT_NAME = { blue: 'כחולה', orange: 'כתומה', red: 'אדומה', yellow: 'צהובה', green: 'ירוקה', purple: 'סגולה' };
function lightHTML(c, num, big = false) {
  return `<span class="light ${big ? 'big' : ''}"><i style="background:${LIGHT[c]}"></i>${num != null ? `<small>${num}</small>` : ''}</span>`;
}
function hexHTML(n, cls = '') { return `<button class="hexpart ${cls}" data-n="${n}"><span>${fmt(n)}</span></button>`; }
function choiceHTML(opts) {
  return `<div class="options">${opts.map((o, k) => `<button class="opt" data-k="${k}">${o.html}</button>`).join('')}</div>`;
}

const GAME_TYPES = {
  // ---------- mission 1: fractions on the rocket body ----------
  fill: {
    html: (R) => {
      const msg = R.n === R.parts ? `בנו את כל גוף הטיל – ${LTR(F(R.n, R.parts))}` : `בנו ${LTR(F(R.n, R.parts))} מגוף הטיל`;
      return `<div class="prompt">${msg}</div>${stickHTML({ parts: R.parts })}
        <div class="stick-label">גוף הטיל מחולק ל־${R.parts} חלקים שווים. לחצו על חלק כדי להרכיב אותו.</div>`;
    },
    bind: (card) => $$('.stick:not(.readonly)', card).forEach(bindStick),
    check: (card, R, tries) => {
      const c = countOn($('.stick:not(.readonly)', card));
      let hint = c > R.n ? 'הרכבתם יותר מדי חלקים' : 'צריך להרכיב עוד';
      if (tries >= 1) hint = `המונה הוא ${R.n} – הרכיבו ${R.n} חלקים בדיוק`;
      return { ok: c === R.n, hint };
    }
  },
  equal: {
    html: (R) => {
      const [tp, tn] = R.top;
      return `<div class="prompt">בנו בטיל התחתון חלק <u>שווה</u> למה שבנוי בטיל העליון</div>
        ${stickHTML({ parts: tp, filled: tn, readonly: true, small: true })}
        <div class="stick-label">${LTR(F(tn, tp))}</div>
        ${stickHTML({ parts: R.bottom })}
        <div class="stick-label">הטיל התחתון מחולק ל־${R.bottom} חלקים</div>`;
    },
    bind: (card) => $$('.stick:not(.readonly)', card).forEach(bindStick),
    check: (card, R, tries) => {
      const [tp, tn] = R.top; const c = countOn($('.stick:not(.readonly)', card));
      const ok = c * tp === tn * R.bottom;
      let hint = c * tp > tn * R.bottom ? 'יותר מדי – השוו לאורך הבנוי בטיל העליון' : 'עוד קצת – השוו לאורך הבנוי בטיל העליון';
      if (tries >= 1) hint = `רמז: צריך ${tn * R.bottom / tp} חלקים בנויים`;
      return { ok, hint, msg: ok ? LTR(F(tn, tp) + ' = ' + F(c, R.bottom)) : '' };
    }
  },

  // ---------- mission 2: fuel tanks (place value up to a million) ----------
  tanks: {
    html: (R) => {
      const start = R.start || 0;
      const digits = String(start).padStart(6, '0').split('').map(Number);
      return `<div class="prompt">${R.prompt || `מלאו בדיוק <span class="ltr num-big">${fmt(R.target)}</span> ליטר`}</div>
        <div class="fuel-total">במנוע: <b class="ltr" id="fuelTotal">${fmt(start)}</b> ליטר</div>
        <div class="tanks ltr-row">${PLACES.map((p, i) => `
          <div class="tankcol" data-i="${i}" style="--c:${p.color}">
            <button class="tbtn plus" aria-label="הוספת מכל של ${fmt(p.v)}">+</button>
            <div class="tankview"><div class="tankfill" style="height:${digits[i] * 10}%"></div><b>${digits[i]}</b></div>
            <button class="tbtn minus" aria-label="הורדת מכל של ${fmt(p.v)}">−</button>
            <div class="tlabel">${fmt(p.v)}</div>
          </div>`).join('')}
        </div>`;
    },
    bind: (card, R) => {
      const counts = String(R.start || 0).padStart(6, '0').split('').map(Number);
      card._counts = counts;
      const upd = () => {
        $$('.tankcol', card).forEach((col, i) => {
          $('b', col).textContent = counts[i];
          $('.tankfill', col).style.height = counts[i] * 10 + '%';
        });
        $('#fuelTotal', card).textContent = fmt(counts.reduce((s, c, i) => s + c * PLACES[i].v, 0));
      };
      $$('.tankcol', card).forEach((col, i) => {
        $('.plus', col).onclick = () => { if (counts[i] < 9) { counts[i]++; Sound.pop(); upd(); } else Sound.bad(); };
        $('.minus', col).onclick = () => { if (counts[i] > 0) { counts[i]--; Sound.unpop(); upd(); } };
      });
    },
    check: (card, R, tries) => {
      const counts = card._counts;
      const total = counts.reduce((s, c, i) => s + c * PLACES[i].v, 0);
      const want = String(R.target).padStart(6, '0').split('').map(Number);
      const wrong = want.findIndex((d, i) => d !== counts[i]);
      let hint = total > R.target ? 'יותר מדי דלק!' : 'חסר עוד דלק';
      if (wrong >= 0) hint += ` בדקו את מכלי ה${PLACES[wrong].name}` + (tries >= 1 ? ` – צריך ${want[wrong]}` : '');
      return { ok: total === R.target, hint };
    }
  },

  // ---------- mission 3: gematria launch code ----------
  letters: {
    html: (R) => `<div class="prompt">${R.prompt || `הקלידו את קוד השיגור: <span class="num-big">${R.target}</span>`}</div>
      <div class="codebox"><span id="codeStr" class="code-str">&nbsp;</span><span class="code-sum">= <b id="codeSum">0</b></span></div>
      <div class="keypad">${'אבגדהוזחטיכלמנסעפצקרשת'.split('').map(ch => `<button class="key" data-ch="${ch}"><b>${ch}</b><small>${GEM[ch]}</small></button>`).join('')}
        <button class="key del" data-del="1" aria-label="מחיקה">⌫</button></div>`,
    bind: (card) => {
      card._code = '';
      const upd = () => { $('#codeStr', card).innerHTML = card._code || '&nbsp;'; $('#codeSum', card).textContent = gemValue(card._code); };
      $$('.key', card).forEach(k => k.onclick = () => {
        if (k.dataset.del) { card._code = card._code.slice(0, -1); Sound.unpop(); }
        else if (card._code.length < 7) { card._code += k.dataset.ch; Sound.pop(); }
        upd();
      });
    },
    check: (card, R, tries) => {
      const code = card._code, v = gemValue(code), std = gemWrite(R.target);
      if (v !== R.target) {
        let hint = v > R.target ? `יצא ${v} – יותר מדי` : `יצא ${v} – חסר עוד ${R.target - v}`;
        if (tries >= 1) hint += ` (רמז: ${std})`;
        return { ok: false, hint };
      }
      if ((R.target === 15 || R.target === 16) && code !== std) return { ok: false, hint: `נכון בחשבון! אבל את ${R.target} כותבים ${std}` };
      const sorted = [...code].every((ch, i, a) => i === 0 || GEM[a[i - 1]] >= GEM[ch]);
      return { ok: true, msg: sorted ? `${code} = ${R.target}` : `נכון! טיפ: כותבים מהגדול לקטן – ${std}` };
    }
  },
  word: {
    choice: true,
    html: (R) => {
      const v = gemValue(R.word);
      const opts = shuffle([...new Set([v, v + 10, Math.max(1, v - 9), v + 100 > 999 ? v - 100 : v + 100, v + 1])].slice(0, 4));
      if (!opts.includes(v)) opts[0] = v;
      R._opts = shuffle(opts).map(x => ({ html: String(x), correct: x === v }));
      return `<div class="prompt">${R.prompt || 'מה הערך של המילה?'}</div>
        <div class="codebox big-word">${R.word}</div>${choiceHTML(R._opts)}`;
    },
    check: (card, R, tries, k) => ({ ok: R._opts[k].correct, hint: `חברו את ערכי כל האותיות: ${[...R.word].map(ch => GEM[ch]).join(' + ')}`, msg: `${R.word} = ${gemValue(R.word)}${R.note ? ' – ' + R.note : ''}` })
  },

  // ---------- mission 4: navigation lights & seats ----------
  beads: {
    choice: true,
    html: (R) => {
      const show = R.show || 9;
      let row = '';
      for (let i = 1; i <= show; i++) row += lightHTML(R.pattern[(i - 1) % R.pattern.length], i);
      const colors = [...new Set(R.pattern)];
      R._opts = colors.map(c => ({ html: `${lightHTML(c, null, true)} ${LIGHT_NAME[c]}`, correct: c === R.pattern[(R.ask - 1) % R.pattern.length] }));
      return `<div class="prompt">נורות הניווט נדלקות לפי דגם חוזר.<br>איזה צבע תהיה <b>נורה ${R.ask}</b>?</div>
        <div class="lights">${row}<span class="dots">…</span></div>${choiceHTML(R._opts)}`;
    },
    check: (card, R, tries, k) => {
      const L = R.pattern.length, base = Math.floor(R.ask / L) * L;
      return { ok: R._opts[k].correct, hint: `רמז: הדגם חוזר כל ${L} נורות. ${base} היא כפולה של ${L}…`,
        msg: `נורה ${R.ask} ${LIGHT_NAME[R.pattern[(R.ask - 1) % L]]}!` };
    }
  },
  seats: {
    choice: true,
    html: (R) => {
      let grid = '';
      for (let n = 1; n <= 12; n++) grid += `<div class="seat ${n % 3 === 0 ? 'win' : ''}">${n}</div>`;
      R._opts = [{ html: '🪟 ליד החלון', v: 0 }, { html: 'באמצע', v: 2 }, { html: '🚶 ליד המעבר', v: 1 }].map(o => ({ ...o, correct: R.ask % 3 === o.v }));
      return `<div class="prompt">בתא הצוות 3 מושבים בכל שורה.<br>איפה נמצא <b>מושב ${R.ask}</b>?</div>
        <div class="cabin"><span class="aisle-l">מעבר</span><div class="seats ltr-row">${grid}</div><span class="win-l">חלון</span></div>${choiceHTML(R._opts)}`;
    },
    check: (card, R, tries, k) => {
      const where = ['ליד החלון', 'ליד המעבר', 'באמצע'][R.ask % 3];
      return { ok: R._opts[k].correct, hint: 'רמז: המושבים ליד החלון הם כפולות של 3 (3, 6, 9…)', msg: `מושב ${R.ask} – ${where}` };
    }
  },

  // ---------- mission 5: quality check (groups, odd one out) ----------
  group: {
    html: (R) => `<div class="prompt">בדיקת איכות! סמנו את כל החלקים בקבוצה:<br><span class="cond">${R.cond}</span></div>
      <div class="parts">${R.nums.map(n => hexHTML(n)).join('')}</div>`,
    bind: (card) => $$('.hexpart', card).forEach(b => b.onclick = () => { b.classList.toggle('on'); b.classList.contains('on') ? Sound.pop() : Sound.unpop(); }),
    check: (card, R, tries) => {
      const chosen = $$('.hexpart.on', card).map(b => +b.dataset.n);
      const want = R.nums.filter(R.test);
      const extra = chosen.filter(n => !R.test(n)), missing = want.filter(n => !chosen.includes(n));
      let hint = extra.length ? `${fmt(extra[0])} לא עומד בתנאי` : `חסרים עוד ${missing.length} חלקים`;
      if (tries >= 1 && missing.length && !extra.length) hint += ` (למשל ${fmt(missing[0])})`;
      return { ok: !extra.length && !missing.length, hint, msg: `בקבוצה: ${want.map(fmt).join(', ')}` };
    }
  },
  odd: {
    choice: true,
    html: (R) => {
      R._opts = R.nums.map(n => ({ html: `<span class="ltr">${fmt(n)}</span>`, correct: n === R.odd }));
      return `<div class="prompt">איזה חלק <b>יוצא דופן</b>?</div>${choiceHTML(R._opts)}`;
    },
    check: (card, R, tries, k) => ({ ok: R._opts[k].correct, hint: R.hint || 'חפשו משהו שמשותף לשלושה מהם', msg: R.why })
  }
};
