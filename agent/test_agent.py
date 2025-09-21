# /agent/test_agent.py
from agent.graph.flight_agent import agent
from agent.graph.state import AgentState
import asyncio

async def main():
    initial_state: AgentState = {
        "query": "Flights from NYC to Paris next week",
        "parsed_query": None,
        "flights": None,
        "errors": [],
        "session_id": "test-session-1",
    }
    result = await agent.ainvoke(initial_state)
    print(result)

if __name__ == "__main__":
    asyncio.run(main())