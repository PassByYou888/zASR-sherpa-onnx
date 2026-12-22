# 1702 — zASR-sherpa-onnx File Batch Transcription Demo

`transcribe_files.py` transcribes a single audio file or a whole folder through the LingoFuse HTTP Bridge and writes structured JSON and readable Markdown reports alongside a console summary.

## Prerequisites

- The zASR-sherpa-onnx service must be running on `ipc:asr` (App `ASR`) and the LingoFuse HTTP Bridge on `http://127.0.0.1:8082` (or another `--bridge` URL).
- Python 3 standard library only.
- The worker environment and model must already be installed under `ASR_LAB_ROOT`; see `docs/BUILD_AND_RUN.md`.

Start the service and Bridge with the WebUI launcher:

```powershell
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_sherpa_onnx_WebUI\start_web_demo.ps1 `
  -LabRoot $env:ASR_LAB_ROOT -Python "python.exe" -BridgePort 8082 -WebPort 8092
```

Or start them manually:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -LabRoot $env:ASR_LAB_ROOT
python -X utf8 vendor\lingofuse\bridge.py --endpoint ipc:asr --app ASR --port 8082 --timeout 600000 --no-precheck
```

## Run

Single file:

```powershell
python -X utf8 demos\file_batch\_1702_ZASR_sherpa_onnx_FileReader\transcribe_files.py `
  --input samples\en.mp3 --language en --out-dir out_batch_one
```

Folder:

```powershell
python -X utf8 demos\file_batch\_1702_ZASR_sherpa_onnx_FileReader\transcribe_files.py `
  --input samples --recursive --language auto --out-dir out_batch
```

## Options

- `--input`: required. Audio file or folder.
- `--recursive`: walk sub-folders when input is a folder.
- `--extensions`: comma-separated extensions without dots, for example `mp3,wav,flac`. Default uses the standard audio extension list.
- `--language`: `auto`, `zh`, `en`, `ja`, `ko`, or `yue` (default `auto`). Validated by the service; the recognizer runs in auto-detect mode.
- `--no-itn`: send `use_itn=false` for API compatibility; the recognizer is initialized with ITN enabled, so text is unchanged.
- `--model`: model id or alias (default `sherpa-onnx-sense-voice-int8`).
- `--bridge`: bridge base URL (default `http://127.0.0.1:8082`).
- `--out-dir`: report directory. Default is `<repo>/out/batch_<timestamp>`.
- `--timeout`: per-file HTTP timeout in seconds.

## Outputs

- `batch_report.json`: `demo`, `generated_at`, `input`, `model`, `language`, `use_itn`, `bridge`, `total`, `ok_count`, `fail_count`, `total_audio_s`, `total_elapsed_s`, `wall_s`, and an `items` array. Each successful item contains `index`, `file`, `path`, `ok`, `text`, `raw_text`, `language`, `language_probability`, `compute_type`, `device`, `model`, `duration_s`, `elapsed_s`, `rtf`, `wall_ms`, and `audio_bytes`; failed items contain `error_code` and `error_message`.
- `batch_report.md`: Markdown report with one heading and block per file plus the summary lines.
- Console: one `OK` or `FAIL` line per file, then `Summary: X/Y succeeded | audio ... | inference ... | wall ...`.

The batch script prints the absolute path in progress lines and report `path` fields. Sanitize paths before sharing reports outside the local machine. The committed evidence under `source-data/demo/` has been sanitized.

## Verified result

Recorded on CPU with compute type `int8` through the LingoFuse HTTP Bridge on port 8082:

- Input: `samples\en.mp3` and `samples\zh.mp3`.
- Result: `Summary: 2/2 succeeded | audio 12.80s | inference 1.17s | wall 1.46s`.
- English `en.mp3`: 7.18 seconds of audio, 0.669 seconds inference, RTF 0.0932, model `sherpa-onnx-sense-voice-int8`, device `cpu`, compute type `int8`, transcript `The tribal chieftain called for the boy and presented him with 50 pieces of code.`
- Chinese `zh.mp3`: 5.622 seconds of audio, 0.501 seconds inference, RTF 0.0891, model `sherpa-onnx-sense-voice-int8`, device `cpu`, compute type `int8`, transcript `开放时间早上9点至下午5点。`
- Evidence: `source-data/demo/batch_cpu_20261223.json`, `batch_cpu_20261223.md`, `batch_cpu_20261223.log`; screenshot `demos/screenshots/1702_file_batch.jpg` (1380x407).

## Notes and troubleshooting

- Files are processed sequentially. The batch script does not parallelize requests.
- SenseVoice returns punctuation and ITN-normalized numbers because the recognizer is initialized with `use_itn=true`.
- `language` in the result is the language detected by SenseVoice; `requested_language` is validated by the service.
- If `--extensions` is omitted, the allowed list is `.wav`, `.mp3`, `.flac`, `.m4a`, `.ogg`, `.opus`, `.aac`, `.wma`, `.webm`.
- If bridge connection is refused, ensure `bridge.py` is listening on the chosen port and the service is healthy. See `docs/DEMOS.md` for full startup.
- On Windows PowerShell, prefix with `-X utf8` to print Chinese transcripts correctly in the console.
- Exit code is 0 when all files succeed, 1 on partial failure, and 2 on input/usage errors.