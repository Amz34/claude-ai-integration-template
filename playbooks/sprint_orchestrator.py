"""Sprint Orchestrator and Milestone Gate Evaluator.
Executes Playbooks 1, 2, and 3 milestone tripwires.
"""
from typing import Dict, Any, List
from core.models import PilotDecision

class SprintOrchestrator:
    """Orchestrates 30-Day and 90-Day Sprint Gates."""

    @staticmethod
    def evaluate_day_14_gate(priority_score: int) -> Dict[str, Any]:
        """Day 14: Is the first workflow worth it? If priority < 12, pick again."""
        passes = priority_score >= 12
        return {
            "day": 14,
            "gate_name": "Opportunity Viability Gate",
            "priority_score": priority_score,
            "threshold": 12,
            "gate_passed": passes,
            "directive": "Proceed to Workflow 2 (Data Readiness)" if passes else "STOP: Priority score below 12. Repick opportunity."
        }

    @staticmethod
    def evaluate_day_45_gate(off_track_criteria_count: int, weeks_evaluated: int = 3) -> Dict[str, Any]:
        """Day 45: Is the pilot on track? If >= 2 criteria off after 3 Fridays, change or stop."""
        passes = off_track_criteria_count < 2
        decision = PilotDecision.GO if off_track_criteria_count == 0 else (PilotDecision.CHANGE if passes else PilotDecision.STOP)
        return {
            "day": 45,
            "gate_name": "Mid-Pilot Performance Gate",
            "off_track_criteria_count": off_track_criteria_count,
            "gate_passed": passes,
            "recommended_decision": decision.value,
            "directive": "Continue pilot execution" if decision == PilotDecision.GO else (
                "Pivot workflow design / retrain operators" if decision == PilotDecision.CHANGE else
                "FAIL-CLOSED: Terminate pilot early to preserve capital."
            )
        }

    @staticmethod
    def evaluate_day_85_gate(downside_net_return: float, downside_payback_months: float) -> Dict[str, Any]:
        """Day 85: Does return hold in downside case? If not, don't scale."""
        holds = downside_net_return > 0 and downside_payback_months <= 12.0
        return {
            "day": 85,
            "gate_name": "Downside Economics Gate",
            "downside_net_return": downside_net_return,
            "downside_payback_months": downside_payback_months,
            "gate_passed": holds,
            "directive": "Scale to production: downside case verified viable" if holds else "DO NOT SCALE: Downside case yields negative return or payback > 12 mo."
        }
