import json
from pathlib import Path
from research_ingest.handlers.permission_verification import lambda_handler as verify_handler
from research_ingest.mock_s3 import MockS3Client

def test_permission_handler_returns_allowed_tables():
    event = {"request_id": "r-handler", "dataset_version": "v1", "tables": ["patients", "unknown"]}
    result = verify_handler(event)
    assert result["request_id"] == "r-handler"
    assert result["tables"] == ["patients"]

def test_mock_s3_round_trip(tmp_path):
    client = MockS3Client(bucket="test-bucket", root=tmp_path / "s3")
    obj = client.put_text("raw/patients.csv", "patient_id,age\nP001,38\n")
    assert obj.bucket == "test-bucket"
    assert obj.key == "raw/patients.csv"
    assert client.exists("raw/patients.csv")
    assert client.get_text("raw/patients.csv").startswith("patient_id")
    assert client.uri("raw/patients.csv") == "s3://test-bucket/raw/patients.csv"

def test_state_machine_definition_documents_sequential_baseline():
    path = Path(__file__).resolve().parents[1] / "infra" / "state_machine.asl.json"
    definition = json.loads(path.read_text(encoding="utf-8"))
    map_state = definition["States"]["ImportTablesSequentially"]
    assert map_state["Type"] == "Map"
    assert map_state["MaxConcurrency"] == 1
