import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import numpy as np
import os

def generate_diagnostics():
    input_file = 'results/data/PM10_downscaled_025.nc'
    plot_dir = 'results/plots/diagnostics'
    os.makedirs(plot_dir, exist_ok=True)
    
    print("Loading downscaled data...")
    ds = xr.open_dataset(input_file)
    data = ds['pm10_downscaled']
    
    # 1. Downscaled Mean Map
    print("Generating Downscaled Mean Map...")
    mean_data = data.mean(dim='valid_time')
    
    plt.figure(figsize=(10, 8))
    ax = plt.axes(projection=ccrs.PlateCarree())
    ax.add_feature(cfeature.BORDERS, linestyle=':')
    ax.add_feature(cfeature.COASTLINE)
    
    mean_data.plot(ax=ax, transform=ccrs.PlateCarree(), 
                   cmap='YlOrRd', cbar_kwargs={'label': 'Mean PM10 (µg/m³)'})
    
    plt.title('Downscaled (0.25°) Mean PM10')
    save_path = f"{plot_dir}/downscaled_mean_map.png"
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    # 2. Scatter Plot (We need validation results for this)
    # Since validation is separate, we can't easily plot predicted vs actual here without re-running LOO.
    # But we can verify plausibility by Histogram comparison with original.
    
    print("Generating Histogram Comparison...")
    orig_ds = xr.open_dataset('data/PM10_p99_threshold.nc')
    orig_data = orig_ds['pm10_p99'] * 1e9
    
    plt.figure(figsize=(10, 6))
    plt.hist(orig_data.values.ravel(), bins=50, alpha=0.5, label='Original (0.75°)', density=True, log=True)
    plt.hist(data.values.ravel(), bins=50, alpha=0.5, label='Downscaled (0.25°)', density=True, log=True)
    plt.legend()
    plt.title('PM10 Frequency Distribution Comparison')
    plt.xlabel('PM10 (µg/m³)')
    plt.ylabel('Density (Log Scale)')
    
    save_path = f"{plot_dir}/histogram_comparison.png"
    plt.savefig(save_path, dpi=300)
    plt.close()
    
    print("Diagnostics complete.")

if __name__ == "__main__":
    generate_diagnostics()
