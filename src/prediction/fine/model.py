import torch
import torch.nn as nn

# Reusing the exact same model architecture as Coarse
class PM10Forecaster(nn.Module):
    def __init__(self, input_dim, hidden_dim=64, num_layers=2, output_dim=None, dropout=0.2, prediction_horizon=1):
        super(PM10Forecaster, self).__init__()
        
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.output_dim = output_dim if output_dim else input_dim
        self.num_layers = num_layers
        self.prediction_horizon = prediction_horizon
        
        self.lstm = nn.LSTM(
            input_size=input_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout
        )
        
        self.fc = nn.Linear(hidden_dim, self.output_dim * self.prediction_horizon)
        
    def forward(self, x):
        out, _ = self.lstm(x)
        last_time_step = out[:, -1, :]
        prediction_flat = self.fc(last_time_step)
        prediction = prediction_flat.view(x.size(0), self.prediction_horizon, self.output_dim)
        return prediction
