import pygame
from src.settings import MINI_ICON_PATH, GAME_NAME, MAIN_MAP_PATH


def main():
    pygame.init()
    screen = pygame.display.set_mode((288, 160), flags=pygame.FULLSCREEN | pygame.SCALED)
    pygame.display.set_caption(title=GAME_NAME)
    pygame.display.set_icon(pygame.image.load(MINI_ICON_PATH))
    map = pygame.image.load(MAIN_MAP_PATH)
    
    running = True
    while running:
        screen.blit(map, (0, 0))

        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
            


if __name__ == "__main__":
    main()
