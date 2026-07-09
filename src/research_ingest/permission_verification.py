from .config import PipelineConfig


def handler(event: dict, config: PipelineConfig) -> dict:
    requested = set(event.get("tables") or [])
    allowed = [table.name for table in config.tables if table.name in requested]

    return {
        "request_id": event["request_id"],
        "dataset_version": event["dataset_version"],
        "tables": allowed,
    }
