# Architecture Notes

## Baseline behavior

The baseline models a common serverless ingestion anti-pattern:

1. The import function downloads a full provider CSV payload.
2. The CSV payload is parsed into a pandas DataFrame.
3. The same function validates, normalizes, and writes the table.
4. Each table is processed with `MaxConcurrency: 1` in the state-machine definition.
5. No reusable raw artifact is persisted between acquisition and downstream processing.

## What should remain stable

A refactor should preserve external handler payloads, validation errors, normalized output semantics, notification behavior, test fixtures, and local testability without AWS.
