# Demos

zASR-sherpa-onnx ships three demos around one service process:

- `1700` Pascal CLI self-test and single-file transcription (`demos/pascal/_1700_ZASR_sherpa_onnx_CLI/`).
- `1701` Responsive WebUI and mobile web demo (`demos/web/_1701_ZASR_sherpa_onnx_WebUI/`).
- `1702` Audio-file batch transcription (`demos/file_batch/_1702_ZASR_sherpa_onnx_FileReader/`).

## Shared prerequisites

1. Complete the setup in `docs/BUILD_AND_RUN.md`: data root, worker environment, model files, and the four LingoFuse native DLLs in `deploy\`.
2. Set `ASR_LAB_ROOT` to the data root.
3. Optionally set `ASR_PROVIDER=cpu` (the default) and `ASR_NUM_THREADS=2`.

```powershell
$env:ASR_LAB_ROOT = "<path-to-data-root>"
$env:ASR_PROVIDER = 'cpu'     # verified path; auto also maps to cpu
$env:ASR_NUM_THREADS = '2'
```

## 1700 — Pascal CLI demo

Source: `demos/pascal/_1700_ZASR_sherpa_onnx_CLI/zasr_demo_cli.lpr`. Build output: `demos/pascal/Binary/_1700_ZASR_sherpa_onnx_CLI.exe` (ignored by Git).

Build with FPC 3.2.2:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_pascal_demo.ps1 `
  -Fpc "<path-to-fpc.exe>" `
  -ZCoreDir "<path-to-Z.Core.pas-folder>" `
  -LingoFusePascalDir "<path-to-lingofuse-import-folder>"
```

Run the automatic self-test:

```powershell
.\demos\pascal\Binary\_1700_ZASR_sherpa_onnx_CLI.exe --auto
```

`--auto` starts the service, runs ten checks, writes `demos\pascal\Binary\_1700_ZASR_sherpa_onnx_CLI_result.json` and `_1700_ZASR_sherpa_onnx_CLI_run.log`, and stops the service. Exit code is 0 when all checks pass. The checks are:

1. `service_ready`: service reports ready and identity `zASR-sherpa-onnx 1.0.0`.
2. `client_connect`: connects to `ipc:asr`.
3. `info`: reads service info and default model id.
4. `list_models`: one model, `sherpa-onnx-sense-voice-int8`.
5. `list_languages`: six entries with default `auto`.
6. `transcribe_sherpa_onnx`: transcribes `samples\en.mp3` and checks text, language, device, and RTF.
7. `error_unknown_model`: unknown model returns `UNKNOWN_MODEL`.
8. `error_missing_audio`: missing file returns `AUDIO_NOT_FOUND`.
9. `model_ready`: model transitions to ready.
10. `service_stopped`: service stops cleanly.

Options:

- `--transcribe`: single-file mode instead of the automatic self-test.
- `--audio=<path>`: audio file to transcribe in single-file mode.
- `--language=<code>`: `auto`, `zh`, `en`, `ja`, `ko`, or `yue`; default `auto`. The recognizer runs in auto-detect mode; the value is validated and recorded as `requested_language`.
- `--model=<id>`: model id or alias; default `sherpa-onnx-sense-voice-int8`.
- `--no-itn`: sends `use_itn=false` for API compatibility; the recognizer is initialized with ITN enabled, so text output is unchanged.
- `--keep-service`: leave the service running after the command.
- `--endpoint=<name>`: LingoFuse endpoint; default `ipc:asr`.

Single-file example:

```powershell
.\demos\pascal\Binary\_1700_ZASR_sherpa_onnx_CLI.exe --transcribe --audio=samples\zh.mp3 --language=zh
```

Verified result in this release on Windows x64 with FPC 3.2.2:

- **CPU, `int8`, `num_threads=2`:** `RESULT: 10/10 PASS`, exit code 0. The 7.18-second English sample was transcribed in 2.47 seconds (RTF 0.344, device `cpu`, language `en`, emotion `neutral`, event `speech`) as `The tribal chieftain called for the boy and presented him with 50 pieces of code.` on Windows x64 via FPC 3.2.2. Evidence: `source-data/demo/_1700_ZASR_sherpa_onnx_CLI_result_cpu.json` and `_1700_ZASR_sherpa_onnx_CLI_run_cpu.log`. Screenshot: `demos/screenshots/1700_pascal_cli.jpg`.

## 1701 — WebUI and mobile web demo

Source and launcher: `demos/web/_1701_ZASR_sherpa_onnx_WebUI/`.

Start the demo stack (ASR service, LingoFuse HTTP Bridge on 8082, WebUI proxy on 8092):

```powershell
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_sherpa_onnx_WebUI\start_web_demo.ps1 `
  -LabRoot $env:ASR_LAB_ROOT -BridgePort 8082 -WebPort 8092
```

Open `http://127.0.0.1:8092/` on the desktop or `http://<host-ip>:8092/` on a phone connected to the same LAN. Stop with:

```powershell
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_sherpa_onnx_WebUI\start_web_demo.ps1 -Stop
```

Features:

- Drag-and-drop or file picker for WAV, MP3, FLAC, M4A, OGG and other `libsndfile` formats; upload limit 128 MB.
- Built-in English (`En`) and Chinese (`Zh`) samples.
- Language selector: `Auto (SenseVoice)`, `Chinese (Mandarin)`, `English`, `Japanese`, `Korean`, `Cantonese`.
- Transcript card with copy and download actions, detected language, device, compute type, audio length, processing time, RTF, and engine tags.
- `?demo=en` and `?demo=zh` query hooks run the built-in sample automatically for screenshots.
- Language confidence displays `n/a` because sherpa-onnx does not return a calibrated language-ID probability.

Automation example through the WebUI proxy:

```powershell
$body = '{"name":"en.mp3","language":"en","use_itn":true,"model":"sherpa-onnx-sense-voice-int8"}'
Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8092/api/sample' `
  -ContentType 'application/json' -Body $body
```

Verified WebUI results in this release on CPU with compute type `int8`, through the LingoFuse HTTP Bridge:

- **Desktop screenshot run, English sample:** transcript `The tribal chieftain called for the boy and presented him with 50 pieces of code.`, 7.18 seconds of audio, 2.73 seconds processing time, RTF 0.380, device CPU, compute type INT8, language `En`. Screenshot `demos/screenshots/1701_webui_desktop.jpg` (1280x900).
- **Mobile screenshot run, Chinese sample:** transcript `开放时间早上9点至下午5点。`, 5.62 seconds of audio, 0.48 seconds processing time, RTF 0.085, device CPU, compute type INT8, language `Zh`. Screenshot `demos/screenshots/1701_webui_mobile.jpg` (520x1491).

## 1702 — Audio-file batch demo

Source: `demos/file_batch/_1702_ZASR_sherpa_onnx_FileReader/transcribe_files.py`.

```powershell
python -X utf8 demos\file_batch\_1702_ZASR_sherpa_onnx_FileReader\transcribe_files.py `
  --input samples --recursive --language auto --out-dir out_batch
```

The batch demo needs the HTTP Bridge at `127.0.0.1:8082` (start the WebUI stack first) or a custom `--bridge` URL.

Options:

- `--input <file-or-folder>`: required. A single audio file or a directory.
- `--recursive`: scan sub-folders too.
- `--extensions`: comma-separated audio extensions; defaults to the standard supported list.
- `--language`: `auto`, `zh`, `en`, `ja`, `ko`, or `yue`; default `auto`. Validated by the service; the recognizer runs in auto-detect mode.
- `--no-itn`: send `use_itn=false` for compatibility; the recognizer keeps ITN enabled.
- `--model`: model id or alias; default `sherpa-onnx-sense-voice-int8`.
- `--bridge`: bridge base URL; default `http://127.0.0.1:8082`.
- `--out-dir`: report directory; default `<repo>/out/batch_<timestamp>`.
- `--timeout`: per-file bridge timeout in seconds.

Outputs:

- `batch_report.json`: demo name, timestamp, input, model, language, use_itn, bridge, totals, audio and inference time, wall time, and an `items` array. Each item contains index, file, path, ok, text, raw_text, language, language_probability, compute_type, device, model, duration_s, elapsed_s, rtf, wall_ms, audio_bytes, or error fields.
- `batch_report.md`: human-readable summary.
- Per-file text output in the report directory.

Verified batch result in this release on CPU with compute type `int8`, through the LingoFuse HTTP Bridge on port 8082:

- **2/2 succeeded.** English `en.mp3`: 7.18 seconds of audio, 0.67 seconds inference, RTF 0.093, language `en`, transcript `The tribal chieftain called for the boy and presented him with 50 pieces of code.`
- Chinese `zh.mp3`: 5.62 seconds of audio, 0.50 seconds inference, RTF 0.089, language `zh`, transcript `开放时间早上9点至下午5点。`
- Summary: 12.80 seconds of audio, 1.17 seconds inference, wall 1.46 seconds. Evidence: `source-data/demo/batch_cpu_20261223.json`, `.md`, and `.log`. Screenshot: `demos/screenshots/1702_file_batch.jpg`.

## Screenshots

- `demos/screenshots/1700_pascal_cli.jpg`: Pascal CLI 10/10 PASS (CPU `int8`).
- `demos/screenshots/1701_webui_desktop.jpg`: WebUI desktop transcription (CPU `int8`).
- `demos/screenshots/1701_webui_mobile.jpg`: WebUI mobile layout transcription (CPU `int8`).
- `demos/screenshots/1702_file_batch.jpg`: 2/2 English and Chinese batch transcription (CPU `int8`).

All screenshots are real runs from this repository and are listed with dimensions and SHA-256 hashes in `source-data/demo/screenshots_manifest.json`.