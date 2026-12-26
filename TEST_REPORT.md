# V0.4.2 · 验收矩阵

[日间](docs/v042/day.png) · [夜间](docs/v042/night.png) · [窄窗口](docs/v042/narrow-0.png) 均为真实 GTK 程序的隔离 X11 截图。主机信息及硬件命令见 [D 层](docs/v042/HARDWARE.md)。以下命令在仓库根目录执行。

|层级|命令与证据|结果|
|---|---|---|
|A 静态检查|bash tests/verify.sh，[审计](docs/v042/verify.log)|语法、旧脚本封存校验通过|
|B 自动化|同一脚本，PYTHONPATH=. /usr/bin/python3 tests/devices042.py|事务、磁盘满、外部配置修改、单元失败、重复恢复、延迟回读和拔出注入通过|
|B 安装|[中断复测命令](docs/v042/RISKS.md)、[安装记录](docs/v042/install.log)|五个强制中断点、f19f221 升级、重复卸载、权限及链接冲突通过|
|C 隔离桌面|bash tests/display042.sh，[读回](docs/v042/display.log)|Mutter 双屏切主屏、停用副屏、缩放 100%→200% 和恢复通过。每个虚拟输出只有一种分辨率|
|C 设备|bash tests/control_audio.sh，[日志](docs/v042/devices.log)|两个虚拟输出及两个虚拟输入的默认切换、35% 音量与静音恢复通过|
|C X11|bash tests/center.sh 和 bash tests/control_grid.sh，[页面](docs/v042/pages.log)、[九宫格](docs/v042/grid.log)|Xvfb 控制中心日夜与三档、窄窗口、开合九宫格通过。隔离 portal 音频连接警告，设备另行测试|
|C 资源|bash tests/compare042.sh 和 bash tests/isolate041.sh bash tests/account041.sh tests/endurance042.py|[对照采样及两分钟压力测试](docs/v042/PERFORMANCE.md) 完成，长期未测|
|D 硬件|[只读探测和限时蓝牙扫描](docs/v042/HARDWARE.md)|部分通过。物理单屏和设备状态可见|
|E 人工|[逐项勾选](docs/v042/CHECKLIST.md)|待项目主人操作，未签收|

安装、耐久测试使用 bwrap 命名空间 UID 1041，未创建宿主账户。GNOME 会话使用临时 HOME、独立总线和显示服务，仍共享宿主 UID。未用虚拟测试代替物理设备或认证验收。

---

# V0.4.1 · 最终验收记录（部分通过）

Ubuntu 24.04.5 LTS，GNOME Shell 46.0，Mutter 46.2。测试安装到临时目录。未对日用桌面执行更新、注销、锁屏、重启、挂起或物理设备改路。

[日间首页](docs/v041/day.png) · [夜间首页](docs/v041/night.png) · [外观页](docs/v041/night-appearance.png) · [窄屏首页](docs/v041/narrow-0.png) · [窄屏外观](docs/v041/narrow-1.png) · [窄屏电源](docs/v041/narrow-5.png)

以上是实际 GTK 窗口在 Xvfb 的截图。未用 Xvfb 代替硬件测量。

|项目|实际结果|
|---|---|
|安装、重复安装、卸载、重装|[命名空间临时用户 liu-test，UID 1041](docs/v041/install.log) 通过。额外文件、符号链接和在用单元阻止破坏性操作。临时目录重建 f6a0f21 和 e5fb150 两个安装包，均成功备份升级。|
|配置备份与恢复|[独立进程回读](docs/v041/install.log) 通过。过期表单、备份篡改、偏好外部修改均被拒绝。旧版事务故障与定时器回归见 [verify](docs/v041/verify.log)。未测试整机重启。|
|X11、日夜、窄窗口|[已安装程序](docs/v041/account-x11.log) 通过无总线 X11 测试。另有 [独立会话](docs/v041/window.log) 实测日夜各三档、七个页面、连续切换、侧栏折叠、关闭后线程退出。截图画布 380×640，内容 370×630。九宫格两次点击 [关闭→打开→关闭](docs/v041/grid.log)。|
|Wayland|[独立无头 Shell](docs/v041/wayland.log) 显示页识别 1280×720 主屏和右侧 1024×768 屏，窗口可关闭。另跑 [扩展对照](docs/v041/shell.log)，同 UID 独立总线。|
|网络和蓝牙|[日用会话只读](docs/v041/hardware.log) Wi-Fi、有线均连接，最终扫描 27 项，蓝牙开启、一个已配对设备。未测配对、断开重连或认证。|
|显示和声音|物理内屏 1920×1080、60 Hz、100%。读到 4 个输出和 2 个输入，默认设备存在。[隔离 PipeWire](docs/v041/audio.log) 两个输出和两个输入的默认设备切换、35% 音量、静音与恢复通过。物理改路、分辨率切换、双屏未测。|
|电池与恢复|UPower 末次采样 82%，使用电池。休眠恢复和重启恢复未测。|
|GDM 与锁屏|[资源检查](docs/v041/hardware.log) gdm.css 引用的猫图与卡片均可解码。离线 logo SVG 与 dconf 校验通过。锁屏启用，背景与项目静态原图一致。未实测真实登录、退出和锁屏解锁。|

复测命令见下。最后一项仅读取本机状态。显示测试需可用的 GNOME 和虚拟显示依赖。

```bash
bash tests/isolate041.sh bash tests/install041.sh
bash tests/isolate041.sh bash tests/account041.sh
bash tests/verify.sh
bash tests/center.sh
bash tests/control_wayland.sh
bash tests/control_audio.sh
bash tests/control_grid.sh
bash tests/compare041.sh native 03 041
PYTHONPATH=. /usr/bin/python3 tests/status041.py
```

[性能口径与样本](docs/LIU_OS_PERFORMANCE.md) · [黑屏、启动时间线与未测项](KNOWN_ISSUES.md)

---

# 静态桌面回归

三档配置与 static、random、dynamic 共九种组合在已安装的引擎中均选取静态图片，并计划关闭动画。verify.sh、center.sh 和 control_grid.sh 通过。桌面设置已回读，Dock 跳动和两个平铺动画键关闭，动画时长为零。登录禁用设置及锁文件通过 no-fade.sh check，未注销实测。第三方应用内部动效不受保证。

# V0.4 · 控制中心部分验收

Ubuntu 24.04.5 LTS，GNOME Shell 46.0，内核 6.8.0-155-generic，libadwaita 1.5。个人 Wayland 会话只读探测，另有一次 Dock 单键修复。界面截图来自 920 × 660 Xvfb + Cairo 实际 GTK 窗口。测试会话隔离 HOME，但没有独立 UID。

[白猫概览](docs/v04/day.png) · [黑猫概览](docs/v04/night.png) · [外观](docs/v04/night-appearance.png) · [九宫格点击结果](docs/v04/grid.png)

|项目|结果与边界|
|---|---|
|真实桌面|Wayland 首页窗口映射并关闭。NetworkManager 报 Wi-Fi 已连接，扫描结果 35 项，无有线设备。BlueZ 已开启，接口返回两行，未执行连接或断开。没有保存 SSID、地址和密码。|
|显示|Mutter 实机识别 eDP-1 主屏 1920 × 1080、60 Hz、100%。bash tests/control_wayland.sh 识别 1280 × 720 主屏和 1024 × 768 右屏，并打开显示页。未实际切换分辨率。|
|声音|实机读取 4 路输出和 2 路非监听输入。bash tests/control_audio.sh 单独运行 PipeWire、WirePlumber 和 pipewire-pulse。首轮选择监听源失败，改用两个 remap 虚拟麦克风。两个 null 输出、两个虚拟输入都切换默认设备、设置 35%、静音和解除并回读成功。未改变实机音量。|
|电源|UPower 读取 100% 已充满。息屏键仅在隔离 keyfile 中写入、回读和撤销。自动挂起、节能策略未测。|
|外观和恢复|bash tests/center.sh 经独立引擎进程切换日夜各三档，备份日间 Lite、应用夜间 Visual 再恢复，核对图标。四种偏好撤销及拒绝覆盖后续修改通过。六页遍历和退出通过，未逐项点击全部控件。不是操作系统重启测试。|
|九宫格|bash tests/control_grid.sh 隔离 GNOME X11，xdotool 实际点击两次，OverviewActive 为 false → true → false。未出现同类错误。日用机修改后未获取点击确认。|
|回归|bash tests/verify.sh 通过，包括事务、CLI、定时器、封存哈希和双猫保护。未执行更新、整机恢复和系统重启。|

## 性能采样

- 实机 Wayland 从应用对象创建前至 GTK map 信号一次 106 ms，不含解释器导入和首帧合成。
- Xvfb 在 activate 后延迟 250 ms 检查，启动计时 373 ms 时已映射。遍历页面后读取进程 smaps_rollup，RSS 184572 KiB，PSS 90774 KiB。静置 3 秒的进程 CPU 计时差四舍五入至 0.00%。不代表长期功耗或 GPU 性能。
- 隔离环境出现 portal 无法挂载 FUSE 与连接 PipeWire 的警告。音频在单独的隔离服务中验证。关闭后测试进程退出，无新增常驻代理。未建立跨版本性能比较。

---

# V0.3 验收矩阵 · 部分通过

系统 Ubuntu 24.04.5 LTS，Shell 46.0。隔离 HOME、显示器和会话总线，共享 UID。以下图片都是测试会话实拍屏幕内容。GPU 环境为 Wayland headless 双虚拟输出 1280×720 和 1024×768。X11 为 1600×900 Xvfb 软件渲染。未将测试版本装到日用账户。

|项目|Wayland|X11|
|---|---|---|
|日夜|[白猫双输出](docs/v03/wayland-day.png) [黑猫双输出](docs/v03/wayland-night.png)|[日间 Lite](docs/v03/day.png) [夜间 Balanced](docs/v03/night.png)|
|顶栏和 Dock|双屏背景、主屏单 Dock。GTK 回调改为左侧、固定、多屏再复位，检查配置及位置键|[桌面](docs/v03/desktop.png) [品牌菜单](docs/v03/brand.png) [启动](docs/v03/launch.png) [切换到运行中窗口](docs/v03/switched.png)|
|Files|未独立回归|GIO 复制、移动、列目录、比对内容、删除临时副本。Nautilus [目录](docs/v03/files.png) 与 [搜索 receipt.txt](docs/v03/search.png)|
|消息|未独立回归|[原生通知](docs/v03/notification.png)，未测历史清除和权限拒绝|
|性能模式|Lite、Balanced、Visual 静态，十轮启用后 ACTIVE，GTK 应用、非法时间拒绝和重置通过|三档静态，十轮启用后 ACTIVE|
|显示与原生功能|两个 GTK 窗口切换，缩放 2 的管理器进程存活|鼠标点击、键盘搜索、主题及文件窗口切换|
|锁屏、登录、注销|仅背景设置、标志解码与模拟 dconf 编译。未实测认证|未测|
|休眠、重启、物理热插拔|未测|未测|

初次 X11 文件窗口未出现在测试显示器，原因是测试总线先于虚拟屏幕启动，D-Bus 激活应用可能继承原 DISPLAY。已将 Xvfb 置于独立总线外层，两轮复测均打开 Home 并找到文档。首轮 X11 性能探针环境变量导出晚于 Shell，结果弃用。最终表采用修正后样本。未测用户手工拖排、网络挂载、系统更新或完整 Ubuntu 功能回归。切回 auto 仅测试当前时间与模拟边界。

## 运行与证据
- bash tests/verify.sh 覆盖封存、恢复、单元失败、写盘中断、旧配置保留、图标冲突及收藏保护，见 [日志](docs/v03/verify.log)。
- bash tests/session.sh 和 bash tests/wayland.sh 使用隔离桌面。见 [操作摘录](docs/v03/operations.log)。首次截图中的工作区指示点对比度低，调整 CSS 后已重拍。
- bash tests/compare.sh 和 bash tests/lite-pair.sh 见 [数据与局限](docs/LIU_OS_PERFORMANCE.md)。日志只保留必要指标和告警计数。未采集密码，未发布系统菜单内的设备信息。动态壁纸依照使用偏好未启用。

---

# V0.2.1 验收记录 · 部分通过

环境 Ubuntu 24.04 LTS、GNOME Shell 46.0、Intel Iris Xe、普通 UID。独立 HOME、XDG_RUNTIME_DIR、会话 D-Bus 和显示器。只有日用账户且进程被 NoNewPrivs 限制，未创建独立 UID，不能作为账户边界测试。未重启、休眠、切换实际账户或改动用户调度。

## 安全门禁
执行 bash tests/verify.sh。见 [恢复日志](docs/acceptance/recovery.log)。所有旧入口包括 boot undo、旧审核参数及重复调用返回失败。git show 9a54ddc 与三份 archive 的 cmp 相同，原 SHA-256 见 legacy/SHA256SUMS。符号链接和同名用户文件未改。旧脚本本身没有执行。
- tests/faults.py 使用内存 GSettings、临时目录和替身 systemctl。注入 KeyboardInterrupt 后两次 recover，恢复原值。写键后模拟 ENOSPC，旧配置未动。反向写权限失败保留 journal，重试后还原。模拟 systemd 和补偿命令同时不可用，恢复连接后两次回放无残留单元。
- 模拟写后用户将 GTK 值改为 later，并把 settings.json 改为 Visual，故障回滚保留二者。tests/cli.sh 在独立 keyfile 后端确认覆盖过的颜色键保留，用户调整时间后 original 和 restore 均拒绝，文件哈希一致。证明限这些路径，不能保证无锁外部进程在比较与写入之间同时修改。
- tests/timer.py 验证重复安装无新操作、四边界、重启失败补偿和外部单元变更保护。旧版迁移仅模拟启用链接阻断、暂停后首次快照。未执行真实旧账户迁移或强断电。

## 桌面矩阵
运行 bash tests/session.sh 与 bash tests/gpu.sh。截图及日志位于 docs/acceptance。系统菜单与通知在 X11 另行截图检查，均使用原生样式，锁屏未执行。Shell 退出阶段还记录了 Gjs GC 回调警告，原因待确认。
|项目|Wayland|X11|
|---|---|---|
|会话|真实 Intel DRM，headless 双虚拟输出 1280×720 + 1024×768|Xvfb 软件渲染 1600×900|
|白猫 / 黑猫|手动调用与截图|手动调用与截图|
|自动|切回 auto，按当前本地时间计算|同左|
|三档与壁纸|逐档静态、导入 day.png|逐档静态、导入 day.png|
|扩展|启停三轮后检查状态|启停一轮后检查状态|
|重启、休眠、物理热插拔、跨点唤醒|未测|未测|

桌面用 --no-timer 隔离宿主。时间边界另由 tests/core.py 验证，不等于真实定时器跨点触发。视觉确认只针对截图，未验证实际显示器上的模糊半径和锁屏。测试 probe 只拷入临时目录，不随用户扩展部署。

---
# LIU OS V0.2 开发测试
基于 7ff2a79，最终代码 9638dc6。Ubuntu 24.04 / Shell 46.0 / GTK 4.14 / libadwaita 1.5。使用系统 Python。旧版记录保留在下方，旧断言已按风险修正。

|复现命令|实际结果|
|---|---|
|python3 tests/audit.py|5 项通过，旧版同名 timer 不再覆盖，旧版部分失败仍阻止重装|
|PYTHONPATH=. /usr/bin/python3 tests/core.py|memory 后端，异常回滚、未设置键、双色值、跨午夜、边界、手动锁定、图片去重和幻灯片生成、三档写入通过|
|bash tests/cli.sh|独立 keyfile，备份恢复、导入导出、拒绝非法时间、保留外部修改、撤销通过|
|PYTHONPATH=. /usr/bin/python3 tests/timer.py|替身 systemctl，重复调度、四个边界、重启失败还原、冲突保护通过。另用 systemd-analyze --user verify 校验生成的默认两单元，退出 0|
|bash tests/session.sh|隔离 X11 Xvfb 1600×900，Shell 扩展 ACTIVE，GTK 日夜窗口实际截图。曾发现底部裁切，改为固定底栏后复核|
|BASELINE=1 bash tests/session.sh 与 PAIRS=1 bash tests/session.sh|原生对照与单因素短测，见性能文档|
|bash tests/wayland.sh|独立无头 Wayland，1280×720 和 1024×768 两虚拟输出，GDK_SCALE=2 进程启动，扩展 ACTIVE。调用真实 GTK 回调，应用、拒绝非法输入、恢复默认通过|

初测 GTK 未透传 --no-timer 导致隔离总线 systemctl 失败，已修复并复测。未把无定时器测试当作真实调度验收。X11 会话出现临时用户目录、Tracker 和 GFileInfo 警告。扩展状态不代表所有模糊区域像素均已验证。未执行宿主注销、重启、休眠、切用户、真实多屏热插拔、第三方冲突矩阵或旧版迁移。测试脚本保留临时会话目录用于检查。正式性能门槛和启动验收未通过。

---
# V0.1 测试报告
基线 86a43f3，测试源码 b93ad21。Ubuntu 24.04、GNOME 46.0、Wayland，2026-12-21。仅离线特征测试与现场只读核验。

|命令或用例|预期与实测|结论|
|---|---|---|
|python3 tests/audit.py，test_syntax|四个 Bash 入口及 liu-clock 解析、Python AST、metadata 46 匹配|通过|
|test_hours|逐小时比较主题、配色、Dock 和 UTC+8 早期选图，24 组一致|通过，未模拟真实 RTC|
|test_duplicate_and_restore|首次安装、二次非零退出、仅一份 timer、恢复发出六次 reset 和 disable|特征符合，不能称幂等或完整卸载|
|test_known_collision|预置同名 timer 被替换|复现 P0-2，安全验收失败|
|test_partial_failure|模拟写入失败，恢复依赖后重试仍失败|复现 P1-3|
|node --input-type=module --check < extension.js 和 sh -n liu-clock|语法退出码 0|未验证 GJS API 与 BusyBox 环境|
|systemd-analyze --user verify ./liu-cats.service ./liu-cats.timer|退出码 0，现场 timer 活跃，最近服务成功退出|未等待真实边界|
|gnome-extensions info liu-glass@liu.local|当前会话未识别|未通过加载检查，原因待新会话区分|
|lsinitramfs 与配置路径核对|文件已入镜像|未重启、未运行 boot.sh|

初次模拟缺 grep 且误取 GSettings 第三个参数，修正测试替身后 5/5 符合基线断言。测试以临时 HOME、受限 PATH 和替身隔离，不验证真实键值、旧用户备份、系统授权和 GUI。修复缺陷后应反转缺陷断言。未测部分包括三档性能、X11、真机登录、桌面撤销、VM 引导、升级与 ISO。不能据此批准发行。


# LIU OS Nothing-inspired visual pass · pending validation

Branch: `feature/liu-os-nothing-minimal`. The initial code pass updates the shared day/night palette, generated Shell stylesheet and existing LIU Shell extension. The extension no longer attaches blur effects or watches Dock actors; it still retains the LIU brand menu and responds to theme/high-contrast changes. Existing blur/radius configuration keys are intentionally ignored for backward compatibility.

**Not yet tested:** Python syntax and CSS regeneration on Ubuntu 24.04, GNOME Shell 46 extension enable/disable, Wayland and X11 screenshots, GTK4/libadwaita rendering, day/night switching, upgrade/rollback, and resource comparison. Do not deploy this branch to the daily-use account until these checks pass.
