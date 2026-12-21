# 架构决策 001 · 保留 Ubuntu 基座
状态为设计批准候选。V0.1 仅审计、规范和测试，旧主题代码原位冻结。

1. 硬件层沿用 Ubuntu 内核、固件、Mesa 和供应商驱动，由 Ubuntu 更新。禁止以品牌包替换 ABI。
2. 系统层保留 systemd、APT/dpkg、NetworkManager、音频和安全更新。系统动作通过独立授权边界，桌面不写 /etc。
3. 用户层由 Python 3 一次性任务解析版本化配置、生成差异并调用 Gio。定时器只唤醒一次协调者。GNOME 46 / GJS 仅实现 Shell 内视觉，Wayland 优先。
4. GTK4 + libadwaita 展示层复用相同控件和配置接口。同步短调用走 Python 库，长操作返回任务 ID、进度、可取消边界和结果，系统变更走受限 D-Bus。应用关闭后不保留空闲代理。

## 状态流（规划）
系统只读 /usr/share/liu-os/defaults.json → XDG_CONFIG_HOME/liu-os/settings.json（默认 ~/.config）→ 单次预览。schema_version、profile、profiles、schedule、manual_until 为独立字段。未知版本只读，缺省 Lite，非法输入不写。偏好是意图，GSettings 是实际状态，XDG_STATE_HOME/liu-os 保存事务，运行锁在 XDG_RUNTIME_DIR。禁止反向监听形成写回环。

请求 → 校验能力 → 获取用户锁 → 读取实际键 → 比对所有权和差异 → 安全快照 → 应用 → 回读 → 记录。相同输入无差异则退出。定时与登录竞争合并，手动覆盖至下个边界。引导阶段独立运行，不依赖 home、网络或用户总线。

## 目录与依赖演进
当前根目录保留兼容入口、资源、单元、扩展和 Plymouth，新增 docs、tests 和项目记录。未来首次有可用实现时才创建以下目录，每次迁移需保留兼容调用和路径测试。

|目录|装配边界|
|---|---|
|branding/{logos,icons,wallpapers,fonts,plymouth}|共享原件和资产授权记录，按包引用|
|desktop/{extensions,themes,dock,wallpaper-engine}|按 Shell 大版本隔离适配器|
|applications/{control-center,welcome,store,diagnostics}|独立按需启动 GUI|
|services/{theme-service,wallpaper-service,system-monitor}|协调任务与按需采样，目录名不意味着守护进程|
|system/{packages,systemd,dconf,defaults}|默认值、单元、软件包清单|
|packaging/debian、installer、recovery|deb 构建、隔离镜像配方和恢复工具|

优先 Ubuntu 仓库依赖，基础包不依赖视觉特效、镜像工具或 Store。构建依赖与运行依赖分离，记录来源、版本、许可、安装体积和卸载影响。变更通过独立分支、测试、评审、可逆提交，禁止强推主线。
