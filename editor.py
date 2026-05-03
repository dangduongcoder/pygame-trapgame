import pygame
import sys
import os
import json
from settings import *
from support import import_terrain, import_traps, import_backgrounds, import_fruits

class Editor:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption('Level Editor - Infinite Grid & Background')
        self.clock = pygame.time.Clock()
        
        # Assets
        self.terrain_surfaces = import_terrain('assets/sprites/Terrain', scale=2)
        self.trap_assets = import_traps('assets/sprites/Traps')
        self.background_assets = import_backgrounds('assets/sprites/Background')
        self.fruit_assets = import_fruits('assets/sprites/Items/Fruits')
        
        self.trap_previews = {}
        for name, anims in self.trap_assets.items():
            first_anim = list(anims.keys())[0]
            self.trap_previews[name] = anims[first_anim][0]
            
        self.fruit_previews = {}
        for name, frames in self.fruit_assets.items():
            self.fruit_previews[name] = frames[0]
        
        # Level data
        self.level_id = 0
        self.level_path = f'levels/level_{self.level_id}.json'
        self.background_type = list(self.background_assets.keys())[0] if self.background_assets else None
        
        # New Dictionary-based layers for "Infinite" grid
        self.layers = {
            'terrain': {}, # "x,y": "id"
            'objects': {}, # "x,y": "type"
            'paths': {},   # "x,y": "S"
            'background': {} # "cx,cy": "bg" (chunks of 4x4)
        }
        
        self.load_level()
        
        # Camera
        self.offset_x = 0
        self.offset_y = 0
        
        # Palette settings
        self.show_palette = False
        self.palette_cols = 16 # Increased columns to fit more
        self.palette_tile_size = TILE_SIZE
        self.palette_scroll = 0 # Added scroll for palette
        
        # Selection
        self.current_tile = '0' 
        self.current_layer = 'terrain' 
        self.delete_mode = False

    def load_level(self):
        self.level_path = f'levels/level_{self.level_id}.json'
        if os.path.exists(self.level_path):
            with open(self.level_path, 'r') as f:
                data = json.load(f)
                
                # Clear current layers
                self.layers = {'terrain': {}, 'objects': {}, 'paths': {}, 'background': {}}
                
                raw_layers = data.get('layers', {})
                for layer_name, content in raw_layers.items():
                    self.layers[layer_name] = content
                
                self.background_type = data.get('background_type', self.background_type)
                print(f"Level {self.level_id} loaded.")
        else:
            print(f"Level {self.level_id} not found. Starting new.")
            self.clear_all()

    def save_level(self):
        # Update path before saving
        self.level_path = f'levels/level_{self.level_id}.json'
        
        # Check for spawn point before saving
        has_spawn = any(cell == 'P' for cell in self.layers['objects'].values())
        if not has_spawn:
            print("WARNING: Level missing spawn point (P). Save aborted.")
            return

        data = {
            'background_type': self.background_type,
            'layers': self.layers
        }
        with open(self.level_path, 'w') as f:
            json.dump(data, f)
        print(f"Level saved to {self.level_path}")

    def clear_all(self):
        self.layers = {
            'terrain': {}, 'objects': {}, 'paths': {}, 'background': {}
        }
        print("Level cleared.")

    def auto_expand_background(self, tx, ty):
        # Find which 4x4 chunk this tile belongs to
        cx, cy = tx // 4, ty // 4
        self.layers['background'][f"{cx},{cy}"] = "bg"

    def delete_at(self, tx, ty):
        pos = f"{tx},{ty}"
        # Smart delete for Saw
        if self.layers['objects'].get(pos) == 'T:Saw':
            visited = set([pos])
            stack = [(tx, ty)]
            while stack:
                curr_x, curr_y = stack.pop()
                for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]:
                    nx, ny = curr_x + dx, curr_y + dy
                    npos = f"{nx},{ny}"
                    if self.layers['paths'].get(npos) == 'S' and npos not in visited:
                        visited.add(npos)
                        stack.append((nx, ny))
            for p in visited:
                self.layers['paths'].pop(p, None)
                self.layers['objects'].pop(p, None)
        
        # Clear all layers at this position
        self.layers['terrain'].pop(pos, None)
        self.layers['objects'].pop(pos, None)
        self.layers['paths'].pop(pos, None)
        # Background deletion is manual (Eraser in background layer)
        if self.current_layer == 'background':
            cx, cy = tx // 4, ty // 4
            self.layers['background'].pop(f"{cx},{cy}", None)

    def draw_grid(self):
        # Background layer (Bottom)
        if self.background_type and self.background_type in self.background_assets:
            bg_surf = self.background_assets[self.background_type]
            chunk_pixel_size = TILE_SIZE * 4
            for c_pos in self.layers['background']:
                cx, cy = map(int, c_pos.split(','))
                x = cx * chunk_pixel_size - self.offset_x
                y = cy * chunk_pixel_size - self.offset_y
                if -chunk_pixel_size < x < WIDTH and -chunk_pixel_size < y < HEIGHT:
                    self.screen.blit(bg_surf, (x, y))

        # Determine visible range
        start_x = self.offset_x // TILE_SIZE
        end_x = (self.offset_x + WIDTH) // TILE_SIZE + 1
        start_y = self.offset_y // TILE_SIZE
        end_y = (self.offset_y + HEIGHT) // TILE_SIZE + 1

        for ty in range(int(start_y), int(end_y)):
            for tx in range(int(start_x), int(end_x)):
                pos = f"{tx},{ty}"
                x = tx * TILE_SIZE - self.offset_x
                y = ty * TILE_SIZE - self.offset_y
                
                # Draw helper grid lines
                pygame.draw.rect(self.screen, '#333333', (x, y, TILE_SIZE, TILE_SIZE), 1)
                
                # Draw Path
                if self.layers['paths'].get(pos) == 'S':
                    pygame.draw.circle(self.screen, 'red', (x + TILE_SIZE // 2, y + TILE_SIZE // 2), 4)
                
                # Draw Terrain
                terrain = self.layers['terrain'].get(pos)
                if terrain and terrain.isdigit():
                    idx = int(terrain)
                    if 0 <= idx < len(self.terrain_surfaces):
                        self.screen.blit(self.terrain_surfaces[idx], (x, y))
                
                # Draw Object
                obj = self.layers['objects'].get(pos)
                if obj == 'P':
                    pygame.draw.rect(self.screen, 'blue', (x+5, y+5, TILE_SIZE-10, TILE_SIZE-10))
                elif obj and obj.startswith('T:'):
                    trap_name = obj.split(':')[1]
                    if trap_name in self.trap_previews:
                        self.screen.blit(self.trap_previews[trap_name], (x, y))
                elif obj and obj.startswith('I:'):
                    fruit_name = obj.split(':')[1]
                    if fruit_name in self.fruit_previews:
                        self.screen.blit(self.fruit_previews[fruit_name], (x, y))
        
        # Cursor
        mouse_pos = pygame.mouse.get_pos()
        tx = (mouse_pos[0] + self.offset_x) // TILE_SIZE
        ty = (mouse_pos[1] + self.offset_y) // TILE_SIZE
        color = 'red' if self.delete_mode else 'white'
        
        # Cursor shape varies by layer
        if not self.show_palette:
            if self.current_layer == 'background' and not self.delete_mode:
                # Show 4x4 chunk cursor
                cx, cy = tx // 4, ty // 4
                pygame.draw.rect(self.screen, 'yellow', (cx*TILE_SIZE*4 - self.offset_x, cy*TILE_SIZE*4 - self.offset_y, TILE_SIZE*4, TILE_SIZE*4), 2)
            else:
                pygame.draw.rect(self.screen, color, (tx * TILE_SIZE - self.offset_x, ty * TILE_SIZE - self.offset_y, TILE_SIZE, TILE_SIZE), 2)

    def draw_palette(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 240)) # Darker background for palette
        self.screen.blit(overlay, (0, 0))
        font = pygame.font.SysFont('Arial', 24)
        
        # We'll use a container surface for scrolling if needed, but for now simple Y offset
        y_offset = 50 - self.palette_scroll
        
        # --- Backgrounds ---
        self.screen.blit(font.render("Background Brush", True, 'cyan'), (50, y_offset - 40))
        for i, (name, surf) in enumerate(self.background_assets.items()):
            x = 50 + i * (64 + 10)
            y = y_offset
            rect = pygame.Rect(x, y, 64, 64)
            preview = pygame.transform.scale(surf, (64, 64))
            self.screen.blit(preview, (x, y))
            if self.current_layer == 'background' and self.background_type == name:
                pygame.draw.rect(self.screen, 'yellow', rect, 2)
        
        y_offset += 100

        # --- Terrain ---
        self.screen.blit(font.render(f"Terrain ({len(self.terrain_surfaces)} tiles)", True, 'cyan'), (50, y_offset - 30))
        for i, surf in enumerate(self.terrain_surfaces):
            col = i % self.palette_cols
            row = i // self.palette_cols
            x = 50 + col * (self.palette_tile_size + 10)
            y = y_offset + row * (self.palette_tile_size + 10)
            
            # Only draw if visible on screen
            if -self.palette_tile_size < y < HEIGHT:
                rect = pygame.Rect(x, y, self.palette_tile_size, self.palette_tile_size)
                self.screen.blit(surf, (x, y))
                if self.current_layer == 'terrain' and self.current_tile == str(i):
                    pygame.draw.rect(self.screen, 'yellow', rect, 2)
        
        y_offset += (len(self.terrain_surfaces) // self.palette_cols + 2) * (self.palette_tile_size + 10)

        # --- Traps & Paths ---
        self.screen.blit(font.render("Traps & Paths", True, 'cyan'), (50, y_offset - 30))
        # Path
        path_rect = pygame.Rect(50, y_offset, TILE_SIZE, TILE_SIZE)
        pygame.draw.circle(self.screen, 'red', path_rect.center, 8)
        if self.current_layer == 'paths': pygame.draw.rect(self.screen, 'yellow', path_rect, 2)
        
        for i, (name, surf) in enumerate(self.trap_previews.items()):
            col = (i + 1) % self.palette_cols
            row = (i + 1) // self.palette_cols
            x = 50 + col * (self.palette_tile_size + 10)
            y = y_offset + row * (self.palette_tile_size + 10)
            if -self.palette_tile_size < y < HEIGHT:
                rect = pygame.Rect(x, y, self.palette_tile_size, self.palette_tile_size)
                self.screen.blit(surf, (x, y))
                if self.current_layer == 'objects' and self.current_tile == f"T:{name}":
                    pygame.draw.rect(self.screen, 'yellow', rect, 2)

        y_offset += (len(self.trap_previews) // self.palette_cols + 2) * (self.palette_tile_size + 10)
        
        # --- Fruits ---
        self.screen.blit(font.render("Fruits", True, 'cyan'), (50, y_offset - 30))
        for i, (name, surf) in enumerate(self.fruit_previews.items()):
            col = i % self.palette_cols
            row = i // self.palette_cols
            x = 50 + col * (self.palette_tile_size + 10)
            y = y_offset + row * (self.palette_tile_size + 10)
            if -self.palette_tile_size < y < HEIGHT:
                rect = pygame.Rect(x, y, self.palette_tile_size, self.palette_tile_size)
                self.screen.blit(surf, (x, y))
                if self.current_layer == 'objects' and self.current_tile == f"I:{name}":
                    pygame.draw.rect(self.screen, 'yellow', rect, 2)

        # --- Spawn ---
        p_x = WIDTH - 150
        self.screen.blit(font.render("Spawn", True, 'cyan'), (p_x, 20))
        p_rect = pygame.Rect(p_x, 50, TILE_SIZE, TILE_SIZE)
        pygame.draw.rect(self.screen, 'blue', p_rect.inflate(-10, -10))
        if self.current_layer == 'objects' and self.current_tile == 'P':
            pygame.draw.rect(self.screen, 'yellow', p_rect, 2)
        
        # Info
        info_font = pygame.font.SysFont('Arial', 16)
        self.screen.blit(info_font.render("Use Mouse Wheel to Scroll Palette", True, 'white'), (WIDTH // 2 - 100, HEIGHT - 25))

    def handle_input(self):
        mouse_pos = pygame.mouse.get_pos()
        mouse_buttons = pygame.mouse.get_pressed()
        
        if self.show_palette:
            if mouse_buttons[0]:
                self.delete_mode = False
                y_offset = 50 - self.palette_scroll
                
                # Background selection
                for i, (name, surf) in enumerate(self.background_assets.items()):
                    rect = pygame.Rect(50 + i * (64 + 10), y_offset, 64, 64)
                    if rect.collidepoint(mouse_pos):
                        self.background_type = name; self.current_layer = 'background'
                
                y_offset += 100
                # Terrain selection
                for i in range(len(self.terrain_surfaces)):
                    col = i % self.palette_cols
                    row = i // self.palette_cols
                    rect = pygame.Rect(50 + col * (self.palette_tile_size + 10), y_offset + row * (self.palette_tile_size + 10), self.palette_tile_size, self.palette_tile_size)
                    if rect.collidepoint(mouse_pos):
                        self.current_tile = str(i); self.current_layer = 'terrain'
                
                # Traps & Paths selection
                base_y = y_offset + (len(self.terrain_surfaces) // self.palette_cols + 2) * (self.palette_tile_size + 10)
                if pygame.Rect(50, base_y, TILE_SIZE, TILE_SIZE).collidepoint(mouse_pos):
                    self.current_tile = 'S'; self.current_layer = 'paths'
                
                for i, (name, surf) in enumerate(self.trap_previews.items()):
                    col = (i + 1) % self.palette_cols
                    row = (i + 1) // self.palette_cols
                    rect = pygame.Rect(50 + col * (self.palette_tile_size + 10), base_y + row * (self.palette_tile_size + 10), self.palette_tile_size, self.palette_tile_size)
                    if rect.collidepoint(mouse_pos):
                        self.current_tile = f"T:{name}"; self.current_layer = 'objects'
                
                # Fruit selection
                base_y += (len(self.trap_previews) // self.palette_cols + 2) * (self.palette_tile_size + 10)
                for i, (name, surf) in enumerate(self.fruit_previews.items()):
                    col = i % self.palette_cols
                    row = i // self.palette_cols
                    rect = pygame.Rect(50 + col * (self.palette_tile_size + 10), base_y + row * (self.palette_tile_size + 10), self.palette_tile_size, self.palette_tile_size)
                    if rect.collidepoint(mouse_pos):
                        self.current_tile = f"I:{name}"; self.current_layer = 'objects'

                # Spawn selection
                if pygame.Rect(WIDTH - 150, 50, TILE_SIZE, TILE_SIZE).collidepoint(mouse_pos):
                    self.current_tile = 'P'; self.current_layer = 'objects'
            return

        tx = (mouse_pos[0] + self.offset_x) // TILE_SIZE
        ty = (mouse_pos[1] + self.offset_y) // TILE_SIZE
        pos = f"{tx},{ty}"
        
        if mouse_buttons[0]:
            if self.delete_mode:
                self.delete_at(tx, ty)
            else:
                if self.current_layer == 'background':
                    self.auto_expand_background(tx, ty)
                elif self.current_layer == 'paths':
                    if self.layers['terrain'].get(pos) == None:
                        self.layers['paths'][pos] = self.current_tile
                else:
                    # Single Spawn Point enforcement
                    if self.current_tile == 'P':
                        # Remove existing P
                        self.layers['objects'] = {k: v for k, v in self.layers['objects'].items() if v != 'P'}
                    
                    self.layers[self.current_layer][pos] = self.current_tile
                    # Auto-expand background when placing terrain or objects
                    self.auto_expand_background(tx, ty)
        elif mouse_buttons[2]:
            self.delete_at(tx, ty)

        # Camera movement (All 4 directions)
        keys = pygame.key.get_pressed()
        speed = 15
        if keys[pygame.K_LEFT] or keys[pygame.K_a]: self.offset_x -= speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: self.offset_x += speed
        if keys[pygame.K_UP] or keys[pygame.K_w]: self.offset_y -= speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]: self.offset_y += speed

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.show_palette:
                        if event.button == 4: # Scroll Up
                            self.palette_scroll = max(0, self.palette_scroll - 40)
                        elif event.button == 5: # Scroll Down
                            self.palette_scroll += 40
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_TAB: self.show_palette = not self.show_palette
                    if event.key == pygame.K_p: self.save_level()
                    if event.key == pygame.K_l: self.load_level()
                    if event.key == pygame.K_n: self.clear_all()
                    if event.key == pygame.K_e: self.delete_mode = not self.delete_mode
                    if event.key == pygame.K_LEFTBRACKET: 
                        self.level_id = max(0, self.level_id - 1)
                        print(f"Level ID changed to: {self.level_id}")
                    if event.key == pygame.K_RIGHTBRACKET: 
                        self.level_id += 1
                        print(f"Level ID changed to: {self.level_id}")
            
            self.screen.fill('#111111')
            self.handle_input()
            self.draw_grid()
            
            if self.show_palette: 
                self.draw_palette()
            else:
                # Warning if missing spawn
                has_spawn = any(cell == 'P' for cell in self.layers['objects'].values())
                
                font = pygame.font.SysFont('Arial', 18)
                mode = "DELETE" if self.delete_mode else f"{self.current_layer}:{self.current_tile}"
                color = 'red' if self.delete_mode else 'white'
                msg = f"Level: {self.level_id} | Mode: {mode} | [TAB] Palette | [P] Save | [L] Load | [[] / []] Switch Level"
                self.screen.blit(font.render(msg, True, color), (10, HEIGHT - 30))
                
                if not has_spawn:
                    warn_font = pygame.font.SysFont('Arial', 24, bold=True)
                    self.screen.blit(warn_font.render("MISSING SPAWN POINT (P)", True, 'red'), (WIDTH - 300, 20))
                    
            pygame.display.update()
            self.clock.tick(FPS)

if __name__ == '__main__':
    Editor().run()
