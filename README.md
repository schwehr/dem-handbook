# The Digital Elevation Models Handbook

A comprehensive open-access **Quarto** textbook and engineering reference covering terrestrial, coastal, marine, cryospheric, and planetary digital elevation models (DEMs), bathymetry, geodesy, sensing physics, processing pipelines, uncertainty quantification, and operational survey planning.

> **Note:** This book was created with Generative AI (GenAI) under the direction of Kurt Schwehr. See the [Preface](book/index.qmd) for authoring, review, and verification details.

## Contents

- **[`book/`](book/index.qmd)** — Complete Quarto book source ([`_quarto.yml`](book/_quarto.yml)) organized into **12 Parts (Chapters 1–62)**, **9 Appendices (A–I)**, a unified [Notation & Symbols](book/front-matter/notation.qmd) front-matter reference, and a verified master bibliography ([`book/references.bib`](book/references.bib)).
- **[`checklists/`](checklists/README.md)** — Field-ready, signable survey planning and execution checklists across **7 collection modalities** (`underwater-auv`, `autonomous-surface-vessel`, `unols-research-cruise`, `coastal-bathylidar`, `land-drone-lidar-imagery`, `land-aircraft-lidar-imagery`, `satellite-elevation`) plus shared budget, error, insurance, safety, and retrospective templates in [`checklists/_shared/`](checklists/_shared/).
- **`research/`** — Supporting background notes and source materials.

## Prerequisites

- **[Quarto](https://quarto.org/)** (`>= 1.5`, tested with Quarto `1.11.9`)
- **Python 3** (`>= 3.11`) with packages from [`requirements.txt`](requirements.txt):

```bash
pip install -r requirements.txt
```

## Building and Validating the Handbook

Render the complete HTML book to `book/_book/`:

```bash
quarto render book --to html
```

Build the complete PDF book to `book/_book/` (requires LuaLaTeX / TeX Live and Chrome/Chromium for Mermaid diagram rendering):

```bash
quarto render book --to pdf
```

Build both HTML and downloadable PDF together:

```bash
quarto render book
```

Preview interactively during editing:

```bash
quarto preview book
```

## GitHub Pages Publishing

Pushing to `main` runs [`.github/workflows/publish-book.yml`](.github/workflows/publish-book.yml), which validates the book and checklists, renders both the HTML website and the downloadable PDF (`The-Digital-Elevation-Models-Handbook.pdf`), and deploys them via GitHub Actions to <https://schwehr.github.io/dem-handbook/>. To enable deployment on a fork or fresh repository, set **Settings -> Pages -> Build and deployment -> Source** to **GitHub Actions**.

Run source, rendered HTML, and checklist validators:

```bash
# 1. Source validation (structure, BibTeX keys, Mermaid blocks, cross-refs, prose checks)
python3 book/tools/check_quarto_book.py --strict --quiet

# 2. Source + rendered HTML validation (checks book/_book/ for unresolved cross-refs/citations)
python3 book/tools/check_quarto_book.py --strict --check-html --quiet

# 3. Survey checklist unit tests and full corpus validation
python3 checklists/tools/check_checklists.py --self-test
python3 checklists/tools/check_checklists.py --quiet
```

## License

Unless otherwise noted, text and figures in this repository are released under the **Creative Commons Attribution 4.0 International (`CC BY 4.0`)** license (see [`LICENSE`](LICENSE)). See [`CITATION.cff`](CITATION.cff) for citation metadata.
