"""OpenTelemetry-compatible JSONL structured audit logging for agent operations."""
import json
import os
import time
from datetime import datetime, timezone
from typing import Dict, Any, Optional

AUDIT_LOG_FILE = os.path.expanduser("~/.gemini/antigravity-cli/scratch/claude-ai-integration-dept/audit_trail.jsonl")

def log_agent_event(
    agent_name: str,
    stage: str,
    skill_invoked: str,
    action: str,
    input_payload: Dict[str, Any],
    output_summary: str,
    execution_time_ms: float,
    verdict: Optional[str] = None,
    human_signoff_required: bool = False,
    human_approver: Optional[str] = None
):
    os.makedirs(os.path.dirname(AUDIT_LOG_FILE), exist_ok=True)
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "trace_id": f"trace_{int(time.time()*1000)}",
        "agent": agent_name,
        "stage": stage,
        "skill": skill_invoked,
        "action": action,
        "input_snapshot": input_payload,
        "output_summary": output_summary,
        "execution_time_ms": round(execution_time_ms, 2),
        "verdict": verdict,
        "hitl": {
            "signoff_required": human_signoff_required,
            "approver": human_approver,
            "status": "APPROVED" if human_approver else ("PENDING_APPROVAL" if human_signoff_required else "N/A")
        }
    }
    with open(AUDIT_LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")
    return event
