import streamlit as st
import json
from datetime import datetime, date
from agents import SupervisorAgent
from database import TravelDatabase

# Page configuration
st.set_page_config(
    page_title="🌍 Multi-Agent Travel Booking",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .agent-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #667eea;
        margin: 0.5rem 0;
    }
    .success-card {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .warning-card {
        background: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-card {
        background: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'supervisor' not in st.session_state:
    st.session_state.supervisor = SupervisorAgent()
if 'database' not in st.session_state:
    st.session_state.database = TravelDatabase()
if 'travel_plan' not in st.session_state:
    st.session_state.travel_plan = None
if 'booking_id' not in st.session_state:
    st.session_state.booking_id = None

# Main header
st.markdown("""
<div class="main-header">
    <h1>🌍 Multi-Agent Travel Booking System</h1>
    <p>AI-powered travel planning with intelligent agent coordination</p>
</div>
""", unsafe_allow_html=True)

# Sidebar for travel preferences
with st.sidebar:
    st.header("🎯 Travel Preferences")
    
    destination = st.text_input("🏙️ Destination", placeholder="e.g., Goa, Mumbai, Delhi")
    
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("📅 Start Date", min_value=date.today())
    with col2:
        end_date = st.date_input("📅 End Date", min_value=start_date)
    
    budget_category = st.selectbox("💰 Budget Category", ["low", "medium", "high"])
    
    travel_mode = st.selectbox("🚗 Travel Mode", ["flight", "train"])
    
    hotel_category = st.selectbox("🏨 Hotel Category", ["standard", "luxury", "ultra-luxury"])
    
    search_button = st.button("🔍 Search Travel Options", type="primary", use_container_width=True)

# Main content area
if search_button and destination:
    with st.spinner("🤖 AI agents are working on your travel plan..."):
        
        # Prepare request data
        request_data = {
            'destination': destination,
            'travel_dates': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            },
            'budget_category': budget_category,
            'travel_mode': travel_mode,
            'hotel_category': hotel_category
        }
        
        # Get response from supervisor agent
        response = st.session_state.supervisor.process_request(request_data)
        
        if response.success:
            st.session_state.travel_plan = response.data
            
            # Display results
            st.success("✅ Travel plan generated successfully!")
            
            # Travel Plan Summary
            travel_plan = response.data.get('travel_plan', {})
            
            if travel_plan.get('status') == 'CANCELLED':
                st.markdown(f"""
                <div class="error-card">
                    <h3>⚠️ Travel Advisory</h3>
                    <p><strong>Status:</strong> {travel_plan.get('reason', '')}</p>
                    <p><strong>Recommendation:</strong> {travel_plan.get('alternative_suggestion', '')}</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                # Display travel plan
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.subheader(f"🎯 Travel Plan for {destination}")
                    st.write(response.data.get('summary', ''))
                
                with col2:
                    estimated_cost = travel_plan.get('estimated_cost', {})
                    st.metric("💰 Total Cost", f"₹{estimated_cost.get('total', 0):,}")
                
                with col3:
                    st.metric("📊 Status", travel_plan.get('status', 'Unknown'))
                
                # Detailed breakdown
                st.subheader("📋 Detailed Breakdown")
                
                # Transportation
                if 'transportation' in travel_plan.get('components', {}):
                    transport = travel_plan['components']['transportation']
                    with st.expander(f"✈️ Transportation ({transport.get('type', '').title()})", expanded=True):
                        details = transport.get('details', {})
                        if details:
                            if transport.get('type') == 'flight':
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.write(f"**Airline:** {details.get('airline', 'N/A')}")
                                    st.write(f"**Flight:** {details.get('flight_number', 'N/A')}")
                                with col2:
                                    st.write(f"**Departure:** {details.get('departure_time', 'N/A')}")
                                    st.write(f"**Duration:** {details.get('duration', 'N/A')}")
                                with col3:
                                    st.write(f"**Price:** ₹{details.get('price', 0):,}")
                                    st.write(f"**Class:** {details.get('class', 'N/A')}")
                            else:  # train
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.write(f"**Train:** {details.get('train_name', 'N/A')}")
                                    st.write(f"**Number:** {details.get('train_number', 'N/A')}")
                                with col2:
                                    st.write(f"**Departure:** {details.get('departure_time', 'N/A')}")
                                    st.write(f"**Duration:** {details.get('duration', 'N/A')}")
                                with col3:
                                    st.write(f"**Price:** ₹{details.get('price', 0):,}")
                                    st.write(f"**Class:** {details.get('class', 'N/A')}")
                
                # Accommodation
                if 'accommodation' in travel_plan.get('components', {}):
                    accommodation = travel_plan['components']['accommodation']
                    with st.expander("🏨 Accommodation", expanded=True):
                        details = accommodation.get('details', {})
                        if details:
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.write(f"**Hotel:** {details.get('name', 'N/A')}")
                                st.write(f"**Category:** {details.get('category', 'N/A')}")
                            with col2:
                                st.write(f"**Rating:** {details.get('rating', 'N/A')} ⭐")
                                st.write(f"**Location:** {details.get('location', 'N/A')}")
                            with col3:
                                st.write(f"**Price/Night:** ₹{details.get('price_per_night', 0):,}")
                                st.write(f"**Cancellation:** {details.get('cancellation', 'N/A')}")
                
                # Weather
                if 'weather' in travel_plan.get('components', {}):
                    weather = travel_plan['components']['weather']
                    with st.expander("🌤️ Weather Information"):
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.write(f"**Temperature:** {weather.get('temperature_range', 'N/A')}")
                            st.write(f"**Condition:** {weather.get('condition', 'N/A')}")
                        with col2:
                            st.write(f"**Humidity:** {weather.get('humidity', 'N/A')}")
                            st.write(f"**Rainfall:** {weather.get('rainfall_chance', 'N/A')}")
                        with col3:
                            st.write(f"**Best Time:** {weather.get('best_time_to_visit', 'N/A')}")
                            st.write(f"**Clothing:** {weather.get('clothing_suggestion', 'N/A')}")
                
                # Attractions
                if 'attractions' in travel_plan.get('components', {}):
                    attractions = travel_plan['components']['attractions']
                    with st.expander("🎭 Attractions & Activities"):
                        recommended = attractions.get('recommended', [])
                        if recommended:
                            for attraction in recommended[:3]:  # Show top 3
                                st.markdown(f"""
                                <div class="agent-card">
                                    <strong>{attraction.get('name', 'N/A')}</strong> ({attraction.get('type', 'N/A')})
                                    <br>Rating: {attraction.get('rating', 'N/A')} ⭐ | 
                                    Entry: ₹{attraction.get('entry_fee', 0)} | 
                                    Duration: {attraction.get('duration', 'N/A')}
                                </div>
                                """, unsafe_allow_html=True)
                
                # Booking section
                if travel_plan.get('status') == 'READY_FOR_BOOKING':
                    st.subheader("📝 Confirm Booking")
                    
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.info("Review your travel plan above and click 'Confirm Booking' to proceed.")
                    
                    with col2:
                        if st.button("✅ Confirm Booking", type="primary", use_container_width=True):
                            # Save to database
                            booking_data = {
                                'destination': destination,
                                'travel_dates': request_data['travel_dates'],
                                'budget_category': budget_category,
                                'travel_mode': travel_mode,
                                'hotel_category': hotel_category,
                                'details': travel_plan
                            }
                            
                            booking_id = st.session_state.database.create_booking(booking_data)
                            st.session_state.booking_id = booking_id
                            
                            st.success(f"🎉 Booking confirmed! Booking ID: {booking_id}")
                            st.balloons()

elif search_button and not destination:
    st.error("Please enter a destination to search for travel options.")

# Display agent status
if st.session_state.travel_plan:
    with st.expander("🤖 Agent Activity Log"):
        agent_results = st.session_state.travel_plan.get('agent_results', {})
        
        for agent_name, result in agent_results.items():
            status = "✅" if result else "❌"
            st.markdown(f"""
            <div class="agent-card">
                <strong>{status} {agent_name.title()} Agent</strong>
                <br>Status: {'Success' if result else 'Failed'}
            </div>
            """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("🤖 Powered by Multi-Agent AI System | Built with Streamlit & Ollama")
