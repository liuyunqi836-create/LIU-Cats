# LIU OS V0.1 审计记录

基线为 https://github.com/liuyunqi836-create/LIU-Cats 的 main，86a43f3ea09ecc8178de43825c9f4a21abfbb74e。此前为 0cbe4d6、a2736e3。远端与本地相同，未见同名开发分支。原树无已跟踪改动。另有未跟踪 README.txt、cats.png、glass/、pair.svg、preview.html、terminal.bash、theme.sh。独立 worktree 隔离，未移动、发布或执行这些文件。旧 glass 缺日间样式监听，theme.sh 另写同一组设定，terminal.bash 绑定个人路径，HTML 只模拟桌面。不可混装。

## 证据边界
逐读根目录 14 个文本文件，核对两张 1672×941 RGB PNG 和 Git 文件模式。下文行号按基线。风险及验收条件见[风险表](../KNOWN_ISSUES.md)。静态后果与实际观察分开，未执行真实安装或恢复。

|路径|数据流与结论|
|---|---|
|README.md 6–13、install.sh 1–26|依赖当前目录，Bash、coreutils、dconf、GSettings、用户 systemd 和可写会话。复制资源和固定名称单元，生成恢复命令后写两种 URI、zoom，再启用单元。没有独立卸载器。第二次 mkdir 失败退出，不会产生多个同名单元，也不能修复半安装。|
|liu-cats.service 3–7、liu-cats.timer 3–8、switch.sh 3–15|用户管理器启动及本地 07/19 点触发，Persistent 补错过的时间，oneshot 退出。用户管理器启动不等同每次图形登录。Yaru-blue 两种主题与 Ubuntu Dock schema 被硬绑定。基础安装也写 Dock 色。|
|desktop.sh 2–27、enable-glass.py 1–8|依赖 PyGObject/Gio。先复制扩展，再保存旧脚本和八个 Dock 键，追加 UUID，保留其他启用项。没有检查禁用列表和加载错误。恢复先禁用扩展再恢复脚本和键，最后才由基础恢复停止服务，存在并发窗口。|
|metadata.json、stylesheet.css、extension.js 7–46|ES 模块仅声明 46。亮暗样式由 Gio 信号触发，固定 4 秒扫顶层和 Dock 子树。Set 去重，正常 disable 会拆信号、计时器和效果。异常中断 enable 时清理不完整。Shell 内执行，模糊消耗合成资源，不能用单独进程 RSS 估算。|
|boot.sh 3–30、liu-cats.plymouth 4–7、liu-clock 3–10、liu-cats.script 1–15|唯一显式 root 入口。依赖 GRUB、alternatives、initramfs-tools、Plymouth script 插件和早期 date/ln。UTC 23–10 映射本地 07–18，默认夜图，按屏幕覆盖缩放，刷新回调改变全屏透明度。使用固定系统路径。无密码交互、无直接 EFI 写入、分区、格式化或自动重启命令。|

## 现场只读核验
Ubuntu 24.04、GNOME Shell 46.0、Wayland。用户 timer active，service inactive / success 符合一次性执行。当前扩展查询返回不存在，即使配置含 UUID 也不能认定加载成功。Ubuntu Dock 的 docking.js:221、dash.js:224 仍有匹配的容器和类名。未证明 Shell.BlurEffect、connectObject 及销毁顺序在运行中均正常，需新会话验证。

默认 Plymouth 链接指向 liu-cats，存在 91-liu-cats.cfg。lsinitramfs 检出 6.8.0-155-generic 镜像内时钟钩子、script.so、主题、current.png 和双图。本次运行内核参数无 splash，不据此宣称动画成功。当前用户早期 restore.sh 仅五个桌面键，缺仓库后补的 Dock 色，不能直接以新版说明推断旧备份。

## 信任与开销
审阅命令调用和三个历史版本的文本特征（curl、wget、常见 GitHub token 前缀、私钥头、password、token），未发现远程脚本执行或明文凭据。非全量秘密证明，Git 本地认证配置不入库。用户脚本未调用 sudo，但可被误用 root 运行。常驻成本集中在 Shell 内，切换脚本短时派生 gsettings。双图合计 2,567,336 字节，安装及 initramfs 另有副本，非实际运行内存或压缩增量。性能实测范围见测试报告。
