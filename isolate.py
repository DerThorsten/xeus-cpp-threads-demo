"""Make the built site cross-origin isolated on a host that cannot send headers.

Threads need shared memory, which a browser only gives to a cross-origin
isolated page (COOP / COEP headers). GitHub Pages cannot send them, so the
service worker of https://github.com/gzuidhof/coi-serviceworker adds them.

A first visit is not isolated yet. This script puts a gate first in every
page: it stops that first load before JupyterLab starts, installs the service
worker, waits until it controls the page and loads the page again. (Loading
coi-serviceworker as a plain script lets JupyterLab start during the first
load and reloads under it: themes fail to load, or the page stays without
isolation.)
"""

import sys
from pathlib import Path

GATE = """<script>
(() => {
  if (window.crossOriginIsolated || !window.isSecureContext || !navigator.serviceWorker) return;
  const tries = Number(sessionStorage.getItem('coi-tries') || 0);
  if (tries >= 3) return;  // give up: the page runs without isolation
  window.stop();           // nothing of the app loads in this visit
  document.documentElement.innerHTML =
    '<body style="font-family: sans-serif; background: #1e1e1e; color: #ccc; padding: 2em">Preparing the page ...</body>';
  const again = () => { sessionStorage.setItem('coi-tries', tries + 1); location.reload(); };
  navigator.serviceWorker.register('%sWORKER').then(() => {
    if (navigator.serviceWorker.controller) again();
    else navigator.serviceWorker.addEventListener('controllerchange', again);
  }, again);
})();
</script>"""

site = Path(sys.argv[1])
worker = Path(__file__).parent / "coi-serviceworker.min.js"
(site / worker.name).write_bytes(worker.read_bytes())

for page in site.rglob("index.html"):
    up = "../" * (len(page.relative_to(site).parts) - 1)
    gate = GATE.replace("%sWORKER", up + worker.name)
    html = page.read_text()
    if "coi-tries" not in html:
        page.write_text(html.replace("<head>", "<head>\n" + gate, 1))
        print("isolated", page)
