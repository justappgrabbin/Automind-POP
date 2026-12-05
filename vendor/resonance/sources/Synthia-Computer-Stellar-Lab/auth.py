import json
import hashlib
import os
from datetime import datetime
from data_manager import DataManager
from database import DatabaseManager
from chart_storage import ChartStorage

class AuthManager:
    def __init__(self):
        self.data_manager = DataManager()
        self.db = DatabaseManager()
        self.chart_storage = ChartStorage()
        self.users_file = "data/users.json"
        self.ensure_users_file()
    
    def ensure_users_file(self):
        """Ensure users file exists"""
        if not os.path.exists("data"):
            os.makedirs("data")
        
        if not os.path.exists(self.users_file):
            with open(self.users_file, 'w') as f:
                json.dump({}, f)
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def load_users(self):
        """Load users from JSON file"""
        try:
            with open(self.users_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def save_users(self, users):
        """Save users to JSON file"""
        with open(self.users_file, 'w') as f:
            json.dump(users, f, indent=2)
    
    def register_user(self, username, password, birth_info):
        """Register a new user"""
        # Try database first if available
        if self.db and self.db.engine:
            try:
                password_hash = self.hash_password(password)
                result = self.db.create_user(username, password_hash, birth_info)
                if result:
                    return True
            except Exception as e:
                print(f"Database registration failed, falling back to JSON: {e}")
        
        # Fallback to JSON
        users = self.load_users()
        
        if username in users:
            return False
        
        users[username] = {
            'password': self.hash_password(password),
            'birth_info': birth_info,
            'registration_date': datetime.now().isoformat(),
            'consciousness_data': {
                'resonance': 5.0,
                'integration': 5.0,
                'distortion': 5.0,
                'inversion': 5.0
            },
            'preferences': {
                'notifications': True,
                'advanced_mode': False
            },
            'shadow_history': [],
            'consciousness_history': []
        }
        
        self.save_users(users)
        self.data_manager.initialize_user_data(username, users[username])
        
        # Generate and store Human Design chart
        try:
            self.chart_storage.generate_and_store_chart(username, birth_info)
        except Exception as e:
            print(f"Chart generation failed for {username}: {e}")
        
        return True
    
    def authenticate(self, username, password):
        """Authenticate user login"""
        # Try database first if available
        if self.db and self.db.engine:
            try:
                password_hash = self.hash_password(password)
                result = self.db.authenticate_user(username, password_hash)
                if result:
                    return True
            except Exception as e:
                print(f"Database authentication failed, falling back to JSON: {e}")
        
        # Fallback to JSON
        users = self.load_users()
        
        if username not in users:
            return False
        
        hashed_password = self.hash_password(password)
        return users[username]['password'] == hashed_password
    
    def get_user_info(self, username):
        """Get user information"""
        users = self.load_users()
        return users.get(username, {})
    
    def update_user_info(self, username, updates):
        """Update user information"""
        users = self.load_users()
        
        if username in users:
            users[username].update(updates)
            self.save_users(users)
            return True
        
        return False
