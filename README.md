# LIU OS V0.3 · GNOME 46 开发分支

[状态](PROJECT_STATUS.md) · [验收](TEST_REPORT.md) · [实测](docs/LIU_OS_PERFORMANCE.md) · [设计](docs/LIU_OS_DESIGN_SYSTEM.md) · [轻量要求](docs/LIU_OS_LIGHTWEIGHT_STANDARD.md)

![隔离 X11 桌面](docs/v03/desktop.png)

## 普通用户试用
建议使用干净测试账户和固定检出目录。仅支持一份 LIU 写入者和一份 Ubuntu Dock。先核对 gnome-extensions list --enabled 和 systemctl --user cat liu-os.service。已有其他版本托管的日用账户请勿直接切换脚本路径。历史版本说明仅用于审计。

    /usr/bin/python3 liu.py backup "$HOME/liu-before-03.json"
    /usr/bin/python3 liu.py icons
    /usr/bin/python3 liu.py glass
    /usr/bin/python3 liu.py --no-timer apply profile=lite mode=auto wallpaper_mode=static

glass 只复制到不存在的扩展目录。已有 V0.2 同名扩展时会拒绝覆盖。重新登录测试账户后运行 gnome-extensions enable glass@liu-os.local，检查 info 输出 ACTIVE。用 /usr/bin/python3 liu.py gui 调整 Dock 和主题，点击应用会设置用户调度。仅测试单次外观时用 --no-timer gui。主题备份用 restore 加备份路径恢复。完全退出托管先执行 liu.py stop 和 liu.py original，再停用本次新增的扩展。原图标和扩展文件保留。外部改动按键跳过，V0.2 已托管账户不会自动接管新增 Dock 键。

## 可选登录标志
普通安装不包含 GDM。system/gdm/brand.py check 在临时目录验证原生 logo。管理员审查代码后可用 sudo /usr/bin/python3 -I system/gdm/brand.py apply 添加标识，备份在 /var/backups/liu-gdm-*，restore 只撤销该模块。恢复后使用安装前的 GDM 主题，原装 Ubuntu 即返回原装标志。已有自定义 GResource 的机器仍保留原先主题。未实测管理员操作，禁止作为日用部署验收依据。

---

# LIU OS V0.2.1 · 稳定性修复候选

以 9a54ddc 为基线。仅更新开发分支，日用环境仍是已安装 V0.2 Balanced，静态双猫按本地时间切换。动态长测经项目主人取消。没有将本分支自动部署到日用账户。

旧版三个入口固定返回 77，历史字节与 SHA-256 见 legacy/。不使用下文旧版安装、卸载或任何系统启动命令。新事务若中断，在同一用户、同一部署路径先核对 ~/.local/state/liu-os 下 pending.json 与 units.pending.json，再运行 /usr/bin/python3 liu.py recover。不要删除日志来强行重试。恢复仅在实时值与预期写入值一致时撤销；冲突保留，单元内容异常则中止。详见 TEST_REPORT.md 和 KNOWN_ISSUES.md。

---
# LIU OS V0.2 · 双猫桌面开发版

[状态与改动](PROJECT_STATUS.md) · [测试](TEST_REPORT.md) · [性能样本](docs/LIU_OS_PERFORMANCE.md) · [限制](KNOWN_ISSUES.md)

![隔离 GNOME 会话的白猫主题](docs/screenshots/day.png)
![隔离 GNOME 会话的黑猫主题](docs/screenshots/night.png)

目标 Ubuntu 24.04 / GNOME 46，系统 Python 3、PyGObject、GTK4、libadwaita 1.5、GdkPixbuf、Yaru-blue、Humanity 和 DMZ。Ubuntu Dock 可选。用普通账户从稳定、本人控制的检出目录启动。定时任务引用这里的代码，移动目录、切分支或更新前先执行 stop。无需 sudo，不执行旧版安装脚本。

## 当前已有 V0.1 的账户
同一用户只允许一套写入者。先检查 systemctl --user cat liu-cats.timer liu-cats.service 以及 gnome-extensions list --enabled。确认属于旧版后才暂停，记录原有开关，以便恢复。不要运行旧版 restore.sh 覆盖后来的偏好。更推荐先在独立测试账户试用。

    systemctl --user disable --now liu-cats.timer liu-cats.service

旧版扩展已启用时执行 gnome-extensions disable liu-glass@liu.local。新扩展可选，使用 /usr/bin/python3 liu.py glass 复制到用户目录，不覆盖已有目录。重新登录后执行 gnome-extensions enable glass@liu-os.local，并检查 info 状态。旧版目录不删除。首次使用先备份，界面仅在点应用或恢复默认时提交主题。

    /usr/bin/python3 liu.py backup ~/liu-before.json
    /usr/bin/python3 liu.py gui

## 脚本入口
    /usr/bin/python3 liu.py apply mode=day profile=balanced
    /usr/bin/python3 liu.py apply mode=night
    /usr/bin/python3 liu.py apply mode=auto day=07:00 night=19:00
    /usr/bin/python3 liu.py apply wallpaper_day=06:30 wallpaper_night=18:30
    /usr/bin/python3 liu.py add day /absolute/file.jpg
    /usr/bin/python3 liu.py list day
    /usr/bin/python3 liu.py apply profile=visual wallpaper_mode=static
    /usr/bin/python3 liu.py export ~/liu-settings.json
    /usr/bin/python3 liu.py import ~/liu-settings.json
    /usr/bin/python3 liu.py restore ~/liu-before.json
    /usr/bin/python3 liu.py reset

手动 day/night 持续锁定。自动按系统本地时区，两个壁纸时间同时留空则跟随主题。所有性能档仅使用静态图，并关闭桌面动画。旧配置的 random 和 dynamic 字段仍可读取，按静态壁纸处理。九宫格保留 Ubuntu Dock 的原生调用路径，避免只读常量报错。

默认配置 ~/.config/liu-os/settings.json，状态、导入图片和快照 ~/.local/state/liu-os/。导出不含图片，跨机先导入相同资源。backup 保存配置与显式键值，restore 只信任本机登记的原始备份字节，可能在下一次自动调度时重新计算。reset 恢复产品默认，original 尝试恢复首次接管前的偏好并停止托管调度。外部改动跳过，不强制接管。pending.json 存在时停止写入，须人工检查 before/after 与当前键和单元，不能直接删除。

## 退出与回退
    /usr/bin/python3 liu.py stop
    /usr/bin/python3 liu.py original

停用新扩展 gnome-extensions disable glass@liu-os.local。仅对原先已启用的旧版组件恢复对应状态，例如 systemctl --user enable --now liu-cats.service liu-cats.timer 和 gnome-extensions enable liu-glass@liu.local。不会删除图片与扩展目录。--no-timer 用于隔离测试或单次调试，不会暂停已运行的定时器。

---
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

### 单独固定双猫主目录图标

安装 LIU 图标后，运行 `/usr/bin/python3 liu.py pin-home`。主目录通过 GVfs 的
`metadata::custom-icon` 使用双猫 SVG，Ubuntu 快捷开关改写全局图标主题时仍可显示。
LIU 应用或同步主题时会更新已绑定的日夜版本。需要支持此属性的桌面图标管理器，例如 DING。
运行 `/usr/bin/python3 liu.py unpin-home` 或恢复原始主题（`original`）可解除绑定。
手动更换或清除自定义图标后，自动同步会停止跟随。无需增加后台进程。

### V0.4.1 控制中心

在项目根目录用普通用户运行 `./install-control-center.py`，然后在“显示应用”中搜索“LIU 控制中心”，或运行 `gtk-launch local.liuos.ControlCenter`。安装需要 desktop-file-utils。应用写入用户数据目录下的 liu-os-v04，入口写入 applications。保留原双猫主题管理器和已有定时器。重复安装内容一致时复用，文件不同则停止，不自动覆盖。没有新增后台服务。

本机使用的无动画设置可按需在 GNOME 46 + Ubuntu Dock + Tiling Assistant 上复现。先记录原值以便恢复。九宫格需要保留原生调用路径，单独关闭 animate-show-apps 在部分版本上会导致点击无效。

```sh
gsettings set org.gnome.desktop.interface enable-animations false
gsettings set org.gnome.shell.extensions.dash-to-dock animation-time 0.0
gsettings set org.gnome.shell.extensions.dash-to-dock dance-urgent-applications false
gsettings set org.gnome.shell.extensions.dash-to-dock animate-show-apps true
gsettings set org.gnome.shell.extensions.tiling-assistant enable-tile-animations false
gsettings set org.gnome.shell.extensions.tiling-assistant enable-untile-animations false
```

#### 已有 V0.4 安装

关闭控制中心后在仓库目录执行。以下命令按需要单独选择。

- `./install-control-center.py upgrade` 支持原版 f6a0f21 和包含菜单修复的 e5fb150。先按文件内容匹配旧版，将旧目录移至同一数据目录下的私有备份，再安装新版。遇到自定义文件或同名链接时停止。
- `./install-control-center.py uninstall` 将受管应用和入口移入私有备份，保留配置、桌面扩展和壁纸。若定时器或当前背景依赖此目录，则拒绝移动，需先迁移这些依赖。不会自动停止服务。
- 若要撤销升级，先确认没有依赖新目录的任务。保留新目录，将其改名，再将升级时输出的备份目录中的 app 移回原位置。升级前后的入口相同。恢复卸载则还需把备份中的 local.liuos.ControlCenter.desktop 移回用户 applications 目录。不得覆盖后来修改的文件。

原有 V0.3 托管定时器继续使用 V0.3 引擎，安装控制中心不会改写它。
