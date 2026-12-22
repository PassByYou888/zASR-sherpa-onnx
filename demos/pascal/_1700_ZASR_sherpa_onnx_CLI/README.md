# 1700 — zASR-sherpa-onnx Pascal CLI Demo

`zasr_demo_cli.lpr` is the reference Object Pascal client and command-line demo for the zASR-sherpa-onnx service (App `ASR`, endpoint `ipc:asr`). It compiles with FPC 3.2.2 in Delphi mode and uses the shared Pascal units in `clients/pascal/`.

## What it demonstrates

- Launching or attaching to the Python ASR service through `ASR.Service.Manager.pas`.
- Connecting a Pascal LingoFuse client to `ipc:asr`.
- Calling `asr.info`, `asr.list_models`, `asr.list_languages`, and `asr.transcribe`.
- Handling service errors (`UNKNOWN_MODEL`, `AUDIO_NOT_FOUND`).
- Writing a JSON result file and a plain-text run log beside the executable.
- Clean shutdown of a privately launched service.

## Build

From the repository root:

```powershell
$env:Z_CORE_DIR = '<libs>\zCore\src'
$env:LINGOFUSE_PASCAL_DIR = '<libs>\LingoFuse\pascal'
powershell -ExecutionPolicy Bypass -File scripts\build_pascal_demo.ps1
```

Or pass paths explicitly:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_pascal_demo.ps1 `
  -Fpc "<path-to-fpc.exe>" `
  -ZCoreDir "<dir-containing-Z.Core.pas>" `
  -LingoFusePascalDir "<dir-containing-lingofuse_import.pas>"
```

The script compiles `zasr_demo_cli.lpr` with `fpc -Mdelphi`, adds `clients\pascal` to the unit path (including `ASR.ShellRunner.pas`), and copies the four LingoFuse DLLs from `deploy/` to `demos\pascal\Binary\`.

`ASR.ShellRunner.pas` is required for the FPC Windows build: it fixes UTF-8 to UTF-16 command-line conversion in `CreateProcessW` (`ASRBuildWideChar` uses `UTF8Decode` on FPC and keeps `BuildWideChar` on Delphi).

## Run

```powershell
$env:ASR_LAB_ROOT = '<data-root>'
$env:ASR_SERVICE_PYTHON = '<control-python>\python.exe'
$env:ASR_PROVIDER = 'cpu'     # verified path; auto also maps to cpu
$env:ASR_NUM_THREADS = '2'
.\demos\pascal\Binary\_1700_ZASR_sherpa_onnx_CLI.exe --auto
```

Options:

- `--auto`: run the full 10-check self-test and exit. This is also the default when no mode flag is given.
- `--transcribe`: transcribe one file using an existing or newly started service.
- `--audio=<path>`: input audio file; the default is `samples/en.mp3` in self-test mode.
- `--language=<code>`: `auto`, `zh`, `en`, `ja`, `ko`, or `yue`. Validated by the service; the recognizer runs in auto-detect mode and the value is recorded as `requested_language`.
- `--model=<id>`: default `sherpa-onnx-sense-voice-int8`.
- `--no-itn`: send `use_itn=false` for API compatibility; the recognizer is initialized with ITN enabled, so text output is unchanged.
- `--endpoint=<endpoint>`: default `ipc:asr`.
- `--keep-service`: do not stop the service after the run.

Single-file example:

```powershell
.\demos\pascal\Binary\_1700_ZASR_sherpa_onnx_CLI.exe --transcribe --audio=samples\en.mp3 --language=en --keep-service
```

Set `$env:ASR_PROVIDER = 'cpu'` for the verified path (`ASR_DEVICE` is accepted as an alias and `auto` maps to `cpu`). GPU execution was not validated in this release. If `ASR_SERVICE_PYTHON` is unset, the service manager searches the project virtual environment and working Python installations, tests `import lingofuse`, and picks the first working control Python.

## Outputs

- `demos\pascal\Binary\_1700_ZASR_sherpa_onnx_CLI_result.json`: structured run summary with `passed`, `total`, `ok`, each check, and transcription metadata.
- `demos\pascal\Binary\_1700_ZASR_sherpa_onnx_CLI_run.log`: human-readable PASS/FAIL log.
- Console output ends with `RESULT: 10/10 PASS` on success; exit code is 0.

## The 10 checks

- `service_ready`
- `client_connect`
- `info`
- `list_models`
- `list_languages`
- `transcribe_sherpa_onnx`
- `error_unknown_model`
- `error_missing_audio`
- `model_ready`
- `service_stopped`

The `list_languages` check expects 6 entries (`auto`, `zh`, `en`, `ja`, `ko`, `yue`).

## Verified evidence

- CPU: `10/10 PASS`, exit code 0, on Windows x64 with FPC 3.2.2; the 7.18-second English sample transcribed in 2.47 seconds (RTF 0.344, device `cpu`, compute type `int8`, language `en`, emotion `neutral`, event `speech`). See `source-data/demo/_1700_ZASR_sherpa_onnx_CLI_result_cpu.json` and `_1700_ZASR_sherpa_onnx_CLI_run_cpu.log`.
- GPU: not validated in this release.
- Screenshot: `demos/screenshots/1700_pascal_cli.jpg`.

## Troubleshooting

- If the demo cannot find `asr_lf_service.py`, run the executable from the repository layout under `demos\pascal\Binary\`; the service manager searches upward from the executable directory.
- If the service fails to start, inspect `demos\pascal\Binary\asr_service_stdout.log` and `logs\asr_service.log`.
- If the worker reports missing files or a missing Python environment, run `python scripts\download_models.py --check` and verify `envs\sherpa-onnx\Scripts\python.exe` exists under your `ASR_LAB_ROOT`.
- If FPC reports `CreateProcess failed: 2`, verify the build included `clients\pascal` and compiled `ASR.ShellRunner.pas` instead of an older `Z.ShellRunner.pas`.
- The demo writes raw local paths into its result JSON and log. Sanitize any copied evidence before committing it to a public repository.