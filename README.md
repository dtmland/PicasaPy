<p align="center">
  <img src="docs/assets/logo-card.svg" alt="PicasaPy" width="181">
</p>

<p align="center"><em>Photo management and editing inspired by Google Picasa.</em></p>

<p align="center">
  <a href="https://github.com/sanchomuzax/PicasaPy/actions/workflows/ci.yml"><img src="https://github.com/sanchomuzax/PicasaPy/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0-blue.svg" alt="License: GPL-3.0"></a>
  <a href="https://github.com/sanchomuzax/PicasaPy/releases"><img src="https://img.shields.io/github/v/release/sanchomuzax/PicasaPy?color=orange&label=version" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/python-3.12%2B-blue.svg" alt="Python 3.12+">
</p>

<p align="center">
  <img src="docs/assets/screenshot-fo-ablak.png" alt="PicasaPy – photo grid" width="700">
</p>

<p align="center">
  <img src="docs/assets/promo.webp" alt="PicasaPy – 10-second teaser" width="300">
</p>

# English

## What is PicasaPy?

PicasaPy is an open-source photo manager and editor built with Python, PySide6, and Qt Quick. It is designed as a modern successor to Google Picasa and reads and writes the same `.picasa.ini` format, so both applications can work with the same photo folders. PicasaPy updates the modification time of edited photos so a running Picasa can refresh them, but Picasa may overwrite external edits the next time it writes its own changes. The shared format therefore does not provide conflict-safe live synchronization.

PicasaPy is an independent project. It is not affiliated with, endorsed by, or sponsored by Google; Picasa is a trademark of Google LLC.

## Features

- **Library management and browsing:** scan and watch folders, browse albums and collections, search and filter photos, import from folders or removable devices, organize files, and manage stars, captions, and tags.
- **Photo viewer:** view photos and videos, move between items, and run slideshows.
- **Editor and effects:** make non-destructive edits stored in `.picasa.ini`; crop and straighten photos, remove red eye, retouch, add text overlays, adjust light and color, and apply image effects.
- **Metadata, faces, and places:** read photo metadata and write captions to image files; detect and group faces, assign names, and view or edit geotags on a map.
- **Export and sharing:** export edited photos and videos, create HTML galleries and XMP sidecar files, and prepare photo attachments in the system email application.
- **Movies, collages, and printing:** create movies from photos and compose collages; print photos and contact sheets or split an image across pages for a poster.

## Installation and running

- **Windows:** download the `PicasaPy-Setup-….exe` installer from [Releases](https://github.com/sanchomuzax/PicasaPy/releases) and run it. Python is not required.
- **Linux:** run PicasaPy from source, as described below.

### Run from source on Linux

Install Git and Python 3.12 or newer, then run:

```bash
git clone https://github.com/sanchomuzax/PicasaPy.git
cd PicasaPy
sudo apt-get install -y $(python3 scripts/print_dependencies.py --apt)
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install .
picasapy ~/Pictures
```

### Run from source on Windows

Install Git and Python 3.12 or newer, then run these commands in PowerShell:

```powershell
git clone https://github.com/sanchomuzax/PicasaPy.git
cd PicasaPy
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install .
picasapy "C:\Users\user\Pictures"
```

The `picasapy` command opens the photo folder passed to it. The package dependencies are declared in `pyproject.toml` and are installed by `pip install .`.

## Documentation

Project specifications are in [`docs/specs/`](docs/specs/), and design decisions are in [`docs/decisions/`](docs/decisions/). Version-specific changes are listed in the [CHANGELOG](CHANGELOG.md).

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the development setup and contribution guidelines.

## License

PicasaPy is licensed under [GPL-3.0](LICENSE).
