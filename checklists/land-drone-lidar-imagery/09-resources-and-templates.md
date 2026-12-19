# On-Land Drone (UAS) LiDAR + Imagery — Resources, Critiques & Field Templates

> **Modality ID:** `land-drone-lidar-imagery` | **Handbook Portal:** [00-README-and-signoff.md](00-README-and-signoff.md)  
> **Shared Operational Templates:** [Project Header](../_shared/template-project-header.md) | [Error Budget](../_shared/template-error-budget.md) | [Cost Ledger](../_shared/template-cost-ledger.md) | [Insurance COI](../_shared/template-insurance-coi.md) | [Accident Card](../_shared/template-accident-card.md) | [AAR Retrospective](../_shared/template-aar-retrospective.md) | [White-Ribbon Sync](../_shared/multimodal-white-ribbon.md)

---

## 1. Authoritative Standards & Software Critique

Every standard and software tool used in UAS topographic mapping carries strengths and real-world failure traps. Treat this critique matrix as an operational audit guide ([Appendix D](../../book/appendices/app-d-standards.qmd), [Ch. 60](../../book/chapters/ch60-standards-specifications.qmd); [Ch. 20](../../book/chapters/ch20-photogrammetry-sfm.qmd), [Ch. 17](../../book/chapters/ch17-topographic-lidar.qmd), [Ch. 42](../../book/chapters/ch42-file-formats-compression.qmd)).

| Resource / Tool | Operational Role | Key Strengths | Known Weaknesses, Blind Spots & Traps |
| :--- | :--- | :--- | :--- |
| **ASPRS Positional Accuracy Standards Ed. 2 (v2, 2024) + Addendum V & Addendum II** | Governing UAS accuracy & control-survey standard | Eliminates legacy `1.96×` NVA multiplier & VVA pass/fail gates; folds checkpoint uncertainty ($\sigma_{\text{cp}}$) in quadrature; adds UAS Addendum V and control/checkpoint surveying Addendum II | Minimum `n = 30` checkpoints still leaves wide `[0.80, 1.34]×` `95 %` $\chi^2$ RMSE confidence bounds; omits explicit spatial correlation length ($L_{\text{corr}}$) adjustment unless added via [Ch. 46](../../book/chapters/ch46-ground-truth-accuracy-assessment.qmd) |
| **USGS LiDAR Base Specification (2025 rev. A)** | Federal LAS 1.4 & QL0–QL3 benchmark | Rigorous class taxonomy (`Class 7/17/18/20/21`), quantitative smooth-surface **intra-swath `<= 6 cm`** and **inter-swath `<= 8 cm` `RMSDz`**, hydro-flattening (`>= 0.81 ha` / `2 acres`) | Tailored to high-altitude crewed aircraft; under-specifies UAS MEMS yaw drift during hovering, figure-8 alignment, and solid-state `905 nm` shrub merging ([Ch. 17](../../book/chapters/ch17-topographic-lidar.qmd)) |
| **FAA `14 CFR Part 107` / LAANC / B4UFLY / `49 U.S.C. § 44807`** | U.S. airspace, Remote ID & heavy-lift governance | LAANC automates sub-minute controlled-airspace grid approvals; clear Part 89 Remote ID and `§ 107.9` clocks | `122 m` (`400 ft`) AGL limit clashes with `30 m` SRTM terrain-following DSM biases and synoptic barometric drift (`-8.32 m/hPa`); `>= 25 kg` (`55 lb`) `§ 44807` exemptions carry long lead times; B4UFLY omits landowner ROE and NPS/USFS land bans |
| **EASA `(EU) 2019/947` & SORA** | European Open (`120 m`) & Specific risk framework | Unified quantitative ground/air risk (`SAIL I–VI`) methodology portable across EASA member states | Heavy paperwork burden for BVLOS/urban Specific ops; national GEO-zones and `GDPR` privacy interpretations vary across borders |
| **`OpenDroneMap` (`ODM` / `WebODM`)** | Open-source PPK SfM & COG/DSM/DTM engine | Zero per-seat license fee, scriptable Docker CLI, `--rolling-shutter` compensation, direct COG export | `--dem-resolution` expects `cm/pixel` (trap for meter inputs); default auto-cal without `10–20°` obliques suffers radial doming; passing `--use-fixed-camera-params` turns self-cal off |
| **`COLMAP` / `GLOMAP` + `MicMac`** | Research-grade SfM & geometric photogrammetry | Transparent camera-parameter locking (`--refine_focal_length 0`), deterministic calibration workflows, `GLOMAP` global BA scaling | Minimal built-in vertical geoid/datum handling or hydro-flattening; requires external CRS wrapper scripts ([Ch. 20](../../book/chapters/ch20-photogrammetry-sfm.qmd)) |
| **`PDAL` + `lidR` + `xdem`** | Scriptable point-cloud & DEM forensics stack | Reproducible JSON pipelines (`ELM`/`SOR`/`SMRF`), native `COPC 1.0`, `xdem` Nuth & Kääb 3D co-registration & variogram tools | Steep CLI curve; automated `SMRF`/`CSF` thresholds misclassify walls, bridges (`Class 17`), and cliffs without tuned slope/window passes |
| **`RTKLIB` (`2.4.3` / `demo5`)** | Open-source multi-GNSS PPK solver & QA | Exposes cycle slips, `Q = 1..5` fix percentages, and F/B separation openly in `.pos` (check col `$10 = sdu`) | Does not perform tightly-coupled MEMS IMU RTS smoothing (`SBET`), requiring manual `igs20.atx` ANTEX setup and careful antenna HI entry |
| **`Agisoft Metashape Pro` & `Pix4Dmatic`** | Commercial GUI SfM + rolling-shutter suites | Fast GPU dense matching, intuitive marker/GCP marking, solid rolling-shutter & oblique optimization when properly constrained | Single-click self-calibration defaults tempt operators into nadir-only radial doming (`0.5–1.0 m` bow) and accidentally leaving checkpoints checked as control ([Ch. 20](../../book/chapters/ch20-photogrammetry-sfm.qmd), [Ch. 46](../../book/chapters/ch46-ground-truth-accuracy-assessment.qmd)) |
| **`CloudCompare`** | Interactive 3D point-cloud inspection & M3C2 | Rapid cross-sections across overlapping LiDAR swaths, strip-step checks, M3C2 surface diffing | GUI state is non-reproducible; must accept 64-bit Global Shift on UTM imports or `float32` truncation corrupts cm precision ([Ch. 42](../../book/chapters/ch42-file-formats-compression.qmd)) |

---

## 2. External Regulatory & Non-Handbook Source Register

All regulatory clocks, hazmat limits, workplace reporting thresholds, and insurance clauses used across `01`–`08` trace to the authoritative external issuers below (the Handbook in `book/` does not prescribe local aviation/hazmat clocks).

| Issuer | Standard / Statute / Rule | Edition / Effective As-Of | Scope & Operational Threshold |
| :--- | :--- | :--- | :--- |
| **FAA (U.S. DOT)** | `14 CFR Part 107` (`§§ 107.9, 107.29, 107.31, 107.35, 107.39, 107.51`) & `Part 89` | Current as of `2026` | `< 25 kg` (`< 55 lb`), `122 m` (`400 ft AGL`), `>= 152 m (500 ft)` below / `>= 610 m (2,000 ft)` horiz clouds, `4.8 km (3 SM)` vis, Remote ID, `10`-day accident report (`AIS >= 3`, `LOC`, or `> $500` lesser repair/FMV) |
| **U.S. Congress / FAA** | `49 U.S.C. § 44807` & `14 CFR Part 47`; `FAA AC 70-1B` / `Form 7140-1` | Current as of `2026`; `AC 70-1B (2022)` | Heavy-lift UAS `>= 25 kg` (`55 lb`) exemptions + COA + registration; outdoor Class 3B/4 laser airspace evaluation |
| **FAA PackSafe / DOT PHMSA** | `FAA PackSafe` Li-ion rules; `49 CFR Parts 171–180` | Current as of `2026` | Passenger carry-on spare packs (`<= 100 Wh` OK; `100–160 Wh` max `2` packs, carry-on only); U.S. ground Class 9 rules for `> 300 Wh` heavy-lift packs |
| **NTSB** | `49 CFR Part 830` (`§§ 830.2, 830.5(a)(6), 830.10, 830.15`) | Amended `Aug 15, 2022` final rule | Immediate ROC call (`+1-844-373-9922`) on death, serious injury, substantial damage to airworthiness-certificated UAS, or `> $25,000` non-aircraft damage (lesser repair/FMV); `10`-day written Form `6120.1/2`; wreckage preservation |
| **EASA / EU** | `Reg. (EU) 2019/947` (`SORA`) & `Reg. (EU) 376/2014`; `GDPR (EU) 2016/679` | Current as of `2026` | Open (`120 m` cap) & Specific SORA (`SAIL I–VI`); `<= 72 hr` NAA occurrence report; `GDPR Art. 4(1)` PII scrubbing & `Art. 33` `72 hr` breach notice |
| **IATA** | Dangerous Goods Regulations (`DGR`), `PI 965 / 966 / 967`, `UN 3480/3481/3090/3091`, `UN 38.3` | **67th Ed. (eff. Jan 1, 2026)** | `UN 3480 PI 965` (`CAO <= 30 %` SoC); `UN 3481 PI 966` (`<= 30 %` SoC mandatory Jan 2026+); `PI 967` (`<= 30 %` rec.); printed `UN 38.3` & `SDS` |
| **OSHA (U.S. DOL)** | `29 CFR § 1904.39` | Current as of `2026` | Workplace fatality `<= 8 hr`; in-patient hospitalization, amputation, or **loss of an eye** `<= 24 hr` |
| **US NPS / USFS / FHWA** | `36 CFR § 1.5` (NPS), `36 CFR § 261.18` (USFS Wilderness); `ANSI Z136.1/Z136.6`; `ANSI/ISEA 107` / `MUTCD` | Current as of `2026` | Restricted park/wilderness UAS bans without SUP; Class 3B/4 NOHD/MPE eye safety; roadside GCP crew high-vis PPE & lane cones |
| **State Law / 4th Cir. / ISO** | *360 Virtual Drone v. Ritter* (`102 F.4th 263`, cert denied `Apr 2026`); `TX Ch. 423`, `FL § 934.50`; `ISO CG 00 01` Exclusion `(g)` | Verified `2024–2026` | PLS licensure enforcement on measurable aerial mapping; state drone privacy statutes; CGL aircraft/UAS exclusion requiring Aviation Hull/Liability/Floater/E&O |

---

## 3. Handbook Reference Cross-Walk (`book/`)

| Checklist Topic | Primary Handbook Chapter | Analytical / Practical Focus |
| :--- | :--- | :--- |
| Horizontal datums, WGS 84 (`G2296`), GNSS, OPUS, `Kp` | [Ch. 8 Datums](../../book/chapters/ch08-horizontal-datums-projections.qmd), [Ch. 11 GNSS](../../book/chapters/ch11-positioning-history-and-gnss.qmd) | [Ch. 9 Geoids](../../book/chapters/ch09-vertical-tidal-datums.qmd), [Ch. 11 GNSS Errors](../../book/chapters/ch11-positioning-history-and-gnss.qmd) |
| MEMS IMU drift, figure-8, latency, `FRD/NED` vs `ENU` | [Ch. 12 IMU/INS](../../book/chapters/ch12-imu-ins-trajectory.qmd) | [Notation & Symbols §1](../../book/front-matter/notation.qmd), [Ch. 12 INS](../../book/chapters/ch12-imu-ins-trajectory.qmd) |
| UAS airframes, wind tilt, isolators, hover power | [Ch. 15 Platforms](../../book/chapters/ch15-platforms-and-opportunistic.qmd) | [Ch. 15 UAS Platforms & Error Budget](../../book/chapters/ch15-platforms-and-opportunistic.qmd) |
| UAS LiDAR returns, canopy penetration, marsh pitfalls | [Ch. 17 Topographic LiDAR](../../book/chapters/ch17-topographic-lidar.qmd) | [Ch. 17 Range Physics](../../book/chapters/ch17-topographic-lidar.qmd), [Ch. 17 LiDAR Error](../../book/chapters/ch17-topographic-lidar.qmd), [Ch. 17 Canopy & Marsh](../../book/chapters/ch17-topographic-lidar.qmd) |
| SfM doming, rolling shutter, NDWI water-glint | [Ch. 20 Photogrammetry/SfM](../../book/chapters/ch20-photogrammetry-sfm.qmd) | [Ch. 20 SfM Doming & Mitigation](../../book/chapters/ch20-photogrammetry-sfm.qmd) |
| Benchmarks, targets (`5–10 GSD`), 4-question wall | [Ch. 25 Calibration](../../book/chapters/ch25-calibration-infrastructure.qmd), [Ch. 46 Ground Truth](../../book/chapters/ch46-ground-truth-accuracy-assessment.qmd) | [Ch. 25 GCP vs. CP](../../book/chapters/ch25-calibration-infrastructure.qmd) |
| Survey overlap, sun angle, transient masks, cost | [Ch. 26 Planning](../../book/chapters/ch26-survey-planning-operations.qmd), [Ch. 27 Transients](../../book/chapters/ch27-moving-transient-objects.qmd), [Ch. 28 Cost](../../book/chapters/ch28-cost-engineering.qmd) | [Ch. 26 Survey Design](../../book/chapters/ch26-survey-planning-operations.qmd), [Ch. 28 Cost](../../book/chapters/ch28-cost-engineering.qmd) |
| Noise flagging, DTM bridges, water, formats & archiving | [Ch. 30 Classification](../../book/chapters/ch30-point-cloud-cleaning-classification.qmd), [Ch. 32 DTM](../../book/chapters/ch32-dsm-to-dtm-thin-structures.qmd), [Ch. 33 Water](../../book/chapters/ch33-water-shorelines-hydro.qmd), [Ch. 42 Formats](../../book/chapters/ch42-file-formats-compression.qmd), [Ch. 44 Archiving & Provenance](../../book/chapters/ch44-metadata-archiving-stac.qmd) | [Ch. 42 Formats](../../book/chapters/ch42-file-formats-compression.qmd), [Ch. 6 Time Sync](../../book/chapters/ch06-time-synchronization-relativity.qmd) |
| ASPRS Ed. 2 stats, Nuth–Kääb, forensics, variograms | [Ch. 46 Accuracy](../../book/chapters/ch46-ground-truth-accuracy-assessment.qmd), [Ch. 47 Evaluating Data](../../book/chapters/ch47-forensic-evaluation.qmd), [Ch. 49 Case Files](../../book/chapters/ch49-case-files.qmd) | [Ch. 46 TPU](../../book/chapters/ch46-ground-truth-accuracy-assessment.qmd), [Ch. 47 FFT Forensics](../../book/chapters/ch47-forensic-evaluation.qmd), [Ch. 5 Nuth–Kääb & NMAD](../../book/chapters/ch05-error-uncertainty-toolkit.qmd), [Ch. 39 Variograms](../../book/chapters/ch39-geostatistical-uncertainty-propagation.qmd) |
| Legal (*Ritter*), CARE-OCAP®, privacy, export/cyber | [Ch. 59 Legal](../../book/chapters/ch59-legal-security-privacy-ethics.qmd), [Ch. 59 Security/Privacy](../../book/chapters/ch59-legal-security-privacy-ethics.qmd) | [Ch. 59 Legal](../../book/chapters/ch59-legal-security-privacy-ethics.qmd), [Ch. 59 Privacy](../../book/chapters/ch59-legal-security-privacy-ethics.qmd), [Ch. 59 Export & Security](../../book/chapters/ch59-legal-security-privacy-ethics.qmd) |

---

## 4. Copy-Ready Field Templates (Printable / Offline Bundle)

### Template A — LiPo Battery Cycle, SoC & `UN 3480/3481` Shipping Log

```markdown
# UAS LiPo Battery Cycle & Hazmat Transport Ledger (IATA DGR 67th Ed. Jan 2026)
Airframe / Battery Series: ______________________  Nominal Cell Count / Wh: ____ S / _____ Wh
UN Classification: [ ] UN 3480 PI 965 (Cargo-Only <=30% SoC)  [ ] UN 3481 PI 966 (<=30% SoC Jan 2026+)  [ ] UN 3481 PI 967
UN 38.3 Test Summary & SDS on File: [ ] Yes  Quarantine Rule: Discard if >0.05 V cell delta, puffing, or >150-200 cycles

| Pack ID | Date (UTC) | Pre-Flight V/cell | Sortie ID | Min Land V/cell | Max Temp (deg C) | Internal Res (mOhm) | Storage/Ship State (~3.8V / <=30% SoC) | Initials |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| BAT-01A | YYYY-MM-DD | 4.20 V | S-01 | 3.71 V | 42 C | 3.2 mOhm | [ ] 3.82 V storage  [ ] <=30% air | _____ |
| BAT-01B | YYYY-MM-DD | 4.20 V | S-01 | 3.70 V | 41 C | 3.4 mOhm | [ ] 3.82 V storage  [ ] <=30% air | _____ |
```

### Template B — Part 107 / `§ 44807` / SORA Pre-Flight Safety & Density-Altitude Card

```markdown
# Pre-Flight Safety, Airspace & Density-Altitude Check Card
Sortie ID: ____________ Date/UTC: ____________ Tail/Reg #: ____________ Remote PIC: ____________ VO(s): ____________
1. Airspace & Clearances: [ ] LAANC/DroneZone/COA Active  [ ] B4UFLY/NOTAM/TFR Clear  [ ] Remote ID RF Verified  [ ] ROE Signed
2. Statutory Ops Mode: [ ] Part 107 (<25 kg, 122 m / 400 ft) [ ] Sec 44807 (>=25 kg) [ ] EASA SORA (120 m) [ ] Waivers: _______
3. Terrain-Following & Ceiling Check (<=120 m Plan Clears Both FAA 122 m & EASA 120 m):
   - Baro QNH / Temp: ______ hPa / _____ deg C -> Density Alt: ______ m | Max Plan AGL: _____ m (local DTM verified)
   - RTH Alt Set: _____ m (>=20 m above tallest tree/tower AND <=120 m AGL) | Wind / Gust (anemometer): ____ / ____ m/s (<8-10 m/s)
   - Sun Elev: ____ deg (>30 deg) | GNSS SVs / PDOP: ____ / ____ (<=3.0) | Kp Index: ___ (<5) | Wildlife Buffer Clear: [ ] Yes
4. Payload & Hardware: [ ] Isolators Intact (no GNSS on soft mount)  [ ] Lever Arms / Hot-Shoe Checked  [ ] Figure-8 Planned
5. Field Crew Briefed: LZ Exclusion >=20 m [ ] | Lost-Link Action Briefed [ ] | Laminated 06 Card & Water/AVD Staged [ ]
PIC Sign-Off: ____________________  VO Sign-Off: ____________________  Verifier: ____________________
```

### Template C — Strictly Split Control (`base_and_gcps.csv`) vs. Withheld Checkpoints (`cps_withheld.csv`)

Maintain these as **two separate files on disk** — NEVER feed `cps_withheld.csv` into SfM optimization, LiDAR strip adjustment, or vertical shift calibration (`03` Gate). Note `07` reads `cps_withheld.csv` named headers directly.

```csv
# File 1: base_and_gcps.csv (Base Stations + Optimization Control Only)
Point_ID,Role,Stratum,Method,Target_Type_Size_cm,Vertical_HI_m,Slant_HI_m,Easting_m,Northing_m,Ortho_Elev_m,Geoid_Model,Sigma_V_m,Photo_Start_ID,Photo_End_ID,Observer_Verifier
BASE-01,BASE,Open,OPUS_4h_Static,Tripod_Fixed,1.800,1.834,542110.214,4812090.551,142.318,GEOID18,0.008,IMG_001,IMG_002,JS/KL
GCP-01,GCP,Bare_Edge,RTN_180s_Dual,Checker_30cm_Matte,2.000,N/A,541850.112,4812405.882,168.412,GEOID18,0.018,IMG_003,IMG_004,JS/KL
GCP-02,GCP,Bare_Ridge,RTN_180s_Dual,Checker_30cm_Matte,2.000,N/A,542810.440,4812690.120,214.905,GEOID18,0.018,IMG_005,IMG_006,JS/KL
```

```csv
# File 2: cps_withheld.csv (Strictly Withheld Validation Checkpoints — Schema Matched to 07 QC Script)
Point_ID,Stratum,Method,Target_Type_Size_cm,Easting_m,Northing_m,Ortho_Elev_m,Geoid_Model,Sigma_V_m,Photo_Start_ID,Photo_End_ID,Observer_Verifier
CP-01,NVA_Asphalt,RTN_180s_IndepBase,50pct_Diff_LiDAR_120cm,542390.440,4811920.110,139.004,GEOID18,0.021,IMG_007,IMG_008,MR/KL
CP-31,VVA_Forest,Closed_Total_Station,Bare_Ground_Prism,542612.885,4812288.419,155.782,GEOID18,0.008,IMG_067,IMG_068,MR/KL
```
