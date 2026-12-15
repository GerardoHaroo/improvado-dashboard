# Cross-Channel Executive Summary — Dashboard Recreation

Recreation of a cross-channel marketing executive dashboard in **Power BI**, built on synthetic daily data (2022–2023; 4 channels, 9 data sources, 13 campaigns, 25 ad sets).

- **Live interactive version (HTML):** https://gerardoharoo.github.io/improvado-dashboard/
- **Video walkthrough:** https://drive.google.com/file/d/16JJfNiKDbb80h1lg7Jl-pJGKAXSzaiX6/view?usp=sharing
- **Power BI file:** [`powerbi/Improvado_Dashboard.pbix`](powerbi/Improvado_Dashboard.pbix) (open with Power BI Desktop)

![Power BI dashboard](powerbi/captura_dashboard.jpg)

## Contents

| Path | What it is |
|---|---|
| `powerbi/Improvado_Dashboard.pbix` | Final Power BI report |
| `powerbi/build_model.py`, `build_report.py` | Generate the semantic model (TMDL) and report visuals (PBIR) programmatically |
| `powerbi/measures.dax` | DAX measures (KPIs, previous-period deltas, conditional colors) |
| `generate_data.py` | Reproducible dummy-data generator (seed 42) |
| `data/marketing_daily.csv` | Generated dataset |
| `DATA_APPROACH.md` | How the data was modeled |
| `index.html` | Interactive HTML version of the same dashboard |
