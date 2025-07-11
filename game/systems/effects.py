import pygame
import random

class Explosion(pygame.sprite.Sprite):
    def __init__(self, center, color):
        super().__init__()
        self.size = 30
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.center = center
        self.color = color
        self.lifetime = 20
        self.frame = 0
        self.max_size = 50
        self.growth_rate = 2

    def update(self):
        self.frame += 1
        if self.frame >= self.lifetime:
            self.kill()
            return
            
        # Create expanding circle effect
        self.size = min(self.size + self.growth_rate, self.max_size)
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.circle(
            self.image, 
            self.color, 
            (self.size // 2, self.size // 2),
            self.size // 2
        )
        
        # Add fading effect
        alpha = max(0, 255 - (255 * self.frame // self.lifetime))
        self.image.set_alpha(alpha)
        self.rect = self.image.get_rect(center=self.rect.center)