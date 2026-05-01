import pygame

class Fruit(pygame.sprite.Sprite):
    def __init__(self, pos, frames):
        super().__init__()
        self.frames = frames
        self.frame_index = 0
        self.animation_speed = 0.35
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect(topleft=pos)

    def animate(self):
        self.frame_index += self.animation_speed
        if self.frame_index >= len(self.frames):
            self.frame_index = 0
        self.image = self.frames[int(self.frame_index)]

    def update(self):
        self.animate()

class CollectedEffect(pygame.sprite.Sprite):
    def __init__(self, pos, frames):
        super().__init__()
        self.frames = frames
        self.frame_index = 0
        self.animation_speed = 0.15
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect(center=pos)

    def animate(self):
        self.frame_index += self.animation_speed
        if self.frame_index >= len(self.frames):
            self.kill()
        else:
            self.image = self.frames[int(self.frame_index)]

    def update(self):
        self.animate()
