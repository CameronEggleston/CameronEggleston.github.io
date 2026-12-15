# projects/taxi page

- Regenerate data: `python projects/taxi/export_data.py /path/to/Taxi_project` after that repo's `prepare_data.py`, `backtest.py --with-interval`, `train.py`. Needs geopandas, pandas, numpy.
- Reads Taxi_project `data/processed/predictions.parquet`, `data/taxi_zone_lookup.csv`, `data/taxi_zones.geojson`.
- Output encoding: per-day JSON with every zone-hour (forecast, 80% range, actual, 4-week-average baseline) stored in tenths of a pickup (actual in whole pickups); zones as projected, simplified SVG paths (viewBox width 1000). Page JS must decode with the same scaling.
- Error metric: WAPE.
