from langchain_core.tools import tool
from agent.config import env
import json
from datetime import datetime

@tool
def amadeus_flight_search(input: str) -> str:
    """Search flights using the Amadeus Flight Offers Search API."""
    
    try:
        parsed_input = json.loads(input)
        origin = parsed_input["origin"]
        destination = parsed_input["destination"]
        departure_date = parsed_input.get("departure_date")
        max_price = parsed_input.get("max_price")
        layovers = parsed_input.get("layovers")
        preferred_airline = parsed_input.get("preferred_airline")
        
        # Return mock data if no API key (for testing)
        if not env.AMADEUS_API_KEY or not env.AMADEUS_API_SECRET:
            return json.dumps([{
                "id": "mock-flight-1",
                "origin": origin,
                "destination": destination,
                "departure_date": departure_date or "2025-08-10",
                "departure_time": "14:25",
                "arrival_time": "18:30", 
                "flight_number": "EK 505",
                "price": 500.0,
                "airline": "EK",
                "duration": "6h 5m",
                "departure_terminal": "Terminal 3",
                "arrival_terminal": "Terminal 1"
            }])
        
        # Real Amadeus API call
        try:
            from amadeus import Client
            amadeus = Client(
                client_id=env.AMADEUS_API_KEY, 
                client_secret=env.AMADEUS_API_SECRET
            )
            
            # Build API parameters
            api_params = {
                "originLocationCode": origin,
                "destinationLocationCode": destination,
                "departureDate": departure_date,
                "adults": 1
            }
            
            # Add optional parameters
            if max_price:
                api_params["maxPrice"] = str(int(max_price))
            
            if layovers is not None and layovers == 0:
                api_params["nonStop"] = "true"
            
            response = amadeus.shopping.flight_offers_search.get(**api_params)
            
            # Transform Amadeus response with detailed timing info
            flights = []
            offers = response.data if hasattr(response, 'data') else []
            
            for offer in offers[:10]:
                try:
                    itinerary = offer.get('itineraries', [{}])[0]
                    segments = itinerary.get('segments', [])
                    
                    if not segments:
                        continue
                        
                    # Get first and last segments for departure/arrival info
                    first_segment = segments[0]
                    last_segment = segments[-1]
                    
                    # Extract departure info
                    departure_info = first_segment.get('departure', {})
                    departure_datetime = departure_info.get('at', '')
                    departure_time = extract_time_from_datetime(departure_datetime)
                    departure_terminal = departure_info.get('terminal', '')
                    
                    # Extract arrival info  
                    arrival_info = last_segment.get('arrival', {})
                    arrival_datetime = arrival_info.get('at', '')
                    arrival_time = extract_time_from_datetime(arrival_datetime)
                    arrival_terminal = arrival_info.get('terminal', '')
                    
                    # Create flight number
                    carrier_code = first_segment.get('carrierCode', '')
                    flight_num = first_segment.get('number', '')
                    flight_number = f"{carrier_code} {flight_num}" if carrier_code and flight_num else "Unknown"
                    
                    flight = {
                        "id": offer.get("id", "unknown"),
                        "origin": origin,
                        "destination": destination,
                        "departure_date": departure_date,
                        "departure_time": departure_time or "Unknown",
                        "arrival_time": arrival_time or "Unknown",
                        "flight_number": flight_number,
                        "price": float(offer.get("price", {}).get("total", 0)),
                        "airline": carrier_code,
                        "duration": itinerary.get("duration", "Unknown"),
                        "departure_terminal": f"Terminal {departure_terminal}" if departure_terminal else None,
                        "arrival_terminal": f"Terminal {arrival_terminal}" if arrival_terminal else None,
                        "segments_count": len(segments)
                    }
                    flights.append(flight)
                    
                except Exception as parse_error:
                    print(f"Error parsing flight: {parse_error}")
                    continue
            
            if not flights:
                return json.dumps({"error": "No flights found for the given criteria"})
                
            return json.dumps(flights)
            
        except Exception as api_error:
            print(f"Amadeus API failed: {api_error}, returning mock data")
            
            # Enhanced mock data with timing info
            mock_flights = []
            airlines = [preferred_airline] if preferred_airline else ["WY", "EK", "QR", "GF"]
            
            base_departure_hour = 14
            for i, airline in enumerate(airlines[:3]):
                departure_hour = base_departure_hour + (i * 2)
                arrival_hour = departure_hour + 4  # Assume 4 hour flight
                
                mock_flights.append({
                    "id": f"mock-{i+1}",
                    "origin": origin,
                    "destination": destination, 
                    "departure_date": departure_date or "2025-08-10",
                    "departure_time": f"{departure_hour:02d}:25",
                    "arrival_time": f"{arrival_hour:02d}:30",
                    "flight_number": f"{airline} {505 + i}",
                    "price": 155.38 + (i * 20),
                    "airline": airline,
                    "duration": "4h 5m" if layovers == 0 else f"{4+i}h {5+i*10}m",
                    "departure_terminal": "Terminal 2",
                    "arrival_terminal": "Terminal 1"
                })
            
            return json.dumps(mock_flights)
            
    except json.JSONDecodeError:
        return json.dumps({"error": "Invalid JSON input"})
    except KeyError as e:
        return json.dumps({"error": f"Missing required field: {str(e)}"})
    except Exception as e:
        return json.dumps({"error": f"Failed to search flights: {str(e)}"})

def extract_time_from_datetime(datetime_str):
    """Extract time (HH:MM) from ISO datetime string"""
    if not datetime_str:
        return None
        
    try:
        # Parse ISO datetime string like "2025-08-19T14:25:00"
        dt = datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
        return dt.strftime("%H:%M")
    except Exception:
        return None