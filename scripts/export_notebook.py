"""Run a notebook from scratch and export it as HTML. The GitHub Action uses this; it is also handy on your machine.

Usage (from the project folder):
    uv run python scripts/export_notebook.py                          # notebooks/Group37_EDA_Code.ipynb -> build/
    uv run python scripts/export_notebook.py notebooks/X.ipynb --out build

Writes <out>/<name>.executed.ipynb (every cell run, outputs saved) and <out>/<name>.html (one self-contained file:
charts and the project images linked in the notebook are embedded). Your own copy of the notebook is not changed.
Exit code 1 if the notebook cannot be run to the end.
"""

import argparse
import base64
import html as htmllib
import mimetypes
import re
import sys
from pathlib import Path

import nbformat
from nbconvert import HTMLExporter

from make_submission import (
    execute_notebook,
)  # the same "run every cell in this environment" step the hand-in script uses

ROOT = Path(__file__).resolve().parent.parent


def embed_project_images(html: str, notebook_dir: Path) -> str:
    """Replace links like src="../dashboard/screenshots/x.png" by the image itself, so the HTML is one self-contained file.
    nbconvert refuses images outside the notebook's folder, so this does it for files inside this project only."""

    def embed(match: re.Match[str]) -> str:
        path = (notebook_dir / match[1]).resolve()
        if not path.is_file() or not path.is_relative_to(ROOT):
            return match[0]
        mime = mimetypes.guess_type(path.name)[0] or "image/png"
        return f'src="data:{mime};base64,{base64.b64encode(path.read_bytes()).decode("ascii")}"'

    return re.sub(r'src="(\.\./[^"]+\.(?:png|jpe?g|gif|svg))"', embed, html)


def github_slug(text: str) -> str:
    """The anchor VS Code and GitHub give a heading: lower case, punctuation removed, spaces become hyphens."""
    return re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")


def fix_heading_links(page: str) -> str:
    """The notebook's table of contents links to headings the way VS Code expects (#31-step-0-scan-every-column).
    nbconvert names the same headings differently (#3.1-Step-0:-scan-every-column), so point each link at the real id."""
    ids: dict[str, str] = {}
    for match in re.finditer(
        r'<h[1-6] id="([^"]+)">(.*?)<a class="anchor-link"', page, flags=re.S
    ):
        heading = htmllib.unescape(re.sub(r"<[^>]+>", "", match[2]))
        ids.setdefault(github_slug(heading), match[1])

    def retarget(match: re.Match[str]) -> str:
        return f'href="#{ids[match[1]]}"' if match[1] in ids else match[0]

    return re.sub(r'href="#([^"]+)"', retarget, page)


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "notebook", nargs="?", default="notebooks/Group37_EDA_Code.ipynb"
    )
    parser.add_argument("--out", default="build")
    args = parser.parse_args()

    notebook, out = (ROOT / args.notebook).resolve(), (ROOT / args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    executed = out / f"{notebook.stem}.executed.ipynb"

    print(f"Running {notebook.name} ...")
    error = execute_notebook(notebook, executed)
    if error:
        print("FAILED:", error)
        return 1

    # the notebook links images relative to its own folder (../dashboard/screenshots/...), so tell the exporter where that is
    exporter = HTMLExporter(embed_images=True)
    body, _ = exporter.from_notebook_node(
        nbformat.read(executed, as_version=4),
        resources={"metadata": {"path": str(notebook.parent), "name": notebook.stem}},
    )
    html = out / f"{notebook.stem}.html"
    html.write_text(
        fix_heading_links(embed_project_images(body, notebook.parent)), encoding="utf-8"
    )

    def shown(path: Path) -> Path:
        return path.relative_to(ROOT) if path.is_relative_to(ROOT) else path

    print(
        f"Wrote {shown(executed)} and {shown(html)} ({html.stat().st_size / 1e6:.1f} MB)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
