# Serverless Data Ingestion Benchmark

Synthetic AWS serverless ingestion pipeline for software-engineering benchmarking.

This repository intentionally models a realistic but imperfect ingestion system. It is **not** connected to any real provider and contains no proprietary code, names, endpoints, schemas, or data.

## What this project simulates

A serverless workflow ingests multiple independent CSV tables from an external research-data provider, validates required schemas, normalizes data, and writes warehouse-ready outputs.

The baseline implementation works for small files but has several realistic production weaknesses:

- Independent tables are processed sequentially.
- Raw provider downloads are not persisted as reusable artifacts.
- CSV payloads are repeatedly loaded into memory.
- Validation and warehouse writing are tightly coupled to the import Lambda.
- A downstream failure requires re-fetching the source table.
- Intermediate artifacts are not optimized for large-scale retry/replay workflows.

## Architecture

```text
EventBridge schedule
        |
        v
Step Functions state machine
        |
        v
PermissionVerificationLambda
        |
        v
For each table:
        |
        v
ImportTableLambda
        |
        +--> ProviderClient
        +--> Pandas CSV parser
        +--> Validator
        +--> Transformer
        +--> Mock warehouse writer
        +--> Notification sink
```

The repository includes AWS-style infrastructure files, but the tests run locally without AWS.

## Project layout

```text
.
├── template.yaml
├── infra/state_machine.asl.json
├── config/pipeline.yaml
├── fixtures/
├── src/research_ingest/
│   ├── handlers/
│   ├── import_lambda.py
│   ├── provider_client.py
│   ├── mock_s3.py
│   ├── validator.py
│   ├── transformer.py
│   └── warehouse.py
├── tests/
└── .github/workflows/tests.yml
```

## Local setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest
```

## Run locally

```bash
python -m research_ingest.orchestrator
```

Outputs are written under `.out/warehouse/`.

## Benchmark intent

This repository is designed to support a senior software-engineering benchmark task. A strong solution should improve scalability, retry behavior, and resource usage while preserving existing public behavior, validation semantics, logging, and output compatibility.
