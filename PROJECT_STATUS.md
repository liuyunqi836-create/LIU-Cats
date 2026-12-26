# Nothing-inspired minimal visual branch · experimental first pass

Branch: `feature/liu-os-nothing-minimal`
Base: `feature/liu-os-stability-v042` at `90e55687823540535bd7c87ad1f31e666a374b08`

Owner-approved direction: NothingOS-inspired, minimal layout, no transparency; preserve LIU Day (white cat/light blue) and LIU Night (black cat/deep navy). GPL-3.0 selected; root `LICENSE` and `THIRD_PARTY_NOTICES.md` added.

First implementation pass:
- Updated `engine/design.py` shared day/night palette and reduced radius.
- Updated `desktop/glass/shell.css.in` and generated stylesheet for opaque panels, compact controls and flat notifications.
- Removed runtime blur effects and actor watchers from `desktop/glass/extension.js`; kept LIU brand menu and theme switching. Legacy blur settings are ignored for compatibility.
- No third-party source or assets copied yet. GNOME 50 code from dot-ui-linux is not assumed compatible with Ubuntu 24.04 / GNOME 46.

**Validation pending.** No claim of test success. Run Python syntax, CSS regeneration/diff, existing automated tests, GNOME Shell 46 enable/disable, GTK4/libadwaita rendering, Wayland/X11 screenshots, theme rollback and resource comparison in an isolated test account. Do not deploy to the daily-use account or merge to main until evidence is reviewed.

[Design specification](docs/LIU_OS_NOTHING_MINIMAL_DESIGN.md) · [Third-party notices](THIRD_PARTY_NOTICES.md) · [Test report](TEST_REPORT.md) · [Change log](CHANGELOG.md)

---

# V0.4.2 · 稳定性专项，尚未正式通过

基线 f19f221，分支 feature/liu-os-stability-v042。已修复安装器切换空窗、补强旧文件保护和音频设备回读。真机仅读取已安装 V0.4.1 的运行状态并短时扫描蓝牙。V0.4.2 测试安装仅发生在隔离环境。未改日用配置、认证、引导或主分支。

[验收结果](TEST_REPORT.md) · [真机证据](docs/v042/HARDWARE.md) · [黑屏调查](docs/v042/BLACK_SCREEN.md) · [性能](docs/v042/PERFORMANCE.md) · [风险与恢复](docs/v042/RISKS.md) · [主人验收清单](docs/v042/CHECKLIST.md)

下一步先在可中断测试账户对照原生与 LIU 的启动、锁屏、息屏及唤醒，再接入外屏完成热插拔和设备断连测试。黑屏根因、真实重启与休眠回归未关闭。保持当前阶段，不制作 ISO。

---

# V0.4.1 · 部分通过，等待项目主人验收

GitHub V0.4 基线 f6a0f21，本地包含菜单修复 e5fb150。工作区开始时干净，从 e5fb150 创建 feature/liu-os-control-center-v041，保留 V0.4 和更早分支。未部署到日用账户，未改 GNOME 核心、PAM 或启动链。

已完成可逆安装卸载、异步刷新与退出、恢复点检查、窄窗口布局、静态日夜页面、登录重复调度修复。控制中心继续调用原有主题引擎和系统服务。网络认证、蓝牙配对、显示排列和自动挂起由 GNOME 设置处理。无新增常驻服务。

未能确认历史黑屏根因，尚缺物理双屏、登录认证、实际锁屏解锁、重启及休眠恢复。退出 GC 警告仍存在，见 [风险](KNOWN_ISSUES.md)。[验收记录](TEST_REPORT.md) · [资源测量](docs/LIU_OS_PERFORMANCE.md) · [改动清单](CHANGELOG.md)

![白猫首页](docs/v041/day.png)

---

# V0.4 · 控制中心开发版，部分通过

从 V0.3 的 5360c22 分出 feature/liu-os-control-center-v04。V0.3 仍缺完整发布验收。历史高风险安装入口保持封存，已修的事务故障注入测试通过。登录黑屏、物理多屏、重启恢复仍需验证。

普通用户在仓库根目录运行 `./control-center.py`。需要 Ubuntu 24.04 的 /usr/bin/python3、python3-gi、GTK 4 和 libadwaita 1.5。依赖现有桌面接口，未安装常驻服务。没有替换原生设置、GDM 或日用主题引擎。

- 概览和六个分类共用 engine.design 配色。高级壁纸和定时调用已有 LIU 管理器。已托管的 V0.3 定时器继续使用安装目录。未托管时首次应用由原有引擎建立用户定时器，之后不要移动仓库。
- NetworkManager、BlueZ、Mutter、PipeWire 兼容层和 UPower 按页读取。连接认证、配对、显示更改和挂起策略由 GNOME 设置完成。更新启动 update-manager。系统快照入口依赖 Timeshift。
- 外观页在发现九宫格兼容问题时提供修复。系统页可恢复 LIU 主题和撤销最近一次偏好设置。主题快照不包含系统文件。涉及已被其他程序修改的键时遵守引擎保护规则。
- [测试和截图](TEST_REPORT.md) · [限制](KNOWN_ISSUES.md)

---

# LIU OS V0.3 · 开发验证中

从 b6ae59e 创建 feature/liu-os-desktop-v03，主分支、宿主部署、启动链和系统认证未改动。默认 Lite，静态双猫。当前开发成果尚未通过发布验收。

- 定时器事务与配置关联，重复恢复、故障注入、V0.2 已有配置保留有测试。
- Ubuntu Dock 与 GTK 位置、多屏、隐藏设置，顶部品牌菜单、原生指示器、通知样式、可选矢量图标在隔离桌面运行。
- Files 沿用 Nautilus。锁屏仅集成原生背景。登录标志是独立可选模块，仅离线检查。已有机器上的双猫 GDM 布局未打包进普通安装。
- [实测矩阵](TEST_REPORT.md) · [性能与分组](docs/LIU_OS_PERFORMANCE.md) · [未关闭风险](KNOWN_ISSUES.md) · [最简设计](docs/LIU_OS_MINIMAL_DESIGN.md)

## 开发提交

- 0b6ccfb recovery: retain unit intent until settings commit and preserve prior configuration
- a7104b6 design: generate day and night Shell styles from shared colors and metrics
- 4d017e4 dock: reuse Ubuntu Dock, detect installed launchers and expose placement, intelligent hide and outputs
- 3f03e9f panel: add native LIU OS menu and scope panel and notification styles to the active palette
- c48dc28 icons: add optional original scalable files, places and application themes with native fallback
- 13ab74b notifications: improve source and workspace contrast in bright mode
- 90de1ca dock: leave removable volumes and trash in Nautilus by default
- 54f36c9 login: isolate optional dual-cat GDM branding with backup, verification and restore
- c8e7691 files: support Xfce terminal icon alias and verify schemes, native lock background, migration and ownership
- a602bff migration: plan normalized V0.2 settings and verify restoration of an existing config
- c1dd8c8 test: compare isolated compositors and measure GTK focus, Dock launch, files and notification flows
- 92108ec acceptance: record isolated Shell screenshots, Dock switching, recovery and compositor samples

以下为各历史版本当时的状态。

---

# LIU OS V0.2.1 · 部分通过，等待验收
基于 feature/liu-os-desktop-v02 的 9a54ddc。仅开发分支，无 Release、无 ISO、无引导变更。日用账户保持 V0.2 Balanced 静态双猫自动切换，未替换已部署代码。

- 已实施旧入口默认拒绝、历史归档校验、冲突回滚与恢复重试、隔离会话性能探针。
- [测试矩阵](TEST_REPORT.md) · [故障注入](docs/acceptance/recovery.log) · [性能与局限](docs/LIU_OS_PERFORMANCE.md) · [风险](KNOWN_ISSUES.md)
- [Wayland 日间](docs/acceptance/wayland-day.png) · [Wayland 夜间](docs/acceptance/wayland-night.png) · [X11 管理器](docs/acceptance/x11-night.png)
- 顶栏、Dock、GTK 观察到亮暗外观，启停后扩展 ACTIVE，未验证每个区域的模糊像素。系统菜单和通知截图在本地核对，不公开网络信息。锁屏未测。
- 未完成独立账户、重启和休眠门禁，不能签署最终稳定性通过。动态长测经用户取消。

---
# LIU OS V0.2 · 开发版，待验收
分支 feature/liu-os-desktop-v02，基线 feature/liu-os-foundation 7ff2a79。未动日用账户、EFI、GRUB 或 main。按 README 在测试账户试用，未生成 ISO 或正式 Release。

- 可运行：用户主题事务、双猫亮暗、手动锁定及自动调度生成、分类图库、三档偏好、原生幻灯片生成、事件驱动顶栏和 Dock 效果、GTK 管理器。
- 部分验证：会话恢复、长期动态播放、兼容应用的外观继承、原配置回退。系统菜单、通知、欢迎页与控制中心未实现独立毛玻璃。
- [日间截图](docs/screenshots/day.png) · [夜间截图](docs/screenshots/night.png) · [测试](TEST_REPORT.md) · [性能](docs/LIU_OS_PERFORMANCE.md) · [限制](KNOWN_ISSUES.md) · [使用与恢复](README.md)

## V0.3 候选工作（未开始）
1. 先补 V0.2 门禁，测试账户跨时钟、休眠、多用户和重启，验证迁移、断电恢复和旧扩展冲突。
2. 固定硬件、真实 GPU 及完整周期重复测量，跟踪动态资源释放。未通过前保持默认静态。
3. 按支持范围适配桌面菜单、通知、锁屏及无障碍。完善窄屏、热插拔与错误提示，避免 Shell 私有对象修改。

## 相对 V0.1 的文件清单
- .gitignore
- CHANGELOG.md
- KNOWN_ISSUES.md
- PROJECT_STATUS.md
- README.md
- TEST_REPORT.md
- boot.sh
- desktop.sh
- desktop/glass/extension.js
- desktop/glass/metadata.json
- desktop/glass/stylesheet.css
- docs/LIU_OS_PERFORMANCE.md
- docs/screenshots/day.png
- docs/screenshots/night.png
- engine/core.py
- engine/dynamic.py
- engine/profiles.py
- engine/schedule.py
- engine/theme.py
- engine/ui.py
- engine/wall.py
- install.sh
- liu.py
- tests/audit.py
- tests/cli.sh
- tests/core.py
- tests/display.sh
- tests/gtk.py
- tests/pairs.py
- tests/perf.py
- tests/session.sh
- tests/timer.py
- tests/wayland.sh
# LIU OS V0.1 · 待项目主人验收
仓库 LIU-Cats，分支 feature/liu-os-foundation，原 main 86a43f3。仅工程基础，不提供安装镜像。范围内已交付审计、设计契约、测试和风险登记。原 16 个文件的运行代码和素材保持原样，README 增加安全提示。

|审查入口|结论|
|---|---|
|[审计](docs/LIU_OS_AUDIT.md) · [问题](KNOWN_ISSUES.md)|2 项 P0、4 项 P1、3 项 P2、1 项 P3。暂停旧脚本自动部署|
|[架构与目录](docs/LIU_OS_ARCHITECTURE.md) · [模块](docs/LIU_OS_MODULES.md)|规划十个模块，当前只有主题、定时器、扩展、部分恢复和实验开机代码|
|[安全](docs/LIU_OS_SECURITY.md) · [兼容性](docs/LIU_OS_COMPATIBILITY.md)|恢复契约待实现，加载及引导待验证|
|[设计](docs/LIU_OS_DESIGN_SYSTEM.md) · [性能](docs/LIU_OS_PERFORMANCE.md)|三档为设计，未实现或测量|
|[测试报告](TEST_REPORT.md) · [路线及 V0.2 清单](docs/LIU_OS_ROADMAP.md)|离线测试可复跑，先处理安全阻断再扩展功能|

验收建议：确认风险分级与默认 Lite，复跑 python3 tests/audit.py，核对 git diff --stat 86a43f3。未启动 V0.2，未合并或创建 Release。原工作树可直接继续使用。
