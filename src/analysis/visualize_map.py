import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.animation as animation
import numpy as np
import os

# Set paths
input_file = 'data/PM10_p99_threshold.nc'
plot_dir = 'results/plots'
os.makedirs(plot_dir, exist_ok=True)

def visualize_map():
    print(f"Loading data from {input_file}...")
    ds = xr.open_dataset(input_file)
    
    # Variable and Units
    var_name = 'pm10_p99'
    data = ds[var_name] * 1e9 # Convert to µg/m³
    units = 'µg/m³'
    
    # --- 1. Static Map (Long-term Mean) ---
    print("Generating Static Cartopy Map...")
    mean_data = data.mean(dim='valid_time')
    
    plt.figure(figsize=(12, 10))
    ax = plt.axes(projection=ccrs.PlateCarree())
    
    # Add map features
    ax.add_feature(cfeature.LAND, facecolor='lightgray')
    ax.add_feature(cfeature.OCEAN, facecolor='lightblue')
    ax.add_feature(cfeature.COASTLINE, linewidth=1)
    ax.add_feature(cfeature.BORDERS, linestyle=':', linewidth=1)
    
    # Plot data
    mean_data.plot(ax=ax, transform=ccrs.PlateCarree(), 
                   cmap='YlOrRd', alpha=0.9,
                   cbar_kwargs={'label': f'Mean PM10 ({units})', 'shrink': 0.7})
    
    # Beautify
    gl = ax.gridlines(draw_labels=True, linestyle='--', alpha=0.5)
    gl.top_labels = False
    gl.right_labels = False
    plt.title('Average PM10 Dispersion (2003-2024)', fontsize=16)
    
    save_path = os.path.join(plot_dir, 'spatial_map_cartopy.png')
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Static map saved to {save_path}")

    # --- 2. Animation (Specific Active Month) ---
    print("\nPreparing for Animation...")
    # Find the month with the maximum recorded value to make it interesting
    max_idx = data.argmax(dim=['valid_time', 'latitude', 'longitude'])
    max_time = data.isel(valid_time=max_idx['valid_time']).valid_time.values
    max_month_str = str(max_time)[:7] # YYYY-MM
    
    print(f"Peak event found in {max_month_str}. Creating animation for this month...")
    
    # Slice data for that month
    subset = data.sel(valid_time=max_month_str)
    
    fig = plt.figure(figsize=(10, 8))
    ax_anim = plt.axes(projection=ccrs.PlateCarree())
    
    # Fixed Map Features
    ax_anim.add_feature(cfeature.LAND, facecolor='lightgray')
    ax_anim.add_feature(cfeature.OCEAN, facecolor='lightblue')
    ax_anim.add_feature(cfeature.COASTLINE, linewidth=1)
    ax_anim.add_feature(cfeature.BORDERS, linestyle=':', linewidth=1)
    ax_anim.set_extent([47, 55.25, 24, 28.5], crs=ccrs.PlateCarree()) # Fix extent to data bounds

    # Colorbar limits fixed to monthly min/max for stability
    vmin = subset.min().item()
    vmax = subset.max().item()
    
    # Initial Plot
    pcm = subset.isel(valid_time=0).plot(
        ax=ax_anim, transform=ccrs.PlateCarree(), 
        cmap='YlOrRd', vmin=vmin, vmax=vmax,
        add_colorbar=False
    )
    
    # Add colorbar
    cbar = plt.colorbar(pcm, ax=ax_anim, shrink=0.7, label=f'PM10 ({units})')
    
    title = ax_anim.set_title(f"Time: {str(subset.valid_time[0].values)[:16]}")
    
    def animate(i):
        pcm.set_array(subset.isel(valid_time=i).values.flatten())
        title.set_text(f"Time: {str(subset.valid_time[i].values)[:13]}H")
        return pcm, title

    print(f"Animating {len(subset)} frames...")
    anim = animation.FuncAnimation(fig, animate, frames=len(subset), interval=100, blit=False)
    
    anim_path = os.path.join(plot_dir, 'pm10_animation.gif')
    anim.save(anim_path, writer='pillow', fps=10)
    plt.close()
    print(f"Animation saved to {anim_path}")

if __name__ == "__main__":
    visualize_map()
