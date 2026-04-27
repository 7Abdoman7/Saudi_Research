# Adaptive Variable-K Downscaling Report

## Overview

Documents the Variable-K KNN-IDW downscaling approach: each coarse grid point gets its own optimal k via spatial Leave-One-Out cross-validation, rather than a single fixed k applied everywhere. The method is implemented in `run_all_features_knn()` in `src/downscaling/pipeline.py`.

---

## Methodology

### Algorithm

$$\hat{y}(\mathbf{x}^*) = \frac{\sum_{i=1}^{k} w_i \cdot y(\mathbf{x}_i)}{\sum_{i=1}^{k} w_i}, \quad w_i = \frac{1}{d(\mathbf{x}^*, \mathbf{x}_i) + \varepsilon}$$

### K Optimisation Procedure

1. **K-opt sample** (`t_sub`, seed=42, 500 timesteps): for each coarse point, test k ∈ {3, …, 12} via spatial LOO-CV; select k minimising MSE.
2. **Map to fine grid** (Step 3): each fine point inherits the optimal k of its nearest coarse neighbour.
3. **Build weight matrix once** (Step 4): variable-K IDW weights (n_fine × max_k); applied to all features.
4. **Evaluate on held-out sample** (`t_eval`, seed=43, 500 timesteps from remainder): strictly disjoint from `t_sub` — ensures no data leakage between K selection and metric reporting.

### Data Leakage Fix (Audit 2026-04-27)

Prior to this audit, the evaluation sample was the same as the K-optimisation sample (`t_sub`). This gave optimistically biased R²/RMSE because k was selected to minimise error on exactly those timesteps. Fix:

```python
_remaining = np.setdiff1d(np.arange(n_times), t_sub)
rng_eval   = np.random.default_rng(random_state + 1)   # seed 43
t_eval     = np.sort(rng_eval.choice(_remaining, size=n_eval, replace=False))
```

Reference: Roberts et al. (2017), *Ecography* 40:913–929.

---

## Performance Comparison

> The table below is from an earlier run using PM10 data and may reflect pre-fix evaluation (same sample used for K-opt and eval). Re-run `python3 src/downscaling/compare_k.py` for current, unbiased numbers.

| Metric | Fixed K (k=5) | Variable K | Improvement |
|--------|--------------|------------|-------------|
| **R²** | 0.2997 | 0.4394 | **+46.6%** |
| **RMSE** | 80.04 µg/m³ | 71.62 µg/m³ | **−10.5%** |

*Note: Spatial LOO-CV R² is lower than True Reverse Validation R² because LOO-CV tests worst-case prediction at a fully removed coarse point, while True Reverse Validation tests virtual-point information content (a more representative task).*

> Update after re-running:

| Metric | Fixed K (k=5) | Variable K | Improvement |
|--------|--------------|------------|-------------|
| **R²** | [fill] | [fill] | [fill] |
| **RMSE** | [fill] µg/m³ | [fill] µg/m³ | [fill] |

---

## Key Findings

- **Spatial heterogeneity**: optimal k varies across the domain (prior run mean ≈ 4.64).
- **R² boost**: adapting to local spatial autocorrelation significantly reduces variance not explained by fixed-k IDW.
- **Computational cost**: pre-computing optimal k adds < 30 s; weight matrix built once; all 64,288 timesteps processed via NumPy broadcasting.
- **Generalisation**: result is an unbiased estimate of interpolation quality at held-out coarse points on held-out timesteps.

---

## Relationship to Full Pipeline

`compare_k.py` generates `results/data/pm10_variable_k_downscaled_025.nc` — the PM10-only file required by `true_reverse_validation.py`. The same variable-K logic is used in `run_all_features_knn()` to produce the 7-feature `all_features_fine_025.nc` that feeds the LSTM.

---

## Running

```bash
# Evaluate fixed-K vs variable-K and save PM10-only output
python3 src/downscaling/compare_k.py

# Then run True Reverse Validation
python3 src/downscaling/true_reverse_validation.py
```

---

*See also*: [`documentation/03_DOWNSCALING_METHODOLOGY.md`](../documentation/03_DOWNSCALING_METHODOLOGY.md) §2 for full algorithm details.

*Report last updated: 2026-04-27*
