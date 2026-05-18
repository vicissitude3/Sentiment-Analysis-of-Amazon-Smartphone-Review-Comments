from pathlib import Path

from app.services.import_service import ImportService


class DatasetService:
    def __init__(self, import_service: ImportService):
        self.import_service = import_service

    def build_training_dataframe(self, output_path: Path) -> Path:
        dataframe = self.import_service.build_training_dataframe()
        dataframe.to_csv(output_path, index=False)
        return output_path
