import os
import sys

# Add src to path
sys.path.append(os.path.abspath('src'))

from downscaling.pipeline import PM10Downscaler

def compare_k_approaches():
    input_file = 'data/p90_threshold SAUDI/pm10_masked_p90_threshold.nc'
    
    if not os.path.exists(input_file):
        print(f"Error: Input file {input_file} not found.")
        return

    print("Initializing PM10Downscaler...")
    d = PM10Downscaler(input_file=input_file, variable_name='pm10_p90')
    d.load_and_preprocess()
    d.generate_fine_grid()

    # 1. Evaluate with Fixed K (k=5)
    print("\n--- Evaluating Fixed K (k=5) ---")
    fixed_metrics = d.evaluate(use_variable_k=False)

    # 2. Optimize Local K and Evaluate
    print("\n--- Optimizing Local K and Evaluating ---")
    d.optimize_k_locally(subsample_times=1000)
    variable_metrics = d.evaluate(use_variable_k=True)

    # Summary
    print("\n" + "="*40)
    print("COMPARISON SUMMARY")
    print("="*40)
    print(f"{'Metric':<15} | {'Fixed K':>10} | {'Variable K':>10} | {'Improvement':>10}")
    print("-" * 55)
    
    r2_diff = variable_metrics['r2'] - fixed_metrics['r2']
    r2_pct = (r2_diff / fixed_metrics['r2']) * 100 if fixed_metrics['r2'] != 0 else 0
    print(f"{'R²':<15} | {fixed_metrics['r2']:>10.4f} | {variable_metrics['r2']:>10.4f} | {r2_diff:>+10.4f} ({r2_pct:>+5.1f}%)")
    
    rmse_diff = variable_metrics['rmse'] - fixed_metrics['rmse']
    rmse_pct = (rmse_diff / fixed_metrics['rmse']) * 100
    print(f"{'RMSE':<15} | {fixed_metrics['rmse']:>10.4f} | {variable_metrics['rmse']:>10.4f} | {rmse_diff:>+10.4f} ({rmse_pct:>+5.1f}%)")
    print("="*40)

    # Save the downscaled results with variable K
    output_path = 'results/data/pm10_variable_k_downscaled_025.nc'
    os.makedirs('results/data', exist_ok=True)
    print(f"\nPerforming full prediction with Variable K...")
    d.train_and_predict(use_variable_k=True)
    d.postprocess_and_save(output_path)

if __name__ == "__main__":
    compare_k_approaches()
