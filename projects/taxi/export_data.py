"""Export the taxi forecasts for the interactive page (projects/taxi/index.html).

Run it after the Taxi_project pipeline (prepare_data.py, backtest.py --with-interval, train.py):

    python projects/taxi/export_data.py /path/to/Taxi_project

Writes, next to this script:
    data/meta.json        zones, days and each day's citywide totals and scores
    data/zones.json       zone outlines as SVG paths (projected, simplified)
    data/days/YYYY-MM-DD.json
                          every zone-hour of one day: forecast, 80% range, actual and the
                          4-week-average baseline, in tenths of a pickup (actual: whole pickups)
"""
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent / "data"
VIEW_W = 1000            # SVG viewBox width; the height follows from the map's shape
SIMPLIFY_DEG = 0.0003    # about 30 m, well under a pixel at the page's map size


def wape(actual, pred):
    return float(np.abs(actual - pred).sum() / max(actual.sum(), 1))


def main(project):
    project = Path(project)
    preds = pd.read_parquet(project / "data/processed/predictions.parquet")
    lookup = pd.read_csv(project / "data/taxi_zone_lookup.csv")
    shapes = gpd.read_file(project / "data/taxi_zones.geojson")

    zone_ids = sorted(int(z) for z in preds["zone"].unique())
    lookup = lookup.set_index("LocationID")
    zones = [{"id": z, "name": str(lookup.at[z, "Zone"]) if pd.notna(lookup.at[z, "Zone"]) else f"Zone {z}",
              "borough": str(lookup.at[z, "Borough"])} for z in zone_ids]

    # ---- shapes: equirectangular around NYC's latitude, scaled to the viewBox, y down
    shapes = shapes[shapes["LocationID"].astype(int).isin(zone_ids)].copy()
    shapes["geometry"] = shapes.geometry.simplify(SIMPLIFY_DEG, preserve_topology=True)
    minx, miny, maxx, maxy = shapes.total_bounds
    k = np.cos(np.radians((miny + maxy) / 2))
    scale = VIEW_W / ((maxx - minx) * k)
    height = (maxy - miny) * scale

    def ring(coords):
        pts = [(round((x - minx) * k * scale, 1), round((maxy - y) * scale, 1)) for x, y in coords]
        out, last = [], None
        for p in pts:
            if p != last:
                out.append(p)
                last = p
        out = out[:-1] if len(out) > 1 and out[0] == out[-1] else out
        if len(out) < 3:
            return ""   # a sliver that rounds away to nothing at this scale
        return "M" + "L".join(f"{x:g},{y:g}" for x, y in out) + "Z"

    paths = {}
    for _, row in shapes.iterrows():
        polys = row.geometry.geoms if row.geometry.geom_type == "MultiPolygon" else [row.geometry]
        paths[int(row["LocationID"])] = "".join(
            ring(p.exterior.coords) + "".join(ring(i.coords) for i in p.interiors) for p in polys)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "zones.json").write_text(json.dumps(
        {"viewBox": [0, 0, VIEW_W, round(height, 1)], "paths": {str(z): paths[z] for z in zone_ids if z in paths}},
        separators=(",", ":")))

    # ---- one file per day, zone-major: index = zone_index * 24 + hour
    preds = preds.assign(date=preds["ts"].dt.strftime("%Y-%m-%d"), hour=preds["ts"].dt.hour,
                         zi=preds["zone"].map({z: i for i, z in enumerate(zone_ids)}))
    (OUT / "days").mkdir(exist_ok=True)
    days = []
    for date, d in preds.groupby("date", sort=True):
        d = d.sort_values(["zi", "hour"])
        assert len(d) == len(zone_ids) * 24, f"{date}: {len(d)} rows"
        assert not d[["pred", "lo", "hi", "pred_4_week_average", "pickups"]].isna().any().any(), f"{date}: missing values"
        tenths = lambda s: np.round(s.clip(lower=0).to_numpy() * 10).astype(int)
        cols = {"p": tenths(d["pred"]), "l": tenths(d["lo"]), "h": tenths(d["hi"]),
                "b": tenths(d["pred_4_week_average"]), "a": d["pickups"].round().astype(int).to_numpy()}
        (OUT / "days" / f"{date}.json").write_text(json.dumps(
            {k: v.tolist() for k, v in cols.items()}, separators=(",", ":")))
        # Scores from exactly the values written above, so they match what the page computes
        act = cols["a"]
        pred, lo, hi, base = (cols[k] / 10 for k in "plhb")
        days.append({
            "date": date,
            "forecast": round(float(pred.sum())), "actual": int(act.sum()),
            "wape": round(wape(act, pred), 4), "baseline_wape": round(wape(act, base), 4),
            "coverage": round(float(((act >= lo) & (act <= hi)).mean()), 4),
            "outage": bool(d["is_outage"].any()), "stormy": bool(d["stormy_day"].any()),
        })
    (OUT / "meta.json").write_text(json.dumps(
        {"zones": zones, "days": days, "interval": 0.8}, separators=(",", ":"), ensure_ascii=False))
    print(f"{len(zones)} zones, {len(days)} days ({days[0]['date']} to {days[-1]['date']}) -> {OUT}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
