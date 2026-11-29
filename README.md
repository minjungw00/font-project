# Munsa (문사·文紗)

**English** · [한국어](README.ko.md) · [日本語](README.ja.md)

**Munsa Mono** is an open-source monospaced font for code and terminal text that mixes Korean, Japanese, and English. It builds on Sarasa Fixed J, which combines Iosevka and Source Han Sans, and brings multilingual characters and Nerd Fonts icons into one font family. The name Munsa (文紗) reflects the idea of weaving characters from different languages and icons into a single typeface.

## Font features

- Latin letters advance by one cell and fullwidth characters by two cells. The em dash takes one cell, and coding operators display as individual characters.
- Supports Hangul, kana, Han characters, and ideographic variation sequences (IVS). Han characters use Japanese glyph forms by default.
- Provides Nerd Fonts icons including Material Design Icons. Added icons advance by one cell. Standard icons fit within the cell, and Powerline separators and progress bars are positioned to connect across adjacent cells.
- The four styles are Regular, Bold, Italic, and Bold Italic.

## Installation

Download the ZIP from GitHub Releases and install the four TTF files in `fonts/`. Select **Munsa Mono** in your app’s font settings. [Latest release](https://github.com/minjungw00/font-project/releases/latest) · [Installation and compatibility guide (Korean)](docs/PREVIEW.md)

## Build from source (Ubuntu / WSL)

```bash
sudo apt update
sudo apt install -y python3 python3-venv p7zip-full libharfbuzz-bin libfreetype6
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/project.py fetch
python scripts/project.py inspect
python -m unittest discover -s tests -v
for style in Regular Bold Italic 'Bold Italic'; do
    python scripts/project.py build --style "$style" || break
done
```

The build uses pinned versions of Sarasa Fixed J and Symbols Nerd Font Mono. It uses fontTools to consolidate duplicate glyphs, remove unreferenced glyphs, and fit added icon outlines to the cell. It checks character outlines, metrics, IVS mappings, OpenType layout, and icons before writing development TTF files to `dist/`. Run `python scripts/project.py verify --style Regular dist/munsamono-Regular.ttf` to verify an individual output file.

- [Design and build (Korean)](docs/DESIGN.md)
- [Pinned sources](config/sources.json)
- [Supported characters](tests/supported-characters.txt)
- [Rendering specimen](tests/specimen.txt)

## License

The project’s build, validation, and packaging code is available under the MIT License. The copyright holder is `minjungw00`. Copyright and license notices for the fonts and icons accompany the distribution. [Build code license](LICENSE) · [Font and icon notices (Korean)](LICENSES/README.md)
