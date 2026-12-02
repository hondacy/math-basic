// ===== Content =====
// To add a new chapter: add an object to STATIONS with video / game / quiz.

// helpers to write fractions as HTML
function F(n, d) { return `<span class="frac"><span>${n}</span><span>${d}</span></span>`; }
function M(w, n, d) { return `<span class="mixed"><span class="whole">${w}</span>${F(n, d)}</span>`; }
function LTR(html) { return `<span class="ltr">${html}</span>`; }

const WORDS = { 2: 'חצי', 3: 'שליש', 4: 'רבע', 5: 'חמישית', 6: 'שישית', 8: 'שמינית', 10: 'עשירית', 12: 'שתים־עשרה' };
const COLORS = { 2: '#7c5cd6', 3: '#ff8a3d', 4: '#f05478', 5: '#3cb371', 6: '#22a6b3', 8: '#e0a800', 12: '#8a6d3b' };

function shuffle(a) { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
function rnd(a, b) { return a + Math.floor(Math.random() * (b - a + 1)); }

// ---------- quiz generators for "fractions part A" ----------
const fractionsAQuestions = [
  // 1. which fraction is colored (picture)
  () => {
    const d = pick([3, 6, 4, 5, 8]); const n = rnd(1, d - 1);
    const cands = [[d - n, d], [n + 1, d], [n - 1, d], [n, d === 6 ? 3 : 6], [n, d + 1], [d, n]];
    const seen = new Set([`${n}/${d}`]); const wrong = [];
    for (const [a, b] of shuffle(cands)) {
      const k = `${a}/${b}`;
      if (a < 1 || seen.has(k) || a * d === n * b) continue; // skip duplicates and equal fractions
      seen.add(k); wrong.push([a, b]); if (wrong.length === 3) break;
    }
    return {
      prompt: 'איזה חלק מגוף הטיל כבר בנוי?',
      visual: [{ parts: d, filled: n }],
      options: shuffle([{ html: F(n, d), correct: true }, ...wrong.map(([a, b]) => ({ html: F(a, b) }))])
    };
  },
  // 2. name of a part
  () => {
    const d = pick([3, 6, 4, 5]);
    const others = shuffle(Object.keys(WORDS).map(Number).filter(x => x !== d && x <= 8)).slice(0, 3);
    return {
      prompt: `מחלקים גוף טיל ל־${d} חלקים שווים. איך נקרא כל חלק?`,
      visual: [{ parts: d, filled: 1 }],
      options: shuffle([{ html: WORDS[d], correct: true }, ...others.map(o => ({ html: WORDS[o] }))])
    };
  },
  // 3. numerator / denominator
  () => {
    const d = pick([3, 6, 5, 8]); const n = rnd(1, d - 1);
    const askDen = Math.random() < 0.5;
    const right = askDen ? d : n;
    const set = new Set([right, askDen ? n : d]);
    let k = 1; while (set.size < 4) { set.add(right + k); if (set.size < 4 && right - k > 0) set.add(right - k); k++; }
    return {
      prompt: `בשבר ${F(n, d)} — מה ${askDen ? 'המכנה' : 'המונה'}?`,
      options: shuffle([...set].slice(0, 4)).map(x => ({ html: String(x), correct: x === right }))
    };
  },
  // 4. equal fractions thirds <-> sixths
  () => {
    const n = rnd(1, 2);
    const wrong = n === 1 ? [F(1, 6), F(3, 6), F(2, 3)] : [F(2, 6), F(3, 6), F(5, 6)];
    return {
      prompt: `איזה שבר שווה ל־${F(n, 3)}?`,
      visual: [{ parts: 3, filled: n }],
      options: shuffle([{ html: F(2 * n, 6), correct: true }, ...wrong.map(h => ({ html: h }))])
    };
  },
  // 5. how many parts in a whole
  () => {
    const d = pick([3, 4, 5, 6, 8]);
    const plural = { 3: 'שלישים', 4: 'רבעים', 5: 'חמישיות', 6: 'שישיות', 8: 'שמיניות' }[d];
    const opts = shuffle([...new Set([d, d + 1, d - 1, d * 2])]).slice(0, 4);
    return {
      prompt: `כמה ${plural} יש בגוף טיל שלם אחד?`,
      options: opts.map(x => ({ html: String(x), correct: x === d }))
    };
  },
  // 6. mixed number from picture
  () => {
    const d = pick([3, 6]); const n = rnd(1, d - 1);
    return {
      prompt: 'כמה טילים בנינו? בחרו את המספר המתאים',
      visual: [{ parts: 1, filled: 1, color: '#7c5cd6' }, { parts: d, filled: n }],
      options: shuffle([
        { html: M(1, n, d), correct: true },
        { html: F(n, d) },
        { html: M(2, n, d) },
        { html: M(1, d - n === n ? n + 1 : d - n, d) }
      ])
    };
  },
  // 7. compare: more or less than half (intuitive)
  () => {
    const [n, d, more] = pick([[1, 3, false], [2, 3, true], [1, 6, false], [5, 6, true], [4, 6, true], [2, 6, false]]);
    return {
      prompt: `${F(n, d)} — האם זה יותר מחצי טיל או פחות?`,
      visual: [{ parts: 2, filled: 1, color: '#7c5cd6', label: 'חצי טיל' }, { parts: d, filled: n, label: LTR(F(n, d)) }],
      options: [{ html: 'יותר מחצי', correct: more }, { html: 'פחות מחצי', correct: !more }]
    };
  },
  // 8. whole as fraction
  () => {
    const d = pick([3, 6]);
    return {
      prompt: `${F(d, d)} שווה ל…`,
      options: shuffle([{ html: '1', correct: true }, { html: String(d) }, { html: '0' }, { html: F(1, d) }])
    };
  }
];

// Each chapter = a mission that installs one part of the Arrow rocket.
const STATIONS = [
  {
    id: 'fractions-a',
    title: 'שברים – חלק א׳',
    mission: 'גוף הטיל',
    part: 'body',
    emoji: '🚀',
    color: '#ff8a3d',
    intro: 'גוף הטיל הוא השלם. נבנה אותו חלק אחרי חלק – ונלמד שברים בדרך!',
    video: { src: 'videos/shlishim-veshishiyot.mp4', poster: 'videos/shlishim-veshishiyot.jpg', title: 'שלישים ושישיות' },
    game: {
      title: 'בונים את גוף הטיל',
      rounds: [
        { type: 'fill', parts: 3, n: 1 },
        { type: 'fill', parts: 3, n: 2 },
        { type: 'fill', parts: 6, n: 1 },
        { type: 'fill', parts: 6, n: 5 },
        { type: 'fill', parts: 4, n: 3 },
        { type: 'equal', top: [3, 1], bottom: 6 },
        { type: 'fill', parts: 5, n: 2 },
        { type: 'equal', top: [3, 2], bottom: 6 },
        { type: 'equal', top: [2, 1], bottom: 6 },
        { type: 'fill', parts: 6, n: 6 }
      ]
    },
    quiz: { title: 'בדיקת המהנדסים', count: 8, generators: fractionsAQuestions }
  },
  { id: 'million', title: 'המספרים עד מיליון', mission: 'מנוע הדלק', part: 'engine', emoji: '⛽', color: '#22a6b3' },
  { id: 'gematria', title: 'גימטרייה', mission: 'קוד השיגור', part: 'nose', emoji: '🔐', color: '#7c5cd6' },
  { id: 'detective', title: 'מושית הבלשית', mission: 'מערכת הניווט', part: 'fins', emoji: '🧭', color: '#f05478' },
  { id: 'odd-one', title: 'יוצא מן הכלל', mission: 'בדיקה לפני שיגור', part: 'flame', emoji: '✅', color: '#3cb371' }
];
