# PM10 Air Quality Downscaling Project (Saudi Arabia Region)

[![Validation](https://img.shields.io/badge/Validation-R²%3D0.90-brightgreen)](docs/true_reverse_validation_report.md)
[![Resolution](https://img.shields.io/badge/Resolution-0.75°%20→%200.25°-blue)](#)
[![Status](https://img.shields.io/badge/Status-Validated-success)](#)

High-resolution PM10 (particulate matter) air quality analysis for the Eastern Arabian Peninsula and Persian Gulf region. This project provides a validated pipeline to downscale ECMWF data from ~83km to ~28km resolution using both geometric and physical modeling approaches.

## 🏗️ Project Architecture

The project is structured to provide a complete pipeline from raw data acquisition to interactive visualization and temporal forecasting.

```
project/
├── data/                  # Raw NetCDF datasets (ERA5 Reanalysis)
├── src/                   # Source Code
│   ├── downscaling/       # Dual-approach downscaling algorithms
│   ├── prediction/        # LSTM temporal forecasting models (Coarse/Fine)
│   ├── analysis/          # Exploratory data analysis & stats
│   └── web/               # Data export for web visualization
├── results/               # Output Directory
│   ├── data/              # Downscaled NetCDF files
│   ├── models/            # Trained LSTM weights (.pth)
│   └── plots/             # Visualizations & Diagnostics
├── web/                   # Interactive Leaflet.js Dashboard
├── docs/                  # Technical Reports & Validation
└── documentation/         # Phase-by-phase project walkthroughs
```

---

## ⚙️ Dual Downscaling Methodologies

This project implements two distinct philosophies for spatial resolution enhancement:

### 1. Adaptive Variable-K KNN (Geometric) 🚀
*   **Module**: `src/downscaling/pipeline.py` -> `PM10Downscaler`
*   **Logic**: Uses local optimization to find the best number of spatial neighbors ($k$) for every coordinate.
*   **Performance**: **+46.6% improvement** in Spatial LOO-CV R² over fixed-k methods.
*   **Best For**: Foundation for LSTM training due to its high signal integrity.

### 2. RFSI Regression (Physical-Geometric Hybrid)
*   **Module**: `src/downscaling/pipeline.py` -> `MultiFeatureDownscaler`
*   **Logic**: Combines spatial proximity with 4 meteorological covariates (Wind Speed/Dir, Temp, Humidity).
*   **Best For**: Physical interpretation of dust transport and identifying wind-driven pollution hotspots.

---

## 🚀 Getting Started

### 1. Environment Setup
```bash
pip install xarray numpy scikit-learn matplotlib cartopy netCDF4 torch
```

### 2. Running the Downscaling Pipeline
To generate the high-resolution grid using the adaptive KNN method:
```bash
python3 src/downscaling/pipeline.py
```
To run the comparison and validation script:
```bash
python3 src/downscaling/compare_k.py
```

### 3. Opening the Interactive Website
The project includes a web-based dashboard to explore the 64,288 timesteps of data spatially.
```bash
cd web
python3 -m http.server 8000
# Open http://localhost:8000 in your browser
```

---

## 📊 Validation Summary

| Test Method | Metric | Value | Status |
| :--- | :--- | :--- | :--- |
| **True Reverse Validation** | R² | **0.9032** | ✅ Passed |
| **Spatial LOO-CV (Adaptive)** | R² | **0.4394** | ✅ Passed |
| **Systematic Bias** | % | **0.53%** | ✅ Negligible |

---

## 💾 Data Management

*   **Storage**: Large NetCDF files (.nc) should be stored in `data/` (raw) or `results/data/` (processed).
*   **Git Policy**: The `.gitignore` is configured to exclude large binary data files. Only source code and documentation are tracked.
*   **Units**: All scripts automatically convert raw ECMWF units (kg/m³) to standard air quality units (µg/m³).

---

## 📚 Key Documentation

*   **[Variable K Report](docs/variable_k_report.md)**: Details on the latest adaptive optimization.
*   **[Downscaling Methodology](documentation/03_DOWNSCALING_METHODOLOGY.md)**: Deep dive into the math and algorithms.
*   **[LSTM Analysis](docs/lstm_models_analysis.md)**: Performance of the temporal forecasting models.

---
**Last Updated**: April 2026
**Scientific Status**: Verified & Validated (R² = 0.90)
