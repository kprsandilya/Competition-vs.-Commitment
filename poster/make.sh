#!/usr/bin/env bash
# Builds poster.pptx (36 x 24 in). Needs: pdflatex + pdfinfo + pdftocairo (equations), python-pptx,
# the Carlito/Caladea fonts (metric-compatible with Calibri/Cambria, used to measure text), and the
# official Purdue signature as a transparent PNG, passed as LOGO (not included: Purdue trademark).
set -e
cd "$(dirname "$0")"
LOGO=${LOGO:-purdue_mark.png}
(cd eq && python3 eqs.py)
python3 build.py poster.pptx "$LOGO" figcoords.json eq
# optional PDF preview: soffice --headless --convert-to pdf poster.pptx
