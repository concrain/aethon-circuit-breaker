# aethon-circuit-breaker

Mutate, read back, verify. A stateless base class for HTTP API clients that treats every write as unconfirmed until a follow-up read proves it landed, with linear-backoff retries and a Redis-backed circuit breaker in front of the dependency. Sync and async.

![Python 3.13](https://img.shields.io/badge/python-3.13-blue) ![pixi](https://img.shields.io/badge/built%20with-pixi-yellow) ![MIT](https://img.shields.io/badge/license-MIT-green)

## What this solves

A `200 OK` on a POST means the server accepted the request, not that the state you wanted exists. Labels that never stick, webhooks that are "registered" but absent a second later, provider APIs that accept and silently drop: all of them look like success at the call site. The only reliable check is to read the resource back and compare. This library makes that the default shape of every mutation, and stops hammering a dependency that keeps failing.

## Install

```toml
# pixi.toml
[pypi-dependencies]
aethon-circuit-breaker = { path = "../circuit-breaker", editable = true }
```

Part of the [aethon sidecar family](https://github.com/concrain/aethon-chassis); the chassis README has a one-command bootstrap that clones every package into the expected layout. Needs a Redis client (`redis` or `fakeredis`) for the breaker's counters.

## Quick start

```python
import redis
from aethon.circuit_breaker import ApiClient, CircuitBreaker

breaker = CircuitBreaker(
    redis_client=redis.from_url("redis://localhost:6379/0"),
    key="gitlab",            # namespace for the Redis counters
    failure_threshold=5,     # failures within the window that open the circuit
    window_seconds=60,
    cooldown_seconds=30,     # how long to stay open
    dependency="gitlab",     # name used in error messages
)

class GitLabClient(ApiClient):
    def __init__(self):
        super().__init__(circuit_breaker=breaker)

    def apply_label(self, project: int, issue: int, label: str) -> None:
        self._mutate_and_verify(
            mutate=lambda: self._post_label(project, issue, label),
            read=lambda: self._get_labels(project, issue),
            expected=lambda labels: label in labels,
            context=f"apply_label({label}) on #{issue}",
        )
```

`_mutate_and_verify` returns the number of read attempts it took, raises `HandshakeError` when the retries run out, and `CircuitOpenError` without calling anything when the circuit is open. For asyncio code use `AsyncApiClient`: same methods, `await`ed.

### Guarded mutations

When the mutation should be skipped if the state is already there, use `guarded_mutation`. It returns a value instead of raising:

```python
from aethon.circuit_breaker import Mutated, Skipped

result = client.guarded_mutation(
    read=lambda: client._get_labels(project, issue),
    precondition=lambda labels: label not in labels,   # should we act?
    mutate=lambda: client._post_label(project, issue, label),
    postcondition=lambda labels: label in labels,      # did it land?
    context=f"apply_label({label})",
)
match result:
    case Mutated(attempts=n): ...
    case Skipped(state=s):    ...   # someone else got there first; not an error
```

## How it works

```mermaid
flowchart TD
    caller --> cb{circuit open?}
    cb -- yes --> err1[CircuitOpenError]
    cb -- no --> mutate["mutate()"] --> read["read()"] --> ok{expected?}
    ok -- yes --> succ[record_success · return attempts]
    ok -- no, retries left --> wait["sleep(backoff × attempt)"] --> read
    ok -- no, exhausted --> fail[record_failure · HandshakeError]
```

The breaker is two Redis keys with TTLs: a failure counter that expires after `window_seconds`, and an "opened" flag that expires after `cooldown_seconds`. When the counter reaches `failure_threshold` the flag is set and every call short-circuits; when the flag expires the next call goes through as a probe. Because the state lives in Redis, every replica of a service shares one view of the dependency.

## API

| Symbol | Kind | Notes |
|---|---|---|
| `ApiClient` | ABC | subclass; call `_mutate_and_verify(mutate, read, expected, context, retries=3, backoff=2.0)` or `guarded_mutation(read, precondition, mutate, postcondition, context)` |
| `AsyncApiClient` | ABC | same contract for asyncio |
| `CircuitBreaker` | class | `is_open()`, `record_success()`, `record_failure()`, `state` (`"CLOSED"`/`"OPEN"`), `dependency` |
| `HandshakeError` | exception | mutation unconfirmed after all retries (`RuntimeError`) |
| `CircuitOpenError` | exception | circuit is open; subclass of `HandshakeError`, so one `except` covers both |
| `Mutated` / `Skipped` / `GuardedResult` | dataclasses / union | results of `guarded_mutation` |

## Configuration

| Parameter | Default | Meaning |
|---|---|---|
| `retries` | `3` | read-back attempts before `HandshakeError` |
| `backoff` | `2.0` s | attempt *n* sleeps `backoff × n` |
| `failure_threshold` | required | failures inside the window that open the circuit |
| `window_seconds` | required | TTL of the failure counter |
| `cooldown_seconds` | required | how long the circuit stays open |

Starting points that have worked well: a chatty REST API at `5 / 60 s / 30 s`; a slow LLM provider at `3 / 120 s / 60 s`.

## Development

```bash
pixi install
pixi run test        # pytest against fakeredis, coverage gate
pixi run lint        # ruff
pixi run typecheck   # pyright
```

## License

MIT. See [LICENSE](LICENSE).
