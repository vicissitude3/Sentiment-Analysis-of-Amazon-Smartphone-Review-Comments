import argparse
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.db import SessionLocal
from app.services.import_service import ImportService
from app.services.sentiment_training_service import SentimentTrainingService


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the sentiment classification model.")
    parser.add_argument("--epochs", type=int, default=50, help="Number of training epochs.")
    args = parser.parse_args()

    dataset_path = BACKEND_DIR / "datasets" / "Amazon_Unlocked_Mobile.xlsx"
    db = SessionLocal()
    try:
        import_service = ImportService(db=db, dataset_path=dataset_path)
        training_dataframe = import_service.build_training_dataframe()
    finally:
        db.close()

    trainer = SentimentTrainingService()
    trainer.train(training_dataframe, epochs=args.epochs, model_key="english_sgd")


if __name__ == "__main__":
    main()
