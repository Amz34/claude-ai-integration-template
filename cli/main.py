"""Enterprise AI Integration Department Unified CLI."""
import sys
import os
import json
import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ai_dept.core.models import ImpactScorerInput, ReadinessVerdict
from ai_dept.discovery import OpportunityDiscoveryExecutor
from ai_dept.readiness import DataReadinessExecutor
from ai_dept.workflow import WorkflowDesignExecutor
from ai_dept.pilot import PilotBuildRolloutExecutor
from ai_dept.governance import GovernanceRiskExecutor
from ai_dept.roi import ROIBoardReportingExecutor
from workflows.runner import WorkflowPipelineRunner
from playbooks.sprint_orchestrator import SprintOrchestrator

console = Console()

@click.group()
def cli():
    """Enterprise Claude AI Integration Department CLI."""
    pass

@cli.command("scout")
@click.option("--file", "-f", help="JSON file containing process definitions", required=False)
def scout_cmd(file):
    """Run Agent 1 (The Scout) opportunity discovery."""
    console.print(Panel.fit("[bold cyan]Agent 1: The Scout[/bold cyan] - Opportunity Discovery", border_style="cyan"))
    
    if file and os.path.exists(file):
        with open(file, "r") as f:
            processes = json.load(f)
    else:
        processes = [
            {"id": "p1", "name": "Vendor Invoice Extraction", "team": "Finance", "time_per_run_hours": 0.5, "runs_per_week": 40, "source_reference": "Finance SOP #12"},
            {"id": "p2", "name": "Customer Support Ticket Triage", "team": "CS", "time_per_run_hours": 0.25, "runs_per_week": 80, "source_reference": "CS Onboarding Doc"},
            {"id": "p3", "name": "Weekly Inventory Report Formatting", "team": "Supply Chain", "time_per_run_hours": 3.0, "runs_per_week": 1, "source_reference": "Warehouse SOP"}
        ]
        
    ranked = OpportunityDiscoveryExecutor.run_process_scout(processes)
    table = Table(title="Scouted Repetitive Business Processes (Ranked by Hours/Week)")
    table.add_column("Rank", justify="center")
    table.add_column("Process Name", style="bold")
    table.add_column("Team", style="green")
    table.add_column("Time/Run (h)", justify="right")
    table.add_column("Runs/Wk", justify="right")
    table.add_column("Total Hrs/Wk", justify="right", style="bold yellow")
    table.add_column("Source Line")

    for i, p in enumerate(ranked, start=1):
        table.add_row(str(i), p.name, p.team, f"{p.time_per_run_hours}h", str(p.runs_per_week), f"{p.total_hours_per_week}h", p.source_reference)
    console.print(table)

@cli.command("readiness")
@click.option("--workflow", default="Vendor Invoice Extraction", help="Target workflow name")
def readiness_cmd(workflow):
    """Run Agent 2 (The Data Lead) 30-row sample readiness test."""
    console.print(Panel.fit(f"[bold cyan]Agent 2: The Data Lead[/bold cyan] - Data Readiness Test for [bold]{workflow}[/bold]", border_style="cyan"))
    
    records = []
    for i in range(30):
        records.append({
            "invoice_id": f"INV-{1000+i}",
            "vendor_name": f"Vendor {chr(65 + (i % 5))}",
            "amount": round(50.0 + i * 15.2, 2),
            "due_date": "2026-12-15"
        })
    records[5]["amount"] = "INVALID"

    report = DataReadinessExecutor.run_data_readiness_test(
        workflow_name=workflow,
        records=records,
        required_fields=["invoice_id", "vendor_name", "amount", "due_date"]
    )
    
    color = "green" if report.verdict == ReadinessVerdict.BUILD_NOW else ("yellow" if report.verdict == ReadinessVerdict.FIX_FIRST else "red")
    console.print(f"\n[bold]Overall Score:[/bold] {report.overall_score}%")
    console.print(f"[bold]Verdict:[/bold] [{color}]{report.verdict.value}[/{color}]")
    console.print(f"[italic]{report.verdict_explanation}[/italic]\n")

    table = Table(title="30-Record Sample Checks by Field")
    table.add_column("Field Name")
    table.add_column("Present", justify="right")
    table.add_column("Consistent Format", justify="right")
    table.add_column("Plausible Value", justify="right")
    table.add_column("Score %", justify="right", style="bold")

    for f_name, f_data in report.field_scores.items():
        table.add_row(
            f_name,
            f"{f_data.present_count}/30",
            f"{f_data.consistent_format_count}/30",
            f"{f_data.plausible_value_count}/30",
            f"{f_data.score_percentage}%"
        )
    console.print(table)

@cli.command("roi")
@click.option("--workflow", default="Vendor Invoice Extraction", help="Workflow name")
@click.option("--hours", default=20.0, type=float, help="Base hours saved per week")
@click.option("--rate", default=75.0, type=float, help="Loaded hourly labor rate ($)")
def roi_cmd(workflow, hours, rate):
    """Run Agent 6 (The ROI Lead) 3-scenario financial model."""
    console.print(Panel.fit(f"[bold cyan]Agent 6: The ROI Lead[/bold cyan] - Downside-First ROI Model for [bold]{workflow}[/bold]", border_style="cyan"))
    
    result = ROIBoardReportingExecutor.run_roi_modeler(
        workflow_name=workflow,
        loaded_hourly_rate=rate,
        build_cost=15000.0,
        annual_running_cost=3600.0,
        base_hours_saved_weekly=hours,
        base_error_savings_annual=8000.0
    )
    
    table = Table(title="3-Scenario Financial Projection (Downside Shown First)")
    table.add_column("Scenario", style="bold")
    table.add_column("Hrs/Wk Saved", justify="right")
    table.add_column("Net Annual Savings ($)", justify="right", style="green")
    table.add_column("Payback (Months)", justify="right")
    table.add_column("12-Month ROI %", justify="right", style="bold")

    for sc in [result.downside, result.base, result.upside]:
        color = "yellow" if sc.scenario_name == "Downside" else ("cyan" if sc.scenario_name == "Base" else "green")
        table.add_row(
            f"[{color}]{sc.scenario_name}[/{color}]",
            f"{sc.hours_saved_per_week}h",
            f"${sc.net_annual_savings:,.0f}",
            f"{sc.payback_months} mo",
            f"{sc.roi_12_month_percent}%"
        )
    console.print(table)
    console.print(f"\n[bold yellow]Most Sensitive Assumption:[/bold yellow] {result.most_sensitive_assumption}")

    """Sync and audit live AeroFleet Terminal private daemon infrastructure."""
    console.print(Panel.fit("[bold blue]AeroFleet Terminal Infrastructure Bridge[/bold blue] (Port 8971)", border_style="blue"))
    audit = AeroFleetBridge.audit_fleet_services()
    
    table = Table(title="AeroFleet Private Telemetry Status")
    table.add_column("Property", style="bold")
    table.add_column("Value", style="green")

    for k, v in audit.items():
        table.add_row(k, str(v))
    console.print(table)
    console.print("\n[bold green]✓ Bi-directional telemetry synced to audit_trail.jsonl[/bold green]")

@cli.command("pipeline")
def pipeline_cmd():
    """Run full end-to-end 6-stage Integration Sprint DAG."""
    console.print(Panel.fit("[bold green]Executing Full 6-Stage AI Integration Sprint Pipeline[/bold green]", border_style="green"))
    
    candidates = [
        {"id": "p1", "name": "Vendor Invoice Extraction", "team": "Finance", "time_per_run_hours": 0.5, "runs_per_week": 40, "source_reference": "Finance SOP #12"},
        {"id": "p2", "name": "Customer Support Ticket Triage", "team": "CS", "time_per_run_hours": 0.25, "runs_per_week": 80, "source_reference": "CS Onboarding Doc"}
    ]
    records = [{"invoice_id": f"INV-{i}", "vendor_name": "Acme", "amount": 100.0, "due_date": "2026-12-01"} for i in range(30)]
    
    res = WorkflowPipelineRunner.execute_e2e_integration_sprint(
        candidate_processes=candidates,
        sample_data_records=records,
        required_fields=["invoice_id", "vendor_name", "amount", "due_date"],
        systems_data=[{"step_number": 1, "system_name": "ERP", "access_type": "read", "data_payload": "PDF", "current_connection_method": "manual export", "system_owner": "IT"}],
        data_sources_data=[{"data_source": "ERP", "content_description": "Invoices", "sensitivity": "internal"}],
        target_steps_data=[
            {"step_number": 1, "action_name": "Extract Invoice Data", "execution_mode": "CLAUDE DOES IT", "input_contract": "PDF Invoice", "output_contract": "JSON Schema", "responsible_actor": "Claude", "working_time_mins": 1.0, "waiting_time_mins": 0.0},
            {"step_number": 2, "action_name": "Approve Payment", "execution_mode": "PERSON DOES IT", "input_contract": "JSON Schema", "output_contract": "Signed Transfer", "responsible_actor": "Finance Lead", "working_time_mins": 5.0, "waiting_time_mins": 15.0, "is_critical_boundary": True}
        ]
    )

    console.print("\n[bold green]Pipeline Execution Succeeded![/bold green]")
    for log_line in res["pipeline_log"]:
        console.print(f"  ✓ {log_line}")
    console.print(f"\n[bold]Selected Workflow:[/bold] {res['workflow_name']}")
    console.print(f"[bold]Cycle Reduction:[/bold] -{res['cycle_reduction_pct']}% ({res['weekly_hours_saved']}h/wk recovered)")
    console.print(f"[bold]Base Net Return:[/bold] ${res['roi_base_annual_net']:,.0f}/yr (Payback: {res['base_payback_months']} mo)")
    console.print(f"[bold]Downside Return:[/bold] ${res['roi_downside_annual_net']:,.0f}/yr")
    console.print(f"[bold]Board Memo Ask:[/bold] [italic]{res['board_line_one_ask']}[/italic]")
    console.print(f"[dim]Total Execution Latency: {res['execution_duration_ms']} ms[/dim]")

if __name__ == "__main__":
    cli()
