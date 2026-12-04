import subprocess, json, os
EQS = {
 'rev':   r'\mathrm{Revenue}=\mathbb{E}\Big[\sum_{i}\sum_{t} p^{\,t-1}\,\varphi(v_i)\,x_{it}\Big],\qquad \varphi(v)=2v-1',
 'commit':r'C(n,T)=\sum_{t=1}^{\min(n,T)} p^{\,t-1}\,\mathbb{E}\big[(2X_{(t)}-1)^{+}\big]',
 'rec':   r'A_t=\max_{x\in[0,1]}\big\{\,B_t\,x(1-x)+A_{t+1}\,x^{2}\big\}',
 'share': r'\mathrm{share}_{\infty}(p)=\frac{2\sqrt{1-p}}{1+\sqrt{1-p}}',
 'lam':   r'\sum_{t\ge 1}p^{\,t-1}=\frac{1}{1-p}\quad\Longrightarrow\quad \lambda=n(1-p)',
 'fit':   r'S(\lambda)\;\approx\;1-e^{-2\lambda/3}',
}
meta = {}
for k, e in EQS.items():
    tex = (r'\documentclass[border=1.5pt]{standalone}' '\n'
           r'\usepackage{amsmath,amssymb}' '\n'
           r'\begin{document}$\displaystyle ' + e + r'$\end{document}')
    open(f'{k}.tex', 'w').write(tex)
    subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', f'{k}.tex'], check=True,
                   stdout=subprocess.DEVNULL)
    out = subprocess.run(['pdfinfo', f'{k}.pdf'], capture_output=True, text=True).stdout
    w, h = [float(v) for v in out.split('Page size:')[1].split('pts')[0].replace('x', ' ').split()]
    subprocess.run(['pdftocairo', '-png', '-transp', '-singlefile', '-r', '900', f'{k}.pdf', k], check=True)
    meta[k] = {'w_pt': w, 'h_pt': h, 'latex': e}
json.dump(meta, open('eqmeta.json', 'w'), indent=1)
print({k: (round(v['w_pt'], 1), round(v['h_pt'], 1)) for k, v in meta.items()})
