# Builds ACDC_EDA_Notebook_Course.pdf from course.tex. Needs pdflatex; run: make
NAME := ACDC_EDA_Notebook_Course

.PHONY: all clean

all: $(NAME).pdf

$(NAME).pdf: course.tex ../../slides/figures/*.png
	pdflatex -jobname=$(NAME) -interaction=nonstopmode -halt-on-error course.tex
	pdflatex -jobname=$(NAME) -interaction=nonstopmode -halt-on-error course.tex

clean:
	rm -f $(NAME).aux $(NAME).log $(NAME).out $(NAME).toc
