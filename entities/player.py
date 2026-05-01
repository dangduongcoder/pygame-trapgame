import pygame
from settings import *

class Player(pygame.sprite.Sprite):
    def __init__(self, pos, assets):
        super().__init__()
        # Animation assets
        self.animations = assets
        self.frame_index = 0
        self.animation_speed = 0.35
        
        # Image and Rect
        self.status = 'appearing'
        self.facing_right = True
        self.image_offset = pygame.math.Vector2(0, 0)
        
        # We use a 32x32 rect for collisions (Ninja Frog assets are 32x32)
        self.rect = pygame.Rect(pos[0], pos[1], 32, 32)
        self.image = pygame.Surface((32, 32), pygame.SRCALPHA)
        
        # Movement
        self.direction = pygame.math.Vector2(0, 0)
        self.speed = PLAYER_SPEED
        self.gravity = GRAVITY
        self.jump_speed = PLAYER_JUMP_SPEED
        self.on_ground = False
        
        # Grid Snap
        self.is_moving_to_grid = False
        self.move_distance = 0
        
        # Life state
        self.is_alive = True
        self.finished_appearing = False
        self.finished_disappearing = False

    def get_status(self):
        if not self.is_alive:
            self.status = 'desappearing'
            return
        if not self.finished_appearing:
            self.status = 'appearing'
            return

        if self.direction.y < 0:
            self.status = 'jump'
        elif self.direction.y > 1:
            self.status = 'fall'
        else:
            if self.direction.x != 0:
                self.status = 'run'
            else:
                self.status = 'idle'

    def animate(self):
        animation = self.animations.get(self.status, self.animations.get('idle', list(self.animations.values())[0]))
        self.frame_index += self.animation_speed
        
        if self.frame_index >= len(animation):
            if self.status == 'appearing':
                self.finished_appearing = True
                self.status = 'idle'
                self.frame_index = 0
            elif self.status == 'desappearing':
                self.finished_disappearing = True
                self.frame_index = len(animation) - 1
            else:
                self.frame_index = 0
            
        if self.frame_index < len(animation):
            image = animation[int(self.frame_index)]
            if not self.facing_right:
                image = pygame.transform.flip(image, True, False)
            
            self.image = image
            
            if image.get_width() > self.rect.width or image.get_height() > self.rect.height:
                self.image_offset.x = (image.get_width() - self.rect.width) // 2
                self.image_offset.y = (image.get_height() - self.rect.height) // 2
            else:
                self.image_offset.x = 0
                self.image_offset.y = 0

    def get_input(self):
        if not self.is_alive or not self.finished_appearing:
            self.direction.x = 0
            return

        keys = pygame.key.get_pressed()
        
        if SNAP_TO_GRID:
            if not self.is_moving_to_grid:
                if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                    self.direction.x = 1
                    self.facing_right = True
                    self.move_distance = TILE_SIZE
                    self.is_moving_to_grid = True
                elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
                    self.direction.x = -1
                    self.facing_right = False
                    self.move_distance = TILE_SIZE
                    self.is_moving_to_grid = True
                else:
                    self.direction.x = 0
        else:
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.direction.x = 1
                self.facing_right = True
            elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.direction.x = -1
                self.facing_right = False
            else:
                self.direction.x = 0

        if (keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]) and self.on_ground:
            self.jump(self.jump_speed)

    def apply_gravity(self):
        if not self.is_alive or not self.finished_appearing:
            return
        self.direction.y += self.gravity
        if self.direction.y > TERMINAL_VELOCITY:
            self.direction.y = TERMINAL_VELOCITY
        self.rect.y += self.direction.y

    def jump(self, speed=None):
        self.direction.y = speed if speed else self.jump_speed
        self.on_ground = False

    def kill_with_effect(self):
        if self.is_alive:
            self.is_alive = False
            self.frame_index = 0
            self.status = 'desappearing'
            self.direction.x = 0
            self.direction.y = 0

    def update(self):
        if self.is_alive and self.finished_appearing:
            self.get_input()
        
        # Grid Snap Check
        if SNAP_TO_GRID and self.is_moving_to_grid:
            self.move_distance -= PLAYER_SPEED
            if self.move_distance <= 0:
                # Snap to grid precisely
                offset = self.rect.x % TILE_SIZE
                if offset != 0:
                    if self.direction.x > 0: self.rect.x += (TILE_SIZE - offset)
                    else: self.rect.x -= offset
                
                self.is_moving_to_grid = False
                self.direction.x = 0
                self.move_distance = 0
        
        self.get_status()
        self.animate()
