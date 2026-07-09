import pandas as pd
from .config import TableConfig


class ValidationError(Exception):
    pass


def validate_table(df: pd.DataFrame, table: TableConfig) -> None:
    missing = [col for col in table.required_columns if col not in df.columns]
    if missing:
        raise ValidationError(f"{table.name}: missing required columns: {missing}")

    for column in table.numeric_columns:
        if column not in df.columns:
            continue
        invalid = pd.to_numeric(df[column], errors="coerce").isna()
        if invalid.any():
            bad_rows = df.index[invalid].tolist()
            raise ValidationError(
                f"{table.name}: non-numeric values in {column} at rows {bad_rows}"
            )
