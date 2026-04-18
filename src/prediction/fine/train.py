import torch
import torch.nn as nn
import torch.optim as optim
import os
import matplotlib.pyplot as plt
from tqdm import tqdm
from src.prediction.fine.preprocessing import PM10Preprocessor
from src.prediction.fine.model import PM10Forecaster

class PM10Trainer:
    def __init__(self, data_path=None, feature_specs=None, output_dir='results/models/fine'):
        self.data_path = data_path
        self.feature_specs = feature_specs
        self.output_dir = output_dir
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        os.makedirs(output_dir, exist_ok=True)
        
        # Hyperparams
        self.batch_size = 32
        self.learning_rate = 1e-3
        self.num_epochs = 20
        self.input_dim = None 
        
    def setup(self):
        print("Setting up data loaders...")
        self.preprocessor = PM10Preprocessor(
            input_file=self.data_path, 
            feature_specs=self.feature_specs,
            sequence_length=24, 
            prediction_horizon=8
        )
        self.train_loader, self.val_loader, self.test_loader = self.preprocessor.prepare_loaders(self.batch_size)
        
        sample_X, _ = next(iter(self.train_loader))
        self.input_dim = sample_X.shape[2]
        print(f"Input Feature Dimension: {self.input_dim}")
        
        print("Initializing Model...")
        self.model = PM10Forecaster(input_dim=self.input_dim, hidden_dim=128, prediction_horizon=8).to(self.device)
        
        self.criterion = nn.MSELoss()
        self.optimizer = optim.Adam(self.model.parameters(), lr=self.learning_rate)
        
        self.history = {'train_loss': [], 'val_loss': []}
        
    def train(self):
        print(f"Starting training on {self.device}...")
        best_val_loss = float('inf')
        
        for epoch in range(self.num_epochs):
            self.model.train()
            train_loss = 0.0
            
            pbar = tqdm(self.train_loader, desc=f"Epoch {epoch+1}/{self.num_epochs}")
            for X_batch, y_batch in pbar:
                X_batch, y_batch = X_batch.to(self.device), y_batch.to(self.device)
                
                self.optimizer.zero_grad()
                output = self.model(X_batch)
                loss = self.criterion(output, y_batch)
                
                loss.backward()
                self.optimizer.step()
                
                train_loss += loss.item() * X_batch.size(0)
                pbar.set_postfix({'loss': loss.item()})
                
            train_loss /= len(self.train_loader.dataset)
            self.history['train_loss'].append(train_loss)
            
            val_loss = self.validate()
            self.history['val_loss'].append(val_loss)
            
            print(f"Epoch {epoch+1}: Train Loss: {train_loss:.4f}, Val Loss: {val_loss:.4f}")
            
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                torch.save(self.model.state_dict(), os.path.join(self.output_dir, 'best_model.pth'))
                # Also save scaler info for inference/viz
                import pickle
                with open(os.path.join(self.output_dir, 'scalers.pkl'), 'wb') as f:
                    pickle.dump(self.preprocessor.scalers, f)
                
        self.plot_history()
        
    def validate(self):
        self.model.eval()
        val_loss = 0.0
        with torch.no_grad():
            for X_batch, y_batch in self.val_loader:
                X_batch, y_batch = X_batch.to(self.device), y_batch.to(self.device)
                output = self.model(X_batch)
                loss = self.criterion(output, y_batch)
                val_loss += loss.item() * X_batch.size(0)
                
        val_loss /= len(self.val_loader.dataset)
        return val_loss
    
    def plot_history(self):
        plt.figure(figsize=(10, 5))
        plt.plot(self.history['train_loss'], label='Train Loss')
        plt.plot(self.history['val_loss'], label='Val Loss')
        plt.title('Training History (Fine)')
        plt.xlabel('Epoch')
        plt.ylabel('MSE Loss')
        plt.legend()
        plt.savefig(os.path.join(self.output_dir, 'training_curve.png'))
        plt.close()

if __name__ == "__main__":
    # Updated to point to the new variable-k downscaled data
    DATA_PATH = 'results/data/pm10_variable_k_downscaled_025.nc'
    
    if not os.path.exists(DATA_PATH):
        print(f"Warning: {DATA_PATH} not found. Falling back to default downscaled name.")
        DATA_PATH = 'results/data/pm10_p90_downscaled_025.nc'

    trainer = PM10Trainer(data_path=DATA_PATH)
    trainer.setup()
    trainer.train()
