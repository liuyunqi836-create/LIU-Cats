# LIU OS Nothing-inspired minimal desktop · first implementation pass

- Owner selected GPL-3.0; added root LICENSE and THIRD_PARTY_NOTICES.md.
- Created branch feature/liu-os-nothing-minimal from V0.4.2 commit 90e5568.
- Updated engine/design.py with a shared opaque LIU Day/LIU Night palette, reduced corner radius and Nothing-inspired restrained monochrome styling while retaining the LIU light-blue identity.
- Updated desktop/glass/shell.css.in and generated desktop/glass/stylesheet.css: solid top panel, compact controls, restrained separators, smaller radii and no shadows.
- Updated desktop/glass/extension.js to preserve LIU brand menu and theme switching while removing runtime blur effects and actor watchers. Legacy blur/radius config values remain readable but are ignored.
- No upstream source or artwork copied in this pass. dot-ui-linux is GNOME 50-era and requires a GNOME 46 compatibility port before extension code can be considered.
- Not yet tested on a live GNOME 46 session. Run existing static, GTK, Shell extension, theme rollback and performance tests before deployment.

---

# V0.4.2 · 稳定性与验收

- 9a68bd0 修改 install-control-center.py、tests/isolate041.sh，新增 tests/interrupt042.py。原子升级、权限检查、备份与中断重试。
- 424daff 修改 center/backend.py，新增 tests/devices042.py。蓝牙缺失属性保护、音频延迟回读和设备失联提示。
- 2a1a277 修改 tests/account041.sh、tests/sample041.py，新增 tests/boot042.py、compare042.sh、display042.py、display042.sh、endurance042.py、map042.js、measure042.py 及 docs/v042 下的取证日志和截图。
- 项目状态、测试、已知问题、变更记录、性能文档和 docs/v042 五份专项报告。完整清单可用 git diff --name-status f19f221..HEAD 查看。

---

# V0.4.1 · 控制中心稳定性修复

|提交|修改文件与作用|
|---|---|
|3f46475|engine/schedule.py、tests/timer.py 移除冗余启动触发并验证日历保留。system/gdm/brand.py 固定离线检查使用 dconf。|
|d45d268|install-control-center.py、README.md、tests/install041.sh、tests/isolate041.sh 新增安装清单校验、已知版本升级、可逆卸载和临时账户测试。|
|a6782d3|center/app.py、center/backend.py、tests/control_settings.py、tests/control_window.py 取消过期排队任务、退出等待线程、回读设置、拦截过期表单、精简首页、窄屏重排并限制图片缓存。|
|1eafa4d|tests/account041.sh、tests/compare041.sh、tests/sample041.py、tests/status041.py 和 docs/v041 下的截图与日志。|

更新 PROJECT_STATUS.md、TEST_REPORT.md、KNOWN_ISSUES.md、CHANGELOG.md、docs/LIU_OS_PERFORMANCE.md。control-center.py 保持普通用户启动和拒绝 root 的原逻辑。提交和文件明细可用 `git log --oneline e5fb150..HEAD` 与 `git diff --name-status e5fb150..HEAD` 查看。

---

# 静态桌面更新

移除壁纸轮播生成器、播放方式和控制中心动画开关。旧动态与随机配置按静态图片解析。保持日夜定时和九宫格原生路径。

# V0.4 · 开发中

- 9a04f62 引入按需系统状态、主题调用、音频控制与蓝牙接口。
- fd9369c 新增 GTK4 控制中心、六类设置、偏好备份和九宫格兼容入口。
- b041674 新增真实窗口、虚拟音频、双输出、配置恢复和 Dock 点击回归测试。
- 延续 V0.3 的全局动画偏好、双猫主目录绑定和外部改动保护。无 main 合并、无 Release。

---

# V0.3 · 未发布

- 关联用户单元和配置的恢复日志，保留接管前已存在的偏好。
- 新增共享设计令牌、顶栏品牌菜单、通知样式、Ubuntu Dock 原生选项、可选双主题 SVG 图标和独立 GDM 标志。
- 增加 Wayland 双输出和 X11 软件对照、十轮扩展启停、文件操作、焦点到绘制测量和界面截图。

---

# V0.2.1 稳定性候选
- 22ad1bc 封存三个旧入口并验证历史字节。
- 051c978 增加恢复重试、单元事务与故障注入。
- 781671c 增加外部编辑、重复恢复保护及验证记录。
- 5227ee7 增加静态桌面、GPU、绘制间隔测试和截图。
- 本次记录更新验收边界。可用 git log --oneline 9a54ddc..HEAD 核对。

# V0.2 开发提交（按时间）
- ed3a292 safety: guard legacy installer collisions and gate experimental boot entry
- ae32ff9 engine: add locked user snapshots, exact reset and rollback on application failure
- ca5242c themes: coordinate blue Day and Night palettes, icons, cursors, background and optional Dock
- 78776bd schedule: generate a single local user timer for editable boundaries and clock changes
- 75686bd wallpaper: add classified image library, resolution matching and native slideshow
- eeb1fa8 profiles: validate independent Lite, Balanced and Visual options and preserve external edits
- c82dbe3 glass: use native compositor effects and event-driven lifecycle in isolated GNOME 46
- 557474c cli: wire profile, library, registered backup, restore and schedule actions
- 868e00d ui: connect GTK4 and libadwaita theme editor to engine and local wallpaper library
- 39f6f4a test: run isolated GNOME Shell X11 and Wayland sessions and capture real GTK screens
- 9714ecf test: isolate visual effect costs and exercise timer update rollback
- 44ea4c0 fix: honor isolated GUI writes, check pending transactions and test Wayland actions
- 9638dc6 guard: isolate display test helpers and prevent sync after scheduler removal
- 收尾提交更新报告、迁移说明、限制和文件清单。完整记录以 git log 7ff2a79..HEAD 为准。
# LIU OS 变更记录
## V0.1 开发中，未发布
- ff5f617 基线审计和风险登记。
- 74a4aad 架构、模块、设计、兼容和路线。
- 2345a46 安全授权和恢复契约。
- e848bff 性能测试方案与未测矩阵。
- b93ad21 隔离特征测试。
- 本次收尾提交增加项目状态、测试结论和旧入口警告。通过 git log --oneline 86a43f3..HEAD 核对完整记录。
