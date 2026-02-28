import os
import psutil
import subprocess
from PyQt6.QtWidgets import QApplication, QWidget, QHBoxLayout, QFrame, QMenu
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QLinearGradient, QScreen
from config import Config
from task_button import TaskButton
from system_tray import SystemTray, StartOrb
from start_menu import StartMenu

class Taskbar(QWidget):
    def __init__(self, parent=None, main_app=None):
        super().__init__(parent)
        self.config = Config()
        self.running_apps = {}
        self.active_app = None
        self.main_app = main_app  # Reference to main app for settings access
        
        # Set window flags for always on top and frameless
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.WindowDoesNotAcceptFocus
        )
        
        # Set focus policy to ClickFocus to allow interaction but prevent auto-focus
        self.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        
        # Set initial geometry
        self.setup_geometry()
        
        # Apply opacity
        self.setWindowOpacity(self.config.get("opacity", 0.95))
        
        # Create UI
        self.setup_ui()
        
        # Set up timers
        # Disable app detection completely to prevent crashes
        # self.app_detection_timer = QTimer()
        # self.app_detection_timer.timeout.connect(self.update_running_apps)
        # self.app_detection_timer.start(10000)  # Update every 10 seconds (much slower)
        
        # Auto-hide timer
        self.auto_hide_timer = QTimer()
        self.auto_hide_timer.setSingleShot(True)
        self.auto_hide_timer.timeout.connect(self.hide_taskbar)
        
        # Animation properties
        self.fade_animation = QPropertyAnimation(self, b"windowOpacity")
        self.fade_animation.setDuration(300)
        self.fade_animation.setEasingCurve(QEasingCurve.Type.OutQuad)
        
        self.slide_animation = QPropertyAnimation(self, b"geometry")
        self.slide_animation.setDuration(300)
        self.slide_animation.setEasingCurve(QEasingCurve.Type.OutQuad)
        
        # Disable initial app detection
        # QTimer.singleShot(3000, self.update_running_apps)  # 3 second delay
        
        # Enable context menu
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
    
    def add_flip3d_button(self):
        """Add a Flip 3D button to the taskbar"""
        from PyQt6.QtWidgets import QPushButton
        flip3d_btn = QPushButton("Flip 3D")
        flip3d_btn.setFixedSize(80, 30)
        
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
        
        # Try to load Flip 3D icon (PNG)
        icon_path = os.path.join(resources_path, 'flip3d_icon.png')
        
        print(f"Looking for Flip 3D icon in: {resources_path}")
        
        if os.path.exists(icon_path):
            from PyQt6.QtGui import QIcon
            from PyQt6.QtGui import QPixmap
            
            try:
                # Load PNG icon
                pixmap = QPixmap(icon_path)
                if not pixmap.isNull():
                    flip3d_btn.setIcon(QIcon(pixmap))
                    flip3d_btn.setText("")  # Remove text, use only icon
            except:
                pass  # Fallback to text if icon loading fails
        
        flip3d_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(50, 100, 200, 200),
                    stop:0.5 rgba(30, 80, 180, 200),
                    stop:1 rgba(20, 60, 160, 200));
                border: 1px solid rgba(255, 255, 255, 150);
                border-radius: 4px;
                color: white;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(70, 120, 220, 255),
                    stop:0.5 rgba(50, 100, 200, 255),
                    stop:1 rgba(40, 80, 180, 255));
                border: 1px solid rgba(255, 255, 255, 200);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(30, 80, 180, 255),
                    stop:0.5 rgba(20, 60, 160, 255),
                    stop:1 rgba(10, 40, 140, 255));
            }
        """)
        flip3d_btn.clicked.connect(self.open_flip3d)
        # Add to the task buttons layout
        self.task_buttons_layout.addWidget(flip3d_btn)
    
    def open_flip3d(self):
        """Open Flip 3D overlay"""
        if self.main_app:
            self.main_app.show_flip3d()
        else:
            print("No main app reference available for Flip 3D")
    
    def show_context_menu(self, position):
        """Show context menu on right-click"""
        context_menu = QMenu(self)
        
        # Add menu items
        settings_action = context_menu.addAction("Settings")
        settings_action.triggered.connect(self.open_settings)
        
        context_menu.addSeparator()
        
        refresh_action = context_menu.addAction("Refresh Applications")
        refresh_action.triggered.connect(self.manual_refresh)
        
        context_menu.addSeparator()
        
        about_action = context_menu.addAction("About Vista Environment")
        about_action.triggered.connect(self.show_about)
        
        context_menu.addSeparator()
        
        quit_action = context_menu.addAction("Quit")
        quit_action.triggered.connect(self.quit_application)
        
        # Show menu at cursor position
        context_menu.exec(self.mapToGlobal(position))
    
    def open_settings(self):
        """Open settings window"""
        print("Settings requested from taskbar")
        if self.main_app:
            self.main_app.show_settings()
        else:
            print("No main app reference available")
    
    def manual_refresh(self):
        """Manually refresh applications"""
        print("Manual refresh requested - app detection disabled for stability")
    
    def show_about(self):
        """Show about dialog"""
        from PyQt6.QtWidgets import QMessageBox
        from PyQt6.QtGui import QIcon
        
        about_dialog = QMessageBox(self)
        about_dialog.setIconPixmap(QMessageBox.standardIcon(QMessageBox.Icon.Information))
        about_dialog.setWindowTitle("About Vista Environment")
        about_dialog.setText("Vista Environment v1.0")
        about_dialog.setInformativeText(
            "Windows Vista-style taskbar environment for macOS\n\n"
            "Features:\n"
            "• Aero Glass transparency effects\n"
            "• Flip 3D app switcher\n"
            "• Always-on-top taskbar\n"
            "• Start Menu with system tray\n"
            "• Customizable positioning and opacity\n\n"
            "Created with PyQt6 for macOS"
        )
        about_dialog.setStandardButtons(QMessageBox.StandardButton.Ok)
        about_dialog.exec()
    
    def quit_application(self):
        """Quit the application"""
        print("Quit requested")
        QApplication.quit()
    
    def setup_geometry(self):
        """Setup taskbar geometry based on configuration"""
        screen = QApplication.primaryScreen()
        if screen:
            # Get screen dimensions
            screen_rect = screen.geometry()
            available_rect = screen.availableGeometry()
            
            position = self.config.get("taskbar_position", "bottom")
            taskbar_height = self.config.get("taskbar_height", 48)
            
            print(f"Screen rect: {screen_rect}")
            print(f"Available rect: {available_rect}")
            print(f"Taskbar height: {taskbar_height}")
            print(f"Requested position: {position}")
            
            # Calculate position based on requested position
            if position == "bottom":
                x = available_rect.x()
                y = available_rect.y() + available_rect.height() - taskbar_height
                width = available_rect.width()
                height = taskbar_height
            elif position == "top":
                x = available_rect.x()
                y = available_rect.y()
                width = available_rect.width()
                height = taskbar_height
            elif position == "left":
                x = available_rect.x()
                y = available_rect.y()
                width = taskbar_height
                height = available_rect.height()
            elif position == "right":
                x = available_rect.x() + available_rect.width() - taskbar_height
                y = available_rect.y()
                width = taskbar_height
                height = available_rect.height()
            else:
                # Default to bottom
                x = available_rect.x()
                y = available_rect.y() + available_rect.height() - taskbar_height
                width = available_rect.width()
                height = taskbar_height
                position = "bottom"
            
            print(f"Final position: x={x}, y={y}, width={width}, height={height}")
            
            # Set the geometry
            self.setGeometry(x, y, width, height)
            
            # Store the current position for debugging
            self.current_position = position
            
        else:
            # Fallback
            self.setGeometry(0, 100, 800, 48)
            print("Using fallback geometry")
    
    def setup_ui(self):
        """Setup the taskbar UI"""
        # Main layout
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(4, 2, 4, 2)
        self.layout.setSpacing(4)
        
        # Create Start Orb
        self.start_orb = StartOrb()
        self.start_orb.clicked.connect(self.toggle_start_menu)
        self.layout.addWidget(self.start_orb)
        
        # Add separator
        separator1 = self.create_separator()
        self.layout.addWidget(separator1)
        
        # Task buttons area
        self.task_buttons_widget = QWidget()
        self.task_buttons_layout = QHBoxLayout(self.task_buttons_widget)
        self.task_buttons_layout.setContentsMargins(0, 0, 0, 0)
        self.task_buttons_layout.setSpacing(2)
        
        # Add Flip 3D button to task buttons area
        self.add_flip3d_button()
        
        self.layout.addWidget(self.task_buttons_widget)
        
        # Spacer
        self.layout.addStretch()
        
        # System tray
        self.system_tray = SystemTray()
        self.layout.addWidget(self.system_tray)
        
        # Apply the layout to the widget
        self.setLayout(self.layout)
    
    def create_separator(self):
        """Create a visual separator"""
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.VLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        separator.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 50);
                width: 1px;
                margin: 8px 4px;
            }
        """)
        separator.setFixedWidth(1)
        return separator
    
    def update_running_apps(self):
        """Update the list of running applications"""
        current_apps = {}
        
        # Get running processes
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                proc_info = proc.info
                app_name = proc_info['name']
                
                # Filter out system processes and background tasks
                if self.is_user_app(app_name, proc_info.get('cmdline', [])):
                    # Get application path
                    app_path = self.get_app_path(app_name)
                    
                    # Store app info
                    current_apps[app_name] = {
                        'pid': proc_info['pid'],
                        'path': app_path,
                        'icon_path': self.get_app_icon_path(app_path)
                    }
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        # Compare with current apps and update UI
        apps_to_remove = set(self.running_apps.keys()) - set(current_apps.keys())
        apps_to_add = set(current_apps.keys()) - set(self.running_apps.keys())
        
        # Remove closed apps
        for app_name in apps_to_remove:
            self.remove_task_button(app_name)
            del self.running_apps[app_name]
        
        # Add new apps
        for app_name in apps_to_add:
            self.running_apps[app_name] = current_apps[app_name]
            self.add_task_button(app_name, current_apps[app_name])
    
    def is_user_app(self, app_name, cmdline):
        """Check if an application is a user application"""
        # Filter out system processes
        system_apps = [
            'kernel_task', 'WindowServer', 'launchd', 'loginwindow',
            'Dock', 'Finder', 'SystemUIServer', 'Spotlight',
            'cfprefsd', 'distnoted', 'usernoted', 'NotificationCenter'
        ]
        
        # Check if it's a known system app
        if app_name in system_apps:
            return False
        
        # Check if it has a GUI component (basic heuristic)
        if any(x in app_name.lower() for x in ['app', 'helper', 'daemon']):
            return app_name.endswith('.app') or (cmdline and '.app' in ' '.join(cmdline))
        
        # Include common user applications
        user_apps = [
            'Safari', 'Chrome', 'Firefox', 'TextEdit', 'Preview',
            'Mail', 'Calendar', 'Notes', 'Reminders', 'Photos',
            'Music', 'TV', 'App Store', 'Terminal', 'Visual Studio Code',
            'Slack', 'Discord', 'Zoom', 'Teams', 'Word', 'Excel',
            'PowerPoint', 'Keynote', 'Pages', 'Numbers'
        ]
        
        return app_name in user_apps or (cmdline and any('.app' in arg for arg in cmdline))
    
    def get_app_path(self, app_name):
        """Get the path to an application"""
        # Try common application directories
        app_dirs = ['/Applications', '/System/Applications', '~/Applications']
        
        for app_dir in app_dirs:
            app_dir = os.path.expanduser(app_dir)
            app_path = os.path.join(app_dir, f"{app_name}.app")
            if os.path.exists(app_path):
                return app_path
        
        # Try to find via mdfind (Spotlight)
        try:
            result = subprocess.run(
                ['mdfind', '-onlyin', '/Applications', f"kMDItemDisplayName == '{app_name}.app'"],
                capture_output=True, text=True, timeout=5
            )
            if result.stdout.strip():
                return result.stdout.strip().split('\n')[0]
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError):
            pass
        
        return None
    
    def get_app_icon_path(self, app_path):
        """Get the icon path for an application"""
        if not app_path or not os.path.exists(app_path):
            return None
        
        # Try different icon locations
        icon_paths = [
            os.path.join(app_path, "Contents", "Resources", "AppIcon.icns"),
            os.path.join(app_path, "Contents", "Resources", "application.icns"),
            os.path.join(app_path, "Contents", "Resources", f"{os.path.basename(app_path).replace('.app', '')}.icns")
        ]
        
        for icon_path in icon_paths:
            if os.path.exists(icon_path):
                return icon_path
        
        return None
    
    def add_task_button(self, app_name, app_info):
        """Add a task button for a running application"""
        button = TaskButton(
            app_name=app_name,
            app_path=app_info['path'],
            icon_path=app_info['icon_path'],
            parent=self
        )
        
        button.clicked_app.connect(self.on_app_clicked)
        
        # Set as active if it's the currently active app
        if app_name == self.active_app:
            button.set_active(True)
        
        self.task_buttons_layout.addWidget(button)
        self.running_apps[app_name]['button'] = button
    
    def remove_task_button(self, app_name):
        """Remove a task button for a closed application"""
        if app_name in self.running_apps and 'button' in self.running_apps[app_name]:
            button = self.running_apps[app_name]['button']
            self.task_buttons_layout.removeWidget(button)
            button.deleteLater()
    
    def on_app_clicked(self, app_name):
        """Handle application button click"""
        if app_name in self.running_apps:
            # Update active app
            self.set_active_app(app_name)
            
            # Launch or focus the application
            button = self.running_apps[app_name]['button']
            button.launch_or_focus_app()
    
    def set_active_app(self, app_name):
        """Set the active application"""
        # Clear previous active state
        if self.active_app and self.active_app in self.running_apps:
            if 'button' in self.running_apps[self.active_app]:
                self.running_apps[self.active_app]['button'].set_active(False)
        
        # Set new active state
        self.active_app = app_name
        if app_name in self.running_apps and 'button' in self.running_apps[app_name]:
            self.running_apps[app_name]['button'].set_active(True)
    
    def toggle_start_menu(self):
        """Toggle the start menu"""
        if hasattr(self, 'start_menu') and self.start_menu.isVisible():
            self.start_menu.hide_with_animation()
        else:
            if not hasattr(self, 'start_menu'):
                self.start_menu = StartMenu(self)
            self.start_menu.show_at_orb(self.start_orb)
    
    def hide_taskbar(self):
        """Hide taskbar for auto-hide feature"""
        if self.config.get("auto_hide", False):
            screen = QApplication.primaryScreen()
            if screen:
                screen_geometry = screen.availableGeometry()
                x, y, width, height = self.config.get_taskbar_geometry(
                    screen_geometry.width(), 
                    screen_geometry.height()
                )
                
                # Move taskbar completely off-screen
                if self.config.get("taskbar_position", "bottom") == "bottom":
                    self.slide_animation.setEndValue(QRect(x, y + height, width, height))
                elif self.config.get("taskbar_position", "bottom") == "top":
                    self.slide_animation.setEndValue(QRect(x, y - height, width, height))
                elif self.config.get("taskbar_position", "bottom") == "left":
                    self.slide_animation.setEndValue(QRect(x - width, y, width, height))
                elif self.config.get("taskbar_position", "bottom") == "right":
                    self.slide_animation.setEndValue(QRect(x + width, y, width, height))
                
                self.slide_animation.start()
    
    def show_taskbar(self):
        """Show taskbar for auto-hide feature"""
        if self.config.get("auto_hide", False):
            screen = QApplication.primaryScreen()
            if screen:
                screen_geometry = screen.availableGeometry()
                x, y, width, height = self.config.get_taskbar_geometry(
                    screen_geometry.width(), 
                    screen_geometry.height()
                )
                
                self.slide_animation.setEndValue(QRect(x, y, width, height))
                self.slide_animation.start()
    
    def enterEvent(self, event):
        """Handle mouse enter for auto-hide"""
        if self.config.get("auto_hide", False):
            self.show_taskbar()
            self.auto_hide_timer.stop()
        super().enterEvent(event)
    
    def paintEvent(self, event):
        """Custom paint for Vista-style Aero Glass appearance"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Real Vista Aero Glass effect
        # Dark semi-transparent base
        base_color = QColor(25, 25, 35, 160)
        painter.fillRect(self.rect(), base_color)
        
        # Create the glass blur effect with multiple layers
        # Layer 1: Main glass overlay
        glass1 = QLinearGradient(0, 0, 0, self.height())
        glass1.setColorAt(0, QColor(255, 255, 255, 45))
        glass1.setColorAt(0.3, QColor(255, 255, 255, 30))
        glass1.setColorAt(0.7, QColor(255, 255, 255, 15))
        glass1.setColorAt(1, QColor(255, 255, 255, 5))
        
        painter.fillRect(self.rect(), glass1)
        
        # Layer 2: Top highlight (the bright shine)
        top_highlight = QLinearGradient(0, 0, 0, min(20, self.height() // 3))
        top_highlight.setColorAt(0, QColor(255, 255, 255, 80))
        top_highlight.setColorAt(0.5, QColor(255, 255, 255, 40))
        top_highlight.setColorAt(1, QColor(255, 255, 255, 0))
        
        painter.fillRect(self.rect(), top_highlight)
        
        # Layer 3: Subtle middle highlight
        middle_highlight = QLinearGradient(0, self.height() // 4, 0, self.height() // 2)
        middle_highlight.setColorAt(0, QColor(255, 255, 255, 25))
        middle_highlight.setColorAt(1, QColor(255, 255, 255, 0))
        
        painter.fillRect(self.rect(), middle_highlight)
        
        # Layer 4: Blue tint at bottom for Vista look
        blue_tint = QLinearGradient(0, self.height() * 0.6, 0, self.height())
        blue_tint.setColorAt(0, QColor(80, 120, 200, 0))
        blue_tint.setColorAt(1, QColor(80, 120, 200, 20))
        
        painter.fillRect(self.rect(), blue_tint)
        
        # Add subtle border
        painter.setPen(QColor(255, 255, 255, 50))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))
        
        super().paintEvent(event)
    
    def leaveEvent(self, event):
        """Handle mouse leave for auto-hide"""
        if self.config.get("auto_hide", False):
            self.auto_hide_timer.start(1000)  # Hide after 1 second
        super().leaveEvent(event)
    
    def update_position(self):
        """Update taskbar position when settings change - works immediately without restart"""
        print("Updating taskbar position immediately...")
        try:
            # Get the new position from config
            new_position = self.config.get("taskbar_position", "bottom")
            current_position = getattr(self, 'current_position', 'bottom')
            
            print(f"Changing position from {current_position} to {new_position}")
            
            # Always update, even if position seems the same (config might have changed)
            # Hide the taskbar temporarily
            self.hide()
            
            # Clear any existing layout to prevent issues
            if hasattr(self, 'layout'):
                self.layout.deleteLater()
            
            # Recreate UI with new position in mind
            self.setup_ui()
            
            # Update geometry with new position
            self.setup_geometry()
            
            # Set window flags again to ensure proper behavior
            self.setWindowFlags(
                Qt.WindowType.FramelessWindowHint |
                Qt.WindowType.WindowStaysOnTopHint |
                Qt.WindowType.WindowDoesNotAcceptFocus
            )
            self.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
            
            # Show and raise the taskbar
            self.show()
            self.raise_()
            
            # Force a repaint to ensure everything is visible
            self.repaint()
            
            print(f"Taskbar position successfully changed to: {new_position}")
            
        except Exception as e:
            print(f"Error updating taskbar position: {e}")
            import traceback
            traceback.print_exc()
            # Fallback: ensure it's visible
            self.show()
            self.raise_()
    
    def force_on_top(self):
        """Force taskbar to stay on top - rely on window flags only"""
        # Don't use any timer - just rely on WindowStaysOnTopHint
        print("Taskbar always-on-top (window flags only)")
