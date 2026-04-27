import xarray as xr
import matplotlib.pyplot as plt
import numpy as np
import os

# ---------------------------------------------------------------------------
# Paths — update here if file locations change
# ---------------------------------------------------------------------------
FINE_FILE   = 'results/data/all_features_fine_025.nc'   # Method 1 output
COARSE_DIR  = 'data/p90_threshold SAUDI'
COARSE_FILE = f'{COARSE_DIR}/pm10_masked_p90_threshold.nc'
COARSE_VAR  = 'pm10_p90'
FINE_VAR    = 'pm10'
PLOT_DIR    = 'results/plots/diagnostics'


def _load_fine(path=FINE_FILE, var=FINE_VAR):
    ds   = xr.open_dataset(path)
    data = ds[var]
    return ds, data


def _load_coarse(path=COARSE_FILE, var=COARSE_VAR, scale=1e9):
    ds   = xr.open_dataset(path)
    data = ds[var] * scale   # kg/m³ → µg/m³
    return ds, data


def plot_mean_map(fine_data, plot_dir=PLOT_DIR):
    """Time-averaged spatial map of the downscaled PM10 field."""
    os.makedirs(plot_dir, exist_ok=True)
    mean_data = fine_data.mean(dim='valid_time')

    try:
        import cartopy.crs as ccrs
        import cartopy.feature as cfeature
        fig = plt.figure(figsize=(10, 8))
        ax  = plt.axes(projection=ccrs.PlateCarree())
        ax.add_feature(cfeature.BORDERS, linestyle=':')
        ax.add_feature(cfeature.COASTLINE)
        mean_data.plot(ax=ax, transform=ccrs.PlateCarree(),
                       cmap='YlOrRd',
                       cbar_kwargs={'label': 'Mean PM10 (µg/m³)'})
        ax.set_title('Downscaled (0.25°) Mean PM10')
    except ImportError:
        fig, ax = plt.subplots(figsize=(10, 8))
        im = ax.imshow(mean_data.values, origin='upper', cmap='YlOrRd',
                       extent=[float(fine_data.longitude.min()),
                               float(fine_data.longitude.max()),
                               float(fine_data.latitude.min()),
                               float(fine_data.latitude.max())],
                       aspect='auto')
        plt.colorbar(im, ax=ax, label='Mean PM10 (µg/m³)')
        ax.set_xlabel('Longitude')
        ax.set_ylabel('Latitude')
        ax.set_title('Downscaled (0.25°) Mean PM10')

    out = os.path.join(plot_dir, 'downscaled_mean_map.png')
    plt.savefig(out, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  Saved: {out}")


def plot_histogram_comparison(fine_data, coarse_data, plot_dir=PLOT_DIR):
    """Log-scale frequency histogram: original coarse vs downscaled fine."""
    os.makedirs(plot_dir, exist_ok=True)

    fine_vals   = fine_data.values.ravel()
    coarse_vals = coarse_data.values.ravel()

    # Remove NaN and non-positive values (log scale)
    fine_vals   = fine_vals[np.isfinite(fine_vals)   & (fine_vals   > 0)]
    coarse_vals = coarse_vals[np.isfinite(coarse_vals) & (coarse_vals > 0)]

    fig, ax = plt.subplots(figsize=(10, 6))
    bins = np.logspace(np.log10(min(coarse_vals.min(), fine_vals.min())),
                       np.log10(max(coarse_vals.max(), fine_vals.max())), 60)
    ax.hist(coarse_vals, bins=bins, alpha=0.55, label='Original coarse', density=True)
    ax.hist(fine_vals,   bins=bins, alpha=0.55, label='Downscaled (0.25°)', density=True)
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xlabel('PM10 (µg/m³)')
    ax.set_ylabel('Density')
    ax.set_title('PM10 Frequency Distribution: Original vs Downscaled')
    ax.legend()

    out = os.path.join(plot_dir, 'histogram_comparison.png')
    plt.savefig(out, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  Saved: {out}")


def plot_temporal_stats(fine_data, plot_dir=PLOT_DIR):
    """Domain-mean time series and inter-quartile range band."""
    os.makedirs(plot_dir, exist_ok=True)

    spatial_dims = [d for d in fine_data.dims if d != 'valid_time']
    ts_mean = fine_data.mean(dim=spatial_dims)
    ts_p25  = fine_data.quantile(0.25, dim=spatial_dims)
    ts_p75  = fine_data.quantile(0.75, dim=spatial_dims)

    t = np.arange(len(ts_mean))
    fig, ax = plt.subplots(figsize=(14, 5))
    ax.fill_between(t, ts_p25.values, ts_p75.values, alpha=0.3, label='IQR (25–75%)')
    ax.plot(t, ts_mean.values, lw=1, label='Domain mean')
    ax.set_xlabel('Time step')
    ax.set_ylabel('PM10 (µg/m³)')
    ax.set_title('Downscaled PM10: Domain-Mean Time Series')
    ax.legend()

    out = os.path.join(plot_dir, 'temporal_mean_series.png')
    plt.savefig(out, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  Saved: {out}")


def print_summary_stats(fine_data, coarse_data):
    """Print basic descriptive statistics for a quick sanity check."""
    fv = fine_data.values.ravel()
    cv = coarse_data.values.ravel()
    fv = fv[np.isfinite(fv)]
    cv = cv[np.isfinite(cv)]

    print("\n" + "=" * 55)
    print(f"  {'Statistic':<22} {'Coarse':>14} {'Fine (0.25°)':>14}")
    print("  " + "-" * 51)
    for label, cf, ff in [
        ("Mean (µg/m³)",  np.mean(cv),  np.mean(fv)),
        ("Median (µg/m³)",np.median(cv),np.median(fv)),
        ("Std (µg/m³)",   np.std(cv),   np.std(fv)),
        ("Min (µg/m³)",   np.min(cv),   np.min(fv)),
        ("Max (µg/m³)",   np.max(cv),   np.max(fv)),
        ("N valid",       len(cv),      len(fv)),
    ]:
        print(f"  {label:<22} {cf:>14.3f} {ff:>14.3f}")
    print("=" * 55)


def generate_diagnostics(fine_file=FINE_FILE, coarse_file=COARSE_FILE,
                         plot_dir=PLOT_DIR):
    print("Loading fine-resolution data...")
    _ds_fine, fine_data = _load_fine(fine_file, FINE_VAR)

    print("Loading coarse-resolution data...")
    _ds_coarse, coarse_data = _load_coarse(coarse_file, COARSE_VAR)

    print_summary_stats(fine_data, coarse_data)

    print("\nGenerating plots...")
    plot_mean_map(fine_data, plot_dir)
    plot_histogram_comparison(fine_data, coarse_data, plot_dir)
    plot_temporal_stats(fine_data, plot_dir)

    _ds_fine.close()
    _ds_coarse.close()
    print("\nDiagnostics complete.")


if __name__ == "__main__":
    generate_diagnostics()
