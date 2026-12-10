import urllib.request
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
url = 'https://raw.githubusercontent.com/chingchai/OpenGISData-Thailand/master/districts.geojson'
print("Downloading districts geojson...")

request = urllib.request.Request(url, headers={'User-Agent': 'Bangkok-Youth-Heatmap/1.0'})
with urllib.request.urlopen(request, timeout=30) as response:
    data = json.loads(response.read().decode('utf-8'))

print(f"Total features: {len(data['features'])}")

bkk_features = []
for feature in data['features']:
    props = feature.get('properties', {})
    province_code = str(props.get('pro_code') or props.get('PRO_CODE') or '')
    if (props.get('pro_en') == 'Bangkok' or props.get('pro_th') == 'กรุงเทพมหานคร'
            or props.get('PROVINCE_E') == 'Bangkok' or province_code == '10'):
        bkk_features.append(feature)

print(f"Bangkok features found: {len(bkk_features)}")

if bkk_features:
    bkk_geojson = {
        "type": "FeatureCollection",
        "features": bkk_features
    }
    with open(BASE_DIR / 'bangkok_districts.geojson', 'w', encoding='utf-8') as outfile:
        json.dump(bkk_geojson, outfile)
    print("Saved to bangkok_districts.geojson")
else:
    raise RuntimeError("No Bangkok districts found in downloaded data")
