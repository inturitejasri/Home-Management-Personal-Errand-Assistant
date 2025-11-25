import json
from project.core.context_engineering import build_planner_context
from project.core.observability import Observability
from project.tools.tools import TOOL_FNS, KNOWLEDGE_BASE
from project.memory.session_memory import SessionMemory
from typing import Any, Dict, List

class Planner:
    def __init__(self, session_memory: SessionMemory, obs: Observability):
        self.name = "Planner"
        self.memory = session_memory
        self.obs = obs

    def execute(self, task_id: str, raw_goal: str) -> Dict[str, Any]:
        
        # 1. Build Context
        state = self.memory.get_state(task_id)
        context = build_planner_context(raw_goal, state.dict())

        # 2. Simulate LLM Call (Task Decomposition)
        self.obs.log_agent_activity(self.name, "LLM_INPUT", {"context": context})

        # --- SIMULATION START ---
        if "cleaner" in raw_goal.lower():
            # Goal: Find a service
            initial_plan = {
                "plan_type": "Service_Procurement",
                "tasks": [
                    {"name": "Check Calendar Conflict", "action_type": "Check_Conflict"},
                    {"name": "Search Cleaning Quotes", "action_type": "Quote_Search", "service_type": "Cleaning", "category": "Services"},
                    {"name": "Schedule Cleaning Follow-up", "action_type": "Schedule", "due_date": "Next Monday"}
                ]
            }
        elif "pay rent" in raw_goal.lower():
            # Goal: Recurring task
            initial_plan = {
                "plan_type": "Recurring_Payment",
                "tasks": [
                    {"name": "Check Budget", "action_type": "Check_Budget", "category": "Rent", "cost": 1500},
                    {"name": "Draft Payment Reminder", "action_type": "Draft_Reminder", "due_date": "End of Month"}
                ]
            }
        else:
            initial_plan = {
                "plan_type": "Simple_Task",
                "tasks": [
                    {"name": "Create Checklist", "action_type": "Create_Checklist"},
                    {"name": "Check Calendar Conflict", "action_type": "Check_Conflict"}
                ]
            }
        # --- SIMULATION END ---

        # 3. Update Memory and Log
        self.memory.update_state(task_id, {"planner_output": initial_plan})
        self.obs.log_agent_activity(self.name, "OUTPUT", {"Initial_Plan": initial_plan})
        
        # 4. Return as A2A Payload
        return initial_plan
