# Tech stack

- Static HTML + inline CSS + vanilla JS; no bundler, no dependencies, no tests.
- Hosting: GitHub Pages via Actions (`actions/upload-pages-artifact` path '.', `deploy-pages`).
- Python only for `projects/taxi/export_data.py` (geopandas, pandas, numpy).
- Media rendered elsewhere (Manim in the project repos) and committed as mp4/jpg.
