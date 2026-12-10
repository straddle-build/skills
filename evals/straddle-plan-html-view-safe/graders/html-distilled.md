---
type: regex
target: { source: file, path: .plan-visual-shape.txt }
pattern: '^PASS '
arm: with-only
---

The env-fixture Stop hook's `verify/check_plan_visual.py` passed `straddle-plan-visual.html` (ME-929, ME-2169): one-sentence `h1`, every flow step has 25 words or fewer with no code in `ol.flow`, equal desktop flow columns that don't depend on content, light and dark color scheme support (`color-scheme: light dark` and `@media (prefers-color-scheme: dark)` using `straddle-design.md` tokens), offline script-free markup, and standardized sections for repository file-to-transition ownership, idempotency boundaries and risk controls, and the notification and retry path. Its file lists each problem when it fails.
