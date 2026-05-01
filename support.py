import pygame
import os
import re
from settings import TILE_SIZE

def import_folder(path):
    """Imports all images in a folder and returns them as a list of surfaces."""
    surface_list = []
    for _, __, img_files in os.walk(path):
        for image in sorted(img_files):
            if image.endswith('.png'):
                full_path = os.path.join(path, image)
                image_surf = pygame.image.load(full_path).convert_alpha()
                surface_list.append(image_surf)
    return surface_list

def import_backgrounds(path):
    bg_dict = {}
    if not os.path.exists(path): return bg_dict
    for img_name in os.listdir(path):
        if img_name.endswith('.png'):
            full_path = os.path.join(path, img_name)
            surf = pygame.image.load(full_path).convert_alpha()
            # Scale to 4x4 tiles (128x128 if TILE_SIZE=32)
            size = TILE_SIZE * 4
            surf = pygame.transform.scale(surf, (size, size))
            bg_dict[img_name] = surf
    return bg_dict

def load_sprite_sheets(path, width, height, scale=1, target_size=None):
    """Splits a spritesheet into individual frames based on width and height."""
    sprite_sheet = pygame.image.load(path).convert_alpha()
    sprites = []
    
    for row in range(0, sprite_sheet.get_height(), height):
        for col in range(0, sprite_sheet.get_width(), width):
            surf = pygame.Surface((width, height), pygame.SRCALPHA)
            surf.blit(sprite_sheet, (0, 0), pygame.Rect(col, row, width, height))
            
            if target_size:
                surf = pygame.transform.scale(surf, (target_size, target_size))
            elif scale != 1:
                new_size = (int(width * scale), int(height * scale))
                surf = pygame.transform.scale(surf, new_size)
            sprites.append(surf)
            
    return sprites

def get_dimensions_from_filename(filename):
    """Extracts width and height from filename like 'Run (32x32).png'."""
    match = re.search(r'\((\d+)x(\d+)\)', filename)
    if match:
        return int(match.group(1)), int(match.group(2))
    return None, None

def import_character_assets(character_path, scale=1):
    """
    Imports all animation states for a character.
    Returns a dict: {'idle': [surfaces], 'run': [surfaces], ...}
    """
    animations = {}
    
    for root, dirs, files in os.walk(character_path):
        for file in files:
            if file.endswith('.png'):
                # Extract animation name: "Double Jump (32x32).png" -> "double jump"
                anim_name = file.split(' (')[0].lower().replace(' ', '_')
                width, height = get_dimensions_from_filename(file)
                
                if width and height:
                    full_path = os.path.join(root, file)
                    frames = load_sprite_sheets(full_path, width, height, scale)
                    animations[anim_name] = frames
                    
    return animations

def import_terrain(path, scale=1):
    """Loads terrain tiles. Terrain is usually a single spritesheet to be sliced into 16x16 or 32x32."""
    for root, dirs, files in os.walk(path):
        for file in files:
            if 'Terrain' in file and file.endswith('.png'):
                width, height = get_dimensions_from_filename(file)
                if width and height:
                    full_path = os.path.join(root, file)
                    return load_sprite_sheets(full_path, width, height, scale)
    return []

def import_fruits(path):
    """Loads all fruits from the Fruits directory, excluding the collection effect."""
    fruits = {}
    if not os.path.exists(path): return fruits
    for file in os.listdir(path):
        if file.endswith('.png'):
            fruit_name = file.split('.')[0].lower()
            if fruit_name == 'collected': continue
            full_path = os.path.join(path, file)
            frames = load_sprite_sheets(full_path, 32, 32, target_size=TILE_SIZE)
            fruits[fruit_name] = frames
    return fruits

def import_collected_effect(path):
    """Loads the fruit collection effect."""
    full_path = os.path.join(path, 'Collected.png')
    if os.path.exists(full_path):
        return load_sprite_sheets(full_path, 32, 32, target_size=TILE_SIZE)
    return []

def import_traps(path):
    """
    Imports all traps from the traps directory.
    Always scales them to TILE_SIZE.
    """
    traps = {}
    for trap_name in os.listdir(path):
        trap_path = os.path.join(path, trap_name)
        if os.path.isdir(trap_path):
            traps[trap_name] = {}
            for file in os.listdir(trap_path):
                if file.endswith('.png'):
                    anim_name = file.split(' (')[0].split('.')[0].lower()
                    if ' (' in file:
                        width, height = get_dimensions_from_filename(file)
                    else:
                        img = pygame.image.load(os.path.join(trap_path, file))
                        width, height = img.get_width(), img.get_height()
                    
                    frames = load_sprite_sheets(os.path.join(trap_path, file), width, height, target_size=TILE_SIZE)
                    traps[trap_name][anim_name] = frames
    return traps
