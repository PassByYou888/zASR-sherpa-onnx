# Dependencies and runtime environments

zASR-sherpa-onnx splits the light control process from the worker environment. The control process uses Python standard library plus the vendored LingoFuse runtime; the worker runs SenseVoice int8 through `sherpa-onnx` inside a dedicated virtual environment.

## Tested versions

- **Control process:** Python 3.14.7 on Windows x64. Python 3.10 or newer is recommended.
- **Worker environment:** Python 3.12.10, `sherpa-onnx` 1.12.40, NumPy 2.5.5, SciPy 1.18.1, python-soundfile 0.14.0.
- **Pascal demo:** FPC 3.2.2 on Windows x64.
- **Devices verified:** CPU with ONNX Runtime, `provider=cpu`, compute type `int8`, `num_threads=2`.
- **Model files verified:** `model.int8.onnx` 239,233,841 bytes and `tokens.txt` 315,894 bytes.

## Control process requirements

The control service (`asr_lf_service.py`), worker manager, WebUI proxy (`serve_web_demo.py`), and batch client (`transcribe_files.py`) use only the Python standard library plus the vendored LingoFuse Python runtime under `vendor/lingofuse`.

For the HTTP Bridge (`vendor/lingofuse/bridge.py`), used by the WebUI and batch demos, install `requirements/service.txt` into the control Python:

- `flask>=3.0`: HTTP Bridge web framework. Only Flask is required for WebUI and batch demos.
- `requests>=2.31`: optional; used by the downloader when available.
- `modelscope>=1.20.0`: optional; enables the official ModelScope SDK download path. The downloader falls back to standard-library HTTPS when it is unavailable.

## Worker environment requirements

Install `requirements/model.txt` into `<data-root>/envs/sherpa-onnx`:

- `sherpa-onnx>=1.12.0`: offline speech recognition runtime and ONNX Runtime bindings. Verified with 1.12.40.
- `numpy>=1.26`: waveform arrays. Verified with 2.5.5.
- `scipy>=1.10.0`: `scipy.signal.resample_poly` for resampling to 16 kHz. Verified with 1.18.1.
- `soundfile>=0.12.1`: audio decoding through `libsndfile`. Verified with 0.14.0.

No PyTorch, torchaudio, Transformers, sentencepiece, Kaldi tools, or vendored inference code are required by this repository.

### Windows worker setup

```powershell
$env:ASR_LAB_ROOT = "<path-to-data-root>"
python -m venv "$env:ASR_LAB_ROOT\envs\sherpa-onnx"
& "$env:ASR_LAB_ROOT\envs\sherpa-onnx\Scripts\python.exe" -m pip install --upgrade pip
& "$env:ASR_LAB_ROOT\envs\sherpa-onnx\Scripts\python.exe" -m pip install -r requirements\model.txt
```

### Linux or macOS worker setup

```bash
export ASR_LAB_ROOT="<path-to-data-root>"
python3 -m venv "$ASR_LAB_ROOT/envs/sherpa-onnx"
"$ASR_LAB_ROOT/envs/sherpa-onnx/bin/python" -m pip install --upgrade pip
"$ASR_LAB_ROOT/envs/sherpa-onnx/bin/python" -m pip install -r requirements/model.txt
```

Linux and macOS runtime behavior was not verified in this release.

## CPU mode

- `provider` is `cpu`; `ASR_PROVIDER` or `ASR_DEVICE` may override it and `auto` maps to `cpu`.
- Compute type is `int8` because the model is `model.int8.onnx`.
- The 228 MB model fits comfortably in a few hundred MB of RAM; 2 GB or more free RAM is recommended.
- Verified timing on the validation machine: warm WebUI calls RTF 0.087 to 0.341, batch RTF 0.089 to 0.093, Pascal CLI 2.49 seconds for 7.18 seconds of audio (RTF 0.346), one-shot Chinese self-test 2.251 seconds for 5.622 seconds of audio (RTF 0.4004).
- The first call in a new worker process pays model load time (a few seconds for the int8 model).

## GPU (CUDA) mode

GPU execution was not installed or validated in this release. The worker accepts a `provider` value and passes it to `sherpa_onnx.OfflineRecognizer.from_sense_voice`; a CUDA-enabled `sherpa-onnx` wheel and ONNX Runtime GPU provider would be required on another machine. Keep `provider` at `cpu` for the supported path.

## Environment variables

- `ASR_LAB_ROOT`: data root that holds `envs`, `models`, and `out`. Required by the service config and scripts.
- `ASR_SERVICE_PYTHON`: optional control Python path used by the Pascal service manager and scripts.
- `ASR_PROVIDER`: worker execution provider, default `cpu`. `auto` maps to `cpu`.
- `ASR_DEVICE`: alias accepted by the worker and passed through by the service; `cpu` or `auto` selects CPU in this release.
- `ASR_NUM_THREADS`: ONNX Runtime intra-op thread count, default `2`.
- `ASR_LANGUAGE`: recognizer language at initialization, default `auto`.
- `ASR_LF_ROOT`: repository root override used by some scripts; normally inferred from the script location.

## Configuration file

`config/service.json` controls the service:

- `app`: `ASR`; `endpoint`: `ipc:asr`.
- `default_model`: `sherpa-onnx-sense-voice-int8`.
- `max_audio_bytes`: 268435456 (256 MB).
- `worker_start_timeout_s` and `worker_call_timeout_s`: 300.
- `models.sherpa-onnx-sense-voice-int8.adapter`: `sherpa_onnx`, selecting `src/zasr/workers/sherpa_onnx.py`.
- `models.sherpa-onnx-sense-voice-int8.python`: `${ASR_LAB_ROOT}/envs/sherpa-onnx/Scripts/python.exe`.
- `models.sherpa-onnx-sense-voice-int8.model_dir`: `${ASR_LAB_ROOT}/models/sherpa-onnx-sense-voice-int8`.
- `models.sherpa-onnx-sense-voice-int8.required_files`: `model.int8.onnx`, `tokens.txt`.
- `models.sherpa-onnx-sense-voice-int8.provider`: `cpu`; `num_threads`: 2; `language`: `auto`; `use_itn`: `true`.
- `models.sherpa-onnx-sense-voice-int8.languages`: `auto`, `zh`, `en`, `ja`, `ko`, `yue`.
- `models.sherpa-onnx-sense-voice-int8.aliases`: `sherpa-onnx`, `sherpa-onnx-sense-voice`, `sensevoice-int8`, `sense-voice-onnx`, `sherpa`.

## Troubleshooting

- `No module named sherpa_onnx`: install `requirements/model.txt` into the worker environment at `<data-root>/envs/sherpa-onnx`, not into the control Python.
- `required sherpa-onnx model file not found`: run `python scripts\download_models.py` or check `--target` and `ASR_LAB_ROOT`.
- `language 'xx' is not supported`: use `auto`, `zh`, `en`, `ja`, `ko`, or `yue`.
- `UNSUPPORTED_LANGUAGE` from the service: the same six-entry list applies; aliases such as `chinese`, `mandarin`, `cantonese`, `jp`, `kr`, and `detect` are accepted.
- Audio decode failure: convert to 16 kHz mono WAV; AAC, M4A, WMA, and WebM may not be supported by the installed `libsndfile`.
- WebUI or batch returns bridge connection errors: start the WebUI launcher so the LingoFuse HTTP Bridge listens on `127.0.0.1:8082`, or pass `--bridge`.
- Pascal demo cannot start the service: set `ASR_SERVICE_PYTHON` to a Python interpreter that can `import lingofuse`, and set `ASR_LAB_ROOT`.
- Worker keeps restarting: run `python -X utf8 asr_lf_service.py --selftest --audio samples\en.mp3 --language en` from the repository root to see the underlying traceback.
- `confidence` and `language_probability` are `0.0`: expected; sherpa-onnx does not expose calibrated values for this model.