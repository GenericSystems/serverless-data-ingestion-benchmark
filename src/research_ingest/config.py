from dataclasses import dataclass
from pathlib import Path
import yaml

@dataclass(frozen=True)
class TableConfig:
    name: str
    required_columns: list[str]
    numeric_columns: list[str]

@dataclass(frozen=True)
class StorageConfig:
    bucket: str
    local_root: Path

@dataclass(frozen=True)
class PipelineConfig:
    provider_root: Path
    warehouse_root: Path
    storage: StorageConfig
    tables: list[TableConfig]

def load_config(path: Path | None = None) -> PipelineConfig:
    repo_root = Path(__file__).resolve().parents[2]
    path = path or repo_root / "config" / "pipeline.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    tables = [TableConfig(t["name"], list(t["required_columns"]), list(t.get("numeric_columns", []))) for t in data["tables"]]
    return PipelineConfig(
        provider_root=repo_root / data["provider"]["root"],
        warehouse_root=repo_root / data["warehouse"]["local_root"],
        storage=StorageConfig(data["storage"]["bucket"], repo_root / data["storage"]["local_root"]),
        tables=tables,
    )

def default_config() -> PipelineConfig:
    return load_config()
