MAIN := main
PDF := $(MAIN).pdf
SECTIONS := $(wildcard sections/*.tex)

.PHONY: all clean distclean

all: $(PDF)

$(PDF): $(MAIN).tex $(SECTIONS)
	@if command -v latexmk >/dev/null 2>&1; then \
		latexmk -pdf -interaction=nonstopmode -halt-on-error $(MAIN).tex; \
	elif command -v pdflatex >/dev/null 2>&1; then \
		pdflatex -interaction=nonstopmode -halt-on-error $(MAIN).tex; \
		pdflatex -interaction=nonstopmode -halt-on-error $(MAIN).tex; \
	else \
		echo "No LaTeX engine found (need latexmk or pdflatex)."; \
		echo "Install one, e.g.: sudo apt-get install -y texlive-latex-base texlive-latex-extra texlive-fonts-recommended latexmk"; \
		exit 1; \
	fi

clean:
	@if command -v latexmk >/dev/null 2>&1; then latexmk -c $(MAIN).tex; fi
	rm -f $(MAIN).aux $(MAIN).log $(MAIN).out $(MAIN).toc $(MAIN).fls $(MAIN).fdb_latexmk $(MAIN).synctex.gz
	rm -f sections/*.aux

distclean: clean
	rm -f $(PDF)
