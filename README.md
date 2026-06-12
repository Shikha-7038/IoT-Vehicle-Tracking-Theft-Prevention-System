# 🚗 IoT Vehicle Tracking & Theft Prevention System

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.3+-green.svg)](https://flask.palletsprojects.com)
[![IoT](https://img.shields.io/badge/IoT-Ready-orange.svg)](https://github.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📌 Overview

An **industry-oriented IoT project** that simulates real-time vehicle tracking, geofencing, and theft detection. This system demonstrates how modern logistics and fleet management companies monitor their vehicles and prevent theft - all without requiring physical hardware!

### 🎯 Key Features

| Feature | Description |
|---------|-------------|
| 🚗 **Real-time GPS Simulation** | Vehicle moves realistically without hardware |
| 🛡️ **Geofencing** | Virtual safe zones with automatic breach detection |
| 🚨 **Theft Detection** | Multiple algorithms to detect unauthorized movement |
| 📊 **Live Dashboard** | Interactive map with real-time vehicle position |
| 📜 **Location History** | Complete CSV logging with export capability |
| 📸 **Image Generation** | Route maps, speed graphs, and analysis charts |
| 📄 **PDF Reports** | Professional reports for documentation |

---

## 🎯 Problem Statement

**Vehicle theft is a growing concern worldwide.** Traditional security systems lack:
- ❌ Real-time tracking capabilities
- ❌ Remote monitoring features
- ❌ Automatic alert systems
- ❌ Location history analysis

**This project solves these problems by providing:**
- ✅ Live vehicle location tracking
- ✅ Automatic theft detection algorithms
- ✅ Geofence-based instant alerts
- ✅ Complete location history with CSV export
- ✅ Visual route maps and speed analysis

---

## 🏗️ System Architecture
```
┌─────────────────────────────────────────────────────────────────────┐
│ SYSTEM ARCHITECTURE │
├─────────────────────────────────────────────────────────────────────┤
│ │
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ │
│ │ GPS Simulator │───▶│ Geofence │───▶│ Theft │ │
│ │ (main.py) │ │ Engine │ │ Detector │ │
│ └──────────────┘ └──────────────┘ └──────────────┘ │
│ │ │ │ │
│ ▼ ▼ ▼ │
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ │
│ │ Data Logger │ │ Alert Manager│ │ CSV Storage │ │
│ │ (CSV Files) │ │ (Console) │ │ (History) │ │
│ └──────────────┘ └──────────────┘ └──────────────┘ │
│ │ │ │
│ └────────────┬──────┘ │
│ ▼ │
│ ┌──────────────┐ │
│ │ Dashboard │ │
│ │ (Flask + │ │
│ │ WebSocket) │ │
│ └──────────────┘ │
│ │ │
│ ▼ │
│ ┌──────────────┐ │
│ │ Browser │ │
│ │ Map View │ │
│ └──────────────┘ │
│ │
└─────────────────────────────────────────────────────────────────────┘
```
---

## 💼 Industry Relevance

This project mirrors real-world solutions used by major companies:

| Company | Application |
|---------|-------------|
| **Uber / Ola / Rapido** | Real-time driver tracking, ETA calculation |
| **Amazon / Flipkart** | Delivery fleet monitoring, route optimization |
| **School Buses** | Student safety, route tracking, parent alerts |
| **Logistics Companies** | Fleet management, theft prevention |
| **Personal Vehicles** | Anti-theft systems, location tracking |

### Business Value
- 📉 **Reduces theft losses by up to 80%**
- 💰 **Decreases fuel consumption by 15-25%**
- ⏱️ **Improves fleet efficiency by 30%**
- 📊 **Provides actionable analytics for decision making**

---

## 🛠️ Tech Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Language** | Python 3.8+ | Core logic and simulation |
| **Web Framework** | Flask + SocketIO | Real-time dashboard |
| **Maps** | Leaflet.js + Folium | Interactive map visualization |
| **Data Processing** | Pandas | CSV handling and analysis |
| **Visualization** | Matplotlib | Graph and chart generation |
| **Geospatial** | Geopy | Distance calculations |
| **Reports** | ReportLab | PDF generation |

---

## 📁 Project Structure
```
IoT-Vehicle-Tracking-Theft-Prevention-System/
│
├── app/ # Core application logic
│ ├── main.py # Main entry point
│ ├── gps_simulator.py # GPS coordinate simulation
│ ├── geofence_engine.py # Geofence boundary checking
│ ├── theft_detector.py # Theft detection algorithms
│ ├── data_logger.py # CSV logging
│ └── alert_manager.py # Alert handling
│
├── dashboard/ # Web dashboard
│ ├── routes.py # Flask routes and SocketIO
│ └── templates/
│ └── index.html # Dashboard UI
│
├── config/ # Configuration files
│ ├── settings.py # System settings
│ ├── geofence_coords.json # Geofence boundaries
│ └── alert_config.json # Alert thresholds
│
├── scripts/ # Utility scripts
│ ├── generate_images.py # Image generation
│ └── generate_report.py # PDF report generation
│
├── data/ # Auto-generated CSV files
│ ├── location_history.csv # All GPS coordinates
│ └── alerts_log.csv # All triggered alerts
│
├── outputs/ # Generated outputs
│ ├── maps/ # Route maps (PNG + HTML)
│ ├── graphs/ # Speed charts and analysis
│ └── reports/ # PDF reports
│
├── tests/ # Unit tests
├── requirements.txt # Python dependencies
└── README.md # This file
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Git (optional, for cloning)

### Step 1: Clone or Download
```bash
git clone https://github.com/yourusername/IoT-Vehicle-Tracking-Theft-Prevention-System.git
cd IoT-Vehicle-Tracking-Theft-Prevention-System

Step 2: Create Virtual Environment
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate

Step 3: Install Dependencies
pip install -r requirements.txt

Step 4: Run the Application
# Terminal 1 - Start Dashboard
python dashboard/routes.py

# Terminal 2 - Start Simulation
python app/main.py

Step 5: Open Dashboard
Open your browser and go to: http://localhost:5000
```

## 🔧 Troubleshooting
Common Issues and Solutions
| Issue | Solution |
| ----- | -------- |
| Dashboard not loading | Make sure dashboard is running: python dashboard/routes.py |
| No vehicle movement | Run simulation: python app/main.py → Choose option 1 |
| Port 5000 in use | Change port in config/settings.py |
| Map not showing | Check internet connection (map tiles load from CDN) |
| CSV files empty | Run simulation for longer duration (60+ seconds) |
| Import errors | Activate virtual environment first |

# Port Already in Use (Windows)
# Find process using port 5000
netstat -ano | findstr :5000

# Kill the process (replace PID with actual number)
taskkill /PID 12345 /F

## 🔮 Future Improvements
- 📱 Mobile App Integration - React Native / Flutter app
- 📧 Email/SMS Alerts - Twilio integration for real notifications
- 🛠️ Real Hardware Support - ESP32 + GPS module integration
- 🤖 Machine Learning - Anomaly detection for unusual patterns
- 📊 Advanced Analytics - Route optimization, fuel efficiency
- 👥 Multi-vehicle Support - Fleet management dashboard
- 🔔 Push Notifications - Real-time mobile alerts