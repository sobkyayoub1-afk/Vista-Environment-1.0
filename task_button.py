import os
import subprocess
from PyQt6.QtWidgets import QPushButton, QWidget
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtSignal, QRect
from PyQt6.QtGui import QIcon, QPainter, QColor, QLinearGradient, QFont

class TaskButton(QPushButton):
    clicked_app = pyqtSignal(str)
    
    def __init__(self, app_name, app_path, icon_path=None, parent=None):
        super().__init__(parent)
        self.app_name = app_name
        self.app_path = app_path
        self.icon_path = icon_path
        self.is_active = False
        self.is_hovered = False
        
        self.setFixedSize(120, 40)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # Set up styling
        self.setStyleSheet("""
            QPushButton {
                border: none;
                background: transparent;
                color: white;
                text-align: left;
                padding-left: 8px;
                padding-right: 8px;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 11px;
                font-weight: 500;
            }
            QPushButton:hover {
                background: rgba(255, 255, 255, 0.1);
            }
        """)
        
        # Load icon
        self.load_icon()
        
        # Set text
        self.setText(self.app_name)
        
        # Set up animations
        self.hover_animation = QPropertyAnimation(self, b"geometry")
        self.hover_animation.setDuration(200)
        self.hover_animation.setEasingCurve(QEasingCurve.Type.OutQuad)
        
        self.glow_animation = QPropertyAnimation(self, b"styleSheet")
        self.glow_animation.setDuration(150)
        self.glow_animation.setEasingCurve(QEasingCurve.Type.OutQuad)
    
    def load_icon(self):
        """Load application icon"""
        if self.icon_path and os.path.exists(self.icon_path):
            self.setIcon(QIcon(self.icon_path))
            self.setIconSize(self.size() * 0.6)
        else:
            # Try to get icon from app bundle
            if self.app_path and os.path.exists(self.app_path):
                icon_path = os.path.join(self.app_path, "Contents", "Resources", "AppIcon.icns")
                if os.path.exists(icon_path):
                    self.setIcon(QIcon(icon_path))
                    self.setIconSize(self.size() * 0.6)
    
    def paintEvent(self, event):
        """Custom paint for Vista-style appearance"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Create gradient background
        gradient = QLinearGradient(0, 0, 0, self.height())
        
        if self.is_active:
            # Active state - brighter gradient
            gradient.setColorAt(0, QColor(100, 150, 255, 200))
            gradient.setColorAt(0.5, QColor(80, 120, 255, 180))
            gradient.setColorAt(1, QColor(60, 100, 255, 160))
        elif self.is_hovered:
            # Hover state - subtle glow
            gradient.setColorAt(0, QColor(255, 255, 255, 30))
            gradient.setColorAt(0.5, QColor(255, 255, 255, 20))
            gradient.setColorAt(1, QColor(255, 255, 255, 10))
        else:
            # Normal state - transparent
            gradient.setColorAt(0, QColor(255, 255, 255, 0))
            gradient.setColorAt(1, QColor(255, 255, 255, 0))
        
        # Draw rounded rectangle background
        painter.setBrush(gradient)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(2, 2, self.width() - 4, self.height() - 4, 6, 6)
        
        # Draw subtle border
        if self.is_active:
            painter.setPen(QColor(150, 200, 255, 100))
            painter.drawRoundedRect(2, 2, self.width() - 4, self.height() - 4, 6, 6)
        
        painter.end()
        
        # Call parent paint event for text and icon
        super().paintEvent(event)
    
    def enterEvent(self, event):
        """Handle mouse enter"""
        self.is_hovered = True
        self.update()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """Handle mouse leave"""
        self.is_hovered = False
        self.update()
        super().leaveEvent(event)
    
    def set_active(self, active):
        """Set active state"""
        self.is_active = active
        self.update()
    
    def mousePressEvent(self, event):
        """Handle mouse press"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked_app.emit(self.app_name)
        super().mousePressEvent(event)
    
    def launch_or_focus_app(self):
        """Launch application or bring to front"""
        try:
            # Try to focus existing window first using AppleScript
            script = f'''
            tell application "{self.app_name}"
                activate
                if not (frontmost) then
                    launch
                end if
            end tell
            '''
            subprocess.run(['osascript', '-e', script], check=False)
        except Exception:
            # Fallback to open command
            try:
                subprocess.run(['open', '-a', self.app_name], check=True)
            except subprocess.CalledProcessError:
                print(f"Failed to launch {self.app_name}")
