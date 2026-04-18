import xarray as xr
import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader
from sklearn.preprocessing import MinMaxScaler
import pandas as pd


class PM10Dataset(Dataset):
    def __init__(self, sequences, targets):
        self.sequences = sequences
        self.targets = targets

    def __len__(self):
        return len(self.sequences)

    def __getitem__(self, idx):
        return torch.FloatTensor(self.sequences[idx]), torch.FloatTensor(self.targets[idx])


class PM10Preprocessor:
    def __init__(self, input_file=None, sequence_length=24, prediction_horizon=8,
                 train_split=0.7, val_split=0.15, feature_specs=None):
        """
        Parameters
        ----------
        input_file : str, optional
            Path to a single downscaled NetCDF file (legacy single-feature mode).
        sequence_length : int
            Number of time steps per input sequence.
        prediction_horizon : int
            Number of future time steps to predict.
        train_split : float
            Fraction of data for training.
        val_split : float
            Fraction of data for validation.
        feature_specs : list of (str, str, bool), optional
            List of (file_path, variable_name, convert_units) tuples.
            Takes precedence over input_file when provided.
            convert_units: if True, multiply by 1e9 (kg/m³ → µg/m³).
        """
        self.input_file = input_file
        self.feature_specs = feature_specs
        self.sequence_length = sequence_length
        self.prediction_horizon = prediction_horizon
        self.train_split = train_split
        self.val_split = val_split
        
        # Unified scaling
        self.scaler = MinMaxScaler()
        
        # Grid info (filled during loading)
        self.n_times = 0
        self.n_lats = 0
        self.n_lons = 0
        self.n_pixels = 0
        self.n_features = 0

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _clean_flat(self, flat):
        """Interpolate NaNs column-wise and fill remaining with 0."""
        df = pd.DataFrame(flat)
        df = df.interpolate(method='linear', limit_direction='both')
        return df.fillna(0).values

    def _load_variable(self, ds, var_name, convert_units, ref_lats=None, ref_lons=None):
        """
        Load one variable from an open dataset.

        Optionally converts units and interpolates onto a reference grid
        when the variable's grid differs from the reference.

        Returns numpy array of shape (Time, lat, lon).
        """
        if var_name not in ds:
            raise ValueError(
                f"Variable '{var_name}' not found. Available: {list(ds.data_vars)}"
            )

        da = ds[var_name]

        if convert_units:
            print(f"    Converting {var_name} from kg/m³ to µg/m³...")
            da = da * 1e9

        if ref_lats is not None:
            curr_lats = ds.latitude.values
            curr_lons = ds.longitude.values
            if not (np.allclose(curr_lats, ref_lats) and np.allclose(curr_lons, ref_lons)):
                print(
                    f"    Interpolating grid "
                    f"({len(curr_lats)}×{len(curr_lons)}) → "
                    f"({len(ref_lats)}×{len(ref_lons)})..."
                )
                da = da.interp(latitude=ref_lats, longitude=ref_lons)

        return da.values

    # ------------------------------------------------------------------
    # Public data-loading interface
    # ------------------------------------------------------------------

    def load_data(self):
        """
        Load and preprocess all features.

        Returns array of shape (Time, n_pixels * n_features).
        """
        if self.feature_specs is not None:
            return self._load_multi_feature()
        return self._load_single_feature()

    def _load_single_feature(self):
        """Legacy single-file mode — auto-detects the variable name."""
        print(f"Loading data from {self.input_file}...")
        try:
            ds = xr.open_dataset(self.input_file)
        except Exception as e:
            raise FileNotFoundError(f"Could not open {self.input_file}: {e}")

        # Prefer downscaled outputs; fall back to raw variables
        candidates = [
            'pm10_p90_downscaled', 'pm2p5_p90_downscaled',
            'pm10_downscaled', 'pm10_p90', 'pm2p5_p90', 'pm10_p99',
        ]
        var_name = next((v for v in candidates if v in ds), None)
        if var_name is None:
            raise ValueError(
                f"No known variable found. Available: {list(ds.data_vars)}"
            )

        data = ds[var_name].values
        if np.nanmean(data) < 1.0:
            print("Warning: values < 1 detected — converting kg/m³ to µg/m³...")
            data = data * 1e9

        self.n_times, self.n_lats, self.n_lons = data.shape
        self.n_features = 1
        self.n_pixels = self.n_lats * self.n_lons

        ds.close()
        self.data_clean = self._clean_flat(data.reshape(self.n_times, -1))
        return self.data_clean

    def _load_multi_feature(self):
        """Load and spatially-align multiple feature files, then stack."""
        print(f"Loading {len(self.feature_specs)} feature(s)...")
        feature_arrays = []
        ref_lats = ref_lons = None

        for i, (file_path, var_name, convert_units) in enumerate(self.feature_specs):
            print(f"  [{i+1}/{len(self.feature_specs)}] '{var_name}' from {file_path}...")
            try:
                ds = xr.open_dataset(file_path)
            except Exception as e:
                raise FileNotFoundError(f"Could not open {file_path}: {e}")

            data = self._load_variable(ds, var_name, convert_units, ref_lats, ref_lons)

            if i == 0:
                ref_lats = ds.latitude.values
                ref_lons = ds.longitude.values
                self.n_times, self.n_lats, self.n_lons = data.shape

            ds.close()

            flat = data.reshape(self.n_times, -1)   # (Time, n_pixels)
            feature_arrays.append(self._clean_flat(flat))

        # Concatenate along the feature axis → (Time, n_pixels * n_features)
        self.data_clean = np.concatenate(feature_arrays, axis=1)
        self.n_features = len(feature_arrays)
        self.n_pixels = self.n_lats * self.n_lons
        print(
            f"Stacked shape: {self.data_clean.shape} "
            f"({self.n_features} feature(s), {self.n_pixels} pixels each)"
        )
        return self.data_clean

    # ------------------------------------------------------------------
    # Sequence creation
    # ------------------------------------------------------------------

    def create_sequences(self, data):
        print("Creating sequences (this may take a moment for large data)...")
        X, y = [], []
        total_len = len(data)
        for i in range(total_len - self.sequence_length - self.prediction_horizon + 1):
            X.append(data[i: i + self.sequence_length])
            y.append(data[i + self.sequence_length: i + self.sequence_length + self.prediction_horizon])
        return np.array(X), np.array(y)

    # ------------------------------------------------------------------
    # DataLoader preparation
    # ------------------------------------------------------------------

    def prepare_loaders(self, batch_size=32):
        data = self.load_data()

        print(f"Data shape: {data.shape}")

        split_idx = int(self.n_times * self.train_split)
        train_data = data[:split_idx]

        # Per-feature normalization: each feature occupies n_pixels columns
        data_scaled = np.empty_like(data, dtype=np.float64)
        self.scalers = []
        for f in range(self.n_features):
            s = f * self.n_pixels
            e = (f + 1) * self.n_pixels
            scaler = MinMaxScaler()
            scaler.fit(train_data[:, s:e])
            data_scaled[:, s:e] = scaler.transform(data[:, s:e])
            self.scalers.append(scaler)

        X, y = self.create_sequences(data_scaled)

        n_samples = len(X)
        n_train = int(n_samples * self.train_split)
        n_val = int(n_samples * self.val_split)

        X_train, y_train = X[:n_train], y[:n_train]
        X_val,   y_val   = X[n_train:n_train + n_val], y[n_train:n_train + n_val]
        X_test,  y_test  = X[n_train + n_val:], y[n_train + n_val:]

        print(f"Train shapes: X={X_train.shape}, y={y_train.shape}")
        print(f"Val shapes:   X={X_val.shape},   y={y_val.shape}")
        print(f"Test shapes:  X={X_test.shape},  y={y_test.shape}")

        train_loader = DataLoader(PM10Dataset(X_train, y_train), batch_size=batch_size, shuffle=True)
        val_loader   = DataLoader(PM10Dataset(X_val,   y_val),   batch_size=batch_size, shuffle=False)
        test_loader  = DataLoader(PM10Dataset(X_test,  y_test),  batch_size=batch_size, shuffle=False)

        return train_loader, val_loader, test_loader


if __name__ == "__main__":
    RESULTS_DIR = 'results/data'

    # Multi-feature example: use all downscaled outputs from pipeline.py
    feature_specs = [
        (f'{RESULTS_DIR}/pm10_p90_downscaled_025.nc',              'pm10_p90_downscaled',              False),
        (f'{RESULTS_DIR}/t2m_p90_downscaled_025.nc',               't2m_p90_downscaled',               False),
        (f'{RESULTS_DIR}/relative_humidity_p90_downscaled_025.nc', 'relative_humidity_p90_downscaled', False),
        (f'{RESULTS_DIR}/wind_speed_p90_downscaled_025.nc',        'wind_speed_p90_downscaled',        False),
    ]
    preprocessor = PM10Preprocessor(feature_specs=feature_specs)
    train_dl, val_dl, test_dl = preprocessor.prepare_loaders()
