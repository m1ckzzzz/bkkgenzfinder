# Bangkok Youth Population Heatmap

An interactive ultra-high-resolution map of population density for people aged 15–24 in Bangkok, Thailand. The site visualizes more than 45,000 grid cells and provides district-level density rankings.

## Features

- Interactive Leaflet map
- Approximately 200-meter population grid
- Magma, Viridis, Heat, and Ice color schemes
- Linear and square-root value scaling
- Adjustable grid opacity
- Hover details for individual grid cells
- Ranked Bangkok district density panel

## View the map

Visit the deployed GitHub Pages site:

https://m1ckzzzz.github.io/bkkgenzfinder/

## Run locally

From the project directory:

```powershell
python -m http.server 8000
```

Then open:

http://localhost:8000/

## Project files

- `index.html` — map interface and browser-side visualization
- `bangkok_heatmap_data.json` — generated youth-density grid data
- `bangkok_districts.geojson` — Bangkok district boundaries
- `district_densities.json` — ranked district density values
- `process_data.py` — converts the source CSV into the heatmap grid
- `calculate_districts.py` — calculates values for each district
- `download_districts.py` — downloads Bangkok district boundaries
- `heatmap_data.json` — legacy heatmap data file

## Data preparation

The source data is expected at `tha_youth_15_24_2020.csv`. It is excluded from GitHub because the file is extremely large.

To rebuild the heatmap locally:

```powershell
python process_data.py
python calculate_districts.py
```

To refresh district boundaries:

```powershell
python download_districts.py
python calculate_districts.py
```

## Data source

The youth population source is the 2020 Thailand census dataset provided as `tha_youth_15_24_2020.csv`.

Map tiles are provided by OpenStreetMap. District boundary data is sourced from OpenGISData-Thailand.
