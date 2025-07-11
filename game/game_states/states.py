import pygame
from enum import Enum

class GameState(Enum):
    MAIN_MENU = 1
    PLAYING = 2
    GAME_OVER = 3

class GameStateBase:
    def __init__(self, game_manager):
        self.game = game_manager
        self.font_large = pygame.font.SysFont(None, 72)
        self.font_small = pygame.font.SysFont(None, 36)
    
    def handle_event(self, event):
        pass
    
    def update(self, dt):
        pass
    
    def render(self, screen):
        pass

class MainMenuState(GameStateBase):
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            self.game.change_state(GameState.PLAYING)
    
    def render(self, screen):
        screen.fill((0, 0, 0))
        title = self.font_large.render("SPACE INVADERS", True, (255, 255, 255))
        instruction = self.font_small.render("Press any key to start", True, (255, 255, 255))
        screen.blit(title, (400 - title.get_width() // 2, 200))
        screen.blit(instruction, (400 - instruction.get_width() // 2, 300))

class PlayingState(GameStateBase):
    def __init__(self, game_manager):
        super().__init__(game_manager)
        # Game objects would be initialized here
        # For now we'll just show a placeholder
        
    def update(self, dt):
        # Update game objects
        pass
        
    def render(self, screen):
        screen.fill((0, 0, 0))
        status = self.font_small.render("GAME IN PROGRESS", True, (0, 255, 0))
        screen.blit(status, (400 - status.get_width() // 2, 300))

class GameOverState(GameStateBase):
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            self.game.change_state(GameState.MAIN_MENU)
    
    def render(self, screen):
        screen.fill((0, 0, 0))
        defeat = self.font_large.render("GAME OVER", True, (255, 0, 0))
        instruction = self.font_small.render("Press any key to restart", True, (255, 255, 255))
        screen.blit(defeat, (400 - defeat.get_width() // 2, 200))
        screen.blit(instruction, (400 - instruction.get_width() // 2, 300))