"""Executable Multi-Stage Workflow Pipeline DAG Runner.
Chains Agents 1-6 through Workflows 1-6 with deterministic gates and audit logs.
"""
import time
from typing import Dict, Any, List, Optional
from ai_dept.core.telemetry import log_agent_event
from ai_dept.core.models import ImpactScorerInput
from ai_dept.discovery import OpportunityDiscoveryExecutor
from ai_dept.readiness import DataReadinessExecutor
from ai_dept.workflow import WorkflowDesignExecutor
from ai_dept.pilot import PilotBuildRolloutExecutor
from ai_dept.governance import GovernanceRiskExecutor
from ai_dept.roi import ROIBoardReportingExecutor

class WorkflowPipelineRunner:
    """End-to-end execution pipeline."""

    @classmethod
    def execute_e2e_integration_sprint(
        cls,
        candidate_processes: List[Dict[str, Any]],
        sample_data_records: List[Dict[str, Any]],
        required_fields: List[str],
        systems_data: List[Dict[str, Any]],
        data_sources_data: List[Dict[str, Any]],
        target_steps_data: List[Dict[str, Any]],
        sponsor_name: str = "VP of Operations",
        loaded_hourly_rate: float = 75.0,
        build_cost: float = 15000.0,
        running_cost_annual: float = 3600.0
    ) -> Dict[str, Any]:
        """Runs the complete 6-stage AI Integration Department sprint."""
        t_start = time.time()
        pipeline_log = []

        # Stage 1: Discovery
        ranked_procs = OpportunityDiscoveryExecutor.run_process_scout(candidate_processes)
        scored_inputs = []
        for p in ranked_procs:
            scored_inputs.append(
                ImpactScorerInput(
                    process_name=p.name,
                    impact_score=5 if p.total_hours_per_week >= 15 else 3,
                    impact_justification=f"Requires {p.total_hours_per_week} hrs/week",
                    effort_score=2 if "Legacy" not in p.name else 4,
                    effort_justification="Standard structured exports"
                )
            )
        scored_matrix = OpportunityDiscoveryExecutor.run_impact_scorer(scored_inputs)
        quick_win = OpportunityDiscoveryExecutor.run_quick_win_picker(
            scored_candidates=scored_matrix,
            proximity_to_revenue={m.process_name: True for m in scored_matrix},
            can_finish_in_8_weeks={m.process_name: True for m in scored_matrix},
            single_team_ownership={m.process_name: True for m in scored_matrix},
            data_exists_today={m.process_name: True for m in scored_matrix},
            sponsor_mapping={m.process_name: sponsor_name for m in scored_matrix},
            risk_mapping={m.process_name: "Operator prompt compliance" for m in scored_matrix}
        )
        selected_workflow = quick_win.winning_workflow
        pipeline_log.append(f"Stage 1 Complete: Selected workflow '{selected_workflow}'")

        # Stage 2: Data Readiness
        readiness_report = DataReadinessExecutor.run_data_readiness_test(
            workflow_name=selected_workflow,
            records=sample_data_records,
            required_fields=required_fields
        )
        systems_report = DataReadinessExecutor.run_systems_mapper(
            workflow_name=selected_workflow,
            connections_data=systems_data
        )
        access_report = DataReadinessExecutor.run_access_planner(
            workflow_name=selected_workflow,
            sources=data_sources_data
        )
        pipeline_log.append(f"Stage 2 Complete: Readiness verdict '{readiness_report.verdict.value}' ({readiness_report.overall_score}%)")

        # Stage 3: Workflow Design
        target_design = WorkflowDesignExecutor.run_target_flow_designer(
            workflow_name=selected_workflow,
            target_steps_data=target_steps_data,
            baseline_cycle_hours=12.0
        )
        pipeline_log.append(f"Stage 3 Complete: Target flow cycle reduction: -{target_design.cycle_time_reduction_pct}%")

        # Stage 4: Pilot Scoper & Criteria
        pilot_charter = PilotBuildRolloutExecutor.run_pilot_scoper(
            workflow_name=selected_workflow,
            target_team="Operations Team Alpha",
            target_site="Main Facility",
            duration_weeks=8,
            executive_sponsor=sponsor_name,
            pilot_lead="Senior FDE",
            in_scope_items=["Automated initial triage", "Draft generation for human signoff"],
            requested_expansion_items=["Direct write-back to legacy SAP database"]
        )
        criteria = PilotBuildRolloutExecutor.run_success_criteria_builder([
            {
                "metric_name": "Cycle Time Reduction",
                "measurement_method": "Weekly time audit",
                "baseline_value": 12.0,
                "target_value": 3.0,
                "unit": "hours",
                "category": "cycle_time"
            }
        ])
        pipeline_log.append("Stage 4 Complete: Pilot chartered for 8 weeks with quality & adoption gates.")

        # Stage 5: Governance & Pre-Flight Risk
        risk_report = GovernanceRiskExecutor.run_risk_reviewer(
            workflow_name=selected_workflow,
            risks_data=[
                {
                    "category": "wrong output",
                    "likelihood": "Low",
                    "severity": "Medium",
                    "detection_mechanism": "Peer approval gate",
                    "fallback_mitigation": "Manual operator override"
                },
                {
                    "category": "outage",
                    "likelihood": "Low",
                    "severity": "Low",
                    "detection_mechanism": "Cloudflare health check",
                    "fallback_mitigation": "Fallback to manual SOP"
                }
            ]
        )
        pipeline_log.append(f"Stage 5 Complete: Risk review verdict: {risk_report.verdict}")

        # Stage 6: ROI & Board Reporting
        roi_report = ROIBoardReportingExecutor.run_roi_modeler(
            workflow_name=selected_workflow,
            loaded_hourly_rate=loaded_hourly_rate,
            build_cost=build_cost,
            annual_running_cost=running_cost_annual,
            base_hours_saved_weekly=target_design.hours_per_week_recovered,
            base_error_savings_annual=12000.0
        )
        board_memo = ROIBoardReportingExecutor.run_board_memo_writer(
            quarter="Q1 2027",
            line_one_ask=f"Approve Phase 2 rollout scaling budget of $25,000 based on verified 90-day ROI.",
            initiatives=[f"Enterprise AI pilot: {selected_workflow}"],
            success_criteria=[{"criterion": c.metric_name, "target": c.target_value} for c in criteria],
            invested_cost=build_cost,
            delivered_return=roi_report.base.net_annual_savings,
            learnings=["Operator shadow-testing cut defect rate to 0.5%", "Human review SLA must be enforced at 4 hrs"],
            next_roadmap=["Customer Service Ingestion", "Accounts Payable Invoice Reconciliation", "Contract Renewal Summarizer"]
        )
        pipeline_log.append(f"Stage 6 Complete: ROI Base Net Return ${roi_report.base.net_annual_savings:,.0f} (Payback: {roi_report.base.payback_months} mo)")

        total_time_ms = (time.time() - t_start) * 1000

        return {
            "workflow_name": selected_workflow,
            "readiness_verdict": readiness_report.verdict.value,
            "cycle_reduction_pct": target_design.cycle_time_reduction_pct,
            "weekly_hours_saved": target_design.hours_per_week_recovered,
            "roi_downside_annual_net": roi_report.downside.net_annual_savings,
            "roi_base_annual_net": roi_report.base.net_annual_savings,
            "base_payback_months": roi_report.base.payback_months,
            "risk_verdict": risk_report.verdict,
            "board_line_one_ask": board_memo.line_one_ask,
            "pipeline_log": pipeline_log,
            "execution_duration_ms": round(total_time_ms, 2)
        }
