"""Configuration settings for Enterprise Claude AI Integration Department."""
from pydantic import BaseModel
from typing import Dict

class DepartmentConfig(BaseModel):
    department_name: str = "Enterprise AI Integration Department"
    default_loaded_hourly_rate: float = 75.0
    pilot_max_weeks: int = 8
    pilot_min_weeks: int = 6
    
    # Data Readiness Thresholds (as per Anthony Whitaker standard)
    readiness_build_now_threshold: float = 0.90
    readiness_fix_first_threshold: float = 0.70
    
    # Impact Scorer Matrix
    priority_high_impact_threshold: int = 4
    priority_low_effort_threshold: int = 2
    priority_minimum_viable_score: int = 12
    
    # Downstream Integration Guardrails (MIT NANDA & Nasser Ghanemzadeh FDE Standard)
    max_requests_per_second: float = 2.0
    circuit_breaker_max_consecutive_failures: int = 3
    circuit_breaker_cooldown_seconds: float = 60.0
    
    # Role Rates Catalog (loaded hourly rates)
    default_role_rates: Dict[str, float] = {
        "Executive / VP": 175.0,
        "Director / Head of Dept": 125.0,
        "Manager / Team Lead": 85.0,
        "Senior Analyst / Specialist": 70.0,
        "Associate / Operator": 45.0,
        "External Contractor": 65.0
    }

DEFAULT_CONFIG = DepartmentConfig()
