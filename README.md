# family-recipes-pdf

Builds the **Family Recipes** Kindle Scribe PDF (tappable contents, A–Z index, prev/next buttons) from `recipes.json`.

- `recipes.json` – every recipe in the book, in book order. The source of truth for the PDF. Fields: `title`, `cat`, `sort` (A–Z key), `meta` (one line), `desc` (italic blurb), `ing` (`{t:i|h, html}`), `steps` (`{t:s|h, html, img?}`), `notes`.
- `style.css` – the fixed, approved design. Changing spacing changes page breaks; re-run `verify.py` after any edit.
- `build.py` – `python3 build.py out.pdf` (needs `weasyprint`, fonts Lora, Source Sans 3, Inter, DejaVu Sans, Noto Serif CJK JP).
- `verify.py` – `python3 verify.py out.pdf previous.pdf` page/link/orphan checks and a word-for-word comparison with the last version.
- `tools_parse_pdf.py` – one-time tool that read the v2 PDF back into recipes.json; only needed to recover data from a PDF.
- `images/` – step photos referenced from `recipes.json`.

## Adding a recipe
1. Post it on the Basecamp Recipes board.
2. Add it to `recipes.json` (book order within its category; set `sort`, ignoring a leading "The"). Steps: `<b>` lead-ins, `<br>` for hard line breaks, `{t:h}` sub-headings restart numbering.
3. `python3 build.py out.pdf && python3 verify.py out.pdf <previous>.pdf`.
4. Name the file `Family_Recipes_Kindle_Scribe_v{N}_{YYYY-MM-DD}.pdf` (N = last version + 1) and send for approval; after approval upload to Basecamp as a new version of the existing PDF.
5. Commit and push `recipes.json` (and `images/`).

## Versions
- v3 – 2026-11-27 – 36 recipes, 80 pages (added Gingerbread Men Cookies). Superseded before upload.
- v4 – 2026-11-27 – same content; bottom PREV / category / NEXT buttons are now tappable links, cover button text centered.

- v5 – 2026-11-27 – Gingerbread Men Cookies: added egg-free option (ingredient line, step 2, first note). Not yet tested in the recipe.
- v6 – 2026-11-27 – Gingerbread Men Cookies: dough steps 1–5 replaced with the real wording from the recipe page screenshots (earlier text was filled in by Claude); steps 6–13 checked against sugarspunrun.com.

Note: build the bottom buttons as table cells, not flex items; WeasyPrint drops link annotations on flex items.
