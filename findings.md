# Findings

## RimWorld 机制研究

### Mod 文件夹位置
- 本地 Mods: `{GamePath}/Mods/`
- Steam Workshop: `{SteamPath}/steamapps/workshop/content/294100/`
- 核心数据: `{GamePath}/Data/`

### 配置文件
- `ModsConfig.xml`: `<ModsConfigData>` → `<version>`, `<activeMods>` (有序 `<li>` 列表), `<knownExpansions>`
- `Prefs.xml`: 游戏偏好设置
- `KeyPrefs.xml`: 按键绑定

### About.xml 结构
- 根元素: `<ModMetaData>`
- 必须: `<packageId>`, `<name>`, `<supportedVersions>`
- 可选: `<modVersion>`, `<modDependencies>`, `<loadAfter>`, `<loadBefore>`, `<incompatibleWith>`

### 存档隔离
- 默认配置路径: `%AppData%/LocalLow/Ludeon Studios/RimWorld by Ludeon Studios/`
- 启动参数 `-savedatafolder=C:/path` 可重定向

### Steam 检测
- 注册表: `HKCU\Software\Valve\Steam\SteamPath`
- App ID: 294100

### Mod 加载顺序
- `<activeMods>` 中的顺序 = 加载顺序
- 后面的 Mod 覆盖前面的同名 Def
- Harmony 等框架需排在 Core 前面

## 已完成模块

### 已实现
- `src/models/instance.py`: GameInstance dataclass (id, name, game_path, save_data_path, instance_type, detected_version)
- `src/models/mod.py`: ModInfo dataclass (package_id, name, supported_versions, dependencies, load_after, load_before 等)
- `src/models/config.py`: ModListConfig, AppSettings dataclass
- `src/data/config_store.py`: JSON 持久化 (settings.json, instances/{uuid}.json, mod-cache/, backups/)
- `src/services/instance_service.py`: CRUD + 版本检测 (Version.txt → exe FileVersion)
- `src/services/steam_service.py`: Steam 路径 (注册表 + 常见路径回退) + Workshop 文件夹
- `ui/main_window.py`: QSplitter 左右布局 + 状态栏
- `ui/instance_list.py`: QListWidget 实例列表 (选中/添加/删除)
- `ui/instance_edit_dialog.py`: 添加/编辑实例对话框 (路径浏览 + Steam 自动检测)
- `ui/mod_list_view.py`: ModTableView 骨架 (QAbstractTableModel + Checkbox + 拖拽)

### 待实现 (Phase 3+)
- Mod 扫描 (About.xml 解析, 三源扫描)
- Mod 缓存
- 配置读写 (ModsConfig.xml)
- 游戏启动 (subprocess)

## 环境
- Python: 运行正常
- PySide6: 已安装
- 平台: Windows 11
