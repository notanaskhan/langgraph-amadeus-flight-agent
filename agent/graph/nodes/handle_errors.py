# /agent/graph/nodes/handle_errors.py
from agent.graph.state import AgentState

async def handle_errors(state: AgentState) -> AgentState:
    if not state["errors"] or len(state["errors"]) == 0:
        return {"errors": []}

    error_message = "; ".join(state["errors"])
    user_message = f"Error: {error_message}. Please refine your query (e.g., check dates or airports)."

    return {"errors": [user_message]}