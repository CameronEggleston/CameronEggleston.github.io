# Conventions

- Edit `index.html` in place; keep CSS in the head `<style>` using existing custom properties; no external CSS/JS libraries or CDNs added casually.
- New project: copy an existing `.card.project` block (kicker "Project · YEAR", h2 as the question/outcome, 3 `.stat` items with `.num`/`.lbl`, themed video figure + figcaption, `.project-body` with a `.finding` paragraph, `.tags` list, `.links` with case-study + code links). Newest project first.
- Accessibility: `aria-label` on stat lists, tag lists and videos (descriptive), semantic sections, `role="list"` where divs act as lists.
- Writing: plain, first-person, concrete numbers; credits Claude where AI helped.
- `<!-- EDIT: ... -->` comments mark spots the author intends to customise.
