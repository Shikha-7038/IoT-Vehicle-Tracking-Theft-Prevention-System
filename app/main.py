"""
Main Application Entry Point - Simplified Version
"""

import sys
import os
import time
import subprocess
import threading

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import *
from app.gps_simulator import GPSSimulator
from app.geofence_engine import GeofenceEngine
from app.theft_detector import TheftDetector
from app.data_logger import DataLogger
from app.alert_manager import AlertManager
from dashboard.routes import start_dashboard, update_vehicle as update_dashboard

class VehicleTrackingSystem:
    """
    Main class that orchestrates all components
    """
    
    def __init__(self):
        """Initialize all system components"""
        print("=" * 60)
        print("IoT Vehicle Tracking & Theft Prevention System")
        print("=" * 60)
        
        # Initialize components
        self.gps = GPSSimulator(DEFAULT_LATITUDE, DEFAULT_LONGITUDE)
        self.geofence = GeofenceEngine(GEOFENCE_CONFIG_FILE)
        self.theft_detector = TheftDetector(
            speed_threshold=THEFT_SPEED_THRESHOLD,
            distance_threshold=THEFT_DISTANCE_THRESHOLD
        )
        self.data_logger = DataLogger(LOCATION_HISTORY_CSV, ALERTS_LOG_CSV)
        self.alert_manager = AlertManager(ALERT_CONFIG_FILE)
        
        # System state
        self.is_running = False
        self.update_interval = GPS_UPDATE_INTERVAL
        self.session_id = time.strftime("%Y%m%d_%H%M%S")
        
        # Statistics
        self.update_count = 0
        self.alert_count = 0
        
        print("\n System initialized successfully!")
        print(f" Starting location: ({DEFAULT_LATITUDE}, {DEFAULT_LONGITUDE})")
        print(f" Geofence: {self.geofence.radius_meters}m radius")
        print(f" Update interval: {self.update_interval} seconds")
        print(f" Session ID: {self.session_id}")
        
    def set_simulation_mode(self, mode: str, speed: float = None):
        """Set the simulation mode"""
        speed_map = {
            'normal': NORMAL_DRIVING_SPEED,
            'parked': 0,
            'theft': THEFT_DRIVING_SPEED,
            'breach': NORMAL_DRIVING_SPEED
        }
        
        if speed is None:
            speed = speed_map.get(mode, 40)
        
        self.gps.set_mode(mode, speed)
        
        if mode == 'theft':
            self.theft_detector.update_authorization(False)
            print("\n🔴 THEFT MODE ACTIVATED - Vehicle is UNAUTHORIZED!")
        else:
            self.theft_detector.update_authorization(True)
            
        print(f"\n Simulation mode changed to: {mode.upper()}")
        print(f" Speed: {speed} km/h")
    
    def process_update(self):
        """Process a single GPS update"""
        gps_data = self.gps.get_gps_data()
        
        geofence_result = self.geofence.check_position(
            gps_data['latitude'], 
            gps_data['longitude']
        )
        
        theft_alert = self.theft_detector.add_position(
            latitude=gps_data['latitude'],
            longitude=gps_data['longitude'],
            speed_kmh=gps_data['speed_kmh'],
            timestamp=gps_data['timestamp'],
            is_inside_geofence=geofence_result['is_inside']
        )
        
        vehicle_data = {
            **gps_data,
            **geofence_result,
            'session_id': self.session_id,
            'alert_type': theft_alert['type'] if theft_alert else 'NONE'
        }
        
        self.data_logger.log_location(vehicle_data)
        
        if theft_alert:
            self.alert_count += 1
            self.data_logger.log_alert(theft_alert, gps_data)
            self.alert_manager.send_alert(theft_alert, gps_data)
        
        self.update_count += 1
        if self.update_count % 5 == 0:
            self._print_status(gps_data, geofence_result, theft_alert)
        
        return vehicle_data
    
    def _print_status(self, gps_data, geofence_result, theft_alert):
        """Print current status to console"""
        status_icon = "✅" if geofence_result['is_inside'] else "❌"
        
        print(f"\n--- Update #{self.update_count} ---")
        print(f" Location: ({gps_data['latitude']:.6f}, {gps_data['longitude']:.6f})")
        print(f" Distance from center: {geofence_result['distance_from_center_meters']:.1f}m")
        print(f" Geofence: {status_icon} {geofence_result['geofence_name']}")
        print(f" Speed: {gps_data['speed_kmh']:.1f} km/h")
        
        if theft_alert:
            print(f" 🚨 ALERT: {theft_alert['message']}")
        
        print(f" Total alerts: {self.alert_count}")
    
    def run_simulation(self, mode: str = "normal", duration_seconds: int = 60):
        """Run the simulation"""
        self.set_simulation_mode(mode)
        self.is_running = True
        
        print("\n" + "=" * 60)
        print(f" Starting simulation: {mode.upper()} mode")
        print(f" Duration: {duration_seconds} seconds")
        print("=" * 60)
        
        start_time = time.time()
        last_update = 0
        
        try:
            while self.is_running and (time.time() - start_time) < duration_seconds:
                current_time = time.time()
                
                if current_time - last_update >= self.update_interval:
                    self.process_update()
                    last_update = current_time
                
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            print("\n\n Simulation stopped by user")
        
        finally:
            self.stop()
    
    def stop(self):
        """Stop the simulation"""
        self.is_running = False
        print("\n" + "=" * 60)
        print("SIMULATION STOPPED")
        print("=" * 60)
        print(f"\n Final Statistics:")
        print(f"   Total updates: {self.update_count}")
        print(f"   Total alerts: {self.alert_count}")
        print(f"   Data saved to: {LOCATION_HISTORY_CSV}")
        print(f"   Alerts saved to: {ALERTS_LOG_CSV}")


def run_dashboard_separately():
    """Run dashboard as a separate process"""
    try:
        # Run dashboard in a separate process
        dashboard_script = os.path.join(os.path.dirname(__file__), 'dashboard', 'routes.py')
        subprocess.Popen([sys.executable, dashboard_script], 
                        stdout=subprocess.DEVNULL, 
                        stderr=subprocess.DEVNULL)
        print("\n Dashboard started in background!")
        print(" Open http://localhost:5000 in your browser")
    except Exception as e:
        print(f"\n Could not start dashboard automatically: {e}")
        print(" You can manually run: python dashboard/routes.py")


def main():
    """Main entry point"""
    print("\n" + "=" * 60)
    print("IoT VEHICLE TRACKING & THEFT PREVENTION SYSTEM")
    print("=" * 60)
    print("\nChoose operation mode:")
    print("1. Simulation Only (Console Mode)")
    print("2. Simulation + Dashboard (Auto-start)")
    print("3. Interactive Mode (User Controls)")
    print("4. Theft Scenario Demo")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    system = VehicleTrackingSystem()
    
    if choice == '1':
        # Simulation only
        print("\nSelect simulation mode:")
        print("  n - Normal driving")
        print("  p - Parked")
        print("  t - Theft scenario")
        print("  b - Geofence breach")
        mode_choice = input("Choice: ").strip().lower()
        
        mode_map = {'n': 'normal', 'p': 'parked', 't': 'theft', 'b': 'breach'}
        mode = mode_map.get(mode_choice, 'normal')
        
        duration = int(input("Duration in seconds (default 60): ") or "60")
        system.run_simulation(mode=mode, duration_seconds=duration)
    
    elif choice == '2':
        # Simulation + Dashboard
        run_dashboard_separately()
        time.sleep(2)
        
        mode = input("\nSimulation mode (normal/parked/theft/breach): ").strip().lower()
        if mode not in ['normal', 'parked', 'theft', 'breach']:
            mode = 'normal'
        
        duration = int(input("Duration in seconds (default 120): ") or "120")
        system.run_simulation(mode=mode, duration_seconds=duration)
    
    elif choice == '3':
        # Interactive mode - Simplified
        print("\n" + "=" * 60)
        print("INTERACTIVE MODE")
        print("=" * 60)
        print("\nCommands:")
        print("  n - Normal driving mode")
        print("  p - Parked mode")
        print("  t - THEFT MODE")
        print("  b - Geofence breach mode")
        print("  s - Show status")
        print("  q - Quit")
        print("=" * 60)
        
        system.is_running = True
        last_update = 0
        
        def auto_update():
            nonlocal last_update
            while system.is_running:
                current_time = time.time()
                if current_time - last_update >= system.update_interval:
                    system.process_update()
                    last_update = current_time
                time.sleep(0.1)
        
        update_thread = threading.Thread(target=auto_update, daemon=True)
        update_thread.start()
        
        while system.is_running:
            cmd = input("\nEnter command: ").strip().lower()
            
            if cmd == 'n':
                system.set_simulation_mode('normal')
            elif cmd == 'p':
                system.set_simulation_mode('parked')
            elif cmd == 't':
                system.set_simulation_mode('theft')
            elif cmd == 'b':
                system.set_simulation_mode('breach')
            elif cmd == 's':
                print(f"\n Updates: {system.update_count}, Alerts: {system.alert_count}")
            elif cmd == 'q':
                system.stop()
                break
            else:
                print(f"Unknown command: {cmd}")
    
    elif choice == '4':
        # Theft scenario demo
        print("\n🔴 RUNNING THEFT SCENARIO DEMO 🔴")
        system.run_simulation(mode="normal", duration_seconds=10)
        print("\n🔴 THEFT DETECTED!")
        system.run_simulation(mode="theft", duration_seconds=20)
        system.stop()
    
    else:
        print("Invalid choice. Running default simulation...")
        system.run_simulation(mode="normal", duration_seconds=60)


if __name__ == "__main__":
    main()