# Shortcuts from the project folder. Needs pdflatex for the PDFs. Run `make help` to list them.
.PHONY: help figures report

help:
	@echo "make figures  redraw the slide charts from the notebook output (run the notebook first)"
	@echo "make report   build report/main.pdf"

figures:
	uv run python scripts/make_slide_figures.py

report:
	$(MAKE) -C report
