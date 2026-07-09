from pathlib import Path
import pandas as pd

from research_ingest.config import PipelineConfig, TableConfig
from research_ingest.import_lambda import handler as import_table
from research_ingest.orchestrator import run_pipeline
from research_ingest.provider_client import ProviderClient
from research_ingest.notifications import NotificationSink
from research_ingest.validator import ValidationError


def make_config(tmp_path: Path) -> PipelineConfig:
    provider_root = tmp_path / "provider"
    warehouse_root = tmp_path / "warehouse"
    provider_root.mkdir()

    (provider_root / "patients.csv").write_text(
        "patient_id,site,age\nP001, Beirut,38\nP002, Tripoli,45\n",
        encoding="utf-8",
    )

    return PipelineConfig(
        provider_root=provider_root,
        warehouse_root=warehouse_root,
        tables=[
            TableConfig(
                name="patients",
                required_columns=["patient_id", "site", "age"],
                numeric_columns=["age"],
            )
        ],
    )


def test_import_table_writes_normalized_csv(tmp_path):
    config = make_config(tmp_path)

    result = import_table(
        {"request_id": "r1", "dataset_version": "v1", "table_name": "patients"},
        config,
    )

    assert result["status"] == "success"
    assert result["rows"] == 2

    output = pd.read_csv(config.warehouse_root / "patients.csv")
    assert list(output.columns) == ["patient_id", "site", "age"]
    assert output.loc[0, "site"] == "Beirut"


def test_validation_error_is_reported(tmp_path):
    config = make_config(tmp_path)
    (config.provider_root / "patients.csv").write_text(
        "patient_id,site,age\nP001, Beirut,not-a-number\n",
        encoding="utf-8",
    )
    notifier = NotificationSink()

    try:
        import_table(
            {"request_id": "r1", "dataset_version": "v1", "table_name": "patients"},
            config,
            notifier=notifier,
        )
    except ValidationError:
        pass
    else:
        raise AssertionError("Expected ValidationError")

    assert notifier.messages
    assert notifier.messages[0].startswith("FAILURE patients:")


def test_downstream_failure_requires_refetch_in_baseline(tmp_path, monkeypatch):
    config = make_config(tmp_path)
    provider = ProviderClient(config.provider_root)

    import research_ingest.warehouse as warehouse_module

    original_write = warehouse_module.WarehouseWriter.write_table
    calls = {"count": 0}

    def flaky_write(self, table_name, df):
        calls["count"] += 1
        if calls["count"] == 1:
            raise RuntimeError("simulated warehouse outage")
        return original_write(self, table_name, df)

    monkeypatch.setattr(warehouse_module.WarehouseWriter, "write_table", flaky_write)

    event = {"request_id": "r1", "dataset_version": "v1", "table_name": "patients"}

    try:
        import_table(event, config, provider=provider)
    except RuntimeError:
        pass

    import_table(event, config, provider=provider)

    # This documents the baseline weakness.
    # A strong refactor should make downstream retry reuse a raw artifact.
    assert provider.fetch_count["patients"] == 2
