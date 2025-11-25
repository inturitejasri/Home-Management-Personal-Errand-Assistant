from typing import Dict, Any, List
from project.tools.tools import KNOWLEDGE_BASE

def get_system_persona(agent_name: str) -> str:
    """Returns the base persona and rules for an agent."""
    if agent_name == "Planner":
        return "You are an efficient Home Management Planner Agent. Your goal is to decompose a high-level user request into concrete, time-bound tasks. Always output the result as a JSON object, ensuring there are no calendar conflicts."
    elif agent_name == "Worker":
        return "You are a diligent Home Management Worker Agent. Your goal is to execute the Initial_Plan by gathering necessary data (quotes, checklists) using the provided tools. Draft the final proposed action based on the data you fetch."
    elif agent_name == "Evaluator":
        return "You are the critical Home Management Evaluator Agent. Your goal is to validate the Worker's draft against safety rules, budget constraints, and preferred vendor lists. Provide a clear critique or mark the task as approved."
    return "You are a helpful AI assistant."

def build_planner_context(raw_goal: str, memory_state: Dict[str, Any]) -> str:
    """Builds the prompt context for the Planner Agent."""
    recurring_tasks = KNOWLEDGE_BASE.get('recurring_tasks', [])
    context = (
        f"{get_system_persona('Planner')}\n\n"
        f"USER GOAL: '{raw_goal}'\n\n"
        f"AVAILABLE RECURRING TASKS: {recurring_tasks}\n\n"
        "TASK: Generate an Initial_Plan (JSON) with a list of tasks. Each task must have a 'name', 'action_type' (e.g., 'Schedule', 'Quote_Search', 'Pay_Bill'), and 'due_date'. If a service search is needed, include 'service_type' and 'category' for budget check."
    )
    return context

def build_worker_context(initial_plan: Dict[str, Any], memory_state: Dict[str, Any], tool_results: List[Dict[str, Any]]) -> str:
    """Builds the prompt context for the Worker Agent."""
    context = (
        f"{get_system_persona('Worker')}\n\n"
        f"INITIAL PLAN: {initial_plan}\n\n"
        f"TOOL RESULTS: {tool_results}\n\n"
        "TASK: Execute the plan using the tool results. Draft a Task_Details_Draft (JSON) that contains the final recommendation or a detailed checklist. For quote searches, include all quotes and the cheapest option."
    )
    return context

def build_evaluator_context(worker_draft: Dict[str, Any], memory_state: Dict[str, Any]) -> str:
    """Builds the prompt context for the Evaluator Agent."""
    policies = {
        "budget_limit": KNOWLEDGE_BASE['budget_patterns'],
        "preferred_vendors": [v['name'] for v in KNOWLEDGE_BASE['preferred_vendors']]
    }
    context = (
        f"{get_system_persona('Evaluator')}\n\n"
        f"WORKER DRAFT: {worker_draft}\n\n"
        f"INTERNAL POLICIES: {policies}\n\n"
        "TASK: Review the draft. Check for budget violations (using budget_tracker_tool) and recommend the best option (preferring preferred vendors if costs are similar). If issues are found, output a Critique (JSON). Otherwise, output Final_Actionable_Output (JSON)."
    )
    return context
