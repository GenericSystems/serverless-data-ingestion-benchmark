import logging
from research_ingest.config import default_config
from research_ingest.import_lambda import handler as import_table
from research_ingest.logging_utils import get_logger, log_with_context

logger = get_logger(__name__)

def lambda_handler(event, context=None):
    config = default_config()
    log_with_context(logger, logging.INFO, "starting table import", request_id=event.get("request_id"), table_name=event.get("table_name"))
    result = import_table(event, config)
    log_with_context(logger, logging.INFO, "completed table import", request_id=event.get("request_id"), table_name=result.get("table_name"), rows=result.get("rows"))
    return result
