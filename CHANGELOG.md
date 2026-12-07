# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [1.0.1] - 2026-12-07

### Added
- Live demo link (https://indonesia-hotspot-analysis.streamlit.app) and Streamlit badge in the README.
- Notebook Section 6.2: stored outputs for the confidence-filter scenarios on the clean data and the
  island-group shares of fire detections (Insight 24).

### Changed
- Confirmed the title of the Kompas TV reference in the notebook and the README.
- Question 5, criterion B3 and recommendation 4 updated to the clean-data results
  (nominal + high 94.6%, high only 3.0%; B3 now met).

### Removed
- References to private working notes in the notebook.

## [1.0.0] - 2026-12-07

First public release.

### Added
- Analysis notebook (`notebooks/karhutla_hotspot_analysis.ipynb`): assessing, cleaning and exploring NASA FIRMS
  VIIRS NOAA-20 hotspots for Indonesia, 1 June – 6 December 2026, following CRISP-DM.
- Processed tables in `data/processed/` and sourced burned-area figures in `data/reference/`.
- Four-page Streamlit + Altair dashboard (`dashboard/`) in English and Indonesian, built in a
  Model-View-Controller layout.
- Automated tests (`tests/`) for the architecture rules, theme, charts and key numbers.
- GitHub Actions workflow that keeps the Streamlit Community Cloud app awake.

[1.0.1]: https://github.com/DcMurphys/indonesia-hotspot-analysis/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/DcMurphys/indonesia-hotspot-analysis/releases/tag/v1.0.0
