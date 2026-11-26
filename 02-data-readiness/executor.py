"""Data & Systems Readiness Executor (Stage 2).
Implements Skills 05-08:
- 05. Data Readiness Test (30-record empirical test, 90%/70% threshold)
- 06. Systems Mapper
- 07. Access Planner
- 08. Data Fix List
"""
import time
import random
from typing import List, Dict, Any, Optional
from core.models import (
    ReadinessVerdict, FieldReadiness, DataReadinessReport,
    SystemConnection, SystemsMapReport, AccessPermission, SensitivityLevel,
    DataFixItem
)
from core.telemetry import log_agent_event

class DataReadinessExecutor:
    """Agent 2: The Data Lead engine."""

    @staticmethod
    def run_data_readiness_test(
        workflow_name: str,
        records: List[Dict[str, Any]],
        required_fields: List[str],
        sample_size: int = 30
    ) -> DataReadinessReport:
        t0 = time.time()
        n = min(sample_size, len(records))
        sample = random.sample(records, n) if len(records) > n else list(records)
        
        field_scores: Dict[str, FieldReadiness] = {}
        failing_fields = []
        
        for field in required_fields:
            present_cnt = 0
            format_cnt = 0
            plausible_cnt = 0
            passed_cnt = 0
            failing_rows = []
            
            for row in sample:
                val = row.get(field)
                is_present = val is not None and str(val).strip() != "" and str(val).strip().lower() != "nan"
                is_consistent = False
                is_plausible = False
                
                if is_present:
                    present_cnt += 1
                    # Basic consistency check: string representation not corrupted
                    val_str = str(val).strip()
                    if len(val_str) < 500 and not val_str.startswith("ERROR"):
                        is_consistent = True
                        format_cnt += 1
                        
                    # Basic plausibility: not dummy placeholder
                    if val_str.lower() not in ["n/a", "test", "dummy", "null", "none", "xxx", "00000"]:
                        is_plausible = True
                        plausible_cnt += 1
                        
                if is_present and is_consistent and is_plausible:
                    passed_cnt += 1
                else:
                    if len(failing_rows) < 5:
                        failing_rows.append({"row": row, "reason": f"Failed check on field '{field}': value='{val}'"})
                        
            pct = round((passed_cnt / n) * 100.0, 1) if n > 0 else 0.0
            field_scores[field] = FieldReadiness(
                field_name=field,
                total_records_checked=n,
                present_count=present_cnt,
                consistent_format_count=format_cnt,
                plausible_value_count=plausible_cnt,
                passed_all_checks_count=passed_cnt,
                score_percentage=pct,
                sample_failing_rows=failing_rows
            )
            if pct < 90.0:
                failing_fields.append(field)
                
        # Determine overall score & verdict
        scores = [f.score_percentage for f in field_scores.values()]
        min_score = min(scores) if scores else 0.0
        avg_score = round(sum(scores) / len(scores), 1) if scores else 0.0
        
        if min_score >= 90.0:
            verdict = ReadinessVerdict.BUILD_NOW
            explanation = f"All {len(required_fields)} required fields scored >= 90% (Average: {avg_score}%). Data is production-ready."
        elif min_score >= 70.0:
            verdict = ReadinessVerdict.FIX_FIRST
            explanation = f"{len(failing_fields)} field(s) scored between 70% and 89% (Worst: {min_score}%). Remediate data fixes before starting pilot."
        else:
            verdict = ReadinessVerdict.DONT_BUILD
            explanation = f"Critical data failure: {len(failing_fields)} field(s) scored below 70% (Worst: {min_score}%). Do not proceed with automation."

        report = DataReadinessReport(
            workflow_name=workflow_name,
            sample_size=n,
            field_scores=field_scores,
            overall_score=avg_score,
            verdict=verdict,
            failing_fields=failing_fields,
            verdict_explanation=explanation
        )

        log_agent_event(
            agent_name="The Data Lead",
            stage="02-data-readiness",
            skill_invoked="data-readiness-test",
            action="Executed 30-record sample verification",
            input_payload={"workflow": workflow_name, "sample_size": n, "fields": required_fields},
            output_summary=f"Verdict: {verdict.value} (Min score: {min_score}%, Avg: {avg_score}%)",
            execution_time_ms=(time.time() - t0) * 1000,
            verdict=verdict.value
        )
        return report

    @staticmethod
    def run_systems_mapper(
        workflow_name: str,
        connections_data: List[Dict[str, Any]]
    ) -> SystemsMapReport:
        t0 = time.time()
        connections = []
        existing = []
        to_build = []
        copy_paste = []
        
        for c in connections_data:
            conn = SystemConnection(
                step_number=c["step_number"],
                system_name=c["system_name"],
                access_type=c["access_type"],
                data_payload=c["data_payload"],
                current_connection_method=c["current_connection_method"],
                system_owner=c["system_owner"],
                connection_exists_today=c.get("connection_exists_today", False),
                pilot_copy_paste_acceptable=c.get("pilot_copy_paste_acceptable", False)
            )
            connections.append(conn)
            if conn.connection_exists_today:
                existing.append(f"{conn.system_name} ({conn.access_type})")
            else:
                to_build.append(f"{conn.system_name} ({conn.access_type})")
            if conn.pilot_copy_paste_acceptable:
                copy_paste.append(f"Step {conn.step_number}: {conn.system_name}")

        report = SystemsMapReport(
            workflow_name=workflow_name,
            connections=connections,
            existing_connections=existing,
            connections_to_build=to_build,
            copy_paste_eligible_steps=copy_paste
        )
        
        log_agent_event(
            agent_name="The Data Lead",
            stage="02-data-readiness",
            skill_invoked="systems-mapper",
            action="Mapped systems integration architecture",
            input_payload={"workflow": workflow_name, "total_systems": len(connections)},
            output_summary=f"Existing: {len(existing)}, To Build: {len(to_build)}, Copy-Paste Eligible: {len(copy_paste)}",
            execution_time_ms=(time.time() - t0) * 1000
        )
        return report

    @staticmethod
    def run_access_planner(
        workflow_name: str,
        sources: List[Dict[str, Any]]
    ) -> List[AccessPermission]:
        t0 = time.time()
        permissions = []
        for s in sources:
            sens = SensitivityLevel(s.get("sensitivity", "internal"))
            is_restricted = sens == SensitivityLevel.RESTRICTED
            perm = AccessPermission(
                data_source=s["data_source"],
                content_description=s["content_description"],
                sensitivity=sens,
                authorized_human_roles=s.get("authorized_human_roles", ["Team Lead"]),
                ai_access_required=s.get("ai_access_required", "read"),
                narrowest_viable_scope=s.get("narrowest_viable_scope", "Read-only sanitized export"),
                is_restricted=is_restricted,
                required_approver=s.get("required_approver", "CISO / Compliance Officer" if is_restricted else None)
            )
            permissions.append(perm)
            
        log_agent_event(
            agent_name="The Data Lead",
            stage="02-data-readiness",
            skill_invoked="access-planner",
            action="Defined RBAC data boundary rules",
            input_payload={"workflow": workflow_name, "sources_count": len(sources)},
            output_summary=f"Mapped permissions for {len(permissions)} sources. Restricted sources: {sum(1 for p in permissions if p.is_restricted)}",
            execution_time_ms=(time.time() - t0) * 1000,
            human_signoff_required=any(p.is_restricted for p in permissions)
        )
        return permissions

    @staticmethod
    def run_data_fix_list(
        failing_field_scores: List[FieldReadiness],
        owner_mapping: Dict[str, str],
        effort_mapping: Dict[str, float]
    ) -> List[DataFixItem]:
        t0 = time.time()
        fixes = []
        for f in failing_field_scores:
            unblock_pct = round(100.0 - f.score_percentage, 1)
            blocks_pilot = f.score_percentage < 70.0
            fix = DataFixItem(
                field_name=f.field_name,
                issue_description=f"Pass rate {f.score_percentage}% below threshold (present: {f.present_count}/30, format: {f.consistent_format_count}/30, plausible: {f.plausible_value_count}/30)",
                affected_rows_count=f.total_records_checked - f.passed_all_checks_count,
                recommended_remediation=f"Sanitize source schema, enforce validation rule, backfill null values for {f.field_name}",
                owner=owner_mapping.get(f.field_name, "Data Operations Lead"),
                estimated_effort_hours=effort_mapping.get(f.field_name, 8.0),
                blocks_pilot=blocks_pilot,
                unblocked_workflow_percentage=unblock_pct
            )
            fixes.append(fix)
            
        fixes.sort(key=lambda x: (x.blocks_pilot, x.unblocked_workflow_percentage), reverse=True)
        log_agent_event(
            agent_name="The Data Lead",
            stage="02-data-readiness",
            skill_invoked="data-fix-list",
            action="Ranked data remediation items",
            input_payload={"failing_count": len(failing_field_scores)},
            output_summary=f"Generated {len(fixes)} data remediation tasks. Pilot blockers: {sum(1 for fix in fixes if fix.blocks_pilot)}",
            execution_time_ms=(time.time() - t0) * 1000
        )
        return fixes
