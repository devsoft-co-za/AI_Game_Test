import pygame
import os
from typing import Dict

class AssetManager:
    def __init__(self):
        self.assets = {
            "images": {},
            "sounds": {},
            "fonts": {}
        }
        self.base_path = "assets"
        
    def load_image(self, name: str, path: str, alpha: bool = True) -> None:
        """Load an image asset into memory"""
        full_path = os.path.join(self.base_path, "images", path)
        try:
            image = pygame.image.load(full_path)
            if alpha:
                image = image.convert_alpha()
            else:
                image = image.convert()
            self.assets["images"][name] = image
        except Exception as e:
            print(f"Error loading image {name}: {str(e)}")
    
    def load_sound(self, name: str, path: str) -> None:
        """Load a sound asset into memory"""
        full_path = os.path.join(self.base_path, "sounds", path)
        try:
            sound = pygame.mixer.Sound(full_path)
            self.assets["sounds"][name] = sound
        except Exception as e:
            print(f"Error loading sound {name}: {str(e)}")
    
    def get_image(self, name: str) -> pygame.Surface:
        """Retrieve a loaded image"""
        return self.assets["images"].get(name)
    
    def get_sound(self, name: str) -> pygame.mixer.Sound:
        """Retrieve a loaded sound"""
        return self.assets["sounds"].get(name)
    
    def preload_assets(self) -> None:
        """Preload essential game assets"""
        # Player assets
        self.load_image("player_ship", "ships/player.png")
        self.load_image("player_bullet", "bullets/player_bullet.png")
        
        # Enemy assets
        self.load_image("enemy_ship1", "ships/enemy1.png")
        self.load_image("enemy_ship2", "ships/enemy2.png")
        
        # Sound effects
        self.load_sound("player_shoot", "shoot.wav")
        self.load_sound("explosion", "explosion.wav")