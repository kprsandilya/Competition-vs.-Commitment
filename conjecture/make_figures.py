"""Static versions of the scarcity-law charts for the README.

    python make_figures.py   -> ../report/fig3_all_p.png, ../report/convergence.png
"""
import json, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
load = lambda n: json.load(open(os.path.join(ROOT, 'data', f'data_{n}.json')))['rows']
curves, limit, gaps, fits = load('curves'), load('limit'), load('gaps'), load('fits')
os.makedirs(os.path.join(ROOT, 'report'), exist_ok=True)
GOLD = '#b8862b'

# Figure 3 redrawn with every p
fig, ax = plt.subplots(figsize=(8, 5), dpi=150)
ps = sorted({r['p'] for r in curves})
for p in ps:
    rows = [r for r in curves if r['p'] == p]
    t = (np.log10(0.32) - np.log10(1 - p)) / (np.log10(0.32) - np.log10(0.0002))
    ax.plot([r['lambda'] for r in rows], [r['share'] for r in rows], color='black', lw=1.2, alpha=min(1.0, 0.18 + 0.82 * t))
lam = np.linspace(0, 6, 300)
ax.plot(lam, 1 - np.exp(-2 * lam / 3), color=GOLD, lw=3.5, label=r'Gold curve $1-e^{-2\lambda/3}$')
L = [r for r in limit if r['lambda'] >= 0.25]
ax.plot([r['lambda'] for r in L], [r['limit'] for r in L], 'k--', lw=1.3, label=r'Limit as $p\to1$ (extrapolated)')
ax.plot([], [], color='black', alpha=0.25, label=f'p = {ps[0]} (light) to {ps[-1]} (dark)')
ax.set(xlim=(0, 6), ylim=(0, 1), xlabel=r'Bidders per effective time step, $\lambda = n(1-p)$',
       ylabel='Share of commitment revenue')
ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
ax.legend(frameon=False, loc='lower right')
ax.set_title('Figure 3, redrawn with eleven values of p', loc='left', fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(ROOT, 'report', 'fig3_all_p.png')); plt.close(fig)

# Gap to the gold curve against 1 - p
fig, ax = plt.subplots(figsize=(8, 4.2), dpi=150)
g = sorted(gaps, key=lambda r: -r['one_minus_p'])
x = [r['one_minus_p'] for r in g]
for key, label, c in [('max_gap_1_4', r'Worst gap over $1\leq\lambda\leq4$', GOLD), ('gap_1', r'Gap at $\lambda=1$', '#1f5fa8'),
                      ('gap_05', r'Gap at $\lambda=0.5$', '#b23b3b')]:
    ax.loglog(x, [max(abs(r[key]), 1e-4) for r in g], 'o-', color=c, label=label, ms=4)
floor = next(r['max_err'] for r in fits if r['model'] == 'gold')
ax.axhline(floor, color='gray', ls=':', label="Gold curve's own error")
ax.invert_xaxis()
ax.set(xlabel=r'$1-p$ (closer to $p=1$ to the right)', ylabel='|share - gold curve|')
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
ax.legend(frameon=False, fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(ROOT, 'report', 'convergence.png')); plt.close(fig)
print('wrote report/fig3_all_p.png and report/convergence.png')
