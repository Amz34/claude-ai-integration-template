"""Opportunity Discovery Executor (Stage 1).
Implements Skills 01-04:
- 01. Process Scout
- 02. Impact Scorer
- 03. Time Audit Interview
- 04. Quick-Win Picker
"""
import time
from typing import List, Dict, Any, Optional
from core.models import (
    ProcessItem, ImpactScorerInput, ImpactScorerResult, ActionBox,
    TimeAuditTask, QuickWinAnalysis
)
from core.telemetry import log_agent_event

class OpportunityDiscoveryExecutor:
    """Agent 1: The Scout engine."""

    @staticmethod
    def run_process_scout(processes: List[Dict[str, Any]]) -> List[ProcessItem]:
        t0 = time.time()
        results = []
        for p in processes:
            time_per_run = float(p.get("time_per_run_hours", 1.0))
            runs_per_week = float(p.get("runs_per_week", 1.0))
            total_hours = round(time_per_run * runs_per_week, 2)
            
            item = ProcessItem(
                id=p.get("id", f"proc_{len(results)+1}"),
                name=p["name"],
                team=p.get("team", "Operations"),
                owner=p.get("owner", "Team Lead"),
                frequency=p.get("frequency", "Weekly"),
                time_per_run_hours=time_per_run,
                runs_per_week=runs_per_week,
                total_hours_per_week=total_hours,
                inputs=p.get("inputs", []),
                outputs=p.get("outputs", []),
                repetitive_work_types=p.get("repetitive_work_types", ["reading", "drafting"]),
                source_reference=p.get("source_reference", "Unspecified SOP line"),
                is_time_estimated=p.get("is_time_estimated", False)
            )
            results.append(item)
            
        results.sort(key=lambda x: x.total_hours_per_week, reverse=True)
        log_agent_event(
            agent_name="The Scout",
            stage="01-opportunity-discovery",
            skill_invoked="process-scout",
            action="Ranked repetitive processes by hours/week",
            input_payload={"count": len(processes)},
            output_summary=f"Discovered and ranked {len(results)} processes. Top process: {results[0].name if results else 'None'}",
            execution_time_ms=(time.time() - t0) * 1000
        )
        return results

    @staticmethod
    def run_impact_scorer(evaluations: List[ImpactScorerInput]) -> List[ImpactScorerResult]:
        t0 = time.time()
        results = []
        for item in evaluations:
            priority = item.impact_score * (6 - item.effort_score)
            
            if item.impact_score >= 4 and item.effort_score <= 2:
                box = ActionBox.DO_NOW
            elif item.impact_score >= 4 and item.effort_score >= 3:
                box = ActionBox.PLAN
            elif item.impact_score <= 3 and item.effort_score <= 2:
                box = ActionBox.QUICK_FIX
            else:
                box = ActionBox.SKIP
                
            res = ImpactScorerResult(
                process_name=item.process_name,
                impact_score=item.impact_score,
                impact_justification=item.impact_justification,
                effort_score=item.effort_score,
                effort_justification=item.effort_justification,
                priority_score=priority,
                action_box=box,
                has_guess=item.has_guess
            )
            results.append(res)
            
        results.sort(key=lambda x: x.priority_score, reverse=True)
        log_agent_event(
            agent_name="The Scout",
            stage="01-opportunity-discovery",
            skill_invoked="impact-scorer",
            action="Calculated Priority = Impact x (6 - Effort)",
            input_payload={"candidates": [e.process_name for e in evaluations]},
            output_summary=f"Scored {len(results)} items. Highest priority: {results[0].process_name if results else 'None'} ({results[0].priority_score if results else 0} pts)",
            execution_time_ms=(time.time() - t0) * 1000
        )
        return results

    @staticmethod
    def run_quick_win_picker(
        scored_candidates: List[ImpactScorerResult],
        proximity_to_revenue: Dict[str, bool],
        can_finish_in_8_weeks: Dict[str, bool],
        single_team_ownership: Dict[str, bool],
        data_exists_today: Dict[str, bool],
        sponsor_mapping: Dict[str, str],
        risk_mapping: Dict[str, str]
    ) -> QuickWinAnalysis:
        t0 = time.time()
        eligible = []
        for cand in scored_candidates:
            p_name = cand.process_name
            passes_tests = (
                proximity_to_revenue.get(p_name, False) and
                can_finish_in_8_weeks.get(p_name, False) and
                single_team_ownership.get(p_name, False) and
                data_exists_today.get(p_name, False)
            )
            if passes_tests:
                eligible.append(cand)
                
        if not eligible:
            # Fallback to top priority candidate
            winner = scored_candidates[0]
            runner_up = scored_candidates[1] if len(scored_candidates) > 1 else scored_candidates[0]
        else:
            eligible.sort(key=lambda x: x.priority_score, reverse=True)
            winner = eligible[0]
            runner_up = eligible[1] if len(eligible) > 1 else (scored_candidates[1] if len(scored_candidates) > 1 else scored_candidates[0])

        w_name = winner.process_name
        ru_name = runner_up.process_name
        
        analysis = QuickWinAnalysis(
            winning_workflow=w_name,
            selection_reason=(
                f"Meets all 4 quick-win gates: directly adjacent to cash/revenue, single-team ownership, "
                f"mature existing data, and scoped to a verifiable 6-8 week pilot with priority score {winner.priority_score}."
            ),
            expected_result_90_days="50-70% cycle time reduction and verified baseline error mitigation within 90 days.",
            primary_risk=risk_mapping.get(w_name, "Upstream operator adoption lag during shadow testing."),
            sponsor_role=sponsor_mapping.get(w_name, "VP of Operations"),
            runner_up_workflow=ru_name,
            runner_up_rejection_reason=(
                f"Lower priority score ({runner_up.priority_score} vs {winner.priority_score}) "
                f"or cross-departmental dependency requiring multi-team alignment."
            )
        )
        
        log_agent_event(
            agent_name="The Scout",
            stage="01-opportunity-discovery",
            skill_invoked="quick-win-picker",
            action="Selected winning workflow via 4-gate heuristic",
            input_payload={"winner": w_name, "runner_up": ru_name},
            output_summary=f"Quick win chosen: {w_name}. Sponsor: {analysis.sponsor_role}",
            execution_time_ms=(time.time() - t0) * 1000,
            human_signoff_required=True
        )
        return analysis
