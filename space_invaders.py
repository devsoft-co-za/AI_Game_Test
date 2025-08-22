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
    wave = [int(127 * math.sin(2 * math.pi * frequency * x / sample_rate)) + 128 for x in range(samples)]
    sound = pygame.mixer.Sound(buffer=bytes(wave))
    sound.set_volume(0.3)
    return sound

def generate_explosion_sound():
    # Create a noise-like sound
    duration = 200  # milliseconds
    sample_rate = 44100
    samples = int(sample_rate * duration / 1000)
    wave = [int(127 * random.random()) + 128 for x in range(samples)]
    sound = pygame.mixer.Sound(buffer=bytes(wave))
    sound.set_volume(0.5)
    return sound

def generate_game_over_sound():
    # Create a descending tone
    duration = 500  # milliseconds
    sample_rate = 44100
    samples = int(sample_rate * duration / 1000)
    wave = [int(127 * math.sin(2 * math.pi * (440 - 440 * x/samples) * x / sample_rate)) + 128 for x in range(samples)]
    sound = pygame.mixer.Sound(buffer=bytes(wave))
    sound.set_volume(0.7)
    return sound

# Set up display
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Space Invaders")

# Colors
WHITE = (255, 255, 255)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)

# Fonts
FONT_LARGE = pygame.font.SysFont(None, 74)
FONT_SMALL = pygame.font.SysFont(None, 36)

# Game state
game_state = "start"
current_level = 1
MAX_LEVELS = 10  # 9 regular levels + 1 bonus level
current_hearts = 3  # Initialize hearts
current_shoot_pattern = 0  # Track power-up state globally

class Player(pygame.sprite.Sprite):
    """
    Represents the player's spacecraft with movement and shooting capabilities.
    
    Attributes:
        image (Surface): Triangular ship visualization
        rect (Rect): Position and collision boundaries
        speed (int): Horizontal movement speed
        fire_cooldown (int): Minimum time between shots (ms)
        last_shot (int): Timestamp of last fired bullet
    """
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 50), pygame.SRCALPHA)
        pygame.draw.polygon(self.image, (255, 255, 0), [(25, 0), (50, 50), (0, 50)])  # Yellow triangle
        self.rect = self.image.get_rect(center=(400, 550))
        self.speed = 5  # Reduced by 50%
        self.fire_cooldown = 200  # 200ms = 0.2 seconds
        self.last_shot = 0
        self.shoot_pattern = 0  # 0=single, 1=double, 2=triple, 3=four-way

    def update(self, keys, dt):
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed * dt
        if keys[pygame.K_RIGHT] and self.rect.right < 800:
            self.rect.x += self.speed * dt
        if keys[pygame.K_UP] and self.rect.top > 0:
            self.rect.y -= self.speed * dt
        if keys[pygame.K_DOWN] and self.rect.bottom < 600:
            self.rect.y += self.speed * dt

    def shoot(self, bullets_group, all_sprites):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.fire_cooldown:
            self.last_shot = now
            if self.shoot_pattern == 0:  # Single
                bullet = Bullet(self.rect.centerx, self.rect.top, 0, -1)
                bullets_group.add(bullet)
                all_sprites.add(bullet)
            elif self.shoot_pattern == 1:  # Double
                bullet1 = Bullet(self.rect.centerx - 10, self.rect.top, 0, -1)
                bullet2 = Bullet(self.rect.centerx + 10, self.rect.top, 0, -1)
                bullets_group.add(bullet1, bullet2)
                all_sprites.add(bullet1, bullet2)
            elif self.shoot_pattern == 2:  # Triple
                bullet1 = Bullet(self.rect.centerx, self.rect.top, 0, -1)
                bullet2 = Bullet(self.rect.centerx - 15, self.rect.top, -0.5, -1)
                bullet3 = Bullet(self.rect.centerx + 15, self.rect.top, 0.5, -1)
                bullets_group.add(bullet1, bullet2, bullet3)
                all_sprites.add(bullet1, bullet2, bullet3)
            elif self.shoot_pattern == 3:  # Four-way
                bullet1 = Bullet(self.rect.centerx, self.rect.top, 0, -1)
                bullet2 = Bullet(self.rect.centerx, self.rect.top, 0, 1)
                bullet3 = Bullet(self.rect.centerx, self.rect.top, -1, 0)
                bullet4 = Bullet(self.rect.centerx, self.rect.top, 1, 0)
                bullets_group.add(bullet1, bullet2, bullet3, bullet4)
                all_sprites.add(bullet1, bullet2, bullet3, bullet4)
            elif self.shoot_pattern == 4:  # Eight-way
                directions = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]
                for dx, dy in directions:
                    bullet = Bullet(self.rect.centerx, self.rect.centery, dx, dy)
                    bullets_group.add(bullet)
                    all_sprites.add(bullet)
            elif self.shoot_pattern >= 5:  # Fully powered - use eight-way
                directions = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]
                for dx, dy in directions:
                    bullet = Bullet(self.rect.centerx, self.rect.centery, dx, dy)
                    bullets_group.add(bullet)
                    all_sprites.add(bullet)
            generate_bullet_sound().play()

class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 25), pygame.SRCALPHA)
        pygame.draw.rect(self.image, (255, 0, 0), (20, 0, 10, 5))  # Top rectangle
        pygame.draw.rect(self.image, (255, 0, 0), (10, 5, 30, 5))  # Middle rectangle
        pygame.draw.rect(self.image, (255, 0, 0), (0, 10, 50, 5))  # Bottom rectangle
        pygame.draw.circle(self.image, (255, 0, 0), (15, 10), 5)  # Left circle
        pygame.draw.circle(self.image, (255, 0, 0), (35, 10), 5)  # Right circle
        self.rect = self.image.get_rect(center=(random.randint(50, 750), random.randint(50, 250)))  # Increased max y to 250
        self.speed_x = 1  # Revert to original speed
        self.speed_y = 0

    def update(self, dt):
        self.rect.x += self.speed_x * dt
        self.rect.y += self.speed_y * dt
        if self.rect.right > 800 or self.rect.left < 0:
            self.speed_x = -self.speed_x
            self.rect.y += 50

class OvalEnemy(pygame.sprite.Sprite):
    """
    Advanced enemy type that moves horizontally and fires projectiles.
    
    Attributes:
        image (Surface): Elliptical shape visualization
        fire_rate (int): Base time between shots (ms)
        move_direction (int): Current horizontal movement direction
    """
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((60, 30), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, (0, 255, 0), (0, 0, 60, 30))
        self.rect = self.image.get_rect(center=(random.randint(50, 750), random.randint(50, 200)))  # Adjusted y position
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
    def __init__(self, x, y, dx, dy):
        super().__init__()
        self.image = pygame.Surface((5, 10))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect(center=(x, y))
        self.dx = dx
        self.dy = dy
        self.speed = 2.5

    def update(self, dt):
        self.rect.x += self.dx * self.speed * dt
        self.rect.y += self.dy * self.speed * dt
        if self.rect.bottom < 0 or self.rect.top > 600 or self.rect.left < 0 or self.rect.right > 800:
            self.kill()

class PowerUp(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((20, 20))
        self.image.fill((0, 0, 255))  # Blue square
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, 780)
        self.rect.y = 0
        self.speed = 2

    def update(self, dt):
        self.rect.y += self.speed * dt
        if self.rect.top > 600:
            self.kill()

class HeartPowerUp(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((20, 20))
        self.image.fill((255, 0, 0))  # Red square
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, 780)
        self.rect.y = 0
        self.speed = 2

    def update(self, dt):
        self.rect.y += self.speed * dt
        if self.rect.top > 600:
            self.kill()

class Explosion(pygame.sprite.Sprite):
    """
    Animated explosion effect when objects are destroyed.
    
    Attributes:
        images (list): Sequence of expanding circle surfaces
        animation_speed (int): Time between frame changes (ms)
    """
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
        self.image = pygame.Surface((7, 12))
        self.image.fill((0, 255, 0))
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 2
        self.homing = False
        
    def update(self, dt):
        if self.homing and hasattr(player, 'rect'):
            dx = player.rect.centerx - self.rect.centerx
            dy = player.rect.centery - self.rect.centery
            dist = math.hypot(dx, dy)
            if dist != 0:
                self.rect.x += (dx/dist) * self.speed * dt
                self.rect.y += (dy/dist) * self.speed * dt
        else:
            self.rect.y += self.speed * dt
            
        if self.rect.top > 600:
            self.kill()

class FastEnemy(Enemy):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((30, 15), pygame.SRCALPHA)  # Smaller
        pygame.draw.rect(self.image, (255, 150, 0), (0, 0, 30, 15))  # Orange
        self.speed_x = 2.5 + random.random()  # Faster and variable speed

class TeleportEnemy(OvalEnemy):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, (255, 0, 255), (0, 0, 40, 40))  # Purple
        self.teleport_cooldown = 3000
        self.last_teleport = 0
        
    def update(self, bullets, dt):
        super().update(bullets, dt)
        now = pygame.time.get_ticks()
        if now - self.last_teleport > self.teleport_cooldown:
            self.rect.center = (random.randint(50, 750), random.randint(50, 250))
            self.last_teleport = now

class SwarmEnemy(Enemy):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((25, 25), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (0, 255, 255), (12, 12), 12)
        self.rect = self.image.get_rect(center=(random.randint(50, 750), random.randint(50, 250)))
        self.speed_x = 1.8
        self.split = False
        self.generation = 0  # Add generation tracking

    def kill(self):
        if not self.split and self.generation < 2 and random.random() < 0.5:
            self.split = True
            for _ in range(2):
                mini = SwarmEnemy()
                mini.generation = self.generation + 1  # Increment generation
                mini.image = pygame.transform.scale(self.image, (15, 15))
                mini.rect = mini.image.get_rect(center=self.rect.center)  # Proper rect update
                mini.speed_x = self.speed_x * 1.5
                enemies.add(mini)
                all_sprites.add(mini)
        super().kill()

class FinalBoss(OvalEnemy):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((100, 50), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, (0, 255, 0), (0, 0, 100, 50))
        self.rect = self.image.get_rect(center=(400, 50))
        self.speed_x = random.uniform(1.0, 2.0)  # Random horizontal speed
        self.speed_y = random.uniform(0.5, 1.0)  # Random vertical speed
        self.fire_rate = 500  # Faster shooting (ms)
        self.move_direction_x = random.choice([-1, 1])
        self.move_direction_y = random.choice([-1, 1])
        self.health = 5  # 5 hearts
        self.direction_change_timer = 0
        self.direction_change_interval = random.randint(1000, 3000)  # 1-3 seconds

    def update(self, bullets, dt):
        # Update direction change timer
        self.direction_change_timer += dt
        if self.direction_change_timer > self.direction_change_interval:
            # Randomly change direction
            if random.random() < 0.3:
                self.move_direction_x *= -1
            if random.random() < 0.3:
                self.move_direction_y *= -1
            # Randomly adjust speeds
            self.speed_x = random.uniform(1.0, 2.0)
            self.speed_y = random.uniform(0.5, 1.0)
            self.direction_change_timer = 0
            self.direction_change_interval = random.randint(1000, 3000)
        
        # Apply movement
        self.rect.x += self.speed_x * self.move_direction_x * dt
        self.rect.y += self.speed_y * self.move_direction_y * dt
        
        # Boundary checks with random bounces
        if self.rect.right > 800:
            self.move_direction_x = -1
            if random.random() < 0.5:
                self.move_direction_y = random.choice([-1, 1])
        elif self.rect.left < 0:
            self.move_direction_x = 1
            if random.random() < 0.5:
                self.move_direction_y = random.choice([-1, 1])
        
        if self.rect.top < 50:  # Keep boss away from top edge
            self.move_direction_y = 1
            if random.random() < 0.5:
                self.move_direction_x = random.choice([-1, 1])
        elif self.rect.bottom > 300:  # Keep boss in upper part of screen
            self.move_direction_y = -1
            if random.random() < 0.5:
                self.move_direction_x = random.choice([-1, 1])

        # Shooting logic
        now = pygame.time.get_ticks()
        if now - self.last_fired > self.fire_rate:
            self.last_fired = now
            # Random number of bullets (1-5)
            num_bullets = random.randint(1, 5)
            for i in range(num_bullets):
                # Random angles
                angle = random.uniform(-45, 45)
                bullet = EnemyBullet(self.rect.centerx, self.rect.bottom)
                bullet.speed = random.uniform(2, 4)
                bullets.add(bullet)
                all_sprites.add(bullet)
            generate_bullet_sound().play()

class MegaBoss(FinalBoss):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((150, 75), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, (255, 0, 0), (0, 0, 150, 75))  # Red
        self.health = 7  # 7 hearts
        self.shield = True
        # Override speeds for more aggressive movement
        self.speed_x = random.uniform(1.5, 2.5)
        self.speed_y = random.uniform(0.8, 1.5)
        self.teleport_timer = 0
        self.teleport_interval = random.randint(2000, 5000)  # 2-5 seconds
        
    def update(self, bullets, dt):
        # Add teleportation ability
        self.teleport_timer += dt
        if self.teleport_timer > self.teleport_interval and random.random() < 0.7:
            self.rect.centerx = random.randint(100, 700)
            self.rect.centery = random.randint(50, 200)
            self.teleport_timer = 0
            self.teleport_interval = random.randint(2000, 5000)
        
        # Use parent class update for movement
        super().update(bullets, dt)
        
        # Shield logic
        if self.shield and self.health <= 3:
            self.image.fill((0, 0, 0, 0))
            pygame.draw.ellipse(self.image, (255, 0, 0), (0, 0, 150, 75))
            self.shield = False
            
        # Random attack patterns
        if random.random() < 0.03:  # More frequent attacks
            attack_type = random.choice(['spiral', 'spread', 'burst'])
            
            if attack_type == 'spiral':
                for angle in range(0, 360, 15):
                    bullet = EnemyBullet(self.rect.centerx, self.rect.bottom)
                    bullet.speed = random.uniform(3, 5)
                    bullet.image.fill((255, 0, 0))
                    bullets.add(bullet)
                    all_sprites.add(bullet)
            elif attack_type == 'spread':
                for angle in range(-60, 61, 15):
                    bullet = EnemyBullet(self.rect.centerx, self.rect.bottom)
                    bullet.speed = random.uniform(2, 4)
                    bullet.image.fill((255, 0, 0))
                    bullets.add(bullet)
                    all_sprites.add(bullet)
            elif attack_type == 'burst':
                for _ in range(random.randint(5, 10)):
                    bullet = EnemyBullet(self.rect.centerx, self.rect.bottom)
                    bullet.speed = random.uniform(2, 4)
                    bullet.image.fill((255, 0, 0))
                    bullets.add(bullet)
                    all_sprites.add(bullet)

class OmegaBoss(MegaBoss):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((200, 100), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, (255, 255, 0), (0, 0, 200, 100))  # Yellow
        self.health = 9  # 9 hearts
        self.phase = 1
        self.rotating_shields = []
        # Even faster and more erratic movement
        self.speed_x = random.uniform(2.0, 3.0)
        self.speed_y = random.uniform(1.0, 2.0)
        self.phase_change_health = 5  # Change phase when health drops to this
        
    def kill(self):
        # Clean up rotating shields when the boss is killed
        for shield in self.rotating_shields:
            if hasattr(shield, 'kill'):
                shield.kill()
        self.rotating_shields.clear()
        super().kill()
        
    def update(self, bullets, dt):
        # Check for phase change
        if self.health <= self.phase_change_health and self.phase == 1:
            self.phase = 2
            # Change appearance and behavior in phase 2
            self.image.fill((0, 0, 0, 0))
            pygame.draw.ellipse(self.image, (255, 100, 0), (0, 0, 200, 100))  # Orange
        
        # More aggressive teleportation in phase 2
        if self.phase == 2:
            self.teleport_interval = random.randint(1000, 3000)  # 1-3 seconds
        
        super().update(bullets, dt)
        
        # Phase 2: Rotating shields
        if self.phase == 2:
            # Update existing shields
            for shield in self.rotating_shields[:]:
                if hasattr(shield, 'kill'):
                    shield.kill()
            self.rotating_shields.clear()
            
            # Create new rotating shields
            for i in range(8):
                angle = (pygame.time.get_ticks() * 0.2 + i * 45) % 360
                radius = 120
                shield = pygame.sprite.Sprite()
                shield.image = pygame.Surface((25, 25), pygame.SRCALPHA)
                pygame.draw.circle(shield.image, (0, 255, 255), (12, 12), 12)
                shield.rect = shield.image.get_rect(
                    center=(self.rect.centerx + math.cos(math.radians(angle)) * radius,
                            self.rect.centery + math.sin(math.radians(angle)) * radius))
                self.rotating_shields.append(shield)
                all_sprites.add(shield)
                
        # More frequent and varied attacks
        if random.random() < 0.05:  # Even more frequent attacks
            attack_type = random.choice(['homing', 'ring', 'random_spread'])
            
            if attack_type == 'homing':
                for _ in range(random.randint(2, 4)):
                    bullet = EnemyBullet(self.rect.centerx, self.rect.bottom)
                    bullet.speed = random.uniform(1.5, 2.5)
                    bullet.image.fill((255, 255, 0))
                    bullet.homing = True
                    bullets.add(bullet)
                    all_sprites.add(bullet)
            elif attack_type == 'ring':
                for angle in range(0, 360, 15):
                    bullet = EnemyBullet(self.rect.centerx, self.rect.centery)
                    bullet.speed = 3
                    bullet.image.fill((255, 255, 0))
                    bullets.add(bullet)
                    all_sprites.add(bullet)
            elif attack_type == 'random_spread':
                for _ in range(random.randint(8, 15)):
                    angle = random.uniform(-90, 90)
                    bullet = EnemyBullet(self.rect.centerx, self.rect.bottom)
                    bullet.speed = random.uniform(2, 4)
                    bullet.image.fill((255, 255, 0))
                    bullets.add(bullet)
                    all_sprites.add(bullet)

# Sprite groups
all_sprites = pygame.sprite.Group()
enemies = pygame.sprite.Group()
oval_enemies = pygame.sprite.Group()
bullets = pygame.sprite.Group()
enemy_bullets = pygame.sprite.Group()
powerups = pygame.sprite.Group()
heart_powerups = pygame.sprite.Group()

# Create player
player = Player()
all_sprites.add(player)

def create_enemies(level):
    enemies = pygame.sprite.Group()
    oval_enemies = pygame.sprite.Group()
    
    # Bonus level (level 10)
    if level == 10:
        # Add all three bosses
        final_boss = FinalBoss()
        final_boss.rect.center = (200, 100)
        mega_boss = MegaBoss()
        mega_boss.rect.center = (400, 100)
        omega_boss = OmegaBoss()
        omega_boss.rect.center = (600, 100)
        oval_enemies.add(final_boss, mega_boss, omega_boss)
        
        # Add all enemy types
        # Regular enemies
        for _ in range(5):
            enemy = Enemy()
            enemy.rect.center = (random.randint(50, 750), random.randint(300, 400))
            enemies.add(enemy)
        
        # Fast enemies: ensure they're above y=450
        for _ in range(5):
            enemy = FastEnemy()
            enemy.rect.center = (random.randint(50, 750), random.randint(400, 450))
            enemies.add(enemy)
        
        # Swarm enemies
        for _ in range(5):
            enemy = SwarmEnemy()
            enemy.rect.center = (random.randint(50, 750), random.randint(200, 300))
            enemies.add(enemy)
        
        # Teleport enemies
        for _ in range(5):
            enemy = TeleportEnemy()
            enemy.rect.center = (random.randint(50, 750), random.randint(100, 200))
            enemies.add(enemy)
        
        # Oval enemies: ensure they're above y=450
        for _ in range(5):
            enemy = OvalEnemy()
            enemy.rect.center = (random.randint(50, 750), random.randint(350, 450))
            oval_enemies.add(enemy)
    # Boss levels
    elif level % 3 == 0:
        boss_class = [FinalBoss, MegaBoss, OmegaBoss][(level//3)-1]
        boss = boss_class()
        oval_enemies.add(boss)
    else:
        # Scaling parameters
        base_count = 5 + level * 2
        speed_scale = 1 + 0.15 * level
        fire_rate_scale = max(500, 2500 - 200 * level)
        
        # Enemy composition
        for _ in range(base_count + level):
            if level < 5:
                enemy = Enemy() if random.random() < 0.7 else FastEnemy()
            elif level < 7:
                enemy = FastEnemy() if random.random() < 0.6 else SwarmEnemy()
            else:
                enemy = TeleportEnemy() if random.random() < 0.5 else SwarmEnemy()
                
            enemy.speed_x *= speed_scale
            enemies.add(enemy)
            
        # Special enemies
        if level > 4:
            for _ in range(1 + level//2):
                oval = TeleportEnemy() if level > 6 else OvalEnemy()
                oval.speed_x *= speed_scale
                oval.fire_rate = fire_rate_scale
                oval_enemies.add(oval)
    
    return enemies, oval_enemies

# Create initial enemies
enemies, oval_enemies = create_enemies(current_level)
all_sprites.add(enemies, oval_enemies)

# Create oval enemies
for i in range(3):
    oval_enemy = OvalEnemy()
    all_sprites.add(oval_enemy)
    oval_enemies.add(oval_enemy)

def show_start_screen():
    screen.fill((0, 0, 0))
    title = FONT_LARGE.render("SPACE INVADERS", True, WHITE)
    story = [
        "The year is 2142. Alien forces have breached",
        "Earth's defenses. As humanity's last hope,",
        "you must pilot the experimental X-17 Thunderbolt",
        "through waves of alien invaders. Survive 10 levels",
        "to save our planet!",
        "",
        "Press any key to begin..."
    ]
    
    screen.blit(title, (200, 100))
    y = 200
    for line in story:
        text = FONT_SMALL.render(line, True, WHITE)
        screen.blit(text, (100, y))
        y += 40
    pygame.display.flip()

def show_level_transition():
    screen.fill((0, 0, 0))
    text = FONT_LARGE.render(f"Level {current_level} Cleared!", True, GREEN)
    screen.blit(text, (200, 250))
    text = FONT_SMALL.render("Press any key to continue...", True, WHITE)
    screen.blit(text, (280, 350))
    pygame.display.flip()

def show_bonus_unlocked_screen():
    screen.fill((0, 0, 0))
    text = FONT_LARGE.render("BONUS LEVEL UNLOCKED!", True, (255, 215, 0))  # Gold color
    screen.blit(text, (150, 250))
    text = FONT_SMALL.render("Prepare for the ultimate challenge!", True, WHITE)
    screen.blit(text, (220, 350))
    text = FONT_SMALL.render("Press any key to continue...", True, WHITE)
    screen.blit(text, (280, 400))
    pygame.display.flip()

def show_defeat_screen():
    screen.fill((0, 0, 0))
    text = FONT_LARGE.render("MISSION FAILED", True, (255, 0, 0))
    screen.blit(text, (200, 250))
    text = FONT_SMALL.render("The aliens have overwhelmed our defenses!", True, WHITE)
    screen.blit(text, (150, 350))
    text = FONT_SMALL.render("Press any key to try again...", True, WHITE)
    screen.blit(text, (250, 400))
    pygame.display.flip()

def show_victory_screen():
    screen.fill((0, 0, 0))
    text = FONT_LARGE.render("EARTH SAVED!", True, GREEN)
    screen.blit(text, (250, 200))
    text = FONT_SMALL.render("You've defeated the alien threat!", True, WHITE)
    screen.blit(text, (220, 300))
    text = FONT_SMALL.render("Press any key to play the BONUS LEVEL!", True, (255, 215, 0))  # Gold color
    screen.blit(text, (180, 400))
    
    # Add fireworks animation
    now = pygame.time.get_ticks()
    if not hasattr(show_victory_screen, "fireworks"):
        show_victory_screen.fireworks = []
    
    # Create new firework every 500ms
    if len(show_victory_screen.fireworks) < 5 and now % 500 < 50:
        show_victory_screen.fireworks.append({
            "pos": [random.randint(100, 700), 600],
            "color": (random.randint(0,255), random.randint(0,255), random.randint(0,255)),
            "particles": []
        })
    
    # Update and draw fireworks
    for fw in show_victory_screen.fireworks[:]:
        # Draw main shell
        pygame.draw.circle(screen, fw["color"], (int(fw["pos"][0]), int(fw["pos"][1])), 5)
        
        # Add particles
        if random.random() < 0.3:
            fw["particles"].append({
                "pos": fw["pos"][:],
                "vel": [random.uniform(-3,3), random.uniform(-5,0)],
                "life": 30
            })
        
        # Update particles
        for p in fw["particles"][:]:
            p["pos"][0] += p["vel"][0]
            p["pos"][1] += p["vel"][1]
            p["life"] -= 1
            pygame.draw.circle(screen, fw["color"], (int(p["pos"][0]), int(p["pos"][1])), 2)
            if p["life"] <= 0:
                fw["particles"].remove(p)
        
        fw["pos"][1] -= 2
        if fw["pos"][1] < -20:
            show_victory_screen.fireworks.remove(fw)
    
    pygame.display.flip()

# Game clock and FPS
clock = pygame.time.Clock()
FPS = 60  # Target frames per second

# Power-up variables
last_powerup_time = 0
powerup_spawn_interval = 5000  # 5 seconds
last_heart_powerup_time = 0
heart_powerup_spawn_interval = 60000  # 60 seconds (once per minute)

# Game loop
running = True
game_over = False
while running:
    dt = clock.tick(FPS) / 16.67
    
    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if game_state == "start":
                game_state = "playing"
                current_hearts = 3  # Reset hearts on new game
            elif game_state == "level_complete" and current_level < MAX_LEVELS:
                current_level += 1
                game_state = "playing"
                # Reset game state for new level
                all_sprites.empty()
                enemies, oval_enemies = create_enemies(current_level)
                bullets = pygame.sprite.Group()
                enemy_bullets = pygame.sprite.Group()
                powerups = pygame.sprite.Group()
                heart_powerups = pygame.sprite.Group()
                player = Player()
                player.shoot_pattern = min(current_shoot_pattern, 4)  # Cap at maximum pattern
                all_sprites.add(player, enemies, oval_enemies)
            elif game_state == "bonus_unlocked":
                current_level += 1
                game_state = "playing"
                # Reset game state for bonus level
                all_sprites.empty()
                enemies, oval_enemies = create_enemies(current_level)
                bullets = pygame.sprite.Group()
                enemy_bullets = pygame.sprite.Group()
                powerups = pygame.sprite.Group()
                heart_powerups = pygame.sprite.Group()
                player = Player()
                player.shoot_pattern = min(current_shoot_pattern, 4)  # Cap at maximum pattern
                all_sprites.add(player, enemies, oval_enemies)
            elif game_state in ("victory", "game_over"):
                # Reset game state
                game_state = "start"
                current_level = 1
                current_hearts = 3  # Reset hearts on restart
                current_shoot_pattern = 0  # Reset pattern
                all_sprites.empty()
                enemies, oval_enemies = create_enemies(current_level)
                bullets = pygame.sprite.Group()
                enemy_bullets = pygame.sprite.Group()
                powerups = pygame.sprite.Group()
                player = Player()
                player.shoot_pattern = min(current_shoot_pattern, 4)  # Cap at maximum pattern
                all_sprites.add(player, enemies, oval_enemies)
                game_over = False
            
            if game_state == "playing":
                now = pygame.time.get_ticks()
                if event.key == pygame.K_SPACE and now - player.last_shot > player.fire_cooldown:
                    player.shoot(bullets, all_sprites)
                # Add ENTER hotkey to force level completion for testing
                elif event.key == pygame.K_RETURN:
                    # Clear all enemies and bullets to trigger level completion
                    for enemy in list(enemies):
                        enemy.kill()
                    for oval_enemy in list(oval_enemies):
                        oval_enemy.kill()
                    for bullet in list(enemy_bullets):
                        bullet.kill()
                    print("DEBUG: Force level completion triggered")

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
        elif isinstance(sprite, (PowerUp, HeartPowerUp)):
            sprite.update(dt)
        else:
            sprite.update(dt)

    # Spawn power-ups
    current_time = pygame.time.get_ticks()
    if current_time - last_powerup_time > powerup_spawn_interval and random.random() < 0.01:
        powerup = PowerUp()
        all_sprites.add(powerup)
        powerups.add(powerup)
        last_powerup_time = current_time
    
    # Spawn heart power-ups approximately once per minute
    if current_time - last_heart_powerup_time > heart_powerup_spawn_interval and random.random() < 0.01:
        heart_powerup = HeartPowerUp()
        all_sprites.add(heart_powerup)
        heart_powerups.add(heart_powerup)
        last_heart_powerup_time = current_time

    # Collision detection
    hits = pygame.sprite.groupcollide(bullets, enemies, True, True)
    for enemy in hits:
        explosion = Explosion(enemy.rect.center, (255, 0, 0))
        all_sprites.add(explosion)
        generate_explosion_sound().play()

    # Handle boss collisions
    for bullet in bullets:
        boss_hits = pygame.sprite.spritecollide(bullet, oval_enemies, False)
        for boss in boss_hits:
            if isinstance(boss, (FinalBoss, MegaBoss, OmegaBoss)):
                bullet.kill()
                boss.health -= 1
                if boss.health <= 0:
                    boss.kill()
                    explosion = Explosion(boss.rect.center, (0, 255, 0))
                    all_sprites.add(explosion)
                    generate_explosion_sound().play()
                break

    # Handle regular oval enemies
    hits_oval = pygame.sprite.groupcollide(bullets, oval_enemies, True, True)
    for oval_enemy in hits_oval:
        # Make sure it's not a boss (they're handled above)
        if not isinstance(oval_enemy, (FinalBoss, MegaBoss, OmegaBoss)):
            explosion = Explosion(oval_enemy.rect.center, (0, 255, 0))
            all_sprites.add(explosion)
            generate_explosion_sound().play()

    # Check for power-up collection
    powerup_hits = pygame.sprite.groupcollide(powerups, pygame.sprite.Group(player), True, False)
    if powerup_hits:
        if player.shoot_pattern < 4:  # Allow upgrades up to pattern 4
            player.shoot_pattern += 1
        # Pattern 5 and beyond remain at maximum (pattern 4)
        current_shoot_pattern = min(player.shoot_pattern, 4)  # Cap at maximum
    
    # Check for heart power-up collection
    heart_powerup_hits = pygame.sprite.groupcollide(heart_powerups, pygame.sprite.Group(player), True, False)
    if heart_powerup_hits:
        # Add a life, but cap it at a maximum if needed
        current_hearts += 1

    # Check for player collision
    player_collision = (pygame.sprite.spritecollideany(player, enemies) or
                       pygame.sprite.spritecollideany(player, enemy_bullets) or
                       pygame.sprite.spritecollideany(player, oval_enemies))

    if player_collision:
        explosion = Explosion(player.rect.center, (255, 255, 0))
        all_sprites.add(explosion)
        generate_explosion_sound().play()
        player.kill()
        current_hearts -= 1  # Decrease hearts
        
        if current_hearts > 0:
            # Restart current level
            game_state = "playing"
            all_sprites.empty()
            enemies, oval_enemies = create_enemies(current_level)
            bullets = pygame.sprite.Group()
            enemy_bullets = pygame.sprite.Group()
            powerups = pygame.sprite.Group()
            player = Player()
            # Reset to single shot when respawning
            player.shoot_pattern = 0
            current_shoot_pattern = 0
            all_sprites.add(player, enemies, oval_enemies)
        else:
            game_over = True

    # Handle game over state
    if game_over and not any(isinstance(s, Explosion) for s in all_sprites):
        generate_game_over_sound().play()
        game_state = "game_over"  # Transition to game over screen
        current_level = 1
        all_sprites.empty()
        enemies, oval_enemies = create_enemies(current_level)
        bullets = pygame.sprite.Group()
        enemy_bullets = pygame.sprite.Group()
        powerups = pygame.sprite.Group()
        player = Player()
        all_sprites.add(player, enemies, oval_enemies)
        game_over = False

    # Robust check for level completion
    if game_state == "playing":
        # Check if all enemies are truly gone by checking all relevant groups
        # Check if enemies group is empty
        enemies_empty = len(enemies) == 0
        # Check if oval_enemies group is empty
        oval_enemies_empty = len(oval_enemies) == 0
        # Check if there are no enemy bullets
        enemy_bullets_empty = len(enemy_bullets) == 0
        # Check if there are no active explosions
        no_explosions = not any(isinstance(s, Explosion) for s in all_sprites)
        
        # Debug print to help identify the issue
        # print(f"Enemies: {len(enemies)}, Oval Enemies: {len(oval_enemies)}, Enemy Bullets: {len(enemy_bullets)}, Explosions: {no_explosions}")
        
        # Check if all conditions are met
        if enemies_empty and oval_enemies_empty and enemy_bullets_empty and no_explosions:
            # Debug print
            print(f"Level {current_level} completion conditions met")
            if current_level == MAX_LEVELS:
                game_state = "victory"
                show_victory_screen()
            elif current_level == MAX_LEVELS - 1:  # After beating level 9
                game_state = "bonus_unlocked"
                show_bonus_unlocked_screen()
            else:
                game_state = "level_complete"
                show_level_transition()

    # Render appropriate screen
    if game_state == "playing":
        screen.fill((0, 0, 0))
        all_sprites.draw(screen)
        
        # Draw player hearts
        heart_size = 20
        heart_spacing = 30
        for i in range(current_hearts):
            x = 20 + i * heart_spacing
            y = 20
            # Draw red circle for heart
            pygame.draw.circle(screen, (255, 0, 0), 
                             (x + heart_size//2, y + heart_size//2), 
                             heart_size//2)
        
        # Draw boss hearts if a boss is present
        for boss in oval_enemies:
            if isinstance(boss, (FinalBoss, MegaBoss, OmegaBoss)):
                # Draw boss hearts in top right corner
                for i in range(boss.health):
                    x = 780 - i * heart_spacing
                    y = 20
                    # Draw purple circle for boss heart
                    pygame.draw.circle(screen, (128, 0, 128), 
                                     (x - heart_size//2, y + heart_size//2), 
                                     heart_size//2)
                break  # Only draw for one boss at a time
    elif game_state == "start":
        show_start_screen()
    elif game_state == "level_complete":
        show_level_transition()
    elif game_state == "victory":
        show_victory_screen()
    elif game_state == "bonus_unlocked":
        show_bonus_unlocked_screen()
    elif game_state == "game_over":
        show_defeat_screen()
    
    pygame.display.flip()

pygame.quit()
sys.exit()
