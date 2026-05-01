import pygame
import sys
from settings import *
from level import Level

class Game:
    def __init__(self):
        # Initialize pygame
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption('Pygame Trap Game')
        self.clock = pygame.time.Clock()
        
        # Level setup
        self.level = Level('levels/level_0.json')

    def run(self):
        while True:
            # Event handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                    
            # Fill background
            self.screen.fill(BG_COLOR)
            
            # Run the level
            self.level.run()
            
            # Update display
            pygame.display.update()
            self.clock.tick(FPS)

if __name__ == '__main__':
    game = Game()
    game.run()
