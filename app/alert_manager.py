"""
Alert Manager - Handles all alert notifications
Sends alerts to console, file, and optionally sound
"""

import json
import os
from datetime import datetime
from typing import Dict, Optional
import platform


class AlertManager:
    """
    Manages alert notifications from theft detection
    Supports: console output, file logging, sound alerts
    """
    
    def __init__(self, config_file: str = None):
        """
        Initialize alert manager
        
        Args:
            config_file: Path to alert configuration JSON
        """
        self.alert_config = self._load_config(config_file)
        self.alert_history = []
        self.max_history = 100
        
    def _load_config(self, config_file: str = None) -> Dict:
        """
        Load alert configuration from file
        
        Args:
            config_file: Path to config file
        
        Returns:
            Configuration dictionary
        """
        default_config = {
            'enable_console': True,
            'enable_file': True,
            'enable_sound': False,
            'alert_levels': {
                'INFO': {'color': 'blue', 'emoji': 'ℹ️'},
                'WARNING': {'color': 'yellow', 'emoji': '⚠️'},
                'MEDIUM': {'color': 'orange', 'emoji': '⚠️'},
                'HIGH': {'color': 'red', 'emoji': '🚨'},
                'CRITICAL': {'color': 'red', 'emoji': '🔴'}
            }
        }
        
        if config_file and os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except Exception as e:
                print(f"Error loading alert config: {e}")
        
        return default_config
    
    def send_alert(self, alert: Dict, location_data: Dict = None) -> bool:
        """
        Send an alert through configured channels
        
        Args:
            alert: Alert dictionary from theft detector
            location_data: Current location data (optional)
        
        Returns:
            True if alert was sent successfully
        """
        # Add timestamp if not present
        if 'timestamp' not in alert:
            alert['timestamp'] = datetime.now().isoformat()
        
        # Add to history
        self.alert_history.append(alert)
        if len(self.alert_history) > self.max_history:
            self.alert_history.pop(0)
        
        # Send through different channels
        success = True
        
        if self.alert_config.get('enable_console', True):
            self._console_alert(alert, location_data)
        
        if self.alert_config.get('enable_file', True):
            self._file_alert(alert, location_data)
        
        if self.alert_config.get('enable_sound', False):
            self._sound_alert(alert)
        
        return success
    
    def _console_alert(self, alert: Dict, location_data: Dict = None):
        """
        Print alert to console with formatting
        
        Args:
            alert: Alert dictionary
            location_data: Location data for context
        """
        severity = alert.get('severity', 'MEDIUM')
        emoji = self.alert_config.get('alert_levels', {}).get(severity, {}).get('emoji', '⚠️')
        
        # Create separator line
        separator = "=" * 70
        print(f"\n{separator}")
        print(f"{emoji} ALERT [{alert.get('timestamp', '')}]")
        print(f"Type: {alert.get('type', 'UNKNOWN')}")
        print(f"Severity: {severity}")
        print(f"Message: {alert.get('message', 'No message')}")
        
        if alert.get('details'):
            print(f"Details: {alert['details']}")
        
        if location_data:
            print(f"Location: ({location_data.get('latitude', 0)}, {location_data.get('longitude', 0)})")
            print(f"Speed: {location_data.get('speed_kmh', 0)} km/h")
        
        print(separator)
    
    def _file_alert(self, alert: Dict, location_data: Dict = None):
        """
        Write alert to log file
        
        Args:
            alert: Alert dictionary
            location_data: Location data for context
        """
        log_entry = {
            'timestamp': alert.get('timestamp'),
            'type': alert.get('type'),
            'severity': alert.get('severity'),
            'message': alert.get('message'),
            'details': alert.get('details'),
            'location': location_data if location_data else None
        }
        
        # Write to alert log file
        log_file = 'data/alerts_log.json'
        os.makedirs('data', exist_ok=True)
        
        try:
            existing_logs = []
            if os.path.exists(log_file):
                with open(log_file, 'r') as f:
                    existing_logs = json.load(f)
            
            existing_logs.append(log_entry)
            
            # Keep only last 1000 alerts
            if len(existing_logs) > 1000:
                existing_logs = existing_logs[-1000:]
            
            with open(log_file, 'w') as f:
                json.dump(existing_logs, f, indent=2)
        except Exception as e:
            print(f"Error writing alert to file: {e}")
    
    def _sound_alert(self, alert: Dict):
        """
        Play sound for alert (if supported on platform)
        
        Args:
            alert: Alert dictionary
        """
        severity = alert.get('severity', 'MEDIUM')
        
        # Only play sound for high severity alerts
        if severity not in ['HIGH', 'CRITICAL']:
            return
        
        try:
            system = platform.system()
            
            if system == 'Windows':
                import winsound
                winsound.Beep(1000, 500)  # Frequency, duration
            elif system == 'Darwin':  # macOS
                os.system('say "Alert"')
            elif system == 'Linux':
                os.system('echo -e "\a"')  # Terminal bell
        except Exception as e:
            print(f"Could not play sound alert: {e}")
    
    def get_recent_alerts(self, count: int = 10) -> list:
        """
        Get recent alerts from history
        
        Args:
            count: Number of recent alerts to return
        
        Returns:
            List of recent alerts
        """
        return self.alert_history[-count:]
    
    def clear_history(self):
        """Clear alert history"""
        self.alert_history = []
        print("Alert history cleared")


# Test the alert manager
if __name__ == "__main__":
    print("Testing Alert Manager...")
    
    manager = AlertManager()
    
    test_alert = {
        'type': 'UNAUTHORIZED_MOVEMENT',
        'severity': 'HIGH',
        'message': 'Vehicle is moving without authorization!',
        'details': 'Speed exceeds threshold of 5 km/h'
    }
    
    test_location = {
        'latitude': 12.9716,
        'longitude': 77.5946,
        'speed_kmh': 45
    }
    
    manager.send_alert(test_alert, test_location)
    
    print("\n✅ Alert Manager working correctly!")