import csv
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "tha_youth_15_24_2020.csv"
OUTPUT_FILE = BASE_DIR / "bangkok_heatmap_data.json"

# Bangkok bounding box center
LAT_MIN, LAT_MAX = 13.55, 13.95
LON_MIN, LON_MAX = 100.35, 100.85

# Ultra-fine grid: 0.002 degree (~220m per cell)
GRID_RESOLUTION = 0.002

print("Reading and filtering data for Bangkok... (Ultra-High Res)", flush=True)

grid = {}
total_rows = 0
kept = 0

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        total_rows += 1
        if total_rows % 2000000 == 0:
            print(f"  Processed {total_rows:,} rows, kept {kept:,}...", flush=True)
        try:
            lon = float(row["longitude"])
            lat = float(row["latitude"])
            val = float(row["tha_youth_15_24_2020"].strip() or 0)
        except (ValueError, KeyError):
            continue

        # Filter to tighter Bangkok core
        if not (LON_MIN <= lon <= LON_MAX and LAT_MIN <= lat <= LAT_MAX):
            continue

        kept += 1

        # Snap to fine grid cell
        grid_lon = round(round(lon / GRID_RESOLUTION) * GRID_RESOLUTION, 5)
        grid_lat = round(round(lat / GRID_RESOLUTION) * GRID_RESOLUTION, 5)
        key = (grid_lon, grid_lat)

        if key in grid:
            existing = grid[key]
            existing[2] += val
            existing[3] += 1
        else:
            grid[key] = [grid_lon, grid_lat, val, 1]

print(f"Total rows read: {total_rows:,}", flush=True)
print(f"Rows in Bangkok bbox: {kept:,}", flush=True)
print(f"Unique grid cells: {len(grid):,}", flush=True)

# Build output: [lon, lat, avg_value]
points = []
for key, (glon, glat, total_val, count) in grid.items():
    avg = total_val / count
    if avg > 0:
        points.append([glon, glat, round(avg, 6)])

vals = [p[2] for p in points]
if vals:
    min_val = min(vals)
    max_val = max(vals)
    print(f"Value range: {min_val:.4f} to {max_val:.4f}", flush=True)
else:
    min_val = 0.0
    max_val = 0.0
    print("Value range: no positive values found", flush=True)
print(f"Output points: {len(points):,}", flush=True)

output = {
    "points": points,
    "min_val": min_val,
    "max_val": max_val,
    "bounds": {
        "lat_min": LAT_MIN, "lat_max": LAT_MAX,
        "lon_min": LON_MIN, "lon_max": LON_MAX
    },
    "resolution": GRID_RESOLUTION
}

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(output, f, separators=(",", ":"))

print(f"Done! Saved to {OUTPUT_FILE}", flush=True)
