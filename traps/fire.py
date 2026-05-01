import pygame
from .base import Trap

class Fire(Trap):
    def __init__(self, pos, assets):
        super().__init__(pos, assets)
        self.timer = 0
        self.interval = 2000 # 2 seconds
        self.is_on = True

    def toggle(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.timer >= self.interval:
            self.is_on = not self.is_on
            self.status = 'on' if self.is_on else 'off'
            self.timer = current_time

    def update(self):
        self.toggle()
        super().update()
