from .base_agent import BaseAgent, AgentResponse
from typing import Dict, Any
import random

class HotelAgent(BaseAgent):
    def __init__(self):
        super().__init__("HotelAgent")
    
    def process_request(self, request_data: Dict[str, Any]) -> AgentResponse:
        destination = request_data.get('destination', '')
        hotel_category = request_data.get('hotel_category', 'standard')
        budget = request_data.get('budget_category', 'medium')
        
        # Mock hotel data based on category
        hotels = []
        
        if hotel_category == "standard":
            hotel_names = ["Budget Inn", "City Lodge", "Comfort Stay", "Value Hotel"]
            price_range = (1500, 3500)
            amenities = ["WiFi", "AC", "Room Service"]
        elif hotel_category == "luxury":
            hotel_names = ["Grand Palace", "Royal Suites", "Premium Resort", "Elite Hotel"]
            price_range = (8000, 15000)
            amenities = ["WiFi", "AC", "Pool", "Spa", "Gym", "Restaurant", "Room Service"]
        else:  # ultra-luxury
            hotel_names = ["Platinum Resort", "Diamond Suites", "Ultra Grand", "Imperial Palace"]
            price_range = (20000, 50000)
            amenities = ["WiFi", "AC", "Pool", "Spa", "Gym", "Multiple Restaurants", "Butler Service", "Private Beach"]
        
        for hotel_name in hotel_names:
            price = random.randint(price_range[0], price_range[1])
            hotels.append({
                "name": hotel_name,
                "category": hotel_category,
                "price_per_night": price,
                "rating": round(random.uniform(3.5 if hotel_category == "standard" else 4.0, 5.0), 1),
                "amenities": amenities,
                "location": f"{random.choice(['City Center', 'Near Airport', 'Beach Side', 'Hill View'])}",
                "availability": "Available",
                "cancellation": "Free cancellation" if hotel_category != "standard" else "Non-refundable"
            })
        
        prompt = f"""
        As a hotel booking expert, analyze these {hotel_category} hotels in {destination}:
        {hotels}
        
        Budget: {budget}
        Recommend the best hotel considering price, amenities, and location.
        """
        
        hotel_recommendation = self.query_ollama(prompt)
        
        return self.format_response(
            success=True,
            data={
                "available_hotels": hotels,
                "recommendation": hotel_recommendation,
                "best_value": min(hotels, key=lambda x: x['price_per_night'] / x['rating']),
                "highest_rated": max(hotels, key=lambda x: x['rating'])
            },
            message=f"Found {len(hotels)} {hotel_category} hotels in {destination}"
        )
