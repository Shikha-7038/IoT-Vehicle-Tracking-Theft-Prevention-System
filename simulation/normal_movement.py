"""
Normal Movement Simulation - Vehicle driving normally within safe zone
"""

import sys
import os
import time
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.gps_simulator import GPSSimulator
from app.geofence_engine import GeofenceEngine
from app.theft_detector import TheftDetector
from app.data_logger import DataLogger
from app.alert_manager import AlertManager
from config.settings import *


class NormalMovementSimulation:
    """
    Simulates normal vehicle driving behavior
    Vehicle moves randomly within geofence at normal speeds
    """
    
    def __init__(self):
        self.gps = GPSSimulator(DEFAULT_LATITUDE, DEFAULT_LONGITUDE)
        self.geofence = GeofenceEngine(GEOFENCE_CONFIG_FILE)
        self.theft_detector = TheftDetector()
        self.data_logger = DataLogger(LOCATION_HISTORY_CSV, ALERTS_LOG_CSV)
        self.alert_manager = AlertManager(ALERT_CONFIG_FILE)
        
        # Simulation parameters
        self.speed_range = (20, 60)  # km/h
        self.direction_change_frequency = 10  # seconds between direction changes
        self.last_direction_change = 0
        
    def run(self, duration_seconds=60, verbose=True):
        """
        Run normal movement simulation
        
        Args:
            duration_seconds: How long to run
            verbose: Print updates to console
        """
        print("\n" + "=" * 60)
        print("🚗 NORMAL MOVEMENT SIMULATION")
        print("=" * 60)
        print(f"Duration: {duration_seconds} seconds")
        print(f"Speed range: {self.speed_range[0]}-{self.speed_range[1]} km/h")
        print(f"Geofence: {self.geofence.radius_meters}m radius")
        print("-" * 40)
        
        # Set authorized mode
        self.theft_detector.update_authorization(True)
        
        # Start with random speed
        import random
        current_speed = random.uniform(*self.speed_range)
        self.gps.set_mode("normal", speed_kmh=current_speed)
        
        start_time = time.time()
        update_count = 0
        alert_count = 0
        
        while time.time() - start_time < duration_seconds:
            # Randomly change speed and direction
            if time.time() - self.last_direction_change > self.direction_change_frequency:
                current_speed = random.uniform(*self.speed_range)
                self.gps.speed_kmh = current_speed
                self.gps.current_heading = random.uniform(0, 360)
                self.last_direction_change = time.time()
                
                if verbose:
                    print(f"   🎯 Speed changed to: {current_speed:.1f} km/h")
            
            # Get GPS data
            gps_data = self.gps.get_gps_data()
            
            # Check geofence
            geofence_result = self.geofence.check_position(
                gps_data['latitude'], 
                gps_data['longitude']
            )
            
            # Check for theft (should be none in normal mode)
            alert = self.theft_detector.add_position(
                latitude=gps_data['latitude'],
                longitude=gps_data['longitude'],
                speed_kmh=gps_data['speed_kmh'],
                timestamp=gps_data['timestamp'],
                is_inside_geofence=geofence_result['is_inside']
            )
            
            # Log data
            log_data = {**gps_data, **geofence_result}
            self.data_logger.log_location(log_data)
            
            if alert:
                alert_count += 1
                self.data_logger.log_alert(alert, gps_data)
                self.alert_manager.send_alert(alert, gps_data)
            
            # Print status
            if verbose and update_count % 5 == 0:
                status_icon = "✅" if geofence_result['is_inside'] else "❌"
                print(f"[{update_count:3d}] 📍 ({gps_data['latitude']:.6f}, {gps_data['longitude']:.6f}) | "
                      f"⚡ {gps_data['speed_kmh']:.1f} km/h | "
                      f"🛡️ {status_icon} | "
                      f"📏 {geofence_result['distance_from_center_meters']:.0f}m")
            
            update_count += 1
            time.sleep(GPS_UPDATE_INTERVAL)
        
        # Print summary
        print("\n" + "=" * 60)
        print("SIMULATION COMPLETE")
        print("=" * 60)
        print(f"Total updates: {update_count}")
        print(f"Alerts triggered: {alert_count}")
        print(f"Data saved to: {LOCATION_HISTORY_CSV}")
        
        return {
            'updates': update_count,
            'alerts': alert_count,
            'duration': duration_seconds
        }


if __name__ == "__main__":
    sim = NormalMovementSimulation()
    
    # Run for 30 seconds by default
    duration = int(input("Enter duration in seconds (default 30): ") or "30")
    sim.run(duration_seconds=duration)