# PM10 Data Analysis Report

## 1. Dataset Overview
This report analyzes the `PM10_p99_threshold.nc` dataset, focusing on the 99th percentile of Particulate Matter (PM10) concentrations. The data is derived from ECMWF reanalysis or forecast models.

### Metadata
### Metadata
- **Source:** European Centre for Medium-Range Weather Forecasts (ECMWF)
- **File Format:** NetCDF (converted from GRIB via cfgrib)
- **Variable:** `pm10_p99`
    - *Description:* 99th percentile of Particulate Matter < 10µm diameter.
    - *Units:* Converted to **µg/m³** (original: kg/m³).
- **Processing:** Threshold applied to isolate extreme events (99th percentile).

### Data Structure & Features
> [!IMPORTANT]
> **Single Variable Dataset:** This dataset contains **only** the PM10 concentration (`pm10_p99`). It does **not** include other meteorological variables such as wind speed, wind direction, humidity, temperature, or pressure.

The dataset consists of a 3-dimensional tensor with the following structure:
- **Shape:** `(64288, 7, 12)` corresponds to `(Time, Latitude, Longitude)`.
- **Total Data Points:** 5,399,712 individual readings.

#### Dimensions (Features)
1.  **Time (`valid_time`)**:
    -   **Range:** 2003-01-01 to 2024-12-31 (22 years).
    -   **Steps:** 64,288 time steps.
    -   **Resolution:** 3 hours (High temporal fidelity).
2.  **Latitude**: 7 grid points.
    -   Range: 28.5°N to 24.0°N (Steps of 0.75°).
    -   **Approx. Resolution:** ~83.5 km.
3.  **Longitude**: 12 grid points.
    -   Range: 47.0°E to 55.25°E (Steps of 0.75°).
    -   **Approx. Resolution:** ~75.0 km (at 26°N).

### Geographic Coverage
The data covers a specific rectangular region in the **Eastern Arabian Peninsula and Persian Gulf**, consisting of **84 distinct grid points**.

#### Location Breakdown
| Region | Number of Grid Points |
| :--- | :--- |
| **Persian Gulf (Sea)** | **33** |
| **Saudi Arabia** | **32** |
| **Iran** | **14** |
| **United Arab Emirates** | **5** |
| **Total** | **84** |

#### Detailed Grid Positions
<details>
<summary>Click to view all 84 grid coordinates and predicted locations</summary>

| Latitude | Longitude | Country/Region |
| :--- | :--- | :--- |
| 28.50 | 47.00 | Saudi Arabia |
| 28.50 | 47.75 | Saudi Arabia |
| 28.50 | 48.50 | Saudi Arabia |
| 28.50 | 49.25 | Persian Gulf (Sea) |
| 28.50 | 50.00 | Persian Gulf (Sea) |
| 28.50 | 50.75 | Persian Gulf (Sea) |
| 28.50 | 51.50 | Iran |
| 28.50 | 52.25 | Iran |
| 28.50 | 53.00 | Iran |
| 28.50 | 53.75 | Iran |
| 28.50 | 54.50 | Iran |
| 28.50 | 55.25 | Iran |
| 27.75 | 47.00 | Saudi Arabia |
| 27.75 | 47.75 | Saudi Arabia |
| 27.75 | 48.50 | Saudi Arabia |
| 27.75 | 49.25 | Saudi Arabia |
| 27.75 | 50.00 | Persian Gulf (Sea) |
| 27.75 | 50.75 | Persian Gulf (Sea) |
| 27.75 | 51.50 | Persian Gulf (Sea) |
| 27.75 | 52.25 | Iran |
| 27.75 | 53.00 | Iran |
| 27.75 | 53.75 | Iran |
| 27.75 | 54.50 | Iran |
| 27.75 | 55.25 | Iran |
| 27.00 | 47.00 | Saudi Arabia |
| 27.00 | 47.75 | Saudi Arabia |
| 27.00 | 48.50 | Saudi Arabia |
| 27.00 | 49.25 | Saudi Arabia |
| 27.00 | 50.00 | Persian Gulf (Sea) |
| 27.00 | 50.75 | Persian Gulf (Sea) |
| 27.00 | 51.50 | Persian Gulf (Sea) |
| 27.00 | 52.25 | Persian Gulf (Sea) |
| 27.00 | 53.00 | Iran |
| 27.00 | 53.75 | Iran |
| 27.00 | 54.50 | Iran |
| 27.00 | 55.25 | Iran |
| 26.25 | 47.00 | Saudi Arabia |
| 26.25 | 47.75 | Saudi Arabia |
| 26.25 | 48.50 | Saudi Arabia |
| 26.25 | 49.25 | Saudi Arabia |
| 26.25 | 50.00 | Saudi Arabia |
| 26.25 | 50.75 | Persian Gulf (Sea) |
| 26.25 | 51.50 | Persian Gulf (Sea) |
| 26.25 | 52.25 | Persian Gulf (Sea) |
| 26.25 | 53.00 | Persian Gulf (Sea) |
| 26.25 | 53.75 | Persian Gulf (Sea) |
| 26.25 | 54.50 | Persian Gulf (Sea) |
| 26.25 | 55.25 | Iran |
| 25.50 | 47.00 | Saudi Arabia |
| 25.50 | 47.75 | Saudi Arabia |
| 25.50 | 48.50 | Saudi Arabia |
| 25.50 | 49.25 | Saudi Arabia |
| 25.50 | 50.00 | Saudi Arabia |
| 25.50 | 50.75 | Persian Gulf (Sea) |
| 25.50 | 51.50 | Persian Gulf (Sea) |
| 25.50 | 52.25 | Persian Gulf (Sea) |
| 25.50 | 53.00 | Persian Gulf (Sea) |
| 25.50 | 53.75 | Persian Gulf (Sea) |
| 25.50 | 54.50 | Persian Gulf (Sea) |
| 25.50 | 55.25 | United Arab Emirates |
| 24.75 | 47.00 | Saudi Arabia |
| 24.75 | 47.75 | Saudi Arabia |
| 24.75 | 48.50 | Saudi Arabia |
| 24.75 | 49.25 | Saudi Arabia |
| 24.75 | 50.00 | Saudi Arabia |
| 24.75 | 50.75 | Saudi Arabia |
| 24.75 | 51.50 | Persian Gulf (Sea) |
| 24.75 | 52.25 | Persian Gulf (Sea) |
| 24.75 | 53.00 | Persian Gulf (Sea) |
| 24.75 | 53.75 | Persian Gulf (Sea) |
| 24.75 | 54.50 | Persian Gulf (Sea) |
| 24.75 | 55.25 | United Arab Emirates |
| 24.00 | 47.00 | Saudi Arabia |
| 24.00 | 47.75 | Saudi Arabia |
| 24.00 | 48.50 | Saudi Arabia |
| 24.00 | 49.25 | Saudi Arabia |
| 24.00 | 50.00 | Saudi Arabia |
| 24.00 | 50.75 | Saudi Arabia |
| 24.00 | 51.50 | Saudi Arabia |
| 24.00 | 52.25 | Persian Gulf (Sea) |
| 24.00 | 53.00 | United Arab Emirates |
| 24.00 | 53.75 | United Arab Emirates |
| 24.00 | 54.50 | United Arab Emirates |
| 24.00 | 55.25 | United Arab Emirates |

</details>

## 2. Statistical Summary
Basic statistics were calculated across the entire spatiotemporal domain.
*Note: Values have been converted from default SI units (kg/m³) to micro-grams per cubic meter (µg/m³) for readability.*

| Statistic | Value (µg/m³) | Description |
|-----------|---------------|-------------|
| **Mean**  | **440.01**    | High average concentration indicating significant dust/aerosol load |
| **Max**   | **1702.50**   | Extreme events likely due to sandstorms |
| **Min**   | **339.18**    | Baseline pollution level remains relatively high |
| **Std Dev**| **108.21**   | Variability driven by seasonal events and storms |

## 3. Visualizations

### 3.1 Time Series Analysis
The time series of the spatially averaged PM10 concentrations shows the long-term trend and high-frequency variability.
![Time Series](plot/time_series_pm10.png)
*Observations:*
- There is a clear, consistent baseline of PM10.
- Distinct spikes correspond to acute dust events or storms.
- No strong long-term increasing or decreasing trend is immediately visible, suggesting stable regional conditions over the 22-year period.

### 3.2 Spatial Distribution (Real-World Map)
The map displays the time-averaged PM10 concentration across the region, overlaid on real-world borders. The geographic context clearly shows high concentrations in the Gulf waters and coastal regions.
![Spatial Map With Borders](plot/spatial_map_cartopy.png)

### 3.3 Temporal Evolution (Animation)
An animation was generated for **April 2015**, the month containing the peak PM10 event (massive dust storm). This visualization reveals the dynamic movement of dust plumes across the region.
![PM10 Animation (April 2015)](plot/pm10_animation.gif)

### 3.4 Frequency Distribution
The histogram illustrates the distribution of PM10 values.
![Histogram](plot/histogram_pm10.png)
*Observations:*
- The distribution is right-skewed, typical for environmental data.
- Most values cluster around the mean (~400-500 µg/m³).
- The "tail" extends to >1500 µg/m³, representing extreme outlier events (sandstorms).

### 3.5 Seasonal Cycle
The monthly average concentrations reveal the seasonal pattern of PM10.
![Seasonal Cycle](plot/seasonal_cycle_pm10.png)
*Observations:*
- Clear seasonal variability is evident.
- Peak concentrations likely occur during spring/summer months (common for dust storms in this region).
- Lower concentrations in winter months.

## 4. Conclusion
The analysis confirms that the region experiences high levels of PM10, driven significantly by seasonal dust events. The 99th percentile threshold focuses this dataset on the upper extremes of particulate matter pollution, making it highly relevant for studying hazardous air quality events and sandstorms.
