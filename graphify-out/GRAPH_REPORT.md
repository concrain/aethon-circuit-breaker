# Graph Report - circuit-breaker  (2026-06-15)

## Corpus Check
- 16 files · ~4,053 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 252 nodes · 447 edges · 19 communities (18 shown, 1 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 41 edges (avg confidence: 0.6)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `34d527e3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]
- [[_COMMUNITY_Community 4|Community 4]]
- [[_COMMUNITY_Community 5|Community 5]]
- [[_COMMUNITY_Community 6|Community 6]]
- [[_COMMUNITY_Community 7|Community 7]]
- [[_COMMUNITY_Community 8|Community 8]]
- [[_COMMUNITY_Community 9|Community 9]]
- [[_COMMUNITY_Community 10|Community 10]]
- [[_COMMUNITY_Community 11|Community 11]]
- [[_COMMUNITY_Community 18|Community 18]]

## God Nodes (most connected - your core abstractions)
1. `CircuitBreaker` - 25 edges
2. `_cb()` - 15 edges
3. `AsyncApiClient` - 13 edges
4. `ApiClient` - 13 edges
5. `Changelog` - 13 edges
6. `CircuitBreaker` - 12 edges
7. `_Client` - 11 edges
8. `_AsyncClient` - 10 edges
9. `_client()` - 9 edges
10. `_client()` - 9 edges

## Surprising Connections (you probably didn't know these)
- `Tests for CircuitBreaker state machine.` --uses--> `CircuitBreaker`  [INFERRED]
  tests/unit/test_circuit_breaker.py → src/aethon/circuit_breaker/circuit_breaker.py
- `_ConcreteClient` --uses--> `CircuitBreaker`  [INFERRED]
  tests/unit/test_circuit_breaker.py → src/aethon/circuit_breaker/circuit_breaker.py
- `_cb()` --calls--> `CircuitBreaker`  [INFERRED]
  /Users/concrain/aethon/infra/api/circuit-breaker/tests/unit/test_circuit_breaker.py → /Users/concrain/aethon/infra/api/circuit-breaker/src/aethon/circuit_breaker/circuit_breaker.py
- `_ConcreteClient` --uses--> `CircuitBreaker`  [INFERRED]
  /Users/concrain/aethon/infra/api/circuit-breaker/tests/unit/test_circuit_breaker.py → /Users/concrain/aethon/infra/api/circuit-breaker/src/aethon/circuit_breaker/circuit_breaker.py
- `test_failures_share_state_across_instances()` --calls--> `CircuitBreaker`  [INFERRED]
  /Users/concrain/aethon/infra/api/circuit-breaker/tests/unit/test_circuit_breaker.py → /Users/concrain/aethon/infra/api/circuit-breaker/src/aethon/circuit_breaker/circuit_breaker.py

## Hyperedges (group relationships)
- **Handshake Pattern Participants** — readme_apiclient, readme_circuitbreaker, readme_mutate_and_verify, readme_circuit_states [EXTRACTED 0.95]

## Communities (19 total, 1 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.09
Nodes (25): ABC, ApiClient, AsyncApiClient, Async variant of ApiClient for services running an asyncio event loop.      Iden, Async read-back loop with linear backoff.          Returns the number of attempt, Execute async mutation then verify. Canonical async handshake entry point., Async §25 handshake with pre-condition check (ADR-056).          Template Method, Base class for all external API clients.      Provides the universal handshake p (+17 more)

### Community 1 - "Community 1"
Cohesion: 0.07
Nodes (28): [1.0.0] - 2026-05-04, [1.1.0] - 2026-05-04, [1.1.2] - 2026-05-06, [1.1.3] - 2026-05-10, [2.0.0] - 2026-05-10, [2.0.1] - 2026-05-11, [2.0.2] - 2026-05-17, [2.1.0] - 2026-05-26 (+20 more)

### Community 2 - "Community 2"
Cohesion: 0.16
Nodes (26): _cb(), _ConcreteClient, Tests for Redis-backed CircuitBreaker state machine (ARCH-44-D)., Two CircuitBreaker instances with same Redis + key share state., Two circuits with different keys are isolated., CircuitBreaker raises ValueError immediately when redis_client is None., First failure sets TTL on the failures key., Subsequent failures within the window do not reset TTL. (+18 more)

### Community 3 - "Community 3"
Cohesion: 0.12
Nodes (15): ApiClient, Base class for all external API clients.      Provides the universal handshake p, Read-back loop with linear backoff.          Returns the number of attempts made, Execute mutation then verify. Canonical handshake entry point.          Checks c, CircuitBreaker, CLOSED → OPEN → HALF-OPEN state machine.      CLOSED:    all calls allowed; fail, Return True if calls should be rejected (circuit is OPEN)., Call after a successful mutation+verify cycle. (+7 more)

### Community 4 - "Community 4"
Cohesion: 0.2
Nodes (17): _cb(), _Client, Tests for ApiClient.guarded_mutation (sync) — ADR-056., Successful guarded_mutation records success on circuit breaker., Skipped result does not interact with circuit breaker at all., State changes between precondition read and mutation — postcondition catches it., Precondition false → Skipped with current state, no mutation., Precondition true → mutate → postcondition true → Mutated. (+9 more)

### Community 5 - "Community 5"
Cohesion: 0.23
Nodes (13): CircuitBreaker, CLOSED → OPEN → CLOSED state machine backed by Redis counters.      CLOSED:  all, Call after a successful mutation+verify cycle., Call after HandshakeError. Opens circuit if threshold exceeded., _AsyncClient, _cb(), Tests for AsyncApiClient.guarded_mutation (async) — ADR-056., test_circuit_open_raises() (+5 more)

### Community 6 - "Community 6"
Cohesion: 0.31
Nodes (13): AsyncApiClient, _AsyncClient, _cb(), _client(), Tests for AsyncApiClient — asyncio-native handshake., GAP-5: any exception from mutate() must call record_failure()., test_async_circuit_open_raises_immediately(), test_async_mutate_and_verify_calls_mutate() (+5 more)

### Community 7 - "Community 7"
Cohesion: 0.33
Nodes (12): _client(), _ConcreteClient, Tests for ApiClient._verify and _mutate_and_verify., Minimal concrete subclass for testing., GAP-5: any exception from mutate() must call record_failure()., test_mutate_and_verify_calls_mutate_then_verify(), test_mutate_and_verify_raises_on_failure(), test_non_handshake_exception_records_failure_and_reraises() (+4 more)

### Community 8 - "Community 8"
Cohesion: 0.15
Nodes (12): aethon-circuit-breaker, code:toml (# pyproject.toml), code:python (import redis), code:mermaid (sequenceDiagram), Configuration, Dependencies, Error handling, How it works (+4 more)

### Community 9 - "Community 9"
Cohesion: 0.33
Nodes (11): _cb(), _ConcreteClient, Tests for CircuitBreaker state machine., test_circuit_closed_after_success(), test_circuit_half_open_after_cooldown(), test_circuit_open_raises_immediately(), test_circuit_opens_after_threshold(), test_circuit_records_failure_on_handshake_error() (+3 more)

### Community 10 - "Community 10"
Cohesion: 0.27
Nodes (11): ApiClient, _client(), _ConcreteClient, Tests for ApiClient._verify and _mutate_and_verify., Minimal concrete subclass for testing., test_mutate_and_verify_calls_mutate_then_verify(), test_mutate_and_verify_raises_on_failure(), test_verify_linear_backoff() (+3 more)

### Community 11 - "Community 11"
Cohesion: 0.22
Nodes (11): ADR-031 API Handshake Contract, aethon-circuit-breaker, ApiClient, Circuit states (OPEN/CLOSED/HALF-OPEN), CircuitBreaker, CircuitOpenError, Domain-specific defaults (GitLab/Claude SDK), HandshakeError (+3 more)

## Knowledge Gaps
- **70 isolated node(s):** `After cooldown key expires, circuit returns to closed (replaces half-open test).`, `Two CircuitBreaker instances with same Redis + key share state.`, `Two circuits with different keys are isolated.`, `CircuitBreaker raises ValueError immediately when redis_client is None.`, `First failure sets TTL on the failures key.` (+65 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CircuitBreaker` connect `Community 5` to `Community 0`, `Community 2`, `Community 4`, `Community 6`?**
  _High betweenness centrality (0.331) - this node is a cross-community bridge._
- **Why does `_Client` connect `Community 4` to `Community 10`, `Community 5`?**
  _High betweenness centrality (0.115) - this node is a cross-community bridge._
- **Why does `_ConcreteClient` connect `Community 9` to `Community 10`, `Community 3`?**
  _High betweenness centrality (0.105) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `CircuitBreaker` (e.g. with `_cb()` and `test_mutated_records_circuit_success()`) actually correct?**
  _`CircuitBreaker` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Are the 5 inferred relationships involving `AsyncApiClient` (e.g. with `CircuitBreaker` and `CircuitOpenError`) actually correct?**
  _`AsyncApiClient` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 5 inferred relationships involving `ApiClient` (e.g. with `Skipped` and `Mutated`) actually correct?**
  _`ApiClient` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `After cooldown key expires, circuit returns to closed (replaces half-open test).`, `Two CircuitBreaker instances with same Redis + key share state.`, `Two circuits with different keys are isolated.` to the rest of the system?**
  _70 weakly-connected nodes found - possible documentation gaps or missing edges._