from langgraph.graph import StateGraph, END
from agent.graph.state import AgentState
from agent.graph.nodes.parse_query import parse_query
from agent.graph.nodes.search_flights import search_flights
from agent.graph.nodes.format_results import format_results
from agent.graph.nodes.handle_errors import handle_errors
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def router(state: AgentState) -> str:
    logger.info(f"Routing state: errors={state['errors']}, parsed_query={state['parsed_query']}, flights={state.get('flights')}")
    
    # Handle errors first
    if state["errors"]:
        return "handle_errors"
    
    # If no parsed query yet, parse it
    if not state["parsed_query"]:
        return "parse_query"
    
    # If we have parsed query but no flights, search
    if state["parsed_query"] and not state.get("flights"):
        return "search_flights"
    
    # If we have flights, format them
    if state.get("flights"):
        return "format_results"
    
    # Fallback
    return "parse_query"

workflow = StateGraph(AgentState)
workflow.add_node("parse_query", parse_query)
workflow.add_node("search_flights", search_flights)
workflow.add_node("format_results", format_results)
workflow.add_node("handle_errors", handle_errors)

# Fixed conditional edges with all possible routes
workflow.add_conditional_edges(
    "parse_query",
    router,
    {
        "search_flights": "search_flights", 
        "handle_errors": "handle_errors",
        "parse_query": "parse_query"
    }
)

workflow.add_conditional_edges(
    "search_flights",
    router,
    {
        "format_results": "format_results", 
        "handle_errors": "handle_errors"
    }
)

workflow.add_edge("format_results", END)
workflow.add_edge("handle_errors", END)

workflow.set_entry_point("parse_query")
agent = workflow.compile()

def display_flights(flights):
    """Display flights in a user-friendly format"""
    if not flights:
        return "No flights found."
    
    print(f"\n✈️  Found {len(flights)} flights:\n")
    print("-" * 80)
    
    for i, flight in enumerate(flights, 1):
        flight_summary = flight.get("display_summary", "")
        departure_info = flight.get("display_departure", "")
        arrival_info = flight.get("display_arrival", "")
        
        print(f"{i}. {flight_summary}")
        print(f"   Departure: {departure_info}")
        print(f"   Arrival:   {arrival_info}")
        print("-" * 80)

async def main():
    print("Flight Booking Agent - Type 'exit' to quit")
    while True:
        query = input("\nEnter your flight query: ")
        if query.lower() == "exit":
            break

        initial_state = {
            "query": query,
            "parsed_query": None,
            "flights": None,
            "errors": [],
            "session_id": "test_session"
        }

        try:
            result = await agent.ainvoke(initial_state)
            if result.get("errors"):
                print(f"\n❌ {result['errors'][-1]}")
            elif result.get("flights"):
                display_flights(result["flights"])
            else:
                print("\n❌ No results found.")
        except Exception as e:
            print(f"\n❌ Agent error: {str(e)}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())