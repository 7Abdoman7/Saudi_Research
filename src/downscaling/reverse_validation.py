import xarray as xr
import numpy as np
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import matplotlib.pyplot as plt
import os

class ReverseValidator:
    """
    Reverse validation: Use fine grid to predict back to coarse grid.
    This tests if the downscaled 'virtual' points preserve the original information.

    Parameters
    ----------
    original_file   : str  Path to the original coarse-resolution NetCDF.
    downscaled_file : str  Path to the downscaled fine-resolution NetCDF.
    coarse_var      : str  Variable name in the original file.
    fine_var        : str  Variable name in the downscaled file.
    coarse_units_factor : float  Multiplier applied to coarse data (e.g. 1e9 for kg→µg/m³).
    k_neighbors     : int  Neighbours used in the reverse IDW prediction.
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

    def reverse_predict(self):
        """
        Use fine grid (source) to predict coarse grid (target).
        This is the REVERSE of the original downscaling.
        """
        print("\n--- Reverse Prediction: Fine → Coarse ---")

        # Fine grid coordinates (source/training data)
        fine_lats, fine_lons = np.meshgrid(
            self.ds_fine.latitude.values,
            self.ds_fine.longitude.values,
            indexing='ij'
        )
        X_fine = np.column_stack((fine_lats.ravel(), fine_lons.ravel()))

        # Original coarse grid coordinates (target/test data)
        coarse_lats, coarse_lons = np.meshgrid(
            self.ds_orig.latitude.values,
            self.ds_orig.longitude.values,
            indexing='ij'
        )
        X_coarse = np.column_stack((coarse_lats.ravel(), coarse_lons.ravel()))

        print(f"Training on {X_fine.shape[0]} fine points")
        print(f"Predicting {X_coarse.shape[0]} coarse points")

        # Find k nearest neighbors from fine grid for each coarse point
        nn = NearestNeighbors(n_neighbors=self.k_neighbors, algorithm='auto')
        nn.fit(X_fine)
        distances, indices = nn.kneighbors(X_coarse)

        print(f"Computing distances and weights...")
        print(f"Max distance to nearest neighbor: {distances[:, 0].max():.4f} degrees")
        print(f"Mean distance to nearest neighbor: {distances[:, 0].mean():.4f} degrees")

        # Inverse distance weights
        epsilon = 1e-10
        weights = 1.0 / (distances + epsilon)
        weights /= weights.sum(axis=1)[:, np.newaxis]

        fine_data_flat = self.ds_fine[self.fine_var].values.reshape(
            self.ds_fine.dims['valid_time'], -1
        )
        orig_data_flat = self.ds_orig[self.coarse_var].values.reshape(
            self.ds_orig.dims['valid_time'], -1
        )

        n_times = fine_data_flat.shape[0]
        n_coarse_points = X_coarse.shape[0]

        print(f"Vectorizing prediction for {n_times} time steps...")

        # Gather values from fine grid using neighbor indices
        # Shape: (Time, CoarsePoints, K)
        gathered_vals = fine_data_flat[:, indices]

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
        relative_rmse = (rmse / mean_actual) * 100
        relative_mae = (mae / mean_actual) * 100

        print("\n" + "="*60)
        print("REVERSE VALIDATION RESULTS")
        print("="*60)
        print(f"RMSE:                {rmse:.4f} µg/m³")
        print(f"MAE:                 {mae:.4f} µg/m³")
        print(f"R²:                  {r2:.6f}")
        print(f"Relative RMSE:       {relative_rmse:.2f}%")
        print(f"Relative MAE:        {relative_mae:.2f}%")
        print(f"Mean Residual (Bias):{mean_residual:.4f} µg/m³")
        print(f"Std Residual:        {std_residual:.4f} µg/m³")
        print(f"Max Absolute Error:  {max_error:.4f} µg/m³")
        print("="*60)

        # Interpretation
        print("\nINTERPRETATION:")
        if r2 > 0.99:
            print("✅ EXCELLENT: Virtual points preserve >99% of original information")
        elif r2 > 0.95:
            print("✅ VERY GOOD: Virtual points preserve >95% of original information")
        elif r2 > 0.90:
            print("✅ GOOD: Virtual points preserve >90% of original information")
        elif r2 > 0.80:
            print("⚠️  ACCEPTABLE: Some information loss, but spatial patterns preserved")
        else:
            print("❌ WARNING: Significant information loss in downscaling")

        if abs(mean_residual) < 0.01 * mean_actual:
            print("✅ NO BIAS: Predictions are unbiased")
        else:
            bias_direction = "positive (overestimating)" if mean_residual > 0 else "negative (underestimating)"
            print(f"⚠️  BIAS DETECTED: {abs(mean_residual):.2f} µg/m³ {bias_direction}")

        # Store metrics
        self.results = {
            'rmse': rmse,
            'mae': mae,
            'r2': r2,
            'relative_rmse_pct': relative_rmse,
            'relative_mae_pct': relative_mae,
            'mean_residual': mean_residual,
            'std_residual': std_residual,
            'max_error': max_error,
            'n_valid_points': len(valid_actual),
            'n_total_points': len(actual_flat)
        }

    def visualize_results(self, output_dir='results/plots/reverse_validation'):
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
        ax.set_ylabel('Predicted from Fine Grid (µg/m³)', fontsize=12)
        ax.set_title(f'Reverse Validation: Fine→Coarse Prediction\nR² = {self.results["r2"]:.6f}', fontsize=14)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        plt.colorbar(h, ax=ax, label='Point Density (log scale)')

        plt.tight_layout()
        plt.savefig(f'{output_dir}/scatter_predicted_vs_actual.png', dpi=300, bbox_inches='tight')
        plt.close()

        # 2. Residual histogram
        print("Creating residual histogram...")
        fig, ax = plt.subplots(figsize=(12, 6))

        ax.hist(residuals, bins=100, edgecolor='black', alpha=0.7)
        ax.axvline(0, color='red', linestyle='--', linewidth=2, label='Zero Error')
        ax.axvline(np.mean(residuals), color='green', linestyle='--', linewidth=2,
                   label=f'Mean Residual = {np.mean(residuals):.2f}')

        ax.set_xlabel('Residual (Predicted - Actual) [µg/m³]', fontsize=12)
        ax.set_ylabel('Frequency', fontsize=12)
        ax.set_title('Distribution of Prediction Errors', fontsize=14)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(f'{output_dir}/residual_histogram.png', dpi=300, bbox_inches='tight')
        plt.close()

        # 3. Spatial map of time-averaged errors
        print("Creating spatial error map...")
        # Average over time for each spatial point
        error_map = np.mean(self.predicted_coarse - self.actual_coarse, axis=0)

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

        # Absolute error
        im1 = ax1.imshow(error_map, cmap='RdBu_r', origin='upper',
                         extent=[self.ds_orig.longitude.min(), self.ds_orig.longitude.max(),
                                self.ds_orig.latitude.min(), self.ds_orig.latitude.max()])
        ax1.set_xlabel('Longitude', fontsize=12)
        ax1.set_ylabel('Latitude', fontsize=12)
        ax1.set_title('Mean Error (Predicted - Actual)', fontsize=14)
        plt.colorbar(im1, ax=ax1, label='Error (µg/m³)')

        # Relative error percentage
        relative_error_map = (error_map / np.mean(self.actual_coarse, axis=0)) * 100
        im2 = ax2.imshow(relative_error_map, cmap='RdBu_r', origin='upper',
                         extent=[self.ds_orig.longitude.min(), self.ds_orig.longitude.max(),
                                self.ds_orig.latitude.min(), self.ds_orig.latitude.max()],
                         vmin=-10, vmax=10)
        ax2.set_xlabel('Longitude', fontsize=12)
        ax2.set_ylabel('Latitude', fontsize=12)
        ax2.set_title('Relative Error (%)', fontsize=14)
        plt.colorbar(im2, ax=ax2, label='Error (%)')

        plt.tight_layout()
        plt.savefig(f'{output_dir}/spatial_error_map.png', dpi=300, bbox_inches='tight')
        plt.close()

        # 4. Time series comparison for a sample point
        print("Creating time series comparison...")
        # Pick a point near the middle
        mid_lat_idx = len(self.ds_orig.latitude) // 2
        mid_lon_idx = len(self.ds_orig.longitude) // 2

        actual_ts = self.actual_coarse[:1000, mid_lat_idx, mid_lon_idx]
        predicted_ts = self.predicted_coarse[:1000, mid_lat_idx, mid_lon_idx]

        fig, ax = plt.subplots(figsize=(14, 6))
        time_indices = np.arange(len(actual_ts))

        ax.plot(time_indices, actual_ts, 'b-', alpha=0.6, linewidth=1, label='Actual (Original)')
        ax.plot(time_indices, predicted_ts, 'r-', alpha=0.6, linewidth=1, label='Predicted (from Fine Grid)')

        ax.set_xlabel('Time Step', fontsize=12)
        ax.set_ylabel('PM10 (µg/m³)', fontsize=12)
        ax.set_title(f'Time Series Comparison at Grid Point ({self.ds_orig.latitude.values[mid_lat_idx]:.2f}°, {self.ds_orig.longitude.values[mid_lon_idx]:.2f}°)', fontsize=14)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(f'{output_dir}/timeseries_comparison.png', dpi=300, bbox_inches='tight')
        plt.close()

        print(f"Visualizations saved to {output_dir}/")

    def save_report(self, report_path='docs/reverse_validation_report.md'):
        """Save detailed report."""
        print(f"\n--- Saving Report to {report_path} ---")

        with open(report_path, 'w') as f:
            f.write("# Reverse Validation Report\n\n")
            f.write("## Objective\n")
            f.write("Test whether the downscaled fine grid (virtual points) can accurately reconstruct the original coarse grid data.\n\n")

            f.write("## Methodology\n")
            f.write(f"1. **Forward Downscaling**: Original coarse grid (84 points) → Fine grid (646 points) using KNN\n")
            f.write(f"2. **Reverse Prediction**: Fine grid (646 points) → Predicted coarse grid (84 points) using KNN (k={self.k_neighbors})\n")
            f.write(f"3. **Comparison**: Predicted coarse grid vs Actual original coarse grid\n\n")

            f.write("## Results\n\n")
            f.write("### Metrics\n")
            f.write("| Metric | Value | Interpretation |\n")
            f.write("| --- | --- | --- |\n")
            f.write(f"| **R²** | **{self.results['r2']:.6f}** | Proportion of variance preserved |\n")
            f.write(f"| **RMSE** | {self.results['rmse']:.4f} µg/m³ | Root Mean Square Error |\n")
            f.write(f"| **MAE** | {self.results['mae']:.4f} µg/m³ | Mean Absolute Error |\n")
            f.write(f"| **Relative RMSE** | {self.results['relative_rmse_pct']:.2f}% | RMSE as % of mean |\n")
            f.write(f"| **Relative MAE** | {self.results['relative_mae_pct']:.2f}% | MAE as % of mean |\n")
            f.write(f"| **Mean Bias** | {self.results['mean_residual']:.4f} µg/m³ | Systematic over/under-estimation |\n")
            f.write(f"| **Std of Residuals** | {self.results['std_residual']:.4f} µg/m³ | Random error magnitude |\n")
            f.write(f"| **Max Error** | {self.results['max_error']:.4f} µg/m³ | Worst-case error |\n")
            f.write(f"| **Valid Points** | {self.results['n_valid_points']:,} / {self.results['n_total_points']:,} | Data coverage |\n\n")

            f.write("### Interpretation\n")
            r2 = self.results['r2']
            if r2 > 0.99:
                verdict = "✅ **EXCELLENT** - Virtual points preserve >99% of original information. Downscaling is highly invertible."
            elif r2 > 0.95:
                verdict = "✅ **VERY GOOD** - Virtual points preserve >95% of original information. Minimal information loss."
            elif r2 > 0.90:
                verdict = "✅ **GOOD** - Virtual points preserve >90% of original information. Acceptable for most applications."
            elif r2 > 0.80:
                verdict = "⚠️ **ACCEPTABLE** - Some information loss, but spatial patterns are preserved."
            else:
                verdict = "❌ **WARNING** - Significant information loss in the downscaling process."

            f.write(f"{verdict}\n\n")

            bias = self.results['mean_residual']
            mean_val = np.nanmean(self.actual_coarse)
            if abs(bias) < 0.01 * mean_val:
                bias_verdict = "✅ **Unbiased** - No systematic over/under-estimation."
            else:
                direction = "overestimation" if bias > 0 else "underestimation"
                bias_verdict = f"⚠️ **Bias detected** - Systematic {direction} of {abs(bias):.2f} µg/m³."

            f.write(f"{bias_verdict}\n\n")

            f.write("## Conclusion\n")
            f.write(f"The reverse validation demonstrates that the downscaling process achieves an R² of {r2:.4f}, ")
            f.write("meaning that the virtual fine-grid points can reconstruct ")
            f.write(f"{r2*100:.2f}% of the original coarse-grid variance. ")

            if r2 > 0.95:
                f.write("This indicates that the KNN downscaling method is highly reliable and preserves the original information with minimal loss.\n")
            elif r2 > 0.85:
                f.write("This indicates that the KNN downscaling method is reliable for regional analysis, though some smoothing occurs.\n")
            else:
                f.write("This suggests that the virtual points introduce some smoothing and should be used with caution for local-scale analysis.\n")

        print("Report saved successfully.")


if __name__ == "__main__":
    import os
    validator = ReverseValidator(
        original_file='data/p90_threshold SAUDI/pm10_masked_p90_threshold.nc',
        downscaled_file='results/data/pm10_variable_k_downscaled_025.nc',
        coarse_var='pm10_p90',
        fine_var='pm10_p90_downscaled',
        coarse_units_factor=1e9,
    )

    validator.load_data()
    validator.reverse_predict()
    validator.calculate_metrics()
    validator.visualize_results()
    os.makedirs('docs', exist_ok=True)
    validator.save_report('docs/reverse_validation_report.md')

    print("\n✅ Reverse validation complete!")
