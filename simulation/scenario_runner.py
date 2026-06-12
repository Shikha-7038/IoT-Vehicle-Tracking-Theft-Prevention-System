"""
Scenario Runner - Runs different simulation scenarios
Useful for testing and demonstrations
"""

import sys
import os
import time
import threading

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.gps_simulator import GPSSimulator
from app.geofence_engine import GeofenceEngine
from app.theft_detector import TheftDetector
from app.data_logger import DataLogger
from app.alert_manager import AlertManager
from config.settings import *


class ScenarioRunner:
    """
    Runs predefined scenarios for testing
    """
    
    def __init__(self):
        self.gps = GPSSimulator(DEFAULT_LATITUDE, DEFAULT_LONGITUDE)
        self.geofence = GeofenceEngine(GEOFENCE_CONFIG_FILE)
        self.theft_detector = TheftDetector()
        self.data_logger = DataLogger(LOCATION_HISTORY_CSV, ALERTS_LOG_CSV)
        self.alert_manager = AlertManager(ALERT_CONFIG_FILE)
        
    def run_normal_driving(self, duration_seconds=30):
        """Simulate normal driving within geofence"""
        print("\n🚗 RUNNING: Normal Driving Scenario")
        print("-" * 40)
        
        self.theft_detector.update_authorization(True)
        self.gps.set_mode("normal", speed_kmh=40)
        
        start_time = time.time()
        while time.time() - start_time < duration_seconds:
            gps_data = self.gps.get_gps_data()
            geofence_result = self.geofence.check_position(gps_data['latitude'], gps_data['longitude'])
            
            alert = self.theft_detector.add_position(
                gps_data['latitude'], gps_data['longitude'],
                gps_data['speed_kmh'], gps_data['timestamp'],
                geofence_result['is_inside']
            )
            
            self.data_logger.log_location({**gps_data, **geofence_result})
            
            if alert:
                self.alert_manager.send_alert(alert, gps_data)
            
            print(f"📍 Position: ({gps_data['latitude']:.6f}, {gps_data['longitude']:.6f}) | "
                  f"Speed: {gps_data['speed_kmh']:.1f} km/h | "
                  f"Inside: {geofence_result['is_inside']}")
            
            time.sleep(GPS_UPDATE_INTERVAL)
        
        print("✅ Normal driving scenario completed")
    
    def run_parked_scenario(self, duration_seconds=20):
        """Simulate parked vehicle"""
        print("\n🅿️ RUNNING: Parked Vehicle Scenario")
        print("-" * 40)
        
        self.theft_detector.update_authorization(True)
        self.gps.set_mode("parked")
        
        start_time = time.time()
        while time.time() - start_time < duration_seconds:
            gps_data = self.gps.get_gps_data()
            geofence_result = self.geofence.check_position(gps_data['latitude'], gps_data['longitude'])
            
            self.data_logger.log_location({**gps_data, **geofence_result})
            
            print(f"📍 Position: ({gps_data['latitude']:.6f}, {gps_data['longitude']:.6f}) | "
                  f"Speed: {gps_data['speed_kmh']:.1f} km/h | PARKED")
            
            time.sleep(GPS_UPDATE_INTERVAL)
        
        print("✅ Parked scenario completed")
    
    def run_theft_scenario(self, duration_seconds=30):
        """Simulate vehicle theft"""
        print("\n🔴 RUNNING: Theft Scenario")
        print("-" * 40)
        print("⚠️ WARNING: This simulates a vehicle theft!")
        
        # First, park the vehicle
        print("\n1. Vehicle parked (authorized)...")
        self.theft_detector.update_authorization(True)
        self.gps.set_mode("parked")
        time.sleep(3)
        
        # Then, theft occurs
        print("\n2. 🔴 THEFT OCCURS! Vehicle moving without authorization...")
        self.theft_detector.update_authorization(False)
        self.gps.set_mode("theft", speed_kmh=80)
        
        start_time = time.time()
        while time.time() - start_time < duration_seconds:
            gps_data = self.gps.get_gps_data()
            geofence_result = self.geofence.check_position(gps_data['latitude'], gps_data['longitude'])
            
            alert = self.theft_detector.add_position(
                gps_data['latitude'], gps_data['longitude'],
                gps_data['speed_kmh'], gps_data['timestamp'],
                geofence_result['is_inside']
            )
            
            self.data_logger.log_location({**gps_data, **geofence_result})
            
            if alert:
                self.alert_manager.send_alert(alert, gps_data)
                print(f"   🚨 {alert['message']}")
            
            print(f"📍 Position: ({gps_data['latitude']:.6f}, {gps_data['longitude']:.6f}) | "
                  f"Speed: {gps_data['speed_kmh']:.1f} km/h | THEFT IN PROGRESS")
            
            time.sleep(GPS_UPDATE_INTERVAL)
        
        print("\n✅ Theft scenario completed")
        print(f"📊 Total alerts triggered: {len(self.theft_detector.theft_alerts)}")
    
    def run_geofence_breach_scenario(self, duration_seconds=30):
        """Simulate geofence breach"""
        print("\n⚠️ RUNNING: Geofence Breach Scenario")
        print("-" * 40)
        
        self.theft_detector.update_authorization(True)
        self.gps.set_mode("breach", speed_kmh=50)
        
        start_time = time.time()
        while time.time() - start_time < duration_seconds:
            gps_data = self.gps.get_gps_data()
            geofence_result = self.geofence.check_position(gps_data['latitude'], gps_data['longitude'])
            
            alert = self.theft_detector.add_position(
                gps_data['latitude'], gps_data['longitude'],
                gps_data['speed_kmh'], gps_data['timestamp'],
                geofence_result['is_inside']
            )
            
            self.data_logger.log_location({**gps_data, **geofence_result})
            
            if geofence_result['is_breach']:
                print(f"   🚨 GEOFENCE BREACH at distance {geofence_result['distance_from_center_meters']:.1f}m!")
            
            if alert and 'GEOFENCE' in alert['type']:
                self.alert_manager.send_alert(alert, gps_data)
            
            status = "INSIDE" if geofence_result['is_inside'] else "OUTSIDE"
            print(f"📍 Position: ({gps_data['latitude']:.6f}, {gps_data['longitude']:.6f}) | "
                  f"Distance: {geofence_result['distance_from_center_meters']:.1f}m | {status}")
            
            time.sleep(GPS_UPDATE_INTERVAL)
        
        print("✅ Geofence breach scenario completed")
    
    def run_all_scenarios(self):
        """Run all scenarios sequentially"""
        print("\n" + "=" * 60)
        print("RUNNING ALL SCENARIOS")
        print("=" * 60)
        
        self.run_normal_driving(20)
        time.sleep(2)
        
        self.run_parked_scenario(10)
        time.sleep(2)
        
        self.run_geofence_breach_scenario(20)
        time.sleep(2)
        
        self.run_theft_scenario(20)
        
        print("\n" + "=" * 60)
        print("ALL SCENARIOS COMPLETED")
        print(f"Data saved to: {LOCATION_HISTORY_CSV}")
        print(f"Alerts saved to: {ALERTS_LOG_CSV}")
        print("=" * 60)


def main():
    """Run scenario runner"""
    runner = ScenarioRunner()
    
    print("\n" + "=" * 60)
    print("SCENARIO RUNNER")
    print("=" * 60)
    print("\nSelect scenario:")
    print("1. Normal Driving")
    print("2. Parked Vehicle")
    print("3. Theft Scenario")
    print("4. Geofence Breach")
    print("5. Run All Scenarios")
    
    choice = input("\nEnter choice (1-5): ").strip()
    
    if choice == '1':
        duration = int(input("Duration in seconds (default 30): ") or "30")
        runner.run_normal_driving(duration)
    elif choice == '2':
        duration = int(input("Duration in seconds (default 20): ") or "20")
        runner.run_parked_scenario(duration)
    elif choice == '3':
        duration = int(input("Duration in seconds (default 30): ") or "30")
        runner.run_theft_scenario(duration)
    elif choice == '4':
        duration = int(input("Duration in seconds (default 30): ") or "30")
        runner.run_geofence_breach_scenario(duration)
    elif choice == '5':
        runner.run_all_scenarios()
    else:
        print("Invalid choice")


if __name__ == "__main__":
    main()