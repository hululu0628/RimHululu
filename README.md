# RimHululu

RimHululu is a RimWorld launcher (similar to MultiMC for Minecraft) supporting multiple game version instances, isolated save data, and manual mod management.

## Features

- **Multi-version management**: create and manage multiple RimWorld installations (local DRM-free + Steam)
- **Save data isolation**: each instance gets its own save/config directory via `-savedatafolder`
- **Mod management**: enable/disable mods, manual drag-drop reorder, context menu actions
- **Three-source mod scanning**: Core/DLC (Data/), local mods (Mods/), Steam Workshop
- **Apple-inspired UI**: clean dark/light theme with Action Blue accents

## Requirements

- Python 3.12+
- PySide6 >= 6.6

## Quick Start

```bash
pip install -r requirements.txt
python src/main.py
```

## Usage

1. **Add an instance**: Click "添加" and select your RimWorld installation folder
2. **Select instance**: Click on an instance in the left sidebar to load its mods
3. **Enable/disable mods**: Checkboxes in the mod table or right-click context menu
4. **Reorder mods**: Drag and drop rows (load order = table order)
5. **Save**: Click "保存 Mod 列表" to write ModsConfig.xml
6. **Launch**: Click "启动游戏" to start RimWorld with the configured mods

## Development

```bash
pip install -r requirements.txt
pytest tests/
```

## Build

```bash
python scripts/build.py
```

## License

MIT
