# Downscaling Technical Report — Variable-K KNN-IDW & RFSI Pipeline

## 1. Executive Summary

Spatial downscaling of 7 ERA5 atmospheric variables from coarse (~1°) to 0.25° resolution over the Eastern Arabian Peninsula and Gulf region, covering 22 years of 3-hourly dust-storm observations (2003–2024, 64,288 timesteps).

Two complementary methods are implemented and validated:

| Method | Class / Function | Output | Best For |
|--------|-----------------|--------|----------|
| **Variable-K KNN-IDW** | `run_all_features_knn` | `all_features_fine_025.nc` | LSTM input (all 7 features) |
| **RFSI** | `MultiFeatureDownscaler` | per-variable NetCDF | Physical analysis, PM10 attribution |

**Validation summary**:
- Per-feature spatial LOO-CV (held-out timesteps, zero overlap with K-optimisation sample)
- RFSI vs pure IDW baseline comparison
- True Reverse Validation: virtual-point information content R² ≈ 0.90 (PM10, earlier run)

---

## 2. Problem Statement

| | Coarse grid | Fine grid (target) |
|-|-------------|-------------------|
| Resolution | ~1° | 0.25° |
| Points | see runtime output | see runtime output |
| Spacing | ~110 km | ~28 km |

At coarse resolution, metropolitan clusters, industrial zones, and coastal–inland gradients are merged into single cells. Downscaling to 0.25° enables city-level analysis without additional observations.

---

## 3. Input Data — 7 Features

All files in `data/p90_threshold SAUDI/`. Only P90-threshold (dust-storm) events retained; sub-threshold values masked.

| Feature | Variable | Unit |
|---------|----------|------|
| PM10 | `pm10_p90` | kg/m³ → µg/m³ (×1e9) |
| PM2.5 | `pm2p5_p90` | kg/m³ → µg/m³ (×1e9) |
| 2 m temperature | `t2m_p90` | K |
| Relative humidity | `relative_humidity_p90` | % |
| 10 m wind speed | `wind_speed_p90` | m/s |
| 10 m wind direction | `wind_direction_p90` | ° |
| Total precipitation | `total_precipitation_p90` | m |

---

## 4. Method 1 — Variable-K KNN-IDW

### Algorithm

$$\hat{y}(\mathbf{x}^*) = \frac{\sum_{i=1}^{k} w_i \cdot y(\mathbf{x}_i)}{\sum_{i=1}^{k} w_i}, \qquad w_i = \frac{1}{d(\mathbf{x}^*, \mathbf{x}_i) + 10^{-10}}$$

K is optimised per coarse point via spatial LOO-CV (k ∈ [3, 12]); the weight matrix is built once and applied to all 7 features.

### Evaluation Design

Two independent random samples ensure unbiased metrics:

| Sample | Seed | Size | Purpose |
|--------|------|------|---------|
| `t_sub` | 42 | 500 timesteps | K optimisation |
| `t_eval` | 43 | 500 timesteps (from remainder) | LOO-CV metric computation |

Using the same sample for both would give optimistically biased R²/RMSE because K was selected to minimise error on exactly those steps (Roberts et al. 2017).

### Per-Feature Reliability Table

> Update after running `python3 src/downscaling/pipeline.py`.

| Feature | Unit | R² | RMSE | nRMSE% | MAE | Bias |
|---------|------|----|------|---------|-----|------|
| pm10 | µg/m³ | — | — | — | — | — |
| pm25 | µg/m³ | — | — | — | — | — |
| t2m | K | — | — | — | — | — |
| rh | % | — | — | — | — | — |
| ws | m/s | — | — | — | — | — |
| wd | ° ⚠ | — | — | — | — | — |
| tp | mm | — | — | — | — | — |

Thresholds: R² > 0.85 acceptable / > 0.90 good. nRMSE < 15% acceptable / < 10% good. |Bias| < 1% of mean → no systematic error.

---

## 5. Method 2 — RFSI

Feature matrix per training sample:

```
X = [lat, lon,                                     # 2 location
     t2m_p90, relative_humidity_p90,               # 2 met
     wind_speed_p90, wind_direction_p90,            # 2 met
     PM10_nn1..k  (LOO — self excluded),            # k spatial obs
     dist_nn1..k]                                   # k distances
y = PM10 at that coarse point
```

Training: 2,000 random timesteps (seed=42). Evaluation: 500 independent timesteps (seed=43).

### NaN Imputation (critical for correct RF training)

RFSI neighbor PM10 values can be NaN (masked observations). The correct imputation is column-median (consistent across training and prediction), **not zero**. Zero-fill biases the RF toward underestimation whenever neighbours have missing data.

```python
# Stored at train time, applied at predict time
self._rfsi_col_meds = col_meds.copy()   # pipeline.py: train_rf()
```

### RFSI vs IDW Baseline

> Update after running `MultiFeatureDownscaler.evaluate()`.

| Method | RMSE | MAE | R² |
|--------|------|-----|----|
| RFSI LOO | — | — | — |
| Spatial IDW LOO | — | — | — |
| Improvement | — | — | — |

---

## 6. True Reverse Validation (PM10 Information Content)

Uses **only virtual/interpolated points** (no originals) to reconstruct original coarse PM10.

| Metric | Value (earlier run) | Threshold | Status |
|--------|---------------------|-----------|--------|
| R² | 0.9032 | > 0.85 | ✅ |
| Relative RMSE | 7.65% of mean | < 10% | ✅ |
| Bias | +0.53% of mean | < 1% | ✅ |

> Re-run `python3 src/downscaling/true_reverse_validation.py` to update with current data.

---

## 7. Code Quality Fixes Applied

| Bug | Impact | Fix |
|-----|--------|-----|
| RFSI `nan_to_num(nan=0.0)` for PM10 neighbor features | RF trains on spurious zero-PM10 → downward bias | Column-median imputation; medians stored as `_rfsi_col_meds` for consistent prediction |
| LOO eval used same timesteps as K-optimisation | Optimistically biased R²/RMSE (data leakage) | Held-out `t_eval` disjoint from `t_sub` (Roberts et al. 2017) |
| `validation.py` hardcoded `pm10_p99` | Broke with new `pm10_p90` data | Dynamic `self.pipeline.variable_name` |
| Coarsening factor hardcoded as 3 in consistency check | Wrong factor for non-0.75° inputs | Inferred from actual grid spacing |
| All standalone scripts: old file paths | Scripts crash on import | Updated to `data/p90_threshold SAUDI/` paths |

---

## 8. Output Files

| File | Contents |
|------|----------|
| `results/data/all_features_fine_025.nc` | 7 variables at 0.25° — LSTM input |
| `results/data/pm10_variable_k_downscaled_025.nc` | PM10 only — for reverse validation |
| `results/data/pm10_p90_downscaled_025.nc` | PM10 RFSI output |
| `results/plots/diagnostics/` | Mean maps, histogram comparison, temporal series |
| `results/plots/true_reverse_validation/` | Scatter, residuals, spatial error maps |
| `docs/true_reverse_validation_report.md` | Auto-generated report |

---

## 9. Limitations

1. No sub-coarse spatial information created — features at scales < coarse resolution are estimated.
2. Wind direction is circular; standard IDW and RMSE underestimate wd errors near 0°/360°.
3. K optimisation uses PM10 only; other features inherit that K (defensible but approximate).
4. No temporal hold-out — all 64,288 timesteps contribute; temporal generalization untested.
5. No per-point uncertainty quantification.

---

*See also*: [`documentation/03_DOWNSCALING_METHODOLOGY.md`](../documentation/03_DOWNSCALING_METHODOLOGY.md) — full algorithm details.
