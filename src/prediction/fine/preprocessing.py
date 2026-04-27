import xarray as xr
import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader
from sklearn.preprocessing import MinMaxScaler
import pickle


# Feature order must match run_all_features_knn() output
FEATURE_NAMES = ['pm10', 'pm25', 't2m', 'rh', 'ws', 'wd', 'tp']


class SpatiotemporalDataset(Dataset):
    """
    Lazy sequence dataset — never materialises all sequences at once.

    data   : np.ndarray, shape (n_times, n_pixels, n_features), float32
    pairs  : list of (pixel_idx, time_idx) — starting time step of each sequence
    seq_len: number of input time steps  (3 days = 24 × 3-h steps)
    horizon: number of output time steps (1 day  =  8 × 3-h steps)
    """

    def __init__(self, data, pairs, seq_len, horizon):
        self.data    = data
        self.pairs   = pairs
        self.seq_len = seq_len
        self.horizon = horizon

    def __len__(self):
        return len(self.pairs)

    def __getitem__(self, idx):
        p, t = self.pairs[idx]
        X = self.data[t            : t + self.seq_len,           p, :]   # (seq_len, F)
        y = self.data[t + self.seq_len : t + self.seq_len + self.horizon, p, :]  # (horizon, F)
        return torch.from_numpy(X), torch.from_numpy(y)


class PM10Preprocessor:
    """
    Multi-feature preprocessor for the fine-resolution LSTM.

    Loads the merged NetCDF produced by run_all_features_knn(), reshapes
    to (n_times, n_pixels, n_features), normalises per-feature, and
    returns DataLoaders backed by SpatiotemporalDataset (lazy sequences).

    Parameters
    ----------
    merged_file : str
        Path to the merged fine-resolution NetCDF
        (variables: pm10, pm25, t2m, rh, ws, wd, tp).
    sequence_length : int
        Input sequence length in time steps. Default 24 = 3 days (3-hourly data).
    prediction_horizon : int
        Output length in time steps. Default 8 = 1 day (3-hourly data).
    train_split : float
    val_split   : float
    pixel_subsample : int or None
        If set, randomly sample this many spatial pixels for training.
        Reduces memory and speeds up training. None = use all pixels.
    random_seed : int
        Reproducibility seed for pixel subsampling.
    """

    def __init__(self, merged_file, sequence_length=24, prediction_horizon=8,
                 train_split=0.7, val_split=0.15,
                 pixel_subsample=None, random_seed=42,
                 # Legacy single-file params kept for backwards compat (ignored)
                 input_file=None, feature_specs=None):
        self.merged_file       = merged_file
        self.sequence_length   = sequence_length
        self.prediction_horizon = prediction_horizon
        self.train_split       = train_split
        self.val_split         = val_split
        self.pixel_subsample   = pixel_subsample
        self.random_seed       = random_seed

        self.data     = None   # (n_times, n_pixels, n_features), float32
        self.scalers  = []     # one MinMaxScaler per feature
        self.n_times  = 0
        self.n_pixels = 0
        self.n_features = 0
        self.n_lats   = 0
        self.n_lons   = 0

    # ------------------------------------------------------------------
    # Loading
    # ------------------------------------------------------------------

    def load_data(self):
        """
        Load merged NetCDF and return (n_times, n_pixels, n_features) float32.
        """
        print(f"Loading merged file: {self.merged_file}")
        ds = xr.open_dataset(self.merged_file)

        self.n_times = ds.dims['valid_time']
        self.n_lats  = ds.dims['latitude']
        self.n_lons  = ds.dims['longitude']
        self.n_pixels = self.n_lats * self.n_lons

        arrays = []
        for name in FEATURE_NAMES:
            if name not in ds:
                raise ValueError(
                    f"Variable '{name}' missing from {self.merged_file}. "
                    f"Available: {list(ds.data_vars)}"
                )
            arr = ds[name].values.reshape(self.n_times, -1).astype(np.float32)
            # Replace NaNs with column (pixel) mean
            col_means = np.nanmean(arr, axis=0)
            nan_mask = np.isnan(arr)
            arr[nan_mask] = np.take(col_means, np.where(nan_mask)[1])
            arrays.append(arr)

        ds.close()

        # Stack → (n_times, n_pixels, n_features)
        self.data = np.stack(arrays, axis=2)   # (T, P, F)
        self.n_features = len(FEATURE_NAMES)

        print(f"Loaded: {self.data.shape}  "
              f"(times={self.n_times}, pixels={self.n_pixels}, features={self.n_features})")
        return self.data

    # ------------------------------------------------------------------
    # Normalisation
    # ------------------------------------------------------------------

    def _fit_scalers(self, train_data):
        """
        Fit one MinMaxScaler per feature on the training time slice.

        train_data : (n_train_times, n_pixels, n_features)
        Returns scaled copy of self.data.
        """
        self.scalers = []
        data_scaled = self.data.copy()

        n_train = train_data.shape[0]

        for f in range(self.n_features):
            # Flatten (time, pixels) for fitting → (n_train * n_pixels, 1)
            train_f = train_data[:, :, f].reshape(-1, 1)
            scaler  = MinMaxScaler()
            scaler.fit(train_f)
            # Transform full dataset
            all_f = self.data[:, :, f].reshape(-1, 1)
            data_scaled[:, :, f] = scaler.transform(all_f).reshape(self.n_times, self.n_pixels)
            self.scalers.append(scaler)

        return data_scaled

    # ------------------------------------------------------------------
    # DataLoader preparation
    # ------------------------------------------------------------------

    def prepare_loaders(self, batch_size=256):
        """
        Build train / val / test DataLoaders.

        Returns (train_loader, val_loader, test_loader).
        Also sets self.scalers, self.n_features.
        """
        if self.data is None:
            self.load_data()

        seq_len  = self.sequence_length
        horizon  = self.prediction_horizon
        n_t      = self.n_times
        n_p      = self.n_pixels

        # Time-based split indices
        t_train_end = int(n_t * self.train_split)
        t_val_end   = int(n_t * (self.train_split + self.val_split))

        train_raw = self.data[:t_train_end]
        data_scaled = self._fit_scalers(train_raw)

        # Valid time start indices (same for all pixels)
        max_t_train = t_train_end - seq_len - horizon + 1
        max_t_val   = t_val_end   - seq_len - horizon + 1
        max_t_test  = n_t         - seq_len - horizon + 1

        rng = np.random.default_rng(self.random_seed)

        # Pixel indices for each split
        if self.pixel_subsample is not None:
            train_pixels = rng.choice(n_p, size=min(self.pixel_subsample, n_p), replace=False)
        else:
            train_pixels = np.arange(n_p)
        val_pixels  = np.arange(n_p)   # always evaluate all pixels
        test_pixels = np.arange(n_p)

        def make_pairs(pixels, t_start, t_end):
            pairs = []
            for p in pixels:
                for t in range(t_start, t_end):
                    pairs.append((p, t))
            return pairs

        print("Building sequence index pairs...")
        train_pairs = make_pairs(train_pixels, 0,            max_t_train)
        val_pairs   = make_pairs(val_pixels,   t_train_end,  max_t_val)
        test_pairs  = make_pairs(test_pixels,  t_val_end,    max_t_test)

        print(f"  Train: {len(train_pairs):,} sequences "
              f"({len(train_pixels)} pixels × {max_t_train} time starts)")
        print(f"  Val:   {len(val_pairs):,} sequences")
        print(f"  Test:  {len(test_pairs):,} sequences")

        train_ds = SpatiotemporalDataset(data_scaled, train_pairs, seq_len, horizon)
        val_ds   = SpatiotemporalDataset(data_scaled, val_pairs,   seq_len, horizon)
        test_ds  = SpatiotemporalDataset(data_scaled, test_pairs,  seq_len, horizon)

        train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True,  num_workers=0)
        val_loader   = DataLoader(val_ds,   batch_size=batch_size, shuffle=False, num_workers=0)
        test_loader  = DataLoader(test_ds,  batch_size=batch_size, shuffle=False, num_workers=0)

        return train_loader, val_loader, test_loader
