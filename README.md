# One Fire Season, Many Numbers: Indonesia's 2026 Forest and Land Fires (Karhutla) in Satellite Hotspots

How large was Indonesia's 2026 fire season, when and where did it peak, and how much do the answers depend on the
source and the filters you choose? This project answers those questions with **NASA FIRMS hotspot detections from the
VIIRS instrument on the NOAA-20 satellite** for **1 June – 6 December 2026**, plus a small table of sourced burned-area
figures. From **680,502 raw detections** it builds a clean, audited dataset of **648,906 detections** assigned to
Indonesia's 38 provinces in local time, and a four-page **Streamlit + Altair** dashboard that reads it.

The analysis lives in [`notebooks/karhutla_hotspot_analysis.ipynb`](notebooks/karhutla_hotspot_analysis.ipynb).
This README retells the notebook in plain language, section by section, without any code. The processed tables
power the dashboard in [`dashboard/`](dashboard/).

> *Hotspot counts in this project are internal analysis results, not official figures. A hotspot is a satellite
> detection of heat, not a measurement of burned area.*

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://indonesia-hotspot-analysis.streamlit.app)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/github/v/tag/DcMurphys/indonesia-hotspot-analysis?label=version)](https://github.com/DcMurphys/indonesia-hotspot-analysis/tags)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.68-FF4B4B)

**Try the app:** open the live dashboard at **[indonesia-hotspot-analysis.streamlit.app](https://indonesia-hotspot-analysis.streamlit.app)**, or run it on your own computer in a few
commands (see [How to Run](#how-to-run)). Nothing needs to be downloaded or recomputed: the processed tables are
already in `data/processed/`.

## At a glance

| Question | Answer |
|---|---|
| Do the burned-area sources agree? | No. For January–June 2026, SiPongi (Ministry of Forestry) reports **107,465 ha** and Nusantara Atlas **about 103,000 ha**; for January–July, **202,004 ha** against **at least 285,914 ha**. SiPongi's reported year-on-year change moves from **+366%** to **+69%** when the period ends in July instead of June. |
| How many hotspots, after cleaning? | **648,906** detections inside Indonesia; **629,234** after excluding static heat sources (volcanoes, industry). |
| When did hotspots peak? | On **14 October 2026**; the busiest week started on **5 October 2026**. |
| Where? | In September, Kalimantan Tengah ranked first; by November, Papua Selatan. Sulawesi Tenggara jumped from 17th to 4th, which needs a check for industrial heat sources. By island group, Kalimantan holds **50.8%** of fire detections, Papua **17.6%** and Sumatera **13.4%**. |
| How much falls outside Indonesia? | **31,311 of 680,501** de-duplicated detections in the download box (**4.6%**): 18,862 at sea and 12,449 in other countries, led by Malaysia, Papua New Guinea and Timor-Leste. |
| Do border provinces matter? | The seven provinces with a land border hold **35.3%** of fire detections. |
| What changes the numbers most? | The confidence filter: on the clean data (static sources excluded), "high confidence only" keeps **18,938 of 629,234** hotspots (**3.0%**), while the weekly pattern stays the same (Spearman ρ = 0.98 against all classes; notebook Section 6.2, dashboard *Method choices* page). In the raw download, high-confidence detections are 5.0% (33,937 of 680,502). |

### How the notebook is organised

The work follows **CRISP-DM**, a standard step-by-step method for data projects: understand the problem, understand
the data, prepare it, analyse it, evaluate the result, and put it to use.

| # | Section | What it covers |
|---|---|---|
| 1 | [Project Overview](#1-project-overview) | Why the numbers differ and where the data come from |
| 2 | [Business Understanding](#2-business-understanding) | Seven questions, goals, people involved, and how success is measured |
| 3 | [Setup](#3-setup) | The tools, settings and boundary files |
| 4 | [Data Understanding](#4-data-understanding) | Data source, quality checks, exploration and the cleaning decisions |
| 5 | [Data Preparation](#5-data-preparation) | Applying the decisions, validating and exporting the tables |
| 6 | [Analysis](#6-analysis) | Answers to the seven questions |
| 7 | [Evaluation](#7-evaluation) | Were the success criteria met, and what should be revisited? |
| 8 | [Deployment](#8-deployment) | The exported files, the dashboard and how to refresh them |
| 9 | [Conclusion and Recommendations](#9-conclusion-and-recommendations) | What it all means and what to do about it |

The notebook departs from the textbook order of CRISP-DM in a few places, on purpose:

* **There is no model.** The questions are descriptive, so an *Analysis* section replaces modelling, and there is no
  train/test split.
* **A temporary exploration view is built before cleaning (Section 4.4).** It removes the one duplicate and uses
  approximate local dates, so the charts are not distorted by problems already found.
* **The cleaning decisions are generated from measured findings (Section 4.6)** and only then applied (Section 5).
* **The export code sits at the end of Data Preparation (Sections 5.12–5.13)**; Section 8 describes the files as the
  deployment artifacts.

---

## 1. Project Overview

**One fire season can produce very different numbers, depending on the source, the period and the filters chosen.**

* **Burned-area figures differ by source and period.** SiPongi and Nusantara Atlas use different methods and
  publish for different periods; the same season looks larger or smaller depending on which figure is quoted
  (iNews.id, 2026; Kompas.com, 2026; Nusantara Atlas, 2026; Asia News Network, 2026).
* **Satellite hotspots are a different quantity.** The VIIRS 375 m active fire product flags pixels that are hotter
  than their surroundings (Schroeder et al., 2014). One fire can produce many hotspots, and clouds can hide fires.
* **Raw downloads need care.** The download box is a rectangle that also covers Malaysia, Timor-Leste, Papua New
  Guinea and open sea; FIRMS records times in UTC while Indonesia has three time zones (Keputusan Presiden
  No. 41/1987); and volcanoes and industrial plants are detected too.

**About the data.** Detections come from the FIRMS area API, downloaded by `src/karhutla/firms_season.py` in 39 chunks of
at most five days: standard processing (SP) for June–August and near real-time (NRT) data for September–December.
Province boundaries come from the `indonesia-geodata` package (38 provinces), country boundaries from `world-atlas`
(Natural Earth 1:10m).

---

## 2. Business Understanding

### 2.1 Problem Statements

1. **How far apart are SiPongi's and Nusantara Atlas's burned-area figures** for January–June and January–July 2026?
   *At stake:* quoting one number without its source and qualifier.
2. **How does SiPongi's year-on-year change move** when the period ends in July instead of June?
3. **How did daily hotspot counts change, and which week peaked?** *At stake:* a peak dated in UTC lands on the wrong day.
4. **Which provinces are in the top 10, and how did the ranking shift from September to November?**
5. **How much do totals change with the confidence filter** (all / nominal + high / high only)?
6. **How many detections in the download box fall in other countries or at sea?**
7. **How do the seven land-border provinces compare with the others, week by week?**

### 2.2 Goals

Eight goals map to the questions: show the burned-area figures with their qualifiers (G1, G2), produce a local-time
daily and weekly series with its peak (G3), rank all 38 provinces per month (G4), quantify the confidence filter (G5)
and the detections outside Indonesia (G6), compare the border provinces (G7), and deliver light, reconciled tables for
the dashboard (G8).

### 2.3 Situation Assessment

The stakeholder map is a proposal based on the project's purpose:

| Stakeholder | Decision supported | What they use |
|---|---|---|
| Readers of the post and journalists | Which burned-area figure, period and definition to quote | Dashboard page "Many numbers", method notes |
| Fire-monitoring analysts at government agencies or NGOs | Where and when to look closer; whether border provinces need their own view | Pages "When and where" and "Border provinces" |
| The project author (data analyst) | Default filters, refresh and maintenance | The notebook, cleaning metadata, tests |
| Portfolio reviewers | Whether the work is rigorous and reproducible | This README, the notebook, the revision report |

| Risk | How it is handled |
|---|---|
| Hotspots read as burned area | Stated on every page and in the notebook |
| Night passes counted on the wrong day | Convert UTC to the province's local time before grouping |
| Volcanoes and industry inflate counts | Flag static sources; exclude them by default, but let readers include them |
| Detections in other countries or at sea | Polygon filter with a 5 km coastal tolerance; excluded rows kept with a reason |
| NRT data are reprocessed later | Record the product per row and refresh when standard data arrive |

### 2.4 Success Criteria

**Business criteria (B):** burned-area figures shown with source, period, qualifier and link (B1); questions 3, 4
and 7 answered from processed tables, with the dashboard reproducing the notebook's values (B2); every method choice
quantified (B3); no hotspot count presented as official (B4).

**Data criteria (D):**

| ID | Criterion |
|---|---|
| D1 | Every day of the period covered, with no empty download chunks |
| D2 | Raw rows = clean rows + excluded rows, each exclusion with a reason |
| D3 | Every clean row has one of the 38 provinces, a local date in the period and a unique detection key |
| D4 | Every aggregate table sums back to the clean count |
| D5 | Thresholds derived from the data, not guessed |
| D6 | Every file the app reads is well below GitHub's 100 MB limit |

### 2.5 Solution Approach

* **Assess** completeness, uniqueness, validity, consistency, accuracy and relevance (Wang & Strong, 1996).
* **Explore** trends, confidence classes, spatial density, correlations and autocorrelation.
* **Decide and clean** with a decision table built from the measured findings.
* **Analyse** with counts, ranks and shares; no prediction.

---

## 3. Setup

* **Tools:** Python with **pandas** and **NumPy**, **GeoPandas** for the province assignment, **Matplotlib** and
  **seaborn** for charts, **statsmodels** for the autocorrelation plots. The stored outputs come from a run with
  Python 3.13.5, pandas 3.1.1 and NumPy 2.5.4.
* **One place for settings:** the period, bounding box, 5 km coastal tolerance, the seven border provinces and the
  expected FIRMS columns are defined once, in Section 3.2.
* **Boundaries:** the province file is downloaded once and cached in `data/external/`.

---

## 4. Data Understanding

### 4.1 Data Source

| Dataset | One row per | Rows | What it contains |
|---|---|---|---|
| FIRMS cache, 39 chunks (`data/raw/firms/`, not in git) | Satellite detection (about 375 m pixel) | 680,502 | Location, brightness, pixel size, time (UTC), confidence, fire radiative power (FRP), day/night |
| `indonesiaHigh.json` | Province | 38 | Province polygons and region codes |
| `countries-10m.json` | Country | 254 polygons outside Indonesia | Country polygons |
| `reference_figures.csv` | Source × period | 6 | Sourced burned-area figures for questions 1–2 |

### 4.2 Data Description and Quality

* **The schema is complete.** No column is missing; `satellite` and `instrument` are constant; FIRMS's `type` field
  (vegetation fire, volcano, other static source, offshore) exists only in the standard product.
* **The time coverage is complete:** all 189 days requested, no empty chunks, no day without detections.
* **No missing values** in the core columns; the only gap is the absent `type` in NRT rows, which is by design.
* **Duplicates are negligible:** one detection appears twice, with different FRP values.
* **Values are valid**, but 10,059 standard-product detections are not vegetation fires.
* **FRP is extremely skewed** (median 4.08 MW, maximum 1,081.07 MW), and the I4 brightness channel sits at its
  367 K maximum for 5% of detections, a sign of sensor saturation over fires.
* **UTC dates move every night detection** (44.4% of rows) to the previous day.
* **4.6% of detections** in the box are outside Indonesia.
* **94 fixed locations** are detected on at least 30% of days, a sign of static heat sources.

### 4.3 Exploring the Data

* **Trend.** Hotspots rise to a peak on **14 October 2026**, about seven times a typical day; the busiest full week
  starts on 5 October.
* **Confidence classes** follow the same weekly pattern (Spearman correlation at least 0.95 over all 27 full weeks), so the filter changes the
  level, not the shape.
* **FRP** follows the I4 brightness closely (correlation 0.78); correlations with the time of day mostly separate the
  day pass from the night pass.
* **Orbit rhythm.** After removing the seasonal trend, the daily series repeats every 16–17 days, matching NOAA-20's
  16-day repeat cycle (NASA LAADS DAAC, n.d.): a property of how the satellite sees the ground, not of the fires.

### 4.4 From Exploration to Preparation

| What the exploration found | What the preparation does |
|---|---|
| No missing core values | No filling; keep `type` as a nullable `fire_type` |
| One duplicate with different FRP | De-duplicate on the detection key, preferring the standard product and then the higher FRP |
| 4.6% outside Indonesia | Polygon filter with a 5 km coastal tolerance; excluded rows kept with a reason |
| Night passes dated a day early | Convert to WIB / WITA / WIT per province; filter the period on the local date |
| Persistent locations, non-vegetation types | Flag static sources; calibrate the threshold against FIRMS's `type` |
| Skewed FRP, saturated I4 | Add a capped FRP column for averages; flag saturated pixels |
| Constant columns | Drop them from the export |

---

## 5. Data Preparation

Each step logs the rows before and after, and every removed row is kept with its reason.

* **Validity guard:** 0 rows removed; three detections with FRP 0 are kept.
* **De-duplication:** −1 row.
* **Province assignment and region filter:** −31,311 rows (18,862 at sea, 12,449 in other countries). 2,125
  detections fall inside both a province and a foreign polygon, because the boundary files differ; the province wins.
* **Local time:** 45.7% of detections change date; 284 detections fall on 7 December local time and are removed.
  1 June has no night pass, so it is marked as incomplete.
* **Static heat sources:** a location detected on at least **20% of days** matches FIRMS's own labels best (F1 score
  0.80). **19,672 detections (3.0%)** are flagged, not removed.
* **FRP:** a capped column at **58.38 MW** for averages; the mean falls 5.9%, the median does not change.
* **Validation:** all eight checks pass, and raw = clean + excluded holds exactly: **680,502 → 648,906**.

---

## 6. Analysis

| Question | Answer |
|---|---|
| 1. Sources | January–June: 107,465 ha (SiPongi) vs about 103,000 ha (Nusantara Atlas); January–July: 202,004 ha vs at least 285,914 ha |
| 2. Year-on-year | +366% (January–June) vs +69% (January–July), as reported |
| 3. Peak | 14 October 2026; week starting 5 October 2026 |
| 4. Ranking | November top 3: Papua Selatan, Kalimantan Tengah, Kalimantan Timur; Sulawesi Tenggara 17th → 4th, Sumatera Selatan 4th → 9th |
| 5. Confidence | On the clean data (static excluded), nominal + high keeps 94.6% and high only 3.0% of fire detections (raw download: 94.4% and 5.0%); same weekly pattern |
| 6. Outside Indonesia | 31,311 of 680,501 (4.6%): sea 18,862, Malaysia 4,777, Papua New Guinea 3,815, Timor-Leste 3,736 |
| 7. Border provinces | 35.3% of fire detections |

---

## 7. Evaluation

* **Data criteria D1–D6: met.** Coverage is complete, every row reconciles, every aggregate sums back, the static
  threshold is calibrated and the largest table the app reads is 10.969 MB.
* **Business criteria:** B2, B3 and B4 met in the notebook (the clean-data confidence shares are stored in Section 6.2);
  B1 and the app side of B2 are checked by the dashboard tests.
* **To revisit:** a few variables are redefined in later cells (the notebook now runs cleanly top to bottom, and the
  week-edge checks use the 27 full weeks); output labels and
  some exported category values are in Indonesian (the dashboard translates them).

---

## 8. Deployment

### 8.1 Exported Files

| File | Size | Used by the app |
|---|---|---|
| `hotspot_daily_province.csv` | 2.1 MB | Trends, KPIs, filters |
| `hotspot_grid_weekly.csv` | 11.0 MB (121,227 rows) | Map |
| `province_month_rank.csv` | 532 rows | Rank shift |
| `weekly_border_group.csv` | 1,296 rows | Border provinces |
| `region_audit.csv`, `cleaning_metadata.json` | small | Method page |
| `firms_viirs_noaa20_2026_clean.parquet` | 16.1 MB | Optional |
| `firms_viirs_noaa20_2026_clean.csv` | 154.6 MB | Not used; kept out of git |

### 8.2 The Dashboard

| Page | Question it answers |
|---|---|
| **Many numbers** | How far apart are the burned-area figures, and how does the period change the year-on-year headline? (1–2) |
| **When and where** | When did hotspots peak, which provinces lead, and how did the ranking shift? (3–4) |
| **Border provinces** | How do the seven land-border provinces compare with the rest, week by week? (7) |
| **Method choices** | How much do the confidence filter, the region filter and the static-source flag change the numbers? (5–6) |

The app is live at [indonesia-hotspot-analysis.streamlit.app](https://indonesia-hotspot-analysis.streamlit.app) and has an English / Indonesian display switch. Default filters: static heat sources excluded, all confidence
classes.

### 8.3 Refresh

Refresh the FIRMS cache with `src/karhutla/firms_season.py` (needs a free FIRMS MAP_KEY in `.env`), re-run the notebook
top to bottom, then re-run the tests. After each refresh, compare the share outside Indonesia (4.6%), the static share
(3.0%), the persistence threshold (20%) and the FRP cap (58.38 MW).

---

## 9. Conclusion and Recommendations

### 9.1 Conclusion

**In one sentence:** after removing detections outside Indonesia, correcting night detections to local time and
flagging static heat sources, NASA FIRMS shows 629,234 hotspot detections in Indonesia between 1 June and 6 December
2026 (an internal result, not an official figure), peaking on 14 October, with the seven land-border provinces
holding 35.3% of them, while the burned-area sources disagree more as the period extends to July.

### 9.2 Recommendations

1. **Quote burned area with its source, period and qualifier**, and never use hotspot counts as burned area.
   *Who: readers and journalists.*
2. **Check persistent locations before attributing a provincial rise to land fires**, starting with Sulawesi Tenggara.
   *Who: fire-monitoring analysts.*
3. **Use the separate border-province view** for weekly reviews. *Who: fire-monitoring analysts.*
4. **Quote confidence and island-group shares from the stored outputs in Section 6.2** of the notebook, and re-run
   that section after every refresh. *Who: the project author.*
5. **Refresh when standard data replace near real-time data** for September–December. *Who: the project author.*
6. **Reproduce the results** with the steps below and the reconciliation in Section 5.11 of the notebook. *Who:
   portfolio reviewers.*

### 9.3 Limitations

* **Hotspots are not burned area**, and clouds hide fires.
* **One satellite, two passes a day.** Other sensors give different counts.
* **Mixed products:** June–August standard data, September–December near real-time data.
* **The static-source flag is approximate:** it also flags some long-burning peat fires (1,928 in June–August).
* **Province level only**; no district-level analysis yet.

---

## How to Run

### What you need

* **Python 3.11 or newer** (the stored notebook outputs come from Python 3.13.5).
* **Git**, to download the repository.

### 1. Download the project

```bash
git clone https://github.com/DcMurphys/indonesia-hotspot-analysis.git
cd indonesia-hotspot-analysis
```

### 2. Install the dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

`requirements.txt` installs the pinned app runtime (`dashboard/requirements.txt`) and the shared `karhutla` package.
For the tests and the linter, use `pip install -r requirements-dev.txt` instead.

### 3. Start the app

```bash
streamlit run dashboard/app.py
```

The app opens at http://localhost:8501.

### 4. Run the tests (optional)

The tests check the architecture rules, the theme, the charts, every page, and that the app reproduces the
specification's acceptance values from the processed files.

```bash
pytest
```

### 5. Re-run the analysis (optional)

Copy `.env.example` to `.env` and add a free FIRMS MAP_KEY (never commit `.env`). Then open
`notebooks/karhutla_hotspot_analysis.ipynb` and run it top to bottom in an environment with the notebook extras (`pip install -r requirements-dev.txt`: GeoPandas,
Matplotlib, seaborn, statsmodels, requests, python-dotenv). A full run re-exports every file in `data/processed/`.

### Project layout

| Folder | Contents |
|---|---|
| `notebooks/` | The analysis notebook (the source of every number in this README) |
| `data/` | `raw/firms/` (download cache, not in git), `processed/` (dashboard tables), `reference/` (sourced burned-area figures), `external/` (province and country boundaries) |
| `dashboard/` | The Streamlit app in a Model-View-Controller layout: `models/` (data loading and calculations, no Streamlit), `controllers/` (page logic and caching), `views/` (page rendering and chart components), `page_scripts/` (one entry file per page) |
| `src/karhutla/` | Shared package: configuration used by the app and the tests (`config.py`) and the FIRMS downloader used by the notebook (`firms_season.py`) |
| `tests/` | Automated tests |
| `.streamlit/` | App theme |
| `.github/workflows/` | Scheduled job that keeps the Streamlit Community Cloud app awake |

---

## Glossary

| Term | Meaning |
|---|---|
| **Hotspot (detection)** | A satellite pixel that is hotter than its surroundings at the time of a pass. |
| **Burned area** | The land area that burned, mapped from imagery or field reports; a different quantity from hotspots. |
| **VIIRS** | The imaging instrument on the NOAA-20 satellite that produces the 375 m hotspot data. |
| **SP / NRT** | Standard processing (reprocessed, includes a `type` label) / near real-time data. |
| **FRP** | Fire radiative power, the radiant energy a fire releases per second, in megawatts. |
| **Confidence class** | FIRMS's low / nominal / high label for each detection. |
| **Static heat source** | A volcano, gas flare, refinery or smelter that is detected repeatedly at the same place. |
| **WIB / WITA / WIT** | Indonesia's three time zones (UTC+7, UTC+8, UTC+9). |
| **Winsorization** | Capping values above a percentile at that percentile. |
| **CRISP-DM** | A standard step-by-step method for data projects. |

---

## References

Citations follow APA 7th edition.

### News reports

- Asia News Network. (2026, September 4). *Unchecked businesses blamed for raging wildfires in Indonesia*. https://asianews.network/?p=299021
- iNews.id. (2026, July 19). *Karhutla di Indonesia capai 107.465 hektare, Kalbar paling luas terdampak* [Forest and land fires in Indonesia reach 107,465 hectares; West Kalimantan most affected]. RCTI+. https://www.rctiplus.com/news/detail/terkini/5431931/karhutla-di-indonesia-capai-107-465-hektare--kalbar-paling-luas-terdampak
- Kompas.com. (2026, October 3). *Luas karhutla 2026 melonjak, perbaikan tata kelola lahan dan gambut jadi sorotan* [Burned area in 2026 surges; land and peat governance under scrutiny]. https://lestari.kompas.com/read/2026/10/03/093745086/luas-karhutla-2026-melonjak-perbaikan-tata-kelola-lahan-dan-gambut-jadi
- Kompas TV. (2026, August 24). *Karhutla, bukti gagalnya tata kelola hutan* [Forest and land fires: Proof of failed forest governance]. https://www.kompas.tv/kolom/686991/karhutla-bukti-gagalnya-tata-kelola-hutan

### Independent monitoring reports

- Auriga Nusantara. (2026). *Factsheet MapBiomas Fire monthly Jan–Jun 2026* [Fact sheet]. https://auriga.or.id/resource/reference/factsheet-mapbiomas-fire-monthly-jan-jun-2026-en.pdf
- Nusantara Atlas. (2026, July 20). *Monthly burn scars and fire season progress now live on Nusantara Atlas*. https://nusantara-atlas.org/monthly-burn-scars-and-fire-season-progress-now-live-on-nusantara-atlas/

### Official documents and product documentation

- Keputusan Presiden Republik Indonesia Nomor 41 Tahun 1987 tentang Pembagian Wilayah Republik Indonesia menjadi 3 (Tiga) Wilayah Waktu [Presidential Decree No. 41 of 1987 on the division of Indonesia into three time zones]. (1987). https://peraturan.bpk.go.id/Download/54711/KEPPRES%20NO%2041%20TH%201987.pdf
- NASA LAADS DAAC. (n.d.). *Visible Infrared Imaging Radiometer Suite (VIIRS)*. Retrieved December 7, 2026, from https://ladsweb.modaps.eosdis.nasa.gov/missions-and-measurements/viirs/
- NASA MODAPS Services. (n.d.). *VJ114IMGTDL_NRT* [Product description and attribute definitions]. Retrieved December 7, 2026, from https://modaps.modaps.eosdis.nasa.gov/services/about/products/viirs-land-c2-nrt/vj114imgtdl_nrt.html

### Scientific papers

- Schroeder, W., Oliva, P., Giglio, L., & Csiszar, I. A. (2014). The new VIIRS 375 m active fire detection data product: Algorithm description and initial assessment. *Remote Sensing of Environment, 143*, 85–96. https://doi.org/10.1016/j.rse.2013.12.008
- Wang, R. Y., & Strong, D. M. (1996). Beyond accuracy: What data quality means to data consumers. *Journal of Management Information Systems, 12*(4), 5–33. https://doi.org/10.1080/07421222.1996.11518099

### Data and software

- Bostock, M. (2019). *world-atlas* (Version 2.0.2) [Computer software; TopoJSON of Natural Earth 1:10m boundaries]. npm. https://www.npmjs.com/package/world-atlas
- *indonesia-geodata* (Version 0.1.3) [Data set; 38 province boundaries, MIT licence]. (2026). npm. https://www.npmjs.com/package/indonesia-geodata
- NASA LANCE FIRMS. (n.d.). [NOAA-20 VIIRS 375 m active fire locations, near real-time, Version 2] [Data set]. https://doi.org/10.5067/FIRMS/VIIRS/VJ114IMGT_NRT.002
- NASA LP DAAC. (n.d.). [VJ114IMG: NOAA-20 VIIRS 375 m active fire product, standard processing, Version 2] [Data set]. https://doi.org/10.5067/VIIRS/VJ114IMG.002

---

## License

The code in this repository is released under the [MIT License](LICENSE). Data products keep their own terms:
NASA FIRMS data are openly shared under NASA's Earth science data policy (please cite them as listed above), and
the boundary files keep the licences of their packages (`indonesia-geodata`: MIT; `world-atlas`: ISC, from Natural
Earth, public domain). Burned-area figures in `data/reference/` belong to their cited publishers.
