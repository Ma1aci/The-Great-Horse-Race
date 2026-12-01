# The Great Horse Race

**Version:** 1.0.0  
**Platform:** Windows  
**Language:** Python 3  
**Interface:** Tkinter

The Great Horse Race is a desktop horse-racing game with animated horse-and-jockey sprites, customizable entrants, multiple race environments, sound effects, betting controls, race standings, a results podium, and optional Twitch chat integration.

## Features

- Animated horse and jockey racers, with randomized horse names, coat colors, and jockey silks.
- Five race environments: Derby Downs, Emerald Turf, Midnight Stakes, Thunder Run, and Desert Cup.
- Race countdown, live standings and announcer text, finish order, podium, and photo-finish replay.
- Player roster editing and custom bet amounts with preset increments.
- Sound controls for race effects and ambience.
- Optional Twitch chat listener that adds viewers who type `!join` while a race is not running.
- No network connection is needed for normal local gameplay. Twitch integration requires an internet connection.

## Run from Python

### Requirements

- Windows 10 or Windows 11
- Python 3
- Pillow (the Python Imaging Library fork)
- Tkinter (included with most standard Windows Python installations)

### Steps

1. Download this repository (GitHub's **Code → Download ZIP**) and extract it.
2. Install the runtime dependency:

    ````bat
    py -3 -m pip install -r requirements.txt
    ````

3. Double-click `RUN_GAME.bat`, or launch from a terminal:

    ````bat
    py -3 horse_race.py
    ````

If the `py` launcher is unavailable, use `python` instead.

## Build a Windows executable

The repository includes a Windows batch script that builds a standalone executable with PyInstaller.

1. Install Python 3 and ensure either the Python Launcher (`py`) or `python` is available on PATH.
2. Open the extracted project folder.
3. Double-click `build.bat`.
4. The script installs the build dependencies and creates the executable in `dist/`.

The executable is named:

`The Great Horse Race - v1.0.0 Alpha.exe`

Builds are platform-specific. Build the Windows executable on Windows.

## Optional Twitch chat integration

The game can connect to Twitch chat and add viewers who send `!join` while a race is not running.

1. Click the Twitch connection control in the game.
2. Enter the channel name (without `#`), the Twitch account login associated with the token, and a Twitch OAuth access token with the permissions requested by the game (`chat:read` and `chat:write`).
3. Click **Connect**. Viewers can then type `!join` in the connected channel.

**Credential safety**

- Never paste an OAuth token into source code, a README, an issue, a screenshot, or a public commit.
- The token is held in memory for the current game session and is not written to the game's settings file.
- The game saves non-secret Twitch settings (channel name and login names) in `.the_great_horse_race_twitch.json` in the current user's home directory, outside this repository.
- If you believe a token has been exposed, revoke it through Twitch and create a replacement.

Twitch may change its authentication or chat requirements. If the connection stops working, check the current Twitch documentation and create a token with the permissions the game requests.

## Screenshots

### Main Menu

![Main Menu](./screenshots/main-screen.png)

### Live Horse Race

![Live Horse Race](./screenshots/live-Horse-Race.png)

### Race Results

![Race Results](./screenshots/race-results.png)

### Twitch Integration

![Twitch Integration](./screenshots/twitch-integration.png)

## Project structure

    The-Great-Horse-Race/
    ├── assets/
    │   ├── sounds/
    │   ├── horse_jockey_sprites.png
    │   ├── horse_head_icon.png
    │   ├── top_reference.png
    │   ├── bottom_reference.png
    │   └── interface artwork
    ├── screenshots/
    │   ├── main-screen.png
    │   ├── live-Horse-Race.png
    │   ├── race-results.png
    │   └── twitch-integration.png
    ├── horse_race.py
    ├── RUN_GAME.bat
    ├── build.bat
    ├── make_icon.py
    ├── derby_icon.png
    ├── derby_icon.ico
    ├── requirements.txt
    ├── requirements-build.txt
    ├── The Great Horse Race.spec
    ├── .gitignore
    └── README.md

## Dependencies

- `Pillow` is required at runtime for image and sprite handling.
- `PyInstaller` is used only to package the Windows executable.
- Tkinter and the remaining modules used by the game are part of Python's standard library on typical Windows installations.

Install runtime dependencies with `requirements.txt`. The build script installs `requirements-build.txt`.

## Notes for contributors

- Keep the contents of `assets/` alongside the Python source. The game loads its artwork and sound files from this folder.
- Do not commit generated build folders (`build/`, `dist/`), Python caches, local settings, or credentials.
- Test changes by running the Python source before packaging a new executable.

## License and asset rights

No open-source license is included in this repository. Unless the project owner adds a license, standard copyright law applies and others do not automatically receive permission to reuse, modify, or redistribute the code or artwork.

Before publishing, make sure you have the rights or permission to distribute every included image, sound, font, and other asset.
