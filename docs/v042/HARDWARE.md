# 真实硬件记录 · D 层

宿主 HUAWEI NbDE-WXX9，i5-1155G7、Intel i915、Ubuntu 24.04.5、6.8.0-155-generic、GNOME Shell 46.0、Wayland。日用系统为已安装 V0.4.1，使用 V0.4.2 工作树只读探测，另执行一次临时蓝牙扫描。未安装新版。以 [清单](CHECKLIST.md) 中命令复查。

|项目|结果与依据|判定|
|---|---|---|
|启动交接|[日志](boot.log) 中最近一次图形会话就绪，单次 LIU 同步，旧四条 Xwayland 错误来自 GDM|历史证据，非受控重启验收|
|显示|eDP-1 主屏 1920×1080 60 Hz 100%，HDMI 未连接，内屏背光非零|读数通过，物理双屏与唤醒未测|
|主题和电源|[硬件日志](hardware.log) 读取电池 69%，锁定启用，静态图片 1672×941 与内置图一致，GDM CSS 引用和双猫资源可解码。全局 Yaru-blue，主目录单独绑定日间双猫|状态通过，未验证真实密码输入和锁屏画面|
|蓝牙|BlueZ 已开，一个已配对设备。执行 bluetoothctl --timeout 5 scan on，记录 17 个不同地址，未保存地址。命令结束瞬间仍在发现，后续 bluetoothctl show 确认 Powered yes、Discovering no。见 [扫描日志](scan.log)|扫描通过，未开关、配对或断连|
|网络|Wi-Fi 和有线均连接，扫描到 21 项。journalctl -b -u NetworkManager -o short-monotonic 显示有线 +6.452 秒、无线 +9.611 秒激活|状态通过，未验证实际断网恢复及流量切换|
|声音|pactl 返回 4 个输出、2 个输入，各有有效默认项|只读通过，真实切换和拔插未测|
|扩展与进程|[现场记录](live.log) 五个扩展 ACTIVE，两个用户计时器中一个属 LIU，服务 inactive，未见 LIU 常驻 Python。通过 gnome-extensions info、systemctl --user、ps、sysfs 采样|当前状态通过，不推断扩展启动顺序或单个扩展占用|

现场无持续黑屏，未做真实重启、关机、用户切换、认证、挂起、休眠、断网或物理音频改路。缺少外屏与可中断的独立物理会话。未用模拟数据补齐。
