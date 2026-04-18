import xarray as xr
import cartopy.io.shapereader as shpreader
import shapely.geometry as sgeom
import json
import os
import numpy as np

def process_dataset(ds, var_name, needs_conversion=False, countries=None):
    if needs_conversion:
        data = ds[var_name].mean(dim='valid_time') * 1e9
    else:
        data = ds[var_name].mean(dim='valid_time')
    
    lats = ds.latitude.values
    lons = ds.longitude.values
    
    points = []
    
    # Pre-filter relevant countries if passed to avoid reloading
    target_names = ['Saudi Arabia', 'United Arab Emirates', 'Qatar', 'Kuwait', 'Bahrain', 'Oman', 'Iran', 'Iraq']
    relevant_countries = [c for c in countries if c.attributes['NAME'] in target_names] if countries else []

    for lat in lats:
        for lon in lons:
            val = float(data.sel(latitude=lat, longitude=lon).values)
            point_geom = sgeom.Point(lon, lat)
            
            location_name = "Persian Gulf (Sea)"
            for country in relevant_countries:
                if country.geometry.contains(point_geom):
                    location_name = country.attributes['NAME']
                    break
            
            points.append({
                "lat": float(lat),
                "lon": float(lon),
                "value": round(val, 2),
                "location": location_name
            })
    return points

def export_points():
    print("Loading map data...")
    shapefile = shpreader.natural_earth(resolution='10m', category='cultural', name='admin_0_countries')
    reader = shpreader.Reader(shapefile)
    countries = list(reader.records())

    print("Processing Original Data (0.75 deg)...")
    ds_orig = xr.open_dataset('data/PM10_p99_threshold.nc')
    points_orig = process_dataset(ds_orig, 'pm10_p99', needs_conversion=True, countries=countries)
    
    print("Processing Downscaled Data (0.25 deg)...")
    ds_down = xr.open_dataset('results/data/PM10_downscaled_025.nc')
    # Downscaled data is already in µg/m³ from pipeline
    points_down = process_dataset(ds_down, 'pm10_downscaled', needs_conversion=False, countries=countries)

    output_file = 'web/points.js'
    with open(output_file, 'w') as f:
        # Write as two separate JavaScript variables
        f.write(f"const originalData = {json.dumps(points_orig, indent=4)};\n")
        f.write(f"const downscaledData = {json.dumps(points_down, indent=4)};\n")
        
    print(f"Successfully exported to {output_file}")
    print(f"Original: {len(points_orig)} points")
    print(f"Downscaled: {len(points_down)} points")

if __name__ == "__main__":
    export_points()
