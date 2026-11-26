"""Tests for Stage 6: ROI & Board Reporting."""
import pytest
from ai_dept.roi import ROIBoardReportingExecutor

def test_roi_modeler_downside_first_math():
    # 20 hours saved weekly, $75/hr loaded, $15,000 build cost, $3,600 running cost
    result = ROIBoardReportingExecutor.run_roi_modeler(
        workflow_name="Invoice Automation",
        loaded_hourly_rate=75.0,
        build_cost=15000.0,
        annual_running_cost=3600.0,
        base_hours_saved_weekly=20.0
    )
    # Downside must assume 50% hours = 10 hrs/week
    # 10 hrs * $75 * 52 = $39,000 labor savings - $3,600 running = $35,400 net savings
    assert result.downside.hours_saved_per_week == 10.0
    assert result.downside.net_annual_savings == 35400.0
    assert result.downside.payback_months == 5.1

    # Base case: 20 hrs * $75 * 52 = $78,000 - $3,600 = $74,400 net savings
    assert result.base.hours_saved_per_week == 20.0
    assert result.base.net_annual_savings == 74400.0
    assert result.base.payback_months == 2.4

    # Upside: 26 hrs * $75 * 52 = $101,400 - $3,600 = $97,800
    assert result.upside.hours_saved_per_week == 26.0
    assert result.upside.net_annual_savings == 97800.0

def test_adoption_tracker_stall_detection():
    report = ROIBoardReportingExecutor.run_adoption_tracker(
        workflow_name="Invoice Automation",
        expected_users=100,
        weekly_active_users=45,
        total_runs_this_week=180,
        total_workflow_volume_this_week=300,
        stalled_teams_input=[{"team": "Billing", "reason": "Unfamiliar with prompt template"}]
    )
    assert report.adoption_rate_pct == 45.0
    assert len(report.recommended_interventions) == 1
    assert "Billing" in report.recommended_interventions[0]
