import pygame
import sys
import random
import math

# Initialize Pygame and mixer
pygame.init()
pygame.mixer.init()

def generate_bullet_sound():
    # Create a simple beep sound
    frequency = 440  # A4 note
    duration = 100  # milliseconds
    sample_rate = 44100
    samples = int(sample_rate * duration / 1000)
    wave = [int(32767 * 0.5 * math.sin(2 * math.pi * frequency * x / sample_rate)) for x in range(samples)]
    sound = pygame.mixer.Sound(buffer=bytes(wave))
    sound.set_volume(0.3)
    return sound

def generate_explosion_sound():
    # Create a noise-like sound
    duration = 200  # milliseconds
    sample_rate = 44100
    samples = int(sample_rate * duration / 1000)
    wave = [int(32767 * 0.5 * random.random()) for x in range(samples)]
    sound = pygame.mixer.Sound(buffer=bytes(wave))
    sound.set_volume(0.5)
    return sound

def generate_game_over_sound():
    # Create a descending tone
    duration = 500  # milliseconds
    sample_rate = 44100
    samples = int(sample_rate * duration / 1000)
    wave = [int(32767 * 0.5 * math.sin(2 * math.pi * (440 - 440 * x/samples) * x / sample_rate)) for x in range(samples)]
    sound = pygame.mixer.Sound(buffer=bytes(wave))
    sound.set_volume(0.7)
    return sound

# Set up display
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Space Invaders")

# Colors
WHITE = (255, 255, 255)

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 50), pygame.SRCALPHA)
        pygame.draw.polygon(self.image, (255, 255, 0), [(25, 0), (50, 50), (0, 50)])  # Yellow triangle
        self.rect = self.image.get_rect(center=(400, 550))
        self.speed = 5  # Reduced by 50%
        self.fire_cooldown = 200  # 200ms = 0.2 seconds
        self.last_shot = 0

    def update(self, keys, dt):
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed * dt
        if keys[pygame.K_RIGHT] and self.rect.right < 800:
            self.rect.x += self.speed * dt

class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 25), pygame.SRCALPHA)
        pygame.draw.rect(self.image, (255, 0, 0), (20, 0, 10, 5))  # Top rectangle
        pygame.draw.rect(self.image, (255, 0, 0), (10, 5, 30, 5))  # Middle rectangle
        pygame.draw.rect(self.image, (255, 0, 0), (0, 10, 50, 5))  # Bottom rectangle
        pygame.draw.circle(self.image, (255, 0, 0), (15, 10), 5)  # Left circle
        pygame.draw.circle(self.image, (255, 0, 0), (35, 10), 5)  # Right circle
        self.rect = self.image.get_rect(center=(random.randint(0, 750), random.randint(-100, -50)))
        self.speed_x = 1  # Revert to original speed
        self.speed_y = 0

    def update(self, dt):
        self.rect.x += self.speed_x * dt
        self.rect.y += self.speed_y * dt
        if self.rect.right > 800 or self.rect.left < 0:
            self.speed_x = -self.speed_x
            self.rect.y += 50

class OvalEnemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((60, 30), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, (0, 255, 0), (0, 0, 60, 30))
        self.rect = self.image.get_rect(center=(random.randint(0, 750), random.randint(50, 100)))
        self.speed_x = 0.5  # Slower than red enemies
        self.fire_rate = random.randint(1500, 3000)  # Random fire rate between 1.5-3 seconds
        self.last_fired = pygame.time.get_ticks()
        self.move_direction = 1  # 1 for right, -1 for left

    def update(self, bullets, dt):
        # Movement
        self.rect.x += self.speed_x * self.move_direction * dt
        if self.rect.right > 800:
            self.move_direction = -1
        elif self.rect.left < 0:
            self.move_direction = 1
            
        # Firing
        now = pygame.time.get_ticks()
        if now - self.last_fired > self.fire_rate:
            self.last_fired = now
            bullet = EnemyBullet(self.rect.centerx, self.rect.bottom)
            bullets.add(bullet)
            all_sprites.add(bullet)
            generate_bullet_sound().play()
            # Set new random fire rate for next shot
            self.fire_rate = random.randint(1500, 3000)

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((5, 10))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 2.5  # Reduced by 50%

    def update(self, dt):
        self.rect.y -= self.speed * dt
        if self.rect.bottom < 0:
            self.kill()

class Explosion(pygame.sprite.Sprite):
    def __init__(self, center, color):
        super().__init__()
        self.images = []
        # Create explosion frames
        for i in range(1, 6):
            img = pygame.Surface((50 + i*10, 50 + i*10), pygame.SRCALPHA)
            pygame.draw.circle(img, color, (25 + i*5, 25 + i*5), 20 + i*5)
            self.images.append(img)
        self.index = 0
        self.image = self.images[self.index]
        self.rect = self.image.get_rect(center=center)
        self.animation_speed = 50  # ms per frame
        self.last_update = pygame.time.get_ticks()

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.last_update > self.animation_speed:
            self.last_update = now
            self.index += 1
            if self.index >= len(self.images):
                self.kill()
            else:
                center = self.rect.center
                self.image = self.images[self.index]
                self.rect = self.image.get_rect(center=center)

class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((5, 10))
        self.image.fill((0, 255, 0))  # Green bullet
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 2

    def update(self, dt):
        self.rect.y += self.speed * dt
        if self.rect.top > 600:
            self.kill()

# Sprite groups
all_sprites = pygame.sprite.Group()
enemies = pygame.sprite.Group()
oval_enemies = pygame.sprite.Group()
bullets = pygame.sprite.Group()
enemy_bullets = pygame.sprite.Group()

# Create player
player = Player()
all_sprites.add(player)

# Create enemies
for i in range(10):
    enemy = Enemy()
    all_sprites.add(enemy)
    enemies.add(enemy)

# Create oval enemies
for i in range(3):
    oval_enemy = OvalEnemy()
    all_sprites.add(oval_enemy)
    oval_enemies.add(oval_enemy)

# Game clock and FPS
clock = pygame.time.Clock()
FPS = 60  # Target frames per second

# Game loop
running = True
game_over = False
while running:
    dt = clock.tick(FPS) / 16.67  # Normalize to ~1 at 60 FPS
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            now = pygame.time.get_ticks()
            if event.key == pygame.K_SPACE and now - player.last_shot > player.fire_cooldown:
                bullet = Bullet(player.rect.centerx, player.rect.top)
                all_sprites.add(bullet)
                bullets.add(bullet)
                player.last_shot = now
                generate_bullet_sound().play()

    # Handle keyboard input
    keys = pygame.key.get_pressed()
    player.update(keys, dt)

    # Update game state
    for sprite in all_sprites:
        if isinstance(sprite, Player):
            sprite.update(keys, dt)
        elif isinstance(sprite, OvalEnemy):
            sprite.update(enemy_bullets, dt)
        elif isinstance(sprite, Explosion):
            sprite.update()
        else:
            sprite.update(dt)

    # Collision detection
    hits = pygame.sprite.groupcollide(bullets, enemies, True, True)
    for enemy in hits:
        explosion = Explosion(enemy.rect.center, (255, 0, 0))
        all_sprites.add(explosion)
        generate_explosion_sound().play()

    hits_oval = pygame.sprite.groupcollide(bullets, oval_enemies, True, True)
    for oval_enemy in hits_oval:
        explosion = Explosion(oval_enemy.rect.center, (0, 255, 0))
        all_sprites.add(explosion)
        generate_explosion_sound().play()

    # Check for player collision
    player_collision = (pygame.sprite.spritecollideany(player, enemies) or
                       pygame.sprite.spritecollideany(player, enemy_bullets) or
                       pygame.sprite.spritecollideany(player, oval_enemies))

    if player_collision:
        explosion = Explosion(player.rect.center, (255, 255, 0))
        all_sprites.add(explosion)
        generate_explosion_sound().play()
        player.kill()
        game_over = True

    # Handle game over state
    if game_over and not any(isinstance(s, Explosion) for s in all_sprites):
        generate_game_over_sound().play()
        end_screen_text = pygame.font.SysFont(None, 74).render("Game Over", True, WHITE)
        screen.blit(end_screen_text, (300, 300))
        pygame.display.flip()
        pygame.time.wait(3000)
        running = False

    # Check if all enemies are destroyed
    if not enemies and not oval_enemies and not any(isinstance(s, Explosion) for s in all_sprites):
        end_screen_text = pygame.font.SysFont(None, 74).render("All Enemies Destroyed!", True, WHITE)
        screen.blit(end_screen_text, (200, 300))
        pygame.display.flip()
        pygame.time.wait(3000)
        running = False

    # Render game
    screen.fill((0, 0, 0))
    all_sprites.draw(screen)
    pygame.display.flip()

pygame.quit()
sys.exit()
