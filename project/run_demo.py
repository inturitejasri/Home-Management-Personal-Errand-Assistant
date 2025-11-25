import sys, os
from rich.console import Console

# Adjust path to import project modules
# This is crucial for local script execution
# sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
# Since we are in a Colab notebook, we rely on the notebook's execution context
# where 'project' is an accessible top-level directory.

try:
    from project.main_agent import run_agent
except ImportError:
    # If the path is strictly needed for the environment:
    sys.path.insert(0, os.path.abspath(os.path.join(os.getcwd(), ".")))
    from project.main_agent import run_agent


if __name__ == "__main__":
    console = Console()
    
    console.rule("[bold magenta]DEMO 1: SIMPLE TASK[/bold magenta]")
    result_simple = run_agent("I have a big task to prepare for the final exam.")
    console.print("\n[bold green]FINAL RESULT (Simple):[/bold green]", result_simple)
    
    console.rule("[bold magenta]DEMO 2: SERVICE PROCUREMENT (Requires Tools & Evaluation)[/bold magenta]")
    result_service = run_agent("I need to hire a cleaner for my apartment soon. Try to keep the cost down.")
    console.print("\n[bold green]FINAL RESULT (Service):[/bold green]", result_service)

    console.rule("[bold magenta]DEMO 3: RECURRING PAYMENT[/bold magenta]")
    result_payment = run_agent("Remind me to pay rent this month.")
    console.print("\n[bold green]FINAL RESULT (Payment):[/bold green]", result_payment)
