import logging
from research_ingest.config import default_config
from research_ingest.permission_verification import handler as verify_permissions
from research_ingest.logging_utils import get_logger, log_with_context

logger = get_logger(__name__)

def lambda_handler(event, context=None):
    config = default_config()
    result = verify_permissions(event, config)
    log_with_context(logger, logging.INFO, "permission verification completed", request_id=result.get("request_id"), table_count=len(result.get("tables", [])))
    return result
