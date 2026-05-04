# Graph Report - /Users/concrain/aethon/infra/api/circuit-breaker  (2026-05-04)

## Corpus Check
- Corpus is ~1,930 words - fits in a single context window. You may not need a graph.

## Summary
- 86 nodes · 132 edges · 8 communities detected
- Extraction: 83% EXTRACTED · 17% INFERRED · 0% AMBIGUOUS · INFERRED: 23 edges (avg confidence: 0.52)
- Token cost: 650 input · 420 output

## God Nodes (most connected - your core abstractions)
1. `CircuitBreaker` - 16 edges
2. `ApiClient` - 13 edges
3. `_cb()` - 9 edges
4. `_client()` - 8 edges
5. `TradingApiClient` - 8 edges
6. `HandshakeError` - 8 edges
7. `CircuitOpenError` - 7 edges
8. `_ConcreteClient` - 6 edges
9. `aethon-circuit-breaker` - 5 edges
10. `_ConcreteClient` - 4 edges

## Surprising Connections (you probably didn't know these)
- `Tests for CircuitBreaker state machine.` --uses--> `CircuitBreaker`  [INFERRED]
  /Users/concrain/aethon/infra/api/circuit-breaker/tests/unit/test_circuit_breaker.py → /Users/concrain/aethon/infra/api/circuit-breaker/src/aethon/circuit_breaker/circuit_breaker.py
- `_ConcreteClient` --uses--> `CircuitBreaker`  [INFERRED]
  /Users/concrain/aethon/infra/api/circuit-breaker/tests/unit/test_circuit_breaker.py → /Users/concrain/aethon/infra/api/circuit-breaker/src/aethon/circuit_breaker/circuit_breaker.py
- `TradingApiClient` --uses--> `ApiClient`  [INFERRED]
  /Users/concrain/aethon/infra/api/circuit-breaker/src/aethon/circuit_breaker/trading.py → /Users/concrain/aethon/infra/api/circuit-breaker/src/aethon/circuit_breaker/base.py
- `ApiClient subclass with tight defaults for latency-sensitive trading paths.` --uses--> `ApiClient`  [INFERRED]
  /Users/concrain/aethon/infra/api/circuit-breaker/src/aethon/circuit_breaker/trading.py → /Users/concrain/aethon/infra/api/circuit-breaker/src/aethon/circuit_breaker/base.py
- `Handshake for position close — tightest circuit breaker (2 failures / 10s).` --uses--> `ApiClient`  [INFERRED]
  /Users/concrain/aethon/infra/api/circuit-breaker/src/aethon/circuit_breaker/trading.py → /Users/concrain/aethon/infra/api/circuit-breaker/src/aethon/circuit_breaker/base.py

## Hyperedges (group relationships)
- **Handshake Pattern Participants** — readme_apiclient, readme_circuitbreaker, readme_mutate_and_verify, readme_circuit_states [EXTRACTED 0.95]

## Communities

### Community 0 - "CircuitBreaker State Machine"
Cohesion: 0.14
Nodes (10): ApiClient, CircuitBreaker, CLOSED → OPEN → HALF-OPEN state machine.      CLOSED:    all calls allowed; fail, Return True if calls should be rejected (circuit is OPEN)., Call after a successful mutation+verify cycle., Call after HandshakeError. Opens circuit if threshold exceeded., ApiClient subclass with tight defaults for latency-sensitive trading paths., Handshake for position close — tightest circuit breaker (2 failures / 10s). (+2 more)

### Community 1 - "Module Structure & Base Types"
Cohesion: 0.22
Nodes (6): ABC, BaseModel, _State, Enum, HandshakeRecord, Audit record emitted by ApiClient._mutate_and_verify() on every mutation attempt

### Community 2 - "CircuitBreaker Unit Tests"
Cohesion: 0.33
Nodes (11): _cb(), _ConcreteClient, Tests for CircuitBreaker state machine., test_circuit_closed_after_success(), test_circuit_half_open_after_cooldown(), test_circuit_open_raises_immediately(), test_circuit_opens_after_threshold(), test_circuit_records_failure_on_handshake_error() (+3 more)

### Community 3 - "ApiClient Handshake Core"
Cohesion: 0.29
Nodes (9): ApiClient, Base class for all external API clients.      Provides the universal handshake p, Read-back loop with linear backoff.          Returns the number of attempts made, Execute mutation then verify. Canonical handshake entry point.          Checks c, CircuitOpenError, HandshakeError, Raised when a mutation cannot be verified within the retry budget., Raised when the circuit breaker is open — dependency unavailable.      Subclass (+1 more)

### Community 4 - "ApiClient Verify Unit Tests"
Cohesion: 0.31
Nodes (10): _client(), _ConcreteClient, Tests for ApiClient._verify and _mutate_and_verify., Minimal concrete subclass for testing., test_mutate_and_verify_calls_mutate_then_verify(), test_mutate_and_verify_raises_on_failure(), test_verify_linear_backoff(), test_verify_raises_after_exhaustion() (+2 more)

### Community 5 - "README Documentation & ADR"
Cohesion: 0.22
Nodes (11): ADR-031 API Handshake Contract, aethon-circuit-breaker, ApiClient, Circuit states (OPEN/CLOSED/HALF-OPEN), CircuitBreaker, CircuitOpenError, Domain-specific defaults (GitLab/Trading/Payments), HandshakeError (+3 more)

### Community 6 - "HandshakeRecord Schema Tests"
Cohesion: 0.33
Nodes (1): Tests for HandshakeRecord schema validation.

### Community 7 - "TradingApiClient Tests"
Cohesion: 0.5
Nodes (1): Tests for TradingApiClient — tighter defaults.

## Knowledge Gaps
- **15 isolated node(s):** `Tests for HandshakeRecord schema validation.`, `Tests for ApiClient._verify and _mutate_and_verify.`, `Minimal concrete subclass for testing.`, `Tests for TradingApiClient — tighter defaults.`, `CLOSED → OPEN → HALF-OPEN state machine.      CLOSED:    all calls allowed; fail` (+10 more)
  These have ≤1 connection - possible missing edges or undocumented components.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CircuitBreaker` connect `CircuitBreaker State Machine` to `Module Structure & Base Types`, `CircuitBreaker Unit Tests`, `ApiClient Handshake Core`?**
  _High betweenness centrality (0.285) - this node is a cross-community bridge._
- **Why does `_ConcreteClient` connect `ApiClient Verify Unit Tests` to `CircuitBreaker State Machine`?**
  _High betweenness centrality (0.154) - this node is a cross-community bridge._
- **Why does `TradingApiClient` connect `CircuitBreaker State Machine` to `Module Structure & Base Types`, `ApiClient Handshake Core`?**
  _High betweenness centrality (0.147) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `CircuitBreaker` (e.g. with `_ConcreteClient` and `Tests for CircuitBreaker state machine.`) actually correct?**
  _`CircuitBreaker` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Are the 7 inferred relationships involving `ApiClient` (e.g. with `TradingApiClient` and `ApiClient subclass with tight defaults for latency-sensitive trading paths.`) actually correct?**
  _`ApiClient` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `TradingApiClient` (e.g. with `ApiClient` and `CircuitBreaker`) actually correct?**
  _`TradingApiClient` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Tests for HandshakeRecord schema validation.`, `Tests for ApiClient._verify and _mutate_and_verify.`, `Minimal concrete subclass for testing.` to the rest of the system?**
  _15 weakly-connected nodes found - possible documentation gaps or missing edges._