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
