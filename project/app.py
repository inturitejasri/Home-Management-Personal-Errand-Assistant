import json
from project.main_agent import run_agent

def main_api_handler(request_data: dict):
    """Simulated API endpoint for the Home Management Assistant."""
    user_input = request_data.get("goal")
    if not user_input:
        return {"error": "No 'goal' provided in request."}, 400
    
    try:
        result = run_agent(user_input)
        return {"status": "success", "result": result}, 200
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

# Example usage (not executed here)
# request = {"goal": "I need to find a cheap and reliable cleaner for next week."}
# response, status = main_api_handler(request)
# print(response)
