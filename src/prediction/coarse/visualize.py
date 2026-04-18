import torch
import matplotlib.pyplot as plt
import numpy as np
import os
import seaborn as sns
from src.prediction.coarse.model import PM10Forecaster
from src.prediction.coarse.preprocessing import PM10Preprocessor
from sklearn.metrics import mean_squared_error, mean_absolute_error

class PM10Visualizer:
    def __init__(self, data_path, model_path='results/models/coarse/best_model.pth', output_dir='results/prediction/coarse'):
        self.data_path = data_path
        self.model_path = model_path
        self.output_dir = output_dir
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        os.makedirs(output_dir, exist_ok=True)
        
    def run(self):
        print("Loading data and model...")
        preprocessor = PM10Preprocessor(self.data_path, sequence_length=24, prediction_horizon=8)
        _, _, test_loader = preprocessor.prepare_loaders(batch_size=64)
        
        sample_X, _ = next(iter(test_loader))
        input_dim = sample_X.shape[2]
        
        model = PM10Forecaster(input_dim=input_dim, prediction_horizon=8).to(self.device)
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
                
                # Output: (Batch, Horizon, Feat)
                # Input: (Batch, Seq, Feat)
                predictions.append(output.cpu().numpy())
                actuals.append(y_batch.numpy())
                inputs.append(X_batch.cpu().numpy())
                
        predictions = np.concatenate(predictions, axis=0)
        actuals = np.concatenate(actuals, axis=0)
        inputs = np.concatenate(inputs, axis=0)
        
        scaler = preprocessor.scaler
        
        # Inverse transform
        # We need to reshape to (N_samples * Time, Features) to inverse transform
        # Then reshape back
        
        def inverse_3d(data_3d):
            N, T, F = data_3d.shape
            flat = data_3d.reshape(N*T, F)
            inv_flat = scaler.inverse_transform(flat)
            return inv_flat.reshape(N, T, F)
            
        print("Inverse transforming...")
        preds_inv = inverse_3d(predictions)
        act_inv = inverse_3d(actuals)
        inp_inv = inverse_3d(inputs)
        
        self.plot_metrics(preds_inv, act_inv)
        self.plot_time_series_example(inp_inv, preds_inv, act_inv)
        self.plot_spatial_error(preds_inv, act_inv)

    def plot_metrics(self, preds, acts):
        # Calculate MSE/MAE per Forecast Step (1 to 8)
        # Shape: (N, 8, F) -> Mean over N and F
        mse_per_step = list(np.mean((preds - acts)**2, axis=(0, 2)))
        mae_per_step = list(np.mean(np.abs(preds - acts), axis=(0, 2)))
        
        steps = np.arange(1, 9)
        
        plt.figure(figsize=(12, 5))
        
        plt.subplot(1, 2, 1)
        plt.plot(steps, mse_per_step, marker='o')
        plt.title('MSE per Forecast Step (3-hr resolution)')
        plt.xlabel('Step Ahead')
        plt.ylabel('MSE')
        plt.grid(True)
        
        plt.subplot(1, 2, 2)
        plt.plot(steps, mae_per_step, marker='o', color='orange')
        plt.title('MAE per Forecast Step (3-hr resolution)')
        plt.xlabel('Step Ahead')
        plt.ylabel('MAE')
        plt.grid(True)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'metrics_by_step.png'))
        plt.close()
        
    def plot_time_series_example(self, inputs, preds, acts):
        # Pick a random sample and a specific pixel
        idx = 0
        pixel_idx = 0
        
        # Input history: (24)
        input_seq = inputs[idx, :, pixel_idx]
        # Actual future: (8) following input
        act_seq = acts[idx, :, pixel_idx]
        # Predicted future: (8)
        pred_seq = preds[idx, :, pixel_idx]
        
        # X-axis time
        t_input = np.arange(0, 24)
        t_future = np.arange(24, 32)
        
        plt.figure(figsize=(12, 6))
        plt.plot(t_input, input_seq, label='History (3 Days)', color='blue')
        plt.plot(t_future, act_seq, label='Actual Future (1 Day)', color='green', linestyle='--')
        plt.plot(t_future, pred_seq, label='Predicted Future', color='red')
        
        plt.axvline(x=24, color='gray', linestyle=':', label='Forecast Start')
        plt.title(f'Multi-Step Forecast Example (Pixel {pixel_idx})')
        plt.xlabel('Time Step (3-hr intervals)')
        plt.ylabel('PM10 (µg/m³)')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.savefig(os.path.join(self.output_dir, 'forecast_example.png'))
        plt.close()

    def plot_spatial_error(self, preds, acts):
        # RMS Error per pixel (averaged over all time steps and samples)
        # Shape: (N, 8, F) -> Mean over N and 8 -> (F)
        rmse_per_pixel = np.sqrt(np.mean((preds - acts)**2, axis=(0, 1)))
        
        plt.figure(figsize=(10, 5))
        plt.plot(rmse_per_pixel)
        plt.title('RMSE per Pixel (Test Set Average)')
        plt.xlabel('Pixel Index')
        plt.ylabel('RMSE (µg/m³)')
        plt.grid(True)
        plt.savefig(os.path.join(self.output_dir, 'spatial_rmse.png'))
        plt.close()
        
        print(f"Plots saved to {self.output_dir}")

if __name__ == "__main__":
    viz = PM10Visualizer('data/PM10_p99_threshold.nc')
    viz.run()
