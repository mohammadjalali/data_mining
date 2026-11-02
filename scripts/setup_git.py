"""One-time git setup for this clone, so notebooks never cause merge conflicts over outputs or metadata.

Usage (from the project folder, once per clone; standard library only):
    python3 scripts/setup_git.py            # configure and verify
    python3 scripts/setup_git.py --check    # only verify, change nothing

What it sets (in this clone's .git/config only):
    filter.nbclean.clean     runs scripts/clean_notebook.py whenever a notebook is staged
    filter.nbclean.smudge    does nothing (git insists on one for a required filter)
    filter.nbclean.required  makes git stop with an error if the filter cannot run, instead of silently committing outputs
    merge.renormalize        re-applies the filter when merging, so two people who re-ran the notebook do not conflict
The .gitattributes file (committed) tells git which files use the filter. Everyone must run this script once after cloning.
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from clean_notebook import is_clean  # noqa: E402

PYTHON = "python" if sys.platform == "win32" else "python3"
SETTINGS = {
    "filter.nbclean.clean": f"{PYTHON} scripts/clean_notebook.py",
    "filter.nbclean.smudge": f"{PYTHON} scripts/clean_notebook.py --passthrough",
    "filter.nbclean.required": "true",
    "merge.renormalize": "true",
}


def git(*args: str) -> str:
    run = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return run.stdout.strip() if run.returncode == 0 else ""


def verify() -> list[str]:
    """Return what is wrong (an empty list means all good)."""
    problems = []
    for key, value in SETTINGS.items():
        if git("config", "--local", "--get", key) != value:
            problems.append(
                f"git setting {key} is missing: run python3 scripts/setup_git.py"
            )
    attributes = ROOT / ".gitattributes"
    if not attributes.exists() or "filter=nbclean" not in attributes.read_text():
        problems.append(".gitattributes does not assign the nbclean filter to *.ipynb")
    for notebook in git("ls-files", "*.ipynb").splitlines():
        stored = subprocess.run(
            ["git", "show", f":{notebook}"], cwd=ROOT, capture_output=True, text=True
        ).stdout
        try:
            if stored.strip() and not is_clean(stored):
                problems.append(
                    f"{notebook}: the copy stored in git still has outputs or machine metadata "
                    f"(stage it again with: git add {notebook}, or git add --renormalize .)"
                )
        except json.JSONDecodeError:
            problems.append(f"{notebook}: not valid notebook JSON")
    return problems


def main() -> int:
    if "--check" not in sys.argv:
        for key, value in SETTINGS.items():
            subprocess.run(
                ["git", "config", "--local", key, value], cwd=ROOT, check=True
            )
        print("Configured the notebook filter for this clone.")
    problems = verify()
    if problems:
        print("\nStill to fix:")
        for item in problems:
            print("  -", item)
        return 1
    print("All good: notebooks are cleaned when staged, and merges ignore outputs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
