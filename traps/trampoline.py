import pygame
from .base import Trap

class Trampoline(Trap):
    def __init__(self, pos, assets):
        super().__init__(pos, assets)
        self.status = 'idle'
        self.active_timer = 0

    def activate(self):
        if 'jump' in self.animations:
            self.status = 'jump'
            self.frame_index = 0
            self.active_timer = pygame.time.get_ticks()

    def update(self):
        if self.status == 'jump':
            animation = self.animations[self.status]
            self.frame_index += self.animation_speed
            if self.frame_index >= len(animation):
                self.status = 'idle'
                self.frame_index = 0
            self.image = animation[int(self.frame_index)]
        else:
            super().update()
