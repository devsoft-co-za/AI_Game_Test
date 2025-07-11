import pygame
import sys
from game.game_states.states import GameState, MainMenuState, PlayingState, GameOverState
from .asset_manager import AssetManager

class GameManager:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((800, 600))
        pygame.display.set_caption("Space Invaders")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Initialize asset manager
        self.assets = AssetManager()
        self.assets.preload_assets()
        
        # Game states
        self.states = {
            GameState.MAIN_MENU: MainMenuState(self),
            GameState.PLAYING: PlayingState(self),
            GameState.GAME_OVER: GameOverState(self)
        }
        self.current_state = GameState.MAIN_MENU
        
    def run(self):
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                self.states[self.current_state].handle_event(event)
            
            # Update current state
            self.states[self.current_state].update(dt)
            
            # Render current state
            self.screen.fill((0, 0, 0))
            self.states[self.current_state].render(self.screen)
            pygame.display.flip()
            
        pygame.quit()
        sys.exit()
        
    def change_state(self, new_state):
        self.current_state = new_state