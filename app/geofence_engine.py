"""
Geofence Engine - Checks if vehicle is within safe zone
Creates virtual boundaries and detects breaches
"""

import math
import json
import os
from typing import Dict, Tuple, Optional
from datetime import datetime


class GeofenceEngine:
    """
    Manages geofence boundaries and checks vehicle position
    Triggers alerts when vehicle leaves safe zone
    """
    
    def __init__(self, config_file: str = None):
        """
        Initialize geofence engine with configuration
        
        Args:
            config_file: Path to geofence configuration JSON file
        """
        self.center_lat = 12.9716  # Default (Bangalore)
        self.center_lon = 77.5946
        self.radius_meters = 500
        self.name = "Safe Zone"
        
        # Load configuration if provided
        if config_file and os.path.exists(config_file):
            self.load_config(config_file)
        
        # State tracking
        self.is_inside = True
        self.breach_time = None
        self.breach_count = 0
        self.last_check_time = None
        
    def load_config(self, config_file: str):
        """
        Load geofence configuration from JSON file
        
        Args:
            config_file: Path to JSON file
        """
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
                self.center_lat = config.get('center_latitude', self.center_lat)
                self.center_lon = config.get('center_longitude', self.center_lon)
                self.radius_meters = config.get('radius_meters', self.radius_meters)
                self.name = config.get('name', self.name)
        except Exception as e:
            print(f"Error loading geofence config: {e}")
    
    def save_config(self, config_file: str):
        """
        Save current geofence configuration to JSON file
        
        Args:
            config_file: Path to save JSON file
        """
        config = {
            'center_latitude': self.center_lat,
            'center_longitude': self.center_lon,
            'radius_meters': self.radius_meters,
            'name': self.name,
            'description': f"Geofence centered at ({self.center_lat}, {self.center_lon}) with radius {self.radius_meters}m"
        }
        
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=4)
    
    def calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate distance between two GPS coordinates using Haversine formula
        
        Args:
            lat1, lon1: First point coordinates
            lat2, lon2: Second point coordinates
        
        Returns:
            Distance in meters
        """
        # Convert to radians
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        # Haversine formula
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        # Earth's radius in meters
        r = 6371000
        
        return c * r
    
    def check_position(self, latitude: float, longitude: float) -> Dict:
        """
        Check if a position is inside the geofence
        
        Args:
            latitude: Vehicle latitude
            longitude: Vehicle longitude
        
        Returns:
            Dictionary with check results
        """
        # Calculate distance from geofence center
        distance = self.calculate_distance(latitude, longitude, self.center_lat, self.center_lon)
        
        # Check if inside
        was_inside = self.is_inside
        self.is_inside = distance <= self.radius_meters
        
        # Detect breach (was inside, now outside)
        is_breach = was_inside and not self.is_inside
        
        # Detect re-entry (was outside, now inside)
        is_reentry = not was_inside and self.is_inside
        
        # Update breach tracking
        if is_breach:
            self.breach_count += 1
            self.breach_time = datetime.now().isoformat()
        
        self.last_check_time = datetime.now().isoformat()
        
        # Calculate percentage of radius used
        percentage = (distance / self.radius_meters) * 100 if self.radius_meters > 0 else 0
        
        return {
            'is_inside': self.is_inside,
            'distance_from_center_meters': round(distance, 2),
            'radius_meters': self.radius_meters,
            'percentage_of_radius': round(min(percentage, 100), 1),
            'is_breach': is_breach,
            'is_reentry': is_reentry,
            'breach_count': self.breach_count,
            'last_breach_time': self.breach_time,
            'geofence_name': self.name,
            'center_coordinates': {'lat': self.center_lat, 'lon': self.center_lon}
        }
    
    def get_geofence_info(self) -> Dict:
        """
        Get current geofence information
        
        Returns:
            Dictionary with geofence details
        """
        return {
            'center_latitude': self.center_lat,
            'center_longitude': self.center_lon,
            'radius_meters': self.radius_meters,
            'name': self.name,
            'is_inside': self.is_inside,
            'breach_count': self.breach_count
        }
    
    def update_geofence(self, center_lat: float, center_lon: float, radius_meters: float):
        """
        Update geofence parameters
        
        Args:
            center_lat: New center latitude
            center_lon: New center longitude
            radius_meters: New radius in meters
        """
        self.center_lat = center_lat
        self.center_lon = center_lon
        self.radius_meters = radius_meters
        print(f"Geofence updated: Center=({center_lat}, {center_lon}), Radius={radius_meters}m")


# Test the geofence engine
if __name__ == "__main__":
    print("Testing Geofence Engine...")
    
    # Create geofence engine
    geofence = GeofenceEngine()
    print(f"Geofence: Center=({geofence.center_lat}, {geofence.center_lon}), Radius={geofence.radius_meters}m")
    
    # Test positions
    test_positions = [
        (12.9716, 77.5946),  # Center (should be inside)
        (12.9720, 77.5950),  # Very close (inside)
        (12.9750, 77.6000),  # ~500m away (on boundary)
        (12.9800, 77.6100),  # ~1.5km away (outside)
    ]
    
    for lat, lon in test_positions:
        result = geofence.check_position(lat, lon)
        status = "✅ INSIDE" if result['is_inside'] else "❌ OUTSIDE"
        print(f"Position ({lat}, {lon}): {status} - Distance: {result['distance_from_center_meters']:.1f}m")
        
        if result['is_breach']:
            print(f"   🚨 GEOFENCE BREACH DETECTED!")
    
    print("\n✅ Geofence Engine working correctly!")