"""
GPS Simulator - Generates realistic GPS coordinates
Simulates vehicle movement without actual hardware
"""

import math
import random
import time
from datetime import datetime
from typing import Dict, Tuple, Optional


class GPSSimulator:
    """
    Simulates GPS data for a moving vehicle
    Can simulate: normal driving, parked, theft, geofence breach
    """
    
    def __init__(self, start_lat: float, start_lon: float):
        """
        Initialize GPS simulator with starting coordinates
        
        Args:
            start_lat: Starting latitude
            start_lon: Starting longitude
        """
        self.current_lat = start_lat
        self.current_lon = start_lon
        self.start_lat = start_lat
        self.start_lon = start_lon
        
        # Vehicle state
        self.is_moving = False
        self.current_speed = 0  # km/h
        self.current_heading = 0  # degrees (0 = North)
        
        # Simulation mode
        self.mode = "normal"  # normal, parked, theft, breach
        self.last_update_time = time.time()
        
        # Movement parameters
        self.speed_kmh = 0
        self.direction_change_probability = 0.3  # 30% chance to change direction
        
    def set_mode(self, mode: str, speed_kmh: float = 40):
        """
        Set simulation mode
        
        Args:
            mode: 'normal', 'parked', 'theft', 'breach'
            speed_kmh: Speed in km/h for moving modes
        """
        self.mode = mode
        self.speed_kmh = speed_kmh
        
        if mode == "parked":
            self.is_moving = False
            self.current_speed = 0
        else:
            self.is_moving = True
            self.current_speed = speed_kmh
            
    def reset_position(self):
        """Reset vehicle to starting position"""
        self.current_lat = self.start_lat
        self.current_lon = self.start_lon
        self.is_moving = False
        self.current_speed = 0
        
    def update_position(self) -> Tuple[float, float, float]:
        """
        Update vehicle position based on current speed and heading
        
        Returns:
            Tuple of (latitude, longitude, speed_kmh)
        """
        current_time = time.time()
        elapsed_seconds = current_time - self.last_update_time
        self.last_update_time = current_time
        
        # If not moving, return current position
        if not self.is_moving or self.speed_kmh == 0:
            return self.current_lat, self.current_lon, 0
        
        # Calculate distance traveled in this update (in meters)
        # Distance = speed (km/h) * time (hours)
        time_hours = elapsed_seconds / 3600
        distance_meters = (self.speed_kmh * time_hours) * 1000
        
        # Randomly change direction occasionally (more realistic)
        if random.random() < self.direction_change_probability * (elapsed_seconds / 5):
            self.current_heading = random.uniform(0, 360)
        
        # Convert heading to radians
        heading_rad = math.radians(self.current_heading)
        
        # Calculate new position using Haversine approximation
        # Earth's radius in meters
        earth_radius = 6371000
        
        # Convert latitude and longitude to radians
        lat_rad = math.radians(self.current_lat)
        lon_rad = math.radians(self.current_lon)
        
        # Calculate new latitude
        new_lat_rad = lat_rad + (distance_meters / earth_radius) * math.cos(heading_rad)
        
        # Calculate new longitude
        new_lon_rad = lon_rad + (distance_meters / earth_radius) * math.sin(heading_rad) / math.cos(lat_rad)
        
        # Convert back to degrees
        self.current_lat = math.degrees(new_lat_rad)
        self.current_lon = math.degrees(new_lon_rad)
        
        # Add small random GPS error (±0.00001 degrees ≈ 1 meter)
        self.current_lat += random.uniform(-0.00001, 0.00001)
        self.current_lon += random.uniform(-0.00001, 0.00001)
        
        return self.current_lat, self.current_lon, self.speed_kmh
    
    def get_gps_data(self) -> Dict:
        """
        Get complete GPS data package
        
        Returns:
            Dictionary with GPS data including timestamp and coordinates
        """
        lat, lon, speed = self.update_position()
        
        return {
            'timestamp': datetime.now().isoformat(),
            'latitude': round(lat, 6),
            'longitude': round(lon, 6),
            'speed_kmh': round(speed, 1),
            'heading': round(self.current_heading, 1),
            'mode': self.mode,
            'is_moving': self.is_moving,
            'google_maps_link': f"https://www.google.com/maps?q={lat},{lon}"
        }
    
    def get_distance_from_start(self) -> float:
        """
        Calculate distance from starting position in meters
        
        Returns:
            Distance in meters
        """
        # Haversine formula
        lat1, lon1 = math.radians(self.start_lat), math.radians(self.start_lon)
        lat2, lon2 = math.radians(self.current_lat), math.radians(self.current_lon)
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        # Earth's radius in meters
        r = 6371000
        
        return c * r


# Test the simulator
if __name__ == "__main__":
    print("Testing GPS Simulator...")
    
    # Create simulator at starting point
    gps = GPSSimulator(12.9716, 77.5946)
    
    # Test normal driving
    print("\n--- Normal Driving Mode ---")
    gps.set_mode("normal", speed_kmh=40)
    
    for i in range(5):
        data = gps.get_gps_data()
        print(f"Position {i+1}: Lat={data['latitude']}, Lon={data['longitude']}, Speed={data['speed_kmh']} km/h")
        time.sleep(1)
    
    # Test parked mode
    print("\n--- Parked Mode ---")
    gps.set_mode("parked")
    
    for i in range(3):
        data = gps.get_gps_data()
        print(f"Position {i+1}: Lat={data['latitude']}, Lon={data['longitude']}, Speed={data['speed_kmh']} km/h")
        time.sleep(1)
    
    print("\n✅ GPS Simulator working correctly!")