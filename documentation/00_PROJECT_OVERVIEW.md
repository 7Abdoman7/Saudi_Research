# PM10 Air Quality Downscaling for Dust Storm Analysis in Saudi Arabia

## Executive Summary

This research project develops and validates a **spatial downscaling methodology** for PM10 (Particulate Matter < 10 micrometers) air quality data over the **Eastern Arabian Peninsula and Persian Gulf region**. The primary focus is improving the spatial resolution of atmospheric dust concentration data to better understand, monitor, and predict **dust storm events in Saudi Arabia**.

### Project Badge Summary
| Aspect | Status |
|--------|--------|
| **Validation** | R² = 0.9032 (90.32% variance explained) |
| **Resolution Improvement** | 0.75° (83 km) → 0.25° (28 km) |
| **Time Coverage** | 2003-2024 (22 years) |
| **Region Focus** | Saudi Arabia, UAE, Iran, Persian Gulf |

---

## Motivation: Why This Research Matters

### The Dust Storm Problem in Saudi Arabia

Saudi Arabia experiences some of the **most severe dust storm events in the world**, driven by:

1. **Geographic Location**: Positioned within the global "dust belt" stretching from the Sahara to the Gobi Desert
2. **Source Regions**:
   - The **Rub' al Khali** (Empty Quarter) - one of the largest sand deserts globally
   - **An-Nafud Desert** in the north
   - **Ad-Dahna Desert** connecting the two
3. **Climate Factors**:
   - Extreme aridity with minimal vegetation cover
   - Strong **Shamal winds** during spring/summer
   - Frontal systems that lift massive dust plumes
4. **Seasonal Patterns**:
   - Peak dust activity: **March through August**
   - Secondary peak during winter cold fronts

### Impact on Saudi Arabia

| Sector | Impact |
|--------|--------|
| **Public Health** | Respiratory diseases, cardiovascular events, hospital admissions surge during dust events |
| **Aviation** | Flight cancellations, airport closures (King Fahd, Riyadh airports frequently affected) |
| **Solar Energy** | Dust deposition reduces PV panel efficiency by 20-50% |
| **Agriculture** | Crop damage, soil degradation, livestock mortality |
| **Transportation** | Highway accidents due to reduced visibility |
| **Economy** | Estimated billions of SAR in annual damages |

### The Resolution Problem

Current global atmospheric models (including ECMWF) provide data at **0.75° resolution (~83 km)**. This coarse resolution:

- **Misses local hotspots**: Cities like Dammam, Dhahran, and industrial zones cannot be distinguished
- **Smooths dust plumes**: Sharp gradients in dust concentration are averaged out
- **Limits emergency response**: Cannot identify which specific communities need warnings
- **Reduces forecast accuracy**: Local topography and urban effects are ignored

**This project addresses this gap** by downscaling to **0.25° resolution (~28 km)**, enabling:
- Better identification of affected communities
- Improved understanding of dust transport patterns
- Enhanced input data for local forecasting models
- More precise health impact assessments

---

## Project Phases Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         PROJECT WORKFLOW                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   PHASE 1: DATA ACQUISITION                                                 │
│   └── ECMWF PM10 data (0.75°, 22 years, 64,288 timesteps)                  │
│                         ↓                                                   │
│   PHASE 2: EXPLORATORY DATA ANALYSIS                                        │
│   └── Statistical analysis, seasonal patterns, extreme event identification │
│                         ↓                                                   │
│   PHASE 3: DOWNSCALING METHODOLOGY                                          │
│   └── KNN (k=5) with Inverse Distance Weighting: 84 → 646 points           │
│                         ↓                                                   │
│   PHASE 4: VALIDATION FRAMEWORK                                             │
│   └── True Reverse Validation: R² = 0.9032 ✓                               │
│                         ↓                                                   │
│   PHASE 5: MACHINE LEARNING PREDICTION                                      │
│   └── LSTM models for 24-hour PM10 forecasting                             │
│                         ↓                                                   │
│   PHASE 6: VISUALIZATION & TOOLS                                            │
│   └── Interactive web maps, animations, analysis dashboards                 │
│                         ↓                                                   │
│   PHASE 7: FUTURE WORK                                                      │
│   └── Quantum ML, regional expansion, real-time systems                    │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Key Achievements

### 1. Validated Downscaling (R² = 0.9032)
- **90.32% of spatial variance preserved** when downscaling from 84 to 646 grid points
- **7.65% RMSE** relative to mean concentration
- **Negligible bias** (0.53% systematic error)
- **Novel validation approach**: True Reverse Validation using only virtual points

### 2. Comprehensive Dataset
- **22 years** of continuous data (2003-2024)
- **64,288 timesteps** at 3-hour intervals
- **Extreme event capture**: Including the April 2015 mega dust storm (PM10 > 1700 µg/m³)

### 3. Operational ML Models
- **LSTM neural networks** for both coarse and fine resolution forecasting
- **3-day input → 1-day forecast** capability
- Trained and validated on the full 22-year dataset

### 4. Interactive Visualization
- **Web-based map viewers** for original and downscaled data
- **Animated dust storm visualization** (April 2015 event)
- **Validation dashboard** showing R² and error metrics

---

## Geographic Coverage

### Study Domain
```
Latitude:  24.0°N to 28.5°N
Longitude: 47.0°E to 55.25°E
```

### Country Breakdown
| Country/Region | Grid Points (Original) | Grid Points (Downscaled) |
|----------------|------------------------|--------------------------|
| **Saudi Arabia** | 32 | ~246 |
| **Persian Gulf (Sea)** | 33 | ~254 |
| **Iran** | 14 | ~108 |
| **UAE** | 5 | ~38 |
| **Total** | 84 | 646 |

### Key Saudi Arabian Cities in Region
- **Dammam** (Eastern Province capital)
- **Al Khobar** (industrial/commercial hub)
- **Dhahran** (oil industry center)
- **Jubail** (major industrial city)
- **Hafar Al-Batin** (northwestern coverage)

---

## Technical Summary

### Data Specifications
| Parameter | Value |
|-----------|-------|
| **Source** | ECMWF (European Centre for Medium-Range Weather Forecasts) |
| **Variable** | PM10 99th percentile concentration |
| **Original Units** | kg/m³ (converted to µg/m³) |
| **Time Resolution** | 3 hours |
| **Spatial Resolution (Original)** | 0.75° (~83 km) |
| **Spatial Resolution (Downscaled)** | 0.25° (~28 km) |

### Downscaling Algorithm
| Parameter | Value |
|-----------|-------|
| **Method** | K-Nearest Neighbors (KNN) |
| **k (neighbors)** | 5 |
| **Weighting** | Inverse Distance Weighting (IDW) |
| **Distance Metric** | Euclidean (lat/lon space) |
| **Computation Time** | < 5 minutes for all 64k timesteps |

### Validation Metrics
| Metric | Value | Interpretation |
|--------|-------|----------------|
| **R²** | 0.9032 | 90.32% variance explained |
| **RMSE** | 33.66 µg/m³ | 7.65% of mean |
| **MAE** | 23.16 µg/m³ | 5.26% of mean |
| **Bias** | +2.34 µg/m³ | 0.53% (negligible) |

---

## Documentation Structure

This documentation is organized into comprehensive README files for each project phase:

| Document | Description |
|----------|-------------|
| **00_PROJECT_OVERVIEW.md** | This file - executive summary and motivation |
| **01_DATA_ACQUISITION.md** | Data source, format, and preprocessing |
| **02_EXPLORATORY_DATA_ANALYSIS.md** | Statistical analysis and pattern discovery |
| **03_DOWNSCALING_METHODOLOGY.md** | KNN algorithm design and implementation |
| **04_VALIDATION_FRAMEWORK.md** | Validation strategy, methods, and results |
| **05_ML_PREDICTION_MODELS.md** | LSTM forecasting models |
| **06_VISUALIZATION_TOOLS.md** | Web interface and plotting tools |
| **07_FUTURE_WORK.md** | Research directions and improvements |
| **08_SAUDI_DUST_STORM_RELEVANCE.md** | Specific applications for Saudi Arabia |

---

## Quick Start Guide

### View Results
```bash
# Open web visualization
cd web && python3 -m http.server 8000
# Visit http://localhost:8000
```

### Run Validation
```bash
python3 src/downscaling/true_reverse_validation.py
```

### Run Downscaling Pipeline
```bash
python3 src/downscaling/pipeline.py
```

### Train Prediction Models
```bash
python3 src/prediction/coarse/train.py  # 0.75° model
python3 src/prediction/fine/train.py    # 0.25° model
```

---

## For Your Supervisor

### Key Points for Discussion

1. **Scientific Rigor**: The validation achieves R² = 0.9032, meaning the downscaling preserves >90% of the original data's information - this is publication-quality reliability.

2. **Relevance to Saudi Arabia**: This directly addresses dust storm monitoring needs in the Eastern Province, where oil industry infrastructure and major cities are frequently impacted.

3. **Practical Applications**:
   - Early warning systems for dust events
   - Health impact assessments at city level
   - Aviation safety planning
   - Solar farm performance optimization

4. **Innovation**: The "True Reverse Validation" methodology is a novel contribution that proves the interpolated points contain real physical information.

5. **Future Potential**: Foundation for real-time operational systems, quantum ML enhancements, and expansion to cover all of Saudi Arabia.

---

## Contact and Contributions

This is an active research project. The documentation and code are designed to be:
- **Reproducible**: All scripts can be re-run to verify results
- **Extensible**: Modular design allows easy additions
- **Well-documented**: Each component has detailed explanations

---

*Last Updated: 2026-02-10*
*Documentation Version: 1.0*
