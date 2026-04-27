# Phase 3: Downscaling Methodology — Variable-K KNN-IDW & RFSI Pipeline

## Overview

This phase documents the core technical contribution: **spatial downscaling of 7 ERA5 atmospheric variables from coarse (~1°) to 0.25° resolution** over the Eastern Arabian Peninsula and Gulf, using two complementary methods.

- **Method 1 — Variable-K KNN-IDW** (`run_all_features_knn`): adaptive geometric interpolation; primary output feeding the LSTM.
- **Method 2 — RFSI** (`MultiFeatureDownscaler`): physically-informed Random Forest using meteorological covariates.

---

## 0. Raw Data & Study Domain

### Source: ERA5 Reanalysis (ECMWF) — P90-threshold Events

All input files live in `data/p90_threshold SAUDI/`. Only timesteps where the variable exceeds its 90th-percentile threshold are retained; sub-threshold values are masked to NaN. This focuses the analysis on dust-storm and high-pollution episodes.

| Property | Value |
|----------|-------|
| **Period** | 2003–2024 (22 years) |
| **Temporal resolution** | 3-hourly |
| **Time steps** | 64,288 |
| **Target resolution** | 0.25° |

### The 7 Features

| Feature | File | Variable | Unit (raw) | Convert? |
|---------|------|----------|-----------|----------|
| PM10 | `pm10_masked_p90_threshold.nc` | `pm10_p90` | kg/m³ | ×1e9 → µg/m³ |
| PM2.5 | `pm2.5_masked_p90_threshold.nc` | `pm2p5_p90` | kg/m³ | ×1e9 → µg/m³ |
| 2 m temperature | `2m_temperature_clipped_p90_threshold.nc` | `t2m_p90` | K | — |
| Relative humidity | `relative_humidity_clipped_p90_threshold.nc` | `relative_humidity_p90` | % | — |
| 10 m wind speed | `10m_wind_speed_clipped_p90_threshold.nc` | `wind_speed_p90` | m/s | — |
| 10 m wind direction | `10m_wind_direction_clipped_p90_threshold.nc` | `wind_direction_p90` | ° | — |
| Total precipitation | `era5_tp_2003_2024_clipped_p90_threshold.nc` | `total_precipitation_p90` | m | — |

> **Wind direction note**: Wind direction (wd) is a circular variable (0–360°). Standard RMSE underestimates error near the 0°/360° wrap; treat wd metrics as indicative.

### Why This Region?

Saudi Arabia and Gulf states experience some of the world's highest dust concentrations. Haboobs, shamal winds, and Saharan transport routinely push PM10 > 1,000 µg/m³. The coarse ERA5 resolution merges distinct sub-regional environments (coastal vs. inland, industrial vs. desert), obscuring heterogeneity relevant to health, aviation, and solar-energy planning.

---

## 1. Motivation: Why Downscale?

| Resolution | Spacing | What It Resolves |
|------------|---------|-----------------|
| **Coarse (~1°)** | ~110 km | Country/regional scale |
| **Target (0.25°)** | ~28 km | City/district scale |

At coarse resolution, distinct metropolitan clusters, industrial zones, and coastal–inland gradients are merged into single grid cells. Downscaling enables site-specific analysis for emergency management, health studies, aviation, and energy sectors.

---

## 2. Method 1 — Variable-K KNN-IDW (`run_all_features_knn`)

### Theoretical Foundation

**Tobler's First Law**: near things are more related than distant things. Spatial autocorrelation of PM10 over the Arabian Peninsula is confirmed by Moran's I ≈ 0.72.

### Algorithm

For each fine-grid point **x\*** given its k nearest coarse neighbors:

$$\hat{y}(\mathbf{x}^*) = \frac{\sum_{i=1}^{k} w_i \cdot y(\mathbf{x}_i)}{\sum_{i=1}^{k} w_i}, \quad w_i = \frac{1}{d(\mathbf{x}^*, \mathbf{x}_i) + \varepsilon}$$

### Variable-K Optimization

Rather than a fixed k, each coarse grid point gets its own optimal k via spatial Leave-One-Out cross-validation:

1. **Optimize K** (Step 2): For each coarse point, test k ∈ [3, 12] against a random subsample of timesteps (`t_sub`, seed=42). Select k minimizing LOO MSE.
2. **Map K to fine grid** (Step 3): Each fine point inherits the k of its nearest coarse neighbor.
3. **Build weight matrix once** (Step 4): Variable-K IDW weight matrix (n_fine × max_k), computed once and reused across all features.
4. **Apply to all 7 features** (Step 5): Chunked vectorized pass per feature.
5. **Save merged NetCDF** (Step 6): All 7 features in `results/data/all_features_fine_025.nc`.

### Key Implementation Properties

- Neighbor geometry computed once; applied to all 64,288 timesteps via NumPy broadcasting.
- NaN-safe: masked (below-threshold) values excluded from weighted sums; weights re-normalized.
- Non-negativity enforced for PM10, PM2.5, and precipitation (clip to 0).

### LOO Evaluation — Data Integrity

**Critical**: evaluation uses a **strictly held-out** timestep sample `t_eval` that has zero overlap with `t_sub`:

```python
_remaining = np.setdiff1d(np.arange(n_times), t_sub)
rng_eval   = np.random.default_rng(random_state + 1)
t_eval     = np.sort(rng_eval.choice(_remaining, size=n_eval, replace=False))
```

This prevents the optimistic bias that arises when K selection and metric computation use the same data (Roberts et al. 2017, *Ecography* 40:913-929).

### Output: Reliability Summary Table

At the end of each run, a per-feature table is printed (and should be recorded in the report):

```
================================================================================
  DOWNSCALING RELIABILITY SUMMARY  —  Spatial LOO CV on held-out timesteps
  (K optimised on independent sample; eval set has zero overlap)
================================================================================
  Feature  Unit              R²       RMSE   nRMSE%        MAE       Bias
  --------------------------------------------------------------------------
  pm10     µg/m³          <r2>     <rmse>   <nrmse>%   <mae>    <bias>
  pm25     µg/m³          ...
  t2m      K              ...
  rh       %              ...
  ws       m/s            ...
  wd       ° (circular ⚠) ...      *
  tp       mm             ...
  --------------------------------------------------------------------------
  Thresholds (atmospheric downscaling literature):
    R² > 0.85 → acceptable | > 0.90 → good | > 0.95 → excellent
    nRMSE < 15% → acceptable | < 10% → good
    |Bias| < 1% of mean → no systematic error
================================================================================
```

> Fill actual numbers after running `python3 src/downscaling/pipeline.py`.

---

## 3. Method 2 — RFSI: Random Forest Spatial Interpolation (`MultiFeatureDownscaler`)

### Motivation

KNN-IDW uses only geographic proximity. RFSI (Sekulić et al. 2020, *Remote Sensing*) trains a Random Forest on a feature matrix that includes:

1. Location coordinates [lat, lon]
2. Meteorological covariates [t2m, rh, ws, wd, tp]
3. **Spatial neighbor PM10 observations** [PM10_nn1…k, dist_nn1…k]

The neighbor PM10 values encode spatial autocorrelation directly in the RF, so no separate IDW residual step is needed.

### Algorithm

```
Stage 0: Precompute neighbors (one-time)
  ├── Coarse LOO (k+1, drop self) → _nn_coarse_idx, _nn_coarse_dist
  └── Fine→Coarse (k neighbors)  → _nn_fine_idx, _nn_fine_dist

Stage 1: Train RF (temporal subsample, seed=42)
  Features = [lat, lon, aux..., PM10_nn1..k (LOO), dist_nn1..k]
  Target   = PM10 at that coarse point
  └── RandomForestRegressor(n_estimators=100, min_samples_leaf=5)

Stage 2: Evaluate LOO vs pure IDW (separate seed=43 subsample)
  → R², RMSE, MAE for RFSI vs spatial IDW baseline

Stage 3: Fine-grid prediction (chunk-based)
  For each chunk of ≈200 timesteps:
    ├── Interpolate aux features: coarse→fine via IDW
    ├── Assemble feature matrix: [coord, aux_fine, PM10_nn_coarse, dist]
    ├── Impute NaN using training column medians (_rfsi_col_meds)
    └── rf.predict(X_fine) → fine PM10
```

### NaN Imputation — Correct Approach

RFSI neighbor PM10 features may be NaN (masked below-threshold observations). **Filling with zero introduces a strong downward bias** in the RF training signal. The correct approach — column-median imputation — is applied uniformly to all features:

```python
# train_rf(): column medians computed after filtering NaN targets
col_meds = np.nanmedian(X, axis=0)
for ci in range(X.shape[1]):
    m = np.isnan(X[:, ci])
    if m.any():
        X[m, ci] = col_meds[ci]
self._rfsi_col_meds = col_meds.copy()   # stored for predict time

# predict_and_correct(): same medians applied at inference
if self._rfsi_col_meds is not None and np.isnan(X_f).any():
    for _ci in range(X_f.shape[1]):
        _m = np.isnan(X_f[:, _ci])
        if _m.any():
            X_f[_m, _ci] = self._rfsi_col_meds[_ci]
```

> Reference: Goovaerts (1997) *Geostatistics for Natural Resources Evaluation*; Sekulić et al. (2020).

### Evaluation

`MultiFeatureDownscaler.evaluate()` runs coarse-grid spatial LOO, comparing RFSI against a pure IDW baseline using a **separate** evaluation subsample (seed = `random_state + 1`):

| Method | RMSE | MAE | R² |
|--------|------|-----|----|
| RFSI LOO (ours) | printed at runtime | — | — |
| Spatial IDW LOO | baseline | — | — |

---

## 4. Method Comparison

| Property | Variable-K KNN-IDW | RFSI |
|----------|-------------------|------|
| Downscales | All 7 features | One target variable per run |
| Primary driver | Geographic proximity | Meteorological correlation + proximity |
| Spatial LOO R² | Per-feature table | Printed at runtime |
| Main output | `all_features_fine_025.nc` | Per-variable NetCDF |
| Best for | LSTM training input | Physical analysis, attribution |
| Computation | < 20 min (all features) | < 20 min per variable |

---

## 5. Running the Pipeline

```bash
# Method 1 — downscale all 7 features (main pipeline)
python3 src/downscaling/pipeline.py

# Method 2 — RFSI on PM10
python3 -c "
from src.downscaling.pipeline import MultiFeatureDownscaler
d = MultiFeatureDownscaler(
    target_file='data/p90_threshold SAUDI/pm10_masked_p90_threshold.nc',
    target_var='pm10_p90',
    auxiliary_files=[
        ('data/p90_threshold SAUDI/2m_temperature_clipped_p90_threshold.nc', 't2m_p90'),
        ('data/p90_threshold SAUDI/relative_humidity_clipped_p90_threshold.nc', 'relative_humidity_p90'),
        ('data/p90_threshold SAUDI/10m_wind_speed_clipped_p90_threshold.nc', 'wind_speed_p90'),
        ('data/p90_threshold SAUDI/10m_wind_direction_clipped_p90_threshold.nc', 'wind_direction_p90'),
    ],
)
d.load_and_preprocess(); d.generate_fine_grid()
d.train_rf(); d.evaluate()
d.predict_and_correct()
d.postprocess_and_save('results/data/pm10_p90_downscaled_025.nc')
"

# Compare fixed-K vs variable-K on PM10 alone
python3 src/downscaling/compare_k.py

# Diagnostics (requires all_features_fine_025.nc)
python3 src/downscaling/diagnostics.py
```

---

## 6. Output Files

| File | Method | Contents |
|------|--------|----------|
| `results/data/all_features_fine_025.nc` | Method 1 | 7 variables at 0.25° — feeds LSTM |
| `results/data/pm10_variable_k_downscaled_025.nc` | compare_k.py | PM10 only, variable-K IDW |
| `results/data/pm10_p90_downscaled_025.nc` | Method 2 (RFSI) | PM10 only at 0.25° |

---

## 7. Limitations

1. **No new sub-coarse spatial information**: features at scales < coarse resolution are estimated, never observed.
2. **Smoothing**: IDW averaging damps extreme peaks; RFSI partially mitigates this via physical covariates.
3. **Wind direction circularity**: standard IDW treats wd as a linear variable; errors near 0°/360° boundary are underestimated.
4. **K optimization uses PM10**: optimal K per coarse point is derived from PM10 LOO CV and applied to all 7 features. Different features may have different optimal K (methodological choice, not a bug).
5. **No point-level uncertainty**: metrics are spatial aggregates; bootstrap confidence intervals are not computed.

---

## 8. Appropriate vs. Inappropriate Uses

| Appropriate ✅ | Inappropriate ❌ |
|----------------|-----------------|
| Regional trend analysis | Regulatory compliance monitoring |
| Seasonal/temporal pattern studies | Replacing ground station measurements |
| LSTM model input | Sub-coarse feature detection |
| Dust-storm hotspot identification | Single-point high-stakes decisions |
| Multi-location comparative studies | Pinpoint accuracy at one virtual point |

---

*See also*:
- [`pipeline.py`](../src/downscaling/pipeline.py) — full implementation
- [`04_VALIDATION_FRAMEWORK.md`](04_VALIDATION_FRAMEWORK.md) — validation methodology
- [`docs/downscaling_report.md`](../docs/downscaling_report.md) — concise technical report
