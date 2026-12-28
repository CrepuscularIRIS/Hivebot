# 预览和指点的媒体组件实测

使用固定版 Electron 44.7.0 与安装器实际复制的 native-view.mjs 和 point.mjs。只在一次性 GitHub 托管 Windows 会话和本项目双 Xvfb 隔离环境运行。生产安装包不含本目录。测试使用真实窗口枚举、捕获、像素读取、全屏切换、轨道关闭和显示器裁剪。菜单的选择回调由脚本触发，不替代用户亲自选窗或多显示器实机验收。

[托管机工作流](../../../../.github/workflows/windows-media.yml)只保留验证文字。选择随机标题窗口，检查画面由红转蓝。指点时只在内存里读取测试屏的 PNG 宽高，核对右下角裁剪范围，不上传截图。[Linux 回执](linux.txt)在本项目双 Xvfb 和 Fluxbox 上取得。同版本 Linux Electron 仅在临时副本中以 test.mjs 作为主入口，将两个待测模块放在同级目录并创建空的 profile 文件夹，由 quiet-replay/run.sh 启动。
