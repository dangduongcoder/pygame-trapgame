import pygame
import json
from settings import *
from entities import Player, Fruit, CollectedEffect
from traps import Trap, Saw, Fire, Trampoline, Fan, FallingPlatform
from core.tile import Tile
from support import import_character_assets, import_terrain, import_traps, import_backgrounds, import_fruits, import_collected_effect

class Level:
    def __init__(self, level_path):
        self.display_surface = pygame.display.get_surface()
        
        # Sprite groups
        self.visible_sprites = pygame.sprite.Group()
        self.active_sprites = pygame.sprite.Group()
        self.collision_sprites = pygame.sprite.Group()
        self.trap_sprites = pygame.sprite.Group()
        self.fruit_sprites = pygame.sprite.Group()
        
        # Camera
        self.world_shift_x = 0
        self.world_shift_y = 0
        
        # Level data
        self.level_path = level_path
        self.background_chunks = {}
        self.level_bounds = pygame.Rect(0, 0, WIDTH, HEIGHT)
        
        self.setup_assets()
        self.setup_level(level_path)

    def setup_assets(self):
        char_path = 'assets/sprites/Main Characters/Ninja Frog'
        self.player_assets = import_character_assets(char_path, scale=1)
        # Load global effects (Appearing/Desappearing)
        global_effects = import_character_assets('assets/sprites/Main Characters', scale=1)
        self.player_assets.update(global_effects)
        self.terrain_surfaces = import_terrain('assets/sprites/Terrain', scale=2)
        self.trap_assets = import_traps('assets/sprites/Traps')
        self.background_assets = import_backgrounds('assets/sprites/Background')
        self.fruit_assets = import_fruits('assets/sprites/Items/Fruits')
        self.collected_frames = import_collected_effect('assets/sprites/Items/Fruits')

        # Level state
        self.level_completed = False

    def get_saw_waypoints(self, start_tx, start_ty, path_map):
        waypoints = [(start_tx * TILE_SIZE + TILE_SIZE // 2, start_ty * TILE_SIZE + TILE_SIZE // 2)]
        visited = set([f"{start_tx},{start_ty}"])
        curr_x, curr_y = start_tx, start_ty
        while True:
            found = False
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]:
                nx, ny = curr_x + dx, curr_y + dy
                npos = f"{nx},{ny}"
                if npos in path_map and npos not in visited:
                    visited.add(npos)
                    waypoints.append((nx * TILE_SIZE + TILE_SIZE // 2, ny * TILE_SIZE + TILE_SIZE // 2))
                    curr_x, curr_y = nx, ny
                    found = True
                    break
            if not found: break
        return waypoints

    def setup_level(self, level_path):
        with open(level_path, 'r') as f:
            data = json.load(f)
            layers = data['layers']
            bg_type = data.get('background_type')

        # Background Chunks
        chunk_size = TILE_SIZE * 4
        self.background_chunks = []
        if bg_type in self.background_assets:
            bg_surf = self.background_assets[bg_type]
            min_tx, min_ty = float('inf'), float('inf')
            max_tx, max_ty = float('-inf'), float('-inf')
            
            for c_pos in layers['background']:
                cx, cy = map(int, c_pos.split(','))
                self.background_chunks.append({'surf': bg_surf, 'pos': (cx * chunk_size, cy * chunk_size)})
                # Track bounds
                min_tx = min(min_tx, cx * 4)
                min_ty = min(min_ty, cy * 4)
                max_tx = max(max_tx, (cx + 1) * 4)
                max_ty = max(max_ty, (cy + 1) * 4)
            
            if self.background_chunks:
                self.level_bounds = pygame.Rect(min_tx * TILE_SIZE, min_ty * TILE_SIZE, 
                                               (max_tx - min_tx) * TILE_SIZE, (max_ty - min_ty) * TILE_SIZE)

        # Process Terrain
        terrain_layer = layers['terrain']
        for pos_str, cell in terrain_layer.items():
            tx, ty = map(int, pos_str.split(','))
            idx = int(cell)
            if 0 <= idx < len(self.terrain_surfaces):
                tile = Tile((tx * TILE_SIZE, ty * TILE_SIZE), TILE_SIZE, self.terrain_surfaces[idx])
                self.visible_sprites.add(tile)
                self.collision_sprites.add(tile)

        # Process Objects
        obj_layer = layers['objects']
        path_map = layers['paths']
        for pos_str, cell in obj_layer.items():
            tx, ty = map(int, pos_str.split(','))
            x, y = tx * TILE_SIZE, ty * TILE_SIZE
            
            if cell == 'P':
                self.player = Player((x, y), self.player_assets)
                self.visible_sprites.add(self.player)
                self.active_sprites.add(self.player)
            elif cell.startswith('T:'):
                trap_name = cell.split(':')[1]
                if trap_name in self.trap_assets:
                    trap_data = self.trap_assets[trap_name]
                    if trap_name == 'Saw':
                        waypoints = self.get_saw_waypoints(tx, ty, path_map)
                        trap = Saw((x, y), trap_data, waypoints)
                    elif trap_name == 'Fire': trap = Fire((x, y), trap_data)
                    elif trap_name == 'Trampoline': trap = Trampoline((x, y), trap_data)
                    elif trap_name == 'Fan': trap = Fan((x, y), trap_data)
                    elif trap_name == 'Falling Platforms': trap = FallingPlatform((x, y), trap_data)
                    else: trap = Trap((x, y), trap_data)
                    
                    self.visible_sprites.add(trap)
                    self.active_sprites.add(trap)
                    self.trap_sprites.add(trap)
                    if trap_name == 'Falling Platforms': self.collision_sprites.add(trap)
            elif cell.startswith('I:'):
                fruit_name = cell.split(':')[1]
                if fruit_name in self.fruit_assets:
                    fruit = Fruit((x, y), self.fruit_assets[fruit_name])
                    self.visible_sprites.add(fruit)
                    self.active_sprites.add(fruit)
                    self.fruit_sprites.add(fruit)

    def scroll_x(self):
        player = self.player
        player_x = player.rect.centerx
        direction_x = player.direction.x
        
        if player_x < WIDTH / 4 and direction_x < 0:
            self.world_shift_x = PLAYER_SPEED
            player.speed = 0
        elif player_x > WIDTH - (WIDTH / 4) and direction_x > 0:
            self.world_shift_x = -PLAYER_SPEED
            player.speed = 0
        else:
            self.world_shift_x = 0
            player.speed = PLAYER_SPEED

    def horizontal_movement_collision(self):
        player = self.player
        player.rect.x += player.direction.x * player.speed
        
        for sprite in self.collision_sprites.sprites():
            if sprite.rect.colliderect(player.rect):
                if player.direction.x < 0: player.rect.left = sprite.rect.right
                elif player.direction.x > 0: player.rect.right = sprite.rect.left
        
        # Boundary Constraint
        if player.rect.left < self.level_bounds.left: player.rect.left = self.level_bounds.left
        if player.rect.right > self.level_bounds.right: player.rect.right = self.level_bounds.right

    def vertical_movement_collision(self):
        player = self.player
        player.apply_gravity()
        
        for sprite in self.collision_sprites.sprites():
            if sprite.rect.colliderect(player.rect):
                if player.direction.y > 0:
                    player.rect.bottom = sprite.rect.top
                    player.direction.y = 0
                    player.on_ground = True
                    if isinstance(sprite, FallingPlatform): sprite.trigger()
                elif player.direction.y < 0:
                    player.rect.top = sprite.rect.bottom
                    player.direction.y = 0
        
        if player.on_ground and player.direction.y < 0 or player.direction.y > 1:
            player.on_ground = False
            
        # Boundary Constraint
        if player.rect.top < self.level_bounds.top: 
            player.rect.top = self.level_bounds.top
            player.direction.y = 0
        if player.rect.bottom > self.level_bounds.bottom:
            self.player.kill_with_effect()

    def trap_collision(self):
        player = self.player
        for trap in self.trap_sprites:
            if trap.rect.colliderect(player.rect):
                if isinstance(trap, Trampoline):
                    if player.direction.y > 0 and player.rect.bottom <= trap.rect.centery:
                        player.rect.bottom = trap.rect.top
                        player.jump(-20); trap.activate()
                elif isinstance(trap, Fire):
                    if trap.is_on: self.player.kill_with_effect()
                elif isinstance(trap, Fan) or isinstance(trap, FallingPlatform): pass 
                else: self.player.kill_with_effect()
            if isinstance(trap, Fan):
                if trap.wind_rect.colliderect(player.rect): player.direction.y -= 1.5 

    def fruit_collision(self):
        player = self.player
        collected_fruits = pygame.sprite.spritecollide(player, self.fruit_sprites, True)
        for fruit in collected_fruits:
            # Create collection effect
            if self.collected_frames:
                effect = CollectedEffect(fruit.rect.center, self.collected_frames)
                self.visible_sprites.add(effect)
                self.active_sprites.add(effect)
        
        # Check for win condition
        if not self.fruit_sprites and not self.level_completed:
            # We check if there were fruits to begin with (optional, but good)
            # For now, if current level has no fruits, it's completed
            self.level_completed = True

    def restart(self):
        self.visible_sprites.empty()
        self.active_sprites.empty()
        self.collision_sprites.empty()
        self.trap_sprites.empty()
        self.fruit_sprites.empty()
        self.setup_level(self.level_path)

    def run(self):
        # Update
        self.active_sprites.update()
        self.scroll_x()
        
        # Shift all elements
        for chunk in self.background_chunks:
            chunk['pos'] = (chunk['pos'][0] + self.world_shift_x, chunk['pos'][1])
        
        self.level_bounds.x += self.world_shift_x
        
        for sprite in self.visible_sprites.sprites():
            if sprite != self.player:
                sprite.rect.x += self.world_shift_x
                if isinstance(sprite, Fan): sprite.wind_rect.x += self.world_shift_x
                if isinstance(sprite, Saw) and sprite.waypoints:
                    sprite.waypoints = [(p[0] + self.world_shift_x, p[1]) for p in sprite.waypoints]
                # Also apply world shift to any other offset-dependent logic if needed
        
        self.horizontal_movement_collision()
        self.vertical_movement_collision()
        self.trap_collision()
        self.fruit_collision()
        
        if self.player.finished_disappearing:
            self.restart()

        # Draw
        for chunk in self.background_chunks:
            self.display_surface.blit(chunk['surf'], chunk['pos'])
            
        for sprite in self.visible_sprites.sprites():
            if hasattr(sprite, 'image_offset'):
                self.display_surface.blit(sprite.image, sprite.rect.topleft - sprite.image_offset)
            else:
                self.display_surface.blit(sprite.image, sprite.rect)
