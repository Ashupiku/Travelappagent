from .base_agent import BaseAgent, AgentResponse
from typing import Dict, Any
import random

class TrainAgent(BaseAgent):
    def __init__(self):
        super().__init__("TrainAgent")
        self.train_types = ["Rajdhani", "Shatabdi", "Duronto", "Express", "Superfast"]
    
    def process_request(self, request_data: Dict[str, Any]) -> AgentResponse:
        destination = request_data.get('destination', '')
        travel_dates = request_data.get('travel_dates', {})
        budget = request_data.get('budget_category', 'medium')
        
        # Mock train data
        trains = []
        
        for i, train_type in enumerate(self.train_types):
            train_number = random.randint(12000, 19999)
            
            # Different classes based on budget
            if budget == "low":
                classes = ["SL", "3A"]
                prices = [400, 800]
            elif budget == "high":
                classes = ["1A", "2A"]
                prices = [2500, 1800]
            else:
                classes = ["3A", "2A"]
                prices = [800, 1200]
            
            for j, train_class in enumerate(classes):
                trains.append({
                    "train_number": train_number,
                    "train_name": f"{train_type} Express",
                    "departure_time": f"{random.randint(6, 22):02d}:{random.randint(0, 59):02d}",
                    "arrival_time": f"{random.randint(8, 23):02d}:{random.randint(0, 59):02d}",
                    "duration": f"{random.randint(8, 24)}h {random.randint(10, 50)}m",
                    "class": train_class,
                    "price": prices[j],
                    "availability": random.choice(["Available", "RAC", "Waiting List"]),
                    "days_running": "Daily" if train_type in ["Rajdhani", "Shatabdi"] else "Except Sunday"
                })
        
        prompt = f"""
        As an IRCTC booking expert, analyze these train options to {destination}:
        {trains[:5]}  # Show top 5 options
        
        Budget: {budget}
        Travel dates: {travel_dates}
        Recommend the best train considering availability, timing, and comfort.
        """
        
        train_recommendation = self.query_ollama(prompt)
        
        available_trains = [t for t in trains if t['availability'] == "Available"]
        
        return self.format_response(
            success=True,
            data={
                "all_trains": trains,
                "available_trains": available_trains,
                "recommendation": train_recommendation,
                "cheapest_option": min(trains, key=lambda x: x['price']),
                "fastest_option": min(trains, key=lambda x: int(x['duration'].split('h')[0]))
            },
            message=f"Found {len(available_trains)} available trains to {destination}"
        )
