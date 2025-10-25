import requests
import json
from typing import Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class AgentResponse:
    success: bool
    data: Dict[str, Any]
    message: str
    agent_name: str

class BaseAgent:
    def __init__(self, name: str, model: str = "gemma:2b"):
        self.name = name
        self.model = model
        self.ollama_url = "http://localhost:11434/api/generate"
    
    def query_ollama(self, prompt: str) -> str:
        """Query Ollama model with the given prompt"""
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False
            }
            
            response = requests.post(self.ollama_url, json=payload)
            if response.status_code == 200:
                return response.json().get("response", "")
            else:
                return f"Error querying model: {response.status_code}"
        except Exception as e:
            return f"Error connecting to Ollama: {str(e)}"
    
    def process_request(self, request_data: Dict[str, Any]) -> AgentResponse:
        """Override this method in child classes"""
        raise NotImplementedError("Child classes must implement process_request method")
    
    def format_response(self, success: bool, data: Dict[str, Any], message: str) -> AgentResponse:
        """Format agent response"""
        return AgentResponse(
            success=success,
            data=data,
            message=message,
            agent_name=self.name
        )
