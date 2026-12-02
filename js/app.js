// ===== Math Journey app (vanilla JS, hash routing, progress in localStorage) =====
const app = document.getElementById('app');
const KEY = 'mm_progress_v1';

// ---------- progress ----------
function load() {
  try { return JSON.parse(localStorage.getItem(KEY)) || { stations: {} }; } catch (e) { return { stations: {} }; }
}
let P = load();
function save() { try { localStorage.setItem(KEY, JSON.stringify(P)); } catch (e) {} updateStars(); }
function sp(id) {
  if (!P.stations[id]) P.stations[id] = { video: false, game: { stars: 0, plays: 0 }, quiz: { stars: 0, best: 0, attempts: 0, total: 0 }, mistakes: [], seconds: 0, last: null };
  return P.stations[id];
}
function totalStars() { return Object.values(P.stations).reduce((s, x) => s + (x.game?.stars || 0) + (x.quiz?.stars || 0), 0); }
function updateStars() { document.getElementById('starCount').textContent = '⭐ ' + totalStars(); }
function hasContent(st) { return !!(st.video || st.game || st.quiz); }
function complete(st) { const p = sp(st.id); return (!st.game || p.game.stars > 0) && (!st.quiz || p.quiz.stars > 0); }
function unlocked(i) { return i === 0 || (hasContent(STATIONS[i]) && complete(STATIONS[i - 1])); }
function starsHTML(n, max = 3) { let s = ''; for (let i = 0; i < max; i++) s += i < n ? '⭐' : '<span class="off">⭐</span>'; return s; }

// time on task
let activeStation = null;
setInterval(() => {
  if (activeStation && document.visibilityState === 'visible') { sp(activeStation).seconds += 5; save(); }
}, 5000);

// ---------- helpers ----------
const h = (html) => { app.innerHTML = html; window.scrollTo(0, 0); };
const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
function confetti(n = 80) {
  const box = document.getElementById('confetti');
  const cols = ['#ff8a3d', '#22a6b3', '#7c5cd6', '#f05478', '#ffc83c', '#3cb371'];
  for (let i = 0; i < n; i++) {
    const c = document.createElement('i');
    c.style.left = Math.random() * 100 + 'vw';
    c.style.background = cols[i % cols.length];
    c.style.animationDuration = 1.8 + Math.random() * 1.6 + 's';
    c.style.animationDelay = Math.random() * 0.4 + 's';
    box.appendChild(c);
    setTimeout(() => c.remove(), 4000);
  }
}
function stickHTML({ parts, filled = 0, color, readonly = false, small = false }) {
  const col = color || COLORS[parts] || '#ff8a3d';
  let segs = '';
  for (let i = 0; i < parts; i++) {
    const on = i < filled;
    segs += readonly
      ? `<div class="seg" style="background:${on ? col : '#fff'}"></div>`
      : `<button class="seg" data-i="${i}" data-on="${on ? 1 : 0}" aria-label="חלק ${i + 1}" style="background:${on ? col : '#fff'}"></button>`;
  }
  return `<div class="rocket ${small ? 'small' : ''}"><div class="tail"></div>` +
    `<div class="stick ${readonly ? 'readonly' : ''}" data-color="${col}">${segs}</div><div class="nose"></div></div>`;
}
function bindStick(el) {
  const col = el.dataset.color;
  $$('.seg', el).forEach(b => b.addEventListener('click', () => {
    const on = b.dataset.on !== '1';
    b.dataset.on = on ? '1' : '0';
    b.style.background = on ? col : '#fff';
    on ? Sound.pop() : Sound.unpop();
    b.classList.remove('pop'); void b.offsetWidth; b.classList.add('pop');
  }));
}
const countOn = (el) => $$('.seg', el).filter(b => b.dataset.on === '1').length;

// rocket picture: parts light up as missions are completed
function rocketSVG(done, big = false) {
  const on = (p, c) => done.includes(p) ? `fill="${c}" stroke="#2d3454"` : `fill="#ece3d3" stroke="#c9bda8" stroke-dasharray="5 4"`;
  return `<svg class="rocket-svg ${big ? 'big' : ''}" viewBox="0 0 120 260" role="img" aria-label="טיל החץ">
    <path d="M42 214 Q60 258 78 214 Z" ${on('flame', '#ffc83c')} stroke-width="3"/>
    <path d="M30 128 L30 192 L8 216 L8 160 Z" ${on('fins', '#7c5cd6')} stroke-width="4" stroke-linejoin="round"/>
    <path d="M90 128 L90 192 L112 216 L112 160 Z" ${on('fins', '#7c5cd6')} stroke-width="4" stroke-linejoin="round"/>
    <rect x="36" y="182" width="48" height="32" rx="6" ${on('engine', '#22a6b3')} stroke-width="4"/>
    <rect x="30" y="70" width="60" height="114" rx="8" ${on('body', '#ff8a3d')} stroke-width="4"/>
    ${done.includes('body') ? '<circle cx="60" cy="110" r="13" fill="#fff" stroke="#2d3454" stroke-width="4"/>' : ''}
    <path d="M60 8 L92 72 L28 72 Z" ${on('nose', '#f05478')} stroke-width="4" stroke-linejoin="round"/>
  </svg>`;
}

// ---------- screens ----------
function viewMap() {
  activeStation = null;
  const doneParts = STATIONS.filter(st => hasContent(st) && complete(st)).map(st => st.part);
  let reached = 0;
  STATIONS.forEach((st, i) => { if (hasContent(st) && unlocked(i)) reached = i; });
  const markers = STATIONS.map((st, i) => {
    const [x, y] = STATION_POS[i];
    const ok = unlocked(i) && hasContent(st);
    const done = hasContent(st) && complete(st);
    const p = sp(st.id);
    const stars = (p.game.stars || 0) + (p.quiz.stars || 0);
    const state = done ? 'done' : ok ? 'current' : 'locked';
    const building = !hasContent(st) && (i === 0 || complete(STATIONS[i - 1]));
    const status = building ? '🚧 בבנייה – בקרוב!' : !hasContent(st) ? 'בקרוב' : !ok ? '🔒 נעול' : done ? `הותקן! ${stars} ⭐` : stars ? `בעבודה… ${stars} ⭐` : 'לחצו להתחיל';
    return `<button class="mk ${state} tag-${STATION_TAG[i]}" style="left:${x / SCENE_W * 100}%;top:${y / SCENE_H * 100}%"
        ${ok ? `data-go="#/s/${st.id}"` : 'disabled'} aria-label="משימה ${i + 1}: ${st.mission}">
      <span class="dot" style="--c:${st.color}">${done ? '✓' : ok ? st.emoji : building ? '🚧' : '🔒'}</span>
      <span class="tag"><b>משימה ${i + 1}</b><span>${st.mission}</span><small>${st.title} · ${status}</small></span>
    </button>`;
  }).join('');
  h(`<div class="map-head">
      <h1>בונים את טיל החץ!</h1>
      <p class="sub">מתחילים במעבדה למטה וטסים עד החלל.<br><b>${doneParts.length} מתוך ${STATIONS.length}</b> חלקים כבר הותקנו בטיל שעל כן השיגור.</p>
    </div>
    <div class="scene">${sceneSVG(doneParts, doneParts.length, reached)}${markers}</div>
    <div class="row"><button class="btn ghost" id="muteBtn">${Sound.muted ? '🔇 צלילים כבויים' : '🔊 צלילים פועלים'}</button></div>
    <button class="parents-link" data-go="#/parents">אזור הורים</button>`);
  $('#muteBtn').onclick = (e) => { const m = Sound.toggleMute(); e.target.textContent = m ? '🔇 צלילים כבויים' : '🔊 צלילים פועלים'; };
  const cur = $('.mk.current') || $$('.mk.done').pop();
  if (cur) setTimeout(() => cur.scrollIntoView({ block: 'center', behavior: 'smooth' }), 150);
}

function viewStation(id) {
  const st = STATIONS.find(s => s.id === id); if (!st) return go('#/');
  activeStation = id;
  const p = sp(id); p.last = Date.now(); save();
  const steps = [];
  if (st.video) steps.push({ key: 'video', title: 'תדריך משימה (סרטון)', meta: st.video.title, done: p.video, color: '#7c5cd6' });
  if (st.game) steps.push({ key: 'game', title: st.game.title, meta: p.game.stars ? starsHTML(p.game.stars) : 'מרכיבים חלקים בגוף הטיל', done: p.game.stars > 0, color: '#ff8a3d' });
  if (st.quiz) steps.push({ key: 'quiz', title: st.quiz.title, meta: p.quiz.stars ? starsHTML(p.quiz.stars) : `${st.quiz.count} שאלות`, done: p.quiz.stars > 0, color: '#22a6b3' });
  h(`<h1>משימה ${STATIONS.indexOf(st) + 1}: ${st.mission}</h1><p class="sub">${st.title}<br>${st.intro || ''}</p>
    <div class="steps">${steps.map((s, i) => `
      <button class="step ${s.done ? 'done' : ''}" data-go="#/s/${id}/${s.key}">
        <div class="num" style="background:${s.color}"><span>${i + 1}</span></div>
        <div><div class="title">${s.title}</div><div class="meta">${s.meta}</div></div>
      </button>`).join('')}
    </div>`);
}

function viewVideo(id) {
  const st = STATIONS.find(s => s.id === id); const p = sp(id); activeStation = id;
  h(`<h2>🎬 ${st.video.title}</h2>
    <div class="video-wrap"><video id="vid" src="${st.video.src}" poster="${st.video.poster || ''}" controls playsinline preload="metadata"></video></div>
    <div class="row">
      <button class="btn green" id="next" ${p.video ? '' : 'disabled'}>לעבודה! ▶</button>
    </div>
    <p class="sub" id="hint" style="margin-top:12px">${p.video ? '' : 'צפו בתדריך עד הסוף כדי להתחיל לבנות'}</p>`);
  const v = $('#vid');
  const done = () => {
    if (!p.video) { p.video = true; save(); Sound.good(); }
    $('#next').disabled = false; $('#hint').textContent = 'קיבלתם את התדריך – אפשר להתחיל לבנות!';
  };
  v.addEventListener('ended', done);
  v.addEventListener('timeupdate', () => { if (v.duration && v.currentTime / v.duration > 0.9) done(); });
  $('#next').onclick = () => go(`#/s/${id}/${st.game ? 'game' : 'quiz'}`);
}

function viewGame(id) {
  const st = STATIONS.find(s => s.id === id); activeStation = id;
  const rounds = st.game.rounds;
  let r = 0, mistakes = 0, roundMistakes = 0;

  function render() {
    const R = rounds[r];
    roundMistakes = 0;
    let body;
    if (R.type === 'fill') {
      const msg = R.n === R.parts ? `בנו את כל גוף הטיל – ${LTR(F(R.n, R.parts))}` : `בנו ${LTR(F(R.n, R.parts))} מגוף הטיל`;
      body = `<div class="prompt">${msg}</div>${stickHTML({ parts: R.parts })}
        <div class="stick-label">גוף הטיל מחולק ל־${R.parts} חלקים שווים. לחצו על חלק כדי להרכיב אותו.</div>`;
    } else {
      const [tp, tn] = R.top;
      body = `<div class="prompt">בנו בטיל התחתון חלק <u>שווה</u> למה שבנוי בטיל העליון</div>
        ${stickHTML({ parts: tp, filled: tn, readonly: true, small: true })}
        <div class="stick-label">${LTR(F(tn, tp))}</div>
        ${stickHTML({ parts: R.bottom })}
        <div class="stick-label">הטיל התחתון מחולק ל־${R.bottom} חלקים</div>`;
    }
    h(`<h2>🔧 ${st.game.title}</h2>
      <div class="progress"><div style="width:${(r / rounds.length) * 100}%"></div></div>
      <div class="card" id="card">${body}
        <div class="feedback" id="fb"></div>
        <div class="row"><button class="btn orange" id="check">בדיקה ✓</button></div>
      </div>`);
    const sticks = $$('.stick:not(.readonly)');
    sticks.forEach(bindStick);
    $('#check').onclick = () => check(R, sticks[0]);
  }

  function check(R, stick) {
    const c = countOn(stick);
    const fb = $('#fb');
    let ok, hint = '';
    if (R.type === 'fill') {
      ok = c === R.n;
      hint = c > R.n ? 'הרכבתם יותר מדי חלקים' : 'צריך להרכיב עוד';
      if (roundMistakes >= 1) hint = `המונה הוא ${R.n} – הרכיבו ${R.n} חלקים בדיוק`;
    } else {
      const [tp, tn] = R.top;
      ok = c * tp === tn * R.bottom;
      const need = tn * R.bottom / tp;
      hint = c * tp > tn * R.bottom ? 'יותר מדי – השוו לאורך הבנוי בטיל העליון' : 'עוד קצת – השוו לאורך הבנוי בטיל העליון';
      if (roundMistakes >= 1) hint = `רמז: צריך ${need} חלקים בנויים`;
    }
    if (ok) {
      Sound.good();
      fb.className = 'feedback good';
      fb.innerHTML = pick(['נכון! 🎉', 'מצוין! ⭐', 'כל הכבוד! 👏', 'בדיוק! 🙌']) +
        (R.type === 'equal' ? ` &nbsp; ${LTR(F(R.top[1], R.top[0]) + ' = ' + F(c, R.bottom))}` : '');
      $('#check').disabled = true;
      $$('.seg').forEach(b => b.disabled = true);
      setTimeout(() => { r++; r < rounds.length ? render() : finish(); }, 1500);
    } else {
      Sound.bad(); mistakes++; roundMistakes++;
      fb.className = 'feedback bad'; fb.textContent = hint;
      const card = $('#card'); card.classList.remove('shake'); void card.offsetWidth; card.classList.add('shake');
    }
  }

  function finish() {
    const stars = mistakes <= 1 ? 3 : mistakes <= 4 ? 2 : 1;
    const p = sp(id); p.game.plays++; p.game.stars = Math.max(p.game.stars, stars); save();
    Sound.win(); confetti();
    h(`<h1>גוף הטיל הורכב! 🔧</h1>
      <div class="result-stars">${starsHTML(stars)}</div>
      <p class="sub">${mistakes === 0 ? 'בלי אף טעות – אלופים!' : `${mistakes} טעויות בדרך – וזה בסדר, ככה לומדים`}</p>
      <div class="row">
        <button class="btn green" data-go="#/s/${id}/quiz">לבדיקת המהנדסים ▶</button>
        <button class="btn ghost" id="again">שוב 🔁</button>
      </div>`);
    $('#again').onclick = () => viewGame(id);
  }
  render();
}

function viewQuiz(id) {
  const st = STATIONS.find(s => s.id === id); activeStation = id;
  const gens = [];
  while (gens.length < st.quiz.count) gens.push(...shuffle(st.quiz.generators));
  const qs = gens.slice(0, st.quiz.count).map(g => g());
  let i = 0, score = 0;
  const wrongList = [];

  function render() {
    const q = qs[i];
    const vis = (q.visual || []).map(v => stickHTML({ ...v, readonly: true, small: true }) + (v.label ? `<div class="stick-label">${v.label}</div>` : '')).join('');
    h(`<h2>❓ ${st.quiz.title}</h2>
      <div class="progress"><div style="width:${(i / qs.length) * 100}%"></div></div>
      <div class="card">
        <div class="sub" style="margin:0">שאלה ${i + 1} מתוך ${qs.length}</div>
        <div class="prompt">${q.prompt}</div>
        ${vis ? `<div class="q-visual">${vis}</div>` : ''}
        <div class="options">${q.options.map((o, k) => `<button class="opt" data-k="${k}">${o.html}</button>`).join('')}</div>
        <div class="feedback" id="fb"></div>
        <div class="row" id="nextRow" style="display:none"><button class="btn" id="next">${i + 1 < qs.length ? 'הבא ◀' : 'לתוצאות 🏁'}</button></div>
      </div>`);
    $$('.opt').forEach(b => b.onclick = () => answer(q, +b.dataset.k));
  }

  function answer(q, k) {
    const btns = $$('.opt'); btns.forEach(b => b.disabled = true);
    const right = q.options.findIndex(o => o.correct);
    btns[right].classList.add('correct');
    const fb = $('#fb');
    if (k === right) { score++; Sound.good(); fb.className = 'feedback good'; fb.textContent = pick(['נכון! 🎉', 'יפה מאוד! ⭐', 'צדקתם! 👏']); }
    else {
      btns[k].classList.add('wrong'); Sound.bad();
      fb.className = 'feedback bad'; fb.textContent = 'לא נורא – התשובה הנכונה מסומנת בירוק';
      const tmp = document.createElement('div'); tmp.innerHTML = q.prompt;
      tmp.querySelectorAll('.mixed').forEach(m => { const s = m.querySelectorAll('span span'); m.textContent = ` ${m.querySelector('.whole').textContent} ו־${s[0].textContent}/${s[1].textContent} `; });
      tmp.querySelectorAll('.frac').forEach(f => { const s = f.querySelectorAll('span'); f.textContent = ` ${s[0].textContent}/${s[1].textContent} `; });
      wrongList.push(tmp.textContent.replace(/\s+/g, ' ').trim());
    }
    $('#nextRow').style.display = '';
    $('#next').onclick = () => { i++; i < qs.length ? render() : finish(); };
  }

  function finish() {
    const n = qs.length;
    const stars = score === n ? 3 : score >= n * 0.75 ? 2 : score >= n * 0.5 ? 1 : 0;
    const p = sp(id);
    p.quiz.attempts++; p.quiz.total = n; p.quiz.best = Math.max(p.quiz.best, score); p.quiz.stars = Math.max(p.quiz.stars, stars);
    p.mistakes = [...wrongList.map(t => ({ t, at: Date.now() })), ...p.mistakes].slice(0, 15);
    save();
    if (stars > 0) { Sound.win(); confetti(stars * 40); }
    const doneNow = complete(st);
    h(`<h1>${stars === 0 ? 'כמעט! ננסה שוב?' : doneNow ? `משימה הושלמה! 🚀` : 'כל הכבוד!'}</h1>
      ${stars > 0 && doneNow ? `<p class="sub" style="font-size:1.2rem">${st.mission} הותקן בטיל החץ!</p><div class="center">${rocketSVG(STATIONS.filter(x => hasContent(x) && complete(x)).map(x => x.part), true)}</div>` : ''}
      <div class="result-stars">${starsHTML(stars)}</div>
      <p class="sub" style="font-size:1.3rem">${score} תשובות נכונות מתוך ${n}</p>
      <div class="row">
        <button class="btn green" data-go="#/">לטיל שלי 🚀</button>
        <button class="btn ghost" id="again">בדיקה חדשה 🔁</button>
      </div>`);
    $('#again').onclick = () => viewQuiz(id);
  }
  render();
}

function viewParents() {
  activeStation = null;
  const a = rnd(6, 9), b = rnd(6, 9);
  h(`<h1>אזור הורים</h1><div class="card center">
      <p>כדי להיכנס, פתרו: <b class="ltr">${a} × ${b}</b></p>
      <input class="gate" id="gate" inputmode="numeric" autocomplete="off">
      <div class="row"><button class="btn" id="enter">כניסה</button></div></div>`);
  $('#enter').onclick = () => { if (+$('#gate').value === a * b) parentsReport(); else { $('#gate').value = ''; Sound.bad(); } };
}
function fmtTime(s) { const m = Math.round(s / 60); return m < 1 ? 'פחות מדקה' : `${m} דק׳`; }
function parentsReport() {
  const rows = STATIONS.filter(hasContent).map(st => {
    const p = sp(st.id);
    return `<tr><td><b>${st.title}</b></td>
      <td>${p.video ? '✅' : '—'}</td>
      <td>${p.game.stars ? '⭐'.repeat(p.game.stars) : '—'}</td>
      <td>${p.quiz.attempts ? `<span class="ltr">${p.quiz.best}/${p.quiz.total}</span> (${p.quiz.attempts} ניסיונות)` : '—'}</td>
      <td>${fmtTime(p.seconds)}</td></tr>`;
  }).join('');
  const mistakes = STATIONS.filter(hasContent).flatMap(st => sp(st.id).mistakes.slice(0, 8).map(m => `<li>${m.t}</li>`)).join('');
  h(`<h1>אזור הורים</h1>
    <div class="card"><table class="table">
      <tr><th>תחנה</th><th>סרטון</th><th>משחק</th><th>חידון (שיא)</th><th>זמן</th></tr>${rows}</table></div>
    <h2 style="margin-top:22px">שאלות אחרונות שהיו קשות</h2>
    <div class="card">${mistakes ? `<ul>${mistakes}</ul>` : '<p class="center">עדיין אין טעויות רשומות</p>'}</div>
    <div class="row"><button class="btn ghost" data-go="#/">חזרה</button><button class="btn" style="background:var(--pink)" id="reset">איפוס התקדמות</button></div>
    <p class="sub" style="margin-top:16px">ההתקדמות נשמרת רק במכשיר הזה ובדפדפן הזה.</p>`);
  $('#reset').onclick = () => { if (confirm('למחוק את כל ההתקדמות?')) { P = { stations: {} }; save(); go('#/'); } };
}

// ---------- router ----------
function go(hash) { if (location.hash === hash) route(); else location.hash = hash; }
function route() {
  const parts = (location.hash || '#/').slice(2).split('/').filter(Boolean);
  if (parts[0] === 's' && parts[1]) {
    const st = STATIONS.find(s => s.id === parts[1]);
    const idx = STATIONS.indexOf(st);
    if (!st || !hasContent(st) || !unlocked(idx)) return viewMap();
    if (parts[2] === 'video' && st.video) return viewVideo(st.id);
    if (parts[2] === 'game' && st.game) return viewGame(st.id);
    if (parts[2] === 'quiz' && st.quiz) return viewQuiz(st.id);
    return viewStation(st.id);
  }
  if (parts[0] === 'parents') return viewParents();
  viewMap();
}
document.addEventListener('click', (e) => {
  const t = e.target.closest('[data-go]');
  if (t && !t.disabled) { e.preventDefault(); go(t.dataset.go); }
});
document.getElementById('homeBtn').onclick = () => go('#/');
window.addEventListener('hashchange', route);
updateStars();
route();
