from .base_agent import BaseAgent, AgentResponse
from typing import Dict, Any
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re

class NewsAgent(BaseAgent):
    def __init__(self):
        super().__init__("NewsAgent")
    
    def fetch_news(self, destination: str) -> list:
        """Fetch news from Times of India"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            # Search TOI for destination-related news
            search_url = f"https://timesofindia.indiatimes.com/topic/{destination.replace(' ', '-')}"
            response = requests.get(search_url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                headlines = []
                
                # Extract headlines from various TOI page structures
                for selector in ['.uwU81', '.fHv_i', '.ZxBIG', 'h2 a', '.headline a']:
                    elements = soup.select(selector)
                    for element in elements[:3]:
                        text = element.get_text().strip()
                        if text and len(text) > 10:
                            headlines.append(text)
                    if headlines:
                        break
                
                return headlines[:5] if headlines else []
            
        except Exception as e:
            print(f"TOI scraping error: {e}")
        
        # Fallback: Get general India news if destination-specific fails
        try:
            response = requests.get("https://timesofindia.indiatimes.com/india", headers=headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                headlines = []
                
                for selector in ['.uwU81', '.fHv_i', 'h2 a']:
                    elements = soup.select(selector)
                    for element in elements[:3]:
                        text = element.get_text().strip()
                        if destination.lower() in text.lower() and len(text) > 10:
                            headlines.append(text)
                    if headlines:
                        break
                
                return headlines[:3] if headlines else []
        except:
            pass
        
        return []
    
    def analyze_safety_from_news(self, news_items: list, destination: str) -> tuple:
        """Analyze safety level based on news content"""
        if not news_items:
            return "Safe", 8, "No recent safety concerns found"
        
        # Keywords that indicate different safety levels
        high_risk_keywords = ['war', 'terrorism', 'attack', 'violence', 'riot', 'emergency', 'evacuation', 'bomb', 'killed']
        caution_keywords = ['protest', 'strike', 'warning', 'advisory', 'alert', 'unrest', 'crime', 'accident', 'injured']
        moderate_keywords = ['weather', 'storm', 'flood', 'delay', 'disruption', 'traffic', 'construction']
        
        news_text = ' '.join(news_items).lower()
        
        high_risk_count = sum(1 for keyword in high_risk_keywords if keyword in news_text)
        caution_count = sum(1 for keyword in caution_keywords if keyword in news_text)
        moderate_count = sum(1 for keyword in moderate_keywords if keyword in news_text)
        
        if high_risk_count >= 2:
            return "High Risk", 2, "Multiple serious safety concerns identified in recent news"
        elif high_risk_count >= 1 or caution_count >= 3:
            return "Caution Required", 5, "Safety concerns identified in recent news reports"
        elif caution_count >= 1 or moderate_count >= 2:
            return "Moderate", 7, "Minor concerns reported, travel with awareness"
        else:
            return "Safe", 9, "No significant safety concerns in recent news"
    
    def process_request(self, request_data: Dict[str, Any]) -> AgentResponse:
        destination = request_data.get('destination', '')
        
        # Fetch real news from Times of India
        news_items = self.fetch_news(destination)
        
        # Analyze safety from news
        safety_level, safety_score, safety_reason = self.analyze_safety_from_news(news_items, destination)
        
        # Generate travel advice based on analysis
        if safety_level == "High Risk":
            travel_advice = "Consider postponing travel or choosing alternative destinations"
            recommendation = "AVOID"
        elif safety_level == "Caution Required":
            travel_advice = "Travel with caution, monitor situation closely, avoid high-risk areas"
            recommendation = "CAUTION"
        elif safety_level == "Moderate":
            travel_advice = "Travel normally but stay informed about local conditions"
            recommendation = "PROCEED"
        else:
            travel_advice = "Safe to travel, enjoy your trip!"
            recommendation = "PROCEED"
        
        safety_data = {
            "destination": destination,
            "safety_level": safety_level,
            "safety_score": safety_score,
            "safety_reason": safety_reason,
            "recent_news": news_items if news_items else ["No recent news found for this destination"],
            "travel_advisory": travel_advice,
            "emergency_contacts": {
                "police": "100",
                "tourist_helpline": "1363",
                "medical_emergency": "108"
            },
            "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "news_source": "Times of India"
        }
        
        prompt = f"""
        As a travel safety expert, analyze the current situation in {destination}:
        Safety Level: {safety_level}
        Safety Reason: {safety_reason}
        Recent News Headlines from Times of India: {news_items[:3] if news_items else ['No recent news available']}
        
        Provide detailed travel safety recommendations and precautions based on this real news data.
        """
        
        safety_analysis = self.query_ollama(prompt)
        
        return self.format_response(
            success=True,
            data={
                "safety_info": safety_data,
                "detailed_analysis": safety_analysis,
                "recommendation": recommendation
            },
            message=f"Safety assessment completed for {destination} - {safety_level} (based on TOI news)"
        )
