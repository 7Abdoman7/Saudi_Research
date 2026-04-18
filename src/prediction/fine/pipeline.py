import os
import sys
import argparse

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.prediction.fine.train import PM10Trainer
from src.prediction.fine.visualize import PM10Visualizer

def main():
    parser = argparse.ArgumentParser(description='Fine-resolution LSTM Prediction Pipeline')
    parser.add_argument('--data', type=str, default='results/data/pm10_variable_k_downscaled_025.nc',
                        help='Path to the downscaled NetCDF file')
    parser.add_argument('--epochs', type=int, default=20, help='Number of training epochs')
    parser.add_argument('--skip-train', action='store_true', help='Skip training and only run visualization')
    
    args = parser.parse_args()

    if not os.path.exists(args.data):
        print(f"Error: Data file {args.data} not found.")
        # Try fallback
        fallback = 'results/data/pm10_p90_downscaled_025.nc'
        if os.path.exists(fallback):
            print(f"Falling back to {fallback}")
            args.data = fallback
        else:
            return

    # 1. Training
    if not args.skip_train:
        print("\n" + "="*50)
        print("STAGE 1: TRAINING LSTM MODEL")
        print("="*50)
        trainer = PM10Trainer(data_path=args.data)
        trainer.num_epochs = args.epochs
        trainer.setup()
        trainer.train()
        print("\nTraining complete. Model saved to results/models/fine/best_model.pth")
    else:
        print("\nSkipping training stage.")

    # 2. Visualization & Metrics
    print("\n" + "="*50)
    print("STAGE 2: VISUALIZATION & EVALUATION")
    print("="*50)
    model_path = 'results/models/fine/best_model.pth'
    if os.path.exists(model_path):
        viz = PM10Visualizer(data_path=args.data, model_path=model_path)
        viz.run()
        print("\nVisualization complete. Plots saved to results/prediction/fine/")
    else:
        print(f"Error: Model file {model_path} not found. Cannot run visualization.")

    print("\n" + "="*50)
    print("PIPELINE EXECUTION FINISHED")
    print("="*50)

if __name__ == "__main__":
    main()
