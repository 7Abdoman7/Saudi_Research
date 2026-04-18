import torch
import torch.nn as nn

class PM10Forecaster(nn.Module):
    def __init__(self, input_dim, hidden_dim=64, num_layers=2, output_dim=None, dropout=0.2, prediction_horizon=1):
        super(PM10Forecaster, self).__init__()
        
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.output_dim = output_dim if output_dim else input_dim
        self.num_layers = num_layers
        self.prediction_horizon = prediction_horizon
        
        # LSTM Layer
        self.lstm = nn.LSTM(
            input_size=input_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout
        )
        
        # Output layer
        # We want to map hidden state to (Horizon * Output_Dim)
        self.fc = nn.Linear(hidden_dim, self.output_dim * self.prediction_horizon)
        
    def forward(self, x):
        # x shape: (Batch, Seq_Len, Features)
        
        out, _ = self.lstm(x)
        
        # Use the hidden state from the last time step
        last_time_step = out[:, -1, :] # (Batch, Hidden_Dim)
        
        # Decode
        prediction_flat = self.fc(last_time_step) # (Batch, Horizon * Output_Dim)
        
        # Reshape to (Batch, Horizon, Output_Dim)
        prediction = prediction_flat.view(x.size(0), self.prediction_horizon, self.output_dim)
        
        return prediction

if __name__ == "__main__":
    # Test
    model = PM10Forecaster(input_dim=84, hidden_dim=64, output_dim=84, prediction_horizon=8)
    dummy_input = torch.randn(32, 24, 84) # (Batch, Seq, Feat)
    output = model(dummy_input)
    print(f"Input: {dummy_input.shape}")
    print(f"Output: {output.shape}")
