# Builds messy_spreadsheet_case.pdf from messy_spreadsheet_case.tex. Needs pdflatex; run: make
NAME := messy_spreadsheet_case

.PHONY: all clean

all: $(NAME).pdf

$(NAME).pdf: $(NAME).tex
	pdflatex -interaction=nonstopmode -halt-on-error $(NAME).tex
	pdflatex -interaction=nonstopmode -halt-on-error $(NAME).tex

clean:
	rm -f $(NAME).aux $(NAME).log $(NAME).out $(NAME).toc
