# Progress Log

## 2026-05-11 Session

### Phase 0: 项目脚手架 ✓
- 创建目录结构: src/models/, src/services/, src/data/, ui/, tests/, resources/, scripts/
- 创建 requirements.txt (PySide6, pytest, pyinstaller)
- 创建 .gitignore
- 创建所有 __init__.py
- 创建 src/main.py 最小 PySide6 窗口
- 验证: `python src/main.py` 显示空窗口 — OK
- pip install PySide6 — 成功

### Phase 1: 数据模型 + 持久化 ✓
- 创建 src/models/instance.py — GameInstance dataclass
- 创建 src/models/mod.py — ModInfo dataclass
- 创建 src/models/config.py — ModListConfig + AppSettings dataclass
- 创建 src/data/config_store.py — JSON 读写全功能
- 验证: Python 脚本测试 round-trip — OK

### Phase 2: 实例管理 ✓
- 创建 src/services/instance_service.py — CRUD + 版本检测 + save_data_path 解析
- 创建 src/services/steam_service.py — 注册表读取 + 常见路径回退 + Workshop 路径
- 创建 ui/main_window.py — QSplitter 左右分栏 + 状态栏 + 实例刷新
- 创建 ui/instance_list.py — QListWidget + 选中/添加/删除信号
- 创建 ui/instance_edit_dialog.py — 表单对话框 + 路径浏览 + Steam 自动检测
- 创建 ui/mod_list_view.py — ModTableView 骨架 (QAbstractTableModel + Checkbox + 拖拽声明)
- 更新 src/main.py — 项目根目录加入 sys.path, 使用 ui.MainWindow
- 验证: `python src/main.py` 启动正常 — OK

### 当前状态
- 进入 Phase 3: Mod 扫描 + 展示 + 手动排序
