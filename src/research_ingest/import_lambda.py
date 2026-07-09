from io import StringIO
import logging
import pandas as pd
from .config import PipelineConfig
from .provider_client import ProviderClient
from .validator import validate_table
from .transformer import normalize_table
from .warehouse import WarehouseWriter
from .notifications import NotificationSink
from .logging_utils import get_logger, log_with_context

logger = get_logger(__name__)

def handler(event: dict, config: PipelineConfig, provider: ProviderClient | None = None, notifier: NotificationSink | None = None) -> dict:
    table_name = event["table_name"]
    table_config = next(t for t in config.tables if t.name == table_name)
    provider = provider or ProviderClient(config.provider_root)
    notifier = notifier or NotificationSink()
    try:
        log_with_context(logger, logging.INFO, "downloading table", request_id=event.get("request_id"), dataset_version=event.get("dataset_version"), table_name=table_name)
        csv_payload = provider.download_table_csv(table_name)
        df = pd.read_csv(StringIO(csv_payload))
        log_with_context(logger, logging.INFO, "validating table", request_id=event.get("request_id"), table_name=table_name, rows=len(df))
        validate_table(df, table_config)
        normalized = normalize_table(df)
        writer = WarehouseWriter(config.warehouse_root)
        output_path = writer.write_table(table_name, normalized)
        notifier.success(table_name, len(normalized))
        return {"table_name": table_name, "status": "success", "rows": len(normalized), "output_path": str(output_path)}
    except Exception as exc:
        notifier.failure(table_name, exc)
        log_with_context(logger, logging.ERROR, "table import failed", request_id=event.get("request_id"), table_name=table_name, error=str(exc))
        raise
