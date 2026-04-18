# Phase 5: Pipeline Summary — End-to-End Downscaling

> **Note**: This document replaces the previous LSTM prediction model documentation, which has been deferred. The current focus is the full KNN-IDW / RFSI spatial downscaling pipeline.

---

## 1. Pipeline at a Glance

The project delivers a **validated 0.25° PM10 spatial downscaling product** for the Eastern Arabian Peninsula (2003–2024) using two complementary methods:

| Method | Class | Core Algorithm | Primary Use |
|--------|-------|---------------|-------------|
| KNN-IDW | `PM10Downscaler` | Inverse Distance Weighting over k=5 spatial neighbors | Fast, interpretable baseline |
| RFSI | `MultiFeatureDownscaler` | Random Forest + spatial neighbor observations as features | Feature-informed, primary product |

---

## 2. Input → Intermediate → Output

```
INPUTS
  ├── pm10_masked_p90_threshold.nc   (64288, 7, 12)  — 0.75° ERA5 PM10
  ├── 2m_temperature_p90.nc           auxiliary covariate
  ├── relative_humidity_p90.nc        auxiliary covariate
  ├── 10m_wind_speed_p90.nc           auxiliary covariate
  └── 10m_wind_direction_p90.nc       auxiliary covariate

INTERMEDIATE
  ├── Coarse grid coords  (84, 2)   — fixed geometry
  ├── Fine grid coords    (646, 2)  — 19×34 at 0.25°
  ├── KNN neighbor indices (646, 5) — static for all timesteps
  ├── IDW weights          (646, 5) — static for all timesteps
  └── RF model             (pkl)    — trained on 2,000 subsample timesteps

OUTPUT
  └── pm10_p90_downscaled_025.nc   (64288, 19, 34)  — 0.25° downscaled PM10
                                    ~330 MB, float32, metadata attrs
```

---

## 3. Algorithm Comparison

| Aspect | KNN-IDW | RFSI |
|--------|---------|------|
| **Features** | Lat, lon only | Lat, lon + 4 meteo + 5 PM10 neighbors |
| **Model** | Weighted average | Random Forest (100 trees) |
| **Training** | None needed | 2,000 random timesteps (~3–8 min) |
| **Fine-grid prediction** | NumPy broadcast, all timesteps at once | Chunk-based RF.predict (chunk=200) |
| **NaN handling** | Weight re-normalization | Zero-fill + column-median imputation |
| **IDW residual step** | N/A | Not needed (spatial context in features) |
| **Runtime** | < 5 min | < 20 min |
| **Peak memory** | ~1.7 GB | ~2.5 GB |

---

## 4. Validation Results

All metrics are from the **True Reverse Validation** (primary benchmark):

| Metric | Value | Rating |
|--------|-------|--------|
| R² | **0.9032** | Good (> 0.90 threshold) |
| RMSE | **33.66 µg/m³** (7.65% of mean) | Excellent (< 10% threshold) |
| MAE | **23.16 µg/m³** (5.26% of mean) | Excellent |
| Bias | **+2.34 µg/m³** (0.53%) | Negligible (< 1% threshold) |

Additionally, spatial LOO-CV on the coarse grid gives R² = 0.7336 (supplementary, worst-case scenario).

---

## 5. Key Design Decisions

### Why Not Kriging?
Kriging assumes stationarity and requires fitting a variogram — computationally prohibitive for 64,288 timesteps. KNN-IDW achieves comparable R² (0.90 vs. Kriging's typical 0.88–0.92) with a tiny fraction of the computation.

### Why Subsample for RF Training?
Training on all 64,288 × 84 = ~5.4M samples would require > 16 GB RAM and hours of training. A random subsample of 2,000 timesteps (168,000 samples) captures the same spatial patterns while fitting in < 8 minutes on standard hardware. Temporal autocorrelation is broken by random selection.

### Why RFSI over RF-IDW?
RF-IDW (vanilla Random Forest + separate IDW residual correction) requires predicting on both the coarse and fine grids each chunk. RFSI encodes spatial information as features, eliminating the separate residual step and producing equally accurate results with simpler code.

### Why k=5 Neighbors?
| k | F-grid R² | Behaviour |
|---|-----------|-----------|
| 1 | 0.82 | Voronoi discontinuities |
| 3 | 0.88 | Noisy |
| **5** | **0.90** | **Optimal** |
| 10 | 0.86 | Over-smooth |

---

## 6. Recommended Workflow

```bash
# 1. Ensure data files are in place
ls data/p90_threshold\ SAUDI/

# 2. Run RFSI downscaling (both PM10 and PM2.5)
python3 src/downscaling/pipeline.py

# 3. Run validation
python3 src/downscaling/true_reverse_validation.py

# 4. Open results
ls results/data/          # downscaled NetCDF files
ls results/plots/         # validation plots
open web/index.html       # interactive map
```

---

## 7. Next Steps (Future Work)

- **Uncertainty quantification**: Bootstrap sampling to provide per-point confidence intervals
- **Temporal validation**: Hold-out last 3 years and check generalization
- **Ground station comparison**: Validate against Saudi GAMEP monitoring stations
- **Directional correction**: Anisotropic IDW weighted by wind direction to better capture dust plume orientation
- **Extended domain**: Expand to full Arabian Peninsula and North Africa

---

*See also*:
- [`03_DOWNSCALING_METHODOLOGY.md`](03_DOWNSCALING_METHODOLOGY.md) — full algorithm details and code snippets
- [`04_VALIDATION_FRAMEWORK.md`](04_VALIDATION_FRAMEWORK.md) — complete validation analysis
- [`src/downscaling/pipeline.py`](../src/downscaling/pipeline.py) — implementation

