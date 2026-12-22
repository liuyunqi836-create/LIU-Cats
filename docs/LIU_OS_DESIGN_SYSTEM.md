# LIU Design System 0.3

[运行时令牌](../engine/design.py) 和 [Shell 模板](../desktop/glass/shell.css.in) 是桌面配色来源。改动后在仓库根执行 python3 -m engine.design，tests/desktop.py 比较生成物与仓库 CSS。图标从同一份绘制数据按主题生成。

|语义|Day|Night|
|---|---|---|
|表面|#f4faff|#132336|
|正文|#173451|#e5f1ff|
|强调|#155f98|#a7d6ff|
|Dock|#b7dafa|#152640|
|文件夹|#65afe8|#4786bd|

系统 UI 字体、系统缩放与 Adwaita 标题级别。4 px 网格，8 px 行距，12 px 圆角，16 px 内容边距，24 px 分组。Dock 44 px，原生 symbolic 状态图标随主题着色，操作区优先 40 px。顶栏 91% 不透明，强调色悬停 13%、按下 23%，顶栏即时反馈，三档均不启用桌面动画。Dock 三档不透明度默认 95/72/52%。不增加装饰阴影。GTK4 复用 Adw 组件、系统焦点环和深浅色能力。

项目绘制的 SVG 覆盖文件夹、主目录、文件、设置、终端、通用浏览器和部分 MIME 图标，16–512 px。浏览器品牌图标、网络、声音、电量和其余类型使用本机 Humanity、Adwaita、hicolor 等已有资源，不打包第三方图标。GDM 在独立进程使用固定的双猫蓝白标志。双猫壁纸沿用现有仓库资产，公开发行前仍需核对素材授权。
