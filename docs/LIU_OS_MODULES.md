# 模块契约（目标接口，尚未发布）
每个写操作携带版本、事务 ID 和 dry_run，返回 changed、skipped、conflicts、error_code。只读查询不创建服务。调用者不传 shell 字符串。失败分为能力缺失、冲突、拒绝、部分完成，可通过事务 ID 查询恢复状态。

|模块 / 现状|唯一职责及接口|依赖、退出方式与演进|
|---|---|---|
|Desktop 部分|apply_surface(profile) 管理顶栏、Dock、动画|GJS 46 / Ubuntu Dock，disable 解绑定，V0.3 信号驱动|
|Control Center 规划|preview / apply，显示、声音、网络跳转系统面板|GTK4、Adw、用户协调库，关窗退出，V0.4|
|Theme Engine 部分|resolve(time,profile) 返回颜色、主题、图标，唯一写外观键|Gio、Yaru，V0.2 由 switch.sh 演进为一次性任务|
|Wallpaper Manager 部分|select(schedule) 返回文件 URI，唯一写背景键|本地资源、同一 timer，静态立即退出，动态停用释放解码器，V0.2|
|Welcome 规划|first_run(version) 引导可跳过，完成后写用户标记|Adw、控制库，完成或跳过退出，V0.5|
|Store 规划|search、plan、install、remove，显示依赖变化|APT 查询，复用授权事务，关闭不打断 dpkg，V0.5|
|Diagnostics 规划|snapshot(fields) 只读硬件、CPU、内存、磁盘和网络|proc/sys、现有系统接口，超时取消，V0.4|
|Recovery 部分|diff、restore(id) 只处理托管对象|现有恢复脚本向事务清单迁移，单次运行，V0.5|
|Update 规划|status、history、upgrade(plan) 记录版本|与 Store 共用 APT 锁，保留安全更新，不另设轮询，V0.5|
|Installer 规划|build(manifest) 输出镜像及校验报告|隔离构建机、deb、Ubuntu 安装链，构建后销毁工作环境，V0.6|
