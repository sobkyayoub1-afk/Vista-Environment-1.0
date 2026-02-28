import os
import psutil
import subprocess
from PyQt6.QtWidgets import QWidget, QApplication, QGraphicsView, QGraphicsScene, QGraphicsItem, QGraphicsRectItem, QGraphicsPixmapItem, QVBoxLayout
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QRectF, pyqtSignal, QPointF
from PyQt6.QtGui import QPainter, QColor, QLinearGradient, QFont, QIcon, QPixmap, QTransform, QKeyEvent, QPen
from config import Config

class AppCard(QGraphicsRectItem):
    """3D card representing an application"""
    
    def __init__(self, app_name, app_path, icon, index, total_cards, parent=None):
        super().__init__(parent)
        
        self.app_name = app_name
        self.app_path = app_path
        self.icon = icon
        self.index = index
        self.total_cards = total_cards
        
        # Card dimensions
        self.width = 240
        self.height = 180
        
        # Set up the card
        self.setRect(-self.width/2, -self.height/2, self.width, self.height)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, False)
        
        # Set up animations - disable for now to prevent crashes
        # Note: Animations disabled temporarily to focus on core functionality
        self.scale_animation = None
        self.position_animation = None
        
        # Initial state
        self.scale = 1.0
        self.target_scale = 1.0
        self.target_pos = QPointF(0, 0)
        self.is_selected = False
        
    def setScale(self, scale):
        """Set the scale of the card"""
        self.scale = scale
        self.update()
        
    def setTargetPosition(self, pos):
        """Set target position for animation"""
        self.target_pos = pos
        
    def update_position(self, index, total_cards, is_selected=False):
        """Update card position in 3D space"""
        # Simple grid layout - much more conservative positioning
        cards_per_row = 4  # Max 4 cards per row
        row = index // cards_per_row
        col = index % cards_per_row
        
        # Calculate position with very conservative spacing
        card_width = 180
        card_height = 120
        spacing_x = 20
        spacing_y = 20
        
        x_pos = col * (card_width + spacing_x) - (cards_per_row * (card_width + spacing_x) / 2) + card_width/2
        y_pos = row * (card_height + spacing_y) - 100  # Start higher up
        
        # Calculate scale based on selection
        if is_selected:
            scale = 1.2
            y_pos -= 20  # Move selected card up
        else:
            scale = 1.0
        
        # Very conservative bounds
        x_pos = max(-300, min(300, x_pos))
        y_pos = max(-200, min(200, y_pos))
        
        # Set position directly
        self.setPos(x_pos, y_pos)
        self.setScale(scale)
        self.is_selected = is_selected
        self.update()
        
        print(f"DEBUG: Card {index} ({self.app_name}) at ({x_pos}, {y_pos}) scale {scale}")
        
    def paint(self, painter, option, widget=None):
        """Custom paint for the card"""
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Create gradient background
        gradient = QLinearGradient(-self.width/2, -self.height/2, -self.width/2, self.height/2)
        
        if self.isSelected():
            # Selected card - brighter
            gradient.setColorAt(0, QColor(100, 150, 255, 200))
            gradient.setColorAt(0.5, QColor(80, 120, 255, 180))
            gradient.setColorAt(1, QColor(60, 100, 255, 160))
        else:
            # Non-selected card - dimmer
            gradient.setColorAt(0, QColor(50, 50, 80, 180))
            gradient.setColorAt(0.5, QColor(40, 40, 60, 160))
            gradient.setColorAt(1, QColor(30, 30, 40, 140))
        
        # Draw card background
        painter.setBrush(gradient)
        painter.setPen(QPen(QColor(255, 255, 255, 100), 2))
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        
        # Draw the card rectangle
        painter.drawRect(-self.width/2, -self.height/2, self.width, self.height)
        
        # Draw app icon
        if self.icon and not self.icon.isNull():
            icon_size = min(self.width - 20, self.height - 40)
            icon_rect = QRectF(-icon_size/2, -icon_size/2, icon_size, icon_size)
            painter.drawPixmap(icon_rect.toRect(), self.icon.pixmap(icon_size, 
                QIcon.Mode.Normal, QIcon.State.On))
        
        # Draw app name
        painter.setPen(QPen(QColor(255, 255, 255, 200), 2))
        font = QFont("Arial", 10, QFont.Weight.Bold)
        painter.setFont(font)
        
        # Calculate text position
        text_rect = QRectF(-self.width/2 + 10, -self.height/2 + 10, self.width - 20, 20)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, self.app_name)
        
        # Draw selection border
        if self.is_selected:
            painter.setPen(QPen(QColor(255, 255, 255, 255), 3))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(-self.width/2, -self.height/2, self.width, self.height/2, 10, 10)
        
        # Call parent paint event
        super().paint(painter, option, widget)

class Flip3DOverlay(QWidget):
    """Aero Flip 3D overlay window"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = Config()
        self.cards = []
        self.current_index = 0
        self.apps = []
        
        # Set window flags for full-screen overlay with keyboard capture
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool |
            Qt.WindowType.Popup
        )
        
        # Set full-screen
        screen = QApplication.primaryScreen()
        if screen:
            self.setGeometry(screen.availableGeometry())
        
        # Create graphics view
        self.graphics_view = QGraphicsView(self)
        self.graphics_view.setScene(QGraphicsScene())
        self.graphics_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Create fade animation
        self.fade_animation = QPropertyAnimation(self, b"windowOpacity")
        self.fade_animation.setDuration(300)
        self.fade_animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
        
        # Set up layout
        layout = QVBoxLayout(self)
        layout.addWidget(self.graphics_view)
        self.setLayout(layout)
        
        # Set dark transparent background
        self.setStyleSheet("background: rgba(0, 0, 0, 0);")
        
        # Enable keyboard focus
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        
        # Create fade timer
        self.fade_timer = QTimer()
        self.fade_timer.timeout.connect(self._start_fade_in)
        self.fade_timer.setSingleShot(True)
        
        # Add safety timeout to auto-close overlay
        self.safety_timer = QTimer()
        self.safety_timer.timeout.connect(self.hide_overlay)
        self.safety_timer.setSingleShot(True)
        
    def show_overlay(self):
        """Show the Flip 3D overlay"""
        if not self.apps:
            print("No running applications to show in Flip 3D")
            return
        
        print(f"DEBUG: Showing Flip 3D with {len(self.apps)} applications")
        print(f"DEBUG: Apps list: {[app['name'] for app in self.apps]}")
        
        # Clear existing cards
        for card in self.cards:
            card.deleteLater()
        self.cards.clear()
        
        # Create new cards for each app
        for i, app_info in enumerate(self.apps):
            print(f"DEBUG: Creating card {i} for {app_info['name']}")
            card = AppCard(app_info['name'], app_info['path'], app_info['icon'], i, len(self.apps))
            self.cards.append(card)
            self.graphics_view.scene().addItem(card)
        
        # Center scene - much smaller area
        scene = self.graphics_view.scene()
        scene.setSceneRect(-400, -200, 800, 400)  # Much smaller scene area
        print(f"DEBUG: Scene set to rect: {-400, -200, 800, 400}")
        
        # Center the view
        # Note: centerOnScreen doesn't exist, use move to center
        screen = QApplication.primaryScreen()
        if screen:
            screen_geometry = screen.availableGeometry()
            self.move(screen_geometry.center() - self.rect().center())
            print(f"DEBUG: Window centered at {screen_geometry.center()}")
        
        # Show the overlay
        self.show()
        print("DEBUG: Window shown")
        
        # IMPORTANT: Grab keyboard focus and make sure window is active
        self.raise_()
        self.activateWindow()
        self.setFocus()
        print("DEBUG: Focus grabbed")
        
        self.fade_animation.setStartValue(0)
        self.fade_animation.setEndValue(1)
        self.fade_animation.start()
        
        print(f"DEBUG: Flip 3D overlay showing with {len(self.cards)} cards")
        print("Use Tab/Arrow keys to navigate, Enter to select, Escape to close")
        print("Press Escape twice quickly to force close")
        
        # Start safety timer (30 seconds auto-close)
        self.safety_timer.start(30000)  # 30 seconds
        print("DEBUG: Safety timer started")
        
    def hide_overlay(self):
        """Hide the Flip 3D overlay"""
        print("Hiding Flip 3D overlay...")
        try:
            # Stop safety timer
            self.safety_timer.stop()
            self.hide()
            print("Flip 3D overlay hidden successfully")
        except Exception as e:
            print(f"Error hiding Flip 3D overlay: {e}")
            # Force close if hiding fails
            self.close()
        
    def _start_fade_in(self):
        """Start the actual fade in after window is shown"""
        # Create dark transparent background
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor(0, 0, 0, 180))
        gradient.setColorAt(0.5, QColor(0, 0, 0, 200))
        gradient.setColorAt(1, QColor(0, 0, 0, 100))
        
        painter = QPainter(self)
        painter.fillRect(self.rect(), gradient)
        
        # Draw subtle vignette effect
        vignette_gradient = QLinearGradient(self.width()/2, 0, self.width()/2, self.height())
        vignette_gradient.setColorAt(0, QColor(0, 0, 0, 0))
        vignette_gradient.setColorAt(0.7, QColor(0, 0, 0, 50))
        vignette_gradient.setColorAt(1, QColor(0, 0, 0, 100))
        
        painter.fillRect(self.rect(), vignette_gradient)
        
        painter.end()
        
    def keyPressEvent(self, event: QKeyEvent):
        """Handle key press events"""
        try:
            if not self.cards:
                return
            
            handled = False
            
            if event.key() == Qt.Key.Key_Tab or event.key() == Qt.Key.Key_Right:
                # Move to next app
                if self.cards:
                    self.cards[self.current_index].setSelected(False)
                    self.cards[self.current_index].update_position(
                        self.current_index, len(self.cards), is_selected=False
                    )
                    
                    self.current_index = (self.current_index + 1) % len(self.cards)
                    
                    self.cards[self.current_index].setSelected(True)
                    self.cards[self.current_index].update_position(
                        self.current_index, len(self.cards), is_selected=True
                    )
                    print(f"Switched to: {self.apps[self.current_index]['name']}")
                handled = True
                
            elif event.key() == Qt.Key.Key_Backtab or event.key() == Qt.Key.Key_Left:
                # Move to previous app
                if self.cards:
                    self.cards[self.current_index].setSelected(False)
                    self.cards[self.current_index].update_position(
                        self.current_index, len(self.cards), is_selected=False
                    )
                    
                    self.current_index = (self.current_index - 1) % len(self.cards)
                    
                    self.cards[self.current_index].setSelected(True)
                    self.cards[self.current_index].update_position(
                        self.current_index, len(self.cards), is_selected=True
                    )
                    print(f"Switched to: {self.apps[self.current_index]['name']}")
                handled = True
                
            elif event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
                # Switch to selected app
                self.switch_to_selected_app()
                handled = True
                
            elif event.key() == Qt.Key.Key_Escape:
                # Close overlay immediately
                print("Escape pressed - closing Flip 3D overlay")
                self.hide_overlay()
                handled = True
            
            if not handled:
                super().keyPressEvent(event)
                
        except Exception as e:
            print(f"Error in keyPressEvent: {e}")
            # Emergency close on any error
            self.hide_overlay()
    
    def switch_to_selected_app(self):
        """Switch to the selected application"""
        if self.cards and self.current_index < len(self.apps):
            app_info = self.apps[self.current_index]
            print(f"Switching to {app_info['name']} at {app_info['path']}")
            
            # Hide overlay first
            self.hide_overlay()
            
            # Switch to the application
            try:
                if os.name == 'nt':  # Windows
                    subprocess.Popen([app_info['path']], shell=True)
                else:  # macOS/Linux
                    subprocess.Popen(['open', app_info['path']], shell=False)
            except Exception as e:
                print(f"Error switching to app: {e}")
    
    def is_gui_app(self, app_name, cmdline):
        """Check if an application is a GUI application"""
        # Exclude system processes
        system_apps = [
            'kernel_task', 'WindowServer', 'launchd', 'loginwindow',
            'Dock', 'Finder', 'SystemUIServer', 'Spotlight',
            'cfprefsd', 'distnoted', 'usernoted', 'NotificationCenter'
        ]
        
        # Check if it's a known system app
        if app_name in system_apps:
            return False
        
        # Include common GUI applications
        gui_apps = [
            'Safari', 'Chrome', 'Firefox', 'TextEdit', 'Preview',
            'Mail', 'Calendar', 'Notes', 'Reminders', 'Photos',
            'Music', 'TV', 'App Store', 'Terminal', 'Visual Studio Code',
            'Slack', 'Discord', 'Zoom', 'Teams', 'Word', 'Excel',
            'PowerPoint', 'Keynote', 'Pages', 'Numbers', 'Finder'
        ]
        
        return app_name in gui_apps or (cmdline and any('.app' in arg for arg in cmdline))
    
    def is_user_app(self, app_name, cmdline):
        """Check if an application is a user application"""
        # Exclude only core system processes
        system_apps = [
            'kernel_task', 'WindowServer', 'launchd', 'loginwindow',
            'systemUIServer', 'Spotlight', 'cfprefsd', 'distnoted', 
            'usernoted', 'NotificationCenter'
        ]
        
        # Check if it's a known system app
        if app_name in system_apps:
            return False
        
        # Include most apps that aren't obvious system processes
        # Be more permissive - include apps with .app in cmdline
        return (cmdline and any('.app' in arg for arg in cmdline)) or app_name not in [
            'kernel_task', 'WindowServer', 'launchd', 'loginwindow'
        ]
    
    def is_visible_app(self, app_name):
        """Check if an app is likely to have visible windows"""
        # Exclude only obvious background processes
        background_apps = [
            'kernel_task', 'WindowServer', 'launchd', 'loginwindow',
            'systemUIServer', 'Spotlight', 'cfprefsd', 'distnoted', 
            'usernoted', 'NotificationCenter'
        ]
        
        # Check if it's a background app
        if app_name in background_apps:
            return False
        
        # Be more permissive - most apps can have windows
        return True
    
    def get_app_path(self, app_name):
        """Get the path to an application"""
        app_dirs = ['/Applications', '/System/Applications', '~/Applications']
        
        for app_dir in app_dirs:
            app_dir = os.path.expanduser(app_dir)
            app_path = os.path.join(app_dir, f"{app_name}.app")
            if os.path.exists(app_path):
                return app_path
        
        return None
    
    def get_app_icon(self, app_path):
        """Get application icon"""
        if not app_path or not os.path.exists(app_path):
            return QIcon()
        
        icon_paths = [
            os.path.join(app_path, "Contents", "Resources", "AppIcon.icns"),
            os.path.join(app_path, "Contents", "Resources", "application.icns"),
        ]
        
        for icon_path in icon_paths:
            if os.path.exists(icon_path):
                return QIcon(icon_path)
        
        return QIcon()
    
    def create_cards(self):
        """Create 3D cards for applications"""
        scene = self.graphics_view.scene()
        scene.clear()
        self.cards = []
        
        total_cards = len(self.apps)
        if total_cards == 0:
            return
        
        for i, app in enumerate(self.apps):
            card = AppCard(
                app_name=app['name'],
                app_path=app['path'],
                icon=app['icon'],
                index=i,
                total_cards=total_cards
            )
            
            # Position cards in scene
            card.setPos(0, 0)
            
            # Set initial selection
            if i == self.current_index:
                card.setSelected(True)
                card.update_position(i, total_cards, is_selected=True)
            else:
                card.update_position(i, total_cards, is_selected=False)
            
            scene.addItem(card)
            self.cards.append(card)
        
        # Center scene
        scene.setSceneRect(-400, -300, 800, 600)
    
    def get_running_apps(self):
        """Get list of running applications"""
        apps = []
        
        print("DEBUG: Scanning for running applications...")
        
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                proc_info = proc.info
                app_name = proc_info['name']
                cmdline = proc_info['cmdline']
                
                print(f"DEBUG: Found process: {app_name}, cmdline: {cmdline}")
                
                # Skip if not a user app
                if not self.is_user_app(app_name, cmdline):
                    print(f"DEBUG: Skipping {app_name} - not a user app")
                    continue
                
                # Skip if not a visible app
                if not self.is_visible_app(app_name):
                    print(f"DEBUG: Skipping {app_name} - not visible")
                    continue
                
                # Get app path
                app_path = self.get_app_path(app_name)
                if not app_path:
                    print(f"DEBUG: Skipping {app_name} - no app path found")
                    continue
                
                print(f"DEBUG: Adding app: {app_name}")
                
                # Store app info
                apps.append({
                    'name': app_name,
                    'pid': proc_info['pid'],
                    'path': app_path,
                    'icon': self.get_app_icon(app_path)
                })
                
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        print(f"DEBUG: Found {len(apps)} applications: {[app['name'] for app in apps]}")
        return apps
