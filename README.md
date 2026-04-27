# Atmospheric Downscaling — Eastern Arabian Peninsula (ERA5 → 0.25°)

[![Validation](https://img.shields.io/badge/True%20Reverse%20R²-≈0.90-brightgreen)](#validation-summary)
[![Features](https://img.shields.io/badge/Features-7%20ERA5%20variables-blue)](#7-era5-features)
[![Status](https://img.shields.io/badge/Status-Validated-success)](#)

Spatial downscaling of 7 ERA5 atmospheric variables from coarse (~1°) to 0.25° (~28 km) resolution over the Eastern Arabian Peninsula and Persian Gulf. Covers 22 years of 3-hourly dust-storm observations (2003–2024, 64,288 timesteps). Two complementary methods are implemented and validated: **Variable-K KNN-IDW** and **RFSI (Random Forest Spatial Interpolation)**.

---

## 7 ERA5 Features

| Feature | Variable | Unit |
|---------|----------|------|
| PM10 | `pm10_p90` | µg/m³ |
| PM2.5 | `pm2p5_p90` | µg/m³ |
| 2 m temperature | `t2m_p90` | K |
| Relative humidity | `relative_humidity_p90` | % |
| 10 m wind speed | `wind_speed_p90` | m/s |
| 10 m wind direction | `wind_direction_p90` | ° |
| Total precipitation | `total_precipitation_p90` | m |

Only P90-threshold (dust-storm) events are retained; sub-threshold values are masked to NaN.

---

## Project Structure

```
project/
├── data/
│   └── p90_threshold SAUDI/       ← PUT YOUR ERA5 INPUT FILES HERE (see §Data Setup)
├── src/
│   ├── downscaling/               ← Both downscaling methods
│   │   ├── pipeline.py            ← Variable-K KNN-IDW + RFSI (main)
│   │   ├── compare_k.py           ← Fixed-K vs Variable-K comparison
│   │   ├── validation.py          ← Standalone coarse-grid LOO-CV
│   │   ├── true_reverse_validation.py
│   │   ├── reverse_validation.py
│   │   └── diagnostics.py
│   └── prediction/
│       ├── coarse/                ← LSTM on original resolution
│       └── fine/                  ← LSTM on downscaled 0.25° data
├── results/
│   ├── data/                      ← Generated NetCDF outputs (see §Output Files)
│   ├── models/                    ← Trained LSTM weights (.pth)
│   └── plots/                     ← Diagnostic and validation plots
├── web/                           ← Interactive web dashboard
├── docs/                          ← Technical reports (fill after runs)
└── documentation/                 ← Phase-by-phase methodology docs
```

---

## Data Setup

> **The raw ERA5 data is NOT included in the repository** (too large for git). You must obtain it separately and place it in the correct directory before running any scripts.

### Step 1 — Create the data directory

```bash
mkdir -p "data/p90_threshold SAUDI"
```

### Step 2 — Place your ERA5 P90-threshold NetCDF files here

The following **7 files** must exist at exactly these paths relative to the project root:

```
data/p90_threshold SAUDI/pm10_masked_p90_threshold.nc
data/p90_threshold SAUDI/pm2.5_masked_p90_threshold.nc
data/p90_threshold SAUDI/2m_temperature_clipped_p90_threshold.nc
data/p90_threshold SAUDI/relative_humidity_clipped_p90_threshold.nc
data/p90_threshold SAUDI/10m_wind_speed_clipped_p90_threshold.nc
data/p90_threshold SAUDI/10m_wind_direction_clipped_p90_threshold.nc
data/p90_threshold SAUDI/era5_tp_2003_2024_clipped_p90_threshold.nc
```

### Step 3 — Create the results directories

```bash
mkdir -p results/data results/models "results/plots/diagnostics" "results/plots/true_reverse_validation"
```

### Expected variable names inside each file

| File | Variable name |
|------|--------------|
| `pm10_masked_p90_threshold.nc` | `pm10_p90` |
| `pm2.5_masked_p90_threshold.nc` | `pm2p5_p90` |
| `2m_temperature_clipped_p90_threshold.nc` | `t2m_p90` |
| `relative_humidity_clipped_p90_threshold.nc` | `relative_humidity_p90` |
| `10m_wind_speed_clipped_p90_threshold.nc` | `wind_speed_p90` |
| `10m_wind_direction_clipped_p90_threshold.nc` | `wind_direction_p90` |
| `era5_tp_2003_2024_clipped_p90_threshold.nc` | `total_precipitation_p90` |

> All files must have a `time` or `valid_time` dimension and `latitude`/`longitude` coordinates.

---

## Installation

```bash
pip install xarray numpy scikit-learn matplotlib netCDF4 torch scipy
# Optional (for map plots with coastlines):
pip install cartopy
```

---

## Running the Pipeline

Run in this order (each step depends on the previous):

```bash
# 1. Downscale all 7 features — generates all_features_fine_025.nc
python3 src/downscaling/pipeline.py

# 2. Compare fixed-K vs variable-K on PM10 — generates pm10_variable_k_downscaled_025.nc
python3 src/downscaling/compare_k.py

# 3. True Reverse Validation (requires pm10_variable_k_downscaled_025.nc from step 2)
python3 src/downscaling/true_reverse_validation.py

# 4. Diagnostics (requires all_features_fine_025.nc from step 1)
python3 src/downscaling/diagnostics.py

# 5. Train fine-resolution LSTM (requires all_features_fine_025.nc from step 1)
python3 src/prediction/fine/train.py
```

---

## Output Files

After running the scripts above, these files will be generated:

```
results/data/
├── all_features_fine_025.nc              ← 7 features at 0.25° (LSTM input)
├── pm10_variable_k_downscaled_025.nc     ← PM10 only, variable-K IDW
└── pm10_p90_downscaled_025.nc            ← PM10 only, RFSI method

results/plots/
├── diagnostics/                          ← Mean maps, histograms, time series
└── true_reverse_validation/              ← Scatter, residuals, spatial error maps

docs/
└── true_reverse_validation_report.md     ← Auto-generated after step 3
```

---

## Interactive Web Dashboard

```bash
cd web
python3 -m http.server 8000
# Open http://localhost:8000 in your browser
```

Pages:
- `index.html` — Pipeline overview & method comparison
- `validation.html` — Three-tier validation results
- `downscaled.html` — Leaflet map of downscaled PM10
- `original.html` — Leaflet map of original coarse PM10

---

## Validation Summary

Three-tier validation framework:

| Tier | Method | Tests | Status |
|------|--------|-------|--------|
| 1 | Per-feature spatial LOO-CV | Interpolation quality on held-out timesteps, all 7 features | Run pipeline.py |
| 2 | RFSI vs IDW baseline | RFSI improvement over pure spatial IDW on PM10 | Run pipeline.py |
| 3 | True Reverse Validation | Virtual-point information content (PM10) | R² ≈ 0.90 (prior run) |

> Tier 3 result is from a previous run. Re-run `src/downscaling/true_reverse_validation.py` to get current values.

Key peer-review thresholds (Maraun et al. 2010; Wilks 2011):

| Metric | Acceptable | Good |
|--------|-----------|------|
| R² | > 0.85 | > 0.90 |
| nRMSE | < 15% | < 10% |
| \|Bias\| | < 2% of mean | < 1% |

---

## Downscaling Methods

### Method 1 — Variable-K KNN-IDW (`run_all_features_knn`)

- K optimised per coarse point via spatial LOO-CV (k ∈ 3–12, seed=42)
- Evaluation on strictly held-out sample (seed=43, zero overlap with K-opt sample)
- One weight matrix applied to all 7 features
- Output: `results/data/all_features_fine_025.nc`

### Method 2 — RFSI (`MultiFeatureDownscaler`)

- Random Forest with spatial neighbour PM10 + meteorological covariates
- NaN neighbour values imputed by column-median (not zero — avoids bias)
- Training: 2,000 timesteps (seed=42); eval: separate seed=43 subsample
- Output: `results/data/pm10_p90_downscaled_025.nc`

---

## Key Documentation

| Document | Description |
|----------|-------------|
| [Downscaling Methodology](documentation/03_DOWNSCALING_METHODOLOGY.md) | Algorithm details, equations, code walkthrough |
| [Validation Framework](documentation/04_VALIDATION_FRAMEWORK.md) | Three-tier validation design with thresholds |
| [Comprehensive Analysis](docs/comprehensive_validation_analysis.md) | Full audit: bugs fixed, reliability table, limitations |
| [Variable-K Report](docs/variable_k_report.md) | Fixed-K vs Variable-K comparison |
| [Downscaling Report](docs/downscaling_report.md) | Concise technical report for supervisors |

---

**Scientific status**: Validated — R² ≈ 0.90 (True Reverse, PM10). Per-feature table available after running `pipeline.py`.  
**Last updated**: 2026-04-27
