"""Run a notebook from scratch and export it as HTML. The GitHub Action uses this; it is also handy on your machine.

Usage (from the project folder):
    uv run python scripts/export_notebook.py                          # notebooks/Group01_EDA_Code.ipynb -> build/
    uv run python scripts/export_notebook.py notebooks/X.ipynb --out build

Writes <out>/<name>.executed.ipynb (every cell run, outputs saved) and <out>/<name>.html (one self-contained file:
charts and the project images linked in the notebook are embedded). Your own copy of the notebook is not changed.
Exit code 1 if the notebook cannot be run to the end.
"""
import argparse
import base64
import mimetypes
import re
import sys
from pathlib import Path

import nbformat
from nbconvert import HTMLExporter

from make_submission import execute_notebook   # the same "run every cell in this environment" step the hand-in script uses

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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("notebook", nargs="?", default="notebooks/Group01_EDA_Code.ipynb")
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
    body, _ = exporter.from_notebook_node(nbformat.read(executed, as_version=4),
                                          resources={"metadata": {"path": str(notebook.parent), "name": notebook.stem}})
    html = out / f"{notebook.stem}.html"
    html.write_text(embed_project_images(body, notebook.parent), encoding="utf-8")
    print(f"Wrote {executed.relative_to(ROOT)} and {html.relative_to(ROOT)} ({html.stat().st_size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
