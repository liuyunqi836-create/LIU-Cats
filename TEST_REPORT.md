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
