from .base_agent import BaseAgent, AgentResponse
from typing import Dict, Any
import random

class WeatherAgent(BaseAgent):
    def __init__(self):
        super().__init__("WeatherAgent")
    
    def process_request(self, request_data: Dict[str, Any]) -> AgentResponse:
        destination = request_data.get('destination', '')
        travel_dates = request_data.get('travel_dates', {})
        
        # Mock weather data
        weather_conditions = ["Sunny", "Partly Cloudy", "Rainy", "Cloudy", "Clear"]
        temp_range = random.randint(20, 35)
        
        weather_data = {
            "destination": destination,
            "temperature_range": f"{temp_range-5}°C - {temp_range}°C",
            "condition": random.choice(weather_conditions),
            "humidity": f"{random.randint(40, 80)}%",
            "rainfall_chance": f"{random.randint(10, 60)}%",
            "best_time_to_visit": "Morning and Evening",
            "clothing_suggestion": "Light cotton clothes recommended"
        }
        
        prompt = f"""
        As a weather expert, analyze this weather data for {destination}:
        Temperature: {weather_data['temperature_range']}
        Condition: {weather_data['condition']}
        Humidity: {weather_data['humidity']}
        Rainfall: {weather_data['rainfall_chance']}
        
        Provide travel advice based on weather conditions.
        """
        
        weather_advice = self.query_ollama(prompt)
        
        return self.format_response(
            success=True,
            data={
                "weather_info": weather_data,
                "travel_advice": weather_advice,
                "weather_score": random.randint(6, 10)
            },
            message=f"Weather forecast retrieved for {destination}"
        )
