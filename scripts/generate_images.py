"""
Image Generator for IoT Vehicle Tracking System
Generates route maps, speed graphs, and geofence visualizations
"""

import sys
import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from datetime import datetime
import folium
from geopy.distance import geodesic

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import DATA_DIR, OUTPUTS_DIR, MAPS_DIR, REPORTS_DIR

# Set matplotlib style for better looking graphs
plt.style.use('seaborn-v0_8-darkgrid')
plt.rcParams['font.size'] = 10
plt.rcParams['figure.figsize'] = (12, 8)


class ImageGenerator:
    """
    Generates images from vehicle tracking data
    """
    
    def __init__(self):
        self.data_dir = DATA_DIR
        self.outputs_dir = OUTPUTS_DIR
        self.maps_dir = MAPS_DIR
        self.reports_dir = REPORTS_DIR
        
        # Create directories if they don't exist
        os.makedirs(self.maps_dir, exist_ok=True)
        os.makedirs(self.reports_dir, exist_ok=True)
        os.makedirs(os.path.join(self.outputs_dir, 'graphs'), exist_ok=True)
        
        self.location_file = os.path.join(self.data_dir, 'location_history.csv')
        self.alerts_file = os.path.join(self.data_dir, 'alerts_log.csv')
        
    def load_data(self):
        """Load CSV data"""
        if os.path.exists(self.location_file):
            self.df = pd.read_csv(self.location_file)
            self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
            print(f"✅ Loaded {len(self.df)} location records")
        else:
            self.df = pd.DataFrame()
            print("⚠️ No location data found. Run simulation first!")
            
        if os.path.exists(self.alerts_file):
            self.alerts_df = pd.read_csv(self.alerts_file)
            self.alerts_df['timestamp'] = pd.to_datetime(self.alerts_df['timestamp'])
            print(f"✅ Loaded {len(self.alerts_df)} alert records")
        else:
            self.alerts_df = pd.DataFrame()
    
    def generate_route_map_static(self, output_name="route_map.png"):
        """
        Generate static route map using matplotlib
        Shows vehicle path on a plot
        """
        if self.df.empty:
            print("❌ No data to generate route map")
            return None
            
        fig, ax = plt.subplots(figsize=(12, 10))
        
        # Plot the route
        ax.plot(self.df['longitude'], self.df['latitude'], 
                'b-', linewidth=2, alpha=0.7, label='Vehicle Route', marker='o', markersize=3)
        
        # Mark start point (green)
        ax.plot(self.df['longitude'].iloc[0], self.df['latitude'].iloc[0], 
                'go', markersize=12, label='Start', markeredgecolor='black', markeredgewidth=2)
        
        # Mark end point (red)
        ax.plot(self.df['longitude'].iloc[-1], self.df['latitude'].iloc[-1], 
                'ro', markersize=12, label='End', markeredgecolor='black', markeredgewidth=2)
        
        # Mark alerts if any
        if not self.alerts_df.empty:
            alert_lats = []
            alert_lons = []
            for _, alert in self.alerts_df.iterrows():
                # Find closest location in route
                for _, loc in self.df.iterrows():
                    dist = ((loc['latitude'] - alert['latitude'])**2 + 
                           (loc['longitude'] - alert['longitude'])**2)**0.5
                    if dist < 0.001:  # Within ~100 meters
                        alert_lats.append(loc['latitude'])
                        alert_lons.append(loc['longitude'])
                        break
            
            if alert_lats:
                ax.scatter(alert_lons, alert_lats, c='red', s=100, 
                          marker='X', zorder=5, label='Alerts', edgecolors='black')
        
        # Add labels and title
        ax.set_xlabel('Longitude', fontsize=12)
        ax.set_ylabel('Latitude', fontsize=12)
        ax.set_title('Vehicle Route Map', fontsize=16, fontweight='bold')
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)
        ax.set_aspect('equal')
        
        # Add timestamp
        fig.text(0.99, 0.01, f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', 
                ha='right', fontsize=8, color='gray')
        
        # Save image
        output_path = os.path.join(self.maps_dir, output_name)
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Route map saved: {output_path}")
        return output_path
    
    def generate_speed_graph(self, output_name="speed_graph.png"):
        """
        Generate speed over time graph
        """
        if self.df.empty:
            print("❌ No data to generate speed graph")
            return None
            
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Plot speed
        ax.plot(self.df['timestamp'], self.df['speed_kmh'], 
                'b-', linewidth=2, label='Speed', marker='o', markersize=4, alpha=0.8)
        
        # Add theft threshold line
        ax.axhline(y=5, color='red', linestyle='--', linewidth=2, 
                  label='Theft Threshold (5 km/h)', alpha=0.7)
        
        # Mark alerts on graph
        if not self.alerts_df.empty:
            for _, alert in self.alerts_df.iterrows():
                # Find closest timestamp in location data
                closest_loc = self.df.iloc[(self.df['timestamp'] - alert['timestamp']).abs().argmin()]
                ax.scatter(closest_loc['timestamp'], closest_loc['speed_kmh'], 
                          c='red', s=100, marker='X', zorder=5, edgecolors='black')
        
        # Labels and title
        ax.set_xlabel('Time', fontsize=12)
        ax.set_ylabel('Speed (km/h)', fontsize=12)
        ax.set_title('Vehicle Speed Over Time', fontsize=16, fontweight='bold')
        ax.legend(loc='upper right', fontsize=10)
        ax.grid(True, alpha=0.3)
        
        # Rotate x-axis labels for better readability
        plt.xticks(rotation=45, ha='right')
        
        # Add timestamp
        fig.text(0.99, 0.01, f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', 
                ha='right', fontsize=8, color='gray')
        
        # Save image
        output_path = os.path.join(self.outputs_dir, 'graphs', output_name)
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Speed graph saved: {output_path}")
        return output_path
    
    def generate_geofence_visualization(self, output_name="geofence_visualization.png"):
        """
        Generate geofence breach visualization
        Shows points inside vs outside geofence
        """
        if self.df.empty:
            print("❌ No data to generate geofence visualization")
            return None
            
        # Load geofence config
        import json
        config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                   'config', 'geofence_coords.json')
        
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                config = json.load(f)
            center_lat = config['center_latitude']
            center_lon = config['center_longitude']
            radius = config['radius_meters']
        else:
            center_lat = 12.9716
            center_lon = 77.5946
            radius = 500
        
        fig, ax = plt.subplots(figsize=(10, 10))
        
        # Separate inside and outside points
        inside = self.df[self.df['is_inside_geofence'] == True]
        outside = self.df[self.df['is_inside_geofence'] == False]
        
        # Plot points
        if not inside.empty:
            ax.scatter(inside['longitude'], inside['latitude'], 
                      c='green', s=30, alpha=0.6, label=f'Inside Geofence ({len(inside)} points)')
        
        if not outside.empty:
            ax.scatter(outside['longitude'], outside['latitude'], 
                      c='red', s=30, alpha=0.6, label=f'Outside Geofence ({len(outside)} points)')
        
        # Draw geofence circle
        circle = patches.Circle((center_lon, center_lat), radius/111000,  # Convert meters to degrees approx
                                fill=False, edgecolor='blue', linewidth=2, 
                                linestyle='--', label=f'Geofence (Radius: {radius}m)')
        ax.add_patch(circle)
        
        # Mark center
        ax.plot(center_lon, center_lat, 'b*', markersize=15, label='Geofence Center')
        
        # Labels and title
        ax.set_xlabel('Longitude', fontsize=12)
        ax.set_ylabel('Latitude', fontsize=12)
        ax.set_title('Geofence Analysis', fontsize=16, fontweight='bold')
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)
        ax.set_aspect('equal')
        
        # Add stats text
        stats_text = f"Total Points: {len(self.df)}\n"
        stats_text += f"Inside: {len(inside)} ({len(inside)/len(self.df)*100:.1f}%)\n"
        stats_text += f"Outside: {len(outside)} ({len(outside)/len(self.df)*100:.1f}%)\n"
        stats_text += f"Alerts: {len(self.alerts_df)}"
        
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, 
               fontsize=10, verticalalignment='top',
               bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        # Add timestamp
        fig.text(0.99, 0.01, f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', 
                ha='right', fontsize=8, color='gray')
        
        # Save image
        output_path = os.path.join(self.outputs_dir, 'graphs', output_name)
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Geofence visualization saved: {output_path}")
        return output_path
    
    def generate_interactive_map(self, output_name="interactive_route.html"):
        """
        Generate interactive map using Folium
        This creates an HTML file with clickable map
        """
        if self.df.empty:
            print("❌ No data to generate interactive map")
            return None
            
        # Get center from first point
        center_lat = self.df['latitude'].iloc[0]
        center_lon = self.df['longitude'].iloc[0]
        
        # Create map
        m = folium.Map(location=[center_lat, center_lon], zoom_start=14, tiles='CartoDB positron')
        
        # Add route line
        route_points = list(zip(self.df['latitude'], self.df['longitude']))
        folium.PolyLine(route_points, color='blue', weight=3, opacity=0.8, 
                       popup='Vehicle Route').add_to(m)
        
        # Add start marker
        folium.Marker(
            [self.df['latitude'].iloc[0], self.df['longitude'].iloc[0]],
            popup='🚗 Start Point',
            icon=folium.Icon(color='green', icon='play', prefix='fa')
        ).add_to(m)
        
        # Add end marker
        folium.Marker(
            [self.df['latitude'].iloc[-1], self.df['longitude'].iloc[-1]],
            popup='🏁 End Point',
            icon=folium.Icon(color='red', icon='flag', prefix='fa')
        ).add_to(m)
        
        # Add alert markers
        if not self.alerts_df.empty:
            for _, alert in self.alerts_df.iterrows():
                # Find closest location
                closest_loc = self.df.iloc[(self.df['timestamp'] - alert['timestamp']).abs().argmin()]
                folium.Marker(
                    [closest_loc['latitude'], closest_loc['longitude']],
                    popup=f"🚨 Alert: {alert['alert_type']}<br>{alert['message']}<br>Time: {alert['timestamp']}",
                    icon=folium.Icon(color='red', icon='exclamation-triangle', prefix='fa')
                ).add_to(m)
        
        # Add all points with popups
        for idx, row in self.df.iterrows():
            folium.CircleMarker(
                [row['latitude'], row['longitude']],
                radius=3,
                popup=f"Time: {row['timestamp']}<br>Speed: {row['speed_kmh']} km/h",
                color='green' if row['is_inside_geofence'] else 'red',
                fill=True
            ).add_to(m)
        
        # Load geofence
        import json
        config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                   'config', 'geofence_coords.json')
        
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                config = json.load(f)
            folium.Circle(
                [config['center_latitude'], config['center_longitude']],
                radius=config['radius_meters'],
                color='blue',
                fill=True,
                fill_opacity=0.1,
                popup=f"Geofence: {config['name']}<br>Radius: {config['radius_meters']}m"
            ).add_to(m)
        
        # Save map
        output_path = os.path.join(self.maps_dir, output_name)
        m.save(output_path)
        
        print(f"✅ Interactive map saved: {output_path}")
        return output_path
    
    def generate_summary_dashboard(self, output_name="summary_dashboard.png"):
        """
        Generate a summary dashboard with multiple subplots
        """
        if self.df.empty:
            print("❌ No data to generate summary dashboard")
            return None
            
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # Plot 1: Speed over time
        ax1 = axes[0, 0]
        ax1.plot(self.df['timestamp'], self.df['speed_kmh'], 'b-', linewidth=2)
        ax1.axhline(y=5, color='r', linestyle='--', label='Theft Threshold')
        ax1.set_xlabel('Time')
        ax1.set_ylabel('Speed (km/h)')
        ax1.set_title('Speed Over Time')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45)
        
        # Plot 2: Inside vs Outside pie chart
        ax2 = axes[0, 1]
        inside_count = len(self.df[self.df['is_inside_geofence'] == True])
        outside_count = len(self.df[self.df['is_inside_geofence'] == False])
        ax2.pie([inside_count, outside_count], labels=[f'Inside ({inside_count})', f'Outside ({outside_count})'],
               colors=['green', 'red'], autopct='%1.1f%%', startangle=90)
        ax2.set_title('Geofence Status Distribution')
        
        # Plot 3: Alert types bar chart
        ax3 = axes[1, 0]
        if not self.alerts_df.empty:
            alert_counts = self.alerts_df['alert_type'].value_counts()
            ax3.bar(alert_counts.index, alert_counts.values, color='red', alpha=0.7)
            ax3.set_xlabel('Alert Type')
            ax3.set_ylabel('Count')
            ax3.set_title('Alert Distribution')
            plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45)
        else:
            ax3.text(0.5, 0.5, 'No Alerts Recorded', ha='center', va='center', transform=ax3.transAxes)
            ax3.set_title('Alert Distribution')
        
        # Plot 4: Speed distribution histogram
        ax4 = axes[1, 1]
        ax4.hist(self.df['speed_kmh'], bins=20, color='blue', alpha=0.7, edgecolor='black')
        ax4.set_xlabel('Speed (km/h)')
        ax4.set_ylabel('Frequency')
        ax4.set_title('Speed Distribution')
        ax4.axvline(x=self.df['speed_kmh'].mean(), color='red', linestyle='--', 
                   label=f"Mean: {self.df['speed_kmh'].mean():.1f} km/h")
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        # Add main title
        fig.suptitle('IoT Vehicle Tracking System - Summary Dashboard', fontsize=16, fontweight='bold', y=0.98)
        
        # Add stats text at bottom
        total_distance = self.calculate_total_distance()
        stats_text = f"Total Records: {len(self.df)} | "
        stats_text += f"Total Distance: {total_distance:.2f} km | "
        stats_text += f"Max Speed: {self.df['speed_kmh'].max():.1f} km/h | "
        stats_text += f"Avg Speed: {self.df['speed_kmh'].mean():.1f} km/h | "
        stats_text += f"Total Alerts: {len(self.alerts_df)}"
        
        fig.text(0.5, 0.02, stats_text, ha='center', fontsize=10, 
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        # Add timestamp
        fig.text(0.99, 0.01, f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', 
                ha='right', fontsize=8, color='gray')
        
        # Save image
        output_path = os.path.join(self.outputs_dir, 'graphs', output_name)
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Summary dashboard saved: {output_path}")
        return output_path
    
    def calculate_total_distance(self):
        """Calculate total distance traveled"""
        if len(self.df) < 2:
            return 0
            
        total = 0
        for i in range(1, len(self.df)):
            prev = (self.df['latitude'].iloc[i-1], self.df['longitude'].iloc[i-1])
            curr = (self.df['latitude'].iloc[i], self.df['longitude'].iloc[i])
            total += geodesic(prev, curr).kilometers
            
        return total
    
    def generate_all(self):
        """Generate all images"""
        print("\n" + "="*60)
        print("📸 GENERATING ALL IMAGES")
        print("="*60)
        
        self.load_data()
        
        if self.df.empty:
            print("\n❌ No data found! Please run simulation first:")
            print("   python app/main.py")
            print("   Choose option 1 or 2 to generate data\n")
            return
        
        print("\n📊 Generating images...\n")
        
        # Generate all images
        self.generate_route_map_static()
        self.generate_speed_graph()
        self.generate_geofence_visualization()
        self.generate_interactive_map()
        self.generate_summary_dashboard()
        
        print("\n" + "="*60)
        print("✅ ALL IMAGES GENERATED SUCCESSFULLY!")
        print("="*60)
        print(f"\n📁 Images saved in:")
        print(f"   - Static maps: {self.maps_dir}")
        print(f"   - Graphs: {self.outputs_dir}/graphs/")
        print(f"   - Interactive map: {self.maps_dir}/interactive_route.html")
        print("\n💡 Open interactive_route.html in your browser to explore!\n")


def main():
    """Main function"""
    generator = ImageGenerator()
    
    print("\n" + "="*60)
    print("📸 IoT VEHICLE TRACKING - IMAGE GENERATOR")
    print("="*60)
    print("\nOptions:")
    print("1. Generate all images")
    print("2. Generate route map only")
    print("3. Generate speed graph only")
    print("4. Generate interactive map (HTML)")
    print("5. Generate summary dashboard")
    
    choice = input("\nEnter choice (1-5): ").strip()
    
    generator.load_data()
    
    if generator.df.empty:
        print("\n❌ No data found! Please run simulation first.")
        return
    
    if choice == '1':
        generator.generate_all()
    elif choice == '2':
        generator.generate_route_map_static()
    elif choice == '3':
        generator.generate_speed_graph()
    elif choice == '4':
        generator.generate_interactive_map()
    elif choice == '5':
        generator.generate_summary_dashboard()
    else:
        print("Invalid choice")


if __name__ == "__main__":
    main()