from pydantic import BaseModel, Field
from typing import List, Dict, Any

# Mock Database for Simulating Long-Term Memory
KNOWLEDGE_BASE = {
    "recurring_tasks": [
        {"name": "Clean Bathrooms", "frequency": "Weekly", "duration_hrs": 1.5, "cost": 0},
        {"name": "Pay Rent/Mortgage", "frequency": "Monthly", "day": 1, "cost": 1500},
        {"name": "Grocery Shopping", "frequency": "Weekly", "day": "Saturday", "cost": 100},
    ],
    "budget_patterns": {
        "Services": 300,
        "Utilities": 150,
        "Groceries": 450,
    },
    "preferred_vendors": [
        {"name": "Local Cleaning Co.", "service": "Cleaning", "rating": 4.5, "max_cost": 150},
        {"name": "FastFix Handyman", "service": "Repair", "rating": 4.8, "max_cost": 300},
    ]
}

class ToolResponse(BaseModel):
    success: bool
    data: Any
    reason: str = ""

# --- Domain Tools ---

def calendar_manager_tool(action: str, task: Dict[str, Any] = None) -> ToolResponse:
    """Simulates checking for conflicts or adding a task to a calendar."""
    if action == "check_conflict":
        # Mock conflict check: always returns no conflict for simplicity
        return ToolResponse(success=True, data={"conflict": False})
    elif action == "add_task" and task:
        return ToolResponse(success=True, data=f"Task '{task.get('name', 'Unnamed')}' added to calendar.")
    return ToolResponse(success=False, reason="Invalid calendar action.")

def provider_quote_search_tool(service_type: str, max_cost: float = None) -> ToolResponse:
    """Simulates searching for and returning service provider quotes."""
    mock_quotes = {
        "Cleaning": [
            {"provider": "A-Star Cleaners", "price": 120.00, "rating": 4.2},
            {"provider": "Budget Scrubbers", "price": 95.00, "rating": 3.9},
            {"provider": "Local Cleaning Co.", "price": 160.00, "rating": 4.5}, # Preferred Vendor
        ],
        "Repair": [
            {"provider": "QuickFix Plumbers", "price": 280.00, "rating": 4.1},
            {"provider": "FastFix Handyman", "price": 320.00, "rating": 4.8}, # Preferred Vendor
        ]
    }
    quotes = mock_quotes.get(service_type, [])
    if max_cost is not None:
        quotes = [q for q in quotes if q['price'] <= max_cost]
    return ToolResponse(success=bool(quotes), data=quotes, reason="No quotes found." if not quotes else "")

def budget_tracker_tool(category: str, cost: float) -> ToolResponse:
    """Checks a proposed cost against the user's defined budget."""
    budget = KNOWLEDGE_BASE['budget_patterns'].get(category, 0)
    if budget == 0:
        return ToolResponse(success=False, reason=f"Budget for '{category}' is undefined.")
    
    is_within = cost <= budget
    return ToolResponse(
        success=is_within, 
        data={"budget_limit": budget, "cost": cost},
        reason=f"Cost ${cost} exceeds budget limit ${budget}." if not is_within else "Cost is within budget."
    )

# --- General Tools ---

def calculator_tool(expression: str) -> ToolResponse:
    """Safely evaluates a simple mathematical expression."""
    try:
        # Use eval for demonstration, but restrict execution in production
        result = eval(expression, {'__builtins__': None})
        return ToolResponse(success=True, data=result)
    except Exception as e:
        return ToolResponse(success=False, reason=f"Error evaluating expression: {e}")

TOOL_FNS = {
    "calendar_manager_tool": calendar_manager_tool,
    "provider_quote_search_tool": provider_quote_search_tool,
    "budget_tracker_tool": budget_tracker_tool,
    "calculator_tool": calculator_tool
}
