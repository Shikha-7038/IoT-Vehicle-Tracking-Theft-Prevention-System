"""
Stolen Scenario - Simulates vehicle theft
Vehicle moves without authorization
"""

import sys
import os
import time
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.gps_simulator import GPSSimulator
from app.geofence_engine import GeofenceEngine
from app.theft_detector import TheftDetector
from app.data_logger import DataLogger
from app.alert_manager import AlertManager
from config.settings import *


class StolenVehicleSimulation:
    """
    Simulates a vehicle being stolen
    - Starts parked
    - Then moves without authorization
    - Triggers theft alerts
    """
    
    def __init__(self):
        self.gps = GPSSimulator(DEFAULT_LATITUDE, DEFAULT_LONGITUDE)
        self.geofence = GeofenceEngine(GEOFENCE_CONFIG_FILE)
        self.theft_detector = TheftDetector()
        self.data_logger = DataLogger(LOCATION_HISTORY_CSV, ALERTS_LOG_CSV)
        self.alert_manager = AlertManager(ALERT_CONFIG_FILE)
        
    def run(self, park_duration=10, theft_duration=30, theft_speed=80, verbose=True):
        """
        Run theft simulation
        
        Args:
            park_duration: Seconds vehicle is parked before theft
            theft_duration: Seconds theft simulation runs
            theft_speed: Speed during theft (km/h)
            verbose: Print updates
        """
        print("\n" + "=" * 60)
        print("🔴 VEHICLE THEFT SIMULATION")
        print("=" * 60)
        print(f"Park duration: {park_duration} seconds")
        print(f"Theft duration: {theft_duration} seconds")
        print(f"Theft speed: {theft_speed} km/h")
        print("-" * 40)
        
        # PHASE 1: Vehicle parked (authorized)
        print("\n📌 PHASE 1: Vehicle parked (authorized)")
        print("-" * 30)
        
        self.theft_detector.update_authorization(True)
        self.gps.set_mode("parked")
        
        phase1_start = time.time()
        phase1_updates = 0
        
        while time.time() - phase1_start < park_duration:
            gps_data = self.gps.get_gps_data()
            geofence_result = self.geofence.check_position(
                gps_data['latitude'], gps_data['longitude']
            )
            
            alert = self.theft_detector.add_position(
                latitude=gps_data['latitude'],
                longitude=gps_data['longitude'],
                speed_kmh=gps_data['speed_kmh'],
                timestamp=gps_data['timestamp'],
                is_inside_geofence=geofence_result['is_inside']
            )
            
            self.data_logger.log_location({**gps_data, **geofence_result})
            
            if verbose and phase1_updates % 5 == 0:
                print(f"[{phase1_updates:3d}] 🅿️ PARKED - Speed: {gps_data['speed_kmh']:.1f} km/h")
            
            phase1_updates += 1
            time.sleep(GPS_UPDATE_INTERVAL)
        
        print(f"\n✅ Phase 1 complete. Vehicle parked for {park_duration} seconds.")
        
        # PHASE 2: THEFT OCCURS!
        print("\n🔴🔴🔴 PHASE 2: THEFT IN PROGRESS! 🔴🔴🔴")
        print("-" * 30)
        print("⚠️ Vehicle moving WITHOUT authorization!")
        
        self.theft_detector.update_authorization(False)
        self.gps.set_mode("theft", speed_kmh=theft_speed)
        
        # Random escape direction
        self.gps.current_heading = random.uniform(0, 360)
        
        phase2_start = time.time()
        phase2_updates = 0
        alert_count = 0
        
        while time.time() - phase2_start < theft_duration:
            gps_data = self.gps.get_gps_data()
            geofence_result = self.geofence.check_position(
                gps_data['latitude'], gps_data['longitude']
            )
            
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
                
                if verbose:
                    severity_icon = "🔴" if alert['severity'] == 'CRITICAL' else "🟠"
                    print(f"\n{severity_icon} ALERT #{alert_count}: {alert['message']}")
            
            if verbose and phase2_updates % 3 == 0:
                inside_status = "INSIDE" if geofence_result['is_inside'] else "⚠️ OUTSIDE"
                print(f"[{phase2_updates:3d}] 🚗 MOVING - "
                      f"Speed: {gps_data['speed_kmh']:.1f} km/h | "
                      f"Position: ({gps_data['latitude']:.6f}, {gps_data['longitude']:.6f}) | "
                      f"Geofence: {inside_status}")
            
            phase2_updates += 1
            time.sleep(GPS_UPDATE_INTERVAL)
        
        # Print summary
        print("\n" + "=" * 60)
        print("THEFT SIMULATION COMPLETE")
        print("=" * 60)
        print(f"Phase 1 (Parked): {phase1_updates} updates")
        print(f"Phase 2 (Theft): {phase2_updates} updates")
        print(f"Total alerts triggered: {alert_count}")
        print(f"Data saved to: {LOCATION_HISTORY_CSV}")
        print(f"Alerts saved to: {ALERTS_LOG_CSV}")
        
        # Print alert summary
        if alert_count > 0:
            print("\n🚨 ALERT SUMMARY:")
            alerts = self.theft_detector.get_status()
            for i, alert in enumerate(self.theft_detector.theft_alerts[-5:], 1):
                print(f"   {i}. {alert['type']} - {alert['message'][:50]}...")
        
        return {
            'phase1_updates': phase1_updates,
            'phase2_updates': phase2_updates,
            'total_alerts': alert_count,
            'park_duration': park_duration,
            'theft_duration': theft_duration
        }


if __name__ == "__main__":
    sim = StolenVehicleSimulation()
    
    print("\nTheft Simulation Configuration")
    print("-" * 30)
    park_time = int(input("Park duration (seconds, default 10): ") or "10")
    theft_time = int(input("Theft duration (seconds, default 30): ") or "30")
    speed = int(input("Theft speed (km/h, default 80): ") or "80")
    
    sim.run(park_duration=park_time, theft_duration=theft_time, theft_speed=speed)