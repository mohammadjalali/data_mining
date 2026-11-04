# Builds project_walkthrough.pdf. Needs pdflatex. Run: make
# Figures: uv run python docs/project_walkthrough/figs/make_figs.py (from the repository root)
NAME := project_walkthrough

.PHONY: all clean figs

all: $(NAME).pdf

$(NAME).pdf: $(NAME).tex preamble.tex $(wildcard chapters/*.tex)
	pdflatex -interaction=nonstopmode -halt-on-error $(NAME).tex
	pdflatex -interaction=nonstopmode -halt-on-error $(NAME).tex

figs:
	cd ../.. && uv run python docs/project_walkthrough/figs/make_figs.py

clean:
	rm -f $(NAME).aux $(NAME).log $(NAME).out $(NAME).toc
