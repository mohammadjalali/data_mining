# Interactive pages (bonus 4 and 6)

- `clusters.html`: 3D cluster view with filters, member details and export
- `dendrogram.html`: interactive dendrogram for value, behaviour and merged

## Run on your computer

    uv run python scripts/build_site.py      # makes data.json (run notebooks 01 to 03 first)
    cd interactive && python3 -m http.server 8000

Then open http://localhost:8000. Opening the files directly does not work.

## Host with GitHub Pages

The branch `pages-site` holds a ready copy. After the repository is public:
Settings, Pages, "Deploy from a branch", branch `pages-site`, folder `/ (root)`.

If the pages or the data change, the branch has to be updated.
