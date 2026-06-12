#!/usr/bin/env python3
"""
Quick launcher for running simulations
This script provides an easy way to run different simulation scenarios
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulation.normal_movement import NormalMovementSimulation
from simulation.parked_scenario import ParkedSimulation
from simulation.stolen_scenario import StolenVehicleSimulation
from simulation.geofence_breach import GeofenceBreachSimulation


def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_banner():
    """Print application banner"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║     🚗 IoT VEHICLE TRACKING & THEFT PREVENTION SYSTEM 🚨     ║
    ║                                                              ║
    ║                    Simulation Launcher                       ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def main():
    """Main launcher function"""
    while True:
        clear_screen()
        print_banner()
        
        print("\n📋 AVAILABLE SIMULATIONS:")
        print("=" * 50)
        print("  1. 🚗 Normal Driving - Vehicle moves within safe zone")
        print("  2. 🅿️ Parked Vehicle - Stationary simulation")
        print("  3. 🔴 Theft Scenario - Vehicle stolen simulation")
        print("  4. ⚠️ Geofence Breach - Vehicle leaves safe zone")
        print("  5. 🎮 Run All Scenarios - Complete demo")
        print("  6. 📊 View Last Run Results")
        print("  7. 🧪 Run Tests")
        print("  8. 🚪 Exit")
        print("=" * 50)
        
        choice = input("\n👉 Enter your choice (1-8): ").strip()
        
        if choice == '1':
            clear_screen()
            print("🚗 NORMAL DRIVING SIMULATION")
            print("-" * 40)
            duration = int(input("Duration in seconds (default 60): ") or "60")
            sim = NormalMovementSimulation()
            sim.run(duration_seconds=duration)
            input("\nPress Enter to continue...")
            
        elif choice == '2':
            clear_screen()
            print("🅿️ PARKED VEHICLE SIMULATION")
            print("-" * 40)
            duration = int(input("Duration in seconds (default 30): ") or "30")
            drift = input("Add GPS drift? (y/n, default y): ").lower() != 'n'
            sim = ParkedSimulation()
            sim.run(duration_seconds=duration, add_small_movement=drift)
            input("\nPress Enter to continue...")
            
        elif choice == '3':
            clear_screen()
            print("🔴 VEHICLE THEFT SIMULATION")
            print("-" * 40)
            print("⚠️ WARNING: This simulates a theft scenario!")
            print("-" * 40)
            park_time = int(input("Park duration (seconds, default 10): ") or "10")
            theft_time = int(input("Theft duration (seconds, default 30): ") or "30")
            speed = int(input("Theft speed (km/h, default 80): ") or "80")
            sim = StolenVehicleSimulation()
            sim.run(park_duration=park_time, theft_duration=theft_time, theft_speed=speed)
            input("\nPress Enter to continue...")
            
        elif choice == '4':
            clear_screen()
            print("⚠️ GEOFENCE BREACH SIMULATION")
            print("-" * 40)
            speed = int(input("Breach speed (km/h, default 50): ") or "50")
            duration = int(input("Duration (seconds, default 30): ") or "30")
            sim = GeofenceBreachSimulation()
            sim.run(breach_speed=speed, breach_duration=duration)
            input("\nPress Enter to continue...")
            
        elif choice == '5':
            clear_screen()
            print("🎮 RUNNING ALL SCENARIOS")
            print("-" * 40)
            print("This will run all simulations sequentially")
            print("Estimated time: ~2 minutes")
            
            confirm = input("\nContinue? (y/n): ").lower()
            if confirm == 'y':
                from simulation.scenario_runner import ScenarioRunner
                runner = ScenarioRunner()
                runner.run_all_scenarios()
            
            input("\nPress Enter to continue...")
            
        elif choice == '6':
            clear_screen()
            print("📊 LAST RUN RESULTS")
            print("-" * 40)
            
            # Check for CSV files
            data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
            
            if os.path.exists(os.path.join(data_dir, 'location_history.csv')):
                import pandas as pd
                df = pd.read_csv(os.path.join(data_dir, 'location_history.csv'))
                print(f"\n📍 Location History: {len(df)} records")
                if len(df) > 0:
                    print(f"   Last update: {df['timestamp'].iloc[-1]}")
                    print(f"   Max speed: {df['speed_kmh'].max():.1f} km/h")
                    print(f"   Avg speed: {df['speed_kmh'].mean():.1f} km/h")
            else:
                print("\n⚠️ No location history found. Run a simulation first.")
            
            if os.path.exists(os.path.join(data_dir, 'alerts_log.csv')):
                df_alerts = pd.read_csv(os.path.join(data_dir, 'alerts_log.csv'))
                print(f"\n🚨 Alerts: {len(df_alerts)} alerts recorded")
                if len(df_alerts) > 0:
                    print(f"   Last alert: {df_alerts['timestamp'].iloc[-1]}")
            else:
                print("\n✅ No alerts recorded")
            
            input("\nPress Enter to continue...")
            
        elif choice == '7':
            clear_screen()
            print("🧪 RUNNING TESTS")
            print("-" * 40)
            
            import subprocess
            
            print("\nRunning geofence tests...")
            subprocess.run([sys.executable, os.path.join('tests', 'test_geofence.py')])
            
            print("\nRunning theft detection tests...")
            subprocess.run([sys.executable, os.path.join('tests', 'test_theft_detection.py')])
            
            input("\nPress Enter to continue...")
            
        elif choice == '8':
            print("\n👋 Goodbye!")
            sys.exit(0)
            
        else:
            print("\n❌ Invalid choice. Please try again.")
            input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()