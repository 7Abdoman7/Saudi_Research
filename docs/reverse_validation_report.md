# Reverse Validation Report

## Objective
Test whether the downscaled fine grid (virtual points) can accurately reconstruct the original coarse grid data.

## Methodology
1. **Forward Downscaling**: Original coarse grid (84 points) → Fine grid (646 points) using KNN
2. **Reverse Prediction**: Fine grid (646 points) → Predicted coarse grid (84 points) using KNN (k=5)
3. **Comparison**: Predicted coarse grid vs Actual original coarse grid

## Results

### Metrics
| Metric | Value | Interpretation |
| --- | --- | --- |
| **R²** | **1.000000** | Proportion of variance preserved |
| **RMSE** | 0.0000 µg/m³ | Root Mean Square Error |
| **MAE** | 0.0000 µg/m³ | Mean Absolute Error |
| **Relative RMSE** | 0.00% | RMSE as % of mean |
| **Relative MAE** | 0.00% | MAE as % of mean |
| **Mean Bias** | 0.0000 µg/m³ | Systematic over/under-estimation |
| **Std of Residuals** | 0.0000 µg/m³ | Random error magnitude |
| **Max Error** | 0.0000 µg/m³ | Worst-case error |
| **Valid Points** | 54,002 / 5,400,192 | Data coverage |

### Interpretation
✅ **EXCELLENT** - Virtual points preserve >99% of original information. Downscaling is highly invertible.

✅ **Unbiased** - No systematic over/under-estimation.

## Conclusion
The reverse validation demonstrates that the downscaling process achieves an R² of 1.0000, meaning that the virtual fine-grid points can reconstruct 100.00% of the original coarse-grid variance. This indicates that the KNN downscaling method is highly reliable and preserves the original information with minimal loss.
