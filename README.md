# mini-rpg

## Description

This project is a video game in the RPG genre.

The project is written in `Python` using the `Pygame` engine. Its architecture follows an MVC-inspired approach, separating the code into models, views, and controllers.

The game is available for download as a standalone executable file and can also be built from the source code available in this repository.

The game features a main menu, a pause menu, and a single level with randomly generated top-down maps. There are two types of regular enemies and three bosses. One of the bosses is randomly selected and appears in a designated location at the end of the level, after all regular enemies have been defeated. Each boss has a unique attack mechanic.

Some game elements are procedurally generated, while others are provided as assets.

### Screenshot

![Screenshot](screenshot.png)

---

## Repository Structure

- `assets` - directory containing all game assets:
  - `fonts` - game fonts;
  - `maps` - map fragments used for procedural map generation;
  - `music` - background music;
  - `sounds` - in-game sound effects and UI sounds;
  - `sprites` - character sprites;
  - `ui` - user interface assets.

- `src` - source code directory:
  - `controllers` - controllers for menus, user input, and the main game loop;
  - `models` - source files implementing game physics, unit logic, the game world, and game state;
  - `views` - views responsible for rendering units, the game world, and the user interface, as well as sound management;
  - `settings.py` - classes containing game constants and configuration settings;
  - `utils.py` - utility functions.

- `.gitignore` - Git ignore configuration file;
- `.python-version` - file specifying the Python version used for the project;
- `LICENSE` - project license;
- `main.py` - application entry point;
- `pyproject.toml` - project configuration and dependency definitions;
- `README.md` - project documentation;
- `uv.lock` - lockfile for the `uv` package manager.

---

## Downloading the Executable

A standalone `.exe` file is available for download in the repository's `Releases` section.

---

## Building from Source

In addition to downloading the pre-built executable, you can build the game locally from the source code in this repository.

The following software is required:

1. `Python` 3.13
2. `uv` package manager

### Setting Up the Virtual Environment and Installing Dependencies

```bash
uv sync --no-dev
```

### Running the Game

To launch the game using the `main.py` entry point:

```bash
uv run python main.py
```

### Building the Executable

To build the executable locally, install both runtime and development dependencies:

```bash
uv sync
```

Then run the following command to create a standalone executable:

```bash
uv run pyinstaller --noconfirm --clean --onefile --windowed --icon="assets\ui\icon.ico" --add-data "assets:assets" --name MiniRPG main.py
```

---

## Contacts

To contact the development team, you can use the repository's `Issues` section or send an email to:

morgenstern.dmitrij.701@gmail.com

---

## License

This project is licensed under the `MIT License`.

For more information, see the [LICENSE](LICENSE) file.

