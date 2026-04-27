"""
Compare fixed-K vs variable-K IDW downscaling on PM10.

Runs PM10Downscaler with both strategies, reports LOO CV metrics, and saves
the variable-K downscaled file used by the reverse validation scripts.
"""
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.downscaling.pipeline import PM10Downscaler

INPUT_FILE  = 'data/p90_threshold SAUDI/pm10_masked_p90_threshold.nc'
OUTPUT_PATH = 'results/data/pm10_variable_k_downscaled_025.nc'


def compare_k_approaches():
    if not os.path.exists(INPUT_FILE):
        print(f"Error: input file not found: {INPUT_FILE}")
        return

    print("Initialising PM10Downscaler...")
    d = PM10Downscaler(input_file=INPUT_FILE, variable_name='pm10_p90')
    d.load_and_preprocess()
    d.generate_fine_grid()

    # ── Fixed K (k=5) ──────────────────────────────────────────────────────
    print("\n--- Evaluating Fixed K (k=5) ---")
    fixed_metrics = d.evaluate(use_variable_k=False)

    # ── Variable K (LOO-optimised per coarse point) ─────────────────────────
    print("\n--- Optimising local K and evaluating ---")
    d.optimize_k_locally(subsample_times=1000)
    variable_metrics = d.evaluate(use_variable_k=True)

    # ── Summary table ───────────────────────────────────────────────────────
    print("\n" + "=" * 55)
    print("COMPARISON SUMMARY")
    print("=" * 55)
    print(f"{'Metric':<15} | {'Fixed K':>10} | {'Variable K':>10} | {'Delta':>10}")
    print("-" * 55)

    for key, label in [('r2', 'R²'), ('rmse', 'RMSE')]:
        fv = fixed_metrics[key]
        vv = variable_metrics[key]
        delta = vv - fv
        pct   = delta / (abs(fv) + 1e-9) * 100
        print(f"{label:<15} | {fv:>10.4f} | {vv:>10.4f} | {delta:>+10.4f} ({pct:>+.1f}%)")

    print("=" * 55)

    # ── Full prediction with variable K → save file ─────────────────────────
    os.makedirs('results/data', exist_ok=True)
    print(f"\nRunning full variable-K prediction → {OUTPUT_PATH}")
    d.train_and_predict(use_variable_k=True)
    d.postprocess_and_save(OUTPUT_PATH)
    print("Done.")


if __name__ == "__main__":
    compare_k_approaches()
