"""Tests for Stage 1: Opportunity Discovery."""
import pytest
from ai_dept.discovery import OpportunityDiscoveryExecutor
from ai_dept.core.models import ImpactScorerInput, ActionBox

def test_process_scout_ranking():
    procs = [
        {"name": "Low freq", "time_per_run_hours": 1.0, "runs_per_week": 2, "source_reference": "Doc A"},
        {"name": "High freq", "time_per_run_hours": 2.0, "runs_per_week": 10, "source_reference": "Doc B"},
        {"name": "Mid freq", "time_per_run_hours": 0.5, "runs_per_week": 10, "source_reference": "Doc C"},
    ]
    ranked = OpportunityDiscoveryExecutor.run_process_scout(procs)
    assert len(ranked) == 3
    assert ranked[0].name == "High freq"
    assert ranked[0].total_hours_per_week == 20.0
    assert ranked[1].name == "Mid freq"
    assert ranked[2].name == "Low freq"

def test_impact_scorer_formula_and_boxes():
    inputs = [
        ImpactScorerInput(process_name="High Impact Low Effort", impact_score=5, impact_justification="Core", effort_score=1, effort_justification="Simple"),
        ImpactScorerInput(process_name="High Impact High Effort", impact_score=5, impact_justification="Core", effort_score=5, effort_justification="Hard"),
        ImpactScorerInput(process_name="Low Impact Low Effort", impact_score=2, impact_justification="Minor", effort_score=2, effort_justification="Simple"),
        ImpactScorerInput(process_name="Low Impact High Effort", impact_score=1, impact_justification="Minor", effort_score=5, effort_justification="Hard"),
    ]
    results = OpportunityDiscoveryExecutor.run_impact_scorer(inputs)
    # Priority = Impact * (6 - Effort)
    # P1: 5 * (6 - 1) = 25 -> DO_NOW
    assert results[0].process_name == "High Impact Low Effort"
    assert results[0].priority_score == 25
    assert results[0].action_box == ActionBox.DO_NOW

    # P2: 5 * (6 - 5) = 5 -> PLAN
    res_plan = next(r for r in results if r.process_name == "High Impact High Effort")
    assert res_plan.priority_score == 5
    assert res_plan.action_box == ActionBox.PLAN

def test_quick_win_picker_four_gates():
    scored = OpportunityDiscoveryExecutor.run_impact_scorer([
        ImpactScorerInput(process_name="Winner", impact_score=5, impact_justification="Big", effort_score=2, effort_justification="Easy"),
        ImpactScorerInput(process_name="RunnerUp", impact_score=4, impact_justification="Good", effort_score=2, effort_justification="Easy"),
    ])
    analysis = OpportunityDiscoveryExecutor.run_quick_win_picker(
        scored_candidates=scored,
        proximity_to_revenue={"Winner": True, "RunnerUp": True},
        can_finish_in_8_weeks={"Winner": True, "RunnerUp": True},
        single_team_ownership={"Winner": True, "RunnerUp": True},
        data_exists_today={"Winner": True, "RunnerUp": True},
        sponsor_mapping={"Winner": "Sponsor A", "RunnerUp": "Sponsor B"},
        risk_mapping={"Winner": "Low", "RunnerUp": "Low"}
    )
    assert analysis.winning_workflow == "Winner"
    assert analysis.runner_up_workflow == "RunnerUp"
    assert analysis.sponsor_role == "Sponsor A"
