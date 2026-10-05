# Shortcuts from the project folder. Needs pdflatex for the PDFs. Run `make help` to list them.
.PHONY: help slides figures course report

help:
	@echo "make slides   build slides/Group01_EDA_Slides.pdf"
	@echo "make figures  redraw the slide charts from the notebook output (run the notebook first)"
	@echo "make course   build docs/notebook_course/ACDC_EDA_Notebook_Course.pdf"
	@echo "make report   build report/main.pdf"

slides:
	$(MAKE) -C slides

figures:
	uv run python scripts/make_slide_figures.py

course:
	$(MAKE) -C docs/notebook_course

report:
	$(MAKE) -C report
