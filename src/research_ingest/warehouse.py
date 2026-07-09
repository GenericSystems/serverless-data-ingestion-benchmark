from pathlib import Path
import pandas as pd


class WarehouseWriter:
    def __init__(self, warehouse_root: Path):
        self.warehouse_root = warehouse_root
        self.warehouse_root.mkdir(parents=True, exist_ok=True)

    def write_table(self, table_name: str, df: pd.DataFrame) -> Path:
        # Baseline weakness: output is CSV and writing is tightly coupled
        # to the import lambda execution.
        out_path = self.warehouse_root / f"{table_name}.csv"
        df.to_csv(out_path, index=False)
        return out_path
