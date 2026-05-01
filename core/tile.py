import pygame
from settings import TILE_COLOR

class Tile(pygame.sprite.Sprite):
    def __init__(self, pos, size, surface=None):
        super().__init__()
        self.image = surface if surface else pygame.Surface((size, size))
        if not surface:
            self.image.fill(TILE_COLOR)
        self.rect = self.image.get_rect(topleft=pos)
