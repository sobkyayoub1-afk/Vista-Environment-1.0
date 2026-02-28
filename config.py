import json
import os
from pathlib import Path

class Config:
    def __init__(self):
        self.config_file = Path.home() / ".vista_environment_config.json"
        self.default_settings = {
            "taskbar_position": "bottom",
            "opacity": 0.95,
            "icon_size": 32,
            "always_on_top": True,
            "auto_hide": False,
            "start_menu_animation": True,
            "flip3d_animation_speed": 300,
            "taskbar_height": 48,
            "boot_sound_enabled": True
        }
        self.settings = self.load_settings()
    
    def load_settings(self):
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    loaded_settings = json.load(f)
                # Merge with defaults to handle new settings
                settings = self.default_settings.copy()
                settings.update(loaded_settings)
                return settings
            except (json.JSONDecodeError, IOError):
                return self.default_settings.copy()
        return self.default_settings.copy()
    
    def save_settings(self):
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.settings, f, indent=4)
            return True
        except IOError:
            return False
    
    def get(self, key, default=None):
        return self.settings.get(key, default)
    
    def set(self, key, value):
        self.settings[key] = value
        self.save_settings()
    
    def get_taskbar_geometry(self, screen_width, screen_height):
        """Calculate taskbar geometry based on position and screen size"""
        height = self.get("taskbar_height", 48)
        position = self.get("taskbar_position", "bottom")
        
        if position == "bottom":
            return 0, screen_height - height, screen_width, height
        elif position == "top":
            return 0, 0, screen_width, height
        elif position == "left":
            return 0, 0, height, screen_height
        elif position == "right":
            return screen_width - height, 0, height, screen_height
        else:
            return 0, screen_height - height, screen_width, height
