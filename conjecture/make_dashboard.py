"""Build a standalone copy of the scarcity-law analysis page.

    python make_dashboard.py            -> ../report/scarcity_law.html

The page in analysis_page.html was written for the Claude Data viewer, which supplies three things:
the data (dash.data), a way to register drawings (dash.draw) and theme variables. This script supplies
the same three with a small shim, embeds the rows of ../data/data_*.json and d3 (vendor/d3.v7.min.js),
and writes one self-contained HTML file that opens in any browser, offline. The page's own code runs
unchanged, so every chart and table is drawn from the same files and the same code as the original.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'report', 'scarcity_law.html')

data = {name: json.load(open(os.path.join(ROOT, 'data', f'data_{name}.json')))['rows']
        for name in ('curves', 'limit', 'gaps', 'fits')}
page = open(os.path.join(HERE, 'analysis_page.html')).read()
page = page.replace('Each data file in Sources carries the code that built it.',
                    'Each data file in <code>data/</code> carries the code that built it.')
d3 = open(os.path.join(HERE, 'vendor', 'd3.v7.min.js')).read()

THEME = """
:root {
  --color-fg: #1a1a1a; --color-fg-muted: #5b5f66; --color-bg: #ffffff; --color-panel: #f7f6f3;
  --color-border-line: #e2e0da; --color-ok: #2e7d32; --color-warn: #b26a00; --color-bad: #c62828;
  --font-anthropic-sans: -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  --font-anthropic-serif: Georgia, "Times New Roman", serif;
  --cds-font-size-caption: 13px; --cds-font-size-body: 15px; --cds-font-size-heading: 19px; --cds-font-size-title: 30px;
  --cds-font-weight-medium: 600;
  --cds-gap-xs: 4px; --cds-gap-sm: 8px; --cds-gap-md: 16px; --cds-gap-lg: 24px; --cds-gap-xl: 36px;
  --cds-pad-xs: 4px; --cds-pad-sm: 6px; --cds-pad-md: 10px; --cds-pad-lg: 18px; --cds-pad-xl: 28px; --cds-radius: 8px;
  --cds-chart-muted: #e9e6df; --cds-chart-grid: #ecebe7; --cds-chart-axis: #b9b6ae; --cds-chart-reference: #8a8780;
  --cds-surface-popover: #ffffff; --cds-border: #d9d6cf; --cds-shadow-popover: 0 4px 16px rgba(0,0,0,.12);
  --cds-text-secondary: #5b5f66;
}
body { margin: 0; background: var(--color-bg); color: var(--color-fg); font-family: var(--font-anthropic-sans);
       font-size: var(--cds-font-size-body); }
#dash-root { padding: 32px 24px 64px; }
.dash-skeleton { color: transparent; background: var(--cds-chart-muted); border-radius: 4px; }
"""

SHIM = """
// Minimal stand-in for the viewer's API: the same calls the page makes, backed by the embedded rows.
window.dash = (function () {
  const DATA = %s;
  const draws = [];
  return {
    colors: ['#b8862b', '#1f5fa8', '#b23b3b', '#4b7d4b'],
    data: (id) => (id in DATA ? { status: 'ok', data: DATA[id], columns: Object.keys(DATA[id][0] || {}) }
                              : { status: 'missing', data: [] }),
    draw: (name, fn) => draws.push([name, fn]),
    onData: (fn) => fn(),
    params: () => ({}), setParams: () => {}, resetParams: () => {}, setLink: () => {},
    _run: () => draws.forEach(([name, fn]) =>
      document.querySelectorAll(`[data-draw="${name}"]`).forEach((el) => fn(el))),
  };
})();
""" % json.dumps(data, separators=(',', ':'))

RUN = """
<script>
  dash._run();
  let t; window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(dash._run, 150); });
</script>
"""

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>How the scarcity-law curve compares across p</title>
<style>{THEME}</style>
<script>{d3}</script>
<script>{SHIM}</script>
</head>
<body>
<div id="dash-root">
{page}
</div>
{RUN}
</body>
</html>
"""
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w').write(html)
print('wrote', os.path.relpath(OUT, ROOT), f'({len(html) // 1024} KB)')
