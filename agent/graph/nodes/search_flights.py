from agent.graph.state import AgentState
from agent.integrations.amadeus import amadeus_flight_search
import json

async def search_flights(state: AgentState) -> AgentState:
    if not state["parsed_query"]:
        return {"errors": ["No parsed query available"], "flights": None}

    try:
        input_json = json.dumps(state["parsed_query"])
        # Fixed: Use .invoke() for sync tool, not .ainvoke()
        response = amadeus_flight_search.invoke(input_json)
        flights = json.loads(response)

        if isinstance(flights, dict) and "error" in flights:
            return {"errors": [flights["error"]], "flights": None}

        return {"flights": flights, "errors": []}
    except Exception as e:
        return {"errors": [f"Search failed: {str(e)}"], "flights": None}