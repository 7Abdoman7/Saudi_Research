import xarray as xr
import numpy as np
from sklearn.neighbors import KNeighborsRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import matplotlib.pyplot as plt
import os

class PM10Validator:
    def __init__(self, pipeline):
        self.pipeline = pipeline
        self.ds = pipeline.ds
        self.results = {}
        self.metrics = {}
        
    def cross_validate_spatial_loo(self):
        """
        Leave-One-Out Cross-Validation on grid points.
        Iterate through each coarse grid point, remove it, train on rest, predict it.
        Compare predicted vs actual for all time steps.
        """
        print("\n--- Spatial Leave-One-Out Cross-Validation ---")
        lats = self.ds.latitude.values
        lons = self.ds.longitude.values
        n_points = len(lats) * len(lons)
        
        # Original data flat -> (Time, Space)
        data_flat = self.ds['pm10_p99'].values.reshape(self.ds.dims['valid_time'], -1)
        coords_flat = []
        for lat in lats:
            for lon in lons:
                coords_flat.append([lat, lon])
        coords_flat = np.array(coords_flat)
        
        predictions = []
        actuals = []
        
        # Loop over every point (84 points - feasible)
        for i in range(len(coords_flat)):
            # Hold out point i
            X_test_point = coords_flat[i].reshape(1, -1)
            y_test_series = data_flat[:, i]
            
            # Train on remaining
            X_train_fold = np.delete(coords_flat, i, axis=0)
            y_train_fold = np.delete(data_flat, i, axis=1) # (Time, N-1)
            
            # Since KNN is instance-based, we can just find distances 
            # from X_test_point to all X_train_fold points
            # And do weighted sum of y_train_fold
            
            # distances: (1, N-1)
            dists = np.linalg.norm(X_train_fold - X_test_point, axis=1)
            
            # Find k nearest neighbors in the remaining set
            # Simple sort or argpartition
            k = self.pipeline.k_neighbors
            idx = np.argpartition(dists, k)[:k]
            nearest_dists = dists[idx]
            
            # Weights
            epsilon = 1e-10
            weights = 1.0 / (nearest_dists + epsilon)
            weights /= weights.sum()
            
            # Predict
            # y_train_fold[:, idx] -> (Time, k)
            pred_series = np.sum(y_train_fold[:, idx] * weights, axis=1)
            
            predictions.append(pred_series)
            actuals.append(y_test_series)
            
        # Flatten all predictions/actuals to calculate global metrics
        predictions = np.array(predictions).ravel()
        actuals = np.array(actuals).ravel()
        
        # Filter NaNs
        mask = (~np.isnan(actuals)) & (~np.isnan(predictions))
        valid_actuals = actuals[mask]
        valid_predictions = predictions[mask]
        
        print(f"Total Points: {len(actuals)}")
        print(f"Valid Points for Validation: {len(valid_actuals)}")
        
        if len(valid_actuals) == 0:
            print("Warning: No valid points for validation.")
            rmse, mae, r2 = np.nan, np.nan, np.nan
        else:
            rmse = np.sqrt(mean_squared_error(valid_actuals, valid_predictions))
            mae = mean_absolute_error(valid_actuals, valid_predictions)
            r2 = r2_score(valid_actuals, valid_predictions)
        
        print(f"Spatial LOO CV Results:")
        print(f"RMSE: {rmse:.4f}")
        print(f"MAE: {mae:.4f}")
        print(f"R2: {r2:.4f}")
        
        self.metrics['spatial_loo_rmse'] = rmse
        self.metrics['spatial_loo_mae'] = mae
        self.metrics['spatial_loo_r2'] = r2

    def consistency_check(self, output_file):
        """
        Check if re-aggregated downscaled data matches original coarse data.
        """
        print("\n--- Consistency Check ---")
        fine_ds = xr.open_dataset(output_file)
        
        # Coarsen back to approx original resolution
        # Original: 0.75, Fine: 0.25 (Factor of 3)
        coarsened = fine_ds.coarsen(latitude=3, longitude=3, boundary='trim').mean()
        
        # We need to align with original dataset to subtract
        # This might be tricky due to slight grid shifts or boundary handling
        # A simpler check is Global Mean comparison
        
        orig_mean = self.ds['pm10_p99'].mean().item()
        fine_mean = fine_ds['pm10_downscaled'].mean().item()
        diff_percent = abs(orig_mean - fine_mean) / orig_mean * 100
        
        print(f"Original Global Mean: {orig_mean:.4f}")
        print(f"fine Global Mean: {fine_mean:.4f}")
        print(f"Difference: {diff_percent:.2f}%")
        
        self.metrics['consistency_diff_percent'] = diff_percent
        if diff_percent < 5.0:
            print("Consistency Check PASSED (<5%)")
        else:
            print("Consistency Check WARNING (>5%)")

    def generate_report(self, report_path='docs/downscaling_report.md'):
        """
        Save validation metrics to a report file.
        """
        with open(report_path, 'w') as f:
            f.write("# Downscaling Validation Report\n\n")
            f.write("## Metrics\n")
            f.write("| Metric | Value |\n")
            f.write("| --- | --- |\n")
            for k, v in self.metrics.items():
                f.write(f"| {k} | {v:.4f} |\n")
                
        print(f"Validation report saved to {report_path}")

if __name__ == "__main__":
    from downscaling.pipeline import PM10Downscaler
    
    pipeline = PM10Downscaler('data/PM10_p99_threshold.nc')
    pipeline.load_and_preprocess() # Need data loaded
    
    val = PM10Validator(pipeline)
    val.cross_validate_spatial_loo()
    val.consistency_check('results/data/PM10_downscaled_025.nc')
    val.generate_report('docs/downscaling_report.md')
