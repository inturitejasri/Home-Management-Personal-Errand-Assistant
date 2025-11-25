import json
from project.core.context_engineering import build_evaluator_context
from project.core.observability import Observability
from project.tools.tools import TOOL_FNS
from project.memory.session_memory import SessionMemory
from typing import Any, Dict, List

class Evaluator:
    def __init__(self, session_memory: SessionMemory, obs: Observability):
        self.name = "Evaluator"
        self.memory = session_memory
        self.obs = obs

    def execute(self, task_id: str, worker_draft: Dict[str, Any]) -> Dict[str, Any]:
        
        state = self.memory.get_state(task_id)
        
        # 1. Pre-Check (using tools for validation)
        critique = {"status": "Approved", "reason": "Draft is compliant with policies."}
        final_output = worker_draft
        
        if "recommendation" in worker_draft and worker_draft.get("cost"):
            # Check Budget
            budget_tool = TOOL_FNS["budget_tracker_tool"]
            budget_res = budget_tool(worker_draft.get("category"), worker_draft.get("cost"))
            
            self.obs.log_agent_activity(self.name, "TOOL_CALL", {"tool_name": "budget_tracker_tool", "result": budget_res.dict()})
            
            if not budget_res.success:
                critique = {
                    "status": "Revision_Needed",
                    "reason": f"Cost of ${worker_draft['cost']} exceeds the budget limit of ${budget_res.data['budget_limit']}. Worker must find a cheaper option or request user override."
                }
                self.obs.log_revision()
                
            # Check Preferred Vendor (simplified logic)
            elif "Local Cleaning Co." not in worker_draft['recommendation'] and worker_draft['cost'] < 150:
                 critique = {
                    "status": "Revision_Needed",
                    "reason": "The recommended vendor is not a preferred vendor. Check if the Local Cleaning Co. quote is competitive and re-draft the recommendation."
                }
                 self.obs.log_revision()

        # 2. Build Context (Optional for complex critique)
        context = build_evaluator_context(worker_draft, state.dict())
        self.obs.log_agent_activity(self.name, "LLM_INPUT", {"context": context})


        # 3. Determine Final Output
        if critique["status"] == "Revision_Needed":
            self.memory.update_state(task_id, {"evaluator_critique": critique})
            self.obs.log_agent_activity(self.name, "OUTPUT", {"Critique": critique})
            # In a full system, this would trigger the Worker to re-run
            return {"action": "REVISE", "critique": critique}
        
        # Approved
        self.memory.update_state(task_id, {"final_output": final_output, "is_complete": True})
        self.obs.log_agent_activity(self.name, "OUTPUT", {"Final_Actionable_Output": final_output})
        
        return {"action": "COMPLETE", "response": final_output}
