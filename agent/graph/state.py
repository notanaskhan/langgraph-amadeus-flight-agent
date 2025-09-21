from typing import List, Dict, Optional, TypedDict
from typing_extensions import Annotated
import operator

class Flight(TypedDict):
    id: str
    origin: str
    destination: str
    departure_date: str
    departure_time: str          # New: e.g., "14:25"
    arrival_time: str            # New: e.g., "18:30"
    flight_number: str           # New: e.g., "EK 505"
    price: float
    airline: str
    duration: str
    departure_terminal: Optional[str]  # New: e.g., "Terminal 2"
    arrival_terminal: Optional[str]    # New: e.g., "Terminal 3"

class ParsedQuery(TypedDict):
    origin: str
    destination: str
    departure_date: Optional[str]
    return_date: Optional[str]
    max_price: Optional[float]
    layovers: Optional[int]
    preferred_airline: Optional[str]

class AgentState(TypedDict):
    query: str
    parsed_query: Optional[ParsedQuery]
    flights: Optional[List[Flight]]
    errors: Annotated[List[str], operator.add]
    session_id: str