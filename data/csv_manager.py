#!/usr/bin/env python3
"""
CSV Data Manager for NawaSheher
Handles all local CSV file operations for roommate profiles and housing listings
"""

import csv
import os
import hashlib
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
import threading

class CSVManager:
    """
    Thread-safe CSV data manager for local file operations
    """
    
    def __init__(self, data_dir: str = "."):
        self.data_dir = data_dir
        self.roommate_file = os.path.join(data_dir, "roommate_profiles_with_auth.csv")
        self.housing_file = os.path.join(data_dir, "housing_listings.csv")
        self._lock = threading.Lock()
        
        # Ensure files exist
        self._ensure_files_exist()
    
    def _ensure_files_exist(self):
        """Ensure CSV files exist with proper headers"""
        
        # Roommate profiles header
        roommate_headers = [
            'id', 'raw_profile_text', 'city', 'area', 'budget_PKR', 
            'sleep_schedule', 'cleanliness', 'noise_tolerance', 
            'study_habits', 'food_pref', 'role', 'name', 'email', 'password'
        ]
        
        # Housing listings header
        housing_headers = [
            'listing_id', 'city', 'area', 'monthly_rent_PKR', 
            'rooms_available', 'amenities', 'availability'
        ]
        
        # Create roommate file if it doesn't exist
        if not os.path.exists(self.roommate_file):
            with open(self.roommate_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=roommate_headers)
                writer.writeheader()
        
        # Create housing file if it doesn't exist
        if not os.path.exists(self.housing_file):
            with open(self.housing_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=housing_headers)
                writer.writeheader()
    
    def _hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def _read_csv(self, filename: str) -> List[Dict[str, Any]]:
        """Read CSV file and return list of dictionaries"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return list(csv.DictReader(f))
        except FileNotFoundError:
            return []
    
    def _write_csv(self, filename: str, data: List[Dict[str, Any]], fieldnames: List[str]):
        """Write data to CSV file"""
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
    
    # Authentication Methods
    def authenticate_user(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        """Authenticate user with email and password"""
        with self._lock:
            users = self._read_csv(self.roommate_file)
            hashed_password = self._hash_password(password)
            
            for user in users:
                if user['email'] == email and user['password'] == hashed_password:
                    # Return user data without password
                    user_data = user.copy()
                    del user_data['password']
                    return user_data
            
            return None
    
    def create_user(self, user_data: Dict[str, Any]) -> str:
        """Create a new user account"""
        with self._lock:
            users = self._read_csv(self.roommate_file)
            
            # Check if email already exists
            if any(user['email'] == user_data['email'] for user in users):
                raise ValueError("Email already exists")
            
            # Generate new user ID
            existing_ids = [user['id'] for user in users]
            new_id_num = len(users) + 1
            while f"R-{new_id_num:03d}" in existing_ids:
                new_id_num += 1
            
            new_user = {
                'id': f"R-{new_id_num:03d}",
                'raw_profile_text': user_data.get('raw_profile_text', ''),
                'city': user_data.get('city', ''),
                'area': user_data.get('area', ''),
                'budget_PKR': user_data.get('budget_PKR', 0),
                'sleep_schedule': user_data.get('sleep_schedule', ''),
                'cleanliness': user_data.get('cleanliness', ''),
                'noise_tolerance': user_data.get('noise_tolerance', ''),
                'study_habits': user_data.get('study_habits', ''),
                'food_pref': user_data.get('food_pref', ''),
                'role': user_data.get('role', ''),
                'name': user_data['name'],
                'email': user_data['email'],
                'password': self._hash_password(user_data['password'])
            }
            
            users.append(new_user)
            
            fieldnames = [
                'id', 'raw_profile_text', 'city', 'area', 'budget_PKR', 
                'sleep_schedule', 'cleanliness', 'noise_tolerance', 
                'study_habits', 'food_pref', 'role', 'name', 'email', 'password'
            ]
            
            self._write_csv(self.roommate_file, users, fieldnames)
            return new_user['id']
    
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get user by email"""
        with self._lock:
            users = self._read_csv(self.roommate_file)
            
            for user in users:
                if user['email'] == email:
                    user_data = user.copy()
                    del user_data['password']  # Don't return password
                    return user_data
            
            return None
    
    def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        with self._lock:
            users = self._read_csv(self.roommate_file)
            
            for user in users:
                if user['id'] == user_id:
                    user_data = user.copy()
                    del user_data['password']  # Don't return password
                    return user_data
            
            return None
    
    def update_user_profile(self, user_id: str, profile_data: Dict[str, Any]) -> bool:
        """Update user profile"""
        with self._lock:
            users = self._read_csv(self.roommate_file)
            
            for i, user in enumerate(users):
                if user['id'] == user_id:
                    # Update allowed fields
                    allowed_fields = [
                        'raw_profile_text', 'city', 'area', 'budget_PKR', 
                        'sleep_schedule', 'cleanliness', 'noise_tolerance', 
                        'study_habits', 'food_pref', 'role', 'name'
                    ]
                    
                    for field in allowed_fields:
                        if field in profile_data:
                            users[i][field] = profile_data[field]
                    
                    fieldnames = [
                        'id', 'raw_profile_text', 'city', 'area', 'budget_PKR', 
                        'sleep_schedule', 'cleanliness', 'noise_tolerance', 
                        'study_habits', 'food_pref', 'role', 'name', 'email', 'password'
                    ]
                    
                    self._write_csv(self.roommate_file, users, fieldnames)
                    return True
            
            return False
    
    # Roommate Profile Methods
    def get_all_roommate_profiles(self) -> List[Dict[str, Any]]:
        """Get all roommate profiles (without passwords)"""
        with self._lock:
            users = self._read_csv(self.roommate_file)
            
            # Remove password field from all users
            profiles = []
            for user in users:
                profile = user.copy()
                if 'password' in profile:
                    del profile['password']
                profiles.append(profile)
            
            return profiles
    
    def get_filtered_roommate_profiles(self, city: str = None, roles: List[str] = None) -> List[Dict[str, Any]]:
        """Get filtered roommate profiles"""
        profiles = self.get_all_roommate_profiles()
        
        filtered = []
        for profile in profiles:
            # Filter by city
            if city and profile.get('city', '').lower() != city.lower():
                continue
            
            # Filter by roles
            if roles and profile.get('role', '') not in roles:
                continue
            
            filtered.append(profile)
        
        return filtered
    
    def has_complete_profile(self, user_id: str) -> bool:
        """Check if user has a complete profile"""
        user = self.get_user_by_id(user_id)
        if not user:
            return False
        
        essential_fields = [
            'city', 'role', 'budget_PKR', 'sleep_schedule', 
            'cleanliness', 'noise_tolerance', 'study_habits', 'food_pref'
        ]
        
        return all(
            user.get(field) and str(user.get(field)).strip() != '' 
            for field in essential_fields
        )
    
    # Housing Methods
    def get_all_house_listings(self) -> List[Dict[str, Any]]:
        """Get all house listings"""
        with self._lock:
            return self._read_csv(self.housing_file)
    
    def get_house_listings_by_city(self, city: str) -> List[Dict[str, Any]]:
        """Get house listings filtered by city"""
        listings = self.get_all_house_listings()
        
        return [
            listing for listing in listings 
            if listing.get('city', '').lower() == city.lower()
        ]
    
    # Statistics Methods
    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        with self._lock:
            roommate_count = len(self._read_csv(self.roommate_file))
            housing_count = len(self._read_csv(self.housing_file))
            
            return {
                'total_users': roommate_count,
                'total_listings': housing_count,
                'last_updated': datetime.now().isoformat()
            }

# Global instance
csv_manager = CSVManager()

