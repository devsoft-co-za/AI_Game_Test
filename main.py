import pygame
import sys
from game.managers.game_manager import GameManager

def main():
    pygame.init()
    game = GameManager()
    game.run()
    
if __name__ == "__main__":
    main()