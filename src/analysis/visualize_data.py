import xarray as xr
import matplotlib.pyplot as plt
import numpy as np
import os

# Set paths
input_file = 'data/PM10_p99_threshold.nc'
plot_dir = 'results/plots'
os.makedirs(plot_dir, exist_ok=True)

def visualize_data():
    print(f"Loading data from {input_file}...")
    try:
        ds = xr.open_dataset(input_file)
    except FileNotFoundError:
        print(f"Error: File {input_file} not found.")
        return

    # Basic Info
    print("\n--- Dataset Info ---")
    print(ds)
    
    # Extract variable (assuming 'pm10_p99' based on previous inspection)
    var_name = 'pm10_p99'
    if var_name not in ds:
        print(f"\nWarning: Variable '{var_name}' not found. Using the first data variable.")
        var_name = list(ds.data_vars)[0]
    
    data = ds[var_name]
    print(f"\nAnalyzing variable: {var_name}")
    
    # Convert from kg/m^3 to µg/m^3 (multiply by 1e9)
    # This is a standard conversion for Aerosol concentration if in SI units
    print("Converting units from kg/m^3 to µg/m^3 (assuming SI inputs)...")
    data = data * 1e9
    units_label = 'µg/m³'

    # Statistics
    print("\n--- Statistics (µg/m³) ---")
    mean_val = data.mean().item()
    max_val = data.max().item()
    min_val = data.min().item()
    std_val = data.std().item()
    
    print(f"Mean: {mean_val:.2f}")
    print(f"Max: {max_val:.2f}")
    print(f"Min: {min_val:.2f}")
    print(f"Std Dev: {std_val:.2f}")

    # 1. Time Series of Spatial Mean
    print("\nGenerating Time Series Plot...")
    plt.figure(figsize=(12, 6))
    spatial_mean = data.mean(dim=['latitude', 'longitude'])
    spatial_mean.plot(color='royalblue', linewidth=0.8)
    plt.title(f'Time Series of Spatially Averaged {var_name}', fontsize=14)
    plt.ylabel(f'{var_name} ({units_label})', fontsize=12)
    plt.xlabel('Time', fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'time_series_pm10.png'), dpi=300)
    plt.close()

    # 2. Spatial Map of Temporal Mean
    print("Generating Spatial Map Plot...")
    plt.figure(figsize=(10, 8))
    temporal_mean = data.mean(dim='valid_time')
    temporal_mean.plot(cmap='viridis', cbar_kwargs={'label': f'Mean {var_name} ({units_label})'})
    plt.title(f'Spatial Distribution of Mean {var_name}', fontsize=14)
    plt.xlabel('Longitude', fontsize=12)
    plt.ylabel('Latitude', fontsize=12)
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'spatial_mean_pm10.png'), dpi=300)
    plt.close()

    # 3. Histogram of all data
    print("Generating Histogram...")
    plt.figure(figsize=(10, 6))
    data.plot.hist(bins=50, color='rebeccapurple', alpha=0.7, edgecolor='black')
    plt.title(f'Frequency Distribution of {var_name}', fontsize=14)
    plt.xlabel(f'{var_name} ({units_label})', fontsize=12)
    plt.ylabel('Frequency', fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.yscale('log')
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'histogram_pm10.png'), dpi=300)
    plt.close()

    # 4. Seasonal Cycle (Monthly Mean)
    print("Generating Seasonal Cycle Plot...")
    plt.figure(figsize=(10, 6))
    monthly_avg = data.groupby('valid_time.month').mean(dim=xr.ALL_DIMS) 
    monthly_avg.plot(marker='o', color='forestgreen', linestyle='-', linewidth=2)
    plt.title(f'Average Seasonal Cycle of {var_name}', fontsize=14)
    plt.xlabel('Month', fontsize=12)
    plt.ylabel(f'Mean {var_name} ({units_label})', fontsize=12)
    plt.xticks(range(1, 13), ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'seasonal_cycle_pm10.png'), dpi=300)
    plt.close()

    print(f"\nAll plots saved to {plot_dir}/")

if __name__ == "__main__":
    visualize_data()
