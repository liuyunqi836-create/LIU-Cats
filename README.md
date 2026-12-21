# LIU OS · V0.1 工程基础

[开发报告与文档索引](PROJECT_STATUS.md) · [开放风险](KNOWN_ISSUES.md) · [测试记录](TEST_REPORT.md)

> 当前仅供审计。旧脚本存在同名文件覆盖和启动链恢复风险，不要在日用主机执行下列历史安装或还原命令。

## LIU Cats 原始说明
Ubuntu 24.04 / GNOME 46 双猫桌面。每天 07:00 切换白猫和浅蓝色，19:00 切换黑猫和深蓝色。
![白天](day.png)
![夜晚](night.png)

在项目目录依次执行 `bash install.sh` 和 `bash desktop.sh`，注销后重新登录以加载顶栏和 Ubuntu Dock 毛玻璃扩展。已有旧版请勿重复安装。用 `systemctl --user list-timers liu-cats.timer` 检查定时器。

恢复桌面时先运行 `bash ~/.local/share/liu-cats/undo-glass.sh`，再运行 `bash ~/.local/share/liu-cats/restore.sh`。

## 可选的开机动画（实验性）
仅针对 UTC+8、硬件时钟使用 UTC、无启动解密提示、未配置 default.plymouth 的 Ubuntu GRUB + initramfs-tools 系统。尚未实机重启验证。请先检查 boot.sh 和启动配置。脚本会添加 splash 参数并更新 initramfs 和 GRUB。开机时按时间选择壁纸，以明暗渐变呈现呼吸效果。

安装用 `sudo bash boot.sh`，还原用 `sudo bash boot.sh undo`。没有自动重启。
