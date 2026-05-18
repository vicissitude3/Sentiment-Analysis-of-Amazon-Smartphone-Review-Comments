import json
from pathlib import Path
import sys

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.db import SessionLocal
from app.services.import_service import ImportService


def main() -> None:
    dataset_path = BACKEND_DIR / "datasets" / "Amazon_Unlocked_Mobile.xlsx"
    db = SessionLocal()
    try:
        summary = ImportService(db=db, dataset_path=dataset_path).import_amazon_reviews()
    finally:
        db.close()

    payload = {
        "dataset_path": str(dataset_path),
        "brand_count": summary.brand_count,
        "comment_count": summary.comment_count,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
