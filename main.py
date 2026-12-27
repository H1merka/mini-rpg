import pygame

from src.controllers.game_controller import MainLoop


def main() -> None:
    pygame.init()
    try:
        game = MainLoop()
        game.run()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
