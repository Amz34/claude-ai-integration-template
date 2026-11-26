"""Tests for Stage 2: Data & Systems Readiness."""
import pytest
from ai_dept.readiness import DataReadinessExecutor
from ai_dept.core.models import ReadinessVerdict, SensitivityLevel

def test_data_readiness_test_thresholds():
    # 30 pristine records -> BUILD NOW
    good_records = [{"field_a": f"val_{i}", "field_b": 100 + i} for i in range(30)]
    rep_good = DataReadinessExecutor.run_data_readiness_test("Flow 1", good_records, ["field_a", "field_b"])
    assert rep_good.verdict == ReadinessVerdict.BUILD_NOW
    assert rep_good.overall_score == 100.0

    # 5 corrupted records -> 25/30 = 83.3% -> FIX FIRST
    fix_records = [{"field_a": f"val_{i}" if i >= 5 else None, "field_b": 100} for i in range(30)]
    rep_fix = DataReadinessExecutor.run_data_readiness_test("Flow 2", fix_records, ["field_a", "field_b"])
    assert rep_fix.verdict == ReadinessVerdict.FIX_FIRST
    assert rep_fix.field_scores["field_a"].score_percentage < 90.0

    # 15 corrupted records -> 15/30 = 50.0% -> DONT BUILD
    fail_records = [{"field_a": f"val_{i}" if i >= 15 else None, "field_b": 100} for i in range(30)]
    rep_fail = DataReadinessExecutor.run_data_readiness_test("Flow 3", fail_records, ["field_a", "field_b"])
    assert rep_fail.verdict == ReadinessVerdict.DONT_BUILD

def test_systems_mapper_and_copy_paste():
    conn_data = [
        {"step_number": 1, "system_name": "Salesforce", "access_type": "read", "data_payload": "Leads", "current_connection_method": "manual export", "system_owner": "RevOps", "connection_exists_today": True, "pilot_copy_paste_acceptable": True},
        {"step_number": 2, "system_name": "ERP", "access_type": "write", "data_payload": "Order", "current_connection_method": "API", "system_owner": "IT", "connection_exists_today": False}
    ]
    rep = DataReadinessExecutor.run_systems_mapper("Lead to Order", conn_data)
    assert len(rep.existing_connections) == 1
    assert len(rep.connections_to_build) == 1
    assert len(rep.copy_paste_eligible_steps) == 1

def test_access_planner_restricted_gate():
    sources = [
        {"data_source": "Public Catalog", "content_description": "Items", "sensitivity": "public"},
        {"data_source": "HR Payroll", "content_description": "Salaries", "sensitivity": "restricted"}
    ]
    perms = DataReadinessExecutor.run_access_planner("Payroll AI", sources)
    assert len(perms) == 2
    payroll_perm = next(p for p in perms if p.data_source == "HR Payroll")
    assert payroll_perm.is_restricted is True
    assert payroll_perm.required_approver is not None
