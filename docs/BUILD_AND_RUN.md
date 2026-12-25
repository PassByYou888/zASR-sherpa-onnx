# Build and Run

> **Z core units are bundled**: the complete Z core Pascal source copy ships in `demos\pascal\zcore`; `-ZCoreDir` / `Z_CORE_DIR` defaults to that folder, so no external Z core path is required.


This guide covers a clean setup on Windows x64, the commands for starting and stopping the service, and the FPC build for the Pascal demo. Linux and macOS commands are included where portable; runtime verification in this release was done on Windows x64 for the service, FPC Pascal demo, WebUI, and batch demo.

## Requirements

- Windows x64 for the verified demos. The Python service, worker, downloader, WebUI proxy, and batch client are portable Python code.
- Python 3.10+ for the control process. Verified with Python 3.14.7.
- Python 3.12 recommended for the worker environment. Verified with Python 3.12.10.
- CPU only was validated in this release; no NVIDIA software is required.
- Free disk space: about 250 MB for model weights plus about 300 MB for the worker virtual environment (sherpa-onnx and ONNX Runtime).
- Free RAM: 2 GB or more recommended; the model is about 228 MB.
- FPC 3.2.2 or newer for the Pascal CLI demo. Delphi-compatible Pascal source is used, but only FPC was executed in this release.
- LingoFuse native runtime DLLs in `deploy\` for the resident service and Pascal demo.

## Clean setup on Windows

### 1. Set the data root

```powershell
cd <repository>
$env:ASR_LAB_ROOT = (Join-Path (Get-Location) 'data')
New-Item -ItemType Directory -Force -Path $env:ASR_LAB_ROOT | Out-Null
```

The data root will contain:

- `envs\sherpa-onnx`: worker virtual environment.
- `models\sherpa-onnx-sense-voice-int8`: model weights.
- `out`: service scratch output.

### 2. Create the worker environment

```powershell
python -m venv "$env:ASR_LAB_ROOT\envs\sherpa-onnx"
& "$env:ASR_LAB_ROOT\envs\sherpa-onnx\Scripts\python.exe" -m pip install --upgrade pip
& "$env:ASR_LAB_ROOT\envs\sherpa-onnx\Scripts\python.exe" -m pip install -r requirements\model.txt
```

Verify the runtime imports:

```powershell
& "$env:ASR_LAB_ROOT\envs\sherpa-onnx\Scripts\python.exe" -c "import sherpa_onnx, numpy, scipy, soundfile; print('sherpa-onnx', sherpa_onnx.__version__)"
```

Expected output is `sherpa-onnx 1.12.40` or newer. No PyTorch or CUDA wheel is required.

### 3. Install control-side helpers

```powershell
python -m pip install -r requirements\service.txt
```

This installs Flask for the HTTP Bridge and `requests`/`modelscope` for the downloader. Only Flask is required to run the WebUI and batch demos.

### 4. Download and verify the model

```powershell
python scripts\download_models.py
python scripts\download_models.py --check
```

Expected: `"ok": true`, 2 required files, total `239549735` bytes. Model details are in `docs/MODELS.md`.

### 5. Fetch the LingoFuse native runtime

```powershell
powershell -ExecutionPolicy Bypass -File scripts\fetch_runtime.ps1 -Source "<lingofuse>\Binary"
```

This copies `LingoFuse64.dll`, `z_ipc_64.dll`, `mimalloc64.dll`, and `mimalloc-redirect.dll` into `deploy\`. The service and Pascal demo need these files. They are ignored by Git.

### 6. Run the one-shot self-test

```powershell
$env:ASR_PROVIDER = 'cpu'
python -X utf8 asr_lf_service.py --selftest --audio samples\zh.mp3 --language zh
```

The output is a JSON object with `"ok": true`, `"data.text"`, `"data.language"`, `"data.device"`, `"data.compute_type"`, `"data.elapsed_s"`, `"data.rtf"`, `"data.emotion"`, and `"data.event"`. `confidence` and `language_probability` are `0.0` because sherpa-onnx does not expose calibrated values. The first call loads the model; allow up to 300 seconds on a cold machine.

Or use the PowerShell helper:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\run_selftest.ps1 -LabRoot $env:ASR_LAB_ROOT -Audio samples\en.mp3 -Language en -Device cpu
```

### 7. Start the resident service

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -LabRoot $env:ASR_LAB_ROOT
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -Stop
```

The service listens on LingoFuse `ipc:asr`, App `ASR`. It loads the model lazily on the first `asr.transcribe` call. Logs go to `logs\`.

## Configuration reference

`config/service.json` controls the service:

- `app`: `ASR`.
- `endpoint`: `ipc:asr`.
- `out_dir`: `${ASR_LAB_ROOT}/out`.
- `default_model`: `sherpa-onnx-sense-voice-int8`.
- `max_audio_bytes`: 268,435,456 (256 MB).
- `worker_start_timeout_s`: 300.
- `worker_call_timeout_s`: 300.
- `models.sherpa-onnx-sense-voice-int8.adapter`: `sherpa_onnx`; selects `src/zasr/workers/sherpa_onnx.py`.
- `models.sherpa-onnx-sense-voice-int8.python`: `${ASR_LAB_ROOT}/envs/sherpa-onnx/Scripts/python.exe`; the service falls back to the Unix path when needed.
- `models.sherpa-onnx-sense-voice-int8.model_dir`: `${ASR_LAB_ROOT}/models/sherpa-onnx-sense-voice-int8`.
- `models.sherpa-onnx-sense-voice-int8.required_files`: the 2 runtime files checked before ready (`model.int8.onnx`, `tokens.txt`).
- `models.sherpa-onnx-sense-voice-int8.provider`: `cpu`.
- `models.sherpa-onnx-sense-voice-int8.num_threads`: 2.
- `models.sherpa-onnx-sense-voice-int8.language`: `auto`.
- `models.sherpa-onnx-sense-voice-int8.use_itn`: `true`.
- `models.sherpa-onnx-sense-voice-int8.languages`: `auto`, `zh`, `en`, `ja`, `ko`, `yue`.

The worker honors environment overrides: `ASR_PROVIDER` (alias `ASR_DEVICE`, `auto` maps to `cpu`), `ASR_NUM_THREADS`, and `ASR_LANGUAGE`. The service passes `ASR_DEVICE` through to the worker process.

## Build the Pascal CLI demo with FPC

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_pascal_demo.ps1 `
  -Fpc "<path-to-fpc.exe>" `
  -ZCoreDir "<dir-containing-Z.Core.pas>" `
  -LingoFusePascalDir "<dir-containing-lingofuse_import.pas>"
```

The script compiles `demos\pascal\_1700_ZASR_sherpa_onnx_CLI\zasr_demo_cli.lpr` in Delphi mode, adds `clients\pascal` (including the local `ASR.ShellRunner.pas`) to the unit path, and writes `demos\pascal\Binary\_1700_ZASR_sherpa_onnx_CLI.exe`. On Windows it copies the four DLLs from `deploy\` beside the executable.

The Pascal units are written in plain Object Pascal compatible with Delphi and FPC. This release executed the FPC 3.2.2 build on Windows x64; a separate Delphi IDE build was not executed.

## Run the Pascal CLI demo

```powershell
$env:ASR_LAB_ROOT = "<path-to-data-root>"
$env:ASR_SERVICE_PYTHON = "python.exe"
$env:ASR_PROVIDER = 'cpu'
.\demos\pascal\Binary\_1700_ZASR_sherpa_onnx_CLI.exe --auto
```

`--auto` finds the service script, starts the service, runs ten checks (service ready, connect, info, models, languages, transcription, unknown model error, missing audio error, model ready, clean stop), and exits 0 on success. Result JSON is written beside the executable as `_1700_ZASR_sherpa_onnx_CLI_result.json`.

Single custom transcription:

```powershell
.\demos\pascal\Binary\_1700_ZASR_sherpa_onnx_CLI.exe --transcribe --audio=samples\en.mp3 --language=en --keep-service
```

See `demos\pascal\_1700_ZASR_sherpa_onnx_CLI\README.md` for all options.

## Run the WebUI and mobile web demo

```powershell
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_sherpa_onnx_WebUI\start_web_demo.ps1 `
  -LabRoot $env:ASR_LAB_ROOT -Python "python.exe" -BridgePort 8082 -WebPort 8092
```

The script starts three processes if needed: the ASR service on `ipc:asr`, the LingoFuse HTTP Bridge on `127.0.0.1:8082`, and the WebUI server on port 8092. Open `http://127.0.0.1:8092/` locally; open `http://<host-ip>:8092/` from a phone on the same LAN. Opening `/?demo=en` or `/?demo=zh` runs a built-in sample automatically.

Stop the demo processes:

```powershell
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_sherpa_onnx_WebUI\start_web_demo.ps1 -Stop
```

## Run the audio-file batch demo

The batch demo needs the HTTP Bridge at `127.0.0.1:8082` (started by the WebUI script) or a custom `--bridge` URL.

```powershell
python -X utf8 demos\file_batch\_1702_ZASR_sherpa_onnx_FileReader\transcribe_files.py `
  --input samples --out-dir out_batch --language auto
```

Outputs `batch_report.json`, `batch_report.md`, and per-file text reports under `--out-dir`.

## Linux and macOS

The Python components are portable; Unix shell helpers are provided alongside the PowerShell scripts. They were not executed in this release. See `PLATFORM_COMPATIBILITY.md`.

## Logs and diagnostics

- `logs\` in the repository root holds service, worker, bridge, and WebUI logs.
- Use `asr_lf_service.py --info` or `--models` to inspect configuration and model status.
- If the worker fails to load, run the one-shot self-test directly to see the Python traceback.
- Common fixes: verify `sherpa-onnx` imports in the worker environment, verify both model files exist and pass `download_models.py --check`, and verify the four LingoFuse DLLs are in `deploy\`.