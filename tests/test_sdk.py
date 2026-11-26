"""Tests for SDK and End-to-End Pipeline."""
import pytest
from sdk.client import AIIntegrationDepartmentClient
from workflows.runner import WorkflowPipelineRunner

def test_sdk_client_facade():
    client = AIIntegrationDepartmentClient()
    procs = client.discover_processes([
        {"name": "Contract Review", "time_per_run_hours": 2.0, "runs_per_week": 5, "source_reference": "Legal SOP"}
    ])
    assert len(procs) == 1
    assert procs[0].total_hours_per_week == 10.0

def test_pipeline_runner_full_run():
    candidates = [
        {"id": "p1", "name": "Vendor Invoice Extraction", "team": "Finance", "time_per_run_hours": 0.5, "runs_per_week": 40, "source_reference": "Finance SOP #12"}
    ]
    records = [{"invoice_id": f"INV-{i}", "vendor_name": "Acme", "amount": 100.0, "due_date": "2026-12-01"} for i in range(30)]
    
    res = WorkflowPipelineRunner.execute_e2e_integration_sprint(
        candidate_processes=candidates,
        sample_data_records=records,
        required_fields=["invoice_id", "vendor_name", "amount", "due_date"],
        systems_data=[{"step_number": 1, "system_name": "ERP", "access_type": "read", "data_payload": "PDF", "current_connection_method": "manual export", "system_owner": "IT"}],
        data_sources_data=[{"data_source": "ERP", "content_description": "Invoices", "sensitivity": "internal"}],
        target_steps_data=[
            {"step_number": 1, "action_name": "Extract Invoice Data", "execution_mode": "CLAUDE DOES IT", "input_contract": "PDF Invoice", "output_contract": "JSON Schema", "responsible_actor": "Claude", "working_time_mins": 1.0, "waiting_time_mins": 0.0}
        ]
    )
    assert res["workflow_name"] == "Vendor Invoice Extraction"
    assert res["readiness_verdict"] == "BUILD NOW"
    assert res["roi_base_annual_net"] > 0
    assert len(res["pipeline_log"]) == 6
