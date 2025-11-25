from pydantic import BaseModel, Field
from typing import Dict, Any
from rich.console import Console

console = Console()

class A2AMessage(BaseModel):
    """Standard message format for Agent-to-Agent communication."""
    task_id: str = Field(description="Unique identifier for the current task session.")
    sender: str
    receiver: str
    content_type: str = Field(description="Type of data in the payload (e.g., Initial_Plan, Critique).")
    payload: Dict[str, Any]

def send_message(message: A2AMessage) -> Dict[str, Any]:
    """Simulates sending a message between agents."""
    console.print(
        f"[green]  <<< A2A: {message.sender} -> {message.receiver} ({message.content_type})[/green]", 
        style="dim"
    )
    # In a real system, this would queue the message for the receiving agent
    return message.payload
