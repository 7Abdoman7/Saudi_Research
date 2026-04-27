import torch
import torch.nn as nn
import torch.optim as optim
import os
import pickle
import matplotlib.pyplot as plt
from tqdm import tqdm
from src.prediction.fine.preprocessing import PM10Preprocessor
from src.prediction.fine.model import PM10Forecaster

MERGED_DATA_PATH = 'results/data/all_features_fine_025.nc'


class PM10Trainer:
    def __init__(self, data_path=None, output_dir='results/models/fine',
                 pixel_subsample=2000):
        """
        Parameters
        ----------
        data_path : str
            Path to merged multi-feature NetCDF (all_features_fine_025.nc).
        output_dir : str
            Directory for saved model weights and scalers.
        pixel_subsample : int or None
            Number of spatial pixels to sample per training epoch.
            None = use all pixels (very slow / memory-heavy).
        """
        self.data_path       = data_path or MERGED_DATA_PATH
        self.output_dir      = output_dir
        self.pixel_subsample = pixel_subsample
        self.device          = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

        os.makedirs(output_dir, exist_ok=True)

        # Hyperparams
        self.batch_size    = 256
        self.learning_rate = 1e-3
        self.num_epochs    = 20

    def setup(self):
        print("Setting up data loaders...")
        self.preprocessor = PM10Preprocessor(
            merged_file=self.data_path,
            sequence_length=24,       # 3 days  (3-hourly data)
            prediction_horizon=8,     # 1 day   (3-hourly data)
            pixel_subsample=self.pixel_subsample,
        )
        self.train_loader, self.val_loader, self.test_loader = \
            self.preprocessor.prepare_loaders(self.batch_size)

        # Infer input / output dim from one batch
        sample_X, sample_y = next(iter(self.train_loader))
        input_dim  = sample_X.shape[2]   # n_features = 7
        output_dim = sample_y.shape[2]   # n_features = 7  (predict all features)
        print(f"Input dim: {input_dim}  Output dim: {output_dim}")

        print("Initialising model...")
        self.model = PM10Forecaster(
            input_dim=input_dim,
            hidden_dim=128,
            num_layers=2,
            output_dim=output_dim,
            prediction_horizon=8,
        ).to(self.device)

        self.criterion = nn.MSELoss()
        self.optimizer = optim.Adam(self.model.parameters(), lr=self.learning_rate)
        self.history   = {'train_loss': [], 'val_loss': []}

    def train(self):
        print(f"Training on {self.device}  ({self.num_epochs} epochs)...")
        best_val_loss = float('inf')

        for epoch in range(self.num_epochs):
            self.model.train()
            train_loss = 0.0

            pbar = tqdm(self.train_loader, desc=f"Epoch {epoch+1}/{self.num_epochs}")
            for X_batch, y_batch in pbar:
                X_batch = X_batch.to(self.device)
                y_batch = y_batch.to(self.device)

                self.optimizer.zero_grad()
                output = self.model(X_batch)
                loss   = self.criterion(output, y_batch)
                loss.backward()
                self.optimizer.step()

                train_loss += loss.item() * X_batch.size(0)
                pbar.set_postfix({'loss': f'{loss.item():.4f}'})

            train_loss /= len(self.train_loader.dataset)
            self.history['train_loss'].append(train_loss)

            val_loss = self._validate()
            self.history['val_loss'].append(val_loss)

            print(f"Epoch {epoch+1}: train={train_loss:.4f}  val={val_loss:.4f}")

            if val_loss < best_val_loss:
                best_val_loss = val_loss
                torch.save(
                    self.model.state_dict(),
                    os.path.join(self.output_dir, 'best_model.pth'),
                )
                with open(os.path.join(self.output_dir, 'scalers.pkl'), 'wb') as f:
                    pickle.dump(self.preprocessor.scalers, f)
                print(f"  → Saved best model (val={val_loss:.4f})")

        self._plot_history()

    def _validate(self):
        self.model.eval()
        val_loss = 0.0
        with torch.no_grad():
            for X_batch, y_batch in self.val_loader:
                X_batch = X_batch.to(self.device)
                y_batch = y_batch.to(self.device)
                output  = self.model(X_batch)
                val_loss += self.criterion(output, y_batch).item() * X_batch.size(0)
        return val_loss / len(self.val_loader.dataset)

    def _plot_history(self):
        plt.figure(figsize=(10, 5))
        plt.plot(self.history['train_loss'], label='Train Loss')
        plt.plot(self.history['val_loss'],   label='Val Loss')
        plt.title('Training History (Fine LSTM — all features)')
        plt.xlabel('Epoch')
        plt.ylabel('MSE Loss')
        plt.legend()
        plt.savefig(os.path.join(self.output_dir, 'training_curve.png'))
        plt.close()


if __name__ == "__main__":
    trainer = PM10Trainer()
    trainer.setup()
    trainer.train()
