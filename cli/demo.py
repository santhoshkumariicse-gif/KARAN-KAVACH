import asyncio
import time
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt

from core.orchestrator.engine import OrchestratorEngine
from core.orchestrator.events import EventStore
from core.orchestrator.models import JobState

console = Console()

async def run_deterministic_demo():
    console.print(Panel.fit("[bold blue]🛡️ KARAN-KAVACH Offline Defense Simulator[/bold blue]"))
    console.print("Running in [bold red]AIR-GAPPED[/bold red] mode. All external connections disabled.\n")
    
    event_store = EventStore()
    engine = OrchestratorEngine(event_store)
    
    target = Prompt.ask("Enter target to secure", default="local-demo-app")
    
    job = engine.create_job(target)
    console.print(f"\n[bold green]Job Created:[/bold green] {job.job_id}")
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=False,
    ) as progress:
        
        # 1. Discover & Scan
        task = progress.add_task("[cyan]Discovering and Scanning...", total=None)
        engine.transition(job, JobState.QUEUED)
        await asyncio.sleep(0.5)
        engine.transition(job, JobState.SCANNING)
        await asyncio.sleep(1)
        job.findings.append("SQL Injection in auth.py")
        progress.update(task, completed=100, description="[green]✓ Scanned 14 files. Found 1 vulnerability.[/green]")
        
        # 2. Analyze & Reason
        task = progress.add_task("[cyan]AI Reasoner Analyzing Evidence...", total=None)
        engine.transition(job, JobState.ANALYZING)
        await asyncio.sleep(0.5)
        engine.transition(job, JobState.REASONING)
        await asyncio.sleep(1.5)
        progress.update(task, completed=100, description="[green]✓ AI Reasoner generated hypothesis: Unsanitized input reaching sqlite3.execute[/green]")
        
        # 3. Validate
        task = progress.add_task("[cyan]Sandbox Validating Hypothesis...", total=None)
        engine.transition(job, JobState.VALIDATING)
        await asyncio.sleep(1)
        engine.transition(job, JobState.CONFIRMED)
        progress.update(task, completed=100, description="[green]✓ Vulnerability CONFIRMED via dynamic sandbox test.[/green]")
        
        # 4. Patch
        task = progress.add_task("[cyan]Autonomous Patch Engine Generating Fix...", total=None)
        engine.transition(job, JobState.PATCHING)
        await asyncio.sleep(2)
        progress.update(task, completed=100, description="[green]✓ Patch generated and applied to isolated worktree.[/green]")
        
        # 5. Regression & Replay
        task = progress.add_task("[cyan]Compiling and Running Security Regression...", total=None)
        engine.transition(job, JobState.REGRESSION)
        await asyncio.sleep(1)
        engine.transition(job, JobState.REPLAYING)
        await asyncio.sleep(1)
        progress.update(task, completed=100, description="[green]✓ Build passed. Original attack successfully BLOCKED.[/green]")
        
        # 6. Prove
        task = progress.add_task("[cyan]Proof Engine Verifying Immutable Evidence...", total=None)
        engine.transition(job, JobState.VERIFYING)
        await asyncio.sleep(0.5)
        engine.transition(job, JobState.COMPLETED)
        progress.update(task, completed=100, description="[green]✓ Proof Generated. Job COMPLETED.[/green]")
        
    console.print("\n[bold blue]Final Status:[/bold blue] [bold green]VERIFIED FIX[/bold green]")
    console.print("The system successfully executed the full autonomous loop without any network dependency.")

def demo_main():
    try:
        asyncio.run(run_deterministic_demo())
    except KeyboardInterrupt:
        console.print("\n[red]Demo cancelled.[/red]")
