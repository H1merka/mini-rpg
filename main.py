import pygame
from src.settings import GAME_NAME, MINI_ICON_PATH


def main():
    clock = pygame.time.Clock()
    pygame.init()
    screen = pygame.display.set_mode((288, 160), flags=pygame.FULLSCREEN | pygame.SCALED)
    pygame.display.set_caption(title=GAME_NAME)
    pygame.display.set_icon(pygame.image.load(MINI_ICON_PATH))
    
    running = True
    while running:
        pygame.display.update()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()

        clock.tick(10)


if __name__ == "__main__":
    main()
