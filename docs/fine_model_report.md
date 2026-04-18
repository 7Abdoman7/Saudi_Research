# Fine (0.25°) PM10 Prediction Model Report

## 1. Model Configuration and Methodology

### 1.1 Architecture
The fine-resolution model adapts the LSTM architecture to handle the significantly larger feature space of the downscaled grid.
*   **Model Type**: `LSTM (Many-to-Many)`
*   **Input Dimension**: ~1344 (representing the fine grid points at 0.25° resolution).
*   **Hidden Dimension**: **128 Units** (Increased from 64 to capture complex local dynamics).
*   **Number of Layers**: 2 stacked LSTM layers.
*   **Dropout**: 0.2.
*   **Output Head**: Linear Dense Layer mapping hidden state to ($8 \times \text{InputDim}$) outputs.

### 1.2 Forecasting Strategy
*   **Task**: Multi-Step Time-Series Forecasting.
*   **Input Horizon**: **3 Days** (24 steps $\times$ 3 hours).
*   **Prediction Horizon**: **1 Day** (8 steps $\times$ 3 hours).
*   **Resolution**: 3 Hours.
*   **Mechanism**: Identical to the coarse model, predicting the full spatial field for the next 8 time steps based on the previous 24 steps.

## 2. Preprocessing

### 2.1 Data Pipeline
*   **Source**: `results/data/PM10_downscaled_025.nc` (Generated via KNN Downscaling).
*   **Grid**: 0.25° Resolution (~28 km).
*   **Flattening**: Spatial dimensions are flattened into a large feature vector (~1344 pixels) per time step.

### 2.2 Data Cleaning and Normalization
*   **Imputation**: Linear time-interpolation followed by zero-filling for any persistent gaps. This ensures a clean tensor for training.
*   **Normalization**: **MinMax Scaling** (0-1). Fit on training split only.

## 3. Results Analysis

### 3.1 Training Convergence
![Training History](file:///home/abdelrahmanelsayed/PC/Research_QML/project/results/prediction/fine/training_curve.png)
*   **Observation**: The training loss decreased steadily. The validation loss (~0.035) is slightly higher than the coarse model (~0.02).
*   **Reasoning**: Downscaled data naturally contains higher variance and sharper local gradients (hotspots), making it harder to predict perfectly compared to the smoothed coarse data.

### 3.2 Accuracy by Forecast Step
![Metrics by Step](file:///home/abdelrahmanelsayed/PC/Research_QML/project/results/prediction/fine/metrics_by_step.png)
*   **MSE/MAE Trends**:
    *   Similar to the coarse model, accuracy is highest for the immediate next step.
    *   The error curve shows a gradual increase over the 24-hour horizon.
    *   The magnitude of error is higher than the coarse model, reflecting the challenge of predicting fine-scale local variations.

### 3.3 Time Series Forecast Example
![Forecast Example](file:///home/abdelrahmanelsayed/PC/Research_QML/project/results/prediction/fine/forecast_example.png)
*   **Description**: Trajectory for a specific fine-resolution pixel.
*   **Insight**: The model captures the main periodic signals. However, it may smooth out some of the most extreme fast-changing peaks (high frequency noise) inherent in the downscaled data, acting as a temporal regularizer.

### 3.4 Spatial Error Distribution
![Spatial RMSE](file:///home/abdelrahmanelsayed/PC/Research_QML/project/results/prediction/fine/spatial_rmse.png)
*   **Description**: RMSE per pixel across the fine grid.
*   **Analysis**:
    *   The plot reveals distinct spatial patterns in error.
    *   **High Error Zones**: Correlate with areas of high pollution variability or complex topography where the downscaling introduced sharp gradients.
    *   **Low Error Zones**: Areas where pollution levels are generally stable or low.

## 4. Final Insight
The Fine model successfully extends the forecasting capability to the 0.25° scale. While the absolute error metrics are higher than the coarse model (due to the increased difficulty of predicting high-resolution variance), the model provides **valuable local context**. It allows for distinguishing pollution trends between nearby cities that would otherwise be lumped together in the coarse grid.
