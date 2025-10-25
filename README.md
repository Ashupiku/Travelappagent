# Multi-Agent Travel Booking System

A Streamlit-based travel booking system using multiple AI agents coordinated by a supervisor agent.

## Prerequisites

### Ollama Setup
1. Install Ollama: https://ollama.ai/
2. Pull the gemma:2b model:
   ```bash
   ollama pull gemma:2b
   ```
   
   Alternative models you can use:
   - `ollama pull llama2:7b`
   - `ollama pull mistral:7b`
   - `ollama pull codellama:7b`

3. Start Ollama service:
   ```bash
   ollama serve
   ```

### Database Setup
1. Install MySQL or use SQLite (included in Python)
2. The app will create necessary tables automatically

## Installation

1. Clone/download the project
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

```bash
streamlit run app.py
```

## Agent Architecture

- **Supervisor Agent**: Coordinates all agents and handles final booking
- **Search Agent**: Searches travel platforms (MakeMyTrip, EaseMyTrip, etc.)
- **Weather Agent**: Provides weather updates for destinations
- **Flight Agent**: Searches and compares flight options
- **Hotel Agent**: Finds hotels within budget constraints
- **Train Agent**: Checks IRCTC availability and options
- **Attractions Agent**: Suggests local attractions and activities
- **News Agent**: Monitors regional news and safety updates

## Features

- Interactive chat interface
- Real-time agent coordination
- Budget-based recommendations
- Safety and weather alerts
- Persistent booking storage
- Visual travel planning interface
