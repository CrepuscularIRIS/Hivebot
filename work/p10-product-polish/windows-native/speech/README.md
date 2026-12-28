# 先试说，再接电话

[Windows 操作步骤](../START-HERE.md#先检查本机语音) · [回放日志](linux.txt) · [合成输入](check.wav)

| 要核对什么 | 预期与实测 |
|---|---|
| [首次准备](speech-cold.png) | 空团队先取消下载，再重试。关闭面板重开，DSH 继续下载。校验 INT8 模型、词表和 VAD 的大小与 SHA-256。 |
| [试说](speech-trial.png) | 麦克风不可用时给出提示。试说时关闭面板会停止采集。重新试说只显示识别文字，回环聊天服务未收到新请求。 |
| [接听后回答](speech-incoming.png) | 接听测试 Bot 的自填问题，核对识别文字后提交。原问题只收到一次答复。朗读由测试替身接收。 |
| [会议](speech-meeting.png) | 先确认同意，再听写、保存并生成原文摘录。重启后能打开已保存的文字，听写同意框未勾选。 |

## Windows 托管机实测

[c0f1c47bf 的 Windows Server 2025 日志](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52405994298/job/162105968937) · [摘录](windows.txt) · [首次准备](windows-cold.png) · [本机试说](windows-trial.png) · [确认回答](windows-incoming.png) · [听写与摘要](windows-meeting.png)

同一套件冷启动，取消、重试与校验均成功，三处识别结果均为 “Hello, can you hear me.”。麦克风输入、聊天和朗读仍使用测试替身。

## 证据边界

表格中的图来自 Linux x64 的隔离 Electron，界面里的 Windows 字样来自原生版构建。基座 DS Bot 0.4.15，内嵌 DSH 0.2.2-rc.5。语音采集、WAV 编码、SenseVoiceSmall INT8、问题处理和文档保存走实际代码。聊天模型为本机回环服务，输入由 Web Audio 注入，系统朗读被拦截。未使用真实麦克风、音箱、外部聊天服务或用户密钥。Windows 托管机另跑同一脚本，Windows 11 实机按[核对单](../WIN11-CHECK.md)记录。

样本是用 eSpeak NG 生成的 “Hello. Can you hear me?”。三处听写都检查关键词 “hear me”，日志保留完整结果。另用自动语言对合成的中文短句试验时出现明显误听，例如「我们明天下午三点开会」被识别为拉丁字母和数字。这个固定样本只能验证处理流程。普通话准确率、真人口音和噪声仍待实测，交付前务必核对转写。

## 如何复现

Windows 在一次性普通测试账户下按 I 完成构建。在相同版本的仓库根目录运行下列命令。测试脚本和合成音频仅随仓库提供，首次需能从引擎指定的地址下载约 241 MB。测试会新建空团队，不会接入日用团队。不要在正在工作的桌面运行自动化测试。

```powershell
python -m pip install playwright
python -X utf8 -IB integrations/windows-native/local_speech_smoke.py native-shots
```

Linux 开发机需事先将本分支原生适配层应用到相同版本的隔离测试构建。脚本默认从空缓存开始。若仅复验离线识别，可追加 `--cache /path/to/verified-assets`，目录内放置 DSH 锁定的 model.int8.onnx、tokens.txt 和 silero_vad.onnx。脚本复制到临时团队并核对原始文件摘要。仓库和安装包不包含这些权重。

```sh
bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/local_speech_smoke.py /tmp/native-shots /path/to/isolated/dsbot
```

合成样本可用下列命令生成近似输入。不同版本的合成器或重采样器可能产生不同的字节，正式回放使用仓库中的固定文件。

```sh
espeak-ng -v en-us -s 142 -w /tmp/hello.wav 'Hello. Can you hear me?'
ffmpeg -i /tmp/hello.wav -ar 16000 -ac 1 -f s16le /tmp/hello.pcm
python -c "import wave,pathlib; w=wave.open('/tmp/check.wav','wb'); w.setparams((1,2,16000,0,'NONE','')); w.writeframes(pathlib.Path('/tmp/hello.pcm').read_bytes()); w.close()"
```

DS Bot 和 DSH 提供底层语音、语言配置与模型校验。Hivebot 增加侧栏设置、私密试说、来电问题复核与会议入口。切回旧构建前请先退出通话并停止准备。应用到团队的语言和识别服务属于团队设置，切换构建不会还原，需在切换前恢复原选择。
