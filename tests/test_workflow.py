"""Tests for Stage 3: Workflow Design."""
import pytest
from ai_dept.workflow import WorkflowDesignExecutor
from ai_dept.core.models import ExecutionMode

def test_workflow_mapper_cycle_time():
    steps = [
        {"step_number": 1, "actor_role": "Analyst", "input_artifacts": "Form", "action_taken": "Review", "output_artifacts": "Approved", "system_used": "Tool A", "typical_working_time_mins": 30.0, "waiting_time_mins": 60.0},
        {"step_number": 2, "actor_role": "Manager", "input_artifacts": "Approved", "action_taken": "Sign", "output_artifacts": "Signed", "system_used": "Tool B", "typical_working_time_mins": 10.0, "waiting_time_mins": 120.0}
    ]
    m = WorkflowDesignExecutor.run_workflow_mapper("Test Flow", steps)
    assert m.total_working_time_mins == 40.0
    assert m.total_waiting_time_mins == 180.0
    assert m.total_cycle_time_mins == 220.0
    assert 2 in m.top_time_loss_steps

def test_critical_boundary_enforcement():
    # If a critical step (money/customer/legal) is assigned CLAUDE_DOES_IT,
    # the executor MUST downgrade it to CLAUDE_DRAFTS_PERSON_APPROVES
    steps = [
        {
            "step_number": 1,
            "action_name": "Wire Transfer Payment",
            "execution_mode": "CLAUDE DOES IT",
            "input_contract": "Invoice",
            "output_contract": "Bank Confirmation",
            "responsible_actor": "Claude",
            "working_time_mins": 1.0,
            "waiting_time_mins": 0.0,
            "is_critical_boundary": True  # Money transaction
        }
    ]
    design = WorkflowDesignExecutor.run_target_flow_designer("Wire Transfer", steps, baseline_cycle_hours=2.0)
    assert design.steps[0].execution_mode == ExecutionMode.CLAUDE_DRAFTS_PERSON_APPROVES
    assert design.human_retained_steps_count == 1
