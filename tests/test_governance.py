"""Tests for Stage 5: Governance & Risk."""
import pytest
from ai_dept.governance import GovernanceRiskExecutor

def test_vendor_vetting_status():
    questions = [
        {"question": "SOC2 Type II certified?", "status": "confirmed"},
        {"question": "Customer data excluded from model training?", "status": "confirmed"},
        {"question": "Audit logging exportable?", "status": "claimed"}
    ]
    rep = GovernanceRiskExecutor.run_vendor_vetting("Vendor SecureAI", questions)
    assert rep.overall_status == "APPROVED"
    assert len(rep.confirmed_items) == 2

def test_shadow_ai_detection():
    registered = [
        {"tool_or_model_name": "Claude Enterprise", "vendor_name": "Anthropic", "internal_owner": "CTO"},
        {"tool_or_model_name": "GitHub Copilot", "vendor_name": "Microsoft", "internal_owner": "VP Eng"}
    ]
    detected = ["Claude Enterprise", "ChatGPT Plus", "Midjourney", "GitHub Copilot"]
    audit = GovernanceRiskExecutor.run_model_register_audit(registered, detected)
    assert len(audit["detected_shadow_ai_tools"]) == 2
    assert "ChatGPT Plus" in audit["detected_shadow_ai_tools"]
    assert "Midjourney" in audit["detected_shadow_ai_tools"]
    assert audit["compliance_healthy"] is False

def test_risk_reviewer_verdicts():
    risks = [
        {"category": "wrong output", "severity": "Critical", "likelihood": "High", "detection_mechanism": "Audit", "fallback_mitigation": "Stop"}
    ]
    rep = GovernanceRiskExecutor.run_risk_reviewer("Critical Workflow", risks)
    assert rep.verdict == "NOT READY"
