import pygame
import random
from game.systems.effects import Explosion
from game.utils.sound import generate_explosion_sound

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((40, 40))
        self.image.fill((255, 0, 0))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speed = random.randint(1, 3)
        self.direction = random.choice([-1, 1])
        self.shoot_delay = random.randint(1000, 3000)
        self.last_shot = pygame.time.get_ticks()

    def update(self, dt):
        # Horizontal movement with bouncing
        self.rect.x += self.speed * self.direction * dt
        if self.rect.right > 800 or self.rect.left < 0:
            self.direction *= -1
            self.rect.y += 20

    def update_with_bullets(self, enemy_bullets, dt):
        self.update(dt)
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            if random.random() < 0.02:  # 2% chance to shoot each frame
                bullet = EnemyBullet(self.rect.centerx, self.rect.bottom)
                enemy_bullets.add(bullet)

    def kill(self):
        super().kill()
        generate_explosion_sound().play()

class OvalEnemy(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.image = pygame.Surface((50, 30), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, (0, 255, 0), (0, 0, 50, 30))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speed = random.randint(2, 4)
        self.shoot_delay = random.randint(500, 1500)

class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((5, 10))
        self.image.fill((255, 0, 0))
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.top = y
        self.speed = 7

    def update(self, dt):
        self.rect.y += self.speed * dt
        if self.rect.top > 600:
            self.kill()

def create_enemies(level):
    enemies = pygame.sprite.Group()
    oval_enemies = pygame.sprite.Group()
    
    # Calculate enemy count based on level
    enemy_count = min(10 + level * 2, 30)
    oval_count = min(level * 2, 10)
    
    # Create regular enemies
    for i in range(enemy_count):
        x = random.randint(50, 750)
        y = random.randint(50, 250)
        enemies.add(Enemy(x, y))
    
    # Create oval enemies
    for i in range(oval_count):
        x = random.randint(50, 750)
        y = random.randint(50, 250)
        oval_enemies.add(OvalEnemy(x, y))
    
    return enemies, oval_enemies