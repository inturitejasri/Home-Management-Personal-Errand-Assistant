from typing import Dict, Any
from rich.console import Console

console = Console()

class Observability:
    """Utility class for logging and metrics (simplified)."""
    
    def __init__(self):
        self.log_history = []
        self.metrics = {"latency_ms": [], "revision_count": 0}

    def log_agent_activity(self, agent_name: str, activity_type: str, details: Dict[str, Any]):
        """Logs key activities of the agents."""
        log_entry = {
            "time": self._get_timestamp(),
            "agent": agent_name,
            "type": activity_type,
            "details": details
        }
        self.log_history.append(log_entry)
        
        # Enhanced Console Output for readability
        color = {"PLANNER": "blue", "WORKER": "magenta", "EVALUATOR": "yellow"}.get(agent_name.upper(), "white")
        if activity_type == "TOOL_CALL":
            console.print(f"  [{color}]-- {agent_name} -> Tool: {details.get('tool_name')}[/{color}]")
        elif activity_type == "OUTPUT":
            console.print(f"  [{color}]-- {agent_name} Output: {list(details.keys())[0]}[/{color}]", style="bold")
        elif activity_type == "REVISION":
            console.print(f"[bold red]  !!! EVALUATOR triggered revision loop.[/bold red]")


    def log_latency(self, duration_ms: float):
        self.metrics["latency_ms"].append(duration_ms)

    def log_revision(self):
        self.metrics["revision_count"] += 1

    def _get_timestamp(self):
        import time
        return time.time()

    def print_summary(self):
        """Prints a summary of the session metrics."""
        console.rule("[bold green]OBSERVABILITY SUMMARY[/bold green]")
        if self.metrics["latency_ms"]:
            avg_latency = sum(self.metrics["latency_ms"]) / len(self.metrics["latency_ms"])
            console.print(f"Average Pipeline Latency: [cyan]{avg_latency:.2f} ms[/cyan]")
        console.print(f"Revision Loops Counted: [red]{self.metrics['revision_count']}[/red]")
