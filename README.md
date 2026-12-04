# Can Competition Replace Commitment?

Code for *Can Competition Replace Commitment? Selling Depreciating Goods to Strategic Bidders*
(Sandilya Kambhampati and Robert Zhou, Computer Science Department, Purdue University).

A seller offers one item per time step to unit-demand bidders with private valuations (uniform on [0, 1]).
An item keeps a fraction `p` of its value each step. We compare the revenue of a seller that cannot commit
to future prices with one that can (the *share of commitment revenue*), first with one bidder (Step 1) and
then with many bidders (Step 2). The main finding is a conjectured scarcity law: as `p → 1` with
`λ = n(1 − p)` fixed, the share approaches a limit `S(λ) ≈ 1 − e^(−2λ/3)`.

## Reproduce the paper

```bash
pip install -r requirements.txt
python scripts/reproduce_paper.py      # recomputes 62 numbers from the paper's tables, figures and text (a few minutes)
```

It prints each value next to the one printed in the paper and exits with status 1 on any difference.

Each module in `src/` also has a self-check: `cd src && python <module>.py`.

| Module | What it computes | Paper |
|---|---|---|
| `src/full_info.py` | Full-information benchmark: greedy by deadline (Version 1), max-weight bipartite matching (Version 2), and the earlier subset dynamic program, cross-checked on 200 random instances | Sec. 4 |
| `src/commitment.py` | Commitment benchmark `C(n, T)` from Myerson's lemma; matching on virtual values; monotonicity check on 3,000 random instances | Sec. 5 |
| `src/step1.py` | One-bidder recurrence for `A_t`, closed form `2√(1−p)/(1+√(1−p))`, worst case by horizon | Sec. 6, Fig. 1, Table 1 |
| `src/step2_reference.py` | Original Step 2 solver (Proposition 5), grid search over the cutoff | Sec. 7 |
| `src/step2.py` | Same recursion vectorized, with the cutoff in closed form; matches the reference to 1e-14 | Sec. 7, Fig. 2, Table 2 |
| `src/simulate.py` | Monte Carlo of the equilibrium allocation with actual valuation draws (200,000 runs) | Sec. 7 |
| `src/clock_n2.py` | Explicit clock-auction equilibrium for 2 bidders and 2 steps: price schedule, revenue, and a check of every deviation | Sec. 7, "Implementation" |

## Conjecture analysis (`conjecture/`)

Extends the poster's Figure 3 to `p` from 0.68 to 0.9998. Scripts write to `data/`.

```bash
cd conjecture
python run.py                 # p = 0.68 ... 0.9995 (the 0.9999 run in this script takes ~15 min and is unreliable, see below)
python sweep2.py 0.9997 20 s9997_20.json
python sweep2.py 0.9998 30 s9998_30.json   # ~5 min; 20/(1-p) steps is too short at this p
python analyze.py             # limit as p -> 1, comparison with 1 - e^(-2λ/3), refits
python build_data.py          # data_*.json used by the analysis page
python make_dashboard.py      # report/scarcity_law.html, the interactive analysis page
python make_figures.py        # report/fig3_all_p.png and report/convergence.png
```

`probe.py` and `probe_ld.py` (extended precision) are the horizon and precision tests behind the notes below.
`analysis_page.html` is the analysis page as published in the Claude Data viewer. `make_dashboard.py` runs the same
page code outside that viewer: it supplies the three things the viewer provides (the data rows, a way to register
drawings, and theme colors) with a small shim, embeds the data and d3 (`vendor/`, ISC license), and writes one
self-contained file, `report/scarcity_law.html`, that opens offline in any browser. Download it and open it locally,
or serve the `report/` folder with GitHub Pages.

![Figure 3 redrawn with eleven values of p](report/fig3_all_p.png)

![Gap between each p and the gold curve](report/convergence.png)

Findings: the extrapolated limit stays within 0.0013 of `1 − e^(−2λ/3)` for λ from 0.25 to 5.9; the best
single rate is 0.665; shares decrease toward the limit as `p` rises, at a rate proportional to `1 − p`.

## Poster and paper

- `paper/Competition_vs_Commitment.tex`: paper source (figures are drawn with pgfplots from values in the file).
- `poster/`: `make.sh` builds the 36 × 24 in PowerPoint poster with python-pptx; `eq/eqs.py` typesets its
  equations with LaTeX; `figcoords.json` holds the chart data. The Purdue logo is not included (trademark):
  supply it as `LOGO=path/to/logo.png ./make.sh`.

## Provenance and known issues

- **What is original and what was rebuilt.** `src/step2_reference.py` and everything in `conjecture/` and
  `poster/` are the code that produced the results. The Step 1 recurrence, full-information algorithms,
  commitment benchmark, Monte Carlo check, clock equilibrium and `scripts/reproduce_paper.py` were written
  afterwards to reproduce results whose original scripts were not saved; they reproduce every value in the paper.
- **Corrections made while auditing.** Rebuilding the checks led to three changes in the paper: Table 2 printed
  0.670 for `p = 0.8, λ = 0.5`, which was the value at `λ = 0.6` (2.5 bidders interpolate to 0.657); the Monte Carlo
  agreement is now stated as within sampling error rather than within 0.2%; and the clock auction is described
  correctly. Its price schedule `b(s) = (1 − p/2) s/2 + (1/2 − p/8) c²/s` is not monotone: it falls to a minimum
  and rises slightly before the cutoff (at `p = 0.9`, from 0.460 to 0.467), so the price does not simply fall.
  The equilibrium itself was confirmed: revenue equals the dynamic program exactly and no deviation pays, while a
  schedule that only falls gives some types a profitable deviation.
- **Timings are machine-dependent.** The paper reports 13 s for the subset dynamic program with 16 bidders;
  `full_info.py` prints its own timing (about 1.5 s on the machine used to write this README).
- **Monte Carlo agreement.** With 200,000 runs the sampling error is about 0.3–0.6% of revenue; all
  differences from the dynamic program are within about 1.3 standard errors.
- **p = 0.9999.** The Step 2 solver does not give reliable results at `p = 0.9999` (60,000 bidders):
  double and extended precision disagree with each other and with the trend from 0.9997 and 0.9998, and longer
  horizons do not fix it. Results at that value are excluded from the analysis.

Code was written with the help of Claude (Anthropic).

## License

MIT, see `LICENSE`.
