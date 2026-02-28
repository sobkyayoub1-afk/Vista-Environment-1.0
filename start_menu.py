import os
import subprocess
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QListWidget, QListWidgetItem, QScrollArea, QLabel, QFrame
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QLinearGradient, QFont, QIcon, QPixmap
from config import Config

class StartMenu(QWidget):
    app_launched = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = Config()
        self.apps = []
        self.filtered_apps = []
        
        # Set window flags
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        
        # Set initial size and hide
        self.setFixedSize(400, 500)
        self.hide()
        
        # Setup UI
        self.setup_ui()
        
        # Load applications
        self.load_applications()
        
        # Setup animations
        self.slide_animation = QPropertyAnimation(self, b"geometry")
        self.slide_animation.setDuration(300)
        self.slide_animation.setEasingCurve(QEasingCurve.Type.OutQuad)
        
        self.fade_animation = QPropertyAnimation(self, b"windowOpacity")
        self.fade_animation.setDuration(200)
        self.fade_animation.setEasingCurve(QEasingCurve.Type.OutQuad)
    
    def setup_ui(self):
        """Setup the start menu UI"""
        # Main layout
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)
        
        # Search bar
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Search programs and files...")
        self.search_bar.setStyleSheet("""
            QLineEdit {
                background: rgba(255, 255, 255, 20);
                border: 1px solid rgba(255, 255, 255, 100);
                border-radius: 4px;
                padding: 8px 12px;
                color: white;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 12px;
                margin: 8px;
            }
            QLineEdit:focus {
                background: rgba(255, 255, 255, 30);
                border: 1px solid rgba(255, 255, 255, 150);
            }
        """)
        self.search_bar.textChanged.connect(self.filter_apps)
        self.layout.addWidget(self.search_bar)
        
        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 50);
                height: 1px;
                margin: 0 8px;
            }
        """)
        self.layout.addWidget(separator)
        
        # Apps list
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background: rgba(255, 255, 255, 20);
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255, 255, 255, 60);
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: rgba(255, 255, 255, 80);
            }
        """)
        
        self.apps_list = QListWidget()
        self.apps_list.setStyleSheet("""
            QListWidget {
                background: transparent;
                border: none;
                outline: none;
                color: white;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 12px;
            }
            QListWidget::item {
                background: transparent;
                border: none;
                padding: 8px;
                border-radius: 4px;
                margin: 2px 8px;
            }
            QListWidget::item:hover {
                background: rgba(255, 255, 255, 20);
            }
            QListWidget::item:selected {
                background: rgba(100, 150, 255, 40);
            }
        """)
        self.apps_list.itemClicked.connect(self.launch_app)
        self.apps_list.itemDoubleClicked.connect(self.launch_app)
        
        self.scroll_area.setWidget(self.apps_list)
        self.layout.addWidget(self.scroll_area)
    
    def load_applications(self):
        """Load all applications from /Applications"""
        applications_dirs = [
            '/Applications',
            '/System/Applications',
            os.path.expanduser('~/Applications')
        ]
        
        self.apps = []
        
        for app_dir in applications_dirs:
            if os.path.exists(app_dir):
                try:
                    for item in os.listdir(app_dir):
                        if item.endswith('.app'):
                            app_path = os.path.join(app_dir, item)
                            app_info = self.get_app_info(app_path)
                            if app_info:
                                self.apps.append(app_info)
                except OSError:
                    continue
        
        # Sort apps alphabetically
        self.apps.sort(key=lambda x: x['name'].lower())
        
        # Update list
        self.filtered_apps = self.apps.copy()
        self.update_apps_list()
    
    def get_app_info(self, app_path):
        """Get application information"""
        try:
            # Get app name
            app_name = os.path.basename(app_path).replace('.app', '')
            
            # Get icon
            icon = self.get_app_icon(app_path)
            
            # Check if it's actually an application (has executable)
            executable_path = os.path.join(app_path, 'Contents', 'MacOS')
            if not os.path.exists(executable_path):
                return None
            
            return {
                'name': app_name,
                'path': app_path,
                'icon': icon
            }
        except Exception:
            return None
    
    def get_app_icon(self, app_path):
        """Get application icon"""
        icon_paths = [
            os.path.join(app_path, 'Contents', 'Resources', 'AppIcon.icns'),
            os.path.join(app_path, 'Contents', 'Resources', 'application.icns'),
            os.path.join(app_path, 'Contents', 'Resources', f"{os.path.basename(app_path).replace('.app', '')}.icns")
        ]
        
        for icon_path in icon_paths:
            if os.path.exists(icon_path):
                return QIcon(icon_path)
        
        # Return default icon
        return QIcon()
    
    def update_apps_list(self):
        """Update the applications list widget"""
        self.apps_list.clear()
        
        for app in self.filtered_apps:
            item = QListWidgetItem()
            item.setText(app['name'])
            item.setIcon(app['icon'])
            item.setData(Qt.ItemDataRole.UserRole, app)
            self.apps_list.addItem(item)
    
    def filter_apps(self, text):
        """Filter applications based on search text"""
        search_text = text.lower().strip()
        
        if not search_text:
            self.filtered_apps = self.apps.copy()
        else:
            self.filtered_apps = [
                app for app in self.apps
                if search_text in app['name'].lower()
            ]
        
        self.update_apps_list()
    
    def launch_app(self, item):
        """Launch the selected application"""
        app = item.data(Qt.ItemDataRole.UserRole)
        if app:
            try:
                subprocess.run(['open', '-a', app['name']], check=True)
                self.app_launched.emit(app['name'])
                self.hide_with_animation()
            except subprocess.CalledProcessError:
                print(f"Failed to launch {app['name']}")
    
    def show_at_orb(self, orb):
        """Show start menu at the position of the start orb"""
        if not orb:
            return
        
        # Get orb global position
        orb_global_pos = orb.mapToGlobal(orb.rect().bottomLeft())
        
        # Calculate menu position
        menu_x = orb_global_pos.x()
        menu_y = orb_global_pos.y() - self.height() + 10  # 10px overlap
        
        # Make sure menu stays on screen
        screen = self.screen() if self.screen() else orb.screen()
        if screen:
            screen_rect = screen.availableGeometry()
            
            if menu_x + self.width() > screen_rect.right():
                menu_x = screen_rect.right() - self.width()
            
            if menu_x < screen_rect.left():
                menu_x = screen_rect.left()
            
            if menu_y < screen_rect.top():
                menu_y = orb_global_pos.y() + orb.height()
        
        # Set position and show with animation
        self.move(menu_x, menu_y)
        
        if self.config.get("start_menu_animation", True):
            # Slide up animation
            start_rect = QRect(menu_x, menu_y + 50, self.width(), self.height())
            end_rect = QRect(menu_x, menu_y, self.width(), self.height())
            
            self.setGeometry(start_rect)
            self.show()
            self.raise_()
            self.activateWindow()
            
            self.slide_animation.setStartValue(start_rect)
            self.slide_animation.setEndValue(end_rect)
            self.slide_animation.start()
            
            # Fade in
            self.setWindowOpacity(0)
            self.fade_animation.setStartValue(0)
            self.fade_animation.setEndValue(1)
            self.fade_animation.start()
        else:
            self.show()
            self.raise_()
            self.activateWindow()
        
        # Focus search bar
        self.search_bar.clear()
        self.search_bar.setFocus()
    
    def hide_with_animation(self):
        """Hide start menu with animation"""
        if self.config.get("start_menu_animation", True):
            # Fade out
            self.fade_animation.setStartValue(1)
            self.fade_animation.setEndValue(0)
            self.fade_animation.finished.connect(self.hide)
            self.fade_animation.start()
        else:
            self.hide()
    
    def hideEvent(self, event):
        """Handle hide event"""
        # Reset animation connections safely
        try:
            self.fade_animation.finished.disconnect()
        except:
            pass  # Already disconnected
        super().hideEvent(event)
    
    def paintEvent(self, event):
        """Custom paint for Vista-style appearance"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Create dark gradient background
        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0, QColor(10, 10, 20, 240))
        gradient.setColorAt(0.3, QColor(20, 20, 30, 230))
        gradient.setColorAt(0.7, QColor(30, 30, 40, 220))
        gradient.setColorAt(1, QColor(40, 40, 50, 210))
        
        # Draw main background
        painter.fillRect(self.rect(), gradient)
        
        # Draw glass effect overlay
        glass_gradient = QLinearGradient(0, 0, 0, self.height() / 3)
        glass_gradient.setColorAt(0, QColor(255, 255, 255, 20))
        glass_gradient.setColorAt(0.5, QColor(255, 255, 255, 10))
        glass_gradient.setColorAt(1, QColor(255, 255, 255, 5))
        
        painter.fillRect(self.rect(), glass_gradient)
        
        # Draw border
        painter.setPen(QColor(255, 255, 255, 80))
        painter.drawRoundedRect(0, 0, self.width() - 1, self.height() - 1, 8, 8)
        
        # Draw inner glow
        painter.setPen(QColor(255, 255, 255, 30))
        painter.drawRoundedRect(1, 1, self.width() - 3, self.height() - 3, 7, 7)
        
        painter.end()
        
        # Call parent paint event
        super().paintEvent(event)
    
    def keyPressEvent(self, event):
        """Handle key press events"""
        if event.key() == Qt.Key.Key_Escape:
            self.hide_with_animation()
        elif event.key() == Qt.Key.Key_Return and self.search_bar.hasFocus():
            # Launch first filtered app
            if self.filtered_apps and self.apps_list.count() > 0:
                self.launch_app(self.apps_list.item(0))
        else:
            super().keyPressEvent(event)
