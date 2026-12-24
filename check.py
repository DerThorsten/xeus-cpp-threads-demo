"""Run every notebook of the site in a browser, cell by cell; exit code 1 on an error.

    python check.py http://localhost:8000
"""

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

RUN = """async i => {
  const nb = jupyterapp.shell.currentWidget.content;
  nb.activeCellIndex = i;
  await jupyterapp.commands.execute('notebook:run-cell');
  const cell = nb.widgets[i].model.sharedModel;
  return {code: cell.cell_type === 'code', count: cell.execution_count, outputs: cell.cell_type === 'code' ? cell.getOutputs() : []};
}"""

url = sys.argv[1].rstrip("/")
failed = False


def text(output):
    if output["output_type"] == "stream":
        return "".join(output["text"])
    if output["output_type"] == "error":
        return "\n".join([output["ename"] + ": " + output["evalue"], *output["traceback"]])
    return "".join(output["data"].get("text/plain", ""))


with sync_playwright() as p:
    browser = p.chromium.launch()
    for notebook in sorted((Path(__file__).parent / "content").glob("*.ipynb")):
        print("=====", notebook.name, flush=True)
        page = browser.new_context().new_page()
        page.set_default_timeout(300_000)
        log = []
        page.on("console", lambda m: log.append(f"{m.type}: {m.text}"))
        page.on("pageerror", lambda e: log.append(f"pageerror: {e}"))
        page.goto(f"{url}/lab/index.html?path={notebook.name}")
        page.wait_for_function(
            "() => window.jupyterapp?.shell.currentWidget?.sessionContext?.session?.kernel?.status === 'idle'"
        )
        isolated = page.evaluate("[crossOriginIsolated, typeof SharedArrayBuffer]")
        print("crossOriginIsolated, SharedArrayBuffer:", isolated, flush=True)
        failed |= isolated != [True, "function"]
        for i in range(page.evaluate("jupyterapp.shell.currentWidget.content.widgets.length")):
            try:
                # a cell that hangs must not hang this script
                result = page.evaluate(
                    f"i => Promise.race([({RUN})(i), new Promise((_, no) => setTimeout(() => no(new Error('timeout')), 240000))])", i
                )
            except Exception as error:
                print(f"--- cell {i}: {error}", *log[-30:], sep="\n", flush=True)
                failed = True
                break
            if result["code"]:
                print(f"--- cell {i} [{result['count']}]", *map(text, result["outputs"]), sep="\n", flush=True)
                failed |= not result["count"] or any(o["output_type"] == "error" for o in result["outputs"])
        # a thread that dies does not fail a cell: look for it in the console
        died = [line for line in log if "RuntimeError" in line or "Aborted(" in line]
        print(*died, sep="\n", flush=True)
        failed |= bool(died)
        page.context.close()
sys.exit(failed)
