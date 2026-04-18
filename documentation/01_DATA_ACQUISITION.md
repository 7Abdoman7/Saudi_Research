# Phase 1: Data Acquisition

## Overview

This phase documents the source, characteristics, and preprocessing of the PM10 air quality data used throughout the project.

---

## Data Source

### European Centre for Medium-Range Weather Forecasts (ECMWF)

The data originates from **ECMWF**, one of the world's leading centers for numerical weather prediction and atmospheric research.

| Attribute | Details |
|-----------|---------|
| **Organization** | ECMWF (Intergovernmental, 35 European states) |
| **Data Product** | CAMS (Copernicus Atmosphere Monitoring Service) Reanalysis |
| **Variable** | PM10 99th Percentile Concentration |
| **Format** | NetCDF (converted from GRIB via cfgrib) |
| **Access** | Copernicus Climate Data Store (CDS) |

### Why ECMWF Data?

1. **Global Coverage**: Consistent methodology worldwide
2. **Long Time Series**: Decades of archived data
3. **Quality Control**: Rigorous assimilation of observations
4. **Scientific Standard**: Peer-reviewed, widely used in research
5. **Regular Updates**: Operational products updated continuously

---

## File Specifications

### Input File
```
Filename: data/PM10_p99_threshold.nc
Size: 22 MB
Format: NetCDF4 (HDF5-based)
```

### Dimensions

| Dimension | Size | Description |
|-----------|------|-------------|
| **valid_time** | 64,288 | Time steps (3-hourly intervals) |
| **latitude** | 7 | North-South grid points |
| **longitude** | 12 | East-West grid points |

### Coordinate System

```
Latitude Range:  28.5°N to 24.0°N (decreasing, 0.75° steps)
Longitude Range: 47.0°E to 55.25°E (increasing, 0.75° steps)
```

**Spatial Resolution**: 0.75° × 0.75° (~83 km × 75 km at this latitude)

### Time Coverage

| Aspect | Value |
|--------|-------|
| **Start Date** | 2003-01-01 00:00 UTC |
| **End Date** | 2024-12-31 21:00 UTC |
| **Duration** | 22 years |
| **Temporal Resolution** | 3 hours (8 timesteps per day) |
| **Total Timesteps** | 64,288 |

---

## Variable Description

### PM10 99th Percentile (pm10_p99)

**Definition**: The 99th percentile of Particulate Matter with aerodynamic diameter less than 10 micrometers, calculated over each model timestep's ensemble or sub-timestep distribution.

### Why 99th Percentile?

The 99th percentile threshold is specifically chosen to:

1. **Capture Extreme Events**: Focuses on the tail of the distribution where dust storms occur
2. **Health Relevance**: WHO guidelines focus on peak exposures, not just means
3. **Emergency Planning**: Warning systems need to know worst-case scenarios
4. **Dust Storm Detection**: Baseline PM10 (~300-400 µg/m³) vs storm peaks (>1000 µg/m³)

### Units

| Original | Converted | Conversion Factor |
|----------|-----------|-------------------|
| kg/m³ | µg/m³ | × 10⁹ |

**Conversion in Code**:
```python
# From pipeline.py, line 39-40
self.ds['pm10_p99'] = self.ds['pm10_p99'] * 1e9
```

---

## Geographic Domain

### Region: Eastern Arabian Peninsula & Persian Gulf

The selected domain covers a critical region for dust storm research:

```
┌─────────────────────────────────────────────────────────────────┐
│                          STUDY DOMAIN                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│     28.5°N ─┬─────────────────────────────────────────────┬─   │
│             │  SAUDI     │         IRAN                   │     │
│             │  ARABIA    │                                │     │
│     27.75°N ─┼───────────┼────────────────────────────────┼─   │
│             │            │    PERSIAN                     │     │
│     27.0°N ─┼───────────┼─────GULF───────────────────────┼─   │
│             │            │                                │     │
│     26.25°N ─┼───────────┼────────────────────────────────┼─   │
│             │            │                                │     │
│     25.5°N ─┼───────────┼────────────────────────────────┼─   │
│             │            │                          UAE   │     │
│     24.75°N ─┼───────────┼────────────────────────────────┼─   │
│             │            │                                │     │
│     24.0°N ─┴─────────────────────────────────────────────┴─   │
│           47.0°E    49.0°E    51.0°E    53.0°E    55.25°E      │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Grid Point Distribution by Country

| Country/Region | Grid Points | Percentage |
|----------------|-------------|------------|
| Saudi Arabia | 32 | 38.1% |
| Persian Gulf (Sea) | 33 | 39.3% |
| Iran | 14 | 16.7% |
| UAE | 5 | 5.9% |
| **Total** | **84** | 100% |

### Relevance to Saudi Arabia

**Saudi Arabian Grid Points (32 total)**:
- Cover the entire **Eastern Province** coastline
- Include areas near **Dammam**, **Al Khobar**, **Dhahran**
- Extend inland toward **Hofuf** and **Al-Ahsa oasis**
- Capture dust sources from the **Rub' al Khali** northern edge

---

## Data Quality

### Completeness

The dataset is **fully complete** with no missing timesteps:

```python
# Total expected points: 64,288 timesteps × 84 spatial points = 5,400,192
# Actual valid points: 5,400,192 (100% coverage)
```

### Known Characteristics

1. **No Missing Data**: All grid cells have values for all timesteps
2. **Physical Bounds**: All values are positive (no negative concentrations)
3. **Extreme Values**: Maximum of 1702.50 µg/m³ represents genuine dust storm events
4. **Baseline Elevated**: Minimum of 339.18 µg/m³ reflects persistent dust load in the region

---

## Data Statistics Summary

| Statistic | Value (µg/m³) | Interpretation |
|-----------|---------------|----------------|
| **Mean** | 440.01 | High baseline - consistent dust load |
| **Standard Deviation** | 108.21 | Significant variability - storm events |
| **Minimum** | 339.18 | Even "clean" days have elevated PM10 |
| **Maximum** | 1702.50 | Extreme dust storm event |
| **Median** | 417.83 | Slightly right-skewed distribution |

### Distribution Characteristics

- **Right-skewed**: Long tail toward high values (dust storms)
- **No zeroes**: Region always has measurable dust
- **Bimodal tendency**: Baseline conditions vs active dust events

---

## Preprocessing Pipeline

### Step 1: File Loading
```python
import xarray as xr
ds = xr.open_dataset('data/PM10_p99_threshold.nc')
```

### Step 2: Unit Conversion
```python
# Convert from kg/m³ to µg/m³
ds['pm10_p99'] = ds['pm10_p99'] * 1e9
```

### Step 3: Coordinate Verification
```python
print(f"Latitude: {ds.latitude.values}")   # [28.5, 27.75, ..., 24.0]
print(f"Longitude: {ds.longitude.values}") # [47.0, 47.75, ..., 55.25]
```

### Step 4: Data Extraction for Analysis
```python
# Get data as numpy array
data = ds['pm10_p99'].values  # Shape: (64288, 7, 12)
```

---

## Why This Data is Suitable for Saudi Dust Storm Research

### 1. Temporal Coverage
- **22 years** captures long-term trends and inter-annual variability
- **3-hour resolution** captures dust storm onset, peak, and dissipation
- Includes major documented dust events (e.g., April 2015 mega-storm)

### 2. Spatial Relevance
- Covers **38%** of grid points over Saudi Arabian territory
- Includes critical infrastructure regions (oil facilities, cities)
- Captures both dust source areas and impact zones

### 3. Variable Selection
- **99th percentile** specifically targets extreme events
- PM10 is the standard metric for dust/sand storm impacts
- Directly relevant to health and aviation standards

### 4. Data Quality
- **ECMWF reanalysis** is gold-standard for atmospheric research
- Consistent methodology across entire time series
- Validated against ground observations globally

---

## Limitations and Considerations

### 1. Model Data, Not Observations
- Data is from atmospheric reanalysis, not direct measurements
- Local features (buildings, small terrain) not resolved
- Ground station validation recommended for operational use

### 2. Coarse Resolution
- 0.75° (~83 km) too coarse for city-level analysis
- **This motivates the downscaling work in Phase 3**

### 3. Regional Focus
- Domain limited to Eastern Peninsula
- Does not cover Riyadh, Jeddah, or full Saudi territory
- Future work could expand coverage

### 4. Single Variable
- Only PM10 concentration available
- No wind speed, direction, humidity, or other meteorological variables
- Limits the ability to predict dust transport mechanisms

---

## Data Access and Reproducibility

### Original Source
Data can be obtained from the Copernicus Climate Data Store (CDS):
1. Register at https://cds.climate.copernicus.eu
2. Access CAMS Global Reanalysis (EAC4)
3. Select PM10 variable for the specified domain and time period

### Local Storage
```
project/
└── data/
    └── PM10_p99_threshold.nc  (22 MB)
```

### File Integrity
The data file should produce:
- **64,288** timesteps
- **84** spatial grid points
- Mean value approximately **440 µg/m³** after unit conversion

---

## Outcomes of Phase 1

1. **Clean, validated dataset** ready for analysis
2. **Understanding of data characteristics** (resolution, coverage, quality)
3. **Preprocessing pipeline** established
4. **Foundation** for all subsequent phases

---

## Next Phase

**Phase 2: Exploratory Data Analysis** will examine temporal patterns, spatial distributions, seasonal cycles, and identify extreme dust storm events in the dataset.

---

*See also*:
- `docs/data_analysis.md` - Detailed statistical analysis
- `src/analysis/visualize_data.py` - Data visualization code
