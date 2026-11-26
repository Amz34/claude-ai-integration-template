"""Token-bucket rate limiter and fail-closed circuit breaker.
Enforces MIT NANDA / Nasser Ghanemzadeh FDE Invariant #3:
Downstream Ingestion Saturation Protection (throttling to <= 2 req/sec to prevent legacy core system collapse).
"""
import time
import threading
from typing import Callable, Any, Optional

class CircuitBreakerOpenException(Exception):
    pass

class TokenBucketRateLimiter:
    """Deterministic token bucket rate limiter."""
    def __init__(self, rate_per_second: float = 2.0, capacity: float = 2.0):
        self.rate = rate_per_second
        self.capacity = capacity
        self.tokens = capacity
        self.last_update = time.time()
        self.lock = threading.Lock()

    def acquire(self, tokens: float = 1.0) -> bool:
        with self.lock:
            now = time.time()
            elapsed = now - self.last_update
            self.last_update = now
            self.tokens = min(self.capacity, self.tokens + elapsed * self.rate)
            if self.tokens >= tokens:
                self.tokens -= tokens
                return True
            return False

    def wait_and_acquire(self, tokens: float = 1.0, timeout: float = 10.0) -> bool:
        start_time = time.time()
        while time.time() - start_time < timeout:
            if self.acquire(tokens):
                return True
            time.sleep(0.05)
        return False

class DownstreamCircuitBreaker:
    """Fail-closed circuit breaker tracking consecutive legacy system errors."""
    def __init__(self, failure_threshold: int = 3, recovery_time_seconds: float = 30.0):
        self.failure_threshold = failure_threshold
        self.recovery_time_seconds = recovery_time_seconds
        self.failure_count = 0
        self.last_failure_time = 0.0
        self.state = "CLOSED"  # CLOSED, OPEN, HALF-OPEN
        self.lock = threading.Lock()

    def execute(self, func: Callable, *args, **kwargs) -> Any:
        with self.lock:
            now = time.time()
            if self.state == "OPEN":
                if now - self.last_failure_time > self.recovery_time_seconds:
                    self.state = "HALF-OPEN"
                else:
                    raise CircuitBreakerOpenException(
                        f"Circuit breaker is OPEN. Fast-failing downstream call to prevent legacy system saturation."
                    )

        try:
            result = func(*args, **kwargs)
            with self.lock:
                if self.state == "HALF-OPEN":
                    self.state = "CLOSED"
                    self.failure_count = 0
            return result
        except Exception as e:
            with self.lock:
                self.failure_count += 1
                self.last_failure_time = time.time()
                if self.failure_count >= self.failure_threshold:
                    self.state = "OPEN"
            raise e
