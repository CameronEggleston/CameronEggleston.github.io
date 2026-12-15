# Commands

- Preview locally from repo root: `python3 -m http.server 8000` then open http://localhost:8000 (needed for `projects/taxi/` fetches; file:// breaks them).
- Check theme both ways: emulate `prefers-color-scheme` light/dark in the browser (Playwright: `page.emulate_media(color_scheme="light")`).
- Deploy = merge/push to `main` (workflow runs automatically; `workflow_dispatch` for manual).
