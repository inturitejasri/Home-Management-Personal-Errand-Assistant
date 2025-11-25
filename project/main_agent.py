import uuid
import time
from project.core.observability import Observability
from project.memory.session_memory import SessionMemory
from project.agents.planner import Planner
from project.agents.worker import Worker
from project.agents.evaluator import Evaluator
from project.core.a2a_protocol import A2AMessage, send_message
from rich.console import Console

console = Console()

class MainAgent:
    """The orchestrator agent managing the multi-agent workflow."""
    def __init__(self):
        self.obs = Observability()
        self.memory = SessionMemory()
        self.planner = Planner(self.memory, self.obs)
        self.worker = Worker(self.memory, self.obs)
        self.evaluator = Evaluator(self.memory, self.obs)

    def handle_message(self, user_input: str):
        task_id = str(uuid.uuid4())[:8]
        start_time = time.time()
        
        console.rule(f"[bold blue]START: New Task {task_id}[/bold blue]")
        self.memory.start_new_session(task_id, user_input)
        
        # 1. Planner Execution
        console.print("\n[bold]1. PLANNER STAGE[/bold]")
        planner_result = self.planner.execute(task_id, user_input)
        
        message_to_worker = A2AMessage(
            task_id=task_id, sender="Planner", receiver="Worker", 
            content_type="Initial_Plan", payload=planner_result
        )
        initial_plan = send_message(message_to_worker)
        
        # 2. Worker Execution (with potential revision loop)
        revision_count = 0
        while True:
            console.print(f"\n[bold]2. WORKER STAGE (Revision: {revision_count})[/bold]")
            worker_draft = self.worker.execute(task_id, initial_plan)
            
            message_to_evaluator = A2AMessage(
                task_id=task_id, sender="Worker", receiver="Evaluator", 
                content_type="Task_Details_Draft", payload=worker_draft
            )
            draft_for_evaluation = send_message(message_to_evaluator)
            
            # 3. Evaluator Execution
            console.print("\n[bold]3. EVALUATOR STAGE[/bold]")
            evaluation_result = self.evaluator.execute(task_id, draft_for_evaluation)
            
            if evaluation_result["action"] == "COMPLETE":
                final_response = evaluation_result["response"]
                break
            elif evaluation_result["action"] == "REVISE" and revision_count < 2:
                # Trigger revision loop (simplified: passing critique back to worker's input)
                critique = evaluation_result["critique"]
                initial_plan["critique"] = critique # Simple way to feed critique back
                revision_count += 1
            else:
                final_response = {"status": "FAILED", "reason": "Max revision attempts reached.", "last_draft": worker_draft}
                break

        end_time = time.time()
        latency = (end_time - start_time) * 1000
        self.obs.log_latency(latency)
        
        console.rule(f"[bold blue]END: Task {task_id}[/bold blue]")
        self.obs.print_summary()
        
        return {"task_id": task_id, "response": final_response}

def run_agent(user_input: str):
    """External facing function to run the agent."""
    agent = MainAgent()
    result = agent.handle_message(user_input)
    return result["response"]
