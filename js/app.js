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
    <div class="scene">${sceneSVG(doneParts, doneParts.length, reached)}${markers}${birdsHTML()}${moleHTML()}</div>
    <div class="row"><button class="btn ghost" id="muteBtn">${Sound.muted ? '🔇 צלילים כבויים' : '🔊 צלילים פועלים'}</button></div>
    <button class="parents-link" data-go="#/parents">אזור הורים</button>`);
  $('#muteBtn').onclick = (e) => { const m = Sound.toggleMute(); e.target.textContent = m ? '🔇 צלילים כבויים' : '🔊 צלילים פועלים'; };
  bindMole(); bindBirds();
  const cur = $('.mk.current') || $$('.mk.done').pop();
  if (cur) setTimeout(() => cur.scrollIntoView({ block: 'center', behavior: 'smooth' }), 150);
}

// ---------- the joke-telling mole ----------
const pct = (x, y) => `left:${x / SCENE_W * 100}%;top:${y / SCENE_H * 100}%`;
function moleHTML() {
  return `<button class="mole" style="${pct(...MOLE_POS)}" aria-label="החפרפרת – לחצו לבדיחה">
      <svg viewBox="0 0 120 100" aria-hidden="true">
        <g class="paw pl"><ellipse cx="22" cy="80" rx="14" ry="9" fill="#f4b6c2" stroke="#2d3454" stroke-width="3"/></g>
        <g class="paw pr"><ellipse cx="98" cy="80" rx="14" ry="9" fill="#f4b6c2" stroke="#2d3454" stroke-width="3"/></g>
        <ellipse cx="60" cy="62" rx="40" ry="34" fill="#6d4c3d" stroke="#2d3454" stroke-width="4"/>
        <ellipse cx="60" cy="72" rx="24" ry="18" fill="#8d6a58"/>
        <path d="M22,36 Q60,0 98,36 Z" fill="#ffc83c" stroke="#2d3454" stroke-width="4" stroke-linejoin="round"/>
        <rect x="18" y="33" width="84" height="9" rx="4" fill="#ffc83c" stroke="#2d3454" stroke-width="4"/>
        <circle cx="60" cy="20" r="5" fill="#f05478" stroke="#2d3454" stroke-width="2"/>
        <g class="eyes"><circle cx="46" cy="54" r="5" fill="#2d3454"/><circle cx="74" cy="54" r="5" fill="#2d3454"/>
          <circle cx="47.5" cy="52.5" r="1.6" fill="#fff"/><circle cx="75.5" cy="52.5" r="1.6" fill="#fff"/></g>
        <ellipse cx="60" cy="66" rx="9" ry="7" fill="#f05478" stroke="#2d3454" stroke-width="3"/>
        <path class="smile" d="M50,76 Q60,84 70,76" fill="none" stroke="#2d3454" stroke-width="3" stroke-linecap="round"/>
        <circle cx="38" cy="68" r="5" fill="#f4b6c2" opacity=".7"/><circle cx="82" cy="68" r="5" fill="#f4b6c2" opacity=".7"/>
      </svg>
      <span class="dirt d1"></span><span class="dirt d2"></span><span class="dirt d3"></span>
    </button>
    <div class="mole-hint" style="${pct(MOLE_POS[0] + 70, MOLE_POS[1] - 4)}">לחצו עליי! 😄</div>
    <div class="mole-bubble" hidden><div class="mb-setup"></div><div class="mb-punch"></div></div>`;
}
function availableJokes() {
  const out = [];
  STATIONS.forEach((st, i) => { if (hasContent(st) && unlocked(i) && JOKES[st.id]) JOKES[st.id].forEach((j, k) => out.push({ id: `${st.id}:${k}`, j })); });
  return out;
}
function bindMole() {
  const mole = $('.mole'), bubble = $('.mole-bubble'); if (!mole) return;
  if (!P.jokes) P.jokes = [];
  if (P.jokes.length) $('.mole-hint').hidden = true;
  let timer = null;
  const say = (setup, punch, cls = '') => {
    clearTimeout(timer);
    bubble.hidden = false; bubble.className = 'mole-bubble ' + cls;
    $('.mb-setup', bubble).textContent = setup;
    const pEl = $('.mb-punch', bubble); pEl.textContent = ''; pEl.classList.remove('show');
    if (punch) timer = setTimeout(() => { pEl.textContent = punch; pEl.classList.add('show'); Sound.good(); mole.classList.add('laugh'); setTimeout(() => mole.classList.remove('laugh'), 1200); }, 2300);
  };
  mole.onclick = () => {
    $('.mole-hint').hidden = true;
    mole.classList.remove('pop'); void mole.offsetWidth; mole.classList.add('pop');
    Sound.pop();
    const avail = availableJokes();
    const next = avail.find(x => !P.jokes.includes(x.id));
    if (next) {
      P.jokes.push(next.id); save();
      say(next.j[0], next.j[1]);
    } else if (avail.length < Object.values(JOKES).flat().length) {
      say('שמעתם את כל הבדיחות שלי בינתיים! 🤭', 'יש לי עוד המון – תעברו לשלב הבא ואספר לכם עוד! 🚀', 'more');
    } else {
      P.jokes = []; save();
      say('וואו, שמעתם את כל 50 הבדיחות שלי! 🏆', 'לחצו שוב – ואתחיל מההתחלה 😄', 'more');
    }
  };
  bubble.onclick = () => { bubble.hidden = true; clearTimeout(timer); };
}

// ---------- birds that get dizzy ----------
function birdsHTML() {
  const cols = ['#3a6fc4', '#f05478', '#ffc83c'];
  return BIRD_POS.map(([x, y], i) => `<button class="bird ${i === 1 ? 'flyer' : ''}" style="${pct(x, y)}" data-i="${i}" aria-label="ציפור">
      <span class="bird-body"><svg viewBox="0 0 60 44" aria-hidden="true">
        <ellipse cx="28" cy="26" rx="20" ry="14" fill="${cols[i]}" stroke="#2d3454" stroke-width="3"/>
        <circle cx="44" cy="16" r="10" fill="${cols[i]}" stroke="#2d3454" stroke-width="3"/>
        <path d="M53,15 L60,18 L53,21 Z" fill="#ff8a3d" stroke="#2d3454" stroke-width="2" stroke-linejoin="round"/>
        <circle class="beye" cx="46" cy="13" r="2.6" fill="#2d3454"/>
        <path class="xeye" d="M43,10 l6,6 M49,10 l-6,6" stroke="#2d3454" stroke-width="2.4"/>
        <path d="M8,22 L0,16 L2,28 Z" fill="${cols[i]}" stroke="#2d3454" stroke-width="2.5" stroke-linejoin="round"/>
        <path class="bwing" d="M18,22 Q28,4 38,22 Z" fill="#fff" fill-opacity=".85" stroke="#2d3454" stroke-width="2.5" stroke-linejoin="round"/>
        <path d="M24,39 v4 M32,39 v4" stroke="#ff8a3d" stroke-width="2.5" stroke-linecap="round"/>
      </svg></span>
      <span class="stars-ring">⭐💫⭐</span>
    </button>`).join('');
}
function bindBirds() {
  $$('.bird').forEach(b => {
    b.onclick = async () => {
      if (b.dataset.busy) return; b.dataset.busy = '1';
      const body = $('.bird-body', b), scene = $('.scene');
      const i = +b.dataset.i, fall = (GROUND_Y - BIRD_POS[i][1]) / SCENE_H * scene.clientHeight;
      Sound.bad(); b.classList.add('hit');
      await body.animate([{ transform: 'translateY(0) rotate(0)' }, { transform: 'translateY(-14px) rotate(540deg)', offset: .35 },
        { transform: `translateY(${fall}px) rotate(1260deg)` }], { duration: 1500, easing: 'ease-in', fill: 'forwards' }).finished;
      Sound.unpop(); b.style.setProperty('--fy', `${fall - 12}px`); b.classList.add('ko');
      await body.animate([{ transform: `translateY(${fall}px) rotate(1260deg)` }, { transform: `translateY(${fall - 6}px) rotate(1265deg)` }, { transform: `translateY(${fall}px) rotate(1260deg)` }],
        { duration: 3000, easing: 'ease-in-out', fill: 'forwards' }).finished;
      b.classList.remove('ko');
      await body.animate([0, -18, 18, -14, 14, -8, 8, 0].map(d => ({ transform: `translateY(${fall}px) rotate(${1260 + d}deg)` })), { duration: 600, fill: 'forwards' }).finished;
      Sound.good();
      await body.animate([{ transform: `translateY(${fall}px) rotate(1260deg)` }, { transform: `translateY(${fall * 0.4}px) rotate(1260deg)`, offset: .5 },
        { transform: 'translateY(0) rotate(1440deg)' }], { duration: 1000, easing: 'ease-out', fill: 'forwards' }).finished;
      body.getAnimations().forEach(an => an.cancel());
      b.classList.remove('hit'); delete b.dataset.busy;
    };
  });
}

function viewStation(id) {
  const st = STATIONS.find(s => s.id === id); if (!st) return go('#/');
  activeStation = id;
  const p = sp(id); p.last = Date.now(); save();
  const steps = [];
  if (st.video) steps.push({ key: 'video', title: 'תדריך משימה (סרטון)', meta: st.video.title, done: p.video, color: '#7c5cd6' });
  if (st.game) steps.push({ key: 'game', title: st.game.title, meta: p.game.stars ? starsHTML(p.game.stars) : (st.game.sub || ''), done: p.game.stars > 0, color: '#ff8a3d' });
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
  let r = 0, mistakes = 0, roundMistakes = 0, locked = false;

  function render() {
    const R = rounds[r], G = GAME_TYPES[R.type];
    roundMistakes = 0; locked = false;
    h(`<h2>🔧 ${st.game.title}</h2>
      <div class="progress"><div style="width:${(r / rounds.length) * 100}%"></div></div>
      <div class="card" id="card">${G.html(R)}
        <div class="feedback" id="fb"></div>
        ${G.choice ? '' : '<div class="row"><button class="btn orange" id="check">בדיקה ✓</button></div>'}
      </div>`);
    const card = $('#card');
    if (G.bind) G.bind(card, R);
    if (G.choice) $$('.opt', card).forEach(b => b.onclick = () => check(R, +b.dataset.k, b));
    else $('#check').onclick = () => check(R);
  }

  function check(R, k, btn) {
    if (locked) return;
    const G = GAME_TYPES[R.type], card = $('#card'), fb = $('#fb');
    const res = G.check(card, R, roundMistakes, k);
    if (res.ok) {
      locked = true;
      Sound.good();
      if (btn) btn.classList.add('correct');
      fb.className = 'feedback good';
      fb.innerHTML = pick(['נכון! 🎉', 'מצוין! ⭐', 'כל הכבוד! 👏', 'בדיוק! 🙌']) + (res.msg ? `<div class="fb-msg">${res.msg}</div>` : '');
      $$('button', card).forEach(b => b.disabled = true);
      setTimeout(() => { r++; r < rounds.length ? render() : finish(); }, res.msg ? 2200 : 1500);
    } else {
      Sound.bad(); mistakes++; roundMistakes++;
      if (btn) { btn.classList.add('wrong'); btn.disabled = true; }
      fb.className = 'feedback bad'; fb.textContent = res.hint;
      card.classList.remove('shake'); void card.offsetWidth; card.classList.add('shake');
    }
  }

  function finish() {
    const stars = mistakes <= 1 ? 3 : mistakes <= 4 ? 2 : 1;
    const p = sp(id); p.game.plays++; p.game.stars = Math.max(p.game.stars, stars); save();
    Sound.win(); confetti();
    h(`<h1>${st.game.done || 'השלב הושלם!'} 🔧</h1>
      <div class="result-stars">${starsHTML(stars)}</div>
      <p class="sub">${mistakes === 0 ? 'בלי אף טעות – אלופים!' : `${mistakes} טעויות בדרך – וזה בסדר, ככה לומדים`}</p>
      <div class="row">
        <button class="btn green" data-go="#/s/${id}/quiz">ל${st.quiz.title} ▶</button>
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
        ${vis ? `<div class="q-visual">${vis}</div>` : ''}${q.extra || ''}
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
    const allDone = STATIONS.every(x => hasContent(x) && complete(x));
    if (stars > 0 && allDone && st === STATIONS[STATIONS.length - 1]) return finale(score, n, stars);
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

function finale(score, n, stars) {
  Sound.win(); setTimeout(() => Sound.win(), 700); confetti(200);
  h(`<div class="finale">
      <div class="finale-burst"></div>
      <h1>יירוט מושלם! 💥</h1>
      <p class="sub" style="font-size:1.25rem">טיל החץ נבנה, שוגר ויירט את המטרה מחוץ לאטמוספירה.<br>השלמתם את כל 5 המשימות!</p>
      <div class="result-stars">${starsHTML(stars)}</div>
      <p class="sub">${score} תשובות נכונות מתוך ${n} בבדיקה האחרונה · סה״כ ${totalStars()} ⭐</p>
      <div class="row"><button class="btn green" data-go="#/">לצפות ביירוט במפה 🚀</button></div>
    </div>`);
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
