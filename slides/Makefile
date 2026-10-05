# Builds slides/Group01_EDA_Slides.pdf (the hand-in file name) from main.tex. Needs pdflatex; run: make
NAME := Group01_EDA_Slides

.PHONY: all figures clean

all: $(NAME).pdf

$(NAME).pdf: main.tex figures/*.png
	pdflatex -jobname=$(NAME) -interaction=nonstopmode -halt-on-error main.tex
	pdflatex -jobname=$(NAME) -interaction=nonstopmode -halt-on-error main.tex

# redraw the charts from the analysis-ready table (run the notebook first)
figures:
	cd .. && uv run python scripts/make_slide_figures.py

clean:
	rm -f $(NAME).aux $(NAME).log $(NAME).nav $(NAME).out $(NAME).snm $(NAME).toc $(NAME).vrb
