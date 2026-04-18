# Phase 6: Visualization & Tools

## Overview

This phase documents the **visualization capabilities and interactive tools** developed for exploring, analyzing, and communicating PM10 air quality data.

---

## Motivation

### Why Visualization Matters

| Stakeholder | Visualization Need |
|-------------|-------------------|
| **Researchers** | Identify patterns, validate results |
| **Supervisors** | Quick overview of findings |
| **Decision-makers** | Understand spatial distribution |
| **Public** | Accessible air quality information |
| **Publications** | High-quality figures |

### Project Visualization Goals

1. **Exploratory**: Understand data characteristics
2. **Diagnostic**: Validate downscaling and models
3. **Communicative**: Present results effectively
4. **Interactive**: Allow exploration of large datasets

---

## Visualization Categories

### 1. Static Plots (Matplotlib)

Analysis and publication-quality figures.

### 2. Geographic Maps (Cartopy)

Professional maps with borders, coastlines, and projections.

### 3. Animations

Temporal evolution of dust events.

### 4. Interactive Web (Leaflet.js)

Browser-based exploration of grid points.

---

## Static Visualizations

### Time Series Analysis

**File**: `results/plots/time_series_pm10.png`

```python
# src/analysis/visualize_data.py
def plot_time_series(data):
    spatial_mean = data.mean(dim=['latitude', 'longitude'])
    plt.figure(figsize=(14, 5))
    spatial_mean.plot()
    plt.xlabel('Time')
    plt.ylabel('PM10 (µg/m³)')
    plt.title('Spatially Averaged PM10 (2003-2024)')
```

**Features**:
- 22-year temporal evolution
- Spatially averaged values
- Shows seasonal patterns and extreme events

### Histogram Distribution

**File**: `results/plots/histogram_pm10.png`

**Features**:
- Frequency distribution of PM10 values
- Highlights right-skewed nature (extreme events)
- Shows baseline and peak concentrations

### Seasonal Cycle

**File**: `results/plots/seasonal_cycle_pm10.png`

**Features**:
- Monthly average PM10
- Reveals spring/summer peak dust season
- Important for understanding Saudi Arabia's dust patterns

### Validation Plots

**Directory**: `results/plots/true_reverse_validation/`

| Plot | Purpose |
|------|---------|
| `scatter_predicted_vs_actual.png` | R² visualization |
| `residual_histogram.png` | Error distribution |
| `spatial_error_maps.png` | Geographic error patterns |
| `timeseries_comparison.png` | Temporal tracking quality |

---

## Geographic Mapping (Cartopy)

### Publication-Quality Map

**File**: `results/plots/spatial_map_cartopy.png`

```python
# src/analysis/visualize_map.py
def visualize_map():
    plt.figure(figsize=(12, 10))
    ax = plt.axes(projection=ccrs.PlateCarree())

    # Map features
    ax.add_feature(cfeature.LAND, facecolor='lightgray')
    ax.add_feature(cfeature.OCEAN, facecolor='lightblue')
    ax.add_feature(cfeature.COASTLINE, linewidth=1)
    ax.add_feature(cfeature.BORDERS, linestyle=':', linewidth=1)

    # Data overlay
    mean_data.plot(ax=ax, transform=ccrs.PlateCarree(),
                   cmap='YlOrRd', alpha=0.9)

    # Grid lines
    gl = ax.gridlines(draw_labels=True, linestyle='--')
```

**Features**:
- **Geographic context**: Country borders, coastlines
- **Color scale**: YlOrRd (Yellow-Orange-Red) for PM10
- **Grid lines**: Lat/lon labels for reference
- **Professional quality**: Suitable for publications

### Map Elements

| Element | Source |
|---------|--------|
| Land | Natural Earth (Cartopy) |
| Ocean | Natural Earth (Cartopy) |
| Borders | Natural Earth (Cartopy) |
| Coastline | Natural Earth (Cartopy) |
| Grid lines | Cartopy gridline feature |

---

## Animated Visualization

### PM10 Evolution Animation

**File**: `results/plots/pm10_animation.gif`

```python
# src/analysis/visualize_map.py
def create_animation():
    # Select peak event month (April 2015)
    subset = data.sel(valid_time='2015-04')

    fig = plt.figure(figsize=(10, 8))
    ax = plt.axes(projection=ccrs.PlateCarree())

    def animate(frame):
        pcm.set_array(subset.isel(valid_time=frame).values.flatten())
        title.set_text(f"Time: {timestamp}")
        return pcm, title

    anim = animation.FuncAnimation(fig, animate, frames=len(subset))
    anim.save('pm10_animation.gif', writer='pillow', fps=10)
```

**Features**:
- **Time period**: April 2015 (peak dust storm month)
- **Frame rate**: 10 fps
- **Duration**: ~25 seconds
- **Content**: Shows dust plume movement across region

### Animation Use Cases

| Use Case | Benefit |
|----------|---------|
| Understanding dust transport | See how plumes move |
| Presentation material | Engaging visual |
| Event documentation | Record of major storm |
| Education | Explain dust dynamics |

---

## Interactive Web Visualization

### Architecture

```
web/
├── index.html          # Landing page
├── original.html       # 0.75° grid viewer
├── downscaled.html     # 0.25° grid viewer
├── validation.html     # Validation results
└── points.js           # Data export
```

### Technology Stack

| Component | Technology |
|-----------|------------|
| **Maps** | Leaflet.js |
| **Base tiles** | OpenStreetMap |
| **Data format** | JavaScript objects |
| **Styling** | CSS/HTML5 |

### Leaflet Map Implementation

```html
<!-- original.html -->
<div id="map" style="height: 600px;"></div>

<script>
var map = L.map('map').setView([26.5, 51], 6);

L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(map);

// Add grid points
originalPoints.forEach(function(point) {
    L.circleMarker([point.lat, point.lon], {
        radius: 8,
        fillColor: getColor(point.value),
        color: '#000',
        weight: 1,
        fillOpacity: 0.8
    }).addTo(map)
    .bindPopup(`Lat: ${point.lat}<br>Lon: ${point.lon}<br>PM10: ${point.value.toFixed(2)} µg/m³`);
});
</script>
```

### Data Export

```python
# src/web/export_points.py
def export_points():
    # Process original grid
    for lat, lon, value in original_data:
        points.append({
            'lat': lat,
            'lon': lon,
            'value': value,
            'location': geocode(lat, lon)  # Country name
        })

    # Export to JavaScript
    with open('web/points.js', 'w') as f:
        f.write(f'var originalPoints = {json.dumps(original_points)};\n')
        f.write(f'var downscaledPoints = {json.dumps(downscaled_points)};\n')
```

### Web Interface Features

| Page | Content |
|------|---------|
| **index.html** | Project overview, links to viewers |
| **original.html** | 84-point coarse grid visualization |
| **downscaled.html** | 646-point fine grid visualization |
| **validation.html** | R² = 0.90, error metrics, interpretation |

### Interactive Features

| Feature | Implementation |
|---------|----------------|
| **Pan & Zoom** | Leaflet default controls |
| **Popup info** | Click for lat, lon, PM10 value |
| **Color coding** | Value-based marker colors |
| **Toggle layers** | Compare original vs downscaled |

---

## Running the Web Interface

### Local Server

```bash
cd web
python3 -m http.server 8000
```

Then visit: `http://localhost:8000`

### Page Descriptions

**index.html**:
- Project introduction
- Links to other pages
- Key statistics

**original.html**:
- 84 grid points on map
- Color-coded by mean PM10
- Click for details

**downscaled.html**:
- 646 grid points on map
- Higher spatial density visible
- Comparison with original

**validation.html**:
- R² = 0.9032 prominently displayed
- Error metrics table
- Interpretation guidelines

---

## Diagnostic Visualizations

### Downscaling Comparison

**Directory**: `results/plots/diagnostics/`

| Plot | Content |
|------|---------|
| `histogram_comparison.png` | Original vs downscaled distribution |
| `downscaled_mean_map.png` | Downscaled spatial average |

### Model Performance

**Directory**: `results/prediction/coarse/` and `fine/`

| Plot | Content |
|------|---------|
| `training_curve.png` | Loss convergence |
| `metrics_by_step.png` | Error vs forecast horizon |
| `forecast_example.png` | Sample prediction |
| `spatial_rmse.png` | Error by location |

---

## Color Schemes

### PM10 Concentration

| Color Scale | Usage |
|-------------|-------|
| **YlOrRd** | Maps (Yellow→Orange→Red for increasing PM10) |
| **Blues** | Scatter density plots |
| **RdBu_r** | Error maps (Red=positive, Blue=negative) |

### Value-to-Color Mapping

```python
def get_color(value):
    if value < 350:
        return '#FFFF00'  # Yellow (low)
    elif value < 450:
        return '#FFA500'  # Orange (moderate)
    elif value < 600:
        return '#FF4500'  # OrangeRed (high)
    else:
        return '#FF0000'  # Red (very high)
```

---

## Visualization Best Practices Applied

### Scientific Figures

| Practice | Implementation |
|----------|----------------|
| Clear axis labels | All plots include units |
| Consistent color scales | Same cmap across related plots |
| Proper resolution | 300 DPI for publication |
| Interpretable legends | Color bars with meaningful labels |

### Interactive Maps

| Practice | Implementation |
|----------|----------------|
| Responsive design | Works on different screen sizes |
| Informative popups | All relevant data on click |
| Appropriate zoom levels | Initial view shows full domain |
| Context | Base map provides geographic reference |

---

## Files Summary

### Analysis Scripts

| Script | Output |
|--------|--------|
| `src/analysis/visualize_data.py` | Time series, histogram, seasonal plots |
| `src/analysis/visualize_map.py` | Cartopy maps, animation |
| `src/downscaling/diagnostics.py` | Downscaling comparison plots |
| `src/prediction/*/visualize.py` | Model performance plots |

### Output Directories

```
results/
├── plots/
│   ├── time_series_pm10.png
│   ├── histogram_pm10.png
│   ├── seasonal_cycle_pm10.png
│   ├── spatial_map_cartopy.png
│   ├── pm10_animation.gif
│   ├── diagnostics/
│   │   ├── histogram_comparison.png
│   │   └── downscaled_mean_map.png
│   └── true_reverse_validation/
│       ├── scatter_predicted_vs_actual.png
│       ├── residual_histogram.png
│       ├── spatial_error_maps.png
│       └── timeseries_comparison.png
└── prediction/
    ├── coarse/
    │   ├── training_curve.png
    │   ├── metrics_by_step.png
    │   └── forecast_example.png
    └── fine/
        └── (similar structure)
```

---

## Outcomes of Phase 6

1. **Publication-ready static plots** for all analysis stages
2. **Geographic maps** with proper projections and features
3. **Animation** of the April 2015 dust storm event
4. **Interactive web interface** for data exploration
5. **Consistent visual style** across all outputs

---

## Next Phase

**Phase 7: Future Work** will outline potential research directions and system improvements.

---

*See also*:
- `src/analysis/` - Visualization source code
- `web/` - Web interface files
- `results/plots/` - Generated visualizations
