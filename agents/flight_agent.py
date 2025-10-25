from .base_agent import BaseAgent, AgentResponse
from typing import Dict, Any
import random

class FlightAgent(BaseAgent):
    def __init__(self):
        super().__init__("FlightAgent")
        self.airlines = ["IndiGo", "SpiceJet", "Air India", "Vistara", "GoAir"]
    
    def process_request(self, request_data: Dict[str, Any]) -> AgentResponse:
        destination = request_data.get('destination', '')
        travel_dates = request_data.get('travel_dates', {})
        budget = request_data.get('budget_category', 'medium')
        
        # Mock flight data
        flights = []
        price_multiplier = {"low": 0.7, "medium": 1.0, "high": 1.5}.get(budget, 1.0)
        
        for airline in self.airlines:
            base_price = random.randint(3000, 12000)
            flights.append({
                "airline": airline,
                "flight_number": f"{airline[:2].upper()}{random.randint(100, 999)}",
                "departure_time": f"{random.randint(6, 22):02d}:{random.randint(0, 59):02d}",
                "arrival_time": f"{random.randint(8, 23):02d}:{random.randint(0, 59):02d}",
                "duration": f"{random.randint(1, 4)}h {random.randint(10, 50)}m",
                "price": int(base_price * price_multiplier),
                "class": "Economy" if budget == "low" else "Business" if budget == "high" else "Premium Economy",
                "stops": random.choice(["Non-stop", "1 Stop"]),
                "baggage": "15kg" if budget == "low" else "25kg"
            })
        
        prompt = f"""
        As a flight booking expert, analyze these flight options to {destination}:
        {flights[:3]}  # Show top 3 flights
        
        Budget category: {budget}
        Recommend the best flight based on price, timing, and convenience.
        """
        
        flight_recommendation = self.query_ollama(prompt)
        
        return self.format_response(
            success=True,
            data={
                "available_flights": flights,
                "recommendation": flight_recommendation,
                "cheapest_flight": min(flights, key=lambda x: x['price']),
                "fastest_flight": min(flights, key=lambda x: int(x['duration'].split('h')[0]))
            },
            message=f"Found {len(flights)} flight options to {destination}"
        )
