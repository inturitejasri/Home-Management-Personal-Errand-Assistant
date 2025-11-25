import json
from project.core.context_engineering import build_worker_context
from project.core.observability import Observability
from project.tools.tools import TOOL_FNS, ToolResponse
from project.memory.session_memory import SessionMemory
from typing import Any, Dict, List

class Worker:
    def __init__(self, session_memory: SessionMemory, obs: Observability):
        self.name = "Worker"
        self.memory = session_memory
        self.obs = obs

    def execute(self, task_id: str, initial_plan: Dict[str, Any]) -> Dict[str, Any]:
        
        state = self.memory.get_state(task_id)
        tool_results = []
        
        # 1. Execute Planned Tools
        for task in initial_plan.get("tasks", []):
            action_type = task.get("action_type")
            tool_name = ""
            tool_args = {}
            
            if action_type == "Check_Conflict":
                tool_name = "calendar_manager_tool"
                tool_args = {"action": "check_conflict", "task": task}
            elif action_type == "Quote_Search":
                tool_name = "provider_quote_search_tool"
                tool_args = {"service_type": task.get("service_type")}
            elif action_type == "Check_Budget":
                tool_name = "budget_tracker_tool"
                tool_args = {"category": task.get("category"), "cost": task.get("cost")}
            
            if tool_name:
                tool_func = TOOL_FNS.get(tool_name)
                
                # Mock tool call execution
                self.obs.log_agent_activity(self.name, "TOOL_CALL", {"tool_name": tool_name, "args": tool_args})
                tool_res: ToolResponse = tool_func(**tool_args)
                
                self.memory.log_tool_call(task_id, tool_name, tool_args, tool_res.dict())
                tool_results.append({"task_name": task['name'], "result": tool_res.dict()})


        # 2. Build Context
        context = build_worker_context(initial_plan, state.dict(), tool_results)

        # 3. Simulate LLM Call (Drafting)
        self.obs.log_agent_activity(self.name, "LLM_INPUT", {"context": context})

        # --- SIMULATION START ---
        draft = {"status": "Drafting Complete"}
        
        if initial_plan.get("plan_type") == "Service_Procurement":
            # Find the best quote from the results
            quotes = [r['result']['data'] for r in tool_results if 'Quote_Search' in r['task_name']][0]
            best_quote = min(quotes, key=lambda x: x['price']) if quotes else None
            
            draft["recommendation"] = "No quotes found."
            if best_quote:
                draft["recommendation"] = f"We recommend {best_quote['provider']} for ${best_quote['price']}. Rating: {best_quote['rating']}."
                draft["quotes"] = quotes
                draft["category"] = initial_plan['tasks'][1]['category']
                draft["cost"] = best_quote['price']
                
        elif initial_plan.get("plan_type") == "Recurring_Payment":
            draft["reminder_draft"] = f"Action Required: Pay Rent/Mortgage. Amount: ${task.get('cost')}. Due: {task.get('due_date')}."
            
        else:
            draft["checklist"] = ["Wake up", "Drink coffee", "Start working on your goal."]
        # --- SIMULATION END ---

        # 4. Update Memory and Log
        self.memory.update_state(task_id, {"worker_draft": draft})
        self.obs.log_agent_activity(self.name, "OUTPUT", {"Task_Details_Draft": draft})

        # 5. Return as A2A Payload
        return draft
