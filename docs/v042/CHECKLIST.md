# V0.4.2 真机验收清单

在可中断的测试账户进行。先保存工作，确认有本地键盘、鼠标、已知网络、原设置截图和恢复通道。日用账户未授权升级、卸载或恢复。每轮记录日期、boot ID、协议、配置版本、复现动作、预期、实际、证据和恢复结果。遇黑屏单独记录，不能把一次正常当成修复。

## 每次操作前后

在仓库目录执行以下只读检查，输出保存到不同文件。缺少配置的原生账户略过 LIU 专属检查。不要拍摄密码、地址或通知内容。

```bash
date --iso-8601=seconds
echo "$XDG_SESSION_TYPE"
PYTHONPATH=. /usr/bin/python3 tests/boot042.py
PYTHONPATH=. /usr/bin/python3 tests/status041.py
systemctl --user list-timers --all liu-os.timer
gsettings get org.gnome.desktop.background picture-uri
gsettings get org.gnome.desktop.background picture-uri-dark
gsettings get org.gnome.desktop.screensaver picture-uri
gsettings get org.gnome.desktop.session idle-delay
gsettings get org.gnome.settings-daemon.plugins.power idle-dim
gdbus call --session --dest org.gnome.Mutter.DisplayConfig --object-path /org/gnome/Mutter/DisplayConfig --method org.freedesktop.DBus.Properties.Get org.gnome.Mutter.DisplayConfig PowerSaveMode
```

### 已有证据

- [x] 日用 V0.4.1 单屏、同步、主题配置、静态壁纸、锁屏资源、双猫绑定、Dock 与背光只读检查。
- [x] 物理网络和音频状态、蓝牙五秒扫描并确认停止。
- [x] 隔离 V0.4.2 双虚拟输出、缩放和主屏切换。不能计作物理测试。

### 待项目主人操作和签收

|状态|测试动作|通过条件及恢复路径|
|---|---|---|
|待测|正常重启三次，再执行正常关机、断电后开机|分别计时至 GDM、密码确认至桌面。无持续黑屏，登录后及五分钟后重复检查。失败保留日志，按黑屏报告处理|
|待测|Wayland、Ubuntu on Xorg 各登录、注销、重新登录，分别锁定及解锁|双猫图与密码框可见，原生认证正常，主题与时间匹配，原账户可进入。测试后还原原会话|
|待测|交流电及电池下分别自动息屏、唤醒、合盖挂起、唤醒；仅在系统已支持时测休眠到磁盘|记录是否恢复画面、亮度、网络、声音、锁屏、主屏、计时器。出现异常先记录现场，避免反复强制断电|
|待测|接入 HDMI，扩展、镜像、切主屏、调整分辨率和缩放，热拔插及双屏唤醒|两屏可用、无错位或重复 Dock，失去画面不确认变更，等待 GNOME 超时回退。拔外屏并恢复原设置|
|待测|使用非关键蓝牙设备开关、扫描、配对、断开、重连|可复连，保留原配对。不要用唯一的输入设备做断连试验|
|待测|本地操作 Wi-Fi 断开、恢复和有线切换|检查默认路由及实际访问，复原原连接。避免在远程会话中操作|
|待测|耳机、麦克风和扬声器低音量切换、静音、恢复及拔插|默认设备、声音、回读一致，恢复原音量及设备|
|待测|跨 07:00、19:00 与至少一整天使用|保持 Lite、静态、双猫、导航和定时器，检查进程与 PSS 趋势。异常先导出记录再按备份恢复|

验收人 ______　日期 ______　结论 ______　关联日志 ______
