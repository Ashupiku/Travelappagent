from .base_agent import BaseAgent, AgentResponse
from typing import Dict, Any
import random

class SearchAgent(BaseAgent):
    def __init__(self):
        super().__init__("SearchAgent")
        self.platforms = ["MakeMyTrip", "EaseMyTrip", "Goibibo", "Ixigo"]
    
    def process_request(self, request_data: Dict[str, Any]) -> AgentResponse:
        destination = request_data.get('destination', '')
        travel_dates = request_data.get('travel_dates', {})
        budget = request_data.get('budget_category', 'medium')
        
        # Mock search results
        search_results = []
        for platform in self.platforms:
            price_multiplier = {"low": 0.8, "medium": 1.0, "high": 1.3}.get(budget, 1.0)
            base_price = random.randint(15000, 35000)
            
            search_results.append({
                "platform": platform,
                "destination": destination,
                "estimated_cost": int(base_price * price_multiplier),
                "availability": "Available",
                "rating": round(random.uniform(3.5, 4.8), 1),
                "deals": f"{random.randint(10, 30)}% off on bookings"
            })
        
        prompt = f"""
        As a travel search agent, analyze these search results for {destination}:
        {search_results}
        
        Provide a brief summary of the best options based on {budget} budget category.
        """
        
        ai_summary = self.query_ollama(prompt)
        
        return self.format_response(
            success=True,
            data={
                "platform_results": search_results,
                "ai_summary": ai_summary,
                "best_platform": min(search_results, key=lambda x: x['estimated_cost'])['platform']
            },
            message=f"Found travel options across {len(self.platforms)} platforms"
        )
