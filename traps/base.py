import pygame

class Trap(pygame.sprite.Sprite):
    def __init__(self, pos, assets):
        super().__init__()
        self.animations = assets
        self.status = 'on' if 'on' in self.animations else (
                      'idle' if 'idle' in self.animations else list(self.animations.keys())[0])
        self.frame_index = 0
        self.animation_speed = 0.15
        
        self.image = self.animations[self.status][self.frame_index]
        self.rect = self.image.get_rect(topleft=pos)

    def animate(self):
        animation = self.animations.get(self.status, list(self.animations.values())[0])
        self.frame_index += self.animation_speed
        if self.frame_index >= len(animation):
            self.frame_index = 0
        self.image = animation[int(self.frame_index)]

    def update(self):
        self.animate()
