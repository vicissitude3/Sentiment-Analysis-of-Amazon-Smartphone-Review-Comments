import json
from pathlib import Path
import sys

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.db import SessionLocal
from app.services.dataset_service import DatasetService
from app.services.import_service import ImportService


def main() -> None:
    dataset_path = BACKEND_DIR / "datasets" / "Amazon_Unlocked_Mobile.xlsx"
    summary_path = BACKEND_DIR / "artifacts" / "logs" / "data_prepare_summary.json"
    preview_path = BACKEND_DIR / "artifacts" / "logs" / "training_dataset_preview.csv"
    summary_path.parent.mkdir(parents=True, exist_ok=True)

    db = SessionLocal()
    try:
        import_service = ImportService(db=db, dataset_path=dataset_path)
        summary = import_service.build_training_summary()
        dataset_service = DatasetService(import_service=import_service)
        dataset_service.build_training_dataframe(output_path=preview_path)
    finally:
        db.close()

    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps({"summary_path": str(summary_path), "preview_path": str(preview_path)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
