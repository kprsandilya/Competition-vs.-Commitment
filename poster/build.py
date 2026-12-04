"""Research poster, 36 x 24 in, in a CS-conference layout with the Purdue palette.

Every text block is measured with Carlito/Caladea (metric-compatible with Calibri/Cambria), so blocks are
placed from their real heights and all three columns end on the same line. Equations are LaTeX-typeset
images whose alt text holds the LaTeX source.
"""
import json, math, re, sys
from fontTools.ttLib import TTFont
from PIL import ImageFont
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import XyChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_MARKER_STYLE, XL_TICK_MARK, XL_LEGEND_POSITION
from pptx.oxml.ns import qn
from lxml import etree

OUT, LOGO, COORDS, EQDIR = sys.argv[1:5]
coords = json.load(open(COORDS))
eqmeta = json.load(open(f'{EQDIR}/eqmeta.json'))

# ---- Purdue palette and type scale ---------------------------------------------------------------
BLACK, GOLD, AGED, STEEL, RAIL, STEAM, WHITE = '000000', 'CFB991', '8E6F3E', '555960', '9D9795', 'C4BFC0', 'FFFFFF'
INK, MUTED, TINT, RULE = '1A1A1A', '4A4D52', 'F3ECDD', 'C4BFC0'
F, FM = 'Calibri', 'Cambria'          # one sans-serif family for all text; Cambria italic for inline math
BODY, LEAD, CAP, SMALL, HEAD, FIGT = 24, 26, 18, 16, 34, 21
NB = ' '                         # non-breaking space
AFTER = 8                              # default space after a paragraph (pt)
LH = 1.2207                            # Calibri line height in em

PROBLEMS = []


def check(ok, msg):
    if not ok:
        PROBLEMS.append(msg)


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(36), Inches(24)
s = prs.slides.add_slide(prs.slide_layouts[6])


def rgb(h):
    return RGBColor.from_string(h)


# ---- text measurement ----------------------------------------------------------------------------
FD = '/usr/share/fonts/truetype/crosextra/'
_faces = {}


def _face(fam, b, i):
    key = (fam, bool(b), bool(i))
    if key not in _faces:
        style = {(0, 0): 'Regular', (1, 0): 'Bold', (0, 1): 'Italic', (1, 1): 'BoldItalic'}[(int(bool(b)), int(bool(i)))]
        path = f"{FD}{'Carlito' if fam == F else 'Caladea'}-{style}.ttf"
        _faces[key] = (ImageFont.truetype(path, 1000), set(TTFont(path).getBestCmap()))
    return _faces[key]


def _style(st):
    return (FM if 'm' in st else F), ('b' in st), ('i' in st or 'm' in st), (0.66 if ('_' in st or '^' in st) else 1.0)


def _cw(ch, fam, b, i, size):
    f, cmap = _face(fam, b, i)
    if ord(ch) not in cmap:                      # e.g. Greek is missing from Caladea: measure with Carlito
        f, cmap = _face(F, b, i)
    return f.getlength(ch) * size / 1000.0


def line_count(runs, size, width_pt):
    words, cur, in_word, sp_acc, sp_before = [], 0.0, False, 0.0, 0.0
    for t, st in runs:
        fam, b, i, k = _style(st)
        for ch in t:
            w = _cw(ch, fam, b, i, size * k)
            if ch == ' ':
                if in_word:
                    words.append((sp_before, cur)); cur, in_word, sp_acc = 0.0, False, 0.0
                sp_acc += w
            else:
                if not in_word:
                    sp_before, in_word = sp_acc, True
                cur += w
    if in_word:
        words.append((sp_before, cur))
    limit = width_pt * 0.985
    lines, lw = 1, 0.0
    for sp, ww in words:
        if lw == 0.0:
            lw = ww
        elif lw + sp + ww <= limit:
            lw += sp + ww
        else:
            lines += 1; lw = ww
        while lw > limit:
            lines += 1; lw -= limit
    return lines


def run_width(runs, size):
    tot = 0.0
    for t, st in runs:
        fam, b, i, k = _style(st)
        tot += sum(_cw(ch, fam, b, i, size * k) for ch in t)
    return tot / 72


# ---- text boxes ------------------------------------------------------------------------------------
def R(*items):
    return [(it, '') if isinstance(it, str) else it for it in items]


def P(*items, **opts):
    return (R(*items), opts)


def BUL(*items, **opts):
    opts.setdefault('after', 7)
    return (R(*items), dict(bullet=True, **opts))


def M(t):
    return (t, 'm')


def SUB(t):
    return (t, 'm_')


def para_fmt(p, align='l', after=AFTER, before=0, spacing=1.08, bullet=False, indent=0.34):
    p.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[align]
    p.space_after = Pt(after); p.space_before = Pt(before); p.line_spacing = spacing
    pPr = p._p.get_or_add_pPr()
    if bullet:
        pPr.set('marL', str(Inches(indent))); pPr.set('indent', str(-Inches(indent)))
        bc = etree.SubElement(pPr, qn('a:buClr')); etree.SubElement(bc, qn('a:srgbClr')).set('val', AGED)
        etree.SubElement(pPr, qn('a:buFont')).set('typeface', 'Arial')
        etree.SubElement(pPr, qn('a:buChar')).set('char', '▪')
    else:
        etree.SubElement(pPr, qn('a:buNone'))


def add_run(p, t, st, size, color):
    r = p.add_run(); r.text = t
    f = r.font
    fam, b, i, _ = _style(st)
    f.name = fam; f.size = Pt(size); f.bold = b; f.italic = i
    c = {'g': AGED, 'w': WHITE, 'k': BLACK}
    for flag, col in c.items():
        if flag in st:
            color = col
    f.color.rgb = rgb(color)
    rPr = r._r.get_or_add_rPr()
    if '_' in st: rPr.set('baseline', '-25000')
    if '^' in st: rPr.set('baseline', '30000')


def _opts(opts, size, color):
    o = dict(opts)
    return o, o.pop('size', size), o.pop('color', color)


def measure(paras, w, size=BODY):
    total = 0.0
    for k, (runs, opts) in enumerate(paras):
        o, psize, _ = _opts(opts, size, INK)
        width = w - (o.get('indent', 0.34) if o.get('bullet') else 0.0)
        n = line_count(runs, psize, width * 72)
        total += n * psize * LH * o.get('spacing', 1.08) / 72 + o.get('before', 0) / 72
        if k < len(paras) - 1:
            total += o.get('after', AFTER) / 72
    return total


def text(x, y, w, paras, name, size=BODY, color=INK, anchor='t', h=None):
    H = measure(paras, w, size)
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(max(H + 0.04, h or 0)))
    tb.name = name
    tf = tb.text_frame; tf.word_wrap = True; tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
    for k, (runs, opts) in enumerate(paras):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        o, psize, pcolor = _opts(opts, size, color)
        para_fmt(p, **o)
        for t, st in runs:
            add_run(p, t, st, psize, pcolor)
    return y + H


# ---- shapes --------------------------------------------------------------------------------------------
def _nostyle(sh):
    st = sh._element.find(qn('p:style'))
    if st is not None:
        sh._element.remove(st)


def rect(x, y, w, h, fill=None, line=None, lw=1.5, name=None):
    sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill:
        sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    else:
        sh.fill.background()
    if line:
        sh.line.color.rgb = rgb(line); sh.line.width = Pt(lw)
    else:
        sh.line.fill.background()
    _nostyle(sh)
    if name:
        sh.name = name
    return sh


def poly(points, fill, name):
    ff = s.shapes.build_freeform(Inches(points[0][0]), Inches(points[0][1]), scale=1.0)
    ff.add_line_segments([(Inches(x), Inches(y)) for x, y in points[1:]], close=True)
    sh = ff.convert_to_shape()
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill); sh.line.fill.background()
    _nostyle(sh); sh.name = name
    return sh


def mark():
    return len(s.shapes)


def shift(i0, i1, dy):
    if abs(dy) > 1e-6:
        for sh in list(s.shapes)[i0:i1]:
            sh.top = int(sh.top + Inches(dy))


# ---- equations ------------------------------------------------------------------------------------------
EQ_SCALE = 2.45     # equations were typeset at 10 pt; 2.45x matches 24 pt body text


def eq_size(key, scale=EQ_SCALE):
    m = eqmeta[key]
    return m['w_pt'] * scale / 72, m['h_pt'] * scale / 72


def eq(key, x, y, w_box, scale=EQ_SCALE):
    w, h = eq_size(key, scale)
    assert w <= w_box + 1e-6, (key, w, w_box)
    pic = s.shapes.add_picture(f'{EQDIR}/{key}.png', Inches(x + (w_box - w) / 2), Inches(y), Inches(w), Inches(h))
    pic.name = f'Equation {key}'
    pic._element.nvPicPr.cNvPr.set('descr', 'LaTeX: ' + eqmeta[key]['latex'])
    return y + h


# ---- building blocks ------------------------------------------------------------------------------------
BAR_H, BAR_GAP = 0.8, 0.25


def chip(num, x, y):
    rect(x, y, BAR_H, BAR_H, GOLD, name=f'Section {num} number box')
    text(x, y, BAR_H, [P((str(num), 'bk'), align='c', after=0, size=HEAD, spacing=1.0)],
         f'Section {num} number', anchor='m', h=BAR_H)


def bar(num, title, x, y, w):
    rect(x, y, w, BAR_H, BLACK, name=f'Section {num} bar')
    chip(num, x, y)
    text(x + BAR_H + 0.3, y, w - BAR_H - 0.45, [P((title, 'bw'), after=0, size=HEAD, spacing=1.0)],
         f'Section {num} title', anchor='m', h=BAR_H)
    return y + BAR_H + BAR_GAP


STAT_H = 1.5


def stats(x, y, w, items, name, h=STAT_H):
    n = len(items); gap = 0.22; cw = (w - gap * (n - 1)) / n
    labs = [[P(*label, align='c', after=0, size=CAP, color=MUTED, spacing=1.0)] for _, label in items]
    lab_h = max(measure(lp, cw - 0.24, CAP) for lp in labs)        # values share one baseline per row
    for k, (big, label) in enumerate(items):
        cx = x + k * (cw + gap)
        rect(cx, y, cw, h, TINT, name=f'{name} {k + 1} box')
        big_p = [P((big, 'b'), align='c', after=0, size=40, spacing=0.9, color=AGED)]
        lab_p = labs[k]
        check(line_count(R((big, 'b')), 40, (cw - 0.2) * 72) == 1, f'stat value wraps: {big}')
        nl = line_count(R(*label), CAP, (cw - 0.24) * 72)
        check(nl <= 2, f'stat label has {nl} lines: {label}')
        bh = measure(big_p, cw - 0.2, 40)
        top = y + (h - (bh + 0.05 + lab_h)) / 2
        text(cx + 0.1, top, cw - 0.2, big_p, f'{name} {k + 1} value')
        text(cx + 0.12, top + bh + 0.05, cw - 0.24, lab_p, f'{name} {k + 1} label')
    return y + h


def table(x, y, col_w, rows, name, size=19, row_h=0.5):
    for i, row in enumerate(rows):
        for j, cell in enumerate(row):
            runs = cell if isinstance(cell, list) else [(cell, 'b' if i == 0 else '')]
            check(line_count(runs, size, (col_w[j] - 0.16) * 72) == 1, f'table cell wraps: {cell}')
    gf = s.shapes.add_table(len(rows), len(col_w), Inches(x), Inches(y), Inches(sum(col_w)),
                            Inches(row_h * len(rows)))
    gf.name = name
    tbl = gf.table
    tblPr = tbl._tbl.tblPr
    tblPr.set('firstRow', '1'); tblPr.set('bandRow', '0')
    sid = tblPr.find(qn('a:tableStyleId'))
    if sid is None:
        sid = etree.SubElement(tblPr, qn('a:tableStyleId'))
    sid.text = '{2D5ABB26-0587-4C30-8999-92F81FD0307C}'          # "No Style, No Grid"
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    last = len(rows) - 1
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, cell in enumerate(row):
            c = tbl.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.08)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]; para_fmt(p, after=0, spacing=1.0)
            for t, st in (cell if isinstance(cell, list) else [(cell, 'b' if i == 0 else '')]):
                add_run(p, t, st, size, INK)
            tcPr = c._tc.get_or_add_tcPr()
            for child in list(tcPr):
                tcPr.remove(child)
            # booktabs rules: heavy top and bottom, medium under the header, light between rows
            spec = {'lnL': None, 'lnR': None,
                    'lnT': (2.25, BLACK) if i == 0 else None,
                    'lnB': (1.25, BLACK) if i == 0 else (2.25, BLACK) if i == last else (0.75, RULE)}
            for side in ('lnL', 'lnR', 'lnT', 'lnB'):
                ln = etree.SubElement(tcPr, qn(f'a:{side}'))
                if spec[side]:
                    ln.set('w', str(Pt(spec[side][0])))
                    etree.SubElement(etree.SubElement(ln, qn('a:solidFill')), qn('a:srgbClr')).set('val', spec[side][1])
                else:
                    ln.set('w', '0'); etree.SubElement(ln, qn('a:noFill'))
            etree.SubElement(tcPr, qn('a:noFill'))
    return y + row_h * len(rows)


def pts(key):
    return [tuple(map(float, m)) for m in re.findall(r'\(([-\d.]+),([-\d.]+)\)', coords[key])]


def chart(x, y, w, h, series, xmax, xtitle, xfmt, xmajor, legend_box, name):
    """series: (label, points, color, width, kind). Legend sits inside the empty part of the plot."""
    cd = XyChartData()
    for sname, data, *_ in series:
        sr = cd.add_series(sname)
        for px, py in data:
            sr.add_data_point(px, py)
    gf = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES_NO_MARKERS, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    gf.name = name
    ch = gf.chart
    ch.font.name = F; ch.font.size = Pt(CAP); ch.font.color.rgb = rgb(MUTED)
    ch.has_title = False
    xa, ya = ch.category_axis, ch.value_axis
    xa.minimum_scale, xa.maximum_scale, xa.major_unit = 0, xmax, xmajor
    ya.minimum_scale, ya.maximum_scale, ya.major_unit = 0, 1, 0.25
    ya.tick_labels.number_format = '0%'; ya.tick_labels.number_format_is_linked = False
    xa.tick_labels.number_format = xfmt; xa.tick_labels.number_format_is_linked = False
    for ax, ttl in ((xa, xtitle), (ya, 'Share of commitment revenue')):
        ax.has_major_gridlines = False; ax.has_minor_gridlines = False
        ax.major_tick_mark = XL_TICK_MARK.OUTSIDE; ax.minor_tick_mark = XL_TICK_MARK.NONE
        ax.has_title = True
        ax.axis_title.text_frame.text = ttl
        r = ax.axis_title.text_frame.paragraphs[0].runs[0]
        r.font.size = Pt(CAP); r.font.bold = False; r.font.name = F; r.font.color.rgb = rgb(MUTED)
        ax.format.line.color.rgb = rgb(STEEL); ax.format.line.width = Pt(1.25)
    # one-row legend above the plot, outside the data, no border or fill
    ch.has_legend = True
    lg = ch.legend
    lg.position = XL_LEGEND_POSITION.TOP
    lg.include_in_layout = False
    lg.font.size = Pt(CAP); lg.font.name = F; lg.font.color.rgb = rgb(INK)
    leg = lg._element
    spPr = etree.Element(qn('c:spPr'))
    etree.SubElement(spPr, qn('a:noFill'))
    etree.SubElement(etree.SubElement(spPr, qn('a:ln')), qn('a:noFill'))
    leg.find(qn('c:txPr')).addprevious(spPr)
    for (sname, data, color, width, kind), ps in zip(series, ch.plots[0].series):
        ps.smooth = False
        if kind == 'markers':
            ps.format.line.fill.background()
            ps.marker.style = XL_MARKER_STYLE.CIRCLE; ps.marker.size = 13
            ps.marker.format.fill.solid(); ps.marker.format.fill.fore_color.rgb = rgb(color)
            ps.marker.format.line.color.rgb = rgb(WHITE); ps.marker.format.line.width = Pt(1.5)
        else:
            ps.format.line.color.rgb = rgb(color); ps.format.line.width = Pt(width)
            ps.marker.style = XL_MARKER_STYLE.NONE
    return gf


def figure(x, y, w, h_total, num, title, caption, **chart_kw):
    """Figure title on top, chart filling the middle, caption at the bottom of the given height."""
    title_runs = [(title, 'b')] if isinstance(title, str) else title
    yt = text(x, y, w, [P((f'Figure {num}. ', 'b'), *title_runs, after=0, size=FIGT, spacing=1.0)],
              f'Figure {num} title')
    cap = [P(*caption, after=0, size=CAP, color=MUTED, spacing=1.0)]
    ch_h = measure(cap, w, CAP)
    chart_h = (y + h_total) - ch_h - 0.08 - (yt + 0.05)
    chart(x, yt + 0.05, w, chart_h, name=f'Figure {num} chart', **chart_kw)
    text(x, y + h_total - ch_h, w, cap, f'Figure {num} caption')
    return chart_h


# =========================================================================================================
# HEADER
HB = 3.75
poly([(0, 0), (25.2, 0), (24.4, HB), (0, HB)], BLACK, 'Header black')
poly([(24.4, HB), (25.2, 0), (36, 0), (36, HB)], GOLD, 'Header gold')
lh = 1.5; lw = lh * 2543 / 455
logo = s.shapes.add_picture(LOGO, Inches(30.45 - lw / 2), Inches((HB - lh) / 2), Inches(lw), Inches(lh))
logo.name = 'Purdue logo'
logo._element.nvPicPr.cNvPr.set('descr', 'Purdue University logo')

TITLE = 'Can Competition Replace Commitment?'
assert run_width(R((TITLE, 'b')), 88) < 23.2, run_width(R((TITLE, 'b')), 88)
t_p = [P((TITLE, 'bw'), after=0, size=88, spacing=0.9)]
st_p = [P('Selling Depreciating Goods to Strategic Bidders', after=0, size=46, spacing=0.9, color=GOLD)]
au_p = [P(('Sandilya Kambhampati and Robert Zhou', 'bw'),
          ('   ·   Computer Science Department, Purdue University', ''), after=0, size=30, spacing=0.9,
          color=STEAM)]
hh = measure(t_p, 23.4, 88) + 0.12 + measure(st_p, 23.4, 46) + 0.3 + measure(au_p, 23.4, 30)
y = (HB - hh) / 2
y = text(0.75, y, 23.4, t_p, 'Title') + 0.12
y = text(0.75, y, 23.4, st_p, 'Subtitle') + 0.3
text(0.75, y, 23.4, au_p, 'Authors')

# GRID ---------------------------------------------------------------------------------------------------
TOP, BOT = 4.35, 23.25
LX, LW = 0.75, 9.2
CX, CW = 10.6, 14.8
RX, RW = 26.05, 9.2
GAP = 0.5

# =========================================================================================================
# LEFT COLUMN


def sec1(y):
    y = bar(1, 'Research question', LX, y, LW)
    q = [P(('Can competition among bidders replace the seller’s ability to commit to future prices when '
            'items depreciate and bidders can leave the market?', 'b'), after=0, size=LEAD, spacing=1.0)]
    qh = measure(q, LW - 0.6, LEAD)
    rect(LX, y, LW, qh + 0.6, TINT, name='Research question box')
    text(LX + 0.3, y + 0.3, LW - 0.6, q, 'Research question text', size=LEAD)
    y += qh + 0.6 + 0.3
    y = text(LX, y, LW, [P('One item is sold per time step. Each bidder wants one item and has a private '
                           'valuation, and an item keeps a fraction ', M('p'), ' of its value each step. We answer the question in four steps:', after=0)],
             'Research question setup')
    y += 0.3
    steps = [('One bidder', True), ('Many bidders', True), ('Known departures', False), ('Private departures', False)]
    gap, rh = 0.18, 1.3
    bw = (LW - 3 * gap) / 4
    for k, (lab, done) in enumerate(steps):
        bx = LX + k * (bw + gap)
        rect(bx, y, bw, rh, BLACK if done else WHITE, line=None if done else BLACK, lw=2, name=f'Step {k + 1} box')
        fg = 'w' if done else 'k'
        check(line_count(R((lab, '')), 18, (bw - 0.16) * 72) == 1, f'step label wraps: {lab}')
        text(bx + 0.08, y, bw - 0.16, [
            P((f'Step {k + 1}', 'b' + fg), align='c', after=0, size=22, spacing=0.95),
            P((lab, fg), align='c', after=0, size=18, spacing=0.95),
            P(('done' if done else 'next', 'b'), align='c', after=0, size=17, spacing=0.95,
              color=GOLD if done else AGED)], f'Step {k + 1} text', anchor='m', h=rh)
    return y + rh


def sec2(y):
    y = bar(2, 'Background', LX, y, LW)
    y = text(LX, y, LW, [P(('Progress report. ', 'b'), 'Valuations ', M('v'), SUB('i'), ' and departure times ',
                           M('d'), SUB('i'), ' are known:', after=0)], 'Background intro')
    y += 0.2
    y = table(LX, y, [2.3, 1.55, 3.85, 1.5], [
        ['Version', [('Value at ', 'b'), ('t', 'mb')], 'Optimal algorithm', 'Time'],
        [[('1 · Fixed', 'b')], [M('v'), SUB('i')], 'Greedy by deadline (min-heap)',
         [('O(', ''), M('n'), (' log ', ''), M('n'), (')', '')]],
        [[('2 · Depreciating', 'b')], [M('v'), SUB('i'), (' ', ''), M('p'), ('t−1', 'm^')],
         'Max-weight bipartite matching', [('O(', ''), M('n'), ('³)', '')]],
    ], 'Background table', row_h=0.56)
    y += 0.14
    y = text(LX, y, LW, [P('Matching replaces our ', M('D'), '·2', ('n', 'm^'), '-state dynamic program '
                           '(16 bidders: under 1 ms vs. 13 s).', after=0, size=CAP, color=MUTED, spacing=1.0)],
             'Background table note')
    y += 0.3
    y = text(LX, y, LW, [P('With private valuations the problem becomes strategic: a seller that cannot commit faces '
                           'the Coase problem [1, 3], since bidders wait for price cuts. Unlike in the fishmonger’s '
                           'problem [2], each bidder buys only once, so it chooses when to buy.', after=0)],
             'Background strategic')
    return y


def sec3(y):
    y = bar(3, 'The commitment baseline', LX, y, LW)
    y = text(LX, y, LW, [P('With commitment, Myerson’s lemma [4] still holds:', after=0)], 'Commitment intro')
    y += 0.22
    y = eq('rev', LX, y, LW) + 0.25
    y = text(LX, y, LW, [
        BUL('Optimal schedule: the same matching on virtual values ', M('φ'), '(', M('v'), SUB('i'), ').'),
        BUL('Bidders with ', M('v'), ' < 1/2 are never served (reserve price 1/2).'),
        BUL('Truthful: a higher valuation is never served later.'),
        BUL('One bidder: post 1/2 once and never lower it, earning 1/4.'),
        BUL('All results are ', ('shares of this revenue', 'b'), '.', after=0),
    ], 'Commitment bullets')
    return y


marks, sec_h = [], []
y = TOP
for k, fn in enumerate((sec1, sec2, sec3)):
    marks.append(mark())
    y0 = y if k == 0 else y + GAP
    y = fn(y0)
    sec_h.append(y - y0)
marks.append(mark())
left_slack = BOT - y
check(left_slack > -0.02, f'left column overflows by {-left_slack:.2f} in')
shift(marks[1], marks[2], left_slack / 2)
shift(marks[2], marks[3], left_slack)

# =========================================================================================================
# CENTER COLUMN: results. Text on the left of each block, figure on the right.
TW = 7.5
TX = CX
FX, FW = CX + TW + 0.5, CW - TW - 0.5

REFS = ('[1] Coase, J. Law & Econ., 1972.   [2] Devanur, Peres & Sivan, SODA 2015.   [3] Gul, Sonnenschein & '
        'Wilson, J. Econ. Theory, 1986.   [4] Myerson, Math. Oper. Res., 1981.   [5] Weber, Northwestern DP 496, '
        '1981.   [6] Pai & Vohra, Math. Oper. Res., 2013.   [7] Mierendorff, J. Econ. Theory, 2016.')
refs = [P(('References   ', 'b'), REFS, after=0, size=SMALL, color=MUTED, spacing=1.0)]
ref_h = measure(refs, CW, SMALL)
text(CX, BOT - ref_h, CW, refs, 'References')
rect(CX, BOT - ref_h - 0.2, CW, 0.02, RULE, name='References rule')
center_end = BOT - ref_h - 0.5
body_h = (center_end - TOP - GAP) / 2 - (BAR_H + BAR_GAP)


def sec4(y):
    y = bar(4, 'One buyer', CX, y, CW)
    bot = y + body_h
    figure(FX, y, FW, body_h, 1, 'Long horizons hurt a seller who cannot commit',
           [('Share kept with one bidder, by number of time steps. With few steps the last step acts as a '
             'deadline; with unlimited steps the share falls to 0 as ', ''), M('p'), (f' →{NB}1.', '')],
           series=[('2 steps', pts('t2'), GOLD, 4, 'line'),
                   ('5 steps', pts('t5'), AGED, 4, 'line'),
                   ('10 steps', pts('t10'), STEEL, 4, 'line'),
                   ('Unlimited', pts('tinf'), BLACK, 6, 'line')],
           xmax=1.0, xtitle='Depreciation parameter p (value kept per step)', xfmt='0.0', xmajor=0.2,
           legend_box=(0.16, 0.50, 0.42, 0.30))
    yt = text(TX, y, TW, [P('The seller posts a price each step and higher valuations buy first. Depreciation acts '
                            'like discounting, so this is the classic durable-goods problem [1, 3]. Each cutoff '
                            'trades a sale now against later sales:', after=0)], 'One buyer text 1')
    yt = eq('rec', TX, yt + 0.18, TW) + 0.08
    yt = text(TX, yt, TW, [P(M('x'), ' = cutoff ratio,   ', M('A'), SUB('t'), ' = revenue to come,   ',
                             M('B'), SUB('t'), ' = price ÷ cutoff', align='c', after=0, size=CAP,
                             color=MUTED, spacing=1.0)], 'One buyer symbols')
    m_b = mark()
    yt = text(TX, yt + 0.3, TW, [P('Over an unlimited horizon the cutoffs fall geometrically, and the seller '
                                   'keeps', after=0)], 'One buyer text 2')
    yt = eq('share', TX, yt + 0.12, TW)
    m_c = mark()
    free = (bot - STAT_H - 0.3) - yt
    check(free >= 0, f'section 4 text too tall by {-free:.2f} in')
    shift(m_b, m_c, free / 2)                 # equal space above and below the second chunk
    stats(TX, bot - STAT_H, TW, [('48%', ['kept at ', M('p'), f'{NB}={NB}0.9']),
                                 ('18%', ['kept at ', M('p'), f'{NB}={NB}0.99']),
                                 ('89%', ['worst case with only two time steps'])], 'One buyer stat')
    return bot, free


def sec5(y):
    y = bar(5, 'Multiple buyers', CX, y, CW)
    bot = y + body_h
    figure(FX, y, FW, body_h, 2, [('Curves collapse when plotted against ', 'b'), ('λ', 'mb')],
           ['Share kept over a long horizon, from the dynamic program. Checked by simulation and, for 2 bidders '
            'and 2 steps, by an explicit descending-clock equilibrium.'],
           series=[(f'p{NB}={NB}0.8', pts('p80'), GOLD, 4, 'line'),
                   (f'p{NB}={NB}0.9', pts('p90'), AGED, 4, 'line'),
                   (f'p{NB}={NB}0.95', pts('p95'), BLACK, 6, 'line')],
           xmax=6.0, xtitle='Bidders per effective time step, λ = n(1 − p)', xfmt='0', xmajor=1,
           legend_box=(0.60, 0.50, 0.32, 0.26))
    yt = text(TX, y, TW, [P('With ', M('n'), ' bidders and one item per step, this is Weber’s sequential-auction '
                            'setting [5] with depreciation and no commitment. Remaining valuations stay uniform on a '
                            'shrinking range [0, ', M('u'), '], so revenue scales with ', M('u'), ' and the equilibrium '
                            'reduces to a dynamic program over bidders and steps left.', after=0)],
              'Multiple buyers text 1')
    m_b = mark()
    yt = text(TX, yt + 0.3, TW, [P('A sale at step ', M('t'), ' is worth ', M('p'), ('t−1', 'm^'),
                                   ', so only about 1/(1 − ', M('p'), ') items matter:', after=0)],
              'Multiple buyers text 2')
    yt = eq('lam', TX, yt + 0.15, TW)
    m_c = mark()
    free = (bot - STAT_H - 0.3) - yt
    check(free >= 0, f'section 5 text too tall by {-free:.2f} in')
    shift(m_b, m_c, free / 2)
    stats(TX, bot - STAT_H, TW, [('64%', ['10 bidders at ', M('p'), f'{NB}={NB}0.9, long horizon']),
                                 ('97%', ['same 10 bidders, only 5 items']),
                                 ('93–95%', ['kept at ', M('λ'), f'{NB}={NB}4, for every ', M('p'),
                                                  ' tested'])], 'Multiple buyers stat')
    return bot, free


y4, free4 = sec4(TOP)
y5, free5 = sec5(y4 + GAP)

# =========================================================================================================
# RIGHT COLUMN
conj_p = [P(('Conjecture (scarcity law). ', 'b'), 'Over an unlimited horizon, as ', M('p'), f' →{NB}1 with ', M('λ'),
            f'{NB}={NB}', M('n'), '(1 − ', M('p'), ') fixed, the share converges to a limit ',
            M('S'), '(', M('λ'), ') that rises from 0 to 1, close to', after=0)]
FIT_SCALE = 2.8
conj_h = 0.25 + measure(conj_p, RW - 0.6) + 0.15 + eq_size('fit', FIT_SCALE)[1] + 0.25
fig3_t = [P(('Figure 3. ', 'b'), ('Limits as ', 'b'), ('p', 'mb'), (' → 1 follow one curve', 'b'),
            after=0, size=FIGT,
            spacing=1.0)]
cap3 = [P('Limits are extrapolated from ', M('p'), f'{NB}={NB}0.99 and 0.995.', after=0, size=CAP, color=MUTED,
          spacing=1.0)]
ev_p = [BUL('The fit matches every limit within 0.002 for 1 ≤ ', M('λ'), ' ≤ 4.'),
        BUL('Each extra unit of ', M('λ'), ' roughly halves the lost revenue.'),
        BUL('Keeping 90% needs ', M('λ'), ' ≈ 3.5; keeping 99% needs ', M('λ'),
            ' ≈ 7.', after=0)]
next_p = [BUL(('Step 3. ', 'b'), 'Known departures: track bidders by departure time. Does a bidder about to leave '
              'act like extra scarcity?'),
          BUL(('Step 4. ', 'b'), 'Private departures: random exits first, then private deadlines [6, 7].'),
          BUL(('Theory. ', 'b'), 'Prove the conjecture through a continuous-time limit; go beyond uniform '
              'valuations.', after=0)]
concl_p = [P(('Competition replaces commitment only through scarcity. ', 'b'), 'What matters is how many bidders '
             'compete for each item the seller can still sell.', after=0, size=26, color=WHITE, spacing=1.05)]
concl_h = BAR_H + 0.22 + measure(concl_p, RW - 0.6, 26) + 0.32

fixed = ((BAR_H + BAR_GAP) + conj_h + 0.35 + measure(fig3_t, RW, FIGT) + 0.05 + 0.08 + measure(cap3, RW, CAP)
         + 0.3 + measure(ev_p, RW) + GAP + (BAR_H + BAR_GAP) + measure(next_p, RW) + GAP + concl_h)
chart3_h = min(5.6, (BOT - TOP) - fixed)
right_slack = (BOT - TOP) - fixed - chart3_h
check(chart3_h >= 4.0, f'Figure 3 too small: {chart3_h:.2f} in')

m6 = mark()
y = bar(6, 'Proposed conjecture', RX, TOP, RW)
rect(RX, y, RW, conj_h, TINT, name='Conjecture box')
yc = text(RX + 0.3, y + 0.25, RW - 0.6, conj_p, 'Conjecture statement')
eq('fit', RX, yc + 0.15, RW, scale=FIT_SCALE)
y += conj_h + 0.35
grid = [round(0.2 * k, 1) for k in range(1, 31)]
p90 = dict(pts('p90'))
limits = {1.0: 0.487, 2.0: 0.736, 3.0: 0.864, 4.0: 0.929}
y = text(RX, y, RW, fig3_t, 'Figure 3 title') + 0.05
chart(RX, y, RW, chart3_h,
      [(f'Finite p{NB}={NB}0.9', [(l, p90[l]) for l in grid], RAIL, 4, 'line'),
       ('Fitted curve', [(l, 1 - math.exp(-2 * l / 3)) for l in grid], GOLD, 7, 'line'),
       (f'Limit as p{NB}→{NB}1', sorted(limits.items()), BLACK, 0, 'markers')],
      6.0, 'Bidders per effective time step, λ', '0', 1, (0.52, 0.47, 0.44, 0.30), 'Figure 3 chart')
y += chart3_h + 0.08
y = text(RX, y, RW, cap3, 'Figure 3 caption') + 0.3
y = text(RX, y, RW, ev_p, 'Conjecture evidence')
m7 = mark()
y = bar(7, 'Next steps', RX, y + GAP, RW)
y = text(RX, y, RW, next_p, 'Next steps text')
m8 = mark()
shift(m7, m8, right_slack / 2)

# 8 CONCLUSION: a black box that closes the right column
cy = BOT - concl_h
rect(RX, cy, RW, concl_h, BLACK, name='Conclusion box')
chip(8, RX, cy)
text(RX + BAR_H + 0.3, cy, RW - BAR_H - 0.45, [P(('Conclusion', 'bw'), after=0, size=HEAD, spacing=1.0)],
     'Section 8 title', anchor='m', h=BAR_H)
text(RX + 0.3, cy + BAR_H + 0.22, RW - 0.6, concl_p, 'Conclusion text', size=26)

prs.save(OUT)
print(f'saved {OUT}')
print(f'left sections {", ".join(f"{h:.2f}" for h in sec_h)} | slack {left_slack:.2f} in')
print(f'center body {body_h:.2f} in, spare text space {free4 - 0.2:.2f} / {free5 - 0.2:.2f} in')
print(f'right chart {chart3_h:.2f} in, slack {right_slack:.2f} in')
for p_ in PROBLEMS:
    print('PROBLEM:', p_)
if PROBLEMS:
    sys.exit(1)
