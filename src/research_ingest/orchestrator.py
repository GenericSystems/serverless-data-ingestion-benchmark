from .config import default_config
from .events import scheduled_event
from .permission_verification import handler as verify_permissions
from .import_lambda import handler as import_table


def run_pipeline(event: dict | None = None) -> list[dict]:
    config = default_config()
    event = event or scheduled_event()

    verified = verify_permissions(event, config)
    results = []

    # Baseline weakness: tables are independent but processed sequentially.
    for table_name in verified["tables"]:
        results.append(
            import_table(
                {
                    "request_id": verified["request_id"],
                    "dataset_version": verified["dataset_version"],
                    "table_name": table_name,
                },
                config,
            )
        )

    return results


if __name__ == "__main__":
    for result in run_pipeline():
        print(result)
