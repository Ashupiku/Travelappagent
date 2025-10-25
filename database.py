import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional

class TravelDatabase:
    def __init__(self, db_path: str = "travel_bookings.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                destination TEXT,
                travel_dates TEXT,
                budget_category TEXT,
                travel_mode TEXT,
                hotel_category TEXT,
                booking_details TEXT,
                status TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS agent_responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                booking_id INTEGER,
                agent_name TEXT,
                response_data TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (booking_id) REFERENCES bookings (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def create_booking(self, booking_data: Dict) -> int:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO bookings (user_id, destination, travel_dates, budget_category, 
                                travel_mode, hotel_category, booking_details, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            booking_data.get('user_id', 'anonymous'),
            booking_data.get('destination'),
            json.dumps(booking_data.get('travel_dates')),
            booking_data.get('budget_category'),
            booking_data.get('travel_mode'),
            booking_data.get('hotel_category'),
            json.dumps(booking_data.get('details', {})),
            'pending'
        ))
        
        booking_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return booking_id
    
    def save_agent_response(self, booking_id: int, agent_name: str, response_data: Dict):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO agent_responses (booking_id, agent_name, response_data)
            VALUES (?, ?, ?)
        ''', (booking_id, agent_name, json.dumps(response_data)))
        
        conn.commit()
        conn.close()
    
    def get_booking(self, booking_id: int) -> Optional[Dict]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM bookings WHERE id = ?', (booking_id,))
        row = cursor.fetchone()
        
        if row:
            columns = [desc[0] for desc in cursor.description]
            booking = dict(zip(columns, row))
            booking['travel_dates'] = json.loads(booking['travel_dates'])
            booking['booking_details'] = json.loads(booking['booking_details'])
        else:
            booking = None
            
        conn.close()
        return booking
    
    def update_booking_status(self, booking_id: int, status: str):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('UPDATE bookings SET status = ? WHERE id = ?', (status, booking_id))
        conn.commit()
        conn.close()
