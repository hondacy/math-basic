import re
import subprocess, sys, time, os
from playwright.sync_api import sync_playwright

import os
SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
os.makedirs(os.path.join(SITE, 'tools', 'tests', 'shots'), exist_ok=True)
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8770', '--directory', SITE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
errors = []
shot = lambda pg, name: pg.screenshot(path=os.path.join(SITE, 'tools', 'tests', 'shots', f'{name}.png'), full_page=True)

def solve_round(pg, si, r):
    R = pg.evaluate(f"(() => {{ const R = STATIONS[{si}].game.rounds[{r}]; return {{type: R.type, n: R.n, parts: R.parts, top: R.top, bottom: R.bottom, start: R.start || 0, target: R.target}}; }})()")
    t = R['type']
    if t in ('fill', 'equal'):
        need = R['n'] if t == 'fill' else R['top'][1] * R['bottom'] // R['top'][0]
        for k in range(need):
            pg.click(f'.stick:not(.readonly) .seg >> nth={k}')
        pg.click('#check')
    elif t == 'tanks':
        cur = str(R['start']).zfill(6); want = str(R['target']).zfill(6)
        for i in range(6):
            diff = int(want[i]) - int(cur[i])
            btn = '.plus' if diff > 0 else '.minus'
            for _ in range(abs(diff)):
                pg.click(f'.tankcol[data-i="{i}"] {btn}')
        pg.click('#check')
    elif t == 'letters':
        code = pg.evaluate(f"gemWrite({R['target']})")
        for ch in code:
            pg.click(f'.key[data-ch="{ch}"]')
        pg.click('#check')
    elif t == 'group':
        nums = pg.evaluate(f"STATIONS[{si}].game.rounds[{r}].nums.filter(STATIONS[{si}].game.rounds[{r}].test)")
        for n in nums:
            pg.click(f'.hexpart[data-n="{n}"]')
        pg.click('#check')
    else:  # choice types
        k = pg.evaluate(f"STATIONS[{si}].game.rounds[{r}]._opts.findIndex(o => o.correct)")
        pg.click(f'.opt >> nth={k}')
    pg.wait_for_timeout(250)
    fb = pg.inner_text('#fb')
    ok = 'feedback good' in pg.get_attribute('#fb', 'class')
    if not ok:
        errors.append(f'station {si} round {r} ({t}) not accepted: {fb}')
    return t

try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 400, 'height': 860})
        pg.route(re.compile(r'.*(fonts\.googleapis|fonts\.gstatic|accounts\.google).*'), lambda r: r.abort())
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        base = 'http://localhost:8770/'
        pg.goto(base); pg.wait_for_timeout(600)
        # generator stress test for all quizzes
        bad = pg.evaluate("""() => { const out = []; for (const st of STATIONS) for (const [gi, g] of st.quiz.generators.entries()) for (let k = 0; k < 1500; k++) {
            const q = g(); const c = q.options.filter(o => o.correct).length; const hs = q.options.map(o => o.html);
            if (c !== 1 || new Set(hs).size !== hs.length || hs.length < 2) out.push(st.id + '#' + gi + ': ' + q.prompt.replace(/<[^>]+>/g, '') + ' | ' + hs.join(' ; ').replace(/<[^>]+>/g, '')); }
          return [...new Set(out)].slice(0, 15); }""")
        print('generator issues:', bad)
        n_st = pg.evaluate('STATIONS.length')
        seen_types = set()
        for si in range(n_st):
            sid = pg.evaluate(f'STATIONS[{si}].id')
            pg.goto(base + f'#/s/{sid}'); pg.wait_for_timeout(300)
            shot(pg, f'{si}_0_station')
            pg.goto(base + f'#/s/{sid}/video'); pg.wait_for_timeout(500)
            pg.evaluate("document.getElementById('vid').dispatchEvent(new Event('ended'))")
            pg.click('#next'); pg.wait_for_timeout(300)
            rounds = pg.evaluate(f'STATIONS[{si}].game.rounds.length')
            for r in range(rounds):
                t = pg.evaluate(f'STATIONS[{si}].game.rounds[{r}].type')
                if t not in seen_types:
                    seen_types.add(t); shot(pg, f'{si}_g{r}_{t}')
                solve_round(pg, si, r)
                pg.wait_for_timeout(2400)
            shot(pg, f'{si}_game_done')
            pg.click('[data-go$="/quiz"]'); pg.wait_for_timeout(300)
            for q in range(8):
                if q < 3: shot(pg, f'{si}_q{q}')
                pg.click('.opt >> nth=0'); pg.wait_for_timeout(120)
                pg.click('#next'); pg.wait_for_timeout(150)
            # force a passing quiz so the next mission unlocks
            pg.evaluate(f"(() => {{ const p = sp(STATIONS[{si}].id); p.quiz.stars = Math.max(p.quiz.stars, 2); p.quiz.best = Math.max(p.quiz.best, 7); save(); }})()")
            if si == n_st - 1:
                pg.evaluate(f"viewQuiz(STATIONS[{si}].id)")
                pg.evaluate("finale(8, 8, 3)"); pg.wait_for_timeout(500)
                shot(pg, 'finale')
        pg.goto(base); pg.wait_for_timeout(1200)
        shot(pg, 'map_all_done')
        b.close()
finally:
    srv.terminate()
print('errors:', [e for e in errors if 'ERR_TUNNEL' not in e])
