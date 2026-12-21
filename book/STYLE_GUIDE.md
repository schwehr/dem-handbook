# Style Guide and Manifest — *The Digital Elevation Models Handbook* (Quarto Unified Edition)

This document is the binding contract for all authors, reviewers, and automated validators working on *The Digital Elevation Models Handbook* under `book/`. Every chapter and appendix must read as a single, unified, practitioner-grade reference with zero cross-chapter duplication, strict mathematical and physical rigor, and verified standards/citations.

---

## 1. Canonical Fact Sheet (Enforce Across Every Chapter & Appendix)

- **IHO S-44:** **Edition 6.2.0** (October 2024; supersedes Ed. 6.1.0 of 2022 and Ed. 6.0.0 of March 2020). Exclusive ($a = 0.15\text{ m}, b = 0.0075, \text{THU}_{\max} = 1.0\text{ m}$), Special ($a = 0.25\text{ m}, b = 0.0075, \text{THU}_{\max} = 2.0\text{ m}$), Order 1a/1b ($a = 0.50\text{ m}, b = 0.013, \text{THU}_{\max} = 5.0\text{ m} + 0.05d$), Order 2 ($a = 1.00\text{ m}, b = 0.023, \text{THU}_{\max} = 20.0\text{ m} + 0.10d$).
- **IHO S-100 / S-102 / S-158:102 / S-4 / B-12 / B-13:** S-100 Ed. 5.2.0 (Jul 2024); S-102 Ed. 3.0.0 (Dec 2024 operational; Ed. 3.1.0 in development by S-102PT; encodes **positive-down depth $+d \downarrow$**, `EPSG:6498`, fill `1000000.0`, opposite **BAG v2.0.1** $+z \uparrow$; GDAL `-oo DEPTH_OR_ELEVATION=ELEVATION` negates to $+z \uparrow$); S-158:102 Ed. 1.0.0 (Dec 2025); S-4 Ed. 4.10.0 (Mar 2026); C-51 (5th ed., 2014); B-12 Ed. 3.0.0 (2023, Crowdsourced Bathymetry); B-13 Ed. 1.0.0 (Mar 2024, Satellite-Derived Bathymetry).
- **NOAA HSSD & FPM:** Modernized HSSD framework launched 2024, updated annually (v2025.0.00 Jan 2025; 2026 updates covering coverage-deviation documentation, holiday justifications, NBS/BlueTopo & S-100 alignment); FPM (Apr 2014 PDF; 2020+ online living manual).
- **USGS Lidar Base Specification (LBS):** **2025 rev. A** (June 2025; succeeding 2024 rev. A of Jan 2024).
- **ASPRS LAS:** **1.4 R15** (July 2019; R14 March 2019 added classes 19–22).
- **ASPRS Positional Accuracy Standards:** **Edition 2** (2023; v2 June 2024) reports $\text{RMSE}_V$ and $\text{RMSE}_H$ directly with NVA/VVA kept as land-cover strata and checkpoint uncertainty folded in quadrature; note explicitly that $1.96 \times \text{RMSE}_V$ (NVA) and 95th-percentile VVA are **Edition 1 (2014/2015)** / pre-2024 LBS legacy statistics.
- **Seabed 2030 / GEBCO:** **28.7 %** mapped at **GEBCO_2026** (April 2026; 27.3 % at GEBCO_2025; 26.1 % at GEBCO_2024; $\approx 6\%$ in 2017).
- **NGS Modernized NSRS:** **NATRF2022 / PATRF2022 / CATRF2022 / MATRF2022**, **NAPGD2022**, **GEOID2022**, **SPCS2022** — final public beta suite released **September 15, 2026** (`beta.ngs.noaa.gov`), legacy NSRS data submission deadline **January 13, 2027**, projected official FGCS release **2027**.
- **U.S. Survey Foot:** Officially deprecated/retired **December 31, 2022** (NIST/NGS; International Foot = `0.3048 m` exact).
- **Bielski et al. (2024):** *IEEE Transactions on Geoscience and Remote Sensing* 62:4503922.
- **Optical refraction in bathymetric LiDAR (532 nm):** Snell's Law ray bending uses the **phase refractive index** $n_p \approx 1.335\text{–}1.342$; pulse travel-time slowdown uses the **group refractive index** $n_g = n_p - \lambda\frac{\partial n_p}{\partial\lambda} \approx 1.357\text{–}1.365$ (avoiding a $+1.6\%\text{–}1.8\%$ systematic depth bias).
- **InSAR phase sensitivity:** $\Delta\phi = -\frac{2\pi p}{\lambda}\frac{B_\perp}{R\sin\theta_i}\Delta z$ with $p = 1$ for single-pass bistatic (SRTM, TanDEM-X) and $p = 2$ for repeat-pass InSAR.

---

## 2. File Layout, Numbering, and Length

- All files live under `book/`: `index.qmd`, `front-matter/notation.qmd`, `chapters/ch01-...qmd` through `chapters/ch62-...qmd`, `references.qmd`, and `appendices/app-a-...qmd` through `appendices/app-i-...qmd`.
- **Never manually number chapters or sections.** Quarto `number-sections: true` auto-numbers everything.
  - Wrong: `# Chapter 1 — Terrestrial Uses` or `## 1.1 Hydrology`
  - Right: `# Terrestrial Uses {#sec-ch01}` and `## Hydrologic Modeling`
- Every `.qmd` file MUST carry its exact `# Title {#sec-...}` ID on line 1 (or immediately after YAML front matter if present).
- Target length: **3,500–6,000 words** per chapter (tight, numerate, zero fluff, zero cross-chapter duplication). Refer to `@sec-app-d`, `@sec-app-e`, and `@sec-app-f` instead of reproducing full multi-page edition, product, or tool tables.

---

## 3. Mandatory Chapter Template (Strict Heading Order)

1. `# Chapter Title {#sec-chNN}`
2. Short italicized 1–2 sentence lead placing the chapter in the handbook, followed by `**In this chapter.**` (100–160 words describing concrete capabilities the reader gains).
3. Numbered core technical sections (`## Section Title`, `### Subsection Title`).
4. `## Mathematical Foundations` *(include whenever the chapter has governing equations; label key display equations `{#eq-chNN-slug}`)*.
5. `## Validation, Error Budgets, and Uncertainty` *(**MANDATORY in every chapter** — concrete error sources, propagation math, verification procedures, and at least one worked numeric example or uncertainty budget)*.
6. `## Historical Evolution` *(concise $\le 350$ words; preserve `⟨H⟩` tags for items from `schwehr/gis-history`; defer full chronological table to `@sec-app-c`)*.
7. `## Software Ecosystem` *(chapter-specific open-source and commercial tools with one concrete caveat each; point to `@sec-app-f` for the full catalog)*.
8. `## Standards and Guides` *(chapter-specific standards with editions; point to `@sec-app-d` for the master registry)*.
9. `## Common Pitfalls` *(8–12 bullet points: mistake $\to$ mechanism $\to$ detection/mitigation)*.
10. `## Key Takeaways` *(6–10 crisp, actionable bullets)*.

---

## 4. Quarto Formatting, Callouts, Figures, Code, and Units

- **Native Quarto Callouts (2–5 per chapter; NEVER `> [!WARNING]` or GitHub alerts):**
  - `::: {.callout-important title="Uncertainty Budget: ..."}`
  - `::: {.callout-warning title="Definitions That Bite: ..."}`
  - `::: {.callout-caution title="Case File: ..."}`
  - `::: {.callout-note title="Worked Example: ..."}`
  - `::: {.callout-tip title="Rule of Thumb: ..."}` or `title="Try It: ..."`
  - `::: {.callout-note collapse="true" title="Solution"}`
- **Figures & Diagrams (`>= 1` real Mermaid or executable `{python}` figure per chapter; NEVER leave bare placeholder comments):**
  - **`{mermaid}` blocks:** Only `flowchart`, `sequenceDiagram`, `stateDiagram-v2`, `classDiagram`. Always quote node labels containing parentheses, brackets, slashes, or colons (`A["Label (Info)"]`). Never put HTML tags (`<br/>`) inside labels.
  - **Executable `{python}` blocks:** Allowed ONLY for fast, self-contained scripts using Python stdlib + `numpy` + `matplotlib` + `scipy` with deterministic seed `np.random.default_rng(42)`, `#| label: fig-chNN-...`, and `#| fig-cap: "..."`.
  - **Illustrative external CLI/SDK code (GDAL, PDAL, GMT, GEE JS/Python, R, SQL, C++):** MUST be plain fenced code blocks (` ```bash `, ` ```python `, ` ```javascript `), NEVER `{python}`.
- **Citations & Cross-References:**
  - Cite exclusively via BibTeX keys from `references.bib` (`[@citekey]` or `@citekey`). Never invent DOIs, years, or citations.
  - Cross-reference numbered chapters and appendices via Quarto IDs (`@sec-chNN`, `@sec-app-a`–`@sec-app-i`). Never use hardcoded relative `.md`/`.qmd` links between chapters.
  - Because `index.qmd` and `front-matter/notation.qmd` are `.unnumbered`, Quarto cannot resolve `@sec-notation` or `@sec-preface`; always link to them with relative Markdown links (`[Notation Reference](../front-matter/notation.qmd)` from `chapters/` or `appendices/`).
- **Units, Signs, Currency, and Honesty:**
  - SI primary units (`m`, `cm`, `mm`, `km`, `nmi`, `kn`, `″`); imperial in parentheses only when quoting statutory/contractual limits.
  - Always declare **Elevation ($+z \uparrow$)** vs. **Depth ($+d \downarrow$)** and body/local frames (`FRD`/`RFU` vs `NED`/`ENU`).
  - Never quote bare `±X` without stating statistic/confidence (`1σ`, `RMSE`, `95 %`, `NMAD`, etc.).
  - Escape literal currency `$` as `\$` outside code blocks so MathJax does not treat two currency signs as inline math.
  - Zero `(verify)`, `TODO`, `TBD`, or `lorem ipsum` in completed chapters.

---

## 5. Unified Book Manifest

| Stage | ID | File | Title |
|---|---|---|---|
| 0 | `sec-preface` | `index.qmd` | Preface |
| 0 | `sec-notation` | `front-matter/notation.qmd` | Notation, Coordinate Conventions, and Master Symbol Reference |
| 1 | `sec-ch01` | `chapters/ch01-terrestrial-uses.qmd` | Terrestrial Uses of Elevation Data |
| 1 | `sec-ch02` | `chapters/ch02-marine-coastal-uses.qmd` | Marine, Estuarine, and Coastal Uses of Bathymetry |
| 1 | `sec-ch03` | `chapters/ch03-fitness-for-use.qmd` | Fitness for Use: From Operational Decisions to Specifications |
| 1 | `sec-ch04` | `chapters/ch04-names-and-semantics.qmd` | Names, Definitions, and Surface Semantics |
| 1 | `sec-ch05` | `chapters/ch05-error-uncertainty-toolkit.qmd` | Error, Uncertainty, Accuracy, and Statistical Foundations |
| 2 | `sec-ch06` | `chapters/ch06-time-synchronization-relativity.qmd` | Time as a Coordinate: Clocks, Synchronization, and Relativity |
| 2 | `sec-ch07` | `chapters/ch07-earth-shape-gravity-geoid.qmd` | The Shape of the Earth: Ellipsoids, Gravity, and the Geoid |
| 2 | `sec-ch08` | `chapters/ch08-horizontal-datums-projections.qmd` | Horizontal Datums, Terrestrial Reference Frames, and Map Projections |
| 2 | `sec-ch09` | `chapters/ch09-vertical-tidal-datums.qmd` | Vertical Datums, Tides, and Separation Models |
| 2 | `sec-ch10` | `chapters/ch10-dynamic-earth-tectonics-deformation.qmd` | Plate Motion, Earthquakes, and Dynamic Datums |
| 3 | `sec-ch11` | `chapters/ch11-positioning-history-and-gnss.qmd` | History of Positioning and GNSS for Elevation Mapping |
| 3 | `sec-ch12` | `chapters/ch12-imu-ins-trajectory.qmd` | Inertial Navigation, Motion Sensing, and Trajectory Estimation |
| 3 | `sec-ch13` | `chapters/ch13-non-gnss-positioning.qmd` | Positioning Beyond GNSS: Acoustic, Terrain-Aided, Radio, and Barometric |
| 3 | `sec-ch14` | `chapters/ch14-slam-and-odometry.qmd` | Simultaneous Localization and Mapping (SLAM) |
| 4 | `sec-ch15` | `chapters/ch15-platforms-and-opportunistic.qmd` | Collection Platforms and Opportunistic Infrastructure |
| 4 | `sec-ch16` | `chapters/ch16-measurement-physics.qmd` | Unified Measurement Physics: Ranging, Parallax, Phase, and Inversion |
| 4 | `sec-ch17` | `chapters/ch17-topographic-lidar.qmd` | Topographic LiDAR |
| 4 | `sec-ch18` | `chapters/ch18-bathymetric-lidar.qmd` | Bathymetric LiDAR and the Air-Water Interface |
| 4 | `sec-ch19` | `chapters/ch19-sonar-underwater-acoustics.qmd` | Sonar Systems and Underwater Acoustics |
| 5 | `sec-ch20` | `chapters/ch20-photogrammetry-sfm.qmd` | Photogrammetry, Stereo Cameras, and Structure from Motion |
| 5 | `sec-ch21` | `chapters/ch21-radar-sar-insar-altimetry.qmd` | Radar, SAR, InSAR, and Satellite Altimetry |
| 5 | `sec-ch22` | `chapters/ch22-indirect-bathymetry-geophysics.qmd` | Satellite-Derived Bathymetry, Gravity, Magnetics, and Geophysics |
| 5 | `sec-ch23` | `chapters/ch23-backscatter-intensity-coproducts.qmd` | Acoustic Backscatter, LiDAR Intensity, and Substrate Co-Products |
| 5 | `sec-ch24` | `chapters/ch24-fluid-mud-multihorizon.qmd` | Fluid Mud, Nautical Depth, and Multi-Horizon Subsurface Surfaces |
| 6 | `sec-ch25` | `chapters/ch25-calibration-infrastructure.qmd` | Calibration Targets, Reference Networks, and Benchmarks |
| 6 | `sec-ch26` | `chapters/ch26-survey-planning-operations.qmd` | Survey Planning for Calibration, Error Reduction, and Monitoring |
| 6 | `sec-ch27` | `chapters/ch27-moving-transient-objects.qmd` | Moving and Transient Objects: Vehicles, Ships, AIS/ADS-B, and Plumes |
| 6 | `sec-ch28` | `chapters/ch28-cost-engineering.qmd` | Cost Engineering Across Acquisition, Processing, and Use |
| 7 | `sec-ch29` | `chapters/ch29-processing-pipelines-lineage.qmd` | Processing Pipelines, Levels, and Computational Lineage |
| 7 | `sec-ch30` | `chapters/ch30-point-cloud-cleaning-classification.qmd` | Point-Cloud Cleaning, Filtering, and Classification |
| 7 | `sec-ch31` | `chapters/ch31-interpolation-gridding-registration.qmd` | Interpolation, Gridding, and Grid Registration |
| 7 | `sec-ch32` | `chapters/ch32-dsm-to-dtm-thin-structures.qmd` | Bare-Earth Extraction, Bridges, Pipes, Wires, and Thin Structures |
| 7 | `sec-ch33` | `chapters/ch33-water-shorelines-hydro.qmd` | Water Surfaces, Shorelines, and Hydro-Conditioning |
| 7 | `sec-ch34` | `chapters/ch34-voids-shadows-overhangs.qmd` | Data Gaps, Shadows, Occlusions, and Overhanging Geometry |
| 8 | `sec-ch35` | `chapters/ch35-seasonal-variability-timescales.qmd` | Time Scales of Surface Change and Seasonal Variability |
| 8 | `sec-ch36` | `chapters/ch36-erosion-geomorphic-change-detection.qmd` | Erosion, Geomorphic Change, Co-Registration, and Change Detection |
| 8 | `sec-ch37` | `chapters/ch37-object-detection-ml-vs-traditional.qmd` | Object Detection, Semantics, and Traditional vs. Machine-Learning Methods |
| 8 | `sec-ch38` | `chapters/ch38-resolution-sampling-superresolution.qmd` | Resolution, Sampling, Precision, and Super-Resolution |
| 8 | `sec-ch39` | `chapters/ch39-geostatistical-uncertainty-propagation.qmd` | Geostatistical Error Simulation and Downstream Uncertainty Propagation |
| 9 | `sec-ch40` | `chapters/ch40-data-models-multiresolution.qmd` | Data Models: Point Clouds, Grids, TINs, Voxels, Splats, and Overviews |
| 9 | `sec-ch41` | `chapters/ch41-vectors-dggs-location-codes.qmd` | Vector Topology, Discrete Global Grids (S2, H3), and Location Codes |
| 9 | `sec-ch42` | `chapters/ch42-file-formats-compression.qmd` | File Formats, Compression, Tile Schemes, and Format-Induced Errors |
| 9 | `sec-ch43` | `chapters/ch43-compositing-blending.qmd` | Compositing, Blending, Overrides, and Seamless Mosaics |
| 9 | `sec-ch44` | `chapters/ch44-metadata-archiving-stac.qmd` | Metadata, Long-Term Archiving, and Discovery with STAC |
| 9 | `sec-ch45` | `chapters/ch45-cloud-pipelines-gee-testing.qmd` | Cloud-Native Pipelines, Google Earth Engine, and Automated Testing |
| 10 | `sec-ch46` | `chapters/ch46-ground-truth-accuracy-assessment.qmd` | Ground Truth and Accuracy Assessment in Practice |
| 10 | `sec-ch47` | `chapters/ch47-forensic-evaluation.qmd` | Forensic Evaluation of Third-Party Elevation Datasets |
| 10 | `sec-ch48` | `chapters/ch48-public-products.qmd` | Public DEM and Bathymetry Products: Evaluation and Trade-Offs |
| 10 | `sec-ch49` | `chapters/ch49-case-files.qmd` | Case Files: Failures, Surprises, and Lessons |
| 10 | `sec-ch50` | `chapters/ch50-visualization-rendering-accessibility.qmd` | Visualization, Rendering, Tactile Models, AR, and Accessibility |
| 10 | `sec-ch51` | `chapters/ch51-cartography-maps-charts.qmd` | Cartographic Production: Topographic Maps and Nautical Charts |
| 11 | `sec-ch52` | `chapters/ch52-hydrology-hazards.qmd` | Hydrologic, Hydraulic, and Natural Hazard Constraints |
| 11 | `sec-ch53` | `chapters/ch53-navigation-charting-robotics.qmd` | Navigation, Charting, Aviation, and Autonomous Robotics |
| 11 | `sec-ch54` | `chapters/ch54-buildings-cities-innerspace.qmd` | Buildings, Cities, Transportation Crossings, and Innerspace |
| 11 | `sec-ch55` | `chapters/ch55-living-engineered-surfaces.qmd` | Living Surfaces and Engineered Earthworks: Forestry, Agriculture, Mining, and Landfills |
| 11 | `sec-ch56` | `chapters/ch56-coastal-marine-inland-water.qmd` | Coastal, Marine, Lakes, and Rivers |
| 11 | `sec-ch57` | `chapters/ch57-cryosphere-subglacial-bed.qmd` | Cryospheric and Subglacial Bed Topography |
| 11 | `sec-ch58` | `chapters/ch58-planetary-dems.qmd` | Planetary and Extraterrestrial Elevation Models |
| 12 | `sec-ch59` | `chapters/ch59-legal-security-privacy-ethics.qmd` | Legal, Sovereignty, Privacy, National Security, and Ethics |
| 12 | `sec-ch60` | `chapters/ch60-standards-specifications.qmd` | Survey and Product Specifications: A Guided Crosswalk |
| 12 | `sec-ch61` | `chapters/ch61-software-landscape.qmd` | Software Landscape by Operational Task |
| 12 | `sec-ch62` | `chapters/ch62-history-and-open-problems.qmd` | Historical Synthesis and Open Problems for the Next Decade |
| 0 | `sec-references` | `references.qmd` | References |
| 13 | `sec-app-a` | `appendices/app-a-glossary.qmd` | Glossary of Terms and Acronyms |
| 13 | `sec-app-b` | `appendices/app-b-math-reference.qmd` | Master Mathematical Reference |
| 13 | `sec-app-c` | `appendices/app-c-timeline.qmd` | Chronological History of Elevation Mapping |
| 13 | `sec-app-d` | `appendices/app-d-standards.qmd` | Standards and Specifications Registry |
| 13 | `sec-app-e` | `appendices/app-e-public-products.qmd` | Public Elevation and Bathymetry Product Tables |
| 13 | `sec-app-f` | `appendices/app-f-software.qmd` | Software Ecosystem Index |
| 13 | `sec-app-g` | `appendices/app-g-checklists.qmd` | Operational Checklists and Field Binder Crosswalk |
| 13 | `sec-app-h` | `appendices/app-h-datasets-exercises.qmd` | Benchmark Datasets, Synthetic Terrain Lab, Exercises, and Certification Pathways |
| 13 | `sec-app-i` | `appendices/app-i-open-courseware.qmd` | Open Courseware and Structured Learning Paths |
