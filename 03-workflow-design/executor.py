"""Workflow Design Executor (Stage 3).
Implements Skills 09-12:
- 09. Workflow Mapper (As-Is mapping, working vs waiting time)
- 10. Target Flow Designer (Claude does it, Claude drafts/human approves, human does it)
- 11. Handoff Designer (SLA, reject criteria, escalation)
- 12. Exception Catalog
"""
import time
from typing import List, Dict, Any, Optional
from core.models import (
    AsIsStep, WorkflowAsIsMap, TargetFlowStep, TargetFlowDesign,
    ExecutionMode, HandoffSpec, WorkflowException
)
from core.telemetry import log_agent_event

class WorkflowDesignExecutor:
    """Agent 3: The Designer engine."""

    @staticmethod
    def run_workflow_mapper(
        workflow_name: str,
        steps_data: List[Dict[str, Any]]
    ) -> WorkflowAsIsMap:
        t0 = time.time()
        steps = []
        tot_working = 0.0
        tot_waiting = 0.0
        
        for s in steps_data:
            step = AsIsStep(
                step_number=s["step_number"],
                actor_role=s["actor_role"],
                input_artifacts=s["input_artifacts"],
                action_taken=s["action_taken"],
                output_artifacts=s["output_artifacts"],
                system_used=s["system_used"],
                typical_working_time_mins=float(s.get("typical_working_time_mins", 30.0)),
                waiting_time_mins=float(s.get("waiting_time_mins", 60.0)),
                error_rate_percentage=float(s.get("error_rate_percentage", 5.0))
            )
            steps.append(step)
            tot_working += step.typical_working_time_mins
            tot_waiting += step.waiting_time_mins
            
        tot_cycle = tot_working + tot_waiting
        # Top 3 time loss steps
        sorted_by_loss = sorted(steps, key=lambda x: (x.typical_working_time_mins + x.waiting_time_mins), reverse=True)
        top_loss_steps = [s.step_number for s in sorted_by_loss[:3]]

        res = WorkflowAsIsMap(
            workflow_name=workflow_name,
            steps=steps,
            total_working_time_mins=round(tot_working, 1),
            total_waiting_time_mins=round(tot_waiting, 1),
            total_cycle_time_mins=round(tot_cycle, 1),
            top_time_loss_steps=top_loss_steps
        )
        
        log_agent_event(
            agent_name="The Designer",
            stage="03-workflow-design",
            skill_invoked="workflow-mapper",
            action="Mapped baseline As-Is business workflow",
            input_payload={"workflow": workflow_name, "step_count": len(steps)},
            output_summary=f"Cycle time: {round(tot_cycle/60, 1)} hrs (Working: {round(tot_working/60, 1)}h, Waiting: {round(tot_waiting/60, 1)}h). Top losses: Steps {top_loss_steps}",
            execution_time_ms=(time.time() - t0) * 1000
        )
        return res

    @staticmethod
    def run_target_flow_designer(
        workflow_name: str,
        target_steps_data: List[Dict[str, Any]],
        baseline_cycle_hours: float,
        runs_per_week: float = 20.0
    ) -> TargetFlowDesign:
        t0 = time.time()
        steps = []
        tot_working_mins = 0.0
        tot_waiting_mins = 0.0
        human_retained_steps = 0
        
        for s in target_steps_data:
            mode = ExecutionMode(s["execution_mode"])
            is_crit = s.get("is_critical_boundary", False)
            
            # Enterprise Invariant: customers, money, legal must stay with human
            if is_crit and mode == ExecutionMode.CLAUDE_DOES_IT:
                mode = ExecutionMode.CLAUDE_DRAFTS_PERSON_APPROVES
                
            step = TargetFlowStep(
                step_number=s["step_number"],
                action_name=s["action_name"],
                execution_mode=mode,
                input_contract=s["input_contract"],
                output_contract=s["output_contract"],
                responsible_actor=s["responsible_actor"],
                working_time_mins=float(s.get("working_time_mins", 5.0)),
                waiting_time_mins=float(s.get("waiting_time_mins", 10.0)),
                is_critical_boundary=is_crit
            )
            steps.append(step)
            tot_working_mins += step.working_time_mins
            tot_waiting_mins += step.waiting_time_mins
            if mode != ExecutionMode.CLAUDE_DOES_IT:
                human_retained_steps += 1
                
        target_cycle_hours = round((tot_working_mins + tot_waiting_mins) / 60.0, 2)
        reduction_pct = round(((baseline_cycle_hours - target_cycle_hours) / baseline_cycle_hours) * 100.0, 1) if baseline_cycle_hours > 0 else 0.0
        
        # Calculate weekly hours recovered
        baseline_weekly_working_hours = (baseline_cycle_hours * runs_per_week)
        target_weekly_working_hours = ((tot_working_mins / 60.0) * runs_per_week)
        hours_recovered_weekly = round(max(0.0, baseline_weekly_working_hours - target_weekly_working_hours), 1)

        design = TargetFlowDesign(
            workflow_name=workflow_name,
            steps=steps,
            baseline_cycle_time_hours=baseline_cycle_hours,
            target_cycle_time_hours=target_cycle_hours,
            cycle_time_reduction_pct=reduction_pct,
            hours_per_week_recovered=hours_recovered_weekly,
            human_retained_steps_count=human_retained_steps
        )

        log_agent_event(
            agent_name="The Designer",
            stage="03-workflow-design",
            skill_invoked="target-flow-designer",
            action="Synthesized AI Target Flow with boundary preservation",
            input_payload={"workflow": workflow_name, "baseline_hours": baseline_cycle_hours},
            output_summary=f"Cycle time reduced from {baseline_cycle_hours}h to {target_cycle_hours}h (-{reduction_pct}%). Hours recovered: {hours_recovered_weekly}h/week.",
            execution_time_ms=(time.time() - t0) * 1000
        )
        return design

    @staticmethod
    def run_handoff_designer(
        workflow_name: str,
        handoffs_data: List[Dict[str, Any]]
    ) -> List[HandoffSpec]:
        t0 = time.time()
        handoffs = []
        for h in handoffs_data:
            spec = HandoffSpec(
                step_number=h["step_number"],
                reviewing_role=h["reviewing_role"],
                review_payload_presented=h["review_payload_presented"],
                sla_response_time_hours=float(h.get("sla_response_time_hours", 4.0)),
                timeout_action=h.get("timeout_action", "Escalate to Department Manager; do not auto-publish"),
                rejection_criteria=h.get("rejection_criteria", "Schema error, inaccurate facts, or out-of-policy text"),
                escalation_path=h.get("escalation_path", "Reviewer -> Team Lead -> Department Head")
            )
            handoffs.append(spec)
            
        log_agent_event(
            agent_name="The Designer",
            stage="03-workflow-design",
            skill_invoked="handoff-designer",
            action="Configured review boundaries and escalation SLA gates",
            input_payload={"workflow": workflow_name, "handoffs_count": len(handoffs)},
            output_summary=f"Established {len(handoffs)} human review checkpoints with explicit SLA timeouts.",
            execution_time_ms=(time.time() - t0) * 1000
        )
        return handoffs

    @staticmethod
    def run_exception_catalog(
        workflow_name: str,
        exceptions_data: List[Dict[str, Any]]
    ) -> List[WorkflowException]:
        t0 = time.time()
        exceptions = []
        for e in exceptions_data:
            item = WorkflowException(
                exception_id=e.get("exception_id", f"ex_{len(exceptions)+1}"),
                trigger_condition=e["trigger_condition"],
                occurrence_frequency=e.get("occurrence_frequency", "5% of runs"),
                current_state_resolution=e.get("current_state_resolution", "Operator manually re-routes"),
                future_state_handling=e.get("future_state_handling", "routed to person"),
                must_resolve_before_pilot=e.get("must_resolve_before_pilot", True)
            )
            exceptions.append(item)
            
        log_agent_event(
            agent_name="The Designer",
            stage="03-workflow-design",
            skill_invoked="exception-catalog",
            action="Cataloged boundary edge cases and failure modes",
            input_payload={"workflow": workflow_name, "exceptions_count": len(exceptions)},
            output_summary=f"Cataloged {len(exceptions)} exceptions. Must resolve pre-pilot: {sum(1 for ex in exceptions if ex.must_resolve_before_pilot)}",
            execution_time_ms=(time.time() - t0) * 1000
        )
        return exceptions
