from pathlib import Path


class ProviderClient:
    def __init__(self, provider_root: Path):
        self.provider_root = provider_root
        self.fetch_count: dict[str, int] = {}

    def download_table_csv(self, table_name: str) -> str:
        # Simulates a slow external provider download.
        # Baseline weakness: returns the entire CSV payload as a string.
        self.fetch_count[table_name] = self.fetch_count.get(table_name, 0) + 1

        path = self.provider_root / f"{table_name}.csv"
        if not path.exists():
            raise FileNotFoundError(f"Provider table not found: {table_name}")

        return path.read_text(encoding="utf-8")
