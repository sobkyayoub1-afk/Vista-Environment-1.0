from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, 
                             QSlider, QCheckBox, QPushButton, QGroupBox, QFormLayout,
                             QSpinBox, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPainter, QColor, QLinearGradient
from config import Config

class SettingsWindow(QWidget):
    settings_changed = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = Config()
        
        # Set window properties
        self.setWindowTitle("Vista Environment Settings")
        self.setFixedSize(450, 600)
        
        # Set window flags
        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.CustomizeWindowHint |
            Qt.WindowType.WindowCloseButtonHint
        )
        
        # Setup UI
        self.setup_ui()
        self.load_settings()
    
    def setup_ui(self):
        """Setup the settings UI"""
        # Main layout
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(15)
        
        # Title
        title = QLabel("Vista Environment Settings")
        title.setStyleSheet("""
            QLabel {
                color: white;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 18px;
                font-weight: bold;
                padding-bottom: 10px;
            }
        """)
        self.layout.addWidget(title)
        
        # Taskbar Settings Group
        taskbar_group = QGroupBox("Taskbar Settings")
        taskbar_group.setStyleSheet("""
            QGroupBox {
                color: white;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 12px;
                font-weight: bold;
                border: 1px solid rgba(255, 255, 255, 100);
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
        taskbar_layout = QFormLayout(taskbar_group)
        
        # Position
        self.position_combo = QComboBox()
        self.position_combo.addItems(["Bottom", "Top", "Left", "Right"])
        self.position_combo.setStyleSheet(self.get_combo_style())
        taskbar_layout.addRow("Position:", self.position_combo)
        
        # Opacity
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(50, 100)
        self.opacity_slider.setValue(95)
        self.opacity_slider.setStyleSheet(self.get_slider_style())
        self.opacity_label = QLabel("95%")
        self.opacity_label.setStyleSheet("color: white; font-size: 11px;")
        
        opacity_layout = QHBoxLayout()
        opacity_layout.addWidget(self.opacity_slider)
        opacity_layout.addWidget(self.opacity_label)
        taskbar_layout.addRow("Opacity:", opacity_layout)
        
        # Icon Size
        self.icon_size_slider = QSlider(Qt.Orientation.Horizontal)
        self.icon_size_slider.setRange(16, 64)
        self.icon_size_slider.setValue(32)
        self.icon_size_slider.setStyleSheet(self.get_slider_style())
        self.icon_size_label = QLabel("32px")
        self.icon_size_label.setStyleSheet("color: white; font-size: 11px;")
        
        icon_size_layout = QHBoxLayout()
        icon_size_layout.addWidget(self.icon_size_slider)
        icon_size_layout.addWidget(self.icon_size_label)
        taskbar_layout.addRow("Icon Size:", icon_size_layout)
        
        # Taskbar Height
        self.height_spinbox = QSpinBox()
        self.height_spinbox.setRange(32, 80)
        self.height_spinbox.setValue(48)
        self.height_spinbox.setStyleSheet(self.get_spinbox_style())
        taskbar_layout.addRow("Taskbar Height:", self.height_spinbox)
        
        self.layout.addWidget(taskbar_group)
        
        # Behavior Settings Group
        behavior_group = QGroupBox("Behavior Settings")
        behavior_group.setStyleSheet("""
            QGroupBox {
                color: white;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 12px;
                font-weight: bold;
                border: 1px solid rgba(255, 255, 255, 100);
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
        behavior_layout = QVBoxLayout(behavior_group)
        
        # Always on Top
        self.always_on_top_checkbox = QCheckBox("Always on Top")
        self.always_on_top_checkbox.setStyleSheet(self.get_checkbox_style())
        behavior_layout.addWidget(self.always_on_top_checkbox)
        
        # Auto Hide
        self.auto_hide_checkbox = QCheckBox("Auto Hide")
        self.auto_hide_checkbox.setStyleSheet(self.get_checkbox_style())
        behavior_layout.addWidget(self.auto_hide_checkbox)
        
        # Start Menu Animation
        self.start_menu_animation_checkbox = QCheckBox("Start Menu Animation")
        self.start_menu_animation_checkbox.setStyleSheet(self.get_checkbox_style())
        behavior_layout.addWidget(self.start_menu_animation_checkbox)
        
        # Boot Sound
        self.boot_sound_checkbox = QCheckBox("Play Boot Sound")
        self.boot_sound_checkbox.setStyleSheet(self.get_checkbox_style())
        behavior_layout.addWidget(self.boot_sound_checkbox)
        
        self.layout.addWidget(behavior_group)
        
        # Animation Settings Group
        animation_group = QGroupBox("Animation Settings")
        animation_group.setStyleSheet("""
            QGroupBox {
                color: white;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 12px;
                font-weight: bold;
                border: 1px solid rgba(255, 255, 255, 100);
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
        animation_layout = QFormLayout(animation_group)
        
        # Flip 3D Animation Speed
        self.flip3d_speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.flip3d_speed_slider.setRange(100, 1000)
        self.flip3d_speed_slider.setValue(300)
        self.flip3d_speed_slider.setStyleSheet(self.get_slider_style())
        self.flip3d_speed_label = QLabel("300ms")
        self.flip3d_speed_label.setStyleSheet("color: white; font-size: 11px;")
        
        flip3d_speed_layout = QHBoxLayout()
        flip3d_speed_layout.addWidget(self.flip3d_speed_slider)
        flip3d_speed_layout.addWidget(self.flip3d_speed_label)
        animation_layout.addRow("Flip 3D Speed:", flip3d_speed_layout)
        
        self.layout.addWidget(animation_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.apply_button = QPushButton("Apply")
        self.apply_button.setStyleSheet(self.get_button_style())
        self.apply_button.clicked.connect(self.apply_settings)
        
        self.close_button = QPushButton("Close")
        self.close_button.setStyleSheet(self.get_button_style())
        self.close_button.clicked.connect(self.close)
        
        button_layout.addWidget(self.apply_button)
        button_layout.addWidget(self.close_button)
        
        self.layout.addLayout(button_layout)
        
        # Connect signals
        self.opacity_slider.valueChanged.connect(self.update_opacity_label)
        self.icon_size_slider.valueChanged.connect(self.update_icon_size_label)
        self.flip3d_speed_slider.valueChanged.connect(self.update_flip3d_speed_label)
    
    def get_combo_style(self):
        """Get combobox style"""
        return """
            QComboBox {
                background: rgba(255, 255, 255, 20);
                border: 1px solid rgba(255, 255, 255, 100);
                border-radius: 4px;
                padding: 6px 12px;
                color: white;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 11px;
            }
            QComboBox:hover {
                background: rgba(255, 255, 255, 30);
                border: 1px solid rgba(255, 255, 255, 150);
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 4px solid rgba(255, 255, 255, 150);
            }
            QComboBox QAbstractItemView {
                background: rgba(20, 20, 30, 240);
                border: 1px solid rgba(255, 255, 255, 100);
                color: white;
                selection-background-color: rgba(100, 150, 255, 100);
            }
        """
    
    def get_slider_style(self):
        """Get slider style"""
        return """
            QSlider::groove:horizontal {
                background: rgba(255, 255, 255, 30);
                height: 6px;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: rgba(100, 150, 255, 200);
                border: 1px solid rgba(255, 255, 255, 150);
                width: 16px;
                height: 16px;
                border-radius: 8px;
                margin: -5px 0;
            }
            QSlider::handle:horizontal:hover {
                background: rgba(120, 170, 255, 255);
            }
        """
    
    def get_checkbox_style(self):
        """Get checkbox style"""
        return """
            QCheckBox {
                color: white;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 11px;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                background: rgba(255, 255, 255, 20);
                border: 1px solid rgba(255, 255, 255, 100);
                border-radius: 3px;
            }
            QCheckBox::indicator:checked {
                background: rgba(100, 150, 255, 200);
                border: 1px solid rgba(255, 255, 255, 150);
            }
            QCheckBox::indicator:hover {
                background: rgba(255, 255, 255, 30);
                border: 1px solid rgba(255, 255, 255, 150);
            }
        """
    
    def get_spinbox_style(self):
        """Get spinbox style"""
        return """
            QSpinBox {
                background: rgba(255, 255, 255, 20);
                border: 1px solid rgba(255, 255, 255, 100);
                border-radius: 4px;
                padding: 6px 12px;
                color: white;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 11px;
            }
            QSpinBox:hover {
                background: rgba(255, 255, 255, 30);
                border: 1px solid rgba(255, 255, 255, 150);
            }
            QSpinBox::up-button, QSpinBox::down-button {
                background: rgba(255, 255, 255, 20);
                border: none;
                width: 16px;
            }
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background: rgba(255, 255, 255, 40);
            }
        """
    
    def get_button_style(self):
        """Get button style"""
        return """
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(100, 150, 255, 200),
                    stop:0.5 rgba(80, 120, 255, 180),
                    stop:1 rgba(60, 100, 255, 160));
                border: 1px solid rgba(255, 255, 255, 150);
                border-radius: 4px;
                padding: 8px 16px;
                color: white;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 11px;
                font-weight: 500;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(120, 170, 255, 220),
                    stop:0.5 rgba(100, 140, 255, 200),
                    stop:1 rgba(80, 120, 255, 180));
                border: 1px solid rgba(255, 255, 255, 200);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(80, 120, 255, 180),
                    stop:0.5 rgba(60, 100, 255, 160),
                    stop:1 rgba(40, 80, 255, 140));
            }
        """
    
    def load_settings(self):
        """Load settings from config"""
        # Position
        position = self.config.get("taskbar_position", "bottom").capitalize()
        index = self.position_combo.findText(position)
        if index >= 0:
            self.position_combo.setCurrentIndex(index)
        
        # Opacity
        opacity = int(self.config.get("opacity", 0.95) * 100)
        self.opacity_slider.setValue(opacity)
        self.update_opacity_label(opacity)
        
        # Icon Size
        icon_size = self.config.get("icon_size", 32)
        self.icon_size_slider.setValue(icon_size)
        self.update_icon_size_label(icon_size)
        
        # Taskbar Height
        height = self.config.get("taskbar_height", 48)
        self.height_spinbox.setValue(height)
        
        # Checkboxes
        self.always_on_top_checkbox.setChecked(self.config.get("always_on_top", True))
        self.auto_hide_checkbox.setChecked(self.config.get("auto_hide", False))
        self.start_menu_animation_checkbox.setChecked(self.config.get("start_menu_animation", True))
        self.boot_sound_checkbox.setChecked(self.config.get("boot_sound_enabled", True))
        
        # Flip 3D Speed
        speed = self.config.get("flip3d_animation_speed", 300)
        self.flip3d_speed_slider.setValue(speed)
        self.update_flip3d_speed_label(speed)
    
    def apply_settings(self):
        """Apply settings to config"""
        # Position
        self.config.set("taskbar_position", self.position_combo.currentText().lower())
        
        # Opacity
        self.config.set("opacity", self.opacity_slider.value() / 100.0)
        
        # Icon Size
        self.config.set("icon_size", self.icon_size_slider.value())
        
        # Taskbar Height
        self.config.set("taskbar_height", self.height_spinbox.value())
        
        # Checkboxes
        self.config.set("always_on_top", self.always_on_top_checkbox.isChecked())
        self.config.set("auto_hide", self.auto_hide_checkbox.isChecked())
        self.config.set("start_menu_animation", self.start_menu_animation_checkbox.isChecked())
        self.config.set("boot_sound_enabled", self.boot_sound_checkbox.isChecked())
        
        # Flip 3D Speed
        self.config.set("flip3d_animation_speed", self.flip3d_speed_slider.value())
        
        # Emit signal for settings change
        self.settings_changed.emit()
    
    def update_opacity_label(self, value):
        """Update opacity label"""
        self.opacity_label.setText(f"{value}%")
    
    def update_icon_size_label(self, value):
        """Update icon size label"""
        self.icon_size_label.setText(f"{value}px")
    
    def update_flip3d_speed_label(self, value):
        """Update Flip 3D speed label"""
        self.flip3d_speed_label.setText(f"{value}ms")
    
    def paintEvent(self, event):
        """Custom paint for Vista-style appearance"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Create dark gradient background
        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0, QColor(20, 20, 30, 240))
        gradient.setColorAt(0.3, QColor(30, 30, 40, 230))
        gradient.setColorAt(0.7, QColor(40, 40, 50, 220))
        gradient.setColorAt(1, QColor(50, 50, 60, 210))
        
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
