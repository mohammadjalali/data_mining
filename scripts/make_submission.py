"""Build the submission files for a deliverable, with the exact file names the guide requires.

Usage (from the project folder; standard library only):
    python3 scripts/make_submission.py d1      # Deliverable 1: EDA notebook + slides
    python3 scripts/make_submission.py d2      # Deliverable 2: clustering notebook + report

What it produces in submission/ (this folder is git-ignored):
    Group01_EDA_Code.ipynb, Group01_EDA_Slides.pdf               (d1: upload these two files)
    Group01_Clustering_Code.ipynb, Group01_Clustering_Report.pdf (d2: upload these two files)
    Group01_D1_package.zip / Group01_D2_package.zip              (everything needed to re-run the work)

Before it builds anything it checks that the notebook has no error outputs and that every code cell was run,
and it lists placeholders that are still in the files (names, TODO, "Placeholder" in the report).

Options:
    --group 01          group number used in the file names (default 01)
    --allow-missing     build even if the slides / the D2 notebook / the report PDF do not exist yet
    --no-dataset        leave data/acdc_members.csv out of the package (the notebook cannot run without it)
    --force             build even if the notebook has errors or unexecuted cells
    --out DIR           output folder (default submission)
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# files every package carries so that the work can be re-run
COMMON = ["README.md", "pyproject.toml", "uv.lock", ".python-version", "scripts/fetch_eurostat.py", "scripts/check_types.py", "scripts/make_submission.py"]
DATA_ALWAYS = ["data/external_eurostat_remote_work.csv", "data/acdc_members_analysis_ready.csv"]
DATASET = "data/acdc_members.csv"
DASHBOARD = ["dashboard/app.py", "dashboard/screenshots"]

NOTEBOOK_PLACEHOLDERS = [r"\bMember [ABC]\b", r"GroupXX", r"\bTODO\b", r"student IDs before submitting"]
REPORT_PLACEHOLDERS = [r"Placeholder", r"XXXXXXX", r"Fill in before submission", r"Signatures / names to be added", r"Student Name"]


def size(path: Path) -> str:
    n = path.stat().st_size
    return f"{n / 1_000_000:.1f} MB" if n >= 1_000_000 else f"{max(n // 1000, 1)} KB"


def check_notebook(path: Path) -> tuple[list[str], list[str]]:
    """Return (blocking problems, warnings) for a notebook."""
    nb = json.loads(path.read_text())
    problems, warnings = [], []
    code = [c for c in nb["cells"] if c["cell_type"] == "code" and "".join(c["source"]).strip()]
    unexecuted = [c for c in code if c.get("execution_count") is None]
    errors = [o for c in code for o in c.get("outputs", []) if o.get("output_type") == "error"]
    if unexecuted:
        problems.append(f"{path.name}: {len(unexecuted)} code cell(s) were never run (the guide wants every cell executed with visible outputs)")
    if errors:
        problems.append(f"{path.name}: {len(errors)} cell(s) end in an error")
    text = "\n".join("".join(c["source"]) for c in nb["cells"])
    for pattern in NOTEBOOK_PLACEHOLDERS:
        hits = len(re.findall(pattern, text))
        if hits:
            warnings.append(f"{path.name}: still contains '{pattern.strip(chr(92) + 'b')}' ({hits}x)")
    return problems, warnings


def check_report(report_dir: Path) -> list[str]:
    warnings = []
    for tex in sorted(report_dir.glob("sections/*.tex")):
        text = tex.read_text()
        for pattern in REPORT_PLACEHOLDERS:
            hits = len(re.findall(pattern, text))
            if hits:
                warnings.append(f"report/{tex.relative_to(report_dir)}: still contains '{pattern}' ({hits}x)")
    return warnings


def compile_report(report_dir: Path, target: Path) -> str | None:
    """Compile report/main.tex with pdflatex (two passes). Return an error message, or None on success."""
    if not shutil.which("pdflatex"):
        return "pdflatex not found: install a LaTeX distribution (MacTeX / TeX Live) or compile the report yourself"
    with tempfile.TemporaryDirectory() as tmp:
        for _ in range(2):
            run = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={tmp}", "main.tex"],
                                 cwd=report_dir, capture_output=True, text=True)
            if run.returncode != 0:
                lines = [l for l in run.stdout.splitlines() if l.startswith("!")]
                return "LaTeX failed: " + (lines[0] if lines else "see report/main.log")
        shutil.copy(Path(tmp) / "main.pdf", target)
    return None


def expand(paths: list[str], include_dataset: bool) -> list[Path]:
    files = []
    for rel in paths + ([DATASET] if include_dataset else []):
        path = ROOT / rel
        if path.is_dir():
            files += [p for p in sorted(path.rglob("*")) if p.is_file() and "__pycache__" not in p.parts and not p.name.startswith(".")]
        elif path.is_file():
            files.append(path)
    return files


def write_zip(target: Path, folder: str, files: list[Path]) -> None:
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(set(files)):
            archive.write(path, f"{folder}/{path.relative_to(ROOT).as_posix()}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("deliverable", choices=["d1", "d2"])
    parser.add_argument("--group", default="01")
    parser.add_argument("--allow-missing", action="store_true")
    parser.add_argument("--no-dataset", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--out", default="submission")
    args = parser.parse_args()

    g, d1 = args.group, args.deliverable == "d1"
    out = (ROOT / args.out)
    notebook_name = f"Group{g}_EDA_Code.ipynb" if d1 else f"Group{g}_Clustering_Code.ipynb"
    notebook = ROOT / "notebooks" / notebook_name
    second_name = f"Group{g}_EDA_Slides.pdf" if d1 else f"Group{g}_Clustering_Report.pdf"
    problems, warnings, missing = [], [], []

    # ---- required files
    if notebook.exists():
        p, w = check_notebook(notebook)
        problems += p
        warnings += w
    else:
        missing.append(f"notebooks/{notebook_name}")
    out.mkdir(exist_ok=True)
    second_target = out / second_name
    if d1:
        slides = next((c for c in (ROOT / "slides" / second_name, ROOT / second_name) if c.exists()), None)
        if slides:
            shutil.copy(slides, second_target)
        else:
            missing.append(f"slides/{second_name}")
    else:
        warnings += check_report(ROOT / "report")
        error = compile_report(ROOT / "report", second_target)
        if error:
            missing.append(f"{second_name} ({error})")

    if missing and not args.allow_missing:
        problems += [f"missing: {m}" for m in missing]
    else:
        warnings += [f"not built yet, left out: {m}" for m in missing]

    # ---- stop on blocking problems
    if problems and not args.force:
        print("NOT BUILT. Fix these first (or use --allow-missing / --force):")
        for item in problems:
            print("  -", item)
        return 1
    if problems:
        warnings += [f"forced despite: {item}" for item in problems]

    # ---- the files to upload + the package
    produced = []
    if notebook.exists():
        shutil.copy(notebook, out / notebook_name)
        produced.append(out / notebook_name)
    if second_target.exists():
        produced.append(second_target)

    support = COMMON + DASHBOARD + ["docs/EDA_WALKTHROUGH.md"] + DATA_ALWAYS + [f"notebooks/{notebook_name}"]
    if d1:
        support += ["slides"]
    else:
        support += ["report/main.tex", "report/Makefile", "report/sections", "report/figures", f"notebooks/Group{g}_EDA_Code.ipynb"]
    files = expand(support, include_dataset=not args.no_dataset)
    if args.no_dataset:
        warnings.append("dataset left out of the package: put data/acdc_members.csv back before running the notebook")
    package = out / f"Group{g}_{args.deliverable.upper()}_package.zip"
    write_zip(package, package.stem, files)
    produced.append(package)

    print(f"Built in {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}/:")
    for path in produced:
        print(f"  {path.name:42s} {size(path)}")
    print(f"\nUpload: {notebook_name} and {second_name}" + ("" if all(p.exists() for p in (out / notebook_name, second_target)) else "  (one of them does not exist yet)"))
    print(f"The package ({package.name}, {len(set(files))} files) holds everything needed to re-run the work.")
    if warnings:
        print("\nStill to do before you upload:")
        for item in warnings:
            print("  -", item)
    return 0


if __name__ == "__main__":
    sys.exit(main())
