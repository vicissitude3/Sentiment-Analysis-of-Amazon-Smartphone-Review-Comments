from pathlib import Path

import pandas as pd


class ExcelReader:
    def __init__(self, dataset_path: Path):
        self.dataset_path = dataset_path

    def read_reviews(self) -> pd.DataFrame:
        dataframe = pd.read_excel(self.dataset_path)
        dataframe = dataframe.rename(
            columns={
                "Brand Name": "brand_name",
                "Rating": "rating",
                "Reviews": "review_text",
            }
        )
        expected_columns = {"brand_name", "rating", "review_text"}
        missing_columns = expected_columns.difference(dataframe.columns)
        if missing_columns:
            missing_text = ", ".join(sorted(missing_columns))
            raise ValueError(f"Dataset is missing required columns: {missing_text}")
        return dataframe[list(expected_columns)].copy()
