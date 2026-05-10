# RimHululu — RimWorld 启动器

## Goal

构建一款类似 Minecraft MultiMC 的 RimWorld 启动器，支持多游戏版本实例隔离、Mod 手动排序、独立存档管理。

## Phases

| Phase | 内容 | 状态 |
|-------|------|------|
| 0. 项目脚手架 | 目录结构、main.py 最小窗口 | complete |
| 1. 数据模型 + 持久化 | dataclass + JSON 读写 | complete |
| 2. 实例管理 | CRUD + 版本检测 + Steam 路径 + UI | complete |
| 3. Mod 扫描 + 展示 + 手动排序 | 三源扫描 + About.xml 解析 + QTableView 拖拽 | pending |
| 4. 配置读写 + 启动游戏 | ModsConfig.xml 读写 + subprocess 启动 | pending |
| 5. UI 打磨 | 右键菜单、中文、主题、错误处理 | pending |
| 6. 测试 + 发布 | PyInstaller 打包 + README | pending |

## Key Questions

- 无待解决问题

## Errors Encountered

- 无错误

## v1 不做

- Mod 多版本管理
- Mod 自动拓扑排序（Kahn 算法、communityRules 导入）
- 内置 Mod 下载器

## 技术栈

Python 3.12 + PySide6 + JSON 文件存储
