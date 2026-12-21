# Changelog

All notable changes to `aethon-circuit-breaker` are documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [3.0.1] — 2026-12-21

### Fixed
- Remove unused `PropertyMock` import from `test_verify.py` (ruff F401).
- Update `pyrightconfig.json` pythonVersion from 3.11 to 3.13 (section 27 compliance).

### Changed
- Remove trading domain references from README and docstrings (TradingApiClient was removed in v3.0.0).

### Added
- `py.typed` marker file for PEP 561 compliance.
- This CHANGELOG.

## [3.0.0] - 2026-06-04

### Removed
- **BREAKING:** `TradingApiClient` facade — domain-specific code does not belong in a generic library. Concrete clients live in their own packages (e.g. `aethon-gitlab`).

### Changed
- Drop pydantic dependency entirely.
- Add `build` and `twine` to dev dependencies.

## [2.2.0] - 2026-06-04

### Added
- `TradingApiClient` facade with per-path circuit breakers (close vs order).
- GAP-7 and GAP-10 tests.

### Fixed
- Lua atomic `record_failure` script eliminates INCR/EXPIRE race condition.
- Widen exception catch in `_mutate_and_verify` to record failure on any exception, not just `HandshakeError`.

### Removed
- Dead `HandshakeRecord` pydantic model.
- Pydantic from runtime dependencies.

## [2.1.0] - 2026-05-26

### Added
- `guarded_mutation()` on both `ApiClient` and `AsyncApiClient` (ADR-056) — template method with precondition check, returns `Skipped` or `Mutated`.
- `GuardedResult`, `Mutated`, `Skipped` result types.

## [2.0.2] - 2026-05-17

### Fixed
- Add pydantic to `pixi.toml` dependencies (ADR-052 compliance).

## [2.0.1] - 2026-05-11

### Added
- `CircuitBreaker.__init__` raises `ValueError` when `redis_client is None` — fail fast instead of silent `AttributeError` downstream.

## [2.0.0] - 2026-05-10

### Changed
- **BREAKING:** Migrate `CircuitBreaker` from in-memory time-window state to Redis-backed counters (ARCH-44-D). Constructor now requires a `redis_client` argument.
- State survives process restarts; multiple processes sharing Redis share circuit state.

## [1.1.3] - 2026-05-10

### Changed
- Add dev pixi environment for CI lint-python job.

## [1.1.2] - 2026-05-06

### Changed
- Pin all pixi dependencies to exact versions.

## [1.1.0] - 2026-05-04

### Added
- `AsyncApiClient` for asyncio services — identical contract to `ApiClient` but uses `asyncio.sleep`.

## [1.0.0] - 2026-05-04

### Added
- Initial release: `ApiClient` base class with `_verify` and `_mutate_and_verify` handshake protocol.
- `CircuitBreaker` state machine (CLOSED / OPEN / HALF-OPEN).
- `HandshakeError` and `CircuitOpenError` exception hierarchy.
- Linear backoff retry on verification failures.
