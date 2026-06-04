# Graph Report - circuit-breaker  (2026-06-04)

## Corpus Check
- 16 files · ~4,360 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 265 nodes · 424 edges · 16 communities (14 shown, 2 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 60 edges (avg confidence: 0.6)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `760bfd6a`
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
- [[_COMMUNITY_Community 12|Community 12]]
- [[_COMMUNITY_Community 13|Community 13]]

## God Nodes (most connected - your core abstractions)
1. `CircuitBreaker` - 27 edges
2. `TradingApiClient` - 16 edges
3. `CircuitBreaker` - 16 edges
4. `_cb()` - 14 edges
5. `ApiClient` - 14 edges
6. `ApiClient` - 13 edges
7. `AsyncApiClient` - 12 edges
8. `_Client` - 10 edges
9. `_AsyncClient` - 9 edges
10. `aethon-circuit-breaker` - 9 edges

## Surprising Connections (you probably didn't know these)
- `Tests for CircuitBreaker state machine.` --uses--> `CircuitBreaker`  [INFERRED]
  tests/unit/test_circuit_breaker.py → src/aethon/circuit_breaker/circuit_breaker.py
- `_cb()` --calls--> `CircuitBreaker`  [INFERRED]
  tests/unit/test_circuit_breaker.py → src/aethon/circuit_breaker/circuit_breaker.py
- `_ConcreteClient` --uses--> `CircuitBreaker`  [INFERRED]
  tests/unit/test_circuit_breaker.py → src/aethon/circuit_breaker/circuit_breaker.py
- `test_failures_share_state_across_instances()` --calls--> `CircuitBreaker`  [INFERRED]
  tests/unit/test_circuit_breaker.py → src/aethon/circuit_breaker/circuit_breaker.py
- `test_different_keys_are_independent()` --calls--> `CircuitBreaker`  [INFERRED]
  tests/unit/test_circuit_breaker.py → src/aethon/circuit_breaker/circuit_breaker.py

## Hyperedges (group relationships)
- **Handshake Pattern Participants** — readme_apiclient, readme_circuitbreaker, readme_mutate_and_verify, readme_circuit_states [EXTRACTED 0.95]

## Communities (16 total, 2 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.09
Nodes (22): ApiClient, Base class for all external API clients.      Provides the universal handshake p, Read-back loop with linear backoff.          Returns the number of attempts made, Execute mutation then verify. Canonical handshake entry point.          Checks c, BaseModel, CircuitBreaker, CLOSED → OPEN → HALF-OPEN state machine.      CLOSED:    all calls allowed; fail, Return True if calls should be rejected (circuit is OPEN). (+14 more)

### Community 1 - "Community 1"
Cohesion: 0.1
Nodes (22): ABC, ApiClient, AsyncApiClient, Async variant of ApiClient for services running an asyncio event loop.      Iden, Async read-back loop with linear backoff.          Returns the number of attempt, Execute async mutation then verify. Canonical async handshake entry point., Async §25 handshake with pre-condition check (ADR-056).          Template Method, Base class for all external API clients.      Provides the universal handshake p (+14 more)

### Community 2 - "Community 2"
Cohesion: 0.08
Nodes (24): AsyncApiClient, CircuitBreaker, CLOSED → OPEN → CLOSED state machine backed by Redis counters.      CLOSED:  all, Return True if calls should be rejected (circuit is OPEN)., Call after a successful mutation+verify cycle., Call after HandshakeError. Opens circuit if threshold exceeded., state(), Minimal concrete ApiClient for a single trading circuit. (+16 more)

### Community 3 - "Community 3"
Cohesion: 0.12
Nodes (26): _cb(), _ConcreteClient, Tests for Redis-backed CircuitBreaker state machine (ARCH-44-D)., Two CircuitBreaker instances with same Redis + key share state., Two circuits with different keys are isolated., CircuitBreaker raises ValueError immediately when redis_client is None., First failure sets TTL on the failures key., Subsequent failures within the window do not reset TTL. (+18 more)

### Community 4 - "Community 4"
Cohesion: 0.11
Nodes (22): _client(), Tests for TradingApiClient — facade with two circuit-breaker paths., guarded_mutation_close routes through the close circuit breaker., guarded_mutation_order routes through the order circuit breaker., After successful close, close circuit records success (not order)., D2a: TradingApiClient is a facade, not a subclass., Each _TradingPath is a real ApiClient with its own circuit., Close and order paths have distinct circuit breakers. (+14 more)

### Community 5 - "Community 5"
Cohesion: 0.16
Nodes (17): _cb(), _Client, Tests for ApiClient.guarded_mutation (sync) — ADR-056., Successful guarded_mutation records success on circuit breaker., Skipped result does not interact with circuit breaker at all., State changes between precondition read and mutation — postcondition catches it., Precondition false → Skipped with current state, no mutation., Precondition true → mutate → postcondition true → Mutated. (+9 more)

### Community 6 - "Community 6"
Cohesion: 0.26
Nodes (12): _client(), _ConcreteClient, Tests for ApiClient._verify and _mutate_and_verify., Minimal concrete subclass for testing., GAP-5: any exception from mutate() must call record_failure()., test_mutate_and_verify_calls_mutate_then_verify(), test_mutate_and_verify_raises_on_failure(), test_non_handshake_exception_records_failure_and_reraises() (+4 more)

### Community 7 - "Community 7"
Cohesion: 0.27
Nodes (12): _AsyncClient, _cb(), _client(), Tests for AsyncApiClient — asyncio-native handshake., GAP-5: any exception from mutate() must call record_failure()., test_async_circuit_open_raises_immediately(), test_async_mutate_and_verify_calls_mutate(), test_async_non_handshake_exception_records_failure_and_reraises() (+4 more)

### Community 8 - "Community 8"
Cohesion: 0.15
Nodes (12): aethon-circuit-breaker, code:toml (# pyproject.toml), code:python (from aethon.circuit_breaker import ApiClient, HandshakeError), code:mermaid (sequenceDiagram), Configuration, Dependencies, Error handling, How it works (+4 more)

### Community 9 - "Community 9"
Cohesion: 0.33
Nodes (11): _cb(), _ConcreteClient, Tests for CircuitBreaker state machine., test_circuit_closed_after_success(), test_circuit_half_open_after_cooldown(), test_circuit_open_raises_immediately(), test_circuit_opens_after_threshold(), test_circuit_records_failure_on_handshake_error() (+3 more)

### Community 10 - "Community 10"
Cohesion: 0.27
Nodes (11): ApiClient, _client(), _ConcreteClient, Tests for ApiClient._verify and _mutate_and_verify., Minimal concrete subclass for testing., test_mutate_and_verify_calls_mutate_then_verify(), test_mutate_and_verify_raises_on_failure(), test_verify_linear_backoff() (+3 more)

### Community 11 - "Community 11"
Cohesion: 0.22
Nodes (11): ADR-031 API Handshake Contract, aethon-circuit-breaker, ApiClient, Circuit states (OPEN/CLOSED/HALF-OPEN), CircuitBreaker, CircuitOpenError, Domain-specific defaults (GitLab/Trading/Payments), HandshakeError (+3 more)

## Knowledge Gaps
- **80 isolated node(s):** `Tests for AsyncApiClient.guarded_mutation (async) — ADR-056.`, `Tests for Redis-backed CircuitBreaker state machine (ARCH-44-D).`, `After cooldown key expires, circuit returns to closed (replaces half-open test).`, `Two CircuitBreaker instances with same Redis + key share state.`, `Two circuits with different keys are isolated.` (+75 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CircuitBreaker` connect `Community 2` to `Community 1`, `Community 3`, `Community 5`, `Community 7`?**
  _High betweenness centrality (0.363) - this node is a cross-community bridge._
- **Why does `TradingApiClient` connect `Community 2` to `Community 1`, `Community 4`?**
  _High betweenness centrality (0.190) - this node is a cross-community bridge._
- **Why does `ApiClient` connect `Community 1` to `Community 2`?**
  _High betweenness centrality (0.159) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `CircuitBreaker` (e.g. with `_AsyncClient` and `_ConcreteClient`) actually correct?**
  _`CircuitBreaker` has 20 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `TradingApiClient` (e.g. with `ApiClient` and `CircuitBreaker`) actually correct?**
  _`TradingApiClient` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Are the 10 inferred relationships involving `CircuitBreaker` (e.g. with `_ConcreteClient` and `Tests for CircuitBreaker state machine.`) actually correct?**
  _`CircuitBreaker` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Are the 7 inferred relationships involving `ApiClient` (e.g. with `_TradingPath` and `TradingApiClient`) actually correct?**
  _`ApiClient` has 7 INFERRED edges - model-reasoned connections that need verification._