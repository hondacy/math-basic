import re
import os
import subprocess, sys, time
SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
from playwright.sync_api import sync_playwright
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8781', '--directory', SITE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
os.makedirs(os.path.join(SITE, 'tools', 'tests', 'shots'), exist_ok=True)
time.sleep(1); errs = []
S = lambda pg, n, full=False: pg.screenshot(path=os.path.join(SITE, 'tools', 'tests', 'shots', f'p2_{n}.png'), full_page=full)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 400, 'height': 860}); pg.set_default_timeout(6000)
        pg.route(re.compile(r'.*(fonts\.googleapis|fonts\.gstatic|accounts\.google).*'), lambda r: r.abort())
        pg.on('pageerror', lambda e: errs.append(str(e)))
        base = 'http://localhost:8781/g4-b10-p2/'
        pg.goto(base); pg.wait_for_timeout(1500)
        S(pg, 'home')
        pg.evaluate("window.scrollTo(0, 0)"); pg.wait_for_timeout(300); S(pg, 'home_top')
        pg.click('.bunny', force=True); pg.wait_for_timeout(2600); S(pg, 'bunny_joke')
        pg.click('.sfish[data-i="0"]', force=True); pg.wait_for_timeout(900); S(pg, 'fish_dizzy')
        # generator stress
        bad = pg.evaluate("""() => { const out = []; for (const st of STATIONS) for (const [gi, g] of st.quiz.generators.entries()) for (let k = 0; k < 1500; k++) {
            const q = g(); const c = q.options.filter(o => o.correct).length; const hs = q.options.map(o => o.html);
            if (c !== 1 || new Set(hs).size !== hs.length || hs.length < 2) out.push(st.id + '#' + gi + ': ' + q.prompt.replace(/<[^>]+>/g, '') + ' | ' + hs.join(' ; ').replace(/<[^>]+>/g, '')); }
          return [...new Set(out)].slice(0, 12); }""")
        print('generator issues:', bad)
        seen = set()
        for si in range(5):
            sid = pg.evaluate(f'STATIONS[{si}].id')
            pg.goto(base + f'#/s/{sid}/game'); pg.wait_for_timeout(400)
            n = pg.evaluate(f'STATIONS[{si}].game.rounds.length')
            print("station", si, sid, "rounds", n, pg.url, flush=True)
            for r in range(n):
                t = pg.evaluate(f'STATIONS[{si}].game.rounds[{r}].type')
                if t not in seen: seen.add(t); S(pg, f'g_{t}')
                if t == 'digits':
                    want = pg.evaluate(f"(() => {{ const R = STATIONS[{si}].game.rounds[{r}]; return String(R._res).padStart(R._len, '0'); }})()")
                    for i, ch in enumerate(want):
                        for _ in range(int(ch) + 1): pg.click(f'.wheel[data-i="{i}"]')
                    pg.click('#check')
                elif t == 'sort':
                    nums = sorted(pg.evaluate(f'STATIONS[{si}].game.rounds[{r}].nums'))
                    for x in nums: pg.click(f'.chip[data-n="{x}"]')
                    pg.click('#check')
                elif t == 'mc':
                    k = pg.evaluate(f"STATIONS[{si}].game.rounds[{r}]._q.options.findIndex(o => o.correct)"); pg.click(f'.opt >> nth={k}')
                else:
                    k = pg.evaluate(f"STATIONS[{si}].game.rounds[{r}]._opts.findIndex(o => o.correct)"); pg.click(f'.opt >> nth={k}')
                pg.wait_for_timeout(200)
                if 'good' not in (pg.get_attribute('#fb', 'class') or ''): errs.append(f'{sid} round {r} {t}: ' + pg.inner_text('#fb'))
                pg.wait_for_timeout(2300)
            pg.goto(base + f'#/s/{sid}/quiz'); pg.wait_for_timeout(300)
            if si in (0, 2): S(pg, f'quiz{si}')
            pg.evaluate(f"(() => {{ const p = sp(STATIONS[{si}].id); p.quiz.stars = 2; p.quiz.best = 7; p.quiz.total = 8; p.video = true; save(); }})()")
            pg.goto(base); pg.wait_for_timeout(3500)
            if si == 0: S(pg, 'after_hit1')
        pg.goto(base); pg.wait_for_timeout(1500)
        pg.evaluate("window.scrollTo(0, 0)"); pg.wait_for_timeout(400); S(pg, 'home_all', True)
        b.close()
finally:
    srv.terminate()
print('errors', errs)
