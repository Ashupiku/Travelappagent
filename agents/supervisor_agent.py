from .base_agent import BaseAgent, AgentResponse
from .search_agent import SearchAgent
from .weather_agent import WeatherAgent
from .flight_agent import FlightAgent
from .hotel_agent import HotelAgent
from .train_agent import TrainAgent
from .attractions_agent import AttractionsAgent
from .news_agent import NewsAgent
from typing import Dict, Any
import json

class SupervisorAgent(BaseAgent):
    def __init__(self):
        super().__init__("SupervisorAgent")
        self.agents = {
            "search": SearchAgent(),
            "weather": WeatherAgent(),
            "flight": FlightAgent(),
            "hotel": HotelAgent(),
            "train": TrainAgent(),
            "attractions": AttractionsAgent(),
            "news": NewsAgent()
        }
    
    def coordinate_agents(self, request_data: Dict[str, Any]) -> Dict[str, AgentResponse]:
        """Coordinate all agents to gather travel information"""
        results = {}
        
        # Get responses from all agents
        for agent_name, agent in self.agents.items():
            try:
                results[agent_name] = agent.process_request(request_data)
            except Exception as e:
                results[agent_name] = AgentResponse(
                    success=False,
                    data={},
                    message=f"Error in {agent_name}: {str(e)}",
                    agent_name=agent_name
                )
        
        return results
    
    def create_travel_plan(self, request_data: Dict[str, Any], agent_results: Dict[str, AgentResponse]) -> Dict[str, Any]:
        """Create comprehensive travel plan based on all agent responses"""
        
        # Extract key information
        destination = request_data.get('destination', '')
        travel_mode = request_data.get('travel_mode', 'flight')
        budget = request_data.get('budget_category', 'medium')
        
        # Check safety first
        news_result = agent_results.get('news')
        if news_result and news_result.success:
            safety_recommendation = news_result.data.get('recommendation', 'PROCEED')
            if safety_recommendation == 'AVOID':
                return {
                    "status": "CANCELLED",
                    "reason": "Safety concerns - travel not recommended",
                    "safety_info": news_result.data.get('safety_info', {}),
                    "alternative_suggestion": "Consider alternative destinations or postpone travel"
                }
        
        # Create travel plan
        travel_plan = {
            "destination": destination,
            "travel_mode": travel_mode,
            "budget_category": budget,
            "status": "READY_FOR_BOOKING",
            "components": {}
        }
        
        # Add transportation
        if travel_mode == "flight" and agent_results.get('flight', {}).success:
            travel_plan["components"]["transportation"] = {
                "type": "flight",
                "details": agent_results['flight'].data.get('cheapest_flight', {}),
                "alternatives": agent_results['flight'].data.get('available_flights', [])[:3]
            }
        elif travel_mode == "train" and agent_results.get('train', {}).success:
            available_trains = agent_results['train'].data.get('available_trains', [])
            if available_trains:
                travel_plan["components"]["transportation"] = {
                    "type": "train",
                    "details": available_trains[0],
                    "alternatives": available_trains[:3]
                }
            else:
                travel_plan["components"]["transportation"] = {
                    "type": "train",
                    "details": {},
                    "message": "No available trains found, consider flights"
                }
        
        # Add accommodation
        if agent_results.get('hotel', {}).success:
            travel_plan["components"]["accommodation"] = {
                "details": agent_results['hotel'].data.get('best_value', {}),
                "alternatives": agent_results['hotel'].data.get('available_hotels', [])[:3]
            }
        
        # Add attractions
        if agent_results.get('attractions', {}).success:
            travel_plan["components"]["attractions"] = {
                "recommended": agent_results['attractions'].data.get('budget_friendly', [])[:5],
                "top_rated": agent_results['attractions'].data.get('top_rated', {}),
                "itinerary": agent_results['attractions'].data.get('itinerary_suggestion', '')
            }
        
        # Add weather info
        if agent_results.get('weather', {}).success:
            travel_plan["components"]["weather"] = agent_results['weather'].data.get('weather_info', {})
        
        # Calculate estimated total cost
        transport_cost = 0
        hotel_cost = 0
        
        if "transportation" in travel_plan["components"]:
            transport_details = travel_plan["components"]["transportation"]["details"]
            transport_cost = transport_details.get('price', 0)
        
        if "accommodation" in travel_plan["components"]:
            hotel_details = travel_plan["components"]["accommodation"]["details"]
            hotel_cost = hotel_details.get('price_per_night', 0) * 3  # Assume 3 nights
        
        travel_plan["estimated_cost"] = {
            "transportation": transport_cost,
            "accommodation": hotel_cost,
            "total": transport_cost + hotel_cost,
            "currency": "INR"
        }
        
        return travel_plan
    
    def process_request(self, request_data: Dict[str, Any]) -> AgentResponse:
        """Main coordination method"""
        
        # Coordinate all agents
        agent_results = self.coordinate_agents(request_data)
        
        # Create comprehensive travel plan
        travel_plan = self.create_travel_plan(request_data, agent_results)
        
        # Generate summary using AI
        prompt = f"""
        As a travel supervisor, create a comprehensive summary for this travel plan:
        Destination: {request_data.get('destination', '')}
        Budget: {request_data.get('budget_category', '')}
        Travel Mode: {request_data.get('travel_mode', '')}
        
        Plan Status: {travel_plan.get('status', '')}
        Estimated Cost: ₹{travel_plan.get('estimated_cost', {}).get('total', 0)}
        
        Provide a brief, engaging summary of the travel plan.
        """
        
        ai_summary = self.query_ollama(prompt)
        
        return self.format_response(
            success=True,
            data={
                "travel_plan": travel_plan,
                "agent_results": {k: v.data for k, v in agent_results.items() if v.success},
                "summary": ai_summary,
                "booking_ready": travel_plan.get('status') == 'READY_FOR_BOOKING'
            },
            message="Travel plan created successfully"
        )
