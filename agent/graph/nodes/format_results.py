from agent.graph.state import AgentState
import re

async def format_results(state: AgentState) -> AgentState:
    if not state["flights"] or len(state["flights"]) == 0:
        return {"errors": ["No flights to format"], "flights": None}

    try:
        # Get user preferences from parsed query
        parsed_query = state.get("parsed_query", {})
        max_price = parsed_query.get("max_price")
        layovers = parsed_query.get("layovers")
        preferred_airline = parsed_query.get("preferred_airline")

        # Filter flights based on user criteria
        filtered_flights = []
        for flight in state["flights"]:
            # Price filtering
            if max_price and flight.get("price", 0) > max_price:
                continue
            
            # Airline filtering
            if preferred_airline and flight.get("airline") != preferred_airline:
                continue
                
            # Layover filtering (rough estimation based on duration)
            if layovers is not None and layovers == 0:
                duration_hours = parse_duration_to_hours(flight.get("duration", ""))
                if duration_hours > 12:  # Likely has layovers
                    continue
            
            # Format the flight with detailed timing info
            formatted_flight = {
                **flight,
                "display_price": f"${flight['price']:.2f}",
                "display_duration": format_duration(flight.get('duration', 'N/A')),
                "display_departure": format_departure_info(flight),
                "display_arrival": format_arrival_info(flight),
                "display_summary": create_flight_summary(flight)
            }
            filtered_flights.append(formatted_flight)

        # If filtering removed all flights, return with helpful message
        if not filtered_flights and state["flights"]:
            filter_reasons = []
            if max_price:
                filter_reasons.append(f"under ${max_price}")
            if preferred_airline:
                filter_reasons.append(f"with airline {preferred_airline}")
            if layovers == 0:
                filter_reasons.append("with no layovers")
            
            filter_msg = " and ".join(filter_reasons)
            return {"errors": [f"No flights found {filter_msg}. Try adjusting your criteria."], "flights": None}

        return {"flights": filtered_flights, "errors": []}
    
    except Exception as e:
        return {"errors": [f"Formatting failed: {str(e)}"], "flights": None}

def format_departure_info(flight):
    """Format departure information"""
    departure_time = flight.get("departure_time", "Unknown")
    departure_terminal = flight.get("departure_terminal", "")
    origin = flight.get("origin", "")
    
    departure_info = f"{origin} {departure_time}"
    if departure_terminal:
        departure_info += f" ({departure_terminal})"
    
    return departure_info

def format_arrival_info(flight):
    """Format arrival information"""
    arrival_time = flight.get("arrival_time", "Unknown")
    arrival_terminal = flight.get("arrival_terminal", "")
    destination = flight.get("destination", "")
    
    arrival_info = f"{destination} {arrival_time}"
    if arrival_terminal:
        arrival_info += f" ({arrival_terminal})"
    
    return arrival_info

def create_flight_summary(flight):
    """Create a one-line flight summary"""
    flight_number = flight.get("flight_number", "Unknown")
    departure_time = flight.get("departure_time", "Unknown")
    arrival_time = flight.get("arrival_time", "Unknown")
    duration = format_duration(flight.get("duration", ""))
    price = f"${flight.get('price', 0):.2f}"
    
    return f"{flight_number}: {departure_time} → {arrival_time} ({duration}) - {price}"

def parse_duration_to_hours(duration):
    """Convert duration to hours for layover estimation"""
    if not duration:
        return 0
    
    try:
        # Handle ISO 8601 duration format (PT8H5M)
        if isinstance(duration, str) and duration.startswith('PT'):
            hours_match = re.search(r'(\d+)H', duration)
            minutes_match = re.search(r'(\d+)M', duration)
            
            hours = int(hours_match.group(1)) if hours_match else 0
            minutes = int(minutes_match.group(1)) if minutes_match else 0
            
            return hours + (minutes / 60)
        
        # Handle already formatted duration (4h 5m)
        if 'h' in str(duration):
            hours_match = re.search(r'(\d+)h', str(duration))
            minutes_match = re.search(r'(\d+)m', str(duration))
            
            hours = int(hours_match.group(1)) if hours_match else 0
            minutes = int(minutes_match.group(1)) if minutes_match else 0
            
            return hours + (minutes / 60)
        
        # Try to parse as number
        return float(duration)
    except:
        return 0

def format_duration(duration):
    """Format duration string for display"""
    if not duration or duration == 'N/A':
        return 'N/A'
    
    # Handle ISO 8601 duration format (PT8H5M)
    if isinstance(duration, str) and duration.startswith('PT'):
        hours_match = re.search(r'(\d+)H', duration)
        minutes_match = re.search(r'(\d+)M', duration)
        
        hours = int(hours_match.group(1)) if hours_match else 0
        minutes = int(minutes_match.group(1)) if minutes_match else 0
        
        if hours and minutes:
            return f"{hours}h {minutes}m"
        elif hours:
            return f"{hours}h"
        elif minutes:
            return f"{minutes}m"
    
    # If it's already formatted (e.g., "6h"), return as is
    if isinstance(duration, str) and ('h' in duration.lower()):
        return duration
    
    # If it's a number, assume hours
    try:
        hours = float(duration)
        return f"{hours:.1f}h"
    except (ValueError, TypeError):
        return str(duration)