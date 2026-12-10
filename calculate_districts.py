import json
import math
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def get_bbox(poly):
    minx = miny = float('inf')
    maxx = maxy = float('-inf')
    for pt in poly:
        if pt[0] < minx: minx = pt[0]
        if pt[0] > maxx: maxx = pt[0]
        if pt[1] < miny: miny = pt[1]
        if pt[1] > maxy: maxy = pt[1]
    return minx, miny, maxx, maxy

def get_district_center(bboxes):
    minx = min(b[0] for b in bboxes)
    miny = min(b[1] for b in bboxes)
    maxx = max(b[2] for b in bboxes)
    maxy = max(b[3] for b in bboxes)
    return (minx + maxx) / 2, (miny + maxy) / 2

print("Loading data...")
with open(BASE_DIR / 'bangkok_heatmap_data.json', 'r', encoding='utf-8') as f:
    hm_data = json.load(f)
    points = hm_data['points']

with open(BASE_DIR / 'bangkok_districts.geojson', 'r', encoding='utf-8') as f:
    geo_data = json.load(f)

# Precalculate distrtict boxes
print("Preparing districts...")
districts = []
for f in geo_data['features']:
    props = f['properties']
    name = props.get('amp_en', props.get('amp_th', 'Unknown'))
    
    geom = f['geometry']
    gtype = geom['type']
    coords = geom['coordinates']
    
    polys = []
    if gtype == 'Polygon':
        polys = [coords]
    elif gtype == 'MultiPolygon':
        polys = coords
        
    bboxes = []
    for p in polys:
        bboxes.append(get_bbox(p[0]))
        
    districts.append({
        'name': name,
        'bboxes': bboxes,
        'cx': 0,
        'cy': 0,
        'density': 0
    })
    
    if bboxes:
        d_center = get_district_center(bboxes)
        districts[-1]['cx'] = d_center[0]
        districts[-1]['cy'] = d_center[1]

print(f"Finding closest point to the center of each of the {len(districts)} districts...")
start = time.time()

for d in districts:
    if not d['bboxes']:
        continue
    
    cx, cy = d['cx'], d['cy']
    min_dist = float('inf')
    best_val = 0
    
    for p in points:
        lon, lat, val = p[0], p[1], p[2]
        dist = (lon - cx) ** 2 + (lat - cy) ** 2
        if dist < min_dist:
            min_dist = dist
            best_val = val
            
    d['density'] = best_val

print(f"Finished in {time.time() - start:.2f}s")

results = []
for d in districts:
    if not d['bboxes']:
        continue
        
    results.append({
        'district': d['name'],
        'density': d['density']
    })

# Sort high to low
results.sort(key=lambda x: x['density'], reverse=True)

with open(BASE_DIR / 'district_densities.json', 'w', encoding='utf-8') as f:
    json.dump(results, f)

print("Saved to district_densities.json")
