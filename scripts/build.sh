#!/bin/sh
set -eu
mkdir -p work
cd tex
for j in 1 2 3; do
 pdflatex -halt-on-error -interaction=nonstopmode main.tex >../work/latex.txt || { tail -22 ../work/latex.txt;exit 1; }
done
if grep -Ei 'warning:|warning \(|Overfull|Underfull|Missing character:|undefined references|multiply defined' main.log; then
 exit 1
fi
grep 'Output written' main.log
