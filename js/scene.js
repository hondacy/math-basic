// ===== Home-screen scene: from the rocket lab on the ground up to an interception in space =====
// Coordinates are in a 400 x 1300 viewBox. Station markers are HTML buttons placed on top (percent positions).

const SCENE_W = 400, SCENE_H = 1300;
// bottom (mission 1) -> top (mission 5)
const STATION_POS = [[246, 985], [118, 835], [282, 675], [116, 520], [282, 345]];
const STATION_TAG = ['left', 'right', 'left', 'right', 'left'];
const TARGET_POS = [175, 130];

function seeded(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }

function pathThrough(pts) {
  // Catmull-Rom -> cubic Bezier
  if (pts.length < 2) return '';
  let d = `M${pts[0][0]},${pts[0][1]}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[i - 1] || pts[i], p1 = pts[i], p2 = pts[i + 1], p3 = pts[i + 2] || p2;
    const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
    const c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    d += ` C${c1[0]},${c1[1]} ${c2[0]},${c2[1]} ${p2[0]},${p2[1]}`;
  }
  return d;
}

function starsLayer() {
  const r = seeded(7); let out = '';
  for (let i = 0; i < 90; i++) {
    const x = r() * SCENE_W, y = r() * 470, rad = 0.6 + r() * 1.6;
    const tw = r() < 0.35 ? ` class="twinkle" style="animation-delay:${(r() * 3).toFixed(2)}s"` : '';
    out += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${rad.toFixed(1)}" fill="#fff" opacity="${(0.4 + r() * 0.6).toFixed(2)}"${tw}/>`;
  }
  return out;
}

function cloud(x, y, s, cls = '') {
  return `<g transform="translate(${x},${y}) scale(${s})"><g class="cloud ${cls}">
    <ellipse cx="0" cy="0" rx="46" ry="20" fill="#fff"/>
    <circle cx="-20" cy="-12" r="20" fill="#fff"/><circle cx="10" cy="-20" r="26" fill="#fff"/><circle cx="34" cy="-6" r="16" fill="#fff"/>
  </g></g>`;
}

function dish(x, y, s, flip = false) {
  return `<g transform="translate(${x},${y}) scale(${flip ? -s : s},${s})">
    <rect x="-3" y="-4" width="6" height="26" fill="#6b7190"/>
    <rect x="-14" y="20" width="28" height="6" rx="2" fill="#4a4f6a"/>
    <g transform="rotate(-35)">
      <path d="M-26,-6 Q0,26 26,-6 Z" fill="#e9eef7" stroke="#2d3454" stroke-width="3"/>
      <line x1="0" y1="8" x2="0" y2="-22" stroke="#2d3454" stroke-width="3"/>
      <circle cx="0" cy="-24" r="4" fill="#f05478"/>
      <g class="signal" transform="translate(0,-26)">
        <path d="M-10,-8 Q0,-16 10,-8" stroke="#ffc83c" stroke-width="3" fill="none"/>
        <path d="M-17,-15 Q0,-28 17,-15" stroke="#ffc83c" stroke-width="3" fill="none"/>
        <path d="M-24,-22 Q0,-40 24,-22" stroke="#ffc83c" stroke-width="3" fill="none"/>
      </g>
    </g>
  </g>`;
}

function burst(active) {
  const [cx, cy] = TARGET_POS;
  if (!active) {
    return `<g class="target" transform="translate(${cx},${cy})">
      <circle r="34" fill="none" stroke="#ffffff" stroke-opacity=".55" stroke-width="3" stroke-dasharray="7 6"/>
      <circle r="18" fill="none" stroke="#ff8a3d" stroke-opacity=".7" stroke-width="3"/>
      <circle r="5" fill="#ff8a3d"/>
      <line x1="-46" y1="0" x2="-24" y2="0" stroke="#fff" stroke-opacity=".6" stroke-width="3"/>
      <line x1="24" y1="0" x2="46" y2="0" stroke="#fff" stroke-opacity=".6" stroke-width="3"/>
      <line x1="0" y1="-46" x2="0" y2="-24" stroke="#fff" stroke-opacity=".6" stroke-width="3"/>
      <line x1="0" y1="24" x2="0" y2="46" stroke="#fff" stroke-opacity=".6" stroke-width="3"/>
      <text y="-56" text-anchor="middle" fill="#fff" fill-opacity=".9" font-size="15" font-weight="700">יעד המשימה</text>
    </g>`;
  }
  const r = seeded(3); let rays = '', sparks = '', debris = '', puffs = '';
  const p = (ang, rr) => `${(Math.cos(ang) * rr).toFixed(1)},${(Math.sin(ang) * rr).toFixed(1)}`;
  for (let i = 0; i < 18; i++) {
    const a = (i / 18) * Math.PI * 2 + r() * 0.15, L = 60 + r() * 60, w = 0.05 + r() * 0.05;
    rays += `<polygon points="${p(a - w, 12)} ${p(a, L)} ${p(a + w, 12)}" fill="${i % 3 ? '#fff3b0' : '#ffffff'}"/>`;
  }
  for (let i = 0; i < 9; i++) {
    const a = r() * Math.PI * 2, d = 14 + r() * 18, rr = 16 + r() * 14;
    puffs += `<circle cx="${(Math.cos(a) * d).toFixed(1)}" cy="${(Math.sin(a) * d).toFixed(1)}" r="${rr.toFixed(1)}" fill="${['#ff8a3d', '#ffb347', '#ff6a3d'][i % 3]}"/>`;
  }
  for (let i = 0; i < 14; i++) {
    const a = r() * Math.PI * 2, d1 = 50 + r() * 30, d2 = d1 + 14 + r() * 18;
    debris += `<line class="spark" style="animation-delay:${(r() * 1.5).toFixed(2)}s" x1="${p(a, d1).split(',')[0]}" y1="${p(a, d1).split(',')[1]}" x2="${p(a, d2).split(',')[0]}" y2="${p(a, d2).split(',')[1]}" stroke="#ffc83c" stroke-width="3" stroke-linecap="round"/>`;
  }
  for (let i = 0; i < 30; i++) {
    const a = r() * Math.PI * 2, d = 36 + r() * 90;
    sparks += `<circle class="spark" style="animation-delay:${(r() * 1.5).toFixed(2)}s" cx="${(Math.cos(a) * d).toFixed(1)}" cy="${(Math.sin(a) * d).toFixed(1)}" r="${(1.2 + r() * 2.4).toFixed(1)}" fill="${['#ffc83c', '#ff8a3d', '#fff', '#ffe28a'][i % 4]}"/>`;
  }
  return `<g class="burst" transform="translate(${cx},${cy})">
    <circle r="130" fill="url(#glow)"/>
    <g class="rays">${rays}</g>
    <circle class="shock" r="55" fill="none" stroke="#bfe9ff" stroke-width="4"/>
    <circle class="shock s2" r="55" fill="none" stroke="#ffc83c" stroke-width="3"/>
    <g class="fireball">${puffs}<circle r="20" fill="#ffe28a"/><circle r="11" fill="#fff"/></g>
    ${debris}${sparks}
    <text y="-96" text-anchor="middle" fill="#fff" font-size="22" font-weight="800" stroke="#070b24" stroke-width="5" paint-order="stroke">יירוט מושלם!</text>
  </g>`;
}

// doneCount: completed missions; reached: index of the furthest open mission
function sceneSVG(doneParts, doneCount, reached) {
  const allDone = doneCount >= STATION_POS.length;
  const pts = STATION_POS.slice();
  const fullPath = pathThrough([[338, 1000], ...pts, TARGET_POS]);
  const progPts = [[338, 1000], ...pts.slice(0, Math.min(reached + 1, pts.length))];
  if (allDone) progPts.push(TARGET_POS);
  const progPath = pathThrough(progPts);
  return `<svg class="scene-svg" viewBox="0 0 ${SCENE_W} ${SCENE_H}" preserveAspectRatio="xMidYMid meet" aria-hidden="true">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#070b24"/>
      <stop offset=".22" stop-color="#14205a"/>
      <stop offset=".36" stop-color="#2b3f99"/>
      <stop offset=".5" stop-color="#4f86d6"/>
      <stop offset=".68" stop-color="#8fc8f0"/>
      <stop offset=".86" stop-color="#d4eefa"/>
      <stop offset="1" stop-color="#fff3d6"/>
    </linearGradient>
    <radialGradient id="glow">
      <stop offset="0" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset=".25" stop-color="#fff2a8" stop-opacity=".95"/>
      <stop offset=".5" stop-color="#ffb347" stop-opacity=".5"/>
      <stop offset="1" stop-color="#ff8a3d" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="atmo" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#7fd3ff" stop-opacity="0"/>
      <stop offset=".5" stop-color="#7fd3ff" stop-opacity=".45"/>
      <stop offset="1" stop-color="#7fd3ff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect width="${SCENE_W}" height="${SCENE_H}" fill="url(#sky)"/>

  <!-- space -->
  ${starsLayer()}
  <g opacity=".9"><circle cx="58" cy="70" r="22" fill="#e9e4d6"/><circle cx="50" cy="64" r="5" fill="#d2cbb8"/><circle cx="64" cy="78" r="3.5" fill="#d2cbb8"/></g>
  <g transform="translate(352,260)"><ellipse rx="26" ry="7" fill="none" stroke="#ffc83c" stroke-width="3" transform="rotate(-18)"/><circle r="13" fill="#b48cff"/></g>
  <g transform="translate(70,430)"><g class="sat">
    <rect x="-8" y="-6" width="16" height="12" rx="2" fill="#cfd6e6" stroke="#2d3454" stroke-width="2"/>
    <rect x="-34" y="-5" width="22" height="10" fill="#3a6fc4" stroke="#2d3454" stroke-width="2"/>
    <rect x="12" y="-5" width="22" height="10" fill="#3a6fc4" stroke="#2d3454" stroke-width="2"/>
  </g></g>

  <!-- edge of the atmosphere -->
  <rect x="0" y="440" width="${SCENE_W}" height="40" fill="url(#atmo)"/>
  <text x="392" y="436" text-anchor="start" fill="#cfefff" font-size="12" font-weight="600" opacity=".85">גבול האטמוספירה</text>

  <!-- sky -->
  ${cloud(70, 640, 1.0, 'c1')}${cloud(330, 760, 0.8, 'c2')}${cloud(220, 830, 0.6, 'c3')}${cloud(60, 900, 0.75, 'c2')}${cloud(320, 1000, 0.55, 'c1')}
  <g class="plane" transform="translate(110,820)">
    <path d="M0,0 L34,0 L42,-4 L34,4 L0,4 Z" fill="#fff" stroke="#6b7190" stroke-width="1.5"/>
    <path d="M14,0 L22,-12 L26,-12 L22,0 Z M14,4 L22,14 L26,14 L22,4 Z" fill="#dfe6f2" stroke="#6b7190" stroke-width="1.5"/>
  </g>

  <!-- ground -->
  <path d="M0,1170 Q100,1140 200,1165 T400,1160 L400,1300 L0,1300 Z" fill="#9fd67a"/>
  <path d="M0,1205 Q120,1185 240,1210 T400,1205 L400,1300 L0,1300 Z" fill="#7cc25a"/>
  <rect x="0" y="1250" width="${SCENE_W}" height="50" fill="#c9a36b"/>
  <!-- lab building -->
  <g transform="translate(18,1092)">
    <rect x="0" y="20" width="132" height="92" rx="6" fill="#f3f0ea" stroke="#2d3454" stroke-width="4"/>
    <rect x="-6" y="10" width="144" height="16" rx="4" fill="#7c5cd6" stroke="#2d3454" stroke-width="4"/>
    ${[0, 1, 2].map(i => `<rect x="${14 + i * 40}" y="40" width="26" height="22" rx="3" fill="#8fd3f4" stroke="#2d3454" stroke-width="3"/>`).join('')}
    <rect x="54" y="74" width="26" height="38" rx="3" fill="#ff8a3d" stroke="#2d3454" stroke-width="3"/>
    <rect x="16" y="-14" width="100" height="20" rx="10" fill="#fff" stroke="#2d3454" stroke-width="3"/>
    <text x="66" y="1" text-anchor="middle" fill="#2d3454" font-size="12" font-weight="800">מעבדת הטילים</text>
  </g>
  ${dish(40, 1060, 0.9)}${dish(128, 1066, 0.7, true)}${dish(178, 1180, 0.8)}
  <!-- radar -->
  <g transform="translate(196,1150)">
    <rect x="-3" y="0" width="6" height="30" fill="#6b7190"/>
    <g class="radar"><rect x="-22" y="-10" width="44" height="10" rx="3" fill="#cfd6e6" stroke="#2d3454" stroke-width="3"/></g>
  </g>
  <!-- launch tower + pad -->
  <g transform="translate(300,1035)">
    <rect x="60" y="0" width="14" height="150" fill="none" stroke="#e0434f" stroke-width="4"/>
    ${[0, 1, 2, 3, 4, 5].map(i => `<line x1="60" y1="${i * 25}" x2="74" y2="${i * 25 + 25}" stroke="#e0434f" stroke-width="3"/>`).join('')}
    <line x1="60" y1="40" x2="44" y2="40" stroke="#e0434f" stroke-width="4"/>
    <line x1="60" y1="100" x2="44" y2="100" stroke="#e0434f" stroke-width="4"/>
    <rect x="-6" y="150" width="88" height="14" rx="3" fill="#6b7190" stroke="#2d3454" stroke-width="3"/>
  </g>
  ${allDone
    ? `<g opacity=".9">${[[320, 1178, 22], [345, 1170, 26], [372, 1180, 20], [300, 1186, 16], [395, 1188, 14]].map(([x, y, rr]) => `<circle cx="${x}" cy="${y}" r="${rr}" fill="#f2efe8"/>`).join('')}</g>`
    : `<g transform="translate(298,1000) scale(.66)">${rocketParts(doneParts)}</g>`}

  <!-- flight path -->
  <path d="${fullPath}" fill="none" stroke="#ffffff" stroke-opacity=".75" stroke-width="5" stroke-dasharray="2 12" stroke-linecap="round"/>
  <path d="${progPath}" fill="none" stroke="#ffc83c" stroke-width="7" stroke-linecap="round" class="trail"/>

  ${allDone ? `<path d="M410,-10 Q300,40 ${TARGET_POS[0] + 20},${TARGET_POS[1] - 10}" fill="none" stroke="#c8cfe0" stroke-opacity=".7" stroke-width="5" stroke-linecap="round" stroke-dasharray="1 9"/>` : ''}
  ${burst(allDone)}
</svg>`;
}

// the same rocket parts as rocketSVG(), without the <svg> wrapper (120 x 260)
function rocketParts(done) {
  const on = (p, c) => done.includes(p) ? `fill="${c}" stroke="#2d3454"` : `fill="#ffffff" fill-opacity=".55" stroke="#8a8fa8" stroke-dasharray="5 4"`;
  return `<path d="M42 214 Q60 258 78 214 Z" ${on('flame', '#ffc83c')} stroke-width="3"/>
    <path d="M30 128 L30 192 L8 216 L8 160 Z" ${on('fins', '#7c5cd6')} stroke-width="4" stroke-linejoin="round"/>
    <path d="M90 128 L90 192 L112 216 L112 160 Z" ${on('fins', '#7c5cd6')} stroke-width="4" stroke-linejoin="round"/>
    <rect x="36" y="182" width="48" height="32" rx="6" ${on('engine', '#22a6b3')} stroke-width="4"/>
    <rect x="30" y="70" width="60" height="114" rx="8" ${on('body', '#ff8a3d')} stroke-width="4"/>
    ${done.includes('body') ? '<circle cx="60" cy="110" r="13" fill="#fff" stroke="#2d3454" stroke-width="4"/>' : ''}
    <path d="M60 8 L92 72 L28 72 Z" ${on('nose', '#f05478')} stroke-width="4" stroke-linejoin="round"/>`;
}
