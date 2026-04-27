import xarray as xr
import numpy as np
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import matplotlib.pyplot as plt
import os

class TrueReverseValidator:
    """
    TRUE Reverse validation: Use ONLY virtual/interpolated points to predict original grid.

    Excludes the original coarse points from the fine grid and uses only the
    newly generated interpolated points to test whether they can reconstruct
    the originals.  This is the strictest test of interpolation quality.

    Parameters
    ----------
    original_file        : str   Path to the original coarse-resolution NetCDF.
    downscaled_file      : str   Path to the downscaled fine-resolution NetCDF.
    coarse_var           : str   Variable name in the original file.
    fine_var             : str   Variable name in the downscaled file.
    coarse_units_factor  : float Multiplier applied to coarse data (e.g. 1e9 kg→µg/m³).
    k_neighbors          : int   Neighbours used in the reverse IDW prediction.
    """
    def __init__(self, original_file, downscaled_file,
                 coarse_var='pm10_p90', fine_var='pm10_p90_downscaled',
                 coarse_units_factor=1e9, k_neighbors=5):
        self.original_file       = original_file
        self.downscaled_file     = downscaled_file
        self.coarse_var          = coarse_var
        self.fine_var            = fine_var
        self.coarse_units_factor = coarse_units_factor
        self.k_neighbors         = k_neighbors
        self.results             = {}

    def load_data(self):
        """Load both original and downscaled datasets."""
        print("Loading datasets...")

        self.ds_orig = xr.open_dataset(self.original_file)
        if self.coarse_units_factor != 1.0:
            self.ds_orig[self.coarse_var] = (
                self.ds_orig[self.coarse_var] * self.coarse_units_factor
            )
        self.ds_fine = xr.open_dataset(self.downscaled_file)

        print(f"Original grid: {len(self.ds_orig.latitude)} x {len(self.ds_orig.longitude)} = {len(self.ds_orig.latitude) * len(self.ds_orig.longitude)} points")
        print(f"Fine grid: {len(self.ds_fine.latitude)} x {len(self.ds_fine.longitude)} = {len(self.ds_fine.latitude) * len(self.ds_fine.longitude)} points")

    def identify_virtual_points(self):
        """
        Separate the fine grid into:
        1. Original coarse points (should match exactly)
        2. Virtual/interpolated points (newly created)
        """
        print("\n--- Identifying Virtual Points ---")

        # Get all fine grid coordinates
        fine_lats, fine_lons = np.meshgrid(
            self.ds_fine.latitude.values,
            self.ds_fine.longitude.values,
            indexing='ij'
        )
        fine_coords = np.column_stack((fine_lats.ravel(), fine_lons.ravel()))

        # Get original coarse coordinates
        orig_lats, orig_lons = np.meshgrid(
            self.ds_orig.latitude.values,
            self.ds_orig.longitude.values,
            indexing='ij'
        )
        orig_coords = np.column_stack((orig_lats.ravel(), orig_lons.ravel()))

        # Find which fine points match original points (within numerical precision)
        tolerance = 1e-6
        is_original = np.zeros(len(fine_coords), dtype=bool)

        for i, fine_coord in enumerate(fine_coords):
            distances = np.sqrt(np.sum((orig_coords - fine_coord)**2, axis=1))
            if np.min(distances) < tolerance:
                is_original[i] = True

        # Indices of virtual (interpolated) points only
        self.virtual_indices = np.where(~is_original)[0]
        self.original_indices = np.where(is_original)[0]

        print(f"Total fine grid points: {len(fine_coords)}")
        print(f"Original points in fine grid: {len(self.original_indices)}")
        print(f"Virtual/interpolated points: {len(self.virtual_indices)}")

        if len(self.original_indices) != len(orig_coords):
            print(f"⚠️  WARNING: Expected {len(orig_coords)} original points, found {len(self.original_indices)}")

        # Store coordinates
        self.fine_coords = fine_coords
        self.orig_coords = orig_coords

    def reverse_predict_from_virtual_only(self):
        """
        Use ONLY virtual points to predict original coarse grid.
        This is the TRUE test of whether interpolated points are meaningful.
        """
        print("\n--- Reverse Prediction: Virtual Points ONLY → Coarse Grid ---")

        # Virtual points coordinates (source/training data)
        X_virtual = self.fine_coords[self.virtual_indices]

        # Original coarse coordinates (target)
        X_coarse = self.orig_coords

        print(f"Training on {len(X_virtual)} VIRTUAL points (excluding {len(self.original_indices)} original points)")
        print(f"Predicting {len(X_coarse)} original coarse points")

        # Find k nearest VIRTUAL neighbors for each coarse point
        nn = NearestNeighbors(n_neighbors=self.k_neighbors, algorithm='auto')
        nn.fit(X_virtual)
        distances, indices = nn.kneighbors(X_coarse)

        print(f"Computing distances and weights...")
        print(f"Min distance to nearest virtual neighbor: {distances[:, 0].min():.6f} degrees")
        print(f"Max distance to nearest virtual neighbor: {distances[:, 0].max():.6f} degrees")
        print(f"Mean distance to nearest virtual neighbor: {distances[:, 0].mean():.6f} degrees")

        # Inverse distance weights
        epsilon = 1e-10
        weights = 1.0 / (distances + epsilon)
        weights /= weights.sum(axis=1)[:, np.newaxis]

        fine_data_flat    = self.ds_fine[self.fine_var].values.reshape(
            len(self.ds_fine.valid_time), -1
        )
        virtual_data_flat = fine_data_flat[:, self.virtual_indices]
        orig_data_flat    = self.ds_orig[self.coarse_var].values.reshape(
            len(self.ds_orig.valid_time), -1
        )

        n_times = virtual_data_flat.shape[0]
        n_coarse_points = len(X_coarse)

        print(f"Vectorizing prediction for {n_times} time steps...")

        # Gather values from VIRTUAL points using neighbor indices
        # Shape: (Time, CoarsePoints, K)
        gathered_vals = virtual_data_flat[:, indices]

        # Handle NaNs
        valid_mask = ~np.isnan(gathered_vals)
        masked_weights = weights[np.newaxis, :, :] * valid_mask
        sum_weights = np.sum(masked_weights, axis=2)

        # Weighted sum
        weighted_sum = np.nansum(gathered_vals * masked_weights, axis=2)

        # Normalize
        with np.errstate(divide='ignore', invalid='ignore'):
            predicted_coarse_flat = weighted_sum / sum_weights

        print("Prediction complete.")

        # Store results
        self.predicted_coarse = predicted_coarse_flat.reshape(
            n_times,
            len(self.ds_orig.latitude),
            len(self.ds_orig.longitude)
        )
        self.actual_coarse = orig_data_flat.reshape(
            n_times,
            len(self.ds_orig.latitude),
            len(self.ds_orig.longitude)
        )

        # Store distance info for reporting
        self.min_neighbor_distance = distances[:, 0].min()
        self.max_neighbor_distance = distances[:, 0].max()
        self.mean_neighbor_distance = distances[:, 0].mean()

    def calculate_metrics(self):
        """Calculate error metrics between predicted and actual coarse grid."""
        print("\n--- Calculating Metrics ---")

        # Flatten for metrics
        predicted_flat = self.predicted_coarse.ravel()
        actual_flat = self.actual_coarse.ravel()

        # Filter NaNs
        mask = (~np.isnan(actual_flat)) & (~np.isnan(predicted_flat))
        valid_actual = actual_flat[mask]
        valid_predicted = predicted_flat[mask]

        print(f"Total points: {len(actual_flat):,}")
        print(f"Valid points: {len(valid_actual):,} ({100*len(valid_actual)/len(actual_flat):.2f}%)")

        if len(valid_actual) == 0:
            print("ERROR: No valid points for validation!")
            return

        # Calculate metrics
        rmse = np.sqrt(mean_squared_error(valid_actual, valid_predicted))
        mae = mean_absolute_error(valid_actual, valid_predicted)
        r2 = r2_score(valid_actual, valid_predicted)

        # Additional statistics
        residuals = valid_predicted - valid_actual
        mean_residual = np.mean(residuals)
        std_residual = np.std(residuals)
        max_error = np.max(np.abs(residuals))

        # Relative metrics
        mean_actual = np.mean(valid_actual)
        std_actual = np.std(valid_actual)
        relative_rmse = (rmse / mean_actual) * 100
        relative_mae = (mae / mean_actual) * 100

        print("\n" + "="*70)
        print("TRUE REVERSE VALIDATION RESULTS")
        print("(Using ONLY Virtual/Interpolated Points)")
        print("="*70)
        print(f"R²:                      {r2:.6f} ({r2*100:.4f}% variance explained)")
        print(f"RMSE:                    {rmse:.4f} µg/m³")
        print(f"MAE:                     {mae:.4f} µg/m³")
        print(f"Relative RMSE:           {relative_rmse:.2f}% of mean")
        print(f"Relative MAE:            {relative_mae:.2f}% of mean")
        print(f"Mean Residual (Bias):    {mean_residual:+.4f} µg/m³")
        print(f"Std of Residuals:        {std_residual:.4f} µg/m³")
        print(f"Max Absolute Error:      {max_error:.4f} µg/m³")
        print(f"Data Mean:               {mean_actual:.2f} µg/m³")
        print(f"Data Std:                {std_actual:.2f} µg/m³")
        print(f"Min Virtual→Coarse Dist: {self.min_neighbor_distance:.6f}°")
        print(f"Max Virtual→Coarse Dist: {self.max_neighbor_distance:.6f}°")
        print(f"Mean Virtual→Coarse Dist:{self.mean_neighbor_distance:.6f}°")
        print("="*70)

        # Interpretation
        print("\nINTERPRETATION:")
        if r2 > 0.99:
            print("✅ EXCELLENT: Virtual points preserve >99% of original information")
            print("   The interpolated points are extremely reliable and nearly perfect.")
        elif r2 > 0.95:
            print("✅ VERY GOOD: Virtual points preserve >95% of original information")
            print("   The interpolated points are highly reliable with minimal information loss.")
        elif r2 > 0.90:
            print("✅ GOOD: Virtual points preserve >90% of original information")
            print("   The interpolated points are reliable for regional analysis.")
        elif r2 > 0.85:
            print("✅ ACCEPTABLE: Virtual points preserve >85% of original information")
            print("   The interpolated points capture major spatial patterns adequately.")
        elif r2 > 0.80:
            print("⚠️  MODERATE: Virtual points preserve >80% of original information")
            print("   Some information loss; use with caution for local-scale analysis.")
        else:
            print("❌ WARNING: Significant information loss (R² < 0.80)")
            print("   Virtual points may not reliably represent fine-scale features.")

        if abs(mean_residual) < 0.01 * mean_actual:
            print("\n✅ NO SYSTEMATIC BIAS: Predictions are unbiased (<1% of mean).")
        else:
            bias_direction = "overestimation" if mean_residual > 0 else "underestimation"
            bias_pct = abs(mean_residual) / mean_actual * 100
            print(f"\n⚠️  BIAS DETECTED: {bias_direction.upper()} of {abs(mean_residual):.2f} µg/m³ ({bias_pct:.2f}% of mean).")

        # Error magnitude context
        error_to_variability = rmse / std_actual
        print(f"\n📊 RMSE is {error_to_variability:.2%} of the data's natural variability (std dev).")
        if error_to_variability < 0.15:
            print("   → Errors are small compared to natural variations: EXCELLENT")
        elif error_to_variability < 0.25:
            print("   → Errors are acceptable compared to natural variations: GOOD")
        elif error_to_variability < 0.35:
            print("   → Errors are moderate compared to natural variations: ACCEPTABLE")
        else:
            print("   → Errors are substantial compared to natural variations: CAUTION")

        # Store metrics
        self.results = {
            'r2': r2,
            'rmse': rmse,
            'mae': mae,
            'relative_rmse_pct': relative_rmse,
            'relative_mae_pct': relative_mae,
            'mean_residual': mean_residual,
            'std_residual': std_residual,
            'max_error': max_error,
            'n_valid_points': len(valid_actual),
            'n_total_points': len(actual_flat),
            'mean_actual': mean_actual,
            'std_actual': std_actual,
            'error_to_variability': error_to_variability,
            'n_virtual_points': len(self.virtual_indices),
            'n_original_points': len(self.original_indices),
            'min_neighbor_dist': self.min_neighbor_distance,
            'max_neighbor_dist': self.max_neighbor_distance,
            'mean_neighbor_dist': self.mean_neighbor_distance
        }

    def visualize_results(self, output_dir='results/plots/true_reverse_validation'):
        """Generate diagnostic plots."""
        os.makedirs(output_dir, exist_ok=True)
        print(f"\n--- Generating Visualizations ---")

        predicted_flat = self.predicted_coarse.ravel()
        actual_flat = self.actual_coarse.ravel()
        mask = (~np.isnan(actual_flat)) & (~np.isnan(predicted_flat))
        valid_actual = actual_flat[mask]
        valid_predicted = predicted_flat[mask]
        residuals = valid_predicted - valid_actual

        # 1. Scatter plot: Predicted vs Actual
        print("Creating scatter plot...")
        fig, ax = plt.subplots(figsize=(10, 10))

        # Sample for plotting if too many points
        if len(valid_actual) > 50000:
            sample_idx = np.random.choice(len(valid_actual), 50000, replace=False)
            plot_actual = valid_actual[sample_idx]
            plot_predicted = valid_predicted[sample_idx]
        else:
            plot_actual = valid_actual
            plot_predicted = valid_predicted

        # Density plot
        h = ax.hexbin(plot_actual, plot_predicted, gridsize=50, cmap='Blues', mincnt=1, bins='log')

        # Perfect prediction line
        ax.plot([valid_actual.min(), valid_actual.max()],
                [valid_actual.min(), valid_actual.max()],
                'r--', linewidth=2, label='Perfect Prediction')

        ax.set_xlabel('Actual Coarse Grid (µg/m³)', fontsize=12)
        ax.set_ylabel('Predicted from Virtual Points (µg/m³)', fontsize=12)
        ax.set_title(f'True Reverse Validation: Virtual Points→Coarse\nR² = {self.results["r2"]:.6f}, RMSE = {self.results["rmse"]:.2f}', fontsize=14)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        plt.colorbar(h, ax=ax, label='Point Density (log scale)')

        # Add stats text box
        textstr = f'R² = {self.results["r2"]:.4f}\nRMSE = {self.results["rmse"]:.2f} µg/m³\nMAE = {self.results["mae"]:.2f} µg/m³\nBias = {self.results["mean_residual"]:+.2f} µg/m³'
        props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
        ax.text(0.05, 0.95, textstr, transform=ax.transAxes, fontsize=10,
                verticalalignment='top', bbox=props)

        plt.tight_layout()
        plt.savefig(f'{output_dir}/scatter_predicted_vs_actual.png', dpi=300, bbox_inches='tight')
        plt.close()

        # 2. Residual histogram
        print("Creating residual histogram...")
        fig, ax = plt.subplots(figsize=(12, 6))

        ax.hist(residuals, bins=100, edgecolor='black', alpha=0.7, color='steelblue')
        ax.axvline(0, color='red', linestyle='--', linewidth=2, label='Zero Error')
        ax.axvline(np.mean(residuals), color='green', linestyle='--', linewidth=2,
                   label=f'Mean Residual = {np.mean(residuals):.2f} µg/m³')

        ax.set_xlabel('Residual (Predicted - Actual) [µg/m³]', fontsize=12)
        ax.set_ylabel('Frequency', fontsize=12)
        ax.set_title('Distribution of Prediction Errors\n(Virtual Points → Coarse Grid)', fontsize=14)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(f'{output_dir}/residual_histogram.png', dpi=300, bbox_inches='tight')
        plt.close()

        # 3. Spatial map of time-averaged errors
        print("Creating spatial error map...")
        # Average over time for each spatial point
        error_map = np.nanmean(self.predicted_coarse - self.actual_coarse, axis=0)
        abs_error_map = np.nanmean(np.abs(self.predicted_coarse - self.actual_coarse), axis=0)

        fig, axes = plt.subplots(2, 2, figsize=(16, 12))

        # Absolute error
        im1 = axes[0, 0].imshow(error_map, cmap='RdBu_r', origin='upper',
                                extent=[self.ds_orig.longitude.min(), self.ds_orig.longitude.max(),
                                       self.ds_orig.latitude.min(), self.ds_orig.latitude.max()],
                                vmin=-abs(error_map).max(), vmax=abs(error_map).max())
        axes[0, 0].set_xlabel('Longitude', fontsize=12)
        axes[0, 0].set_ylabel('Latitude', fontsize=12)
        axes[0, 0].set_title('Mean Signed Error (Predicted - Actual)', fontsize=14)
        plt.colorbar(im1, ax=axes[0, 0], label='Error (µg/m³)')

        # Mean absolute error
        im2 = axes[0, 1].imshow(abs_error_map, cmap='YlOrRd', origin='upper',
                                extent=[self.ds_orig.longitude.min(), self.ds_orig.longitude.max(),
                                       self.ds_orig.latitude.min(), self.ds_orig.latitude.max()])
        axes[0, 1].set_xlabel('Longitude', fontsize=12)
        axes[0, 1].set_ylabel('Latitude', fontsize=12)
        axes[0, 1].set_title('Mean Absolute Error', fontsize=14)
        plt.colorbar(im2, ax=axes[0, 1], label='|Error| (µg/m³)')

        # Relative error percentage
        relative_error_map = (error_map / np.nanmean(self.actual_coarse, axis=0)) * 100
        im3 = axes[1, 0].imshow(relative_error_map, cmap='RdBu_r', origin='upper',
                                extent=[self.ds_orig.longitude.min(), self.ds_orig.longitude.max(),
                                       self.ds_orig.latitude.min(), self.ds_orig.latitude.max()],
                                vmin=-15, vmax=15)
        axes[1, 0].set_xlabel('Longitude', fontsize=12)
        axes[1, 0].set_ylabel('Latitude', fontsize=12)
        axes[1, 0].set_title('Relative Error (%)', fontsize=14)
        plt.colorbar(im3, ax=axes[1, 0], label='Error (%)')

        # Std of error over time
        std_error_map = np.nanstd(self.predicted_coarse - self.actual_coarse, axis=0)
        im4 = axes[1, 1].imshow(std_error_map, cmap='YlOrRd', origin='upper',
                                extent=[self.ds_orig.longitude.min(), self.ds_orig.longitude.max(),
                                       self.ds_orig.latitude.min(), self.ds_orig.latitude.max()])
        axes[1, 1].set_xlabel('Longitude', fontsize=12)
        axes[1, 1].set_ylabel('Latitude', fontsize=12)
        axes[1, 1].set_title('Std Dev of Error (Temporal Variability)', fontsize=14)
        plt.colorbar(im4, ax=axes[1, 1], label='Std Error (µg/m³)')

        plt.tight_layout()
        plt.savefig(f'{output_dir}/spatial_error_maps.png', dpi=300, bbox_inches='tight')
        plt.close()

        # 4. Time series comparison for multiple points
        print("Creating time series comparison...")
        fig, axes = plt.subplots(2, 2, figsize=(16, 10))
        axes = axes.ravel()

        # Sample 4 different spatial locations
        sample_points = [
            (0, 0, "Northwest Corner"),
            (len(self.ds_orig.latitude)//2, len(self.ds_orig.longitude)//2, "Center"),
            (-1, -1, "Southeast Corner"),
            (len(self.ds_orig.latitude)//2, 0, "Western Edge")
        ]

        for idx, (lat_idx, lon_idx, location) in enumerate(sample_points):
            actual_ts = self.actual_coarse[:1000, lat_idx, lon_idx]
            predicted_ts = self.predicted_coarse[:1000, lat_idx, lon_idx]
            time_indices = np.arange(len(actual_ts))

            axes[idx].plot(time_indices, actual_ts, 'b-', alpha=0.7, linewidth=1, label='Actual')
            axes[idx].plot(time_indices, predicted_ts, 'r-', alpha=0.7, linewidth=1, label='Predicted')

            lat = self.ds_orig.latitude.values[lat_idx]
            lon = self.ds_orig.longitude.values[lon_idx]
            axes[idx].set_xlabel('Time Step', fontsize=10)
            axes[idx].set_ylabel('PM10 (µg/m³)', fontsize=10)
            axes[idx].set_title(f'{location}\n({lat:.2f}°N, {lon:.2f}°E)', fontsize=11)
            axes[idx].legend(fontsize=9)
            axes[idx].grid(True, alpha=0.3)

        plt.suptitle('Time Series Comparison at Different Locations (First 1000 steps)', fontsize=14)
        plt.tight_layout()
        plt.savefig(f'{output_dir}/timeseries_comparison.png', dpi=300, bbox_inches='tight')
        plt.close()

        print(f"Visualizations saved to {output_dir}/")

    def save_report(self, report_path='docs/true_reverse_validation_report.md'):
        """Save detailed report."""
        print(f"\n--- Saving Report to {report_path} ---")

        with open(report_path, 'w') as f:
            f.write("# True Reverse Validation Report\n\n")
            f.write("## Objective\n")
            f.write("Test whether the **virtual/interpolated points ONLY** (excluding original coarse grid points) ")
            f.write("can accurately reconstruct the original coarse grid data. This validates that the downscaled ")
            f.write("points contain meaningful information, not just copies of the original data.\n\n")

            f.write("## Methodology\n\n")
            n_orig  = self.results['n_original_points']
            n_virt  = self.results['n_virtual_points']
            n_fine  = n_orig + n_virt
            n_lat_c = len(self.ds_orig.latitude)
            n_lon_c = len(self.ds_orig.longitude)
            n_lat_f = len(self.ds_fine.latitude)
            n_lon_f = len(self.ds_fine.longitude)
            f.write("### Step 1: Forward Downscaling\n")
            f.write(f"- Original coarse grid: **{n_orig} points** "
                    f"({n_lat_c}×{n_lon_c})\n")
            f.write(f"- Downscaled fine grid: **{n_fine} points** "
                    f"({n_lat_f}×{n_lon_f}, 0.25° resolution)\n")
            f.write(f"- Virtual points created: **{n_virt} points**\n")
            f.write(f"- Method: Variable-K KNN with inverse distance weighting\n\n")

            f.write("### Step 2: True Reverse Prediction\n")
            f.write(f"- **Training data**: Only the {self.results['n_virtual_points']} virtual/interpolated points\n")
            f.write(f"- **Test data**: The {self.results['n_original_points']} original coarse grid points\n")
            f.write(f"- **Method**: K-Nearest Neighbors (k={self.k_neighbors}) with inverse distance weighting\n")
            f.write(f"- **Distance to nearest virtual point**: {self.results['min_neighbor_dist']:.6f}° to {self.results['max_neighbor_dist']:.6f}° (avg: {self.results['mean_neighbor_dist']:.6f}°)\n\n")

            f.write("### Step 3: Comparison\n")
            time_dim  = 'valid_time' if 'valid_time' in self.ds_orig.dims else 'time'
            n_steps   = self.ds_orig.dims[time_dim]
            f.write("- Compare predictions from virtual points vs actual original coarse grid values\n")
            f.write(f"- Analyzed across all {n_steps} time steps\n\n")

            f.write("## Results\n\n")
            f.write("### Performance Metrics\n")
            f.write("| Metric | Value | Interpretation |\n")
            f.write("| --- | --- | --- |\n")
            f.write(f"| **R² (Coefficient of Determination)** | **{self.results['r2']:.6f}** | {self.results['r2']*100:.4f}% of variance explained |\n")
            f.write(f"| **RMSE (Root Mean Square Error)** | {self.results['rmse']:.4f} µg/m³ | {self.results['relative_rmse_pct']:.2f}% of mean |\n")
            f.write(f"| **MAE (Mean Absolute Error)** | {self.results['mae']:.4f} µg/m³ | {self.results['relative_mae_pct']:.2f}% of mean |\n")
            f.write(f"| **Mean Bias** | {self.results['mean_residual']:+.4f} µg/m³ | Systematic error |\n")
            f.write(f"| **Std of Residuals** | {self.results['std_residual']:.4f} µg/m³ | Random error magnitude |\n")
            f.write(f"| **Max Absolute Error** | {self.results['max_error']:.4f} µg/m³ | Worst-case error |\n")
            f.write(f"| **Data Mean** | {self.results['mean_actual']:.2f} µg/m³ | Average PM10 concentration |\n")
            f.write(f"| **Data Std Dev** | {self.results['std_actual']:.2f} µg/m³ | Natural variability |\n")
            f.write(f"| **RMSE / Std Dev** | {self.results['error_to_variability']:.2%} | Error relative to variability |\n\n")

            f.write("### Data Coverage\n")
            f.write(f"- Valid points analyzed: **{self.results['n_valid_points']:,}** / {self.results['n_total_points']:,}\n")
            f.write(f"- Coverage: **{100*self.results['n_valid_points']/self.results['n_total_points']:.2f}%**\n\n")

            f.write("## Interpretation\n\n")

            r2 = self.results['r2']
            f.write("### Overall Quality\n")
            if r2 > 0.99:
                verdict = "✅ **EXCELLENT**"
                desc = "The virtual/interpolated points preserve >99% of the original information. The downscaling is highly invertible and the virtual points are extremely reliable."
            elif r2 > 0.95:
                verdict = "✅ **VERY GOOD**"
                desc = "The virtual points preserve >95% of the original information, demonstrating minimal information loss in the downscaling process."
            elif r2 > 0.90:
                verdict = "✅ **GOOD**"
                desc = "The virtual points preserve >90% of the original information. The interpolation is reliable for regional analysis."
            elif r2 > 0.85:
                verdict = "✅ **ACCEPTABLE**"
                desc = "The virtual points preserve >85% of the original information, capturing major spatial patterns adequately."
            elif r2 > 0.80:
                verdict = "⚠️ **MODERATE**"
                desc = "Some information loss is present (R² > 0.80). Use with caution for local-scale analysis."
            else:
                verdict = "❌ **WARNING**"
                desc = "Significant information loss detected (R² < 0.80). Virtual points may not reliably represent fine-scale features."

            f.write(f"{verdict}: {desc}\n\n")

            # Bias assessment
            f.write("### Systematic Bias\n")
            bias = self.results['mean_residual']
            mean_val = self.results['mean_actual']
            if abs(bias) < 0.01 * mean_val:
                f.write(f"✅ **No significant bias detected** (|bias| < 1% of mean). Predictions are unbiased.\n\n")
            else:
                direction = "overestimation" if bias > 0 else "underestimation"
                bias_pct = abs(bias) / mean_val * 100
                f.write(f"⚠️ **Bias detected**: Systematic {direction} of {abs(bias):.2f} µg/m³ ({bias_pct:.2f}% of mean).\n\n")

            # Error context
            f.write("### Error Magnitude Context\n")
            error_ratio = self.results['error_to_variability']
            f.write(f"The RMSE is **{error_ratio:.2%}** of the data's natural variability (standard deviation).\n\n")
            if error_ratio < 0.15:
                f.write("✅ **EXCELLENT**: Errors are much smaller than natural variations in the data.\n\n")
            elif error_ratio < 0.25:
                f.write("✅ **GOOD**: Errors are acceptably small compared to natural variations.\n\n")
            elif error_ratio < 0.35:
                f.write("✅ **ACCEPTABLE**: Errors are moderate compared to natural variations.\n\n")
            else:
                f.write("⚠️ **CAUTION**: Errors are substantial compared to natural variations.\n\n")

            f.write("## Conclusion\n\n")
            f.write(f"This true reverse validation demonstrates that the **virtual/interpolated points alone** ")
            f.write(f"can reconstruct **{r2*100:.2f}%** of the original coarse grid variance. ")

            if r2 > 0.95:
                f.write("This exceptional performance indicates that the KNN downscaling method creates highly ")
                f.write("meaningful interpolated points that preserve nearly all original information. ")
                f.write("The downscaled grid is scientifically reliable for both regional and local-scale analysis.\n\n")
            elif r2 > 0.85:
                f.write("This strong performance indicates that the KNN downscaling method creates reliable ")
                f.write("interpolated points that preserve the essential spatial structure. ")
                f.write("The downscaled grid is suitable for regional analysis and most practical applications.\n\n")
            else:
                f.write("This moderate performance suggests that while the interpolated points capture broad ")
                f.write("spatial trends, some fine-scale information is lost. The downscaled grid should be used ")
                f.write("with appropriate caution, particularly for local-scale predictions.\n\n")

            f.write("### Key Findings:\n")
            f.write(f"1. **Information Preservation**: {r2*100:.2f}% of variance explained by virtual points\n")
            f.write(f"2. **Prediction Accuracy**: RMSE of {self.results['rmse']:.2f} µg/m³ ({self.results['relative_rmse_pct']:.2f}% of mean)\n")
            f.write(f"3. **Error Magnitude**: {error_ratio:.1%} of natural data variability\n")
            bias_status = "unbiased" if abs(bias) < 0.01 * mean_val else f"small bias ({abs(bias):.2f} µg/m³)"
            f.write(f"4. **Systematic Errors**: {bias_status}\n\n")

            f.write("### Recommendation:\n")
            if r2 > 0.90:
                f.write("✅ **The KNN downscaling is verified and validated.** The virtual points are scientifically sound ")
                f.write("and can be trusted for analysis at the target 0.25° resolution.\n")
            elif r2 > 0.80:
                f.write("✅ **The KNN downscaling is acceptable.** The virtual points are suitable for regional analysis, ")
                f.write("though users should be aware of the inherent smoothing in the interpolation.\n")
            else:
                f.write("⚠️ **Use with caution.** While the downscaling captures broad trends, significant information ")
                f.write("loss suggests that predictions at the finest scale may not be fully reliable.\n")

        print("Report saved successfully.")


if __name__ == "__main__":
    import os
    validator = TrueReverseValidator(
        original_file='data/p90_threshold SAUDI/pm10_masked_p90_threshold.nc',
        downscaled_file='results/data/pm10_variable_k_downscaled_025.nc',
        coarse_var='pm10_p90',
        fine_var='pm10_p90_downscaled',
        coarse_units_factor=1e9,
    )

    validator.load_data()
    validator.identify_virtual_points()
    validator.reverse_predict_from_virtual_only()
    validator.calculate_metrics()
    validator.visualize_results()
    os.makedirs('docs', exist_ok=True)
    validator.save_report('docs/true_reverse_validation_report.md')

    print("\n✅ True reverse validation complete!")
    print(f"\n📊 FINAL VERDICT: R² = {validator.results['r2']:.6f}")
