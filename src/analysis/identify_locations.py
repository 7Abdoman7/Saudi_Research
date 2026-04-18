import xarray as xr
import cartopy.io.shapereader as shpreader
import shapely.geometry as sgeom
import numpy as np

def identify_locations():
    # Load Data
    ds = xr.open_dataset('data/PM10_p99_threshold.nc')
    lats = ds.latitude.values
    lons = ds.longitude.values
    
    print(f"Total Latitudes: {len(lats)}")
    print(f"Total Longitudes: {len(lons)}")
    print(f"Total Grid Points: {len(lats) * len(lons)}")

    # Load Countries Shapefile
    # Using 'admin_0_countries' from Natural Earth
    shapefile = shpreader.natural_earth(resolution='10m', category='cultural', name='admin_0_countries')
    reader = shpreader.Reader(shapefile)
    countries = list(reader.records())
    
    # Filter for relevant countries to speed up checking
    relevant_countries = []
    target_names = ['Saudi Arabia', 'United Arab Emirates', 'Qatar', 'Kuwait', 'Bahrain', 'Oman', 'Iran', 'Iraq']
    for country in countries:
        if country.attributes['NAME'] in target_names:
            relevant_countries.append(country)

    print("\n--- Grid Point Locations ---")
    print("| Latitude | Longitude | Country/Region |")
    print("|----------|-----------|----------------|")

    location_counts = {}

    for lat in lats:
        for lon in lons:
            point = sgeom.Point(lon, lat)
            found = False
            
            # Check land
            for country in relevant_countries:
                if country.geometry.contains(point):
                    name = country.attributes['NAME']
                    print(f"| {lat:.2f} | {lon:.2f} | {name} |")
                    location_counts[name] = location_counts.get(name, 0) + 1
                    found = True
                    break
            
            # If not in a country, assume it's sea (Persian Gulf)
            if not found:
                 print(f"| {lat:.2f} | {lon:.2f} | Persian Gulf (Sea) |")
                 location_counts["Persian Gulf (Sea)"] = location_counts.get("Persian Gulf (Sea)", 0) + 1

    print("\n\n--- Summary by Region ---")
    for region, count in location_counts.items():
        print(f"- **{region}**: {count} points")

if __name__ == "__main__":
    identify_locations()
