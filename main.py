import pygame
import sys
import os
from settings import *
from level import Level

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption('Trap Game - Multi Level')
        self.clock = pygame.time.Clock()
        
        # Level management
        self.level_folder = 'levels'
        self.level_files = self.get_level_files()
        self.current_level_index = 0
        
        if not self.level_files:
            print("No level files found in 'levels/' folder!")
            sys.exit()
            
        self.load_level()

    def get_level_files(self):
        """Scan levels folder for json files and sort them."""
        if not os.path.exists(self.level_folder):
            os.makedirs(self.level_folder)
            return []
        
        files = [f for f in os.listdir(self.level_folder) if f.endswith('.json')]
        # Sort naturally (level_1, level_2, level_10...)
        import re
        files.sort(key=lambda f: int(re.sub('\D', '', f)) if re.sub('\D', '', f) else 0)
        return files

    def load_level(self):
        """Initialize the level object."""
        level_path = os.path.join(self.level_folder, self.level_files[self.current_level_index])
        self.level = Level(level_path)
        print(f"Loading {self.level_files[self.current_level_index]}")

    def next_level(self):
        """Move to the next level or back to the first one."""
        self.current_level_index += 1
        if self.current_level_index >= len(self.level_files):
            self.current_level_index = 0 # Loop back or show credits
            print("Game Completed! Restarting from Level 1.")
        
        self.load_level()

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
            
            self.screen.fill(BG_COLOR)
            self.level.run()
            
            # Check for level completion
            if self.level.level_completed:
                # Add a small delay or transition effect here
                self.next_level()
                
            pygame.display.update()
            self.clock.tick(FPS)

if __name__ == '__main__':
    game = Game()
    game.run()
