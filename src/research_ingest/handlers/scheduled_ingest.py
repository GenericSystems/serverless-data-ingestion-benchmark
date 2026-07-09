import logging
from research_ingest.orchestrator import run_pipeline
from research_ingest.logging_utils import get_logger, log_with_context

logger = get_logger(__name__)

def lambda_handler(event, context=None):
    log_with_context(logger, logging.INFO, "scheduled ingest received")
    results = run_pipeline(event)
    return {"status": "success", "results": results}
