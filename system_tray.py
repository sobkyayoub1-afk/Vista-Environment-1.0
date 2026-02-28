import os
import subprocess
from datetime import datetime
from PyQt6.QtWidgets import QWidget, QLabel, QHBoxLayout, QVBoxLayout, QFrame
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QPainter, QColor, QLinearGradient

class SystemTray(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(200, 40)
        self.setStyleSheet("background: transparent;")
        
        # Create layout
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(8, 4, 8, 4)
        self.layout.setSpacing(8)
        
        # Create clock widget
        self.clock_label = QLabel()
        self.clock_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.clock_label.setStyleSheet("""
            QLabel {
                color: white;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 11px;
                font-weight: 500;
                background: transparent;
            }
        """)
        
        # Create system tray area (placeholder for system icons)
        self.tray_area = QWidget()
        self.tray_layout = QHBoxLayout(self.tray_area)
        self.tray_layout.setContentsMargins(0, 0, 0, 0)
        self.tray_layout.setSpacing(4)
        
        # Add some placeholder system tray icons
        self.create_system_icons()
        
        # Add to main layout
        self.layout.addWidget(self.tray_area)
        self.layout.addWidget(self.clock_label)
        
        # Set up timer for clock updates
        self.clock_timer = QTimer()
        self.clock_timer.timeout.connect(self.update_clock)
        self.clock_timer.start(1000)  # Update every second
        
        # Initialize clock
        self.update_clock()
    
    def create_system_icons(self):
        """Create placeholder system tray icons"""
        # In a real implementation, these would be actual system tray items
        # For now, we'll create some basic indicators
        
        # WiFi indicator
        wifi_icon = QLabel("📶")
        wifi_icon.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 14px;
                background: transparent;
            }
        """)
        wifi_icon.setToolTip("WiFi Connected")
        self.tray_layout.addWidget(wifi_icon)
        
        # Battery indicator
        battery_icon = QLabel("🔋")
        battery_icon.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 14px;
                background: transparent;
            }
        """)
        battery_icon.setToolTip("Battery Status")
        self.tray_layout.addWidget(battery_icon)
        
        # Volume indicator
        volume_icon = QLabel("🔊")
        volume_icon.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 14px;
                background: transparent;
            }
        """)
        volume_icon.setToolTip("Volume")
        self.tray_layout.addWidget(volume_icon)
    
    def update_clock(self):
        """Update the clock display"""
        current_time = datetime.now()
        
        # Format time in 12-hour format with AM/PM
        time_str = current_time.strftime("%I:%M %p")
        
        # Remove leading zero from hour
        if time_str.startswith('0'):
            time_str = time_str[1:]
        
        self.clock_label.setText(time_str)
    
    def paintEvent(self, event):
        """Custom paint for Vista-style appearance"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Create subtle gradient background
        gradient = QLinearGradient(0, 0, self.width(), 0)
        gradient.setColorAt(0, QColor(0, 0, 0, 100))
        gradient.setColorAt(0.5, QColor(0, 0, 0, 50))
        gradient.setColorAt(1, QColor(0, 0, 0, 100))
        
        # Draw rounded rectangle background
        painter.setBrush(gradient)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(2, 2, self.width() - 4, self.height() - 4, 6, 6)
        
        # Draw subtle border
        painter.setPen(QColor(255, 255, 255, 30))
        painter.drawRoundedRect(2, 2, self.width() - 4, self.height() - 4, 6, 6)
        
        painter.end()
        
        # Call parent paint event
        super().paintEvent(event)

class StartOrb(QLabel):
    clicked = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(48, 48)
        
        # Get the correct path for resources in app bundle
        import os
        import sys
        
        if getattr(sys, 'frozen', False):
            # Running as bundled app - need to go up from MacOS to Resources
            base_path = os.path.dirname(os.path.dirname(sys.executable))  # Go up from MacOS to app root
            resources_path = os.path.join(base_path, 'Resources', 'vista_environment', 'assets')
        else:
            # Running as script
            resources_path = os.path.join(os.path.dirname(__file__), 'assets')
        
        # Try to load Windows Vista Start Orb icon (PNG)
        icon_path = os.path.join(resources_path, 'start_orb_icon.png')
        
        print(f"Looking for Start Orb icon in: {resources_path}")
        
        if os.path.exists(icon_path):
            # Use actual PNG icon if available
            from PyQt6.QtGui import QPixmap
            pixmap = QPixmap(icon_path)
            if not pixmap.isNull():
                self.setPixmap(pixmap.scaled(48, 48, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            else:
                self.setText("⊞")  # Fallback to emoji
        else:
            # Fallback to styled text
            self.setText("⊞")
        
        self.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(0, 100, 200, 255),
                    stop:0.5 rgba(0, 80, 180, 255),
                    stop:1 rgba(0, 60, 160, 255));
                border: 2px solid rgba(255, 255, 255, 100);
                border-radius: 24px;
                color: white;
                font-size: 20px;
                font-weight: bold;
            }
            QLabel:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(0, 120, 220, 255),
                    stop:0.5 rgba(0, 100, 200, 255),
                    stop:1 rgba(0, 80, 180, 255));
                border: 2px solid rgba(255, 255, 255, 150);
            }
        """)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
    
    def mousePressEvent(self, event):
        """Handle mouse press"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)
