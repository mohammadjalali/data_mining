# Shortcuts from the project folder. Needs pdflatex for the PDFs. Run `make help` to list them.
.PHONY: help slides figures course report eda-report

help:
	@echo "make slides   build the older LaTeX draft of the slides (the hand-in deck is slides/Group37_EDA_Slides.pptx)"
	@echo "make figures  redraw the slide charts from the notebook output (run the notebook first)"
	@echo "make course   build docs/notebook_course/ACDC_EDA_Notebook_Course.pdf"
	@echo "make report   build report/main.pdf"
	@echo "make eda-report  build eda_report/EDA_Report.pdf (the full EDA report)"

slides:
	$(MAKE) -C slides

figures:
	uv run python scripts/make_slide_figures.py

course:
	$(MAKE) -C docs/notebook_course

report:
	$(MAKE) -C report

eda-report:
	$(MAKE) -C eda_report
