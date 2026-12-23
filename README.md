---
module: infra/sidecar/circuit-breaker
type: library
owner: god-node
depends: []
consumers: [infra/sidecar/chassis, infra/sidecar/state-machine, infra/sidecar/migration-comparator]
related: [rules:rule:test-coverage-gates, knowledge:arch:distributed-patterns]
last-verified: 2026-12-21T12:00:13Z
---

# aethon-circuit-breaker

Without this library, every REST mutation in the system is fire-and-forget. A GitLab label
that returns 200 but never sticks goes undetected. An LLM API call that the provider accepts
but silently drops leaves the pipeline stalled. The handshake pattern — mutate, read-back,
verify — catches these failures at the call site, retries on transient failures, and opens
a circuit breaker when a dependency is consistently down. Every service that touches an
external API imports this library instead of calling `requests` directly.

---

## Install

This package is part of the aethon sidecar family. Clone it beside the other packages with the one-command bootstrap in the [aethon-chassis README](https://github.com/concrain/aethon-chassis#workspace-layout), then add it to your `pixi.toml` as a path dependency:

```toml
[pypi-dependencies]
aethon-circuit-breaker = { path = "../circuit-breaker", editable = true }
```

Or take it through the chassis, which re-exports every sidecar from one install:

```toml
[pypi-dependencies]
aethon-chassis = { path = "../chassis", editable = true }
```

Source: https://github.com/concrain/aethon-circuit-breaker

---

## Usage

```python
import redis
from aethon.circuit_breaker import (
    ApiClient, AsyncApiClient, CircuitBreaker,
    HandshakeError, CircuitOpenError,
    GuardedResult, Mutated, Skipped,
)

# Define a domain-specific client (sync)
r = redis.from_url("redis://localhost:6379/0")
gitlab_circuit = CircuitBreaker(
    redis_client=r,
    key="gitlab",
    failure_threshold=5,
    window_seconds=60,
    cooldown_seconds=30,
    dependency="gitlab",
)

class GitLabClient(ApiClient):
    def __init__(self):
        super().__init__(circuit_breaker=gitlab_circuit)

    def apply_label(self, project_id: int, issue_iid: int, label: str) -> None:
        self._mutate_and_verify(
            mutate=lambda: self._post_label(project_id, issue_iid, label),
            read=lambda: self._get_labels(project_id, issue_iid),
            expected=lambda labels: label in labels,
            context=f"apply_label({label}) on #{issue_iid}",
        )

    def safe_apply_label(self, project_id: int, issue_iid: int, label: str) -> GuardedResult:
        """Guarded mutation — skips if label already present (ADR-056)."""
        return self.guarded_mutation(
            read=lambda: self._get_labels(project_id, issue_iid),
            precondition=lambda labels: label not in labels,
            mutate=lambda: self._post_label(project_id, issue_iid, label),
            postcondition=lambda labels: label in labels,
            context=f"apply_label({label}) on #{issue_iid}",
        )
```

For async services (FastAPI, aio_pika), use `AsyncApiClient` -- identical contract, uses `asyncio.sleep` instead of `time.sleep`.

---

## How it works

```mermaid
sequenceDiagram
    participant Caller
    participant ApiClient
    participant CircuitBreaker
    participant ExternalAPI

    Caller->>ApiClient: _mutate_and_verify(mutate, read, expected)
    ApiClient->>CircuitBreaker: is_open()?
    alt circuit OPEN
        CircuitBreaker-->>ApiClient: True
        ApiClient-->>Caller: raise CircuitOpenError
    else circuit CLOSED or HALF-OPEN
        CircuitBreaker-->>ApiClient: False
        ApiClient->>ExternalAPI: mutate() — POST/PUT/PATCH/DELETE
        ExternalAPI-->>ApiClient: 200 accepted
        loop retry with linear backoff (up to N attempts)
            ApiClient->>ExternalAPI: read() — GET verify
            ExternalAPI-->>ApiClient: current state
            alt expected state confirmed
                ApiClient->>CircuitBreaker: record_success()
                ApiClient-->>Caller: OK (attempts count)
            else state not yet as expected
                ApiClient->>ApiClient: sleep(backoff × attempt)
            end
        end
        ApiClient->>CircuitBreaker: record_failure()
        ApiClient-->>Caller: raise HandshakeError
    end
```

---

## Error handling

| Exception | Meaning | Caller action |
|-----------|---------|---------------|
| `HandshakeError` | Mutation unconfirmed after all retries | Log, alert, post comment, do not retry further |
| `CircuitOpenError` | Circuit is OPEN — dependency unavailable | Same as HandshakeError; check circuit state |

Both are `RuntimeError` subclasses. `CircuitOpenError` is a subclass of `HandshakeError` so
callers that catch `HandshakeError` handle both.

## Guarded mutation results (ADR-056)

`guarded_mutation()` returns a `GuardedResult` (union of `Mutated | Skipped`) instead of raising on precondition failure:

| Type | Meaning | Fields |
|------|---------|--------|
| `Mutated` | Mutation succeeded + postcondition verified | `attempts: int`, `context: str` |
| `Skipped` | Precondition failed -- state already moved (not an error) | `state: Any`, `context: str` |

---

## Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `retries` | `int` | `3` | Max verify attempts before raising `HandshakeError` |
| `backoff` | `float` | `2.0` | Base sleep in seconds; attempt N sleeps `backoff × N` |
| `failure_threshold` | `int` | — | Failures within `window_seconds` that open the circuit |
| `window_seconds` | `float` | — | Sliding window for failure counting |
| `cooldown_seconds` | `float` | — | How long circuit stays OPEN before allowing probe |

**Domain defaults (ADR-031):**

| Domain | retries | backoff | CB threshold | CB window | CB cooldown |
|--------|---------|---------|-------------|-----------|-------------|
| GitLab API | 3 | 2.0 s | 5 | 60 s | 30 s |
| Claude SDK | 3 | 2.0 s | 3 | 120 s | 60 s |

---

## Knowledge graph

Structural dependency graph generated by graphify:  
`graphify-out/GRAPH_REPORT.md`

Run to refresh: `/graphify` in Claude Code from repo root.

---

## References

- ADR: `brain/architecture/decisions/ADR-031-api-handshake-contract.md`
- ADR: `brain/architecture/decisions/ADR-056` (guarded mutation pattern)
- §25 CLAUDE.global.md — API Handshake Contract (universal rule)

## Dependencies

All PyPI deps in `pixi.toml` are pinned to `==<exact>` versions sourced from `pixi.lock`.
Version bumps are explicit MRs — never silent upgrades.
To re-pin after a `pixi update`: run `brain/scripts/pin-pixi-deps.sh --apply`.


Last verified: 2026-08-24

## License

MIT. See [LICENSE](LICENSE).
