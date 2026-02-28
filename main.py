import sys
import os
import subprocess
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QSystemTrayIcon, QMenu
from PyQt6.QtGui import QAction, QIcon, QKeySequence, QShortcut
from PyQt6.QtCore import QTimer, QEvent, Qt, pyqtSignal, QUrl
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput

# Add the current directory to the path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from taskbar import Taskbar
from settings_window import SettingsWindow
from flip3d import Flip3DOverlay

class VistaEnvironment(QMainWindow):
    def __init__(self):
        # Create QApplication first
        self.app = QApplication.instance()
        if not self.app:
            self.app = QApplication(sys.argv)
        
        # Set application properties
        self.app.setApplicationName("Vista Environment")
        self.app.setQuitOnLastWindowClosed(False)
        
        # Now initialize QMainWindow
        super().__init__()
        
        self.config = Config()
        
        # Hide the main window - we only need the taskbar
        self.setWindowTitle("Vista Environment")
        self.setFixedSize(1, 1)  # Minimal size
        self.move(0, 0)  # Move to corner
        
        # Setup components
        self.flip3d_overlay = None
        self.settings_window = None
        self.setup_taskbar()
        self.setup_system_tray()
        self.setup_global_shortcuts()
        self.setup_boot_sound()
        
        # Play boot sound if enabled
        if self.config.get("boot_sound_enabled", True):
            self.play_boot_sound()
    
    def keyPressEvent(self, event):
        """Override to catch Option+Tab directly"""
        if event.key() == Qt.Key.Key_Tab and event.modifiers() == Qt.KeyboardModifier.Alt:
            print("Option+Tab detected!")
            self.show_flip3d()
            event.accept()
        elif event.key() == Qt.Key.Key_Escape:
            print("Escape detected!")
            self.close_flip3d()
            event.accept()
        else:
            super().keyPressEvent(event)
    
    def setup_taskbar(self):
        """Setup the main taskbar"""
        print("Setting up taskbar...")
        self.taskbar = Taskbar(main_app=self)  # Pass main app reference
        print("Taskbar created, showing...")
        self.taskbar.show()
        print("Taskbar shown!")
        self.taskbar.raise_()
        self.taskbar.force_on_top()
        print("Taskbar raised and forced to stay on top!")
    
    def setup_system_tray(self):
        """Setup system tray icon"""
        # Check if system tray is available
        if not QSystemTrayIcon.isSystemTrayAvailable():
            print("System tray is not available on this system")
            return
        
        # Create system tray
        self.system_tray = QSystemTrayIcon()
        
        # Create a simple icon (in a real implementation, you'd use a proper icon)
        icon = self.create_tray_icon()
        self.system_tray.setIcon(icon)
        
        # Create context menu
        tray_menu = QMenu()
        
        show_settings_action = QAction("Settings", self.app)
        show_settings_action.triggered.connect(self.show_settings)
        tray_menu.addAction(show_settings_action)
        
        # Add Credits button
        credits_action = QAction("Credits", self.app)
        credits_action.triggered.connect(self.show_credits)
        tray_menu.addAction(credits_action)
        
        tray_menu.addSeparator()
        
        quit_action = QAction("Quit", self.app)
        quit_action.triggered.connect(self.quit_application)
        tray_menu.addAction(quit_action)
        
        self.system_tray.setContextMenu(tray_menu)
        self.system_tray.setToolTip("Vista Environment")
        
        # Show system tray
        self.system_tray.show()
        print("System tray icon should now be visible in menu bar")
        
        # Connect click event to show taskbar if hidden
        self.system_tray.activated.connect(self.tray_icon_activated)
    
    def tray_icon_activated(self, reason):
        """Handle system tray icon activation"""
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            # Double click - show/hide taskbar
            if self.taskbar.isVisible():
                self.taskbar.hide()
            else:
                self.taskbar.show()
                self.taskbar.raise_()
    
    def create_tray_icon(self):
        """Create a Windows Vista-style tray icon"""
        # Try to load Windows Vista tray icon (supports multiple formats)
        import os
        import sys
        
        # Debug information
        print(f"sys.frozen: {getattr(sys, 'frozen', False)}")
        print(f"sys.executable: {sys.executable}")
        print(f"__file__: {__file__}")
        
        # Get the correct path for resources in app bundle
        if getattr(sys, 'frozen', False):
            # Running as bundled app - need to go up from MacOS to Resources
            base_path = os.path.dirname(os.path.dirname(sys.executable))  # Go up from MacOS to app root
            resources_path = os.path.join(base_path, 'Resources', 'vista_environment', 'assets')
        else:
            # Running as script
            resources_path = os.path.join(os.path.dirname(__file__), 'assets')
        
        print(f"Resources path: {resources_path}")
        print(f"Resources path exists: {os.path.exists(resources_path)}")
        
        if os.path.exists(resources_path):
            print(f"Files in resources: {os.listdir(resources_path)}")
        
        icon_png = os.path.join(resources_path, 'vista_tray_icon.png')
        icon_svg = os.path.join(resources_path, 'vista_tray_icon.svg')
        icon_icns = os.path.join(resources_path, 'vista_tray_icon.icns')
        
        print(f"Looking for tray icons in: {resources_path}")
        print(f"PNG path: {icon_png}")
        print(f"PNG exists: {os.path.exists(icon_png)}")
        
        # Check for PNG first (preferred), then other formats
        icon_path = None
        if os.path.exists(icon_png):
            icon_path = icon_png
        elif os.path.exists(icon_svg):
            icon_path = icon_svg
        elif os.path.exists(icon_icns):
            icon_path = icon_icns
        
        if icon_path:
            from PyQt6.QtGui import QIcon
            print(f"Loading tray icon: {icon_path}")
            return QIcon(icon_path)
        else:
            # Fallback to generated icon
            print("No tray icon found, using generated icon")
            return self._generate_tray_icon()
    
    def _generate_tray_icon(self):
        """Generate a Windows-style icon as fallback"""
        from PyQt6.QtGui import QPixmap, QPainter, QColor, QFont, QLinearGradient
        
        pixmap = QPixmap(16, 16)
        pixmap.fill(QColor(0, 0, 0, 0))  # Transparent background
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Create Windows-style blue gradient
        gradient = QLinearGradient(0, 0, 16, 16)
        gradient.setColorAt(0, QColor(0, 100, 200))
        gradient.setColorAt(0.5, QColor(0, 80, 180))
        gradient.setColorAt(1, QColor(0, 60, 160))
        
        # Draw rounded rectangle with gradient
        painter.setBrush(gradient)
        painter.setPen(QColor(255, 255, 255, 100))
        painter.drawRoundedRect(2, 2, 12, 12, 2, 2)
        
        # Draw "V" for Vista
        painter.setPen(QColor(255, 255, 255))
        painter.setFont(QFont("Arial", 8, QFont.Weight.Bold))
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "V")
        
        painter.end()
        
        from PyQt6.QtGui import QIcon
        return QIcon(pixmap)
    
    def setup_global_shortcuts(self):
        """Setup global keyboard shortcuts - disabled for now"""
        print("Keyboard shortcuts disabled - using Flip 3D button instead")
    
    def setup_boot_sound(self):
        """Setup boot sound player"""
        try:
            # Create audio output and media player
            self.audio_output = QAudioOutput()
            self.boot_sound_player = QMediaPlayer()
            self.boot_sound_player.setAudioOutput(self.audio_output)
            
            # Set volume to 70%
            self.audio_output.setVolume(0.7)
            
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
            
            # Look for Vista boot sound file (try MP3 first, then WAV)
            boot_sound_mp3 = os.path.join(resources_path, 'vista_boot.mp3')
            boot_sound_wav = os.path.join(resources_path, 'vista_boot.wav')
            
            print(f"Looking for boot sound in: {resources_path}")
            
            boot_sound_path = None
            if os.path.exists(boot_sound_mp3):
                boot_sound_path = boot_sound_mp3
            elif os.path.exists(boot_sound_wav):
                boot_sound_path = boot_sound_wav
            
            if boot_sound_path:
                # Load Vista boot sound
                from PyQt6.QtCore import QUrl
                self.boot_sound_player.setSource(QUrl.fromLocalFile(boot_sound_path))
                print(f"Vista boot sound loaded: {boot_sound_path}")
            else:
                print(f"Vista boot sound not found. Looking for:")
                print(f"  - {boot_sound_mp3}")
                print(f"  - {boot_sound_wav}")
                print("Add 'vista_boot.mp3' or 'vista_boot.wav' to assets folder to enable boot sound")
                self.boot_sound_player = None
            
        except Exception as e:
            print(f"Could not setup boot sound: {e}")
            self.boot_sound_player = None
    
    def play_boot_sound(self):
        """Play the Vista boot sound"""
        if self.boot_sound_player:
            try:
                print("Playing Vista boot sound...")
                self.boot_sound_player.play()
            except Exception as e:
                print(f"Could not play boot sound: {e}")
        else:
            print("Boot sound player not available")
    
    def show_flip3d(self):
        """Show Flip 3D overlay"""
        print("Flip 3D requested - opening overlay...")
        
        if not self.flip3d_overlay:
            self.flip3d_overlay = Flip3DOverlay()
        
        # Get running apps and show them
        apps = self.flip3d_overlay.get_running_apps()
        self.flip3d_overlay.apps = apps
        self.flip3d_overlay.show_overlay()
    
    def close_flip3d(self):
        """Close Flip 3D overlay"""
        if self.flip3d_overlay and self.flip3d_overlay.isVisible():
            self.flip3d_overlay.hide_overlay()
    
    def show_settings(self):
        """Show settings window"""
        if not self.settings_window:
            self.settings_window = SettingsWindow()
            self.settings_window.settings_changed.connect(self.apply_settings_changes)
        
        self.settings_window.show()
        self.settings_window.raise_()
        self.settings_window.activateWindow()
    
    def show_credits(self):
        """Show credits dialog"""
        from PyQt6.QtWidgets import QMessageBox
        from PyQt6.QtCore import Qt
        
        credits_text = """
        <h2>Vista Environment Credits</h2>
        <p><b>Created by:</b> Ayoub</p>
        <p><b>AI Assistant:</b> Cascade (Powered by Cognition)</p>
        <p><b>Version:</b> 1.0</p>
        <p><b>Technologies:</b></p>
        <ul>
            <li>Python 3.9</li>
            <li>PyQt6</li>
            <li>py2app</li>
            <li>psutil</li>
        </ul>
        <p><b>Features:</b></p>
        <ul>
            <li>Authentic Windows Vista Experience</li>
            <li>System Tray Integration</li>
            <li>Flip 3D Application Switcher</li>
            <li>Vista Boot Sound</li>
            <li>Aero Glass Effects</li>
        </ul>
        <p><i>Thank you for using Vista Environment!</i></p>
        """
        
        msg_box = QMessageBox()
        msg_box.setWindowTitle("Credits")
        msg_box.setTextFormat(Qt.TextFormat.RichText)
        msg_box.setText(credits_text)
        msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg_box.setIcon(QMessageBox.Icon.Information)
        msg_box.exec()
    
    def quit_application(self):
        """Quit the application"""
        if self.system_tray:
            self.system_tray.hide()
        
        if self.taskbar:
            self.taskbar.close()
        
        if self.settings_window:
            self.settings_window.close()
        
        if self.flip3d_overlay:
            self.flip3d_overlay.close()
        
        self.app.quit()
    
    def run(self):
        """Run the application"""
        print("Starting Vista Environment...")
        print("Application should now be visible on screen")
        print("Press Ctrl+C or close the system tray to exit")
        
        # Add a timer to keep the app alive and check status
        status_timer = QTimer()
        status_timer.timeout.connect(lambda: None)  # No-op timer
        status_timer.start(1000)  # Every second
        
        return self.app.exec()

def main():
    """Main entry point"""
    # Check if running on macOS
    if sys.platform != "darwin":
        print("This application is designed for macOS only.")
        sys.exit(1)
    
    # Create and run the Vista Environment
    vista_env = VistaEnvironment()
    sys.exit(vista_env.run())

if __name__ == "__main__":
    main()
