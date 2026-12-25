# Interactive pages (bonus 4 and 6)

- `clusters.html`: 3D cluster view with filters, member details and export
- `dendrogram.html`: interactive dendrogram for value, behaviour and merged

## Run on your computer

    uv run python scripts/build_site.py      # makes data.json (run notebooks 01 to 03 first)
    cd interactive && python3 -m http.server 8000

Then open http://localhost:8000. Opening the files directly does not work.

## Online version

GitHub Pages publishes this folder on every change to `main` (`.github/workflows/pages.yml`).
After the data changes, run the build script again and commit `data.json`.
