# Changelog

All notable changes to the Enterprise Claude AI Integration Department will be documented in this file.

## [2.0.0] - 2026-11-26
### Added
- **Clean-room Craft Anything (CA)** implementation of all 6 stages, 6 agents, 24 skills, 30 prompts, 6 workflows, and 3 playbooks.
- **Unified CLI (`bin/ai-dept`)** with commands for `scout`, `readiness`, `roi`, and `pipeline`.
- **Full Python SDK (`sdk/client.py`)** for CI/CD and pipeline embedding.
- **Rigid Pydantic v2 schemas** in `core/models.py` for typed input/output validation.
- **Deterministic 30-record sample Data Readiness Engine** with 90%/70% threshold gates.
- **Token-bucket rate limiter and fail-closed circuit breaker** in `core/rate_limiter.py` to protect downstream systems from >2 req/s saturation.
- **OpenTelemetry JSONL audit logging** in `core/telemetry.py`.
- **Downside-first 3-scenario ROI modeler** with sensitivity stress testing.
- **Comprehensive test suite** in `tests/` with 21 unit/integration tests passing at 100%.
- **GitHub Actions CI workflow and Dockerfile** in `ci/`.

## [1.0.0] - Baseline Lead Magnet
- Static Notion markdown guide and Claude Project instructions by Anthony Whitaker.
