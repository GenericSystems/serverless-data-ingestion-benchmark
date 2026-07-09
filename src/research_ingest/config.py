from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class TableConfig:
    name: str
    required_columns: list[str]
    numeric_columns: list[str]


@dataclass(frozen=True)
class PipelineConfig:
    provider_root: Path
    warehouse_root: Path
    tables: list[TableConfig]


def default_config() -> PipelineConfig:
    repo_root = Path(__file__).resolve().parents[2]
    return PipelineConfig(
        provider_root=repo_root / "fixtures",
        warehouse_root=repo_root / ".out" / "warehouse",
        tables=[
            TableConfig(
                name="patients",
                required_columns=["patient_id", "site", "age"],
                numeric_columns=["age"],
            ),
            TableConfig(
                name="visits",
                required_columns=["visit_id", "patient_id", "visit_day"],
                numeric_columns=["visit_day"],
            ),
            TableConfig(
                name="measurements",
                required_columns=["measurement_id", "patient_id", "value"],
                numeric_columns=["value"],
            ),
        ],
    )
