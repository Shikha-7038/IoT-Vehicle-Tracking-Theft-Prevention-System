"""
Configuration settings for the IoT Vehicle Tracking System
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ==================== GPS SIMULATION SETTINGS ====================
# Default center location (Bangalore, India - can change to your city)
DEFAULT_LATITUDE = 12.9716
DEFAULT_LONGITUDE = 77.5946

# Update interval in seconds (how often GPS sends data)
GPS_UPDATE_INTERVAL = 2

# Movement speed in km/h for normal driving
NORMAL_DRIVING_SPEED = 40

# Movement speed in km/h for theft scenario
THEFT_DRIVING_SPEED = 80

# ==================== GEOFENCE SETTINGS ====================
# Geofence radius in meters (safe zone around center)
GEOFENCE_RADIUS_METERS = 500

# ==================== THEFT DETECTION SETTINGS ====================
# Speed threshold for theft detection (km/h)
THEFT_SPEED_THRESHOLD = 5

# Movement distance threshold for theft (meters)
THEFT_DISTANCE_THRESHOLD = 100

# Time threshold for unauthorized movement (seconds)
UNAUTHORIZED_MOVEMENT_TIME = 30

# ==================== DASHBOARD SETTINGS ====================
# Flask server settings
FLASK_HOST = '127.0.0.1'
FLASK_PORT = 5000
FLASK_DEBUG = True

# ==================== FILE PATHS ====================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
OUTPUTS_DIR = os.path.join(BASE_DIR, 'outputs')
REPORTS_DIR = os.path.join(OUTPUTS_DIR, 'reports')
MAPS_DIR = os.path.join(OUTPUTS_DIR, 'maps')

# Create directories if they don't exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)
os.makedirs(MAPS_DIR, exist_ok=True)

# CSV file paths
LOCATION_HISTORY_CSV = os.path.join(DATA_DIR, 'location_history.csv')
ALERTS_LOG_CSV = os.path.join(DATA_DIR, 'alerts_log.csv')
GEOFENCE_CONFIG_FILE = os.path.join(BASE_DIR, 'config', 'geofence_coords.json')
ALERT_CONFIG_FILE = os.path.join(BASE_DIR, 'config', 'alert_config.json')

# ==================== ALERT SETTINGS ====================
ENABLE_SOUND_ALERTS = True
ENABLE_CONSOLE_ALERTS = True
ENABLE_FILE_LOGGING = True