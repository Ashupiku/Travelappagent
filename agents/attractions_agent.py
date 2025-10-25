from .base_agent import BaseAgent, AgentResponse
from typing import Dict, Any
import random

class AttractionsAgent(BaseAgent):
    def __init__(self):
        super().__init__("AttractionsAgent")
    
    def process_request(self, request_data: Dict[str, Any]) -> AgentResponse:
        destination = request_data.get('destination', '')
        budget = request_data.get('budget_category', 'medium')
        
        # Mock attractions data
        attraction_types = ["Historical", "Natural", "Cultural", "Adventure", "Religious", "Modern"]
        attractions = []
        
        for i in range(6):
            attraction_type = random.choice(attraction_types)
            entry_fee = 0 if attraction_type == "Religious" else random.randint(50, 500)
            
            attractions.append({
                "name": f"{attraction_type} {random.choice(['Palace', 'Temple', 'Park', 'Museum', 'Fort', 'Garden'])}",
                "type": attraction_type,
                "entry_fee": entry_fee,
                "rating": round(random.uniform(3.8, 4.9), 1),
                "duration": f"{random.randint(1, 4)} hours",
                "best_time": random.choice(["Morning", "Evening", "Afternoon", "Anytime"]),
                "description": f"Famous {attraction_type.lower()} attraction in {destination}",
                "distance_from_city": f"{random.randint(1, 25)} km"
            })
        
        # Filter by budget
        if budget == "low":
            recommended_attractions = [a for a in attractions if a['entry_fee'] <= 100]
        elif budget == "high":
            recommended_attractions = attractions  # All attractions
        else:
            recommended_attractions = [a for a in attractions if a['entry_fee'] <= 300]
        
        prompt = f"""
        As a local tourism expert for {destination}, analyze these attractions:
        {recommended_attractions}
        
        Budget: {budget}
        Create a suggested itinerary and highlight must-visit places.
        """
        
        itinerary_suggestion = self.query_ollama(prompt)
        
        return self.format_response(
            success=True,
            data={
                "all_attractions": attractions,
                "budget_friendly": recommended_attractions,
                "itinerary_suggestion": itinerary_suggestion,
                "top_rated": max(attractions, key=lambda x: x['rating']),
                "free_attractions": [a for a in attractions if a['entry_fee'] == 0]
            },
            message=f"Found {len(recommended_attractions)} attractions suitable for {budget} budget"
        )
