# zASR-sherpa-onnx

> **Z 系开源项目导航**：本项目属于 Z 系开源生态。项目入口 [zpascal.net/capabilities.html?cat=voice](https://zpascal.net/capabilities.html?cat=voice) · 能力与下载总览 [zpascal.net](https://zpascal.net/) · 桌面工作台 [Z-Studio](https://zpascal.net/zstudio.html) · 开源主页 [GitHub @PassByYou888](https://github.com/PassByYou888) · 问题反馈 [Issues](https://github.com/PassByYou888/zASR-sherpa-onnx/issues)


**Standalone single-backend speech-to-text (ASR) project: SenseVoiceSmall int8 through the sherpa-onnx offline ONNX Runtime, wrapped as a LingoFuse service with a Pascal client and CLI demo, a responsive WebUI and mobile web demo, and an audio-file batch transcription demo.**

zASR-sherpa-onnx is the sherpa-onnx entry in the zASR series. Each ASR backend is published as its own independent repository, and each repository loads one model backend offline from local weights. The naming rule is strict: `zTTS-<backend>` is used only for text-to-speech and `zASR-<backend>` is used only for speech-to-text.

This repository contains one backend, `sherpa-onnx-sense-voice-int8`: the SenseVoiceSmall multilingual speech model exported to int8 ONNX and executed locally by `sherpa-onnx` (ONNX Runtime). The model recognizes Mandarin Chinese, Cantonese, English, Japanese and Korean; it also returns language, speech-emotion and audio-event tags. Weights are not committed to Git. They are downloaded separately from the ModelScope mirror `PassByYou888/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17`, with the official Hugging Face export `csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17` as the alternate source. Only two files are required: `model.int8.onnx` and `tokens.txt`.

## Highlights

- **Single-model Python service:** `asr_lf_service.py` exposes LingoFuse App `ASR` on endpoint `ipc:asr` and registers one model, `sherpa-onnx-sense-voice-int8`. The adapter lives in `src/zasr/workers/sherpa_onnx.py`.
- **Five-language recognition plus automatic language detection:** Mandarin (`zh`), Cantonese (`yue`), English (`en`), Japanese (`ja`) and Korean (`ko`) are supported. The recognizer is initialized with `language=auto`; the request language is validated against `auto`, `zh`, `en`, `ja`, `ko` and `yue`, and the detected language returned by SenseVoice is reported in `language`.
- **Small int8 model on CPU:** the required model files total 239,549,735 bytes (about 228 MB). Only the CPU ONNX Runtime path was validated in this release, with `provider=cpu`, `num_threads=2` and compute type `int8`.
- **Useful SenseVoice output fields:** the service returns recognized text with punctuation and inverse text normalization (ITN), plus `emotion` and `event` tags such as `neutral` and `speech`. `sherpa-onnx` does not expose calibrated confidence, so `confidence` and `language_probability` are `0.0` and the WebUI shows `n/a` for language confidence.
- **Standalone model downloader:** `scripts/download_models.py` verifies the two required runtime files and downloads them from ModelScope first, with Hugging Face as an alternate source. ModelScope uses the official SDK when available and a standard-library HTTPS fallback otherwise.
- **Pascal client and CLI demo (1700):** `clients/pascal/` contains the shared ASR client units; `demos/pascal/_1700_ZASR_sherpa_onnx_CLI/zasr_demo_cli.lpr` is a one-backend 10-check self-test that builds with FPC 3.2.2 and is written to stay Delphi-compatible.
- **Responsive WebUI and mobile web demo (1701):** upload an audio clip or use a built-in sample from a desktop or mobile browser. Requests go through the LingoFuse HTTP Bridge (`POST /ASR/asr.transcribe`), then to the resident `ipc:asr` service.
- **Audio-file batch demo (1702):** transcribe one file or a folder of audio files and write `batch_report.json` and `batch_report.md`.
- **Beginner-friendly defaults:** the service finds a working control Python automatically when `ASR_SERVICE_PYTHON` is not set, checks every required model file before reporting ready, and exposes clear error codes for unsupported languages, missing audio, and unknown models.

## Verified results in this release

- **Model verification:** `scripts/download_models.py --check` reports `ok: true`, both required files present, total 239,549,735 bytes (`model.int8.onnx` 239,233,841 bytes and `tokens.txt` 315,894 bytes). Evidence: `source-data/demo/model_check_20261223.json`.
- **One-shot service self-test on CPU with the Chinese sample:** `ok: true`; the 5.622-second Chinese sample produced the expected Chinese sentence in 2.251 seconds (RTF 0.4004, device `cpu`, compute type `int8`). Evidence: `source-data/demo/selftest_cpu_zh_20261223.json`.
- **Pascal CLI on Windows x64 CPU:** `RESULT: 10/10 PASS`, exit code 0. The 7.18-second English sample was transcribed in 2.47 seconds (RTF 0.344, device `cpu`), including detected language `en`, emotion `neutral` and event `speech`. Evidence: `source-data/demo/_1700_ZASR_sherpa_onnx_CLI_result_cpu.json` and `_1700_ZASR_sherpa_onnx_CLI_run_cpu.log`.
- **WebUI through the HTTP Bridge on CPU:** the built-in English sample transcribed in 2.73 seconds (RTF 0.380) in the desktop screenshot run; the Chinese sample transcribed in 0.48 seconds (RTF 0.085) in the mobile screenshot run. Both returned punctuation-enhanced text and ITN-normalized numbers. Screenshots are at the end of this README.
- **File-batch demo on CPU:** 2 of 2 MP3 files succeeded (English and Chinese); 12.80 seconds of audio took 1.17 seconds of inference (RTF 0.093 for English, 0.089 for Chinese, wall 1.46 seconds). Evidence: `source-data/demo/batch_cpu_20261223.json`, `.md`, and `.log`.

## CPU and GPU

- **CPU:** works with the packages in `requirements/model.txt` and no PyTorch installation. The validated path uses `sherpa-onnx` 1.12.40, Python 3.12.10, ONNX Runtime CPU execution, `num_threads=2` and `int8` weights. Warm calls reached RTF 0.085 to 0.40 on the validation machine. The first call in a new process also pays the model load time (a few seconds for the 228 MB int8 model).
- **GPU:** this release validated CPU only. The worker accepts `ASR_PROVIDER` and the config field `provider`; a CUDA-enabled sherpa-onnx build may be available on other machines, but it was not installed or measured here, so the GPU path is unsupported in this release. Leave `provider` at `cpu`.
- **How to choose:** keep `provider` at `cpu`. It is portable, fast enough for real-time dictation on modern CPUs, and the verified path for this repository.
- **SenseVoice output traits:** text is returned with punctuation and ITN enabled at recognizer initialization (`use_itn=true`), so Chinese output includes punctuation such as `。` and ITN-normalized numbers such as `9点` and `50`. The model reports `lang`, `emotion` and `event`; no calibrated confidence score is exposed by sherpa-onnx. The response keeps the common zASR schema with one span covering the whole audio duration.

## Python dependencies

The project separates the light control process from the worker environment. The control process and the worker use different Python installations by design.

1. **Control service and tools:** `asr_lf_service.py` and `src/zasr/` use only the Python standard library plus the vendored `vendor/lingofuse` Python binding. Python 3.10 or newer is recommended; this release used Python 3.14.7 for the control process. The WebUI proxy and the file-batch client also use only the standard library.
2. **Worker environment:** `src/zasr/workers/sherpa_onnx.py` runs in a separate virtual environment at `<data-root>/envs/sherpa-onnx`. Install `requirements/model.txt`: `sherpa-onnx`, `numpy`, `scipy`, and `soundfile`. This release used Python 3.12.10, sherpa-onnx 1.12.40, numpy 2.5.5, scipy 1.18.1, and soundfile 0.14.0. No PyTorch, CUDA toolkit, or C++ compiler is needed for the verified CPU path.
3. **HTTP Bridge and optional downloader helpers:** `vendor/lingofuse/bridge.py` needs Flask. Install `requirements/service.txt` into the control Python when you want the WebUI or batch demo: it contains `flask>=3.0`, `requests>=2.31`, and `modelscope>=1.20.0`. `requests` and `modelscope` are optional for the downloader because it can fall back to standard-library HTTPS.

### Install the worker on Windows

```powershell
$env:ASR_LAB_ROOT = "<path-to-data-root>"
python -m venv "$env:ASR_LAB_ROOT\envs\sherpa-onnx"
& "$env:ASR_LAB_ROOT\envs\sherpa-onnx\Scripts\python.exe" -m pip install --upgrade pip
& "$env:ASR_LAB_ROOT\envs\sherpa-onnx\Scripts\python.exe" -m pip install -r requirements\model.txt
```

### Install the worker on Linux or macOS

```bash
export ASR_LAB_ROOT="<path-to-data-root>"
python3 -m venv "$ASR_LAB_ROOT/envs/sherpa-onnx"
"$ASR_LAB_ROOT/envs/sherpa-onnx/bin/python" -m pip install --upgrade pip
"$ASR_LAB_ROOT/envs/sherpa-onnx/bin/python" -m pip install -r requirements/model.txt
```

The service resolves the worker interpreter from `config/service.json` (`${ASR_LAB_ROOT}/envs/sherpa-onnx/Scripts/python.exe`) and falls back to the Linux path `${ASR_LAB_ROOT}/envs/sherpa-onnx/bin/python` when the Windows path does not exist. Full dependency notes and troubleshooting are in `docs/DEPENDENCIES.md`.

## Model download and verification

- **Default ModelScope repository:** https://www.modelscope.cn/models/PassByYou888/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17
- **Alternate Hugging Face repository:** https://huggingface.co/csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17
- **Upstream model project:** SenseVoiceSmall by FunAudioLLM, https://github.com/FunAudioLLM/SenseVoice, exported for sherpa-onnx by the k2-fsa project, https://github.com/k2-fsa/sherpa-onnx. The model export card declares Apache-2.0.
- **Runtime:** `sherpa-onnx` from PyPI (Apache-2.0), executing ONNX Runtime on CPU. No inference source is vendored in this repository.
- **Required runtime files:** `model.int8.onnx` and `tokens.txt`. Total required size: 239,549,735 bytes.
- **Optional files in the model repository:** `LICENSE` and `README.md`. They are not needed to run inference.
- **Download location:** `<data-root>/models/sherpa-onnx-sense-voice-int8/`. Weights are never committed to Git.

```powershell
$env:ASR_LAB_ROOT = "<path-to-data-root>"
python scripts\download_models.py                 # ModelScope first
python scripts\download_models.py --check         # verify local files only
python scripts\download_models.py --source huggingface
python scripts\download_models.py --target "<model-dir>" --check
```

Expected verification output: `ok: true`, both required files marked `ok: true`, `total_bytes` equal to 239549735. The downloader skips complete files, resumes through a `.part` file, and verifies presence plus minimum sizes. See `docs/MODELS.md`.

## Quick start (Windows x64)

### 1. Prepare the data root and model

```powershell
cd <repository>
$env:ASR_LAB_ROOT = (Join-Path (Get-Location) 'data')
python scripts\download_models.py --check
```

If the check fails, run `python scripts\download_models.py` without `--check`. The data root holds three subfolders: `envs\sherpa-onnx` (worker interpreter), `models\sherpa-onnx-sense-voice-int8` (weights), and `out` (service scratch output).

### 2. Install the worker and bridge dependencies

```powershell
python -m venv "$env:ASR_LAB_ROOT\envs\sherpa-onnx"
& "$env:ASR_LAB_ROOT\envs\sherpa-onnx\Scripts\python.exe" -m pip install -r requirements\model.txt
python -m pip install -r requirements\service.txt
```

### 3. Run the one-shot self-test

```powershell
$env:ASR_PROVIDER = 'cpu'
python -X utf8 asr_lf_service.py --selftest --audio samples\zh.mp3 --language zh
```

Or use the helper:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\run_selftest.ps1 -LabRoot $env:ASR_LAB_ROOT -Audio samples\en.mp3 -Language en
```

A successful run prints JSON with `"ok": true` and the transcript. The first call loads the model (a few seconds for the 228 MB int8 model), so allow up to 300 seconds on slow machines.

### 4. Start the resident service

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -LabRoot $env:ASR_LAB_ROOT
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -Stop
```

If the LingoFuse native DLLs are not in `deploy\`, run `scripts\fetch_runtime.ps1 -Source "<lingofuse>\Binary"` first. Native DLLs and executables are not stored in Git.

### 5. Build and run the Pascal CLI demo

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_pascal_demo.ps1 `
  -Fpc "<path-to-fpc.exe>" `
  -ZCoreDir "<path-to-Z.Core.pas-folder>" `
  -LingoFusePascalDir "<path-to-lingofuse-import-folder>"
.\demos\pascal\Binary\_1700_ZASR_sherpa_onnx_CLI.exe --auto
```

The build copies the four LingoFuse runtime DLLs from `deploy\` beside the executable. `--auto` starts the service, runs ten checks, and stops the service. Add `--keep-service` to leave a resident service running. Use `--transcribe --audio=<path> --language=<code>` for a single custom transcription. Run `--help` or see `docs/DEMOS.md` for all options.

### 6. Run the WebUI and mobile web demo

```powershell
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_sherpa_onnx_WebUI\start_web_demo.ps1
# local: http://127.0.0.1:8092/     phone on the same LAN: http://<host-ip>:8092/
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_sherpa_onnx_WebUI\start_web_demo.ps1 -Stop
```

The script starts three components: `asr_lf_service.py` on `ipc:asr`, the LingoFuse HTTP Bridge on `127.0.0.1:8082`, and the WebUI proxy on port 8092. Opening `/?demo=en` runs the built-in English sample automatically; `/?demo=zh` runs the Chinese sample.

### 7. Run the audio-file batch demo

```powershell
python -X utf8 demos\file_batch\_1702_ZASR_sherpa_onnx_FileReader\transcribe_files.py --input samples --out-dir out_batch --language auto
```

The batch demo needs the HTTP Bridge at `127.0.0.1:8082` (started by the WebUI script) or a custom `--bridge` URL. It accepts one audio file or a folder and writes a JSON report and a Markdown report.

## Quick start (Linux / macOS)

The Python service, worker, downloader, WebUI proxy, and batch client are portable. Shell helpers are included:

```bash
export ASR_LAB_ROOT="$HOME/asr-lab"
python3 scripts/download_models.py
# Create the worker environment at $ASR_LAB_ROOT/envs/sherpa-onnx first.
# Copy liblingofuse.so and its dependent libraries into deploy/ first.
bash scripts/run_selftest.sh --audio samples/en.mp3 --language auto
bash scripts/start_service.sh
bash demos/web/_1701_ZASR_sherpa_onnx_WebUI/start_web_demo.sh
bash demos/web/_1701_ZASR_sherpa_onnx_WebUI/start_web_demo.sh --stop
```

Linux and macOS runtime behavior was not verified in this release. See `PLATFORM_COMPATIBILITY.md` for the exact tested scope.

## Architecture

```mermaid
flowchart LR
  P["Pascal CLI 1700"] -->|"LingoFuse ipc:asr (App ASR)"| S["asr_lf_service.py (Python control process)"]
  W["WebUI 1701 (desktop / mobile browser)"] --> H["serve_web_demo.py :8092"]
  F["File Batch 1702 (transcribe_files.py)"] -->|"POST /ASR/asr.transcribe"| B["LingoFuse HTTP Bridge :8082"]
  H -->|"POST /ASR/asr.transcribe"| B
  B --> S
  S --> C["worker sherpa_onnx.py (envs/sherpa-onnx + sherpa-onnx ONNX Runtime, CPU int8)"]
  C --> D["models/sherpa-onnx-sense-voice-int8 (model.int8.onnx + tokens.txt, 228 MB)"]
  C --> O["UTF-8 JSON transcript, detected language, emotion/event tags, single-span timing, RTF"]
```

## Repository layout

- `asr_lf_service.py`: service entry point (`--info`, `--models`, `--selftest --audio`, resident service).
- `src/zasr/`: service config, protocol, worker manager, LingoFuse transport, and the single worker `workers/sherpa_onnx.py`.
- `config/service.json`: service config for `sherpa-onnx-sense-voice-int8`; `provider` is `cpu`, `num_threads` is 2, `language` is `auto`, `use_itn` is `true`, and the language list contains `auto`, `zh`, `en`, `ja`, `ko`, and `yue`.
- `scripts/download_models.py`: model downloader and verifier.
- `requirements/model.txt`: worker dependencies. `requirements/service.txt`: HTTP Bridge and optional downloader helpers.
- `vendor/lingofuse/`: vendored LingoFuse Python binding and HTTP Bridge (MIT).
- `clients/pascal/`: Pascal client units (`ASR.Types.pas`, `ASR.Json.pas`, `ASR.Protocol.pas`, `ASR.Client.pas`, `ASR.Service.Manager.pas`, `ASR.ShellRunner.pas`, plus LingoFuse bindings). `ASR.ShellRunner.pas` is a local FPC-compatible copy of the LingoFuse shell runner with a UTF-8 to UTF-16 command-line fix.
- `demos/pascal/_1700_ZASR_sherpa_onnx_CLI/`: Pascal CLI demo source; build output goes to `demos/pascal/Binary/` and is ignored by Git.
- `demos/web/_1701_ZASR_sherpa_onnx_WebUI/`: responsive WebUI and mobile web demo (`index.html`, `serve_web_demo.py`, Windows and Unix launch scripts).
- `demos/file_batch/_1702_ZASR_sherpa_onnx_FileReader/`: audio-file batch transcription demo (`transcribe_files.py`).
- `demos/screenshots/`: real-run JPG screenshots embedded at the end of this README.
- `samples/`: built-in English (`en.mp3`) and Chinese (`zh.mp3`) audio samples.
- `source-data/demo/`: sanitized real-run evidence for CPU checks, batch reports, and model verification.
- `scripts/`: model download, runtime fetch, service start, self-test, Pascal build, and Unix shell helpers.
- `docs/`: dependency, model, demo, build/run, and API documentation.
- `LICENSES/`, `THIRD_PARTY_NOTICES.md`, `LICENSE`: licenses and third-party notices.

## Service behavior and limits

- **LingoFuse API:** `asr.info`, `asr.health`, `asr.list_models`, `asr.list_languages`, `asr.transcribe`, `asr.ping`, `asr.bye`, and `asr.shutdown`. Full request and response fields are in `docs/API.md`.
- **Accepted audio:** WAV, MP3, FLAC, OGG, and other formats supported by `libsndfile` are decoded locally by `soundfile`; `scipy.signal.resample_poly` resamples to 16 kHz mono. AAC, M4A, WMA, and WebM are accepted by the control service's extension check but are not guaranteed to decode unless a suitable backend is installed. WAV at 16 kHz mono is the safest input.
- **Audio size:** the service accepts files up to 256 MB; the WebUI upload proxy accepts up to 128 MB.
- **Long audio:** SenseVoice processes the whole clip in one offline decode; the service returns one transcript and a single segment span covering the file duration. For interactive demos, keep clips short (tens of seconds) so the browser waits only a few seconds.
- **Language:** the recognizer is initialized with `language=auto`. A request may pass `language` as `auto`, `zh`, `en`, `ja`, `ko`, or `yue` (common aliases such as `chinese`, `mandarin`, `cantonese`, `jp`, `kr`, and `detect` are normalized); other values return `UNSUPPORTED_LANGUAGE`. `requested_language` echoes the normalized request, while `language` is the detected language returned by SenseVoice. Because the recognizer is initialized in auto-detect mode, the request label is validated and recorded but does not re-initialize the decoder.
- **Text style and ITN:** the worker initializes the recognizer with `use_itn=true`, so output includes punctuation and ITN-normalized numbers. `use_itn` in a request is accepted for compatibility with other zASR backends and reported as `requested_itn`; `itn` reports the recognizer's actual setting (`true`).
- **Emotion and event fields:** SenseVoice returns tags such as `emotion=neutral` and `event=speech`. They are exposed in the response as `emotion`, `event`, and `tags`. `confidence` and `language_probability` are `0.0` because sherpa-onnx does not return calibrated values; the WebUI shows `n/a` for language confidence.
- **Network:** transcription is fully offline after weights are installed. The downloader and WebUI server use localhost only unless the user opens the WebUI to the LAN for a phone demo.

## Documentation

- `docs/DEPENDENCIES.md`: Python versions, package lists, CPU setup, and troubleshooting.
- `docs/MODELS.md`: model repository, files, sizes, download, verification, and license.
- `docs/DEMOS.md`: startup and verification for demos 1700, 1701, and 1702.
- `docs/BUILD_AND_RUN.md`: building from scratch, starting the service, and compiling the Pascal demo.
- `docs/API.md`: LingoFuse API, error codes, and HTTP Bridge/WebUI routes.
- `PLATFORM_COMPATIBILITY.md`: verified platform and compiler scope.
- `demos/pascal/LEDGER.md`: demo numbering and ownership ledger.

## License

- Original code and documentation in this repository: Apache-2.0, see `LICENSE`.
- Third-party dependencies and model terms: see `THIRD_PARTY_NOTICES.md` and `LICENSES/`.
- Model weights: the sherpa-onnx SenseVoice int8 export card declares Apache-2.0; upstream SenseVoiceSmall is published by FunAudioLLM, and the original model terms should be reviewed before redistribution. `sherpa-onnx`: Apache-2.0; NumPy: BSD-3-Clause; SciPy: BSD-3-Clause; python-soundfile: BSD-3-Clause; libsndfile: LGPL-2.1; LingoFuse: MIT; Flask: BSD-3-Clause.

## Demo screenshots

### 1700 · Pascal CLI (`10/10 PASS`, CPU int8)

![Pascal CLI 10/10 PASS](demos/screenshots/1700_pascal_cli.jpg)

### 1701 · WebUI desktop (LingoFuse HTTP Bridge -> ipc:asr, CPU int8)

![WebUI desktop](demos/screenshots/1701_webui_desktop.jpg)

### 1701 · WebUI narrow / mobile layout

![WebUI mobile](demos/screenshots/1701_webui_mobile.jpg)

### 1702 · Audio-file batch transcription demo (2/2 English and Chinese files, CPU int8)

![File batch demo](demos/screenshots/1702_file_batch.jpg)

## 授权与法律风险自评清单

> 本清单为工程自评，不构成法律意见，也不构成权利无瑕疵担保；使用或分发前请阅读根 `LICENSE`、`THIRD_PARTY_NOTICES.md` 与 `LICENSES/`。

- **根许可**：Apache-2.0（见根目录 `LICENSE`）；第三方组件保留其原许可。
- **源码再分发**：保留根 `LICENSE`、版权声明、源文件头归属与第三方许可提示；修改第三方文件须保留原声明并注明修改。
- **二进制与模型分发**：随包附带本仓库的许可与第三方声明；若 Release 附件包含第三方库/模型，按上游要求附带其许可全文与归属。
- **商业/闭源分发**：核对根许可与全部第三方许可的署名、源代码提供、专利及再分发义务。
- **专利与标准**：如涉及编解码、算法、模型或行业标准，仓库许可不授予专利许可，商业分发前自行做 FTO/专利评估。
- **无担保**：软件按“现状”提供，不附带适销性、特定用途适用性或不侵权担保，使用风险自担。
- **结论**：如不能接受上述任一残余风险，请先替换相关组件、取得授权或停止使用/分发。

<!-- ZMODELS:START -->
## 可用大模型（ModelScope PassByYou888）

本项目的本地大模型由 [PassByYou888](https://www.modelscope.cn/organization/PassByYou888) 托管在 ModelScope，共 9 个适用模型；每个模型在本项目中的作用、原始发源地（上游）、许可与下载命令见 [MODELS.md](MODELS.md)，网站存档见 [zpascal.net/models.html](https://zpascal.net/models.html)。

适用模型：`campplus-3dspeaker-16k`、`frcrn-ans-cirm-16k`、`emotion2vec-plus-large`、`zipformer-audio-tagging`、`dolphin-cn-dialect-base`、`dolphin-small`、`tele-speech-asr1.0-base`、`seaco-paraformer-large`、`belle-whisper-large-v3-turbo-zh-ct2`
<!-- ZMODELS:END -->
