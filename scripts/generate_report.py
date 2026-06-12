#!/usr/bin/env python3
"""
Report Generator - Creates PDF reports from vehicle tracking data
"""

import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import matplotlib.pyplot as plt
from config.settings import DATA_DIR, REPORTS_DIR


class ReportGenerator:
    """
    Generates PDF reports from vehicle tracking data
    """
    
    def __init__(self):
        self.data_dir = DATA_DIR
        self.reports_dir = REPORTS_DIR
        
    def load_data(self):
        """Load location and alert data"""
        location_file = os.path.join(self.data_dir, 'location_history.csv')
        alerts_file = os.path.join(self.data_dir, 'alerts_log.csv')
        
        self.location_df = pd.read_csv(location_file) if os.path.exists(location_file) else pd.DataFrame()
        self.alerts_df = pd.read_csv(alerts_file) if os.path.exists(alerts_file) else pd.DataFrame()
        
        print(f"Loaded {len(self.location_df)} location records")
        print(f"Loaded {len(self.alerts_df)} alert records")
        
    def create_speed_graph(self):
        """Create speed over time graph"""
        if self.location_df.empty:
            return None
            
        fig, ax = plt.subplots(figsize=(10, 4))
        
        # Convert timestamp to datetime
        self.location_df['datetime'] = pd.to_datetime(self.location_df['timestamp'])
        
        # Plot speed
        ax.plot(self.location_df['datetime'], self.location_df['speed_kmh'], 
                color='blue', linewidth=2, marker='o', markersize=3)
        
        # Add theft threshold line
        ax.axhline(y=5, color='red', linestyle='--', label='Theft Threshold (5 km/h)')
        
        ax.set_xlabel('Time')
        ax.set_ylabel('Speed (km/h)')
        ax.set_title('Vehicle Speed Over Time')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Rotate x-axis labels
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        # Save graph
        graph_path = os.path.join(self.reports_dir, 'speed_graph.png')
        plt.savefig(graph_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        return graph_path
    
    def create_route_map(self):
        """Create route visualization using matplotlib"""
        if self.location_df.empty:
            return None
            
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Plot the route
        ax.plot(self.location_df['longitude'], self.location_df['latitude'], 
                'b-', linewidth=2, alpha=0.7, label='Vehicle Route')
        
        # Mark start and end
        ax.plot(self.location_df['longitude'].iloc[0], self.location_df['latitude'].iloc[0], 
                'go', markersize=10, label='Start', markeredgecolor='black')
        ax.plot(self.location_df['longitude'].iloc[-1], self.location_df['latitude'].iloc[-1], 
                'ro', markersize=10, label='End', markeredgecolor='black')
        
        # Mark alerts
        if not self.alerts_df.empty:
            for idx, alert in self.alerts_df.iterrows():
                ax.plot(alert['longitude'], alert['latitude'], 
                       'rX', markersize=8, alpha=0.8)
        
        ax.set_xlabel('Longitude')
        ax.set_ylabel('Latitude')
        ax.set_title('Vehicle Route Map')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Set equal aspect ratio
        ax.set_aspect('equal')
        
        plt.tight_layout()
        
        # Save map
        map_path = os.path.join(self.reports_dir, 'route_map.png')
        plt.savefig(map_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        return map_path
    
    def generate_location_report(self, output_filename="location_report.pdf"):
        """Generate detailed location report PDF"""
        if self.location_df.empty:
            print("No location data available")
            return None
            
        output_path = os.path.join(self.reports_dir, output_filename)
        doc = SimpleDocTemplate(output_path, pagesize=landscape(letter))
        styles = getSampleStyleSheet()
        elements = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2c3e50'),
            alignment=TA_CENTER,
            spaceAfter=30
        )
        
        elements.append(Paragraph("IoT Vehicle Tracking System", title_style))
        elements.append(Paragraph(f"Location History Report", styles['Heading2']))
        elements.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        elements.append(Spacer(1, 20))
        
        # Summary statistics
        summary_style = ParagraphStyle('Summary', parent=styles['Normal'], fontSize=10)
        
        total_distance = self.calculate_total_distance()
        
        summary_data = [
            ['Metric', 'Value'],
            ['Total Records', str(len(self.location_df))],
            ['Start Time', self.location_df['timestamp'].iloc[0]],
            ['End Time', self.location_df['timestamp'].iloc[-1]],
            ['Max Speed', f"{self.location_df['speed_kmh'].max():.1f} km/h"],
            ['Average Speed', f"{self.location_df['speed_kmh'].mean():.1f} km/h"],
            ['Total Distance', f"{total_distance:.2f} km"],
            ['Total Alerts', str(len(self.alerts_df))],
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 3*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(Paragraph("Summary Statistics", styles['Heading3']))
        elements.append(Spacer(1, 10))
        elements.append(summary_table)
        elements.append(Spacer(1, 20))
        
        # Speed graph
        speed_graph = self.create_speed_graph()
        if speed_graph:
            elements.append(Paragraph("Speed Analysis", styles['Heading3']))
            elements.append(Spacer(1, 10))
            img = Image(speed_graph, width=7*inch, height=3*inch)
            elements.append(img)
            elements.append(Spacer(1, 20))
        
        # Route map
        route_map = self.create_route_map()
        if route_map:
            elements.append(Paragraph("Route Visualization", styles['Heading3']))
            elements.append(Spacer(1, 10))
            img = Image(route_map, width=7*inch, height=5*inch)
            elements.append(img)
            elements.append(Spacer(1, 20))
        
        # Alerts table
        if not self.alerts_df.empty:
            elements.append(Paragraph("Alert History", styles['Heading3']))
            elements.append(Spacer(1, 10))
            
            alert_data = [['Time', 'Type', 'Severity', 'Message']]
            for _, alert in self.alerts_df.tail(20).iterrows():
                alert_data.append([
                    alert['timestamp'][:19],
                    alert['alert_type'][:20],
                    alert['severity'],
                    alert['message'][:40] + '...' if len(alert['message']) > 40 else alert['message']
                ])
            
            alert_table = Table(alert_data, colWidths=[1.5*inch, 1.2*inch, 0.8*inch, 3.5*inch])
            alert_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
            ]))
            
            elements.append(alert_table)
        
        # Build PDF
        doc.build(elements)
        print(f"✅ Report generated: {output_path}")
        
        return output_path
    
    def calculate_total_distance(self):
        """Calculate total distance traveled"""
        if len(self.location_df) < 2:
            return 0
            
        from geopy.distance import geodesic
        
        total = 0
        for i in range(1, len(self.location_df)):
            prev = (self.location_df['latitude'].iloc[i-1], self.location_df['longitude'].iloc[i-1])
            curr = (self.location_df['latitude'].iloc[i], self.location_df['longitude'].iloc[i])
            total += geodesic(prev, curr).kilometers
            
        return total
    
    def generate_theft_report(self, output_filename="theft_summary.pdf"):
        """Generate theft incident report"""
        if self.alerts_df.empty:
            print("No theft alerts to report")
            return None
            
        output_path = os.path.join(self.reports_dir, output_filename)
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        styles = getSampleStyleSheet()
        elements = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#dc3545'),
            alignment=TA_CENTER,
            spaceAfter=30
        )
        
        elements.append(Paragraph("THEFT INCIDENT REPORT", title_style))
        elements.append(Spacer(1, 20))
        
        # Incident summary
        elements.append(Paragraph(f"Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        elements.append(Spacer(1, 10))
        
        # Alert summary
        alert_types = self.alerts_df['alert_type'].value_counts()
        
        elements.append(Paragraph("Alert Summary", styles['Heading2']))
        elements.append(Spacer(1, 10))
        
        summary_data = [['Alert Type', 'Count']]
        for alert_type, count in alert_types.items():
            summary_data.append([alert_type, str(count)])
        
        summary_table = Table(summary_data, colWidths=[3*inch, 1*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(summary_table)
        elements.append(Spacer(1, 20))
        
        # Detailed alerts
        elements.append(Paragraph("Detailed Alert Log", styles['Heading2']))
        elements.append(Spacer(1, 10))
        
        for idx, alert in self.alerts_df.iterrows():
            alert_text = f"<b>{alert['timestamp']}</b><br/>"
            alert_text += f"Type: {alert['alert_type']}<br/>"
            alert_text += f"Severity: {alert['severity']}<br/>"
            alert_text += f"Message: {alert['message']}<br/>"
            alert_text += f"Location: ({alert['latitude']:.6f}, {alert['longitude']:.6f})"
            
            elements.append(Paragraph(alert_text, styles['Normal']))
            elements.append(Spacer(1, 10))
        
        # Build PDF
        doc.build(elements)
        print(f"✅ Theft report generated: {output_path}")
        
        return output_path


def main():
    """Main entry point"""
    print("\n" + "=" * 50)
    print("📊 REPORT GENERATOR")
    print("=" * 50)
    
    generator = ReportGenerator()
    generator.load_data()
    
    if generator.location_df.empty:
        print("\n⚠️ No data available. Please run a simulation first.")
        print("   Run: python simulation/scenario_runner.py")
        return
    
    print("\nSelect report type:")
    print("1. Location History Report")
    print("2. Theft Incident Report")
    print("3. Both Reports")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    if choice == '1':
        generator.generate_location_report()
    elif choice == '2':
        generator.generate_theft_report()
    elif choice == '3':
        generator.generate_location_report()
        generator.generate_theft_report()
    else:
        print("Invalid choice")
    
    print(f"\n✅ Reports saved to: {REPORTS_DIR}")


if __name__ == "__main__":
    main()