"""
Parked Scenario - Vehicle stationary with no movement
"""

import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.gps_simulator import GPSSimulator
from app.geofence_engine import GeofenceEngine
from app.theft_detector import TheftDetector
from app.data_logger import DataLogger
from app.alert_manager import AlertManager
from config.settings import *


class ParkedSimulation:
    """
    Simulates a parked vehicle
    No movement, should not trigger any alerts
    """
    
    def __init__(self, parking_lat=None, parking_lon=None):
        """
        Initialize parked simulation
        
        Args:
            parking_lat: Parking latitude (default: center)
            parking_lon: Parking longitude (default: center)
        """
        self.parking_lat = parking_lat or DEFAULT_LATITUDE
        self.parking_lon = parking_lon or DEFAULT_LONGITUDE
        
        self.gps = GPSSimulator(self.parking_lat, self.parking_lon)
        self.geofence = GeofenceEngine(GEOFENCE_CONFIG_FILE)
        self.theft_detector = TheftDetector()
        self.data_logger = DataLogger(LOCATION_HISTORY_CSV, ALERTS_LOG_CSV)
        self.alert_manager = AlertManager(ALERT_CONFIG_FILE)
        
    def run(self, duration_seconds=30, add_small_movement=True, verbose=True):
        """
        Run parked simulation
        
        Args:
            duration_seconds: How long to stay parked
            add_small_movement: Add tiny GPS drift (realistic)
            verbose: Print updates
        """
        print("\n" + "=" * 60)
        print("🅿️ PARKED VEHICLE SIMULATION")
        print("=" * 60)
        print(f"Duration: {duration_seconds} seconds")
        print(f"Parking location: ({self.parking_lat}, {self.parking_lon})")
        print(f"Small movement simulation: {add_small_movement}")
        print("-" * 40)
        
        # Set to parked mode
        self.theft_detector.update_authorization(True)
        self.gps.set_mode("parked")
        
        start_time = time.time()
        update_count = 0
        alert_count = 0
        
        import random
        
        while time.time() - start_time < duration_seconds:
            if add_small_movement:
                # Add tiny GPS drift (simulates GPS inaccuracy)
                drift_lat = random.uniform(-0.00001, 0.00001)
                drift_lon = random.uniform(-0.00001, 0.00001)
                self.gps.current_lat = self.parking_lat + drift_lat
                self.gps.current_lon = self.parking_lon + drift_lon
            
            # Get GPS data
            gps_data = self.gps.get_gps_data()
            
            # Check geofence
            geofence_result = self.geofence.check_position(
                gps_data['latitude'], 
                gps_data['longitude']
            )
            
            # Check for theft
            alert = self.theft_detector.add_position(
                latitude=gps_data['latitude'],
                longitude=gps_data['longitude'],
                speed_kmh=gps_data['speed_kmh'],
                timestamp=gps_data['timestamp'],
                is_inside_geofence=geofence_result['is_inside']
            )
            
            # Log data
            self.data_logger.log_location({**gps_data, **geofence_result})
            
            if alert:
                alert_count += 1
                self.data_logger.log_alert(alert, gps_data)
                self.alert_manager.send_alert(alert, gps_data)
            
            # Print status
            if verbose and update_count % 5 == 0:
                drift_info = f" (drift: {drift_lat:.6f})" if add_small_movement else ""
                print(f"[{update_count:3d}] 🅿️ PARKED at ({gps_data['latitude']:.6f}, {gps_data['longitude']:.6f}){drift_info} | "
                      f"⚡ {gps_data['speed_kmh']:.1f} km/h | "
                      f"✅ Inside geofence")
            
            update_count += 1
            time.sleep(GPS_UPDATE_INTERVAL)
        
        # Print summary
        print("\n" + "=" * 60)
        print("SIMULATION COMPLETE")
        print("=" * 60)
        print(f"Total updates: {update_count}")
        print(f"Alerts triggered: {alert_count} (should be 0 for parked)")
        print(f"Data saved to: {LOCATION_HISTORY_CSV}")
        
        if alert_count > 0:
            print("\n⚠️ WARNING: False alerts detected! Check theft detection thresholds.")
        
        return {
            'updates': update_count,
            'alerts': alert_count,
            'duration': duration_seconds
        }


if __name__ == "__main__":
    sim = ParkedSimulation()
    
    duration = int(input("Enter duration in seconds (default 30): ") or "30")
    drift = input("Add GPS drift? (y/n, default y): ").lower() != 'n'
    
    sim.run(duration_seconds=duration, add_small_movement=drift)