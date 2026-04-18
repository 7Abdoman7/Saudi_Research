import torch
import matplotlib.pyplot as plt
import numpy as np
import os
import pickle
from src.prediction.fine.model import PM10Forecaster
from src.prediction.fine.preprocessing import PM10Preprocessor

class PM10Visualizer:
    def __init__(self, data_path=None, feature_specs=None, 
                 model_path='results/models/fine/best_model.pth', 
                 output_dir='results/prediction/fine'):
        self.data_path = data_path
        self.feature_specs = feature_specs
        self.model_path = model_path
        self.output_dir = output_dir
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        os.makedirs(output_dir, exist_ok=True)
        
    def run(self):
        print("Loading data and model...")
        preprocessor = PM10Preprocessor(
            input_file=self.data_path, 
            feature_specs=self.feature_specs,
            sequence_length=24, 
            prediction_horizon=8
        )
        _, _, test_loader = preprocessor.prepare_loaders(batch_size=32)
        
        # Load scalers saved during training if available
        scaler_path = os.path.join(os.path.dirname(self.model_path), 'scalers.pkl')
        if os.path.exists(scaler_path):
            with open(scaler_path, 'rb') as f:
                preprocessor.scalers = pickle.load(f)
            print("Loaded saved scalers.")
        
        sample_X, _ = next(iter(test_loader))
        input_dim = sample_X.shape[2]
        
        model = PM10Forecaster(input_dim=input_dim, hidden_dim=128, prediction_horizon=8).to(self.device)
        model.load_state_dict(torch.load(self.model_path, map_location=self.device))
        model.eval()
        
        predictions = []
        actuals = []
        inputs = []
        
        print("Running predictions on test set...")
        with torch.no_grad():
            for X_batch, y_batch in test_loader:
                X_batch = X_batch.to(self.device)
                output = model(X_batch) 
                
                predictions.append(output.cpu().numpy())
                actuals.append(y_batch.numpy())
                inputs.append(X_batch.cpu().numpy())
                
        predictions = np.concatenate(predictions, axis=0)
        actuals = np.concatenate(actuals, axis=0)
        inputs = np.concatenate(inputs, axis=0)
        
        def inverse_3d(data_3d):
            N, T, TotalDim = data_3d.shape
            n_pixels = preprocessor.n_pixels
            n_features = preprocessor.n_features
            
            # Result placeholder
            inv_data = np.zeros_like(data_3d)
            
            for f in range(n_features):
                s = f * n_pixels
                e = (f + 1) * n_pixels
                scaler = preprocessor.scalers[f]
                
                feat_slice = data_3d[:, :, s:e] # (N, T, n_pixels)
                feat_flat = feat_slice.reshape(N*T, n_pixels)
                feat_inv = scaler.inverse_transform(feat_flat)
                inv_data[:, :, s:e] = feat_inv.reshape(N, T, n_pixels)
                
            return inv_data
            
        print("Inverse transforming...")
        preds_inv = inverse_3d(predictions)
        act_inv = inverse_3d(actuals)
        inp_inv = inverse_3d(inputs)
        
        self.plot_metrics(preds_inv, act_inv)
        self.plot_time_series_example(inp_inv, preds_inv, act_inv)
        self.plot_spatial_error(preds_inv, act_inv)

    def plot_metrics(self, preds, acts):
        # We only care about PM10 (the first feature) for metrics if multi-feature
        # But actually metrics on all pixels combined is standard.
        # preds: (N, Horizon, Pixels*Features)
        # acts: (N, Horizon, Pixels*Features)
        
        mse_per_step = list(np.mean((preds - acts)**2, axis=(0, 2)))
        mae_per_step = list(np.mean(np.abs(preds - acts), axis=(0, 2)))
        steps = np.arange(1, preds.shape[1] + 1)
        
        plt.figure(figsize=(12, 5))
        plt.subplot(1, 2, 1)
        plt.plot(steps, mse_per_step, marker='o')
        plt.title('MSE per Forecast Step (Fine)')
        plt.xlabel('Step')
        
        plt.subplot(1, 2, 2)
        plt.plot(steps, mae_per_step, marker='o', color='orange')
        plt.title('MAE per Forecast Step (Fine)')
        plt.xlabel('Step')
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'metrics_by_step.png'))
        plt.close()
        
    def plot_time_series_example(self, inputs, preds, acts):
        idx = 0
        pixel_idx = 100 # Example pixel
        
        # Plotting first feature (PM10)
        input_seq = inputs[idx, :, pixel_idx]
        act_seq = acts[idx, :, pixel_idx]
        pred_seq = preds[idx, :, pixel_idx]
        
        seq_len = inputs.shape[1]
        horizon = preds.shape[1]
        
        t_input = np.arange(0, seq_len)
        t_future = np.arange(seq_len, seq_len + horizon)
        
        plt.figure(figsize=(12, 6))
        plt.plot(t_input, input_seq, label='History', color='blue')
        plt.plot(t_future, act_seq, label='Actual', color='green', linestyle='--')
        plt.plot(t_future, pred_seq, label='Predicted', color='red')
        plt.axvline(x=seq_len, color='gray', linestyle=':')
        plt.title(f'Multi-Step Forecast Example (Fine Pixel {pixel_idx})')
        plt.xlabel('Time Step')
        plt.ylabel('PM10')
        plt.legend()
        plt.savefig(os.path.join(self.output_dir, 'forecast_example.png'))
        plt.close()

    def plot_spatial_error(self, preds, acts):
        # Calculate RMSE per pixel for the PM10 feature
        # acts shape (N, T, Pixels*Features)
        n_pixels = acts.shape[2] // (len(preds.shape) - 1) # simple heuristic if 1 feature
        # Better: just take first n_pixels
        # We'll assume PM10 is first feature
        
        rmse_per_pixel = np.sqrt(np.mean((preds - acts)**2, axis=(0, 1)))
        
        plt.figure(figsize=(10, 5))
        plt.plot(rmse_per_pixel)
        plt.title('RMSE per Feature-Dimension (Fine Test Set)')
        plt.xlabel('Feature Index')
        plt.savefig(os.path.join(self.output_dir, 'spatial_rmse.png'))
        plt.close()
        print(f"Plots saved to {self.output_dir}")

if __name__ == "__main__":
    DATA_PATH = 'results/data/pm10_variable_k_downscaled_025.nc'
    if not os.path.exists(DATA_PATH):
        DATA_PATH = 'results/data/pm10_p90_downscaled_025.nc'

    viz = PM10Visualizer(data_path=DATA_PATH)
    viz.run()
