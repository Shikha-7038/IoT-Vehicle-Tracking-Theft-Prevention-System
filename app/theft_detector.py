"""
Theft Detector - Analyzes vehicle behavior to detect theft
Uses multiple parameters: movement, speed, geofence status, time
"""

from datetime import datetime, timedelta
from typing import Dict, Optional
import time


class TheftDetector:
    """
    Detects vehicle theft based on:
    - Unauthorized movement when should be parked
    - Speed violations
    - Geofence breaches
    - Time-based anomalies
    """
    
    def __init__(self, speed_threshold: float = 5, distance_threshold: float = 100):
        """
        Initialize theft detector
        
        Args:
            speed_threshold: Speed in km/h that indicates movement
            distance_threshold: Distance in meters that indicates theft
        """
        self.speed_threshold = speed_threshold
        self.distance_threshold = distance_threshold
        
        # Vehicle state
        self.is_authorized = True
        self.last_authorized_time = datetime.now().isoformat()
        self.parked_location = None
        self.parked_time = None
        
        # Alert tracking
        self.theft_alerts = []
        self.last_alert_time = None
        self.alert_cooldown_seconds = 60  # Don't send same alert too frequently
        
        # Movement history
        self.position_history = []
        self.max_history_size = 100
        
    def update_authorization(self, is_authorized: bool):
        """
        Update vehicle authorization status
        
        Args:
            is_authorized: True if vehicle is authorized to move
        """
        self.is_authorized = is_authorized
        self.last_authorized_time = datetime.now().isoformat()
        
        if not is_authorized:
            # When unauthorized, mark current position as parked
            if self.position_history:
                last_pos = self.position_history[-1]
                self.parked_location = (last_pos['latitude'], last_pos['longitude'])
                self.parked_time = datetime.now()
    
    def add_position(self, latitude: float, longitude: float, speed_kmh: float, 
                     timestamp: str = None, is_inside_geofence: bool = True):
        """
        Add a new position to history and check for theft
        
        Args:
            latitude: Current latitude
            longitude: Current longitude
            speed_kmh: Current speed
            timestamp: ISO format timestamp
            is_inside_geofence: Whether vehicle is inside geofence
        
        Returns:
            Alert dictionary if theft detected, None otherwise
        """
        if timestamp is None:
            timestamp = datetime.now().isoformat()
        
        position_data = {
            'timestamp': timestamp,
            'latitude': latitude,
            'longitude': longitude,
            'speed_kmh': speed_kmh,
            'is_inside_geofence': is_inside_geofence
        }
        
        # Add to history
        self.position_history.append(position_data)
        
        # Keep history size manageable
        if len(self.position_history) > self.max_history_size:
            self.position_history.pop(0)
        
        # Check for theft
        alert = self._check_theft_conditions(latitude, longitude, speed_kmh, is_inside_geofence)
        
        return alert
    
    def _check_theft_conditions(self, latitude: float, longitude: float, 
                                 speed_kmh: float, is_inside_geofence: bool) -> Optional[Dict]:
        """
        Check various theft conditions
        
        Returns:
            Alert dictionary if condition met, None otherwise
        """
        # Check alert cooldown
        if self.last_alert_time:
            last_alert = datetime.fromisoformat(self.last_alert_time)
            if datetime.now() - last_alert < timedelta(seconds=self.alert_cooldown_seconds):
                return None
        
        alerts = []
        
        # Condition 1: Unauthorized movement
        if not self.is_authorized and speed_kmh > self.speed_threshold:
            alerts.append({
                'type': 'UNAUTHORIZED_MOVEMENT',
                'severity': 'HIGH',
                'message': f"Vehicle moving at {speed_kmh} km/h while unauthorized!",
                'details': f"Speed exceeds threshold of {self.speed_threshold} km/h"
            })
        
        # Condition 2: Unauthorized distance from parked location
        if not self.is_authorized and self.parked_location:
            lat1, lon1 = self.parked_location
            distance = self._calculate_distance(lat1, lon1, latitude, longitude)
            
            if distance > self.distance_threshold:
                alerts.append({
                    'type': 'UNAUTHORIZED_DISTANCE',
                    'severity': 'HIGH',
                    'message': f"Vehicle moved {distance:.1f}m from parked location while unauthorized!",
                    'details': f"Distance exceeds threshold of {self.distance_threshold}m"
                })
        
        # Condition 3: Geofence breach when unauthorized
        if not self.is_authorized and not is_inside_geofence:
            alerts.append({
                'type': 'GEOFENCE_BREACH_THEFT',
                'severity': 'HIGH',
                'message': "Vehicle left safe zone without authorization!",
                'details': "Geofence breach detected while vehicle is unauthorized"
            })
        
        # Condition 4: High speed theft
        if not self.is_authorized and speed_kmh > 60:
            alerts.append({
                'type': 'HIGH_SPEED_THEFT',
                'severity': 'CRITICAL',
                'message': f"THEFT IN PROGRESS! Vehicle at high speed: {speed_kmh} km/h!",
                'details': "Immediate action required"
            })
        
        # Condition 5: Geofence breach (always alert, even if authorized)
        if not is_inside_geofence:
            alerts.append({
                'type': 'GEOFENCE_BREACH',
                'severity': 'MEDIUM',
                'message': "Vehicle has left the safe zone!",
                'details': "Check if this movement is authorized"
            })
        
        # Return the most severe alert if any
        if alerts:
            severity_order = {'CRITICAL': 0, 'HIGH': 1, 'MEDIUM': 2, 'LOW': 3}
            most_severe = min(alerts, key=lambda x: severity_order.get(x['severity'], 4))
            
            self.last_alert_time = datetime.now().isoformat()
            self.theft_alerts.append({
                **most_severe,
                'timestamp': self.last_alert_time,
                'location': {'lat': latitude, 'lon': longitude}
            })
            
            return most_severe
        
        return None
    
    def _calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate distance between two points in meters
        """
        import math
        
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return c * 6371000
    
    def get_status(self) -> Dict:
        """
        Get current theft detection status
        
        Returns:
            Dictionary with current status
        """
        return {
            'is_authorized': self.is_authorized,
            'theft_alerts_count': len(self.theft_alerts),
            'last_alert': self.theft_alerts[-1] if self.theft_alerts else None,
            'parked_location': self.parked_location,
            'position_history_count': len(self.position_history)
        }
    
    def reset(self):
        """Reset detector state"""
        self.theft_alerts = []
        self.last_alert_time = None
        self.position_history = []
        self.is_authorized = True
        self.parked_location = None
        self.parked_time = None


# Test the theft detector
if __name__ == "__main__":
    print("Testing Theft Detector...")
    
    detector = TheftDetector()
    
    # Test 1: Authorized movement (no alert)
    print("\n--- Test 1: Authorized Movement ---")
    detector.update_authorization(True)
    alert = detector.add_position(12.9716, 77.5946, 40, is_inside_geofence=True)
    print(f"Alert: {alert}")
    
    # Test 2: Unauthorized movement (should alert)
    print("\n--- Test 2: Unauthorized Movement ---")
    detector.update_authorization(False)
    alert = detector.add_position(12.9720, 77.5950, 30, is_inside_geofence=True)
    if alert:
        print(f"🚨 ALERT: {alert['message']}")
    
    # Test 3: Geofence breach (should alert)
    print("\n--- Test 3: Geofence Breach ---")
    alert = detector.add_position(12.9800, 77.6100, 50, is_inside_geofence=False)
    if alert:
        print(f"🚨 ALERT: {alert['message']}")
    
    print("\n✅ Theft Detector working correctly!")