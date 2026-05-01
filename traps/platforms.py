import pygame
from .base import Trap

class Fan(Trap):
    def __init__(self, pos, assets):
        super().__init__(pos, assets)
        self.wind_rect = pygame.Rect(self.rect.x, self.rect.y - 128, self.rect.width, 128)

    def update(self):
        super().update()
        self.wind_rect.topleft = (self.rect.x, self.rect.y - 128)

class FallingPlatform(Trap):
    def __init__(self, pos, assets):
        super().__init__(pos, assets)
        self.trigger_timer = 0
        self.is_triggered = False
        self.is_falling = False
        self.velocity = 0

    def trigger(self):
        if not self.is_triggered:
            self.is_triggered = True
            self.trigger_timer = pygame.time.get_ticks()

    def update(self):
        super().update()
        from settings import GRAVITY, HEIGHT
        if self.is_triggered and not self.is_falling:
            if pygame.time.get_ticks() - self.trigger_timer >= 2000: # 2 seconds
                self.is_falling = True

        if self.is_falling:
            self.velocity += GRAVITY
            self.rect.y += self.velocity
            if self.rect.y > HEIGHT + 100:
                self.kill()
