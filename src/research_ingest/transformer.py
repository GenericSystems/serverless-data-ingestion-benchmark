import pandas as pd


def normalize_table(df: pd.DataFrame) -> pd.DataFrame:
    # Baseline transformation: trim string columns and normalize column names.
    result = df.copy()
    result.columns = [str(c).strip().lower() for c in result.columns]

    for column in result.select_dtypes(include=["object"]).columns:
        result[column] = result[column].astype(str).str.strip()

    return result
