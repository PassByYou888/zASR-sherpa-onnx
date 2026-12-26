# zASR-sherpa-onnx

> **Z 系开源项目导航**：本项目属于 Z 系开源生态。项目入口 [zpascal.net](https://zpascal.net/) · 能力与下载总览 [zpascal.net](https://zpascal.net/) · 桌面工作台 [Z-Studio](https://zpascal.net/zstudio.html) · 开源主页 [GitHub @PassByYou888](https://github.com/PassByYou888) · 问题反馈 [Issues](https://github.com/PassByYou888/zASR-sherpa-onnx/issues)

> 中文版：[README.md](README.md) | English version: [README_en.md](README_en.md)

**单后端独立语音识别（ASR）项目：通过 sherpa-onnx 离线 ONNX Runtime 运行 SenseVoiceSmall int8，封装为 LingoFuse 服务，带 Pascal 客户端与 CLI 演示、自适应 WebUI 与移动端网页演示、以及音频文件批量转写演示。**

zASR-sherpa-onnx 是 zASR 系列中的 sherpa-onnx 条目。每个 ASR 后端都作为独立仓库发布，并从本地权重离线加载单一模型后端。命名规则严格：`zTTS-<backend>` 只用于语音合成，`zASR-<backend>` 只用于语音识别。

本仓库只包含一个后端 `sherpa-onnx-sense-voice-int8`：导出为 int8 ONNX 的 SenseVoiceSmall 多语言语音模型，由 `sherpa-onnx`（ONNX Runtime）在本地执行。该模型识别普通话、粤语、英文、日语与韩语，还会返回语言、语音情感与音频事件标签。权重不提交到 Git，而是从 ModelScope 镜像 `PassByYou888/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17` 单独下载，备用源为官方 Hugging Face 导出 `csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17`。只需要两个文件：`model.int8.onnx` 与 `tokens.txt`。

## 亮点

- **单模型 Python 服务**：`asr_lf_service.py` 在端点 `ipc:asr` 上暴露 LingoFuse App `ASR`，只注册一个模型 `sherpa-onnx-sense-voice-int8`。适配器位于 `src/zasr/workers/sherpa_onnx.py`。
- **五种语言识别加自动语言检测**：支持普通话（`zh`）、粤语（`yue`）、英文（`en`）、日语（`ja`）与韩语（`ko`）。识别器以 `language=auto` 初始化；请求语言按 `auto`、`zh`、`en`、`ja`、`ko` 与 `yue` 校验，SenseVoice 返回的检测语言在 `language` 中报告。
- **CPU 上的小型 int8 模型**：必需模型文件总计 239,549,735 字节（约 228 MB）。本版本只验证了 CPU ONNX Runtime 路径，`provider=cpu`、`num_threads=2`、计算类型 `int8`。
- **SenseVoice 有用的输出字段**：服务返回带标点与逆文本归一化（ITN）的识别文本，并带 `emotion` 与 `event` 标签（如 `neutral` 与 `speech`）。`sherpa-onnx` 不提供校准置信度，因此 `confidence` 与 `language_probability` 为 `0.0`，WebUI 对语言置信度显示 `n/a`。
- **独立模型下载器**：`scripts/download_models.py` 校验 2 个必需运行时文件，优先从 ModelScope 下载，Hugging Face 为备用源。ModelScope 有官方 SDK 时用 SDK，否则回退标准库 HTTPS。
- **Pascal 客户端与 CLI 演示（1700）**：`clients/pascal/` 包含共享 ASR 客户端单元；`demos/pascal/_1700_ZASR_sherpa_onnx_CLI/zasr_demo_cli.lpr` 是单后端 10 项检查自检，可用 FPC 3.2.2 构建并保持 Delphi 兼容写法。
- **自适应 WebUI 与移动端网页演示（1701）**：在桌面或手机浏览器上传音频片段或使用内置样例。请求经 LingoFuse HTTP Bridge（`POST /ASR/asr.transcribe`）转到常驻的 `ipc:asr` 服务。
- **音频文件批量演示（1702）**：转写单个文件或文件夹，写出 `batch_report.json` 与 `batch_report.md`。
- **对新手友好的默认行为**：未设 `ASR_SERVICE_PYTHON` 时服务自动寻找可用的控制 Python；报告就绪前检查每个必需模型文件；对不支持的语言、缺失音频与未知模型给出清晰的错误码。

## 本版本已验证的结果

- **模型校验**：`scripts/download_models.py --check` 报告 `ok: true`，两个必需文件齐全，总计 239,549,735 字节（`model.int8.onnx` 239,233,841 字节，`tokens.txt` 315,894 字节）。证据：`source-data/demo/model_check_20261223.json`。
- **CPU 上用中文样例的单次服务自检**：`ok: true`；5.622 秒中文样例用 2.251 秒产出预期中文句子（RTF 0.4004，设备 `cpu`，计算类型 `int8`）。证据：`source-data/demo/selftest_cpu_zh_20261223.json`。
- **Windows x64 CPU 上的 Pascal CLI**：`RESULT: 10/10 PASS`，退出码 0。7.18 秒英文样例用 2.47 秒转写完成（RTF 0.344，设备 `cpu`），并给出检测语言 `en`、情感 `neutral` 与事件 `speech`。证据：`source-data/demo/_1700_ZASR_sherpa_onnx_CLI_result_cpu.json` 与 `_1700_ZASR_sherpa_onnx_CLI_run_cpu.log`。
- **CPU 上经 HTTP Bridge 的 WebUI**：内置英文样例在桌面截图那次运行中 2.73 秒完成（RTF 0.380）；中文样例在移动端截图那次运行中 0.48 秒完成（RTF 0.085）。都返回了带标点的文本与 ITN 归一化数字。截图见本 README 末尾。
- **CPU 上的文件批量演示**：2 个 MP3 文件（英文与中文）全部成功（2/2）；12.80 秒音频用 1.17 秒推理完成（英文 RTF 0.093、中文 RTF 0.089，实际耗时 1.46 秒）。证据：`source-data/demo/batch_cpu_20261223.json`、`.md` 与 `.log`。

## CPU 与 GPU

- **CPU**：安装 `requirements/model.txt` 中的包即可运行，无需安装 PyTorch。验证过的路径使用 sherpa-onnx 1.12.40、Python 3.12.10、ONNX Runtime CPU 执行、`num_threads=2` 与 `int8` 权重。热态调用在验证机器上 RTF 达到 0.085 到 0.40。新进程的首次调用还要付出模型加载时间（228 MB int8 模型约几秒）。
- **GPU**：本版本只验证了 CPU。worker 接受 `ASR_PROVIDER` 与配置字段 `provider`；其他机器上可能有启用 CUDA 的 sherpa-onnx 构建，但本版本未安装也未测量，因此 GPU 路径在本版本不受支持。`provider` 请保持 `cpu`。
- **如何选择**：`provider` 保持 `cpu`。它可移植，在现代 CPU 上快到足以做实时听写，也是本仓库验证过的路径。
- **SenseVoice 输出特性**：识别器初始化时启用了标点与 ITN（`use_itn=true`），因此文本返回时带标点，中文输出含 `。` 等标点以及 `9点`、`50` 等 ITN 归一化数字。模型报告 `lang`、`emotion` 与 `event`；sherpa-onnx 不暴露校准置信度分数。响应保留通用 zASR 结构，只含一个覆盖整段音频时长的区间。

## Python 依赖

本项目把轻量控制进程与 worker 环境分开。控制进程与 worker 按设计使用不同的 Python 安装。

1. **控制服务与工具**：`asr_lf_service.py` 与 `src/zasr/` 只用 Python 标准库加随仓的 `vendor/lingofuse` Python 绑定。建议 Python 3.10 或更新版本；本版本控制进程使用 Python 3.14.7。WebUI 代理与文件批量客户端也只用标准库。
2. **Worker 环境**：`src/zasr/workers/sherpa_onnx.py` 运行在独立虚拟环境 `<data-root>/envs/sherpa-onnx` 中。安装 `requirements/model.txt`：`sherpa-onnx`、`numpy`、`scipy` 与 `soundfile`。本版本使用 Python 3.12.10、sherpa-onnx 1.12.40、numpy 2.5.5、scipy 1.18.1 与 soundfile 0.14.0。验证过的 CPU 路径不需要 PyTorch、CUDA 工具包或 C++ 编译器。
3. **HTTP Bridge 与可选下载辅助**：`vendor/lingofuse/bridge.py` 需要 Flask。需要 WebUI 或批量演示时，把 `requirements/service.txt` 安装到控制 Python：其中含 `flask>=3.0`、`requests>=2.31` 与 `modelscope>=1.20.0`。下载器里 `requests` 与 `modelscope` 是可选的，因为它可以回退到标准库 HTTPS。

### 在 Windows 上安装 worker

```powershell
$env:ASR_LAB_ROOT = "<path-to-data-root>"
python -m venv "$env:ASR_LAB_ROOT\envs\sherpa-onnx"
& "$env:ASR_LAB_ROOT\envs\sherpa-onnx\Scripts\python.exe" -m pip install --upgrade pip
& "$env:ASR_LAB_ROOT\envs\sherpa-onnx\Scripts\python.exe" -m pip install -r requirements\model.txt
```

### 在 Linux 或 macOS 上安装 worker

```bash
export ASR_LAB_ROOT="<path-to-data-root>"
python3 -m venv "$ASR_LAB_ROOT/envs/sherpa-onnx"
"$ASR_LAB_ROOT/envs/sherpa-onnx/bin/python" -m pip install --upgrade pip
"$ASR_LAB_ROOT/envs/sherpa-onnx/bin/python" -m pip install -r requirements/model.txt
```

服务从 `config/service.json` 解析 worker 解释器（`${ASR_LAB_ROOT}/envs/sherpa-onnx/Scripts/python.exe`），Windows 路径不存在时回退到 Linux 路径 `${ASR_LAB_ROOT}/envs/sherpa-onnx/bin/python`。完整依赖说明与故障排查见 `docs/DEPENDENCIES.md`。

## 模型下载与校验

- **默认 ModelScope 仓库**：https://www.modelscope.cn/models/PassByYou888/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17
- **备用 Hugging Face 仓库**：https://huggingface.co/csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17
- **上游模型项目**：FunAudioLLM 的 SenseVoiceSmall，https://github.com/FunAudioLLM/SenseVoice ，由 k2-fsa 项目为 sherpa-onnx 导出，https://github.com/k2-fsa/sherpa-onnx 。模型导出卡声明 Apache-2.0。
- **运行时**：PyPI 上的 `sherpa-onnx`（Apache-2.0），在 CPU 上执行 ONNX Runtime。本仓库不随仓推理源码。
- **必需的运行时文件**：`model.int8.onnx` 与 `tokens.txt`。必需总大小：239,549,735 字节。
- **模型仓库中的可选文件**：`LICENSE` 与 `README.md`，运行推理不需要。
- **下载位置**：`<data-root>/models/sherpa-onnx-sense-voice-int8/`。权重绝不提交到 Git。

```powershell
$env:ASR_LAB_ROOT = "<path-to-data-root>"
python scripts\download_models.py                 # 优先 ModelScope
python scripts\download_models.py --check         # 仅校验本地文件
python scripts\download_models.py --source huggingface
python scripts\download_models.py --target "<model-dir>" --check
```

预期校验输出：`ok: true`，两个必需文件均为 `ok: true`，`total_bytes` 等于 239549735。下载器跳过已完整的文件，通过 `.part` 文件续传，并校验存在性与最小大小。见 `docs/MODELS.md`。

## 快速开始（Windows x64）

### 1. 准备数据根目录与模型

```powershell
cd <repository>
$env:ASR_LAB_ROOT = (Join-Path (Get-Location) 'data')
python scripts\download_models.py --check
```

若检查失败，去掉 `--check` 运行 `python scripts\download_models.py`。数据根目录下有 3 个子文件夹：`envs\sherpa-onnx`（worker 解释器）、`models\sherpa-onnx-sense-voice-int8`（权重）与 `out`（服务临时输出）。

### 2. 安装 worker 与 bridge 依赖

```powershell
python -m venv "$env:ASR_LAB_ROOT\envs\sherpa-onnx"
& "$env:ASR_LAB_ROOT\envs\sherpa-onnx\Scripts\python.exe" -m pip install -r requirements\model.txt
python -m pip install -r requirements\service.txt
```

### 3. 运行单次自检

```powershell
$env:ASR_PROVIDER = 'cpu'
python -X utf8 asr_lf_service.py --selftest --audio samples\zh.mp3 --language zh
```

或使用辅助脚本：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\run_selftest.ps1 -LabRoot $env:ASR_LAB_ROOT -Audio samples\en.mp3 -Language en
```

成功运行会打印含 `"ok": true` 与转写文本的 JSON。首次调用需要加载模型（228 MB int8 模型约几秒），较慢的机器请预留最多 300 秒。

### 4. 启动常驻服务

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -LabRoot $env:ASR_LAB_ROOT
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -Stop
```

若 LingoFuse 原生 DLL 不在 `deploy\` 中，请先运行 `scripts\fetch_runtime.ps1 -Source "<lingofuse>\Binary"`。原生 DLL 与可执行文件不存入 Git。

### 5. 构建并运行 Pascal CLI 演示

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_pascal_demo.ps1 `
  -Fpc "<path-to-fpc.exe>" `
  -ZCoreDir "<path-to-Z.Core.pas-folder>" `
  -LingoFusePascalDir "<path-to-lingofuse-import-folder>"
.\demos\pascal\Binary\_1700_ZASR_sherpa_onnx_CLI.exe --auto
```

构建脚本会把 `deploy\` 中的 4 个 LingoFuse 运行时 DLL 复制到可执行文件旁。`--auto` 会启动服务、执行 10 项检查并停止服务。加 `--keep-service` 可保留常驻服务。用 `--transcribe --audio=<path> --language=<code>` 做单条自定义转写。全部选项请运行 `--help` 或看 `docs/DEMOS.md`。

### 6. 运行 WebUI 与移动端网页演示

```powershell
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_sherpa_onnx_WebUI\start_web_demo.ps1
# 本机：http://127.0.0.1:8092/     同一局域网的手机：http://<host-ip>:8092/
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_sherpa_onnx_WebUI\start_web_demo.ps1 -Stop
```

脚本会启动 3 个组件：`ipc:asr` 上的 `asr_lf_service.py`、`127.0.0.1:8082` 上的 LingoFuse HTTP Bridge、以及 8092 端口的 WebUI 代理。打开 `/?demo=en` 会自动运行内置英文样例；`/?demo=zh` 运行中文样例。

### 7. 运行音频文件批量演示

```powershell
python -X utf8 demos\file_batch\_1702_ZASR_sherpa_onnx_FileReader\transcribe_files.py --input samples --out-dir out_batch --language auto
```

批量演示需要 `127.0.0.1:8082` 上的 HTTP Bridge（由 WebUI 脚本启动）或自定义的 `--bridge` 地址。它接受单个音频文件或文件夹，写出 JSON 报告与 Markdown 报告。

## 快速开始（Linux / macOS）

Python 服务、worker、下载器、WebUI 代理与批量客户端均可移植。已包含 shell 辅助脚本：

```bash
export ASR_LAB_ROOT="$HOME/asr-lab"
python3 scripts/download_models.py
# 请先在 $ASR_LAB_ROOT/envs/sherpa-onnx 创建 worker 环境。
# 请先把 liblingofuse.so 及其依赖库复制到 deploy/。
bash scripts/run_selftest.sh --audio samples/en.mp3 --language auto
bash scripts/start_service.sh
bash demos/web/_1701_ZASR_sherpa_onnx_WebUI/start_web_demo.sh
bash demos/web/_1701_ZASR_sherpa_onnx_WebUI/start_web_demo.sh --stop
```

本版本未验证 Linux 与 macOS 的运行时行为。确切测试范围见 `PLATFORM_COMPATIBILITY.md`。

## 架构

```mermaid
flowchart LR
  P["Pascal CLI 1700"] -->|"LingoFuse ipc:asr (App ASR)"| S["asr_lf_service.py (Python 控制进程)"]
  W["WebUI 1701 (桌面 / 手机浏览器)"] --> H["serve_web_demo.py :8092"]
  F["文件批量 1702 (transcribe_files.py)"] -->|"POST /ASR/asr.transcribe"| B["LingoFuse HTTP Bridge :8082"]
  H -->|"POST /ASR/asr.transcribe"| B
  B --> S
  S --> C["worker sherpa_onnx.py (envs/sherpa-onnx + sherpa-onnx ONNX Runtime，CPU int8)"]
  C --> D["models/sherpa-onnx-sense-voice-int8 (model.int8.onnx + tokens.txt，228 MB)"]
  C --> O["UTF-8 JSON 转写结果、检测语言、情感/事件标签、单区间耗时、RTF"]
```

## 仓库结构

- `asr_lf_service.py`：服务入口（`--info`、`--models`、`--selftest --audio`、常驻服务）。
- `src/zasr/`：服务配置、协议、worker 管理、LingoFuse 传输，以及唯一的 worker `workers/sherpa_onnx.py`。
- `config/service.json`：`sherpa-onnx-sense-voice-int8` 的服务配置；`provider` 为 `cpu`，`num_threads` 为 2，`language` 为 `auto`，`use_itn` 为 `true`，语言列表含 `auto`、`zh`、`en`、`ja`、`ko` 与 `yue`。
- `scripts/download_models.py`：模型下载器与校验器。
- `requirements/model.txt`：worker 依赖。`requirements/service.txt`：HTTP Bridge 与可选下载辅助。
- `vendor/lingofuse/`：随仓的 LingoFuse Python 绑定与 HTTP Bridge（MIT）。
- `clients/pascal/`：Pascal 客户端单元（`ASR.Types.pas`、`ASR.Json.pas`、`ASR.Protocol.pas`、`ASR.Client.pas`、`ASR.Service.Manager.pas`、`ASR.ShellRunner.pas` 及 LingoFuse 绑定）。`ASR.ShellRunner.pas` 是 LingoFuse shell runner 的本地 FPC 兼容副本，带 UTF-8 到 UTF-16 命令行修正。
- `demos/pascal/_1700_ZASR_sherpa_onnx_CLI/`：Pascal CLI 演示源码；构建产物输出到 `demos/pascal/Binary/` 并被 Git 忽略。
- `demos/web/_1701_ZASR_sherpa_onnx_WebUI/`：自适应 WebUI 与移动端网页演示（`index.html`、`serve_web_demo.py`、Windows 与 Unix 启动脚本）。
- `demos/file_batch/_1702_ZASR_sherpa_onnx_FileReader/`：音频文件批量转写演示（`transcribe_files.py`）。
- `demos/screenshots/`：真实运行的 JPG 截图，嵌在本 README 末尾。
- `samples/`：内置英文（`en.mp3`）与中文（`zh.mp3`）音频样例。
- `source-data/demo/`：脱敏的真实运行证据（CPU 检查、批量报告、模型校验）。
- `scripts/`：模型下载、运行时获取、服务启动、自检、Pascal 构建与 Unix shell 辅助脚本。
- `docs/`：依赖、模型、演示、构建/运行与 API 文档。
- `LICENSES/`、`THIRD_PARTY_NOTICES.md`、`LICENSE`：许可与第三方声明。

## 服务行为与限制

- **LingoFuse API**：`asr.info`、`asr.health`、`asr.list_models`、`asr.list_languages`、`asr.transcribe`、`asr.ping`、`asr.bye` 与 `asr.shutdown`。完整请求与响应字段见 `docs/API.md`。
- **接受的音频**：WAV、MP3、FLAC、OGG 以及 `libsndfile` 支持的其他格式由 `soundfile` 在本地解码；`scipy.signal.resample_poly` 重采样到 16 kHz 单声道。AAC、M4A、WMA 与 WebM 能通过控制服务的扩展名检查，但未安装合适后端时不保证能解码。16 kHz 单声道 WAV 是最稳妥的输入。
- **音频大小**：服务接受最大 256 MB 的文件；WebUI 上传代理最大 128 MB。
- **长音频**：SenseVoice 一次离线解码处理整段片段；服务返回一条转写文本和一个覆盖文件时长的区间。交互式演示建议保持片段较短（几十秒），让浏览器只等待几秒。
- **语言**：识别器以 `language=auto` 初始化。请求可传 `auto`、`zh`、`en`、`ja`、`ko` 或 `yue`（`chinese`、`mandarin`、`cantonese`、`jp`、`kr`、`detect` 等常见别名会被归一化）；其他值返回 `UNSUPPORTED_LANGUAGE`。`requested_language` 回显归一化后的请求，`language` 是 SenseVoice 返回的检测语言。因为识别器以自动检测模式初始化，请求标签只做校验与记录，不会重新初始化解码器。
- **文本风格与 ITN**：worker 以 `use_itn=true` 初始化识别器，因此输出含标点与 ITN 归一化数字。请求中的 `use_itn` 为与其他 zASR 后端兼容而接受，并报告为 `requested_itn`；`itn` 报告识别器的实际设置（`true`）。
- **情感与事件字段**：SenseVoice 返回 `emotion=neutral`、`event=speech` 等标签。它们在响应中暴露为 `emotion`、`event` 与 `tags`。`confidence` 与 `language_probability` 为 `0.0`，因为 sherpa-onnx 不返回校准值；WebUI 对语言置信度显示 `n/a`。
- **网络**：权重装好后转写完全离线。除非用户为了手机演示把 WebUI 开放到局域网，下载器与 WebUI 服务器只用本机回环地址。

## 文档

- `docs/DEPENDENCIES.md`：Python 版本、包列表、CPU 配置以及故障排查。
- `docs/MODELS.md`：模型仓库、文件、大小、下载、校验与许可。
- `docs/DEMOS.md`：演示 1700、1701、1702 的启动与验证。
- `docs/BUILD_AND_RUN.md`：从零构建、启动服务与编译 Pascal 演示。
- `docs/API.md`：LingoFuse API、错误码与 HTTP Bridge / WebUI 路由。
- `PLATFORM_COMPATIBILITY.md`：已验证的平台与编译器范围。
- `demos/pascal/LEDGER.md`：演示编号与归属台账。

## 许可

- 本仓库原创代码与文档：Apache-2.0，见 `LICENSE`。
- 第三方依赖与模型条款：见 `THIRD_PARTY_NOTICES.md` 与 `LICENSES/`。
- 模型权重：sherpa-onnx SenseVoice int8 导出卡声明 Apache-2.0；上游 SenseVoiceSmall 由 FunAudioLLM 发布，再分发前应复核原始模型条款。`sherpa-onnx`：Apache-2.0；NumPy：BSD-3-Clause；SciPy：BSD-3-Clause；python-soundfile：BSD-3-Clause；libsndfile：LGPL-2.1；LingoFuse：MIT；Flask：BSD-3-Clause。

## 演示截图

### 1700 · Pascal CLI 自检（`10/10 PASS`, CPU int8)

![Pascal CLI 10/10 全部通过](demos/screenshots/1700_pascal_cli.jpg)

### 1701 · WebUI 桌面端 （LingoFuse HTTP Bridge 转发至 ipc:asr，CPU int8）

![WebUI 桌面端](demos/screenshots/1701_webui_desktop.jpg)

### 1701 · WebUI 窄屏 / 移动端布局

![WebUI 移动端](demos/screenshots/1701_webui_mobile.jpg)

### 1702 · 音频文件批量转写演示（2/2 个英文与中文文件，CPU int8）

![文件批量演示](demos/screenshots/1702_file_batch.jpg)

<!-- ZMODELS:START -->
## 可用大模型（ModelScope PassByYou888）

本项目的本地大模型由 [PassByYou888](https://www.modelscope.cn/organization/PassByYou888) 托管在 ModelScope，共 15 个适用模型；每个模型在本项目中的作用、原始发源地（上游）、许可与下载命令见 [MODELS.md](MODELS.md)，网站存档见 [zpascal.net/models.html](https://zpascal.net/models.html)。

适用模型：`campplus-3dspeaker-16k`、`frcrn-ans-cirm-16k`、`emotion2vec-plus-large`、`zipformer-audio-tagging`、`dolphin-cn-dialect-base`、`dolphin-small`、`tele-speech-asr1.0-base`、`seaco-paraformer-large`、`belle-whisper-large-v3-turbo-zh-ct2`、`glm-asr-nano-2512`、`dolphin-cn-dialect-small`、`chinese-wav2vec2-base`、`speech-eres2netv2-sv-zh-cn-16k`、`speech-campplus-speaker-diarization-common`、`tele-speech-asr1.0-large-kespeech`
<!-- ZMODELS:END -->
