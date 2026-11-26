"""Tests for Stage 4: Pilot Build & Rollout."""
import pytest
from ai_dept.pilot import PilotBuildRolloutExecutor
from ai_dept.core.models import PilotDecision

def test_pilot_scoper_clamping_and_quarantine():
    charter = PilotBuildRolloutExecutor.run_pilot_scoper(
        workflow_name="Invoice Processing",
        target_team="Finance Ops",
        target_site="HQ",
        duration_weeks=16, # Attempting 16 weeks
        executive_sponsor="CFO",
        pilot_lead="Sr FDE",
        in_scope_items=["Extract invoice totals"],
        requested_expansion_items=["Auto-wire money", "Full ERP migration"]
    )
    # Must clamp to 8 weeks maximum
    assert charter.duration_weeks == 8
    assert len(charter.out_of_scope_phase_two) == 2

def test_success_criteria_enforces_quality_and_adoption():
    # Only providing cycle time
    criteria = PilotBuildRolloutExecutor.run_success_criteria_builder([
        {"metric_name": "Cycle Time", "measurement_method": "Logs", "baseline_value": 10.0, "target_value": 2.0, "category": "cycle_time"}
    ])
    # Must automatically inject Quality and Adoption criteria
    cats = [c.category for c in criteria]
    assert any("qual" in c for c in cats)
    assert any("adopt" in c for c in cats)

def test_pilot_scorecard_trajectory():
    card = PilotBuildRolloutExecutor.run_pilot_scorecard(
        workflow_name="Invoice Pilot",
        week_number=4,
        metrics_readings=[
            {"criterion_name": "Cycle Time", "current_week_value": 4.0, "baseline_value": 10.0, "target_value": 2.0},
            {"criterion_name": "Defect Rate", "current_week_value": 1.5, "baseline_value": 8.0, "target_value": 2.0}
        ],
        broken_items=[],
        fixes_deployed=["Updated regex parser"],
        open_blockers=[]
    )
    assert card.trajectory == PilotDecision.GO
