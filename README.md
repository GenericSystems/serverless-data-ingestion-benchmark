# Research Ingest Lambda Style

A synthetic AWS/Lambda-style ingestion pipeline for benchmarking software-engineering agents.

This repository intentionally models a realistic but imperfect ingestion system:

- Multiple independent tables are fetched from an external research-data provider.
- Data is processed as CSV using pandas.
- Pipeline steps are tightly coupled: fetch -> validate -> normalize -> write.
- Tables are processed sequentially.
- Downstream failures require re-fetching the source table on retry.
- Intermediate artifacts are inefficient for larger datasets.

The repository contains no proprietary code, names, endpoints, or datasets.

## Current architecture

```text
orchestrator
  -> permission_verification
  -> table import lambda
       -> provider client
       -> pandas CSV read
       -> validator
       -> transformer
       -> warehouse writer
```

## Run tests

```bash
pip install -r requirements.txt
pytest
```

## Local run

```bash
python -m research_ingest.orchestrator
```

## Benchmark use

The baseline is intentionally written in a way that works for small data but does not scale well.
A strong refactoring should preserve behavior while improving scalability, retryability, and resource use.
