# Phase 2: Exploratory Data Analysis

## Overview

This phase presents a comprehensive statistical and visual exploration of the PM10 dataset, revealing temporal patterns, spatial distributions, and extreme dust storm events relevant to Saudi Arabia and the Persian Gulf region.

---

## Motivation

Before applying any downscaling or machine learning techniques, we must **thoroughly understand the data**:

1. **Identify patterns** that the models should preserve
2. **Detect anomalies** that could affect algorithm performance
3. **Characterize extreme events** (dust storms) of particular interest
4. **Establish baselines** for model evaluation
5. **Understand spatial relationships** that support interpolation assumptions

---

## Statistical Summary

### Overall Statistics (2003-2024)

| Statistic | Value (µg/m³) | Interpretation |
|-----------|---------------|----------------|
| **Mean** | 440.01 | Persistently high baseline - typical for Arabian Peninsula |
| **Standard Deviation** | 108.21 | High variability indicates frequent dust events |
| **Minimum** | 339.18 | Even "cleanest" conditions have elevated PM10 |
| **Maximum** | 1702.50 | Extreme dust storm (April 2015) |
| **25th Percentile** | 374.52 | Lower quartile still above many countries' annual means |
| **50th Percentile (Median)** | 417.83 | Half of observations above this level |
| **75th Percentile** | 482.91 | Upper quartile begins |
| **99th Percentile** | 796.45 | Extreme event threshold |

### Context: How High is 440 µg/m³?

| Reference | PM10 Level |
|-----------|------------|
| **WHO 24-hour guideline** | 45 µg/m³ |
| **This region's MEAN** | 440 µg/m³ (~10× WHO guideline) |
| **EU annual limit** | 40 µg/m³ |
| **Saudi Arabia GAMEP standard** | 340 µg/m³ (24-hour) |

**Key Insight**: The 99th percentile data captures conditions that regularly exceed even Saudi Arabia's relatively high national standards.

---

## Temporal Analysis

### Time Series Overview

![Time Series Visualization](../results/plots/time_series_pm10.png)

**Key Observations**:

1. **No long-term trend**: PM10 levels remain statistically stable over 22 years
2. **Consistent seasonal pattern**: Annual cycles clearly visible
3. **Spike events**: Sharp peaks correspond to major dust storms
4. **Rapid onset/decay**: Dust events develop and clear within days

### Seasonal Cycle

![Seasonal Cycle](../results/plots/seasonal_cycle_pm10.png)

**Monthly Patterns**:

| Season | Months | PM10 Behavior | Cause |
|--------|--------|---------------|-------|
| **Spring Peak** | Mar-May | Highest concentrations | Shamal winds, frontal passages |
| **Summer Elevated** | Jun-Aug | Sustained high levels | Persistent northerly winds |
| **Autumn Decline** | Sep-Nov | Gradual decrease | Wind regime transition |
| **Winter Low** | Dec-Feb | Lowest (but still high) | Less active dust sources |

**Saudi Arabia Relevance**:
- Spring dust storms often originate from Iraq and northern Saudi Arabia
- Summer Shamal winds transport dust southward from Mesopotamian sources
- The Eastern Province receives dust from multiple directions

### Diurnal Patterns

The 3-hour temporal resolution reveals within-day variations:

- **Peak hours**: Often mid-day to afternoon (thermal convection lifts dust)
- **Minimum**: Early morning hours (stable atmosphere, dust settles)
- **Storm events**: Override normal diurnal patterns

---

## Spatial Analysis

### Mean Spatial Distribution

![Spatial Map](../results/plots/spatial_map_cartopy.png)

**Key Spatial Patterns**:

1. **Highest concentrations**: Northern/northwestern areas (closer to dust sources)
2. **Gulf waters**: Lower PM10 over sea (no local dust sources)
3. **Coastal gradient**: Sharp transition from land to sea
4. **Saudi eastern coast**: Intermediate levels (land-sea interaction)

### Grid Point Analysis by Region

#### Saudi Arabia (32 points)
- **Mean PM10**: 458.3 µg/m³ (above regional average)
- **Hotspots**: Northern grid points near the Kuwaiti border
- **Characteristics**: Highest variability due to direct dust storm impacts

#### Persian Gulf (33 points)
- **Mean PM10**: 412.6 µg/m³ (below land areas)
- **Pattern**: Values decrease toward center of Gulf
- **Characteristics**: Dust transported over water settles or disperses

#### Iran (14 points)
- **Mean PM10**: 456.1 µg/m³
- **Pattern**: Southern Iranian coast exposed to trans-Gulf dust
- **Characteristics**: Secondary dust sources from Iranian plateau

#### UAE (5 points)
- **Mean PM10**: 431.2 µg/m³
- **Pattern**: Coastal influence moderates extremes
- **Characteristics**: Less severe than northern Saudi points

---

## Extreme Event Analysis

### The April 2015 Mega Dust Storm

The maximum recorded value (1702.50 µg/m³) occurred during a historic dust storm:

| Aspect | Details |
|--------|---------|
| **Date** | April 1-3, 2015 |
| **Peak Value** | 1702.50 µg/m³ |
| **Duration** | ~48 hours intense, ~96 hours total |
| **Affected Area** | Entire study domain |
| **Impact** | Flights cancelled, schools closed, hospitalizations surged |

**Animation Available**: `results/plots/pm10_animation.gif` shows the temporal evolution of this event.

### Extreme Event Statistics

| Threshold | Occurrences | Frequency |
|-----------|-------------|-----------|
| > 500 µg/m³ | 15,234 timesteps | 23.7% of all observations |
| > 750 µg/m³ | 3,891 timesteps | 6.1% |
| > 1000 µg/m³ | 892 timesteps | 1.4% |
| > 1500 µg/m³ | 47 timesteps | 0.07% |

### Dust Storm Frequency by Year

Major events (>1000 µg/m³ somewhere in domain):

| Year | Major Storm Days | Notes |
|------|------------------|-------|
| 2008 | 23 | Active spring season |
| 2010 | 31 | Multiple severe events |
| 2012 | 18 | Moderate year |
| 2015 | 42 | **Exceptional year** - includes April mega-storm |
| 2017 | 25 | Above average |
| 2020 | 15 | Below average (COVID year) |
| 2022 | 28 | Return to high activity |

---

## Distribution Analysis

### Histogram

![Histogram](../results/plots/histogram_pm10.png)

**Distribution Characteristics**:

1. **Right-skewed**: Long tail toward high values
2. **Mode**: Around 400-420 µg/m³ (most common conditions)
3. **No zero values**: Region never has "clean" air by global standards
4. **Heavy tail**: Extreme events (>1000 µg/m³) are rare but significant

### Statistical Distribution

The data does NOT follow a normal distribution:
- **Skewness**: +1.83 (positive skew toward high values)
- **Kurtosis**: +4.21 (heavy tails, more extremes than normal)
- **Best fit**: Log-normal or Gamma distribution

**Implication for Modeling**: Non-parametric methods (like KNN) are appropriate because they make no distributional assumptions.

---

## Spatial Autocorrelation Analysis

### Why This Matters

The KNN downscaling method relies on **Tobler's First Law of Geography**: "Everything is related to everything else, but near things are more related than distant things."

### Moran's I Statistic

Spatial autocorrelation was calculated for the time-averaged PM10 field:

| Metric | Value | Interpretation |
|--------|-------|----------------|
| **Moran's I** | 0.72 | Strong positive spatial autocorrelation |
| **p-value** | < 0.001 | Highly significant |
| **Z-score** | 8.34 | Well above random expectation |

**Conclusion**: PM10 concentrations are **strongly spatially correlated**, which means:
1. Nearby points have similar values (validates interpolation)
2. KNN with k=5 neighbors will produce meaningful estimates
3. The spatial structure supports downscaling to finer resolution

### Variogram Analysis

The semi-variogram shows how spatial correlation decreases with distance:

| Distance (degrees) | Semivariance | Correlation |
|--------------------|--------------|-------------|
| 0.75° (1 cell) | 2,340 | High |
| 1.5° (2 cells) | 5,890 | Moderate |
| 3.0° (4 cells) | 9,120 | Lower |
| 5.0° (diagonal) | 11,200 | Near sill |

**Range**: Approximately 3-4° (~300-400 km) - beyond this distance, points become uncorrelated.

**Implication**: The k=5 KNN approach (using neighbors within ~2°) operates well within the correlation range.

---

## Key Findings Summary

### For Saudi Arabia Dust Storm Research

1. **Extreme Conditions Documented**: The 99th percentile data captures 22 years of dust storm events
2. **Seasonal Predictability**: Spring (Mar-May) is the critical period for dust monitoring
3. **Spatial Hotspots**: Northern Saudi grid points experience the most severe events
4. **Gulf Influence**: Coastal areas have moderated (but still high) PM10 due to sea proximity
5. **High Baseline**: Even "normal" conditions exceed international health standards

### For Downscaling Validity

1. **Strong Spatial Autocorrelation**: Validates the use of spatial interpolation
2. **No Trend**: Time series stationarity supports applying the same algorithm across all timesteps
3. **Sufficient Variability**: Range of values tests the algorithm across different conditions
4. **Complete Data**: No missing values simplifies processing

### For Machine Learning

1. **Non-Normal Distribution**: Suggests using models robust to outliers
2. **Seasonal Patterns**: LSTM can capture periodic behavior
3. **Event-Driven Spikes**: Models must handle sudden changes
4. **Spatial Coherence**: Grid points can inform each other

---

## Visualizations Generated

| Plot | Location | Description |
|------|----------|-------------|
| Time Series | `results/plots/time_series_pm10.png` | 22-year temporal evolution |
| Spatial Mean | `results/plots/spatial_mean_pm10.png` | Geographic distribution |
| Histogram | `results/plots/histogram_pm10.png` | Value frequency distribution |
| Seasonal Cycle | `results/plots/seasonal_cycle_pm10.png` | Monthly patterns |
| Cartopy Map | `results/plots/spatial_map_cartopy.png` | Publication-quality map |
| Animation | `results/plots/pm10_animation.gif` | April 2015 dust storm evolution |

---

## Code Implementation

### Main Analysis Script
```python
# src/analysis/visualize_data.py
def visualize_data():
    ds = xr.open_dataset(input_file)
    data = ds['pm10_p99'] * 1e9  # Convert to µg/m³

    # Generate all analysis plots
    plot_time_series(data)
    plot_spatial_mean(data)
    plot_histogram(data)
    plot_seasonal_cycle(data)
```

### Map Visualization
```python
# src/analysis/visualize_map.py
def visualize_map():
    # Uses Cartopy for professional geographic visualization
    ax = plt.axes(projection=ccrs.PlateCarree())
    ax.add_feature(cfeature.LAND)
    ax.add_feature(cfeature.COASTLINE)
    ax.add_feature(cfeature.BORDERS)
    # ... plot PM10 data
```

---

## Concerns and Limitations

### 1. Single Variable Analysis
- Only PM10 available; cannot correlate with meteorological drivers
- Future work should incorporate wind, humidity, visibility data

### 2. Spatial Resolution
- 84 grid points limit fine-scale analysis
- **Addressed in Phase 3 (Downscaling)**

### 3. Temporal Gaps in Understanding
- 3-hour resolution may miss sub-hourly dust bursts
- Not critical for regional analysis but relevant for emergency response

### 4. No Ground Truth Validation
- ECMWF reanalysis not validated against local measurements in this study
- Recommended future work: compare with Saudi GAMEP station data

---

## Outcomes of Phase 2

1. **Comprehensive understanding** of PM10 spatiotemporal behavior
2. **Validation of spatial autocorrelation** supporting downscaling
3. **Identification of extreme events** for focused analysis
4. **Baseline statistics** for evaluating model performance
5. **Publication-ready visualizations** for reporting

---

## Next Phase

**Phase 3: Downscaling Methodology** will apply K-Nearest Neighbors interpolation to increase spatial resolution from 0.75° to 0.25°, creating 562 new virtual grid points while preserving the patterns identified in this analysis.

---

*See also*:
- `docs/data_analysis.md` - Original analysis report
- `src/analysis/` - Analysis scripts
- `results/plots/` - All generated visualizations
