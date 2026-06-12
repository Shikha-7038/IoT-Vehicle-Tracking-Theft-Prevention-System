"""
Geofence Breach Simulation - Vehicle leaves the safe zone
"""

import sys
import os
import time
import math

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.gps_simulator import GPSSimulator
from app.geofence_engine import GeofenceEngine
from app.theft_detector import TheftDetector
from app.data_logger import DataLogger
from app.alert_manager import AlertManager
from config.settings import *


class GeofenceBreachSimulation:
    """
    Simulates vehicle leaving the geofence safe zone
    Tests breach detection and alerts
    """
    
    def __init__(self):
        self.gps = GPSSimulator(DEFAULT_LATITUDE, DEFAULT_LONGITUDE)
        self.geofence = GeofenceEngine(GEOFENCE_CONFIG_FILE)
        self.theft_detector = TheftDetector()
        self.data_logger = DataLogger(LOCATION_HISTORY_CSV, ALERTS_LOG_CSV)
        self.alert_manager = AlertManager(ALERT_CONFIG_FILE)
        
    def run(self, breach_speed=50, breach_duration=30, verbose=True):
        """
        Run geofence breach simulation
        
        Args:
            breach_speed: Speed when breaching (km/h)
            breach_duration: How long to continue after breach
            verbose: Print updates
        """
        print("\n" + "=" * 60)
        print("⚠️ GEOFENCE BREACH SIMULATION")
        print("=" * 60)
        print(f"Breach speed: {breach_speed} km/h")
        print(f"Duration after breach: {breach_duration} seconds")
        print(f"Geofence radius: {self.geofence.radius_meters} meters")
        print(f"Geofence center: ({self.geofence.center_lat}, {self.geofence.center_lon})")
        print("-" * 40)
        
        # Start inside geofence, moving towards boundary
        self.theft_detector.update_authorization(True)
        self.gps.set_mode("breach", speed_kmh=breach_speed)
        
        # Set heading directly away from center
        self.gps.current_heading = 45  # Northeast direction
        self.gps.current_lat = self.geofence.center_lat
        self.gps.current_lon = self.geofence.center_lon
        
        start_time = time.time()
        update_count = 0
        breach_detected = False
        breach_time = None
        alert_count = 0
        
        print("\n📍 Starting from center...")
        
        while time.time() - start_time < breach_duration:
            gps_data = self.gps.get_gps_data()
            geofence_result = self.geofence.check_position(
                gps_data['latitude'], 
                gps_data['longitude']
            )
            
            # Check for breach
            if geofence_result['is_breach'] and not breach_detected:
                breach_detected = True
                breach_time = time.time()
                print(f"\n🚨🚨🚨 GEOFENCE BREACH DETECTED at {geofence_result['distance_from_center_meters']:.1f}m! 🚨🚨🚨")
            
            # Check for theft alert
            alert = self.theft_detector.add_position(
                latitude=gps_data['latitude'],
                longitude=gps_data['longitude'],
                speed_kmh=gps_data['speed_kmh'],
                timestamp=gps_data['timestamp'],
                is_inside_geofence=geofence_result['is_inside']
            )
            
            self.data_logger.log_location({**gps_data, **geofence_result})
            
            if alert:
                alert_count += 1
                self.data_logger.log_alert(alert, gps_data)
                self.alert_manager.send_alert(alert, gps_data)
            
            # Print status
            if verbose:
                status_icon = "✅ INSIDE" if geofence_result['is_inside'] else "❌ OUTSIDE"
                breach_marker = "🔴 BREACH!" if geofence_result['is_breach'] else "   "
                
                print(f"[{update_count:3d}] 📍 Dist: {geofence_result['distance_from_center_meters']:6.1f}m | "
                      f"{status_icon} | {breach_marker} | "
                      f"⚡ {gps_data['speed_kmh']:.1f} km/h")
            
            update_count += 1
            time.sleep(GPS_UPDATE_INTERVAL)
        
        # Print summary
        print("\n" + "=" * 60)
        print("SIMULATION COMPLETE")
        print("=" * 60)
        print(f"Total updates: {update_count}")
        print(f"Breach detected: {'YES' if breach_detected else 'NO'}")
        if breach_detected:
            print(f"Breach occurred at: {breach_time - start_time:.1f} seconds")
            print(f"Final distance: {geofence_result['distance_from_center_meters']:.1f}m")
        print(f"Alerts triggered: {alert_count}")
        
        return {
            'updates': update_count,
            'breach_detected': breach_detected,
            'alert_count': alert_count,
            'final_distance': geofence_result['distance_from_center_meters']
        }


if __name__ == "__main__":
    sim = GeofenceBreachSimulation()
    
    speed = int(input("Breach speed (km/h, default 50): ") or "50")
    duration = int(input("Duration (seconds, default 30): ") or "30")
    
    sim.run(breach_speed=speed, breach_duration=duration)