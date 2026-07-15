# Scanner Framework

The scanner framework defines the orchestration layer for CloudShield scanners. Provider-specific logic is intentionally not implemented here; future AWS, Azure, and Google Cloud scanners plug in by inheriting from `BaseScanner`.

## Core Contracts

- Every scanner must inherit from `BaseScanner`.
- A scanner receives a `ScanContext` and a `ScanProgressTracker`.
- A scanner returns a `ScannerResult` containing provider-neutral `RawFinding` objects.
- The `ResultNormalizer` converts raw findings into CloudShield finding documents.
- The `ScannerManager` owns registry lookup, retry, progress, persistence, logging, and error handling.
- The Celery task queue calls the manager through the generic `scanner.run` task.

## Class UML

```mermaid
classDiagram
    class BaseScanner {
        <<abstract>>
        +name: str
        +provider: str
        +scan_type: str
        +version: str
        +validate(context) None
        +scan(context, progress) ScannerResult
        +health() ScannerHealth
    }

    class ScanContext {
        +scan_job_id: str
        +project_id: str
        +cloud_account_id: str
        +provider: str
        +account_identifier: str
        +region_scope: list
        +metadata: dict
    }

    class RawFinding {
        +resource_id: str
        +title: str
        +severity: str
        +description: str
        +status: str
        +source: str
        +metadata: dict
    }

    class ScannerResult {
        +scanner_name: str
        +scan_type: str
        +findings: list
        +metadata: dict
        +started_at: datetime
        +completed_at: datetime
    }

    class ScannerManager {
        +register(scanner) None
        +get(scanner_name) BaseScanner
        +list_scanners() list
        +run_scan(scanner_name, context) ScanRunSummary
        +health() list
    }

    class RetryPolicy {
        +max_attempts: int
        +backoff_seconds: float
        +run(operation, on_retry) Any
    }

    class ResultNormalizer {
        +normalize(result, context) list
    }

    class ScanProgressTracker {
        +update(percent, stage, message) dict
    }

    class ScannerTaskQueue {
        +enqueue(scanner_name, context) str
    }

    BaseScanner <|-- FutureProviderScanner
    ScannerManager o-- BaseScanner
    ScannerManager o-- RetryPolicy
    ScannerManager o-- ResultNormalizer
    ScannerManager ..> ScanProgressTracker
    ResultNormalizer ..> RawFinding
    ResultNormalizer ..> ScannerResult
    ScannerTaskQueue ..> ScanContext
```

## Execution Sequence

```mermaid
sequenceDiagram
    participant API
    participant Queue as ScannerTaskQueue
    participant Celery
    participant Manager as ScannerManager
    participant Scanner as BaseScanner
    participant Retry as RetryPolicy
    participant Progress as ScanProgressTracker
    participant Normalizer as ResultNormalizer
    participant DB as MongoDB

    API->>Queue: enqueue(scanner_name, ScanContext)
    Queue->>Celery: scanner.run
    Celery->>Manager: run_scan(scanner_name, context)
    Manager->>DB: mark scan_job running
    Manager->>Progress: update(5, starting)
    Manager->>Retry: run(operation)
    Retry->>Scanner: validate(context)
    Retry->>Scanner: scan(context, progress)
    Scanner->>Progress: update(...)
    Scanner-->>Retry: ScannerResult
    Retry-->>Manager: ScannerResult
    Manager->>Normalizer: normalize(result, context)
    Normalizer-->>Manager: finding documents
    Manager->>DB: persist findings
    Manager->>Progress: update(100, completed)
    Manager->>DB: mark scan_job succeeded
```

## Retry And Error Flow

```mermaid
sequenceDiagram
    participant Manager as ScannerManager
    participant Retry as RetryPolicy
    participant Scanner as BaseScanner
    participant DB as ScanJobsRepository

    Manager->>Retry: run(operation)
    Retry->>Scanner: scan attempt 1
    Scanner--xRetry: ScannerRetryableError
    Retry->>Manager: on_retry(attempt, error)
    Manager->>DB: progress stage retrying
    Retry->>Scanner: scan attempt 2
    alt success
        Scanner-->>Retry: ScannerResult
        Retry-->>Manager: ScannerResult
    else exhausted
        Retry--xManager: final error
        Manager->>DB: mark failed
    end
```

## Scan Job State UML

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> running: worker starts
    running --> running: progress update
    running --> succeeded: normalized findings persisted
    running --> failed: validation/execution/normalization error
    running --> canceled: cancellation requested
    failed --> queued: explicit retry request
    succeeded --> [*]
    canceled --> [*]
```

## Health Monitoring

```mermaid
flowchart LR
    Monitor[ScannerHealthMonitor] --> Manager[ScannerManager]
    Manager --> ScannerA[Registered Scanner A]
    Manager --> ScannerB[Registered Scanner B]
    ScannerA --> Healthy[ScannerHealth healthy]
    ScannerB --> Degraded[ScannerHealth unhealthy]
    Healthy --> Summary[Aggregate status]
    Degraded --> Summary
```

## Extension Point

Future scanners should only implement provider-specific validation and scan collection logic:

```python
from app.scanners.base import BaseScanner, ScanContext, ScannerResult


class FutureProviderScanner(BaseScanner):
    name = "future-provider-config"
    provider = "future"
    scan_type = "configuration"

    async def scan(self, context: ScanContext, progress) -> ScannerResult:
        raise NotImplementedError
```

No AWS logic is implemented in this framework.
