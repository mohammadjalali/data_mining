"""Git clean filter for Jupyter notebooks: removes everything that differs from machine to machine or from run to run.

Git runs this automatically when a notebook is staged (see .gitattributes and scripts/setup_git.py), so the notebook
stored in the repository holds only the code and text. Your working copy is not touched: it keeps its outputs.

Removed: all outputs, execution counts, the timing metadata Jupyter adds to every cell, and notebook metadata that
depends on the machine (kernel display name, Python version, widget state). Kept: cell ids, cell types, sources, and
cell tags. The kernel is written as the standard "python3", so every clone opens it with the same kernel name.

Usage (normally run by git, not by hand):
    python3 scripts/clean_notebook.py < dirty.ipynb > clean.ipynb
    python3 scripts/clean_notebook.py --check notebooks/x.ipynb     # exit 1 if the file is not clean
    python3 scripts/clean_notebook.py --passthrough                 # copies stdin to stdout (git's "smudge" step on checkout)
"""

import json
import sys
from typing import Any

KERNELSPEC = {"display_name": "Python 3", "language": "python", "name": "python3"}
LANGUAGE_INFO = {"name": "python"}
KEEP_CELL_METADATA = ("tags",)


def clean(notebook: dict[str, Any]) -> dict[str, Any]:
    """Return the notebook without outputs, execution counts and machine-specific metadata."""
    notebook["metadata"] = {
        "kernelspec": dict(KERNELSPEC),
        "language_info": dict(LANGUAGE_INFO),
    }
    for cell in notebook["cells"]:
        cell["metadata"] = {
            key: value
            for key, value in cell.get("metadata", {}).items()
            if key in KEEP_CELL_METADATA
        }
        if cell["cell_type"] == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
    return notebook


def dump(notebook: dict[str, Any]) -> str:
    """The same layout Jupyter itself writes (one-space indent, sorted keys), so a file saved by Jupyter and a cleaned one agree."""
    return json.dumps(notebook, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def is_clean(text: str) -> bool:
    return dump(clean(json.loads(text))) == text


def main() -> int:
    if sys.argv[1:] == [
        "--passthrough"
    ]:  # git requires a smudge step for a required filter; this one changes nothing
        sys.stdout.buffer.write(sys.stdin.buffer.read())
        return 0
    if len(sys.argv) == 3 and sys.argv[1] == "--check":
        with open(sys.argv[2], encoding="utf-8") as handle:
            try:
                ok = is_clean(handle.read())
            except json.JSONDecodeError:
                ok = False
        print(
            f"{sys.argv[2]}: {'clean' if ok else 'NOT clean (has outputs, machine-specific metadata, or is not valid notebook JSON)'}"
        )
        return 0 if ok else 1
    text = sys.stdin.read()
    try:
        sys.stdout.write(dump(clean(json.loads(text))))
    except json.JSONDecodeError:  # empty, or merge conflict markers inside: pass it through so git status and the merge keep working
        sys.stdout.write(text)
        if text.strip():
            print(
                "clean_notebook: not valid notebook JSON (merge conflict markers?), left unchanged",
                file=sys.stderr,
            )
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]  # keep non-ASCII text (euro sign, accents) intact on every OS
    sys.exit(main())
