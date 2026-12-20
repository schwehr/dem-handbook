# AGENTS.md

Instructions for AI coding and writing agents working in **The Digital Elevation Models Handbook** (`dem-handbook`).

## Project Overview

This repository contains:
- **`book/`** — A unified [Quarto](https://quarto.org/) textbook and engineering reference (*The Digital Elevation Models Handbook*, authored/directed by Kurt Schwehr with Generative AI, released under `CC BY 4.0`). It comprises **12 Parts (62 chapters)**, **9 Appendices (A–I)**, front matter (`index.qmd`, `front-matter/notation.qmd`), and a verified master BibTeX bibliography (`book/references.bib`, 1,511 keys), published to GitHub Pages as HTML and a downloadable LuaLaTeX PDF.
- **`checklists/`** — Field-ready, signable operational survey checklists across **7 collection modalities**, 7 shared templates/guides in `checklists/_shared/`, and a standalone Python linter.

Read **`book/STYLE_GUIDE.md`** before making substantive edits under `book/`. It is the binding contract for canonical standards/facts, chapter structure, formatting, and the exact file manifest.

## Repository Layout

```text
.
├── book/
│   ├── _quarto.yml                 # Book structure, HTML/PDF formats, execute: freeze: auto
│   ├── STYLE_GUIDE.md              # Binding authoring contract + §5 Unified Book Manifest
│   ├── index.qmd                   # Preface (.unnumbered #sec-preface)
│   ├── front-matter/notation.qmd   # Master symbol & coordinate reference (.unnumbered #sec-notation)
│   ├── chapters/ch01-*.qmd..ch62-*.qmd
│   ├── references.qmd              # References stub (.unnumbered #sec-references)
│   ├── appendices/app-a-*.qmd..app-i-*.qmd
│   ├── references.bib              # Master BibTeX bibliography
│   ├── pdf-preamble.tex            # LuaLaTeX font fallback, figure sizing, longtable styling
│   ├── styles.css                  # HTML theme overrides
│   └── tools/
│       ├── check_quarto_book.py    # Automated source, BibTeX, HTML, and DOI validator
│       └── citekey_index.txt       # Compact "citekey | author (year) | title" lookup index
├── checklists/
│   ├── README.md                   # Platform-selection matrix & checklist portal
│   ├── _shared/                    # 7 cross-cutting templates & white-ribbon guide
│   ├── <modality>/00..09-*.md      # 7 modalities × 10 standardized lifecycle checklists
│   └── tools/check_checklists.py   # Automated checklist linter & built-in --self-test
├── .github/workflows/publish-book.yml  # CI: validate + HTML (PRs) / HTML+PDF deploy (main)
└── requirements.txt                # Python deps for executable Quarto figures & validators
```

Generated build/cache directories (`book/_book/`, `book/_freeze/`, `book/.quarto/`, `book/*/*_files/`, `.venv/`) are gitignored—never commit them.

## Common Commands

Use system `python3` (with packages from `requirements.txt`: `numpy`, `matplotlib`, `scipy`, `jupyter`, `ipykernel`, `nbclient`, `nbformat`, `pyyaml`) and `quarto` (`>= 1.5`, tested on `1.11.9`).

```bash
# Validate book sources (structure, manifest/_quarto.yml parity, BibTeX, cross-refs, Mermaid/Python)
python3 book/tools/check_quarto_book.py --strict --quiet

# Render HTML book only (matches PR CI) and validate rendered HTML
quarto render book --to html
python3 book/tools/check_quarto_book.py --strict --check-html --quiet

# Render PDF only (requires LuaLaTeX, required TeX/Unicode fonts, and Chrome/Chromium for Mermaid)
quarto render book --to pdf

# Render both HTML and downloadable PDF (matches main-branch CI)
quarto render book

# Live preview during editing
quarto preview book

# Optional networked DOI audit (Crossref / doi.org)
python3 book/tools/check_quarto_book.py --strict --check-dois --quiet

# Checklist validator built-in unit tests and per-modality validation
python3 checklists/tools/check_checklists.py --self-test
python3 checklists/tools/check_checklists.py --dir checklists/<modality> --quiet

# Full checklist corpus validation (see Known Repository Caveats below)
python3 checklists/tools/check_checklists.py --quiet
```

## Book Authoring Rules (`book/`)

Always follow `book/STYLE_GUIDE.md`. Key validator-enforced invariants and common traps:

1. **Manifest & `_quarto.yml` lockstep:** `check_quarto_book.py` enforces that the chapter/appendix list in `book/_quarto.yml` matches the §5 Unified Book Manifest in `book/STYLE_GUIDE.md` in exact order. Update both together when adding, removing, or reordering `.qmd` files.
2. **No manual numbering; exact H1 IDs:** Quarto auto-numbers chapters and sections (`number-sections: true`). Never prefix headings with `Chapter N`, `Appendix X`, or `1.1`. Every `.qmd` H1 must carry its exact manifest ID (e.g., `# Terrestrial Uses of Elevation Data {#sec-ch01}`).
3. **Cross-references vs. unnumbered pages:**
   - Cross-reference numbered chapters and appendices using Quarto IDs (`@sec-chNN`, `@sec-app-a`–`@sec-app-i`), not relative `.qmd` links.
   - `index.qmd`, `front-matter/notation.qmd`, and `references.qmd` are `.unnumbered`; **never** write `@sec-preface`, `@sec-notation`, or `@sec-references` (validator hard failure). Link to them with relative Markdown links (e.g., `[Notation Reference](../front-matter/notation.qmd)`).
4. **Mandatory chapter structure (`chapters/chNN-*.qmd`):**
   - Lead sentence + `**In this chapter.**` abstract; target **3,500–6,000 words** (hard fail `< 2,200`; appendices hard fail `< 1,500`).
   - Mandatory H2 sections in strict order: `## Mathematical Foundations` (when present, must precede the next section) → `## Validation, Error Budgets, and Uncertainty` → `## Historical Evolution` → `## Software Ecosystem` → `## Standards and Guides` → `## Common Pitfalls` (`>= 8` bullets) → `## Key Takeaways` (`>= 6` bullets). Existing chapters also include a closing `## Further Exploration: Wikipedia and Video Resources` section.
   - `>= 2` native Quarto callouts (`::: {.callout-note|tip|important|warning|caution title="..."}`); **never** use GitHub alert syntax (`> [!WARNING]`).
   - `>= 1` real `{mermaid}` diagram or executable `{python}` figure; zero legacy `<!-- figure: ... -->` placeholders.
5. **Executable `{python}` vs. illustrative code blocks:**
   - `{python}` blocks are executed by Quarto (`execute: freeze: auto`): keep them fast, deterministic (`np.random.default_rng(42)`), restricted to Python stdlib + `numpy`/`matplotlib`/`scipy`, and include `#| label: fig-chNN-...` and `#| fig-cap: "..."`.
   - External CLI/SDK snippets (GDAL, PDAL, GMT, GEE, Bash, SQL, R, C++) **must** use plain fenced blocks (`` ```bash ``, `` ```python ``), never `` ```{python} ``.
   - Because `book/_freeze/` is gitignored, CI re-executes Python blocks cleanly; test locally after modifying any `{python}` block.
6. **Mermaid diagrams (`{mermaid}`):**
   - Use only supported diagram types (`flowchart`, `graph`, `sequenceDiagram`, `stateDiagram`, `classDiagram`, `erDiagram`).
   - Quote labels containing parentheses, brackets, colons, or slashes (`A["Label (Info)"]`).
   - **Never** use HTML tags (`<br/>`, etc.)—this is a validator hard failure. Prefer single-line node labels over `\n` for clean PDF rendering.
7. **Citations & Canonical Facts:**
   - Search `book/tools/citekey_index.txt` before adding entries to `book/references.bib`. Every `@citekey` must exist in `references.bib`, which must remain brace-balanced with zero duplicate keys. Keep `book/tools/citekey_index.txt` in sync if you add or remove BibTeX keys.
   - Never fabricate DOIs, citations, or standards editions. Enforce the canonical standards/fact sheet in `book/STYLE_GUIDE.md` §1 (IHO S-44 Ed. 6.2.0, S-102 Ed. 3.0.0, USGS LBS 2025 rev. A, ASPRS PAS Ed. 2, NGS Modernized NSRS 2026 beta / 2027 release, U.S. Survey Foot retired Dec 31, 2022, GEBCO_2026 28.7 %).
8. **Math, Units, Signs & LuaLaTeX PDF Safety:**
   - Escape literal currency `$` as `\$` outside code blocks (unbalanced `$` fails validation and breaks MathJax/LaTeX).
   - Use SI primary units; explicitly declare elevation (`+z ↑`, ENU) vs. depth (`+d ↓`, NED); never write bare `±X` without a statistic/confidence label (`1σ`, `RMSE`, `95 %`, `NMAD`, etc.).
   - Zero placeholders (`TODO`, `TBD`, `(verify)`, `lorem ipsum`) outside code blocks.
   - PDF builds use LuaLaTeX with `TeX Gyre Pagella` / `TeX Gyre Pagella Math`, `DejaVu Sans` / `DejaVu Sans Mono`, and `Symbola` fallback (`book/pdf-preamble.tex`). **Avoid emojis and non-Latin scripts** (e.g., CJK/Hangul) in prose and link titles so PDF rendering has no missing glyphs.

## Survey Checklist Rules (`checklists/`)

The 7 modality directories are `underwater-auv`, `autonomous-surface-vessel`, `unols-research-cruise`, `coastal-bathylidar`, `land-drone-lidar-imagery`, `land-aircraft-lidar-imagery`, and `satellite-elevation`. Each contains `00-README-and-signoff.md` through `09-resources-and-templates.md`.

`checklists/tools/check_checklists.py` enforces:
- Minimum word counts (`>= 350` for `README.md` / `_shared/`; `>= 600` for modality files `00`–`09`).
- On modality files `01`–`08`:
  - `# ` H1 on line 1 followed immediately by a `> ` blockquote header containing `Project / Cruise / Sortie ID`, `Modality`, `Horizontal CRS / Epoch`, `Vertical Datum`, `Sign Convention`, `Elevation (+z`, and `Depth (+d`.
  - Every checkbox tagged with `**[GATE]**`, `**[REC]**`, or `**[COND]**` (no backtick-escaped `- \`[ ]\``), with `>= 5` `[GATE]` items and `>= 12` tagged items per file.
- Relative links only (no leading `/` and no paths escaping the repo root), valid GitHub-slug or Quarto `#id` anchors, `>= 1` valid `book/` link per shared/modality file, and `>= 1` valid `../_shared/` link across each modality's `00`–`09` files.
- No placeholders (`TODO`, `TBD`, `(verify)`, `lorem ipsum`, `to be written`).
- Warnings on unqualified `±` without a statistic label and bare `ft`/`feet`/`mi²` without SI primary units (except statutory citations such as `14 CFR` / `Part 107`).

## Known Repository Caveats

Be aware of these existing states before assuming your edit broke something:
- **`check_checklists.py` full run currently fails (exit 1):** Commit `87f6523` removed `plans/01-checklists/{PRD,PLAN,TASKS}.md`, but `checklists/tools/check_checklists.py` still checks for those 3 files and `checklists/README.md` still links to them (8 hard failures total). Running `--self-test` and `--dir checklists/<modality>` passes cleanly; note that `.github/workflows/publish-book.yml` runs the full `check_checklists.py --quiet`, so CI will fail until `check_checklists.py` and `checklists/README.md` are updated to drop `plans/01-checklists/`.
- **Stale root/legacy files:** `README.md` still lists a removed `research/` directory (`162b431`); `update_script.py` and `update_script_phase4.py` are obsolete early-stage scripts referencing removed paths—do not run them; `pytest.ini` / `requirements-test.txt` currently collect 0 tests (validation uses the two standalone scripts above).
- **Local `.venv/`:** If a `.venv/` directory exists locally, its interpreter path may be stale from an earlier clone path—prefer system `python3`.

## Git & CI Guidelines

- Match existing commit-message prefixes (`book:`, `checklists:`, `ci:`).
- Do not commit unless explicitly requested, and never commit generated build artifacts (`book/_book/`, `book/_freeze/`, `book/.quarto/`, `*_files/`).
- Before wrapping up book edits, run `python3 book/tools/check_quarto_book.py --strict --quiet` (and `--check-html` after `quarto render book --to html` when changing links, callouts, citations, or figures). Before wrapping up checklist edits, run `check_checklists.py --self-test` and `--dir checklists/<modality> --quiet` (or full `check_checklists.py --quiet` once the `plans/01-checklists/` references are cleaned up).
- CI (`.github/workflows/publish-book.yml`) validates sources and HTML on pull requests to `main`, and builds + deploys both HTML and PDF (`book/_book/The-Digital-Elevation-Models-Handbook.pdf`) to GitHub Pages on pushes to `main`.
