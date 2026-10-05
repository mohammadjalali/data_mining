# Builds EDA_Report.pdf (two passes for the table of contents). Needs pdflatex; run: make
.PHONY: all figures clean

all: EDA_Report.pdf

EDA_Report.pdf: main.tex sections/*.tex figures/*.png
	pdflatex -jobname=EDA_Report -interaction=nonstopmode -halt-on-error main.tex
	pdflatex -jobname=EDA_Report -interaction=nonstopmode -halt-on-error main.tex

# redraw the extra charts from the analysis-ready table (run the notebook first)
figures:
	cd .. && uv run python scripts/make_report_figures.py

clean:
	rm -f EDA_Report.aux EDA_Report.log EDA_Report.out EDA_Report.toc EDA_Report.lof EDA_Report.lot
