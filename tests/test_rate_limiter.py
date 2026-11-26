"""Tests for Core Rate Limiter, Circuit Breaker, and Playbooks."""
import pytest
import time
from ai_dept.core.rate_limiter import TokenBucketRateLimiter, DownstreamCircuitBreaker, CircuitBreakerOpenException
from playbooks.sprint_orchestrator import SprintOrchestrator

def test_rate_limiter_throttles():
    # Rate of 2 tokens per second
    limiter = TokenBucketRateLimiter(rate_per_second=2.0, capacity=2.0)
    assert limiter.acquire(1.0) is True
    assert limiter.acquire(1.0) is True
    # Bucket now empty
    assert limiter.acquire(1.0) is False

def test_circuit_breaker_fails_closed():
    breaker = DownstreamCircuitBreaker(failure_threshold=2, recovery_time_seconds=1.0)
    
    def failing_call():
        raise RuntimeError("Legacy DB connection timed out")

    # Call 1 fails
    with pytest.raises(RuntimeError):
        breaker.execute(failing_call)

    # Call 2 fails -> trips circuit breaker to OPEN
    with pytest.raises(RuntimeError):
        breaker.execute(failing_call)

    # Call 3 must fast-fail with CircuitBreakerOpenException
    with pytest.raises(CircuitBreakerOpenException):
        breaker.execute(failing_call)

def test_sprint_orchestrator_gates():
    # Day 14 gate
    g14_pass = SprintOrchestrator.evaluate_day_14_gate(priority_score=15)
    assert g14_pass["gate_passed"] is True

    g14_fail = SprintOrchestrator.evaluate_day_14_gate(priority_score=8)
    assert g14_fail["gate_passed"] is False

    # Day 85 gate
    g85_pass = SprintOrchestrator.evaluate_day_85_gate(downside_net_return=25000.0, downside_payback_months=6.0)
    assert g85_pass["gate_passed"] is True

    g85_fail = SprintOrchestrator.evaluate_day_85_gate(downside_net_return=-5000.0, downside_payback_months=18.0)
    assert g85_fail["gate_passed"] is False
