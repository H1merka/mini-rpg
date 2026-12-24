import pygame
from src.controllers.game_controller import MainLoop


def main():
    pygame.init()
    game = MainLoop()
    game.run()

    pygame.quit()


if __name__ == "__main__":
    main()
