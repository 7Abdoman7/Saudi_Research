import os
import sys
import argparse

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.prediction.fine.train import PM10Trainer, MERGED_DATA_PATH


def main():
    parser = argparse.ArgumentParser(description='Fine-resolution LSTM Prediction Pipeline')
    parser.add_argument(
        '--data', type=str, default=MERGED_DATA_PATH,
        help='Path to merged multi-feature NetCDF (all_features_fine_025.nc)',
    )
    parser.add_argument('--epochs',         type=int,  default=20)
    parser.add_argument('--pixel-subsample',type=int,  default=2000,
                        help='Spatial pixels to sample per training run. 0 = all pixels.')
    parser.add_argument('--skip-train',     action='store_true',
                        help='Skip training and go straight to evaluation.')
    args = parser.parse_args()

    if not os.path.exists(args.data):
        print(f"Error: data file not found: {args.data}")
        print("Run src/downscaling/pipeline.py first to generate all_features_fine_025.nc")
        return

    pixel_sub = args.pixel_subsample if args.pixel_subsample > 0 else None

    # ── Stage 1: Training ────────────────────────────────────────────
    if not args.skip_train:
        print("\n" + "=" * 55)
        print("STAGE 1: TRAINING LSTM (all features)")
        print("=" * 55)
        trainer = PM10Trainer(
            data_path=args.data,
            pixel_subsample=pixel_sub,
        )
        trainer.num_epochs = args.epochs
        trainer.setup()
        trainer.train()
        print("\nTraining complete. Model saved to results/models/fine/")
    else:
        print("\nSkipping training.")

    # ── Stage 2: Evaluation placeholder ─────────────────────────────
    print("\n" + "=" * 55)
    print("STAGE 2: EVALUATION")
    print("=" * 55)
    model_path = 'results/models/fine/best_model.pth'
    if os.path.exists(model_path):
        print(f"Model found at {model_path}.")
        print("Visualisation / metrics can be added to visualize.py.")
    else:
        print(f"Model not found at {model_path}. Run training first.")

    print("\n" + "=" * 55)
    print("PIPELINE FINISHED")
    print("=" * 55)


if __name__ == "__main__":
    main()
