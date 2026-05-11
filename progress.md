# Progress Log

## 2026-05-11 Session

### Phase 0: 项目脚手架 ✓
- 创建目录结构 + requirements.txt + .gitignore
- src/main.py 最小 PySide6 窗口
- 验证: 窗口显示正常

### Phase 1: 数据模型 + 持久化 ✓
- GameInstance / ModInfo / ModListConfig / AppSettings dataclass
- config_store.py JSON 读写
- 验证: round-trip 正常

### Phase 2: 实例管理 ✓
- instance_service: CRUD + 版本检测 (Version.txt)
- steam_service: 注册表读取 + Workshop 路径检测
- UI: 左侧实例列表 + 添加/编辑对话框
- 验证: 窗口启动正常, 实例管理流程可用

### Phase 3: Mod 扫描 + 展示 + 手动排序 ✓
- mod_scanner: 三源扫描 + About.xml 解析 + 版本过滤
- mod_cache: JSON 缓存 + 目录指纹失效
- mod_list_view: QTableView + Checkbox + 拖拽行排序 (moveRow)
- 验证: 扫描引擎单元测试通过, UI 启动正常

### Phase 4: 配置读写 + 启动 ✓
- config_service: ModsConfig.xml 读写 + 自动备份
- launch_service: subprocess (local) / steam://run (Steam)
- main_window: 保存/启动按钮 + 错误提示
- 验证: XML round-trip 正确, UI 启动正常

### Phase 5: UI 打磨 ✓
- ui/theme.py: DESIGN.md 颜色令牌 → Qt stylesheet (light/dark)
- mod_list_view: 右键菜单 (启用/禁用, 打开文件夹, Steam Workshop)
- main.py: 应用 light theme
- 验证: 主题样式应用正确, 右键菜单功能可用

### Phase 6: 测试 + 发布 ✓
- 7 个单元测试全部通过
- README.md (中文)
- scripts/build.py PyInstaller 打包脚本

### 全部 7 个 Phase 完成
