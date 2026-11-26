"""Domain models and Pydantic v2 schemas for Enterprise AI Integration Department."""
from enum import Enum
from typing import List, Dict, Optional, Any, Union
from pydantic import BaseModel, Field, field_validator

# -------------------------------------------------------------
# Common Enums
# -------------------------------------------------------------
class ReadinessVerdict(str, Enum):
    BUILD_NOW = "BUILD NOW"
    FIX_FIRST = "FIX FIRST"
    DONT_BUILD = "DON'T BUILD"

class ActionBox(str, Enum):
    DO_NOW = "Do now (high impact, low effort)"
    PLAN = "Plan (high impact, high effort)"
    QUICK_FIX = "Quick fix (low impact, low effort)"
    SKIP = "Skip (low impact, high effort)"

class SensitivityLevel(str, Enum):
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"

class ExecutionMode(str, Enum):
    CLAUDE_DOES_IT = "CLAUDE DOES IT"
    CLAUDE_DRAFTS_PERSON_APPROVES = "CLAUDE DRAFTS / PERSON APPROVES"
    PERSON_DOES_IT = "PERSON DOES IT"

class PilotDecision(str, Enum):
    GO = "GO"
    CHANGE = "CHANGE"
    STOP = "STOP"

# -------------------------------------------------------------
# Stage 1: Opportunity Discovery Models
# -------------------------------------------------------------
class ProcessItem(BaseModel):
    id: str = Field(..., description="Unique identifier for the process")
    name: str = Field(..., description="Process name")
    team: str = Field(..., description="Owning team/department")
    owner: str = Field(..., description="Process owner / role")
    frequency: str = Field(..., description="e.g. Daily, Weekly, Bi-weekly")
    time_per_run_hours: float = Field(..., ge=0.0, description="Hours required per run")
    runs_per_week: float = Field(..., ge=0.0, description="Estimated executions per week")
    total_hours_per_week: float = Field(..., ge=0.0, description="Calculated hours per week")
    inputs: List[str] = Field(default_factory=list, description="Data/documents consumed")
    outputs: List[str] = Field(default_factory=list, description="Deliverables produced")
    repetitive_work_types: List[str] = Field(
        default_factory=list,
        description="Reading, sorting, drafting, summarizing, checking, copying between systems"
    )
    source_reference: str = Field(..., description="Document line or interview transcript source")
    is_time_estimated: bool = Field(False, description="True if time is an unverified guess")

class ImpactScorerInput(BaseModel):
    process_name: str
    impact_score: int = Field(..., ge=1, le=5, description="1-5 based on hours, revenue/cost, error severity")
    impact_justification: str
    effort_score: int = Field(..., ge=1, le=5, description="1-5 based on data quality, system count, exceptions, change")
    effort_justification: str
    has_guess: bool = Field(False, description="Whether score relies on unconfirmed guesses")

class ImpactScorerResult(BaseModel):
    process_name: str
    impact_score: int
    impact_justification: str
    effort_score: int
    effort_justification: str
    priority_score: int = Field(..., description="Calculated as Impact x (6 - Effort)")
    action_box: ActionBox
    has_guess: bool

class TimeAuditTask(BaseModel):
    task_name: str
    hours_per_week: float
    inputs: List[str]
    outputs: List[str]
    frequency: str
    redo_frequency: str
    repetitive_nature_notes: str

class QuickWinAnalysis(BaseModel):
    winning_workflow: str
    selection_reason: str
    expected_result_90_days: str
    primary_risk: str
    sponsor_role: str
    runner_up_workflow: str
    runner_up_rejection_reason: str

# -------------------------------------------------------------
# Stage 2: Data & Systems Readiness Models
# -------------------------------------------------------------
class FieldReadiness(BaseModel):
    field_name: str
    total_records_checked: int = 30
    present_count: int
    consistent_format_count: int
    plausible_value_count: int
    passed_all_checks_count: int
    score_percentage: float = Field(..., ge=0.0, le=100.0)
    sample_failing_rows: List[Dict[str, Any]] = Field(default_factory=list)

class DataReadinessReport(BaseModel):
    workflow_name: str
    sample_size: int
    field_scores: Dict[str, FieldReadiness]
    overall_score: float
    verdict: ReadinessVerdict
    failing_fields: List[str] = Field(default_factory=list)
    verdict_explanation: str

class SystemConnection(BaseModel):
    step_number: int
    system_name: str
    access_type: str = Field(..., description="'read' or 'write'")
    data_payload: str
    current_connection_method: str = Field(..., description="manual export, API, connector, copy-paste")
    system_owner: str
    connection_exists_today: bool
    pilot_copy_paste_acceptable: bool = False

class SystemsMapReport(BaseModel):
    workflow_name: str
    connections: List[SystemConnection]
    existing_connections: List[str]
    connections_to_build: List[str]
    copy_paste_eligible_steps: List[str]

class AccessPermission(BaseModel):
    data_source: str
    content_description: str
    sensitivity: SensitivityLevel
    authorized_human_roles: List[str]
    ai_access_required: str = Field(..., description="'read' or 'write' or 'none'")
    narrowest_viable_scope: str
    is_restricted: bool = False
    required_approver: Optional[str] = None

class DataFixItem(BaseModel):
    field_name: str
    issue_description: str
    affected_rows_count: int
    recommended_remediation: str
    owner: str
    estimated_effort_hours: float
    blocks_pilot: bool
    unblocked_workflow_percentage: float

# -------------------------------------------------------------
# Stage 3: Workflow Design Models
# -------------------------------------------------------------
class AsIsStep(BaseModel):
    step_number: int
    actor_role: str
    input_artifacts: str
    action_taken: str
    output_artifacts: str
    system_used: str
    typical_working_time_mins: float
    waiting_time_mins: float
    error_rate_percentage: float

class WorkflowAsIsMap(BaseModel):
    workflow_name: str
    steps: List[AsIsStep]
    total_working_time_mins: float
    total_waiting_time_mins: float
    total_cycle_time_mins: float
    top_time_loss_steps: List[int]

class TargetFlowStep(BaseModel):
    step_number: int
    action_name: str
    execution_mode: ExecutionMode
    input_contract: str
    output_contract: str
    responsible_actor: str
    working_time_mins: float
    waiting_time_mins: float
    is_critical_boundary: bool = Field(
        False, 
        description="True if step touches customers, money, or legal commitments"
    )

class TargetFlowDesign(BaseModel):
    workflow_name: str
    steps: List[TargetFlowStep]
    baseline_cycle_time_hours: float
    target_cycle_time_hours: float
    cycle_time_reduction_pct: float
    hours_per_week_recovered: float
    human_retained_steps_count: int

class HandoffSpec(BaseModel):
    step_number: int
    reviewing_role: str
    review_payload_presented: str
    sla_response_time_hours: float
    timeout_action: str = Field(..., description="Escalation or halt behavior if reviewer misses SLA")
    rejection_criteria: str
    escalation_path: str

class WorkflowException(BaseModel):
    exception_id: str
    trigger_condition: str
    occurrence_frequency: str
    current_state_resolution: str
    future_state_handling: str = Field(..., description="'handled by Claude', 'routed to person', or 'stopped'")
    must_resolve_before_pilot: bool

# -------------------------------------------------------------
# Stage 4: Pilot Build & Rollout Models
# -------------------------------------------------------------
class PilotCharter(BaseModel):
    workflow_name: str
    target_team: str
    target_site: str
    duration_weeks: int = Field(8, ge=4, le=12)
    start_date: str
    end_date: str
    executive_sponsor: str
    pilot_lead: str
    in_scope_boundaries: List[str]
    out_of_scope_phase_two: List[str]
    decision_gate_deliverable: str = "Go / Change / Stop evaluation"

class SuccessCriterion(BaseModel):
    metric_name: str
    measurement_method: str
    baseline_value: float
    baseline_source: str
    target_value: float
    unit: str
    category: str = Field(..., description="'quality', 'adoption', 'cycle_time', 'cost'")
    decision_threshold_go: float
    decision_threshold_stop: float

class PilotWeeklyMetric(BaseModel):
    criterion_name: str
    week_number: int
    current_week_value: float
    previous_week_value: float
    baseline_value: float
    target_value: float
    is_on_track: bool

class PilotScorecard(BaseModel):
    week_number: int
    workflow_name: str
    metrics: List[PilotWeeklyMetric]
    broken_items_this_week: List[str]
    fixes_deployed_this_week: List[str]
    open_blockers: List[Dict[str, str]]
    trajectory: PilotDecision

# -------------------------------------------------------------
# Stage 5: Governance & Risk Models
# -------------------------------------------------------------
class ModelRegistryEntry(BaseModel):
    id: str
    tool_or_model_name: str
    vendor_name: str
    internal_owner: str
    associated_workflows: List[str]
    data_touched: List[str]
    sensitivity: SensitivityLevel
    approved_date: str
    approved_by: str
    next_review_date: str
    is_past_review_date: bool = False

class VendorVettingItem(BaseModel):
    question: str
    status: str = Field(..., description="'confirmed', 'claimed', or 'unknown'")
    source_evidence: str

class VendorVettingReport(BaseModel):
    vendor_name: str
    overall_status: str
    confirmed_items: List[VendorVettingItem]
    claimed_items: List[VendorVettingItem]
    unknown_items: List[VendorVettingItem]
    required_vendor_actions: List[str]

class RiskItem(BaseModel):
    category: str = Field(..., description="wrong output, data exposure, unchecked step, outage, cost overrun")
    likelihood: str = Field(..., description="'Low', 'Medium', 'High'")
    severity: str = Field(..., description="'Low', 'Medium', 'High', 'Critical'")
    detection_mechanism: str
    fallback_mitigation: str

class RiskReviewReport(BaseModel):
    workflow_name: str
    risks: List[RiskItem]
    verdict: str = Field(..., description="'READY', 'READY WITH CONDITIONS', 'NOT READY'")
    conditions: List[str] = Field(default_factory=list)

# -------------------------------------------------------------
# Stage 6: ROI & Board Reporting Models
# -------------------------------------------------------------
class ROIScenario(BaseModel):
    scenario_name: str = Field(..., description="'Downside', 'Base', 'Upside'")
    hours_saved_per_week: float
    loaded_hourly_cost: float
    error_cost_avoided_annual: float
    revenue_uplift_annual: float
    build_cost_one_time: float
    annual_running_cost: float
    net_annual_savings: float
    payback_months: float
    roi_12_month_percent: float

class ROIModelResult(BaseModel):
    workflow_name: str
    downside: ROIScenario
    base: ROIScenario
    upside: ROIScenario
    key_assumptions: List[Dict[str, str]]
    most_sensitive_assumption: str
    downside_first_summary: str

class AdoptionTrackerReport(BaseModel):
    workflow_name: str
    expected_users: int
    weekly_active_users: int
    adoption_rate_pct: float
    average_runs_per_user_weekly: float
    new_flow_volume_pct: float
    stalled_teams: List[Dict[str, str]]
    recommended_interventions: List[str]

class BoardMemo(BaseModel):
    quarter: str
    line_one_ask: str
    initiatives_built: List[str]
    success_criteria_results: List[Dict[str, Any]]
    total_invested_cost: float
    total_delivered_return: float
    key_learnings: List[str]
    next_quarter_roadmap: List[str]
