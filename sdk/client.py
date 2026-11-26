"""Enterprise AI Integration Department Python SDK."""
from typing import List, Dict, Any, Optional
from ai_dept.core.models import (
    ProcessItem, ImpactScorerInput, ImpactScorerResult, QuickWinAnalysis,
    DataReadinessReport, SystemsMapReport, AccessPermission, DataFixItem,
    WorkflowAsIsMap, TargetFlowDesign, HandoffSpec, WorkflowException,
    PilotCharter, SuccessCriterion, PilotScorecard,
    VendorVettingReport, RiskReviewReport, ROIModelResult, AdoptionTrackerReport, BoardMemo
)
from ai_dept.core.config import DEFAULT_CONFIG
from ai_dept.discovery import OpportunityDiscoveryExecutor
from ai_dept.readiness import DataReadinessExecutor
from ai_dept.workflow import WorkflowDesignExecutor
from ai_dept.pilot import PilotBuildRolloutExecutor
from ai_dept.governance import GovernanceRiskExecutor
from ai_dept.roi import ROIBoardReportingExecutor
from playbooks.sprint_orchestrator import SprintOrchestrator

class AIIntegrationDepartmentClient:
    """Unified developer SDK client for enterprise AI integration."""

    def __init__(self, config=None):
        self.config = config or DEFAULT_CONFIG
        self.scout = OpportunityDiscoveryExecutor
        self.data_lead = DataReadinessExecutor
        self.designer = WorkflowDesignExecutor
        self.pilot_lead = PilotBuildRolloutExecutor
        self.risk_lead = GovernanceRiskExecutor
        self.roi_lead = ROIBoardReportingExecutor
        self.orchestrator = SprintOrchestrator

    # Discovery
    def discover_processes(self, processes: List[Dict[str, Any]]) -> List[ProcessItem]:
        return self.scout.run_process_scout(processes)

    def score_impact(self, items: List[ImpactScorerInput]) -> List[ImpactScorerResult]:
        return self.scout.run_impact_scorer(items)

    def select_quick_win(self, **kwargs) -> QuickWinAnalysis:
        return self.scout.run_quick_win_picker(**kwargs)

    # Data Readiness
    def test_data_readiness(self, workflow_name: str, records: List[Dict[str, Any]], required_fields: List[str]) -> DataReadinessReport:
        return self.data_lead.run_data_readiness_test(workflow_name, records, required_fields)

    def map_systems(self, workflow_name: str, connections_data: List[Dict[str, Any]]) -> SystemsMapReport:
        return self.data_lead.run_systems_mapper(workflow_name, connections_data)

    def plan_access(self, workflow_name: str, sources: List[Dict[str, Any]]) -> List[AccessPermission]:
        return self.data_lead.run_access_planner(workflow_name, sources)

    # Workflow Design
    def map_as_is_workflow(self, workflow_name: str, steps: List[Dict[str, Any]]) -> WorkflowAsIsMap:
        return self.designer.run_workflow_mapper(workflow_name, steps)

    def design_target_flow(self, workflow_name: str, target_steps: List[Dict[str, Any]], baseline_cycle_hours: float) -> TargetFlowDesign:
        return self.designer.run_target_flow_designer(workflow_name, target_steps, baseline_cycle_hours)

    # Pilot Rollout
    def scope_pilot(self, **kwargs) -> PilotCharter:
        return self.pilot_lead.run_pilot_scoper(**kwargs)

    def build_success_criteria(self, criteria_defs: List[Dict[str, Any]]) -> List[SuccessCriterion]:
        return self.pilot_lead.run_success_criteria_builder(criteria_defs)

    def generate_pilot_scorecard(self, **kwargs) -> PilotScorecard:
        return self.pilot_lead.run_pilot_scorecard(**kwargs)

    # Governance & Risk
    def vet_vendor(self, vendor_name: str, questions: List[Dict[str, str]]) -> VendorVettingReport:
        return self.risk_lead.run_vendor_vetting(vendor_name, questions)

    def review_risk(self, workflow_name: str, risks: List[Dict[str, Any]]) -> RiskReviewReport:
        return self.risk_lead.run_risk_reviewer(workflow_name, risks)

    # ROI & Board Reporting
    def model_roi(self, **kwargs) -> ROIModelResult:
        return self.roi_lead.run_roi_modeler(**kwargs)

    def track_adoption(self, **kwargs) -> AdoptionTrackerReport:
        return self.roi_lead.run_adoption_tracker(**kwargs)

    def draft_board_memo(self, **kwargs) -> BoardMemo:
        return self.roi_lead.run_board_memo_writer(**kwargs)
