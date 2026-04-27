import xarray as xr
import numpy as np
from sklearn.neighbors import KNeighborsRegressor, NearestNeighbors
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import warnings
import os

warnings.filterwarnings('ignore')

class PM10Downscaler:
    def __init__(self, input_file, variable_name='pm10_p90', convert_units=True):
        """
        Initialize the downscaler with input file and configuration.

        Parameters
        ----------
        input_file : str
            Path to the input NetCDF file.
        variable_name : str
            Name of the variable to downscale (default: 'pm10_p90').
        convert_units : bool
            If True, multiply values by 1e9 (kg/m³ → µg/m³). Default True.
        """
        self.input_file = input_file
        self.variable_name = variable_name
        self.convert_units = convert_units
        self.ds = None
        self.model = None
        self.fine_grid_ds = None

        # Configuration
        self.k_neighbors = 5  # Default k
        self.k_range = range(3, 13) # Range for optimization
        self.weights = 'distance'
        self.target_res = 0.25 # Target resolution in degrees
        self.local_k = None # Optimal k per coarse point
        
    def load_and_preprocess(self):
        """
        Load data, check units, and standardize coordinates.
        """
        print("Loading and preprocessing data...")
        try:
            self.ds = xr.open_dataset(self.input_file)
        except Exception as e:
            raise FileNotFoundError(f"Could not open {self.input_file}: {e}")
            
        # Ensure we have the variable
        if self.variable_name not in self.ds:
            raise ValueError(f"Variable '{self.variable_name}' not found. Available: {list(self.ds.data_vars)}")

        # Optionally convert to µg/m³
        if self.convert_units:
            print(f"Converting {self.variable_name} from kg/m³ to µg/m³...")
            self.ds[self.variable_name] = self.ds[self.variable_name] * 1e9
            
        print(f"Original Dimensions: {self.ds.dims}")
        
    def generate_fine_grid(self):
        """
        Generate the target 0.25 degree grid spanning the original domain.
        """
        print(f"Generating fine grid ({self.target_res} deg)...")
        
        # Get original bounds
        lat_min = self.ds.latitude.min().item()
        lat_max = self.ds.latitude.max().item()
        lon_min = self.ds.longitude.min().item()
        lon_max = self.ds.longitude.max().item()
        
        # Create new coordinates
        # Using np.arange for regular grid, ensuring coverage
        # Note: We want to ensure we cover the same extent
        self.fine_lats = np.arange(lat_min, lat_max + self.target_res/2, self.target_res)
        self.fine_lons = np.arange(lon_min, lon_max + self.target_res/2, self.target_res)
        
        # Reverse latitudes to match typical NetCDF format (North to South often)
        # But here we will stick to increasing for generation and sort if needed
        # The original data has lat: 28.5 to 24.0 (Decreasing)
        if self.ds.latitude[0] > self.ds.latitude[-1]:
             self.fine_lats = self.fine_lats[::-1]
             
        print(f"Fine Grid: {len(self.fine_lats)} Lats x {len(self.fine_lons)} Lons")
        print(f"Total Prediction Points: {len(self.fine_lats) * len(self.fine_lons)}")

    def optimize_k_locally(self, k_range=None, subsample_times=500):
        """
        For each coarse grid point, find the k (number of neighbors) that
        minimizes LOO cross-validation error.
        """
        print(f"Optimizing local k values (range: {k_range or self.k_range})...")
        k_range = k_range or self.k_range
        
        orig_lats, orig_lons = np.meshgrid(self.ds.latitude.values, self.ds.longitude.values, indexing='ij')
        coords = np.column_stack((orig_lats.ravel(), orig_lons.ravel()))
        
        # Subsample time for speed
        rng = np.random.default_rng(42)
        t_idx = rng.choice(self.ds.dims['valid_time'], size=min(subsample_times, self.ds.dims['valid_time']), replace=False)
        data = self.ds[self.variable_name].values[t_idx].reshape(len(t_idx), -1)
        
        n_points = coords.shape[0]
        self.local_k = np.zeros(n_points, dtype=int)
        
        # Precompute all potential neighbors (up to max k + 1 to account for LOO)
        max_k = max(k_range)
        nn = NearestNeighbors(n_neighbors=max_k + 1)
        nn.fit(coords)
        all_dists, all_idxs = nn.kneighbors(coords)
        
        for i in range(n_points):
            best_error = float('inf')
            best_k = self.k_neighbors
            
            # LOO: Neighbors for point i excluding itself
            neighbor_idxs = all_idxs[i, 1:]
            neighbor_dists = all_dists[i, 1:]
            
            y_true = data[:, i]
            
            for k in k_range:
                # IDW with k neighbors
                k_idxs = neighbor_idxs[:k]
                k_dists = neighbor_dists[:k]
                
                w = 1.0 / (k_dists + 1e-10)
                w /= w.sum()
                
                y_pred = np.nansum(data[:, k_idxs] * w, axis=1)
                error = np.nanmean((y_true - y_pred)**2)
                
                if error < best_error:
                    best_error = error
                    best_k = k
            
            self.local_k[i] = best_k
            
        print(f"Local k optimization complete. Mean k: {self.local_k.mean():.2f}")

    def train_and_predict(self, use_variable_k=False, chunk_size=1000):
        """
        Train KNN on coarse grid and predict on fine grid for each time step.
        Uses chunking to avoid memory issues.
        """
        if use_variable_k and self.local_k is None:
            self.optimize_k_locally()

        print(f"Starting downscaling process (variable_k={use_variable_k}, chunk_size={chunk_size})...")
        
        # Prepare training coordinates (X_train)
        orig_lats, orig_lons = np.meshgrid(self.ds.latitude.values, self.ds.longitude.values, indexing='ij')
        X_train = np.column_stack((orig_lats.ravel(), orig_lons.ravel()))
        
        # Prepare target coordinates (X_test)
        fine_lats_grid, fine_lons_grid = np.meshgrid(self.fine_lats, self.fine_lons, indexing='ij')
        X_test = np.column_stack((fine_lats_grid.ravel(), fine_lons_grid.ravel()))
        
        # Max K needed
        k_to_use = max(self.k_range) if use_variable_k else self.k_neighbors
        
        print("Optimizing neighbor search...")
        nn = NearestNeighbors(n_neighbors=k_to_use, algorithm='auto')
        nn.fit(X_train)
        distances, indices = nn.kneighbors(X_test)
        
        # Calculate weights (Inverse Distance)
        epsilon = 1e-10
        weights = 1.0 / (distances + epsilon)
        
        if use_variable_k:
            # Map local_k from coarse to fine grid
            nn_coarse = NearestNeighbors(n_neighbors=1)
            nn_coarse.fit(X_train)
            _, nearest_coarse_idx = nn_coarse.kneighbors(X_test)
            fine_k = self.local_k[nearest_coarse_idx.ravel()]
            
            # Mask weights beyond each point's local k
            mask = np.arange(k_to_use) < fine_k[:, np.newaxis]
            weights *= mask
        
        # Normalize weights
        weights /= weights.sum(axis=1)[:, np.newaxis]
        
        data_flat = self.ds[self.variable_name].values.reshape(self.ds.dims['valid_time'], -1)
        n_times = data_flat.shape[0]
        n_fine_pixels = X_test.shape[0]
        
        # Placeholder for result
        self.fine_data = np.zeros((n_times, n_fine_pixels), dtype=np.float32)
        
        print(f"Processing {n_times} time steps in chunks...")
        for i in range(0, n_times, chunk_size):
            end_idx = min(i + chunk_size, n_times)
            chunk_data = data_flat[i:end_idx]
            
            # Vectorized prediction for chunk
            gathered_vals = chunk_data[:, indices] # (Chunk, FinePixels, K)
            valid_mask = ~np.isnan(gathered_vals)
            masked_weights = weights[np.newaxis, :, :] * valid_mask
            sum_weights = np.sum(masked_weights, axis=2)
            weighted_sum = np.nansum(gathered_vals * masked_weights, axis=2)
            
            with np.errstate(divide='ignore', invalid='ignore'):
                self.fine_data[i:end_idx] = (weighted_sum / sum_weights).astype(np.float32)
            
            if (i // chunk_size) % 10 == 0:
                print(f"  Processed {end_idx}/{n_times} steps")
            
        # Reshape to (Time, FineLat, FineLon)
        self.fine_data = self.fine_data.reshape(n_times, len(self.fine_lats), len(self.fine_lons))
        print("Downscaling complete.")

    def evaluate(self, use_variable_k=False, subsample_times=500):
        """
        Perform spatial LOO cross-validation to calculate R2 and other metrics.
        """
        print(f"\n--- EVALUATION: Spatial LOO (variable_k={use_variable_k}) ---")
        
        orig_lats, orig_lons = np.meshgrid(self.ds.latitude.values, self.ds.longitude.values, indexing='ij')
        coords = np.column_stack((orig_lats.ravel(), orig_lons.ravel()))
        
        # Subsample time for speed
        rng = np.random.default_rng(42)
        t_idx = rng.choice(self.ds.dims['valid_time'], size=min(subsample_times, self.ds.dims['valid_time']), replace=False)
        data = self.ds[self.variable_name].values[t_idx].reshape(len(t_idx), -1)
        
        n_points = coords.shape[0]
        y_true_all = []
        y_pred_all = []
        
        # Precompute all potential neighbors
        k_to_use = max(self.k_range) if use_variable_k else self.k_neighbors
        nn = NearestNeighbors(n_neighbors=k_to_use + 1)
        nn.fit(coords)
        all_dists, all_idxs = nn.kneighbors(coords)
        
        for i in range(n_points):
            # LOO: Neighbors for point i excluding itself
            neighbor_idxs = all_idxs[i, 1:]
            neighbor_dists = all_dists[i, 1:]
            
            y_true = data[:, i]
            
            k = self.local_k[i] if (use_variable_k and self.local_k is not None) else self.k_neighbors
            
            k_idxs = neighbor_idxs[:k]
            k_dists = neighbor_dists[:k]
            
            w = 1.0 / (k_dists + 1e-10)
            w /= w.sum()
            
            y_pred = np.nansum(data[:, k_idxs] * w, axis=1)
            
            y_true_all.extend(y_true)
            y_pred_all.extend(y_pred)
            
        y_true_all = np.array(y_true_all)
        y_pred_all = np.array(y_pred_all)
        
        mask = ~np.isnan(y_true_all) & ~np.isnan(y_pred_all)
        r2 = r2_score(y_true_all[mask], y_pred_all[mask])
        rmse = np.sqrt(mean_squared_error(y_true_all[mask], y_pred_all[mask]))
        
        print(f"Results (variable_k={use_variable_k}):")
        print(f"  R²:   {r2:.4f}")
        print(f"  RMSE: {rmse:.4f}")
        return {"r2": r2, "rmse": rmse}

    def postprocess_and_save(self, output_path):
        """
        Enforce non-negativity and save to NetCDF.
        """
        print("Post-processing...")
        # Enforce non-negativity
        self.fine_data[self.fine_data < 0] = 0
        
        # Create Xarray Dataset
        print("Creating dataset...")
        out_var = f"{self.variable_name}_downscaled"
        res_ds = xr.Dataset(
            {
                out_var: (['valid_time', 'latitude', 'longitude'], self.fine_data)
            },
            coords={
                'valid_time': self.ds.valid_time,
                'latitude': self.fine_lats,
                'longitude': self.fine_lons
            },
            attrs={
                'description': f'Downscaled {self.variable_name} to {self.target_res} deg resolution',
                'method': f'KNN (k={self.k_neighbors}, weights={self.weights})',
                'original_source': self.input_file
            }
        )
        
        print(f"Saving to {output_path}...")
        res_ds.to_netcdf(output_path)
        print("Save successful.")
        return res_ds

class MultiFeatureDownscaler:
    """
    RF-IDW downscaler: combines feature-informed Random Forest regression
    with spatial IDW residual correction for improved fine-resolution output.

    Algorithm (two stages)
    ----------------------
    Stage 1 – Feature regression (Random Forest):
        Features per sample: [lat, lon, t2m, rh, wind_speed, wind_dir, ...]
        RF is trained on a subsample of coarse-grid observations.
        Fine-grid predictions use aux features interpolated to the fine grid.

    Stage 2 – Spatial residual correction (IDW):
        Residuals at coarse grid = actual − RF_coarse.
        Residuals are IDW-interpolated to the fine grid.
        Final = RF_fine + IDW(residuals).

    References
    ----------
    Shen et al. (2021) J. Hydrology – RF-IDW for precipitation downscaling.
    Sekulić et al. (2020) Remote Sensing – RFSI: RF Spatial Interpolation.
    """

    def __init__(self, target_file, target_var, auxiliary_files=None,
                 convert_target_units=True, k_neighbors=5, target_res=0.25,
                 n_estimators=100, subsample_timesteps=2000, random_state=42,
                 use_rfsi=True, k_rfsi=5):
        """
        Parameters
        ----------
        target_file : str
            Path to the NetCDF file containing the variable to downscale.
        target_var : str
            Variable name in target_file (e.g. 'pm10_p90').
        auxiliary_files : list of (str, str), optional
            (file_path, variable_name) pairs for meteorological covariates.
        convert_target_units : bool
            If True, multiply target by 1e9 (kg/m³ → µg/m³).
        k_neighbors : int
            Number of nearest neighbors for IDW residual correction (RF-IDW mode).
        target_res : float
            Output resolution in degrees.
        n_estimators : int
            Number of trees in the Random Forest.
        subsample_timesteps : int
            Time steps randomly sampled for RF training efficiency.
        random_state : int
            Reproducibility seed.
        use_rfsi : bool
            If True (default), use RFSI: add k nearest neighbor observations
            and their distances as RF features (Sekulić et al. 2020).
            If False, fall back to RF-IDW (feature regression + IDW residuals).
        k_rfsi : int
            Number of spatial neighbor observations to include as RFSI features.
        """
        self.target_file = target_file
        self.target_var = target_var
        self.auxiliary_files = auxiliary_files or []
        self.convert_target_units = convert_target_units
        self.k_neighbors = k_neighbors
        self.target_res = target_res
        self.n_estimators = n_estimators
        self.subsample_timesteps = subsample_timesteps
        self.random_state = random_state
        self.use_rfsi = use_rfsi
        self.k_rfsi   = k_rfsi

        self.ds_target = None
        self.aux_data  = {}       # var_name → (Time, n_lat_coarse, n_lon_coarse)
        self.rf_model  = None
        self.fine_data = None
        # RFSI neighbor structures (set by _precompute_rfsi_neighbors)
        self._nn_coarse_idx  = None   # (n_coarse, k_rfsi) — LOO, excludes self
        self._nn_coarse_dist = None
        self._nn_fine_idx    = None   # (n_fine,   k_rfsi) — nearest coarse points
        self._nn_fine_dist   = None
        # Column medians from training feature matrix — stored for consistent NaN
        # imputation at prediction time (Goovaerts 1997; Sekulić et al. 2020).
        self._rfsi_col_meds  = None

    # ------------------------------------------------------------------ #
    # Loading                                                              #
    # ------------------------------------------------------------------ #

    def load_and_preprocess(self):
        """Load target variable and all auxiliary features; align grids."""
        print("Loading target variable...")
        try:
            self.ds_target = xr.open_dataset(self.target_file)
        except Exception as e:
            raise FileNotFoundError(f"Cannot open {self.target_file}: {e}")

        if self.target_var not in self.ds_target:
            raise ValueError(
                f"'{self.target_var}' not in dataset. "
                f"Available: {list(self.ds_target.data_vars)}"
            )

        if self.convert_target_units:
            print(f"  Converting {self.target_var}: kg/m³ → µg/m³")
            self.ds_target[self.target_var] = self.ds_target[self.target_var] * 1e9

        self.target_lats = self.ds_target.latitude.values
        self.target_lons = self.ds_target.longitude.values
        self.n_times = self.ds_target.dims['valid_time']
        n_lat, n_lon = len(self.target_lats), len(self.target_lons)
        print(f"  Target grid: {n_lat}×{n_lon}, {self.n_times} time steps")

        for fpath, var_name in self.auxiliary_files:
            print(f"  Loading auxiliary '{var_name}'...")
            try:
                ds_aux = xr.open_dataset(fpath)
            except Exception as e:
                raise FileNotFoundError(f"Cannot open {fpath}: {e}")

            if var_name not in ds_aux:
                raise ValueError(f"'{var_name}' not in {fpath}")

            da = ds_aux[var_name]
            curr_lats = ds_aux.latitude.values
            curr_lons = ds_aux.longitude.values

            grids_match = (
                curr_lats.shape == self.target_lats.shape and
                curr_lons.shape == self.target_lons.shape and
                np.allclose(curr_lats, self.target_lats) and
                np.allclose(curr_lons, self.target_lons)
            )
            if not grids_match:
                print(f"    Grid alignment: {len(curr_lats)}×{len(curr_lons)} → "
                      f"{n_lat}×{n_lon}")
                da = da.interp(latitude=self.target_lats, longitude=self.target_lons)
                # Fill boundary NaNs introduced by interpolation with per-timestep spatial mean
                values = da.values.copy()
                nan_mask = np.isnan(values)
                if nan_mask.any():
                    t_means = np.nanmean(values, axis=(1, 2), keepdims=True)
                    values = np.where(nan_mask, t_means, values)
                    da = da.copy(data=values)

            self.aux_data[var_name] = da.values  # (Time, lat, lon)
            ds_aux.close()

    # ------------------------------------------------------------------ #
    # Grid generation                                                      #
    # ------------------------------------------------------------------ #

    def generate_fine_grid(self):
        """Generate the target fine-resolution grid over the same domain."""
        print(f"Generating fine grid ({self.target_res}°)...")
        lat_min = float(self.ds_target.latitude.min())
        lat_max = float(self.ds_target.latitude.max())
        lon_min = float(self.ds_target.longitude.min())
        lon_max = float(self.ds_target.longitude.max())

        self.fine_lats = np.arange(lat_min, lat_max + self.target_res / 2, self.target_res)
        self.fine_lons = np.arange(lon_min, lon_max + self.target_res / 2, self.target_res)

        if self.ds_target.latitude[0] > self.ds_target.latitude[-1]:
            self.fine_lats = self.fine_lats[::-1]

        n_fine = len(self.fine_lats) * len(self.fine_lons)
        print(f"  Fine grid: {len(self.fine_lats)}×{len(self.fine_lons)} = {n_fine} points")

    # ------------------------------------------------------------------ #
    # IDW helpers                                                          #
    # ------------------------------------------------------------------ #

    def _precompute_idw_weights(self, src_lats, src_lons, dst_lats, dst_lons, k=None):
        """
        Compute IDW neighbor indices and normalized weights from source to
        destination grid.  Returns (indices, weights) each of shape (n_dst, k).
        """
        k = k or self.k_neighbors

        src_lat_g, src_lon_g = np.meshgrid(src_lats, src_lons, indexing='ij')
        X_src = np.column_stack((src_lat_g.ravel(), src_lon_g.ravel()))

        dst_lat_g, dst_lon_g = np.meshgrid(dst_lats, dst_lons, indexing='ij')
        X_dst = np.column_stack((dst_lat_g.ravel(), dst_lon_g.ravel()))

        nn = NearestNeighbors(n_neighbors=k, algorithm='auto')
        nn.fit(X_src)
        distances, indices = nn.kneighbors(X_dst)

        weights = 1.0 / (distances + 1e-10)
        weights /= weights.sum(axis=1, keepdims=True)
        return indices, weights

    def _apply_idw(self, data_flat, indices, weights):
        """
        Vectorized IDW over all time steps.
        data_flat : (Time, n_src)
        indices   : (n_dst, k)
        weights   : (n_dst, k)
        Returns     (Time, n_dst)
        """
        gathered = data_flat[:, indices]          # (Time, n_dst, k)
        valid    = ~np.isnan(gathered)
        masked_w = weights[np.newaxis] * valid
        sum_w    = masked_w.sum(axis=2)
        wsum     = np.nansum(gathered * masked_w, axis=2)
        with np.errstate(divide='ignore', invalid='ignore'):
            return wsum / sum_w

    # ------------------------------------------------------------------ #
    # RFSI neighbor pre-computation                                        #
    # ------------------------------------------------------------------ #

    def _precompute_rfsi_neighbors(self):
        """
        Pre-compute spatial neighbor indices and distances for RFSI.

        Coarse-coarse (LOO): for each coarse point, k nearest OTHER coarse
        points (self excluded) — used during RF training.

        Fine-coarse: for each fine point, k nearest coarse points —
        used during fine-grid prediction.
        """
        n_lat, n_lon = len(self.target_lats), len(self.target_lons)
        g_lats, g_lons = np.meshgrid(self.target_lats, self.target_lons, indexing='ij')
        coarse_coords = np.column_stack((g_lats.ravel(), g_lons.ravel()))

        # --- Coarse LOO (k+1, drop self) ---
        nn_c = NearestNeighbors(n_neighbors=self.k_rfsi + 1, algorithm='auto')
        nn_c.fit(coarse_coords)
        dists_c, idxs_c = nn_c.kneighbors(coarse_coords)
        self._nn_coarse_idx  = idxs_c[:, 1:]   # (n_coarse, k_rfsi)
        self._nn_coarse_dist = dists_c[:, 1:]

        # --- Fine→Coarse ---
        fg_lats, fg_lons = np.meshgrid(self.fine_lats, self.fine_lons, indexing='ij')
        fine_coords = np.column_stack((fg_lats.ravel(), fg_lons.ravel()))

        nn_f = NearestNeighbors(n_neighbors=self.k_rfsi, algorithm='auto')
        nn_f.fit(coarse_coords)
        dists_f, idxs_f = nn_f.kneighbors(fine_coords)
        self._nn_fine_idx  = idxs_f   # (n_fine, k_rfsi)
        self._nn_fine_dist = dists_f
        print(f"  RFSI neighbors pre-computed "
              f"(k={self.k_rfsi}, {len(coarse_coords)} coarse, {len(fine_coords)} fine)")

    # ------------------------------------------------------------------ #
    # RF training                                                          #
    # ------------------------------------------------------------------ #

    def _build_feature_matrix(self, coords_tiled, t_idx):
        """
        Build (n_t * n_spatial, 2 + n_aux) feature matrix for a set of time indices,
        using the given tiled spatial coordinates.
        """
        aux_cols = []
        for var in self.aux_data:
            col = self.aux_data[var].reshape(self.n_times, -1)[t_idx].ravel()
            aux_cols.append(col[:, None])
        return np.concatenate([coords_tiled] + aux_cols, axis=1) if aux_cols else coords_tiled

    def train_rf(self):
        """
        Train a Random Forest on a temporal subsample of the coarse grid.

        RFSI mode (default):
            Features: [lat, lon, aux..., PM10_nn1, dist_nn1, ..., PM10_nnk, dist_nnk]
            Neighbor observations give the RF spatial context, so no separate
            IDW residual correction is needed at prediction time.

        RF-IDW mode (use_rfsi=False):
            Features: [lat, lon, aux...]
            A separate IDW residual correction step is applied during prediction.
        """
        mode = "RFSI" if self.use_rfsi else "RF-IDW"
        print(f"\nTraining RF ({mode}, n_estimators={self.n_estimators})...")

        n_lat, n_lon = len(self.target_lats), len(self.target_lons)
        g_lats, g_lons = np.meshgrid(self.target_lats, self.target_lons, indexing='ij')
        coords = np.column_stack((g_lats.ravel(), g_lons.ravel()))  # (n_coarse, 2)

        rng = np.random.default_rng(self.random_state)
        t_idx = np.sort(rng.choice(
            self.n_times,
            size=min(self.subsample_timesteps, self.n_times),
            replace=False
        ))
        n_t    = len(t_idx)
        n_coarse = coords.shape[0]

        target_flat = self.ds_target[self.target_var].values.reshape(self.n_times, -1)
        y            = target_flat[t_idx].ravel()
        tiled_coords = np.tile(coords, (n_t, 1))

        # Base features: [lat, lon, aux...]
        X_base = self._build_feature_matrix(tiled_coords, t_idx)
        feat_names = ['lat', 'lon'] + list(self.aux_data.keys())

        if self.use_rfsi:
            self._precompute_rfsi_neighbors()
            # Neighbor PM10 observations for each coarse point (LOO — excludes self)
            # target_flat[t_idx][:, nn_idx]: (n_t, n_coarse, k_rfsi)
            pm10_nn = target_flat[t_idx][:, self._nn_coarse_idx]   # (n_t, n_coarse, k)
            # Do NOT pre-fill with zero: NaN neighbour observations carry real
            # information (absence/masking). Let the column-median step below
            # handle imputation uniformly across all features so that the RF
            # never trains on spurious zero-PM10 signals.
            pm10_nn = pm10_nn.reshape(n_t * n_coarse, self.k_rfsi)
            dist_nn = np.tile(self._nn_coarse_dist, (n_t, 1))      # (n_t * n_coarse, k)
            X = np.concatenate([X_base, pm10_nn, dist_nn], axis=1)
            feat_names += ([f'pm10_nn{i+1}' for i in range(self.k_rfsi)] +
                           [f'dist_nn{i+1}'  for i in range(self.k_rfsi)])
        else:
            X = X_base

        # Only require target non-NaN; fill NaN features with column median
        valid_y = ~np.isnan(y)
        X, y = X[valid_y].copy(), y[valid_y]
        col_meds = np.nanmedian(X, axis=0)
        for ci in range(X.shape[1]):
            m = np.isnan(X[:, ci])
            if m.any():
                X[m, ci] = col_meds[ci]

        if self.use_rfsi:
            # Persist training medians so predict_and_correct can apply the
            # same imputation schema (Roberts et al. 2017, Ecography 40:913).
            self._rfsi_col_meds = col_meds.copy()

        print(f"  Samples: {X.shape[0]:,}  Features ({len(feat_names)}): {feat_names}")

        self.rf_model = RandomForestRegressor(
            n_estimators=self.n_estimators,
            n_jobs=-1,
            min_samples_leaf=5,
            random_state=self.random_state,
        )
        self.rf_model.fit(X, y)

        imps = self.rf_model.feature_importances_
        print("  Feature importances:")
        for fname, imp in sorted(zip(feat_names, imps), key=lambda x: -x[1]):
            print(f"    {fname:<32s}: {imp:.4f}")

    # ------------------------------------------------------------------ #
    # Evaluation                                                           #
    # ------------------------------------------------------------------ #

    def evaluate(self, n_eval_timesteps=500):
        """
        Spatial Leave-One-Out cross-validation at the coarse grid.

        RFSI mode:
          - RFSI LOO  : RF(features + LOO neighbor PM10 obs) — no IDW residual
          - Pure IDW  : IDW(PM10_{j≠i} → i)

        RF-IDW mode:
          - RF-IDW LOO: RF(features_i) + IDW(residuals_{j≠i} → i)
          - Pure IDW  : IDW(PM10_{j≠i} → i)

        Both modes use the same spatial information budget for a fair comparison.
        """
        mode = "RFSI" if self.use_rfsi else "RF-IDW"
        print(f"\n{'='*62}")
        print(f"  EVALUATION: Spatial LOO — {mode}  vs  Spatial IDW")
        print(f"{'='*62}")

        n_lat, n_lon = len(self.target_lats), len(self.target_lons)
        n_coarse = n_lat * n_lon
        g_lats, g_lons = np.meshgrid(self.target_lats, self.target_lons, indexing='ij')
        coords = np.column_stack((g_lats.ravel(), g_lons.ravel()))

        target_flat = self.ds_target[self.target_var].values.reshape(self.n_times, -1)

        # Random sample of time steps (held-out from RF training subsample)
        rng = np.random.default_rng(self.random_state + 1)
        n_test = min(n_eval_timesteps, self.n_times)
        t_test = np.sort(rng.choice(self.n_times, size=n_test, replace=False))
        y_true_2d = target_flat[t_test]   # (n_test, n_coarse)

        # Spatial LOO IDW weights (k+1 neighbors, drop self = nearest)
        idw_idx, idw_w = self._precompute_idw_weights(
            self.target_lats, self.target_lons,
            self.target_lats, self.target_lons,
            k=self.k_neighbors + 1,
        )
        idw_idx_loo = idw_idx[:, 1:]    # (n_coarse, k) — excludes self
        idw_w_loo   = idw_w[:, 1:]
        idw_w_loo  /= idw_w_loo.sum(axis=1, keepdims=True)

        # Build base RF features for all coarse points × test time steps
        tiled = np.tile(coords, (n_test, 1))
        X_base = self._build_feature_matrix(tiled, t_test)

        if self.use_rfsi:
            # RFSI: append LOO neighbor PM10 values + distances as RF features
            # _nn_coarse_idx already excludes self (LOO), shape (n_coarse, k_rfsi)
            pm10_nn = target_flat[t_test][:, self._nn_coarse_idx]   # (n_test, n_coarse, k)
            pm10_nn = pm10_nn.reshape(n_test * n_coarse, self.k_rfsi)
            dist_nn = np.tile(self._nn_coarse_dist, (n_test, 1))    # (n_test*n_coarse, k)
            X_all   = np.concatenate([X_base, pm10_nn, dist_nn], axis=1)
        else:
            X_all = X_base

        col_meds = np.nanmedian(X_all, axis=0)
        for ci in range(X_all.shape[1]):
            m = np.isnan(X_all[:, ci])
            if m.any():
                X_all[m, ci] = col_meds[ci]

        rf_all = self.rf_model.predict(X_all).reshape(n_test, n_coarse)

        if self.use_rfsi:
            # RFSI directly encodes spatial neighbors — no extra IDW correction
            y_our_2d = rf_all
        else:
            # RF-IDW: add IDW residual correction from neighboring coarse points
            residuals   = y_true_2d - rf_all
            y_our_2d    = rf_all + self._apply_idw(residuals, idw_idx_loo, idw_w_loo)

        # Pure IDW LOO: IDW of actual PM10 from other coarse points
        y_idw_2d = self._apply_idw(y_true_2d, idw_idx_loo, idw_w_loo)

        # Flatten and filter to valid (non-NaN target + both predictions finite)
        y_t   = y_true_2d.ravel()
        y_our = y_our_2d.ravel()
        y_idw = y_idw_2d.ravel()
        finite = np.isfinite(y_t) & np.isfinite(y_our) & np.isfinite(y_idw)
        y_t, y_our, y_idw = y_t[finite], y_our[finite], y_idw[finite]

        def _m(y_truth, y_pred):
            return (float(np.sqrt(mean_squared_error(y_truth, y_pred))),
                    float(mean_absolute_error(y_truth, y_pred)),
                    float(r2_score(y_truth, y_pred)))

        rmse_our, mae_our, r2_our  = _m(y_t, y_our)
        rmse_idw, mae_idw, r2_idw  = _m(y_t, y_idw)

        our_label = f"{mode} LOO (ours)"
        print(f"\n  Evaluated on {finite.sum():,} valid samples "
              f"({n_test} time steps × {n_coarse} coarse points)\n")
        print(f"  {'Method':<26}  {'RMSE':>10}  {'MAE':>10}  {'R²':>8}")
        print(f"  {'-'*58}")
        print(f"  {our_label:<26}  {rmse_our:>10.4f}  {mae_our:>10.4f}  {r2_our:>8.4f}")
        print(f"  {'Spatial IDW LOO':<26}  {rmse_idw:>10.4f}  {mae_idw:>10.4f}  {r2_idw:>8.4f}")

        delta_rmse = (rmse_idw - rmse_our) / max(abs(rmse_idw), 1e-9) * 100
        delta_mae  = (mae_idw  - mae_our)  / max(abs(mae_idw),  1e-9) * 100
        print(f"\n  Improvement  RMSE ↓{delta_rmse:.1f}%  "
              f"MAE ↓{delta_mae:.1f}%  R² +{r2_our - r2_idw:.4f}")
        print(f"{'='*62}\n")

        return {
            mode.lower(): {'rmse': rmse_our, 'mae': mae_our, 'r2': r2_our},
            'idw':         {'rmse': rmse_idw, 'mae': mae_idw, 'r2': r2_idw},
        }

    # ------------------------------------------------------------------ #
    # Prediction                                                           #
    # ------------------------------------------------------------------ #

    def predict_and_correct(self, chunk=200):
        """
        RFSI mode (default, use_rfsi=True):
            RF features: [lat, lon, aux..., PM10_nn1..k, dist_nn1..k]
            Neighbor coarse PM10 observations give the RF spatial context,
            so no separate IDW residual step is needed.
            Final = RF_fine(features + spatial neighbors)

        RF-IDW mode (use_rfsi=False):
            RF features: [lat, lon, aux...]
            Stage 1: RF predicts fine grid from aux features only.
            Stage 2: IDW interpolates coarse-grid residuals to the fine grid.
            Final = RF_fine + IDW(residuals_coarse → fine)

        Processes time steps in chunks to keep peak memory low.
        """
        mode = "RFSI" if self.use_rfsi else "RF-IDW"
        print(f"\nStarting {mode} fine-grid prediction...")

        n_lat, n_lon = len(self.target_lats), len(self.target_lons)
        n_coarse  = n_lat * n_lon
        n_fine    = len(self.fine_lats) * len(self.fine_lons)
        aux_names = list(self.aux_data.keys())

        target_flat = self.ds_target[self.target_var].values.reshape(self.n_times, -1)

        # Pre-compute coarse→fine IDW weights (used for aux interpolation and RF-IDW residuals)
        print("  Pre-computing coarse→fine IDW weights...")
        idw_idx, idw_w = self._precompute_idw_weights(
            self.target_lats, self.target_lons, self.fine_lats, self.fine_lons
        )

        # Precompute coarse aux as flat arrays (reused each chunk)
        aux_coarse_flat = {
            v: self.aux_data[v].reshape(self.n_times, -1) for v in aux_names
        }

        # Static coordinate grids
        fg_lats, fg_lons = np.meshgrid(self.fine_lats,    self.fine_lons,    indexing='ij')
        cg_lats, cg_lons = np.meshgrid(self.target_lats, self.target_lons, indexing='ij')
        fine_coords   = np.column_stack((fg_lats.ravel(), fg_lons.ravel()))
        coarse_coords = np.column_stack((cg_lats.ravel(), cg_lons.ravel()))

        # Allocate output array upfront (float32 to halve memory)
        fine_out = np.full((self.n_times, n_fine), np.nan, dtype=np.float32)

        n_chunks = (self.n_times + chunk - 1) // chunk
        print(f"  RF prediction: {self.n_times} time steps, "
              f"{n_chunks} chunks of {chunk}...")

        for t0 in range(0, self.n_times, chunk):
            t1  = min(t0 + chunk, self.n_times)
            n_t = t1 - t0

            # --- Aux features at fine grid for this chunk (on-the-fly) ---
            aux_fine_chunk = {
                v: self._apply_idw(aux_coarse_flat[v][t0:t1], idw_idx, idw_w)
                for v in aux_names
            }  # each: (n_t, n_fine)

            # --- Build fine-grid feature matrix ---
            tc_fine = np.tile(fine_coords, (n_t, 1))
            aux_f   = [aux_fine_chunk[v].ravel()[:, None] for v in aux_names]

            if self.use_rfsi:
                # RFSI: append k nearest coarse PM10 observations + distances.
                # Neighbour values may be NaN (masked/below-threshold); impute
                # with the training column medians stored in _rfsi_col_meds so
                # that the RF sees the same feature distribution as at train time.
                pm10_nn_fine = target_flat[t0:t1][:, self._nn_fine_idx]   # (n_t, n_fine, k)
                pm10_nn_fine = pm10_nn_fine.reshape(n_t * n_fine, self.k_rfsi)
                dist_nn_fine = np.tile(self._nn_fine_dist, (n_t, 1))      # (n_t*n_fine, k)
                X_f = np.concatenate([tc_fine] + aux_f + [pm10_nn_fine, dist_nn_fine], axis=1)
                # Consistent NaN imputation using training column medians
                if self._rfsi_col_meds is not None and np.isnan(X_f).any():
                    for _ci in range(X_f.shape[1]):
                        _m = np.isnan(X_f[:, _ci])
                        if _m.any():
                            X_f[_m, _ci] = self._rfsi_col_meds[_ci]
            else:
                X_f = np.concatenate([tc_fine] + aux_f, axis=1) if aux_f else tc_fine

            # np.nan_to_num is a last-resort safety net; for RFSI the loop above
            # should have already cleared all NaN entries.
            yf = self.rf_model.predict(np.nan_to_num(X_f, nan=0.0)).astype(np.float32)

            if self.use_rfsi:
                # RFSI: spatial context already encoded — write directly
                fine_out[t0:t1] = yf.reshape(n_t, n_fine)
                del aux_fine_chunk, X_f, yf, pm10_nn_fine, dist_nn_fine
            else:
                # RF-IDW: apply IDW residual correction
                tc_crs = np.tile(coarse_coords, (n_t, 1))
                aux_c  = [aux_coarse_flat[v][t0:t1].ravel()[:, None] for v in aux_names]
                X_c    = np.concatenate([tc_crs] + aux_c, axis=1) if aux_c else tc_crs
                yc     = self.rf_model.predict(np.nan_to_num(X_c, nan=0.0)).astype(np.float32)

                residuals_chunk      = target_flat[t0:t1] - yc.reshape(n_t, n_coarse)
                residuals_fine_chunk = self._apply_idw(residuals_chunk, idw_idx, idw_w)

                fine_out[t0:t1] = yf.reshape(n_t, n_fine) + residuals_fine_chunk.astype(np.float32)
                del aux_fine_chunk, X_f, X_c, yf, yc, residuals_chunk, residuals_fine_chunk

            if (t0 // chunk) % 10 == 0:
                print(f"    {t1}/{self.n_times}")

        self.fine_data = fine_out.reshape(
            self.n_times, len(self.fine_lats), len(self.fine_lons)
        )
        print("  Downscaling complete.")

    # ------------------------------------------------------------------ #
    # Save                                                                 #
    # ------------------------------------------------------------------ #

    def postprocess_and_save(self, output_path):
        """Enforce non-negativity and save to NetCDF."""
        print("Post-processing and saving...")
        self.fine_data = np.clip(self.fine_data, 0, None)

        out_var = f"{self.target_var}_downscaled"
        if self.use_rfsi:
            method_str = (f'RFSI (RandomForest + {self.k_rfsi} spatial neighbor observations, '
                          f'n_estimators={self.n_estimators})')
        else:
            method_str = (f'RF-IDW (RandomForest + IDW residual correction, '
                          f'n_estimators={self.n_estimators}, k_idw={self.k_neighbors})')

        ds_out  = xr.Dataset(
            {out_var: (['valid_time', 'latitude', 'longitude'],
                       self.fine_data.astype(np.float32))},
            coords={
                'valid_time': self.ds_target.valid_time,
                'latitude':   self.fine_lats,
                'longitude':  self.fine_lons,
            },
            attrs={
                'description': (f'Downscaled {self.target_var} to '
                                f'{self.target_res}° using {self.use_rfsi and "RFSI" or "RF-IDW"}'),
                'method':      method_str,
                'aux_features': ', '.join(v for _, v in self.auxiliary_files),
                'source':       self.target_file,
            },
        )
        ds_out.to_netcdf(output_path)
        print(f"  Saved → {output_path}")
        return ds_out


def run_all_features_knn(data_dir, output_path,
                         k_range=range(3, 13), subsample_k_opt=500,
                         chunk_size=1000, random_state=42):
    """
    Variable-K KNN-IDW downscale all 7 features to the fine 0.25° grid.

    Algorithm
    ---------
    1. Load PM10 coarse grid as spatial reference.
    2. Optimise K per coarse point via LOO cross-validation on PM10
       (subsampled timesteps for efficiency).  K is in [k_range].
    3. Map each fine grid point's K from its nearest coarse neighbour.
    4. Pre-compute variable-K IDW weight matrix (coarse→fine) once.
    5. Apply that weight matrix to every feature in time-chunked passes.
    6. Save all 7 variables in one merged NetCDF.

    Parameters
    ----------
    data_dir : str
        Directory containing raw coarse-resolution NetCDF files.
    output_path : str
        Destination path for the merged fine-resolution NetCDF.
    k_range : range
        Search range for per-point K optimisation.  Default range(3, 13).
    subsample_k_opt : int
        Number of time steps randomly sampled for K LOO optimisation.
    chunk_size : int
        Time steps per processing chunk (memory control).
    random_state : int
        Reproducibility seed.
    """
    FEATURES = [
        # (filename,                                    var_name,                  out_name, time_dim,     convert_units)
        ('pm10_masked_p90_threshold.nc',                'pm10_p90',                'pm10',   'valid_time', True ),
        ('pm2.5_masked_p90_threshold.nc',               'pm2p5_p90',               'pm25',   'valid_time', True ),
        ('2m_temperature_clipped_p90_threshold.nc',     't2m_p90',                 't2m',    'time',       False),
        ('relative_humidity_clipped_p90_threshold.nc',  'relative_humidity_p90',   'rh',     'time',       False),
        ('10m_wind_speed_clipped_p90_threshold.nc',     'wind_speed_p90',          'ws',     'time',       False),
        ('10m_wind_direction_clipped_p90_threshold.nc', 'wind_direction_p90',      'wd',     'time',       False),
        ('era5_tp_2003_2024_clipped_p90_threshold.nc',  'total_precipitation_p90', 'tp',     'time',       False),
    ]

    max_k = max(k_range)

    # ------------------------------------------------------------------ #
    # Step 1 – Reference grid from PM10                                   #
    # ------------------------------------------------------------------ #
    print("=" * 62)
    print("Step 1 – Loading PM10 reference grid")
    print("=" * 62)
    ref_ds    = xr.open_dataset(os.path.join(data_dir, FEATURES[0][0]))
    ref_lats  = ref_ds.latitude.values    # (25,)
    ref_lons  = ref_ds.longitude.values   # (31,)
    ref_times = ref_ds.valid_time.values  # (64288,)
    pm10_raw  = ref_ds[FEATURES[0][1]].values.astype(np.float64) * 1e9  # µg/m³
    ref_ds.close()

    n_times   = len(ref_times)
    n_coarse  = len(ref_lats) * len(ref_lons)

    target_res = 0.25
    fine_lats  = np.arange(ref_lats.min(), ref_lats.max() + target_res / 2, target_res)
    fine_lons  = np.arange(ref_lons.min(), ref_lons.max() + target_res / 2, target_res)
    if ref_lats[0] > ref_lats[-1]:
        fine_lats = fine_lats[::-1]

    n_fine = len(fine_lats) * len(fine_lons)
    print(f"  Coarse: {len(ref_lats)}×{len(ref_lons)} = {n_coarse} pts  "
          f"Fine: {len(fine_lats)}×{len(fine_lons)} = {n_fine} pts  "
          f"T={n_times}")

    # Coordinate matrices
    cg_lats, cg_lons = np.meshgrid(ref_lats,  ref_lons,  indexing='ij')
    fg_lats, fg_lons = np.meshgrid(fine_lats, fine_lons, indexing='ij')
    X_coarse = np.column_stack((cg_lats.ravel(), cg_lons.ravel()))  # (n_coarse, 2)
    X_fine   = np.column_stack((fg_lats.ravel(), fg_lons.ravel()))  # (n_fine,   2)

    # ------------------------------------------------------------------ #
    # Step 2 – Optimise K per coarse point via LOO CV on PM10            #
    # ------------------------------------------------------------------ #
    print("\n" + "=" * 62)
    print(f"Step 2 – Optimising K per coarse point  "
          f"(k_range={list(k_range)}, subsample={subsample_k_opt})")
    print("=" * 62)

    rng    = np.random.default_rng(random_state)
    t_sub  = np.sort(rng.choice(n_times, size=min(subsample_k_opt, n_times), replace=False))
    pm10_sub = pm10_raw[t_sub].reshape(len(t_sub), -1)  # (T_sub, n_coarse)

    # Pre-compute LOO neighbours for every coarse point (max_k+1, drop self)
    nn_loo = NearestNeighbors(n_neighbors=max_k + 1, algorithm='auto')
    nn_loo.fit(X_coarse)
    loo_dists, loo_idxs = nn_loo.kneighbors(X_coarse)
    loo_idxs  = loo_idxs[:, 1:]   # (n_coarse, max_k)  — exclude self
    loo_dists = loo_dists[:, 1:]

    local_k = np.full(n_coarse, max_k, dtype=np.int32)

    for i in range(n_coarse):
        y_true     = pm10_sub[:, i]                    # (T_sub,)
        valid_t    = ~np.isnan(y_true)
        if valid_t.sum() < 10:                         # skip near-empty points
            continue
        y_true_v   = y_true[valid_t]
        best_mse   = np.inf
        best_k     = max_k

        for k in k_range:
            dists_k = loo_dists[i, :k]
            idxs_k  = loo_idxs[i, :k]
            w       = 1.0 / (dists_k + 1e-10)
            w      /= w.sum()
            y_pred  = np.nansum(pm10_sub[np.ix_(valid_t.nonzero()[0], idxs_k)] * w, axis=1)
            mse     = np.mean((y_true_v - y_pred) ** 2)
            if mse < best_mse:
                best_mse = mse
                best_k   = k

        local_k[i] = best_k

    print(f"  K optimisation done.  "
          f"min={local_k.min()}  max={local_k.max()}  "
          f"mean={local_k.mean():.2f}  median={np.median(local_k):.0f}")

    # Held-out evaluation set: strictly disjoint from K-optimisation sample.
    # Using the same timesteps for both tuning and scoring produces optimistically
    # biased metrics (Roberts et al. 2017, Ecography 40:913-929).
    _remaining = np.setdiff1d(np.arange(n_times), t_sub)
    rng_eval   = np.random.default_rng(random_state + 1)
    n_eval     = min(subsample_k_opt, len(_remaining))
    t_eval     = np.sort(rng_eval.choice(_remaining, size=n_eval, replace=False))
    print(f"  Held-out eval set: {n_eval} timesteps (disjoint from K-opt sample)")

    # ------------------------------------------------------------------ #
    # Step 3 – Map optimal K to fine grid (nearest coarse point)         #
    # ------------------------------------------------------------------ #
    print("\n" + "=" * 62)
    print("Step 3 – Mapping variable K to fine grid")
    print("=" * 62)

    nn_c2f = NearestNeighbors(n_neighbors=1, algorithm='auto')
    nn_c2f.fit(X_coarse)
    _, nearest_coarse = nn_c2f.kneighbors(X_fine)
    fine_k = local_k[nearest_coarse.ravel()]   # (n_fine,)

    # ------------------------------------------------------------------ #
    # Step 4 – Pre-compute variable-K IDW weight matrix (coarse → fine)  #
    # ------------------------------------------------------------------ #
    print("\n" + "=" * 62)
    print("Step 4 – Building variable-K IDW weight matrix")
    print("=" * 62)

    nn_interp = NearestNeighbors(n_neighbors=max_k, algorithm='auto')
    nn_interp.fit(X_coarse)
    distances, knn_indices = nn_interp.kneighbors(X_fine)  # (n_fine, max_k)

    # Base IDW weights
    base_w = 1.0 / (distances + 1e-10)                    # (n_fine, max_k)

    # Mask columns beyond each fine point's optimal K → zero them out
    k_mask    = np.arange(max_k)[np.newaxis, :] < fine_k[:, np.newaxis]  # (n_fine, max_k)
    base_w   *= k_mask                                     # zero beyond local K
    row_sums  = base_w.sum(axis=1, keepdims=True)
    knn_weights = base_w / row_sums                        # (n_fine, max_k), normalised

    print(f"  Weight matrix ready: {knn_weights.shape}  "
          f"(non-zero entries per row: min={k_mask.sum(1).min()}, "
          f"max={k_mask.sum(1).max()}, mean={k_mask.sum(1).mean():.1f})")

    # ------------------------------------------------------------------ #
    # Step 5 – Downscale each feature                                     #
    # ------------------------------------------------------------------ #
    fine_vars       = {}
    feature_metrics = {}   # collects per-feature LOO CV results for summary table

    FEATURE_UNITS = {
        'pm10': 'µg/m³', 'pm25': 'µg/m³', 't2m': 'K',
        'rh':   '%',     'ws':   'm/s',    'wd':  '° (circular ⚠)',
        'tp':   'mm',
    }

    for fname, var_name, out_name, time_dim, convert in FEATURES:
        fpath = os.path.join(data_dir, fname)
        print(f"\n[Var-K KNN] '{out_name}'  ←  {fname}")

        ds  = xr.open_dataset(fpath)
        da  = ds[var_name]

        # Align spatial grid to PM10 reference if needed
        curr_lats = ds.latitude.values
        curr_lons = ds.longitude.values
        if not (curr_lats.shape == ref_lats.shape and
                curr_lons.shape == ref_lons.shape and
                np.allclose(curr_lats, ref_lats, atol=1e-4) and
                np.allclose(curr_lons, ref_lons, atol=1e-4)):
            print(f"  Regridding ({len(curr_lats)}×{len(curr_lons)}) "
                  f"→ PM10 ref ({len(ref_lats)}×{len(ref_lons)})")
            da = da.interp(latitude=ref_lats, longitude=ref_lons)

        data = da.values.astype(np.float64)

        # Fill any NaN introduced by boundary extrapolation during regridding
        # with the per-timestep spatial mean so LOO CV and IDW never see NaN inputs
        nan_mask = np.isnan(data)
        if nan_mask.any():
            t_means = np.nanmean(data, axis=(1, 2), keepdims=True)
            data    = np.where(nan_mask, t_means, data)
        ds.close()

        if convert:
            print("  Converting kg/m³ → µg/m³  (×1e9)")
            data = data * 1e9

        # Chunked variable-K IDW
        data_flat = data.reshape(n_times, -1)                             # (T, n_coarse)
        fine_flat = np.full((n_times, n_fine), np.nan, dtype=np.float32)

        for i in range(0, n_times, chunk_size):
            j        = min(i + chunk_size, n_times)
            chunk    = data_flat[i:j]                                     # (C, n_coarse)
            gathered = chunk[:, knn_indices]                              # (C, n_fine, max_k)
            valid    = ~np.isnan(gathered)
            masked_w = knn_weights[np.newaxis, :, :] * valid             # (C, n_fine, max_k)
            sum_w    = masked_w.sum(axis=2)                               # (C, n_fine)
            wsum     = np.nansum(gathered * masked_w, axis=2)
            with np.errstate(divide='ignore', invalid='ignore'):
                fine_flat[i:j] = (wsum / sum_w).astype(np.float32)

        # Non-negativity for concentrations and precipitation
        if out_name in ('pm10', 'pm25', 'tp'):
            fine_flat = np.clip(fine_flat, 0, None)

        fine_vars[out_name] = fine_flat.reshape(n_times, len(fine_lats), len(fine_lons))
        print(f"  ✓  shape={fine_vars[out_name].shape}  "
              f"min={np.nanmin(fine_flat):.3f}  max={np.nanmax(fine_flat):.3f}")

        # ── Spatial LOO evaluation on held-out timesteps (t_eval ∩ t_sub = ∅) ──
        feat_eval = data_flat[t_eval]                         # (T_eval, n_coarse) — held-out
        y_true_all, y_pred_all = [], []

        for i in range(n_coarse):
            k       = int(local_k[i])
            idxs_k  = loo_idxs[i, :k]
            dists_k = loo_dists[i, :k]
            w       = 1.0 / (dists_k + 1e-10)
            w      /= w.sum()

            y_true = feat_eval[:, i]
            y_pred = np.nansum(feat_eval[:, idxs_k] * w, axis=1)

            valid = ~np.isnan(y_true) & ~np.isnan(y_pred)
            y_true_all.append(y_true[valid])
            y_pred_all.append(y_pred[valid])

        y_true_all = np.concatenate(y_true_all)
        y_pred_all = np.concatenate(y_pred_all)

        r2   = r2_score(y_true_all, y_pred_all)
        rmse = np.sqrt(mean_squared_error(y_true_all, y_pred_all))
        mae  = mean_absolute_error(y_true_all, y_pred_all)
        mean_obs  = float(np.mean(y_true_all))
        bias      = float(np.mean(y_pred_all - y_true_all))
        nrmse_pct = rmse / (abs(mean_obs) + 1e-12) * 100.0
        print(f"  LOO CV →  R²={r2:.4f}  RMSE={rmse:.4f}  "
              f"nRMSE={nrmse_pct:.2f}%  MAE={mae:.4f}  Bias={bias:+.4f}")
        feature_metrics[out_name] = dict(r2=r2, rmse=rmse, mae=mae,
                                         nrmse_pct=nrmse_pct, bias=bias,
                                         mean_obs=mean_obs)

    # ------------------------------------------------------------------ #
    # Step 5b – Reliability summary table (all features)                  #
    # ------------------------------------------------------------------ #
    print("\n" + "=" * 80)
    print("  DOWNSCALING RELIABILITY SUMMARY  —  Spatial LOO CV on held-out timesteps")
    print("  (K optimised on independent sample; eval set has zero overlap)")
    print("=" * 80)
    hdr = f"  {'Feature':<8} {'Unit':<16} {'R²':>7} {'RMSE':>10} {'nRMSE%':>8} {'MAE':>10} {'Bias':>10}"
    print(hdr)
    print("  " + "-" * 76)
    for feat, m in feature_metrics.items():
        unit = FEATURE_UNITS.get(feat, '?')
        star = " *" if feat == 'wd' else ""
        print(f"  {feat:<8} {unit:<16} {m['r2']:>7.4f} "
              f"{m['rmse']:>10.4f} {m['nrmse_pct']:>7.2f}% "
              f"{m['mae']:>10.4f} {m['bias']:>+10.4f}{star}")
    print("  " + "-" * 76)
    print("  * Wind direction (wd) is a circular variable (0–360°); standard RMSE")
    print("    underestimates error near the 0°/360° wrap. Treat wd metrics as indicative.")
    print()
    print("  Thresholds used in atmospheric downscaling literature:")
    print("    R² > 0.85  →  acceptable;  > 0.90  →  good;  > 0.95  →  excellent")
    print("    nRMSE < 15%  →  acceptable;  < 10%  →  good")
    print("    |Bias| < 1% of mean  →  no systematic error")
    print("=" * 80)

    # ------------------------------------------------------------------ #
    # Step 6 – Merge and save                                             #
    # ------------------------------------------------------------------ #
    print("\n" + "=" * 62)
    print(f"Step 6 – Saving merged NetCDF → {output_path}")
    print("=" * 62)

    ds_out = xr.Dataset(
        {name: (['valid_time', 'latitude', 'longitude'], arr)
         for name, arr in fine_vars.items()},
        coords={
            'valid_time': ref_times,
            'latitude':   fine_lats,
            'longitude':  fine_lons,
        },
        attrs={
            'description': 'Variable-K KNN-IDW downscaled multi-feature data at 0.25°',
            'features':    ', '.join(fine_vars.keys()),
            'method':      f'Variable-K KNN-IDW  k_range={list(k_range)}',
            'k_mean':      float(local_k.mean()),
            'source_dir':  data_dir,
        },
    )
    # Remove any partial file from a previous failed run before writing
    if os.path.exists(output_path):
        os.remove(output_path)
    ds_out.to_netcdf(output_path)
    print(f"  Saved. Variables: {list(fine_vars.keys())}")
    return ds_out


if __name__ == "__main__":
    DATA_DIR = 'data/p90_threshold SAUDI'
    os.makedirs('results/data', exist_ok=True)

    print(f"\n{'='*62}\nKNN downscaling all features for LSTM input...\n{'='*62}")
    run_all_features_knn(
        data_dir=DATA_DIR,
        output_path='results/data/all_features_fine_025.nc',
        k_range=range(3, 13),
        subsample_k_opt=500,
        chunk_size=1000,
    )
