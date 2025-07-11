import pygame
from game.systems.effects import Explosion
from game.utils.sound import generate_bullet_sound

class Player(pygame.sprite.Sprite):
    def __init__(self, asset_manager):
        super().__init__()
        self.asset_manager = asset_manager
        self.image = asset_manager.get_image("player_ship")
        self.rect = self.image.get_rect()
        self.rect.centerx = 400
        self.rect.bottom = 580
        self.speed = 5
        self.last_shot = pygame.time.get_ticks()
        self.fire_cooldown = 500
        self.health = 100

    def update(self, keys, dt):
        # Horizontal movement with boundary checking
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed * dt
        if keys[pygame.K_RIGHT] and self.rect.right < 800:
            self.rect.x += self.speed * dt

    def shoot(self, bullets_group, all_sprites):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.fire_cooldown:
            self.last_shot = now
            bullet = Bullet(self.rect.centerx, self.rect.top, self.asset_manager)
            bullets_group.add(bullet)
            all_sprites.add(bullet)
            generate_bullet_sound().play()

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, asset_manager):
        super().__init__()
        self.image = asset_manager.get_image("player_bullet")
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speed = 10

    def update(self, dt):
        self.rect.y -= self.speed * dt
        if self.rect.bottom < 0:
            self.kill()