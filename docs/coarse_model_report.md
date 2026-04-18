# Coarse (0.75°) PM10 Prediction Model Report

## 1. Model Configuration and Methodology

### 1.1 Architecture
The prediction model utilizes a **Long Short-Term Memory (LSTM)** neural network, designed specially for sequential data.
*   **Model Type**: `LSTM (Many-to-Many)`
*   **Input Dimension**: 84 (representing the 84 spatial grid points at 0.75° resolution).
*   **Hidden Dimension**: 64 Units.
*   **Number of Layers**: 2 stacked LSTM layers.
*   **Dropout**: 0.2 (applied between layers to prevent overfitting).
*   **Output Head**: Linear Dense Layer mapping hidden state to ($8 \times 84$) outputs.

### 1.2 Forecasting Strategy
*   **Task**: Multi-Step Time-Series Forecasting.
*   **Input Horizon**: **3 Days** (24 steps $\times$ 3 hours).
*   **Prediction Horizon**: **1 Day** (8 steps $\times$ 3 hours).
*   **Resolution**: 3 Hours.
*   **Mechanism**: The model ingests a sequence of 24 time steps. The final hidden state of the LSTM is projected through a fully connected layer to generate the forecast for the next 8 time steps simultaneously.

## 2. Preprocessing

### 2.1 Data Pipeline
*   **Source**: `PM10_p99_threshold.nc` (Original 0.75° dataset).
*   **Unit Conversion**: Data converted from $kg/m^3$ to $\mu g/m^3$ (multiplication by $10^9$).
*   **Flattening**: Spatial dimensions (Latitude $\times$ Longitude) are flattened into a single feature vector of size 84 for each time step.

### 2.2 Data Cleaning and Normalization
*   **Imputation**: Missing values are filled using **linear time-interpolation** (`interpolate(method='linear')`). Any remaining edge-case NaNs are filled with 0.
*   **Normalization**: **MinMax Scaling** (0-1 range). The scaler is fit **only on the training set** to prevent data leakage into the validation or test sets.

### 2.3 Sequence Generation
*   **Sliding Window**: A window of size $24+8=32$ moves across the time series.
    *   $X = t_{0}...t_{23}$ (Input)
    *   $y = t_{24}...t_{31}$ (Target)
*   **Splits**:
    *   Train: 70%
    *   Validation: 15%
    *   Test: 15%

## 3. Results Analysis

The performance was evaluated on the held-out Test Set (approx. 9600 samples).

### 3.1 Training Convergence
![Training History](file:///home/abdelrahmanelsayed/PC/Research_QML/project/results/prediction/coarse/training_curve.png)
*   **Observation**: The Training and Validation losses converged smoothly, stabilizing around an MSE of 0.02 (scaled space). This indicates the model learned the temporal patterns without significant overfitting.

### 3.2 Accuracy by Forecast Step
![Metrics by Step](file:///home/abdelrahmanelsayed/PC/Research_QML/project/results/prediction/coarse/metrics_by_step.png)
*   **Left Plot (MSE)**: Shows the Mean Squared Error for each of the 8 forecasted steps.
*   **Right Plot (MAE)**: Shows the Mean Absolute Error.
*   **Analysis**:
    *   Error is lowest at **Step 1** (immediate future) and gradually increases for subsequent steps.
    *   This "fanning out" of error is expected in forecasting; uncertainty grows as we predict further into the future.
    *   The curve is relatively flat, suggesting the model retains good predictive power even at the 24-hour mark (Step 8).

### 3.3 Time Series Forecast Example
![Forecast Example](file:///home/abdelrahmanelsayed/PC/Research_QML/project/results/prediction/coarse/forecast_example.png)
*   **Description**: A sample trajectory for a single pixel.
    *   **Blue Line**: Input history (Past 3 days).
    *   **Green Dashed**: Actual observed future (Next 24 hours).
    *   **Red Line**: Model prediction.
*   **Insight**: The model successfully captures the periodic daily trends (diurnal cycles) and general trend direction. It aligns well with the phase of the actual data.

### 3.4 Spatial Error Distribution
![Spatial RMSE](file:///home/abdelrahmanelsayed/PC/Research_QML/project/results/prediction/coarse/spatial_rmse.png)
*   **Description**: Root Mean Square Error averaged over time for each spatial pixel (0 to 83).
*   **Analysis**:
    *   The error is not uniform. Some pixels exhibit higher RMSE than others.
    *   These peaks likely correspond to regions with high variance or volatile pollution levels (e.g., urban centers or industrial zones) where prediction is inherently harder.

## 4. Final Insight
The Coarse model demonstrates **robust reliability**. It effectively learns the temporal dynamics of PM10 at a regional scale (83 km). The stability of the error across the forecast horizon (1 day) suggests it is a dependable tool for day-ahead planning at this resolution.
