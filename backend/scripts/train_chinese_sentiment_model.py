import argparse
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.services.chinese_dataset_service import ChineseDatasetService
from app.services.sentiment_training_service import SentimentTrainingService


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the Chinese sentiment classification model.")
    parser.add_argument("--epochs", type=int, default=50, help="Number of training epochs.")
    args = parser.parse_args()

    dataset_dir = BACKEND_DIR / "datasets" / "Chinese-text-sentiment-classification-dataset-master" / "JD.com"
    dataset_service = ChineseDatasetService(dataset_dir=dataset_dir)
    training_dataframe = dataset_service.build_training_dataframe()

    trainer = SentimentTrainingService()
    trainer.train(training_dataframe, epochs=args.epochs, model_key="chinese_sgd")


if __name__ == "__main__":
    main()
