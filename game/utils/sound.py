import pygame
import random

def generate_bullet_sound():
    sound = pygame.mixer.Sound(buffer=bytearray())
    sound.set_volume(0.3)
    return sound

def generate_explosion_sound():
    sound = pygame.mixer.Sound(buffer=bytearray())
    sound.set_volume(0.5)
    return sound

def generate_game_over_sound():
    sound = pygame.mixer.Sound(buffer=bytearray())
    sound.set_volume(0.7)
    return sound