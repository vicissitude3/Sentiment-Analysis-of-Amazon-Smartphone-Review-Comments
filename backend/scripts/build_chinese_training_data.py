import json
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.services.chinese_dataset_service import ChineseDatasetService


def main() -> None:
    dataset_dir = BACKEND_DIR / "datasets" / "Chinese-text-sentiment-classification-dataset-master" / "JD.com"
    summary_path = BACKEND_DIR / "artifacts" / "logs" / "chinese_data_prepare_summary.json"
    preview_path = BACKEND_DIR / "artifacts" / "logs" / "chinese_training_dataset_preview.csv"
    summary_path.parent.mkdir(parents=True, exist_ok=True)

    dataset_service = ChineseDatasetService(dataset_dir=dataset_dir)
    dataframe = dataset_service.build_training_dataframe()
    summary = dataset_service.build_summary()
    dataframe.to_csv(preview_path, index=False)

    summary_path.write_text(
        json.dumps(
            {
                "dataset_dir": str(dataset_dir),
                "train_size": summary.train_size,
                "test_size": summary.test_size,
                "train_distribution": summary.train_distribution,
                "test_distribution": summary.test_distribution,
                "preview_path": str(preview_path),
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(
        json.dumps(
            {"summary_path": str(summary_path), "preview_path": str(preview_path)},
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
