---
title: Lithuania housing prices dashboard
year: 2026
role: Pipeline & dashboard
tags: [Python, DuckDB, Pydantic, SQL, Cloudflare]
link: https://lt-property-prices.property-prices.workers.dev
---

Price per m² of flats and houses by region, plus monthly sales counts, built from Registrų centras open data and hosted as a static site on Cloudflare's free tier.

```
download.py  ->  raw Excel and CSV files
clean.py     ->  tidy CSVs, rows validated with Pydantic
build.py     ->  DuckDB warehouse (staging -> dims/facts -> marts) + dashboard JSON
```
