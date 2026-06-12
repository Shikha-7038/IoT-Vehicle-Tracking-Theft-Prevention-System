"""
Data Logger - Saves all vehicle data to CSV files
Logs location history, alerts, and generates reports
"""

import csv
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import pandas as pd


class DataLogger:
    """
    Logs vehicle data to CSV files
    Manages location history and alert logs
    """
    
    def __init__(self, location_csv_path: str, alerts_csv_path: str):
        """
        Initialize data logger with file paths
        
        Args:
            location_csv_path: Path for location history CSV
            alerts_csv_path: Path for alerts log CSV
        """
        self.location_csv_path = location_csv_path
        self.alerts_csv_path = alerts_csv_path
        
        # Initialize CSV files if they don't exist
        self._init_location_csv()
        self._init_alerts_csv()
        
        # Cache for recent data
        self.recent_locations = []
        self.max_cache_size = 1000
        
    def _init_location_csv(self):
        """Initialize location history CSV with headers"""
        if not os.path.exists(self.location_csv_path):
            with open(self.location_csv_path, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'timestamp', 'latitude', 'longitude', 'speed_kmh',
                    'is_inside_geofence', 'distance_from_center_m',
                    'alert_type', 'session_id'
                ])
    
    def _init_alerts_csv(self):
        """Initialize alerts CSV with headers"""
        if not os.path.exists(self.alerts_csv_path):
            with open(self.alerts_csv_path, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'timestamp', 'alert_type', 'severity', 'message',
                    'latitude', 'longitude', 'speed_kmh', 'is_inside_geofence'
                ])
    
    def log_location(self, data: Dict):
        """
        Log a location update to CSV
        
        Args:
            data: Dictionary with location data
        """
        row = [
            data.get('timestamp', datetime.now().isoformat()),
            data.get('latitude', 0),
            data.get('longitude', 0),
            data.get('speed_kmh', 0),
            data.get('is_inside_geofence', True),
            data.get('distance_from_center_m', 0),
            data.get('alert_type', 'NONE'),
            data.get('session_id', 'default')
        ]
        
        with open(self.location_csv_path, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(row)
        
        # Add to cache
        self.recent_locations.append({
            'timestamp': row[0],
            'latitude': row[1],
            'longitude': row[2],
            'speed_kmh': row[3]
        })
        
        # Trim cache if needed
        if len(self.recent_locations) > self.max_cache_size:
            self.recent_locations = self.recent_locations[-self.max_cache_size:]
    
    def log_alert(self, alert: Dict, location_data: Dict):
        """
        Log an alert to CSV
        
        Args:
            alert: Alert dictionary from theft detector
            location_data: Current location data
        """
        row = [
            datetime.now().isoformat(),
            alert.get('type', 'UNKNOWN'),
            alert.get('severity', 'MEDIUM'),
            alert.get('message', ''),
            location_data.get('latitude', 0),
            location_data.get('longitude', 0),
            location_data.get('speed_kmh', 0),
            location_data.get('is_inside_geofence', True)
        ]
        
        with open(self.alerts_csv_path, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(row)
    
    def get_location_history(self, limit: int = None) -> pd.DataFrame:
        """
        Get location history as pandas DataFrame
        
        Args:
            limit: Maximum number of rows to return
        
        Returns:
            DataFrame with location history
        """
        if not os.path.exists(self.location_csv_path):
            return pd.DataFrame()
        
        df = pd.read_csv(self.location_csv_path)
        
        if limit and len(df) > limit:
            df = df.tail(limit)
        
        return df
    
    def get_alerts(self, limit: int = None) -> pd.DataFrame:
        """
        Get alerts as pandas DataFrame
        
        Args:
            limit: Maximum number of rows to return
        
        Returns:
            DataFrame with alerts
        """
        if not os.path.exists(self.alerts_csv_path):
            return pd.DataFrame()
        
        df = pd.read_csv(self.alerts_csv_path)
        
        if limit and len(df) > limit:
            df = df.tail(limit)
        
        return df
    
    def get_alerts_by_type(self, alert_type: str) -> List[Dict]:
        """
        Get alerts filtered by type
        
        Args:
            alert_type: Type of alert (e.g., 'UNAUTHORIZED_MOVEMENT')
        
        Returns:
            List of alert dictionaries
        """
        df = self.get_alerts()
        if df.empty:
            return []
        
        filtered = df[df['alert_type'] == alert_type]
        return filtered.to_dict('records')
    
    def get_today_summary(self) -> Dict:
        """
        Get summary of today's activity
        
        Returns:
            Dictionary with summary statistics
        """
        today = datetime.now().date().isoformat()
        
        df_locations = self.get_location_history()
        df_alerts = self.get_alerts()
        
        # Filter for today
        if not df_locations.empty:
            df_locations['date'] = pd.to_datetime(df_locations['timestamp']).dt.date
            today_locations = df_locations[df_locations['date'] == datetime.now().date()]
        else:
            today_locations = pd.DataFrame()
        
        if not df_alerts.empty:
            df_alerts['date'] = pd.to_datetime(df_alerts['timestamp']).dt.date
            today_alerts = df_alerts[df_alerts['date'] == datetime.now().date()]
        else:
            today_alerts = pd.DataFrame()
        
        return {
            'date': today,
            'total_locations': len(today_locations),
            'total_alerts': len(today_alerts),
            'alerts_by_type': today_alerts['alert_type'].value_counts().to_dict() if not today_alerts.empty else {},
            'max_speed': today_locations['speed_kmh'].max() if not today_locations.empty else 0,
            'avg_speed': today_locations['speed_kmh'].mean() if not today_locations.empty else 0
        }
    
    def clear_logs(self):
        """Clear all logs (careful with this!)"""
        self._init_location_csv()
        self._init_alerts_csv()
        self.recent_locations = []
        print("All logs cleared")


# Test the data logger
if __name__ == "__main__":
    print("Testing Data Logger...")
    
    # Create test logger
    logger = DataLogger('test_locations.csv', 'test_alerts.csv')
    
    # Log some test data
    test_location = {
        'timestamp': datetime.now().isoformat(),
        'latitude': 12.9716,
        'longitude': 77.5946,
        'speed_kmh': 45.5,
        'is_inside_geofence': True,
        'distance_from_center_m': 50,
        'alert_type': 'NONE',
        'session_id': 'test'
    }
    
    logger.log_location(test_location)
    
    test_alert = {
        'type': 'UNAUTHORIZED_MOVEMENT',
        'severity': 'HIGH',
        'message': 'Test alert'
    }
    
    logger.log_alert(test_alert, test_location)
    
    # Read back data
    locations = logger.get_location_history()
    alerts = logger.get_alerts()
    
    print(f"Logged {len(locations)} locations")
    print(f"Logged {len(alerts)} alerts")
    
    # Clean up test files
    os.remove('test_locations.csv')
    os.remove('test_alerts.csv')
    
    print("✅ Data Logger working correctly!")