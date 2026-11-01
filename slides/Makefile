# Builds the older LaTeX draft slides/Beamer_draft_EDA_Slides.pdf from main.tex. The hand-in deck is Group37_EDA_Slides.pptx, exported to Group37_EDA_Slides.pdf. Needs pdflatex; run: make
NAME := Beamer_draft_EDA_Slides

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
