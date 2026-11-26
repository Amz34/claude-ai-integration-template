"""Governance & Risk Executor (Stage 5).
Implements Skills 17-20:
- 17. AI Use Policy Writer (plain English, approved tools, data boundaries)
- 18. Vendor Vetting Checklist (confirmed vs claimed vs unknown)
- 19. Model Register (approved tools, review date enforcement)
- 20. Risk Reviewer (5 risk categories, fallbacks, verdict)
"""
import time
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from core.models import (
    SensitivityLevel, ModelRegistryEntry, VendorVettingItem, VendorVettingReport,
    RiskItem, RiskReviewReport
)
from core.telemetry import log_agent_event

class GovernanceRiskExecutor:
    """Agent 5: The Risk Lead engine."""

    @staticmethod
    def run_vendor_vetting(
        vendor_name: str,
        vetting_questions: List[Dict[str, str]]
    ) -> VendorVettingReport:
        t0 = time.time()
        confirmed = []
        claimed = []
        unknown = []
        vendor_actions = []
        
        for q in vetting_questions:
            status = q.get("status", "unknown").lower()
            item = VendorVettingItem(
                question=q["question"],
                status=status,
                source_evidence=q.get("source_evidence", "Vendor website / sales deck")
            )
            if status == "confirmed":
                confirmed.append(item)
            elif status == "claimed":
                claimed.append(item)
            else:
                unknown.append(item)
                vendor_actions.append(f"Request explicit written contractual confirmation: {q['question']}")

        if len(unknown) == 0 and len(confirmed) >= len(claimed):
            overall = "APPROVED"
        elif len(unknown) <= 2:
            overall = "CONDITIONAL_APPROVAL"
        else:
            overall = "BLOCKED_PENDING_AUDIT"

        report = VendorVettingReport(
            vendor_name=vendor_name,
            overall_status=overall,
            confirmed_items=confirmed,
            claimed_items=claimed,
            unknown_items=unknown,
            required_vendor_actions=vendor_actions
        )

        log_agent_event(
            agent_name="The Risk Lead",
            stage="05-governance-risk",
            skill_invoked="vendor-vetting-checklist",
            action=f"Audited AI vendor '{vendor_name}'",
            input_payload={"vendor": vendor_name, "questions_count": len(vetting_questions)},
            output_summary=f"Status: {overall} (Confirmed: {len(confirmed)}, Claimed: {len(claimed)}, Unknowns: {len(unknown)})",
            execution_time_ms=(time.time() - t0) * 1000,
            verdict=overall
        )
        return report

    @staticmethod
    def run_model_register_audit(
        registered_models: List[Dict[str, Any]],
        detected_in_use_tools: List[str]
    ) -> Dict[str, Any]:
        t0 = time.time()
        now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        entries = []
        registered_names = set()
        expired_entries = []
        
        for m in registered_models:
            name = m["tool_or_model_name"]
            registered_names.add(name.lower())
            rev_date = m.get("next_review_date", "2027-01-01")
            is_expired = rev_date < now_str
            
            entry = ModelRegistryEntry(
                id=m.get("id", f"reg_{len(entries)+1}"),
                tool_or_model_name=name,
                vendor_name=m["vendor_name"],
                internal_owner=m["internal_owner"],
                associated_workflows=m.get("associated_workflows", []),
                data_touched=m.get("data_touched", []),
                sensitivity=SensitivityLevel(m.get("sensitivity", "internal")),
                approved_date=m.get("approved_date", "2026-01-01"),
                approved_by=m.get("approved_by", "CISO / InfoSec Committee"),
                next_review_date=rev_date,
                is_past_review_date=is_expired
            )
            entries.append(entry)
            if is_expired:
                expired_entries.append(name)

        # Shadow AI detection: in use but not registered
        shadow_ai_tools = [tool for tool in detected_in_use_tools if tool.lower() not in registered_names]

        audit_result = {
            "total_registered_tools": len(entries),
            "expired_review_tools": expired_entries,
            "detected_shadow_ai_tools": shadow_ai_tools,
            "compliance_healthy": len(expired_entries) == 0 and len(shadow_ai_tools) == 0,
            "entries": entries
        }

        log_agent_event(
            agent_name="The Risk Lead",
            stage="05-governance-risk",
            skill_invoked="model-register",
            action="Executed Model Register compliance audit",
            input_payload={"registered_count": len(entries), "in_use_detected": len(detected_in_use_tools)},
            output_summary=f"Audit complete. Expired: {len(expired_entries)}, Shadow AI detected: {len(shadow_ai_tools)}",
            execution_time_ms=(time.time() - t0) * 1000
        )
        return audit_result

    @staticmethod
    def run_risk_reviewer(
        workflow_name: str,
        risks_data: List[Dict[str, Any]]
    ) -> RiskReviewReport:
        t0 = time.time()
        risks = []
        has_critical = False
        conditions = []
        
        for r in risks_data:
            item = RiskItem(
                category=r["category"],
                likelihood=r.get("likelihood", "Medium"),
                severity=r.get("severity", "Medium"),
                detection_mechanism=r["detection_mechanism"],
                fallback_mitigation=r["fallback_mitigation"]
            )
            risks.append(item)
            if item.severity.upper() == "CRITICAL" and item.likelihood.upper() in ["MEDIUM", "HIGH"]:
                has_critical = True
                conditions.append(f"Resolve Critical Risk [{item.category}]: {item.fallback_mitigation}")
            elif item.severity.upper() == "HIGH":
                conditions.append(f"Mitigate High Risk [{item.category}]: Enforce {item.detection_mechanism}")

        if has_critical:
            verdict = "NOT READY"
        elif len(conditions) > 0:
            verdict = "READY WITH CONDITIONS"
        else:
            verdict = "READY"

        report = RiskReviewReport(
            workflow_name=workflow_name,
            risks=risks,
            verdict=verdict,
            conditions=conditions
        )

        log_agent_event(
            agent_name="The Risk Lead",
            stage="05-governance-risk",
            skill_invoked="risk-reviewer",
            action=f"Completed pre-flight risk review for {workflow_name}",
            input_payload={"workflow": workflow_name, "risks_count": len(risks)},
            output_summary=f"Risk Verdict: {verdict} (Conditions flagged: {len(conditions)})",
            execution_time_ms=(time.time() - t0) * 1000,
            verdict=verdict
        )
        return report
