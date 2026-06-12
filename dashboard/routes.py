"""
Dashboard Routes - Minimal Working Version
"""

from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
import os
import sys
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import FLASK_HOST, FLASK_PORT, DATA_DIR
from app.data_logger import DataLogger

# Create Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'simple-vehicle-key'
socketio = SocketIO(app, cors_allowed_origins="*")

# Current vehicle data (updated by main.py)
current_vehicle = {
    'latitude': 12.9716,
    'longitude': 77.5946,
    'speed_kmh': 0,
    'is_inside_geofence': True,
    'status': 'WAITING',
    'alert': None,
    'timestamp': datetime.now().isoformat()
}

# Data logger for history
data_logger = DataLogger(
    os.path.join(DATA_DIR, 'location_history.csv'),
    os.path.join(DATA_DIR, 'alerts_log.csv')
)


# ==================== ROUTES ====================

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')


@app.route('/api/location')
def get_location():
    """Get current vehicle location"""
    return jsonify({
        'lat': current_vehicle['latitude'],
        'lon': current_vehicle['longitude'],
        'speed': current_vehicle['speed_kmh'],
        'inside': current_vehicle['is_inside_geofence'],
        'status': current_vehicle['status'],
        'alert': current_vehicle['alert'],
        'time': current_vehicle['timestamp']
    })


@app.route('/api/history')
def get_history():
    """Get location history"""
    limit = 30
    df = data_logger.get_location_history(limit=limit)
    
    if df.empty:
        return jsonify({'history': []})
    
    # Convert to simple list
    history = []
    for _, row in df.iterrows():
        history.append({
            'time': row['timestamp'][11:19] if len(row['timestamp']) > 10 else row['timestamp'],
            'lat': round(float(row['latitude']), 6),
            'lon': round(float(row['longitude']), 6),
            'speed': round(float(row['speed_kmh']), 1),
            'inside': str(row['is_inside_geofence']).lower() == 'true'
        })
    
    return jsonify({'history': history[-20:]})  # Last 20 records


@app.route('/api/alerts')
def get_alerts():
    """Get recent alerts"""
    df = data_logger.get_alerts(limit=20)
    
    if df.empty:
        return jsonify({'alerts': []})
    
    alerts = []
    for _, row in df.iterrows():
        alerts.append({
            'time': row['timestamp'][11:19] if len(row['timestamp']) > 10 else row['timestamp'],
            'type': row['alert_type'],
            'message': row['message'],
            'severity': row['severity']
        })
    
    return jsonify({'alerts': alerts[-10:]})  # Last 10 alerts


# ==================== SOCKET.IO ====================

@socketio.on('connect')
def handle_connect():
    """Client connected"""
    print('✓ Client connected to dashboard')
    emit('connected', {'status': 'ok'})


@socketio.on('get_update')
def handle_get_update():
    """Send current vehicle data"""
    emit('vehicle_update', current_vehicle)


def update_vehicle(data):
    """Called by main.py to update vehicle position"""
    global current_vehicle
    
    # Determine status
    if data.get('alert_type') and data.get('alert_type') != 'NONE':
        status = 'ALERT'
    elif not data.get('is_inside_geofence', True):
        status = 'OUTSIDE'
    elif data.get('speed_kmh', 0) > 0:
        status = 'MOVING'
    else:
        status = 'PARKED'
    
    current_vehicle = {
        'latitude': data.get('latitude'),
        'longitude': data.get('longitude'),
        'speed_kmh': data.get('speed_kmh', 0),
        'is_inside_geofence': data.get('is_inside_geofence', True),
        'status': status,
        'alert': data.get('alert_type') if data.get('alert_type') != 'NONE' else None,
        'timestamp': data.get('timestamp', datetime.now().isoformat())
    }
    
    # Broadcast to all connected clients
    socketio.emit('vehicle_update', current_vehicle)


def start_dashboard():
    """Start the dashboard server"""
    print(f"\n{'='*50}")
    print(f"🚗 IoT Vehicle Tracking Dashboard")
    print(f"🌐 http://{FLASK_HOST}:{FLASK_PORT}")
    print(f"{'='*50}\n")
    
    socketio.run(
        app,
        host=FLASK_HOST,
        port=FLASK_PORT,
        debug=False,
        use_reloader=False,
        allow_unsafe_werkzeug=True
    )


if __name__ == '__main__':
    start_dashboard()