#!/bin/sh
# Compile each slide formula to its own 400-dpi PNG (formula only, no prose).
#   sh VIZ/latex/build.sh [copy-dir]
# Needs tectonic (brew install tectonic) and pdftoppm (poppler).
# Definitions follow the unchanged AnalogCoder-Pro checker and VIZ/common.py.
set -e
cd "$(dirname "$0")"
mkdir -p build ../figures

formula() {  # $1 = name, $2 = LaTeX math (display style)
  cat > "build/$1.tex" <<EOF
\documentclass[border=4pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{newtxtext,newtxmath}
\usepackage{amsmath}
\newcommand{\PASS}{\mathit{PASS}}
\begin{document}
\fontsize{24}{30}\selectfont
\$\displaystyle $2\$
\end{document}
EOF
  tectonic --chatter minimal "build/$1.tex" 2>/dev/null
  pdftoppm -png -r 400 -singlefile "build/$1.pdf" "../figures/formula_$1"
  echo "VIZ/figures/formula_$1.png"
  if [ -n "$COPY" ]; then cp "../figures/formula_$1.png" "$COPY/"; fi
}
COPY="$1"

# 1. A generated program passes: it runs, it simulates, every check for its type holds
formula pass '\PASS(c)=1 \iff (e=0)\wedge(s=0)\wedge\Big(\bigwedge_{\varphi\in\Phi_\tau}\varphi(c,z)=1\Big)'

# 2. One trial: up to G = 3 generations (initial + 2 repairs), success if any passes
formula trial 'y=\max_{0\le g<3}\PASS\big(c^{(g)}\big)'

# 3. Pass@k (Chen et al. 2021, as in AnalogCoder), averaged over tasks
formula passk '\mathit{Pass@k}=1-\tbinom{n-c}{k}\big/\tbinom{n}{k}'

# 4. Repair success: share of failed first answers that a repair rescued
formula repair_success '\mathit{RS}=\frac{\#\{\PASS(c^{(0)})=0,\ y=1\}}{\#\{\PASS(c^{(0)})=0\}}'

# 5. Token cost: every call (generation, summary, waveform analysis)
formula tokens 'T=\sum_{j\in\text{calls}}\big(\mathit{in}_j+\mathit{out}_j\big)'

# 6. Paired per-task difference against full history
formula paired_diff '\Delta_m=\frac{1}{|\mathcal{T}|}\sum_{t\in\mathcal{T}}\big(\hat p_{t,m}-\hat p_{t,\mathrm{FH}}\big)'
