import re
import os
import subprocess, sys, time
SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
from playwright.sync_api import sync_playwright
path = sys.argv[1] if len(sys.argv) > 1 else ''
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8780', '--directory', SITE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
os.makedirs(os.path.join(SITE, 'tools', 'tests', 'shots'), exist_ok=True)
time.sleep(1); errs = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 400, 'height': 860}); pg.set_default_timeout(5000)
        pg.route(re.compile(r'.*(fonts\.googleapis|fonts\.gstatic|accounts\.google).*'), lambda r: r.abort())
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: m.type == 'error' and 'ERR_' not in m.text and errs.append(m.text))
        pg.goto('http://localhost:8780/' + path); pg.wait_for_timeout(1000)
        pg.screenshot(path=os.path.join(SITE, 'tools', 'tests', 'shots', 'smoke.png'))
        print('markers', pg.evaluate("document.querySelectorAll('.mk').length"))
        b.close()
finally:
    srv.terminate()
print('errors', errs)
