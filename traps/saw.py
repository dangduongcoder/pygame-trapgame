import pygame
from .base import Trap
from settings import TILE_SIZE

class Saw(Trap):
    def __init__(self, pos, assets, waypoints=None):
        super().__init__(pos, assets)
        self.waypoints = waypoints
        self.current_waypoint_index = 0
        self.speed = 3
        self.moving_forward = True
        self.is_loop = False
        
        if self.waypoints and len(self.waypoints) > 1:
            self.rect.center = self.waypoints[0]
            p1 = pygame.math.Vector2(self.waypoints[0])
            p2 = pygame.math.Vector2(self.waypoints[-1])
            if p1.distance_to(p2) < TILE_SIZE * 1.5:
                self.is_loop = True

    def move(self):
        if not self.waypoints or len(self.waypoints) < 2:
            return

        target = self.waypoints[self.current_waypoint_index]
        direction = pygame.math.Vector2(target) - pygame.math.Vector2(self.rect.center)
        
        if direction.length() > self.speed:
            direction = direction.normalize() * self.speed
            self.rect.centerx += direction.x
            self.rect.centery += direction.y
        else:
            self.rect.center = target
            if self.moving_forward:
                self.current_waypoint_index += 1
                if self.current_waypoint_index >= len(self.waypoints):
                    if self.is_loop:
                        self.current_waypoint_index = 0
                    else:
                        self.current_waypoint_index = len(self.waypoints) - 2
                        self.moving_forward = False
            else:
                self.current_waypoint_index -= 1
                if self.current_waypoint_index < 0:
                    self.current_waypoint_index = 1
                    self.moving_forward = True

    def update(self):
        super().update()
        self.move()
