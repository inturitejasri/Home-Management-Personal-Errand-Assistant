from typing import Any, Dict, List
from pydantic import BaseModel, Field
from rich.console import Console

console = Console()

class SessionState(BaseModel):
    conversation_history: List[Dict[str, Any]] = Field(default_factory=list)
    agent_thoughts: List[str] = Field(default_factory=list)
    tool_calls: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Agent outputs
    planner_output: Dict[str, Any] = Field(default_factory=dict)
    worker_draft: Dict[str, Any] = Field(default_factory=dict)
    evaluator_critique: Dict[str, Any] = Field(default_factory=dict)
    final_output: Dict[str, Any] = Field(default_factory=dict)
    
    # Tool trace
    tool_calls: List[Dict[str, Any]] = Field(default_factory=list)

class SessionMemory:
    """Manages the state of the current running task session."""
    def __init__(self):
        self._store: Dict[str, SessionState] = {}

    def start_new_session(self, task_id: str, raw_goal: str):
        import time
        state = SessionState(
            task_id=task_id, 
            raw_goal=raw_goal, 
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S")
        )
        self._store[task_id] = state
        console.print(f"[yellow]  >>> Session {task_id} started for: '{raw_goal}'[/yellow]", style="bold")
        return state

    def update_state(self, task_id: str, updates: Dict[str, Any]):
        if task_id not in self._store:
            raise ValueError(f"Session ID {task_id} not found.")
        
        current_state = self._store[task_id].dict()
        current_state.update(updates)
        self._store[task_id] = SessionState(**current_state)

    def get_state(self, task_id: str) -> SessionState:
        if task_id not in self._store:
            raise ValueError(f"Session ID {task_id} not found.")
        return self._store[task_id]

    def log_tool_call(self, task_id: str, tool_name: str, args: Dict, result: Any):
        state = self.get_state(task_id)
        state.tool_calls.append({
            "tool": tool_name,
            "arguments": args,
            "result": result
        })
        self.update_state(task_id, {"tool_calls": state.tool_calls})
