# Technical Supplement

Lilian Xu and Bertrand Hassani

From this directory run the following three times with a local LaTeX installation with the standard article class, geometry, amsmath, amssymb, booktabs, graphicx, xcolor, fancyhdr, microtype and hyperref.

    pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error main.tex

The result is main.pdf. All tables and the vector interval plot are editable TeX. Cross-references, the contents and the bibliography are local. No network, shell escape, model files or individual observations are needed. PDF bytes can vary with platform, TeX distribution and fonts.
