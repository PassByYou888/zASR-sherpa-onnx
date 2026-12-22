# Platform Compatibility

## Verified scope

This release was validated on Windows x64 with Python and FPC on CPU only:

- Control process: Python 3.14.7 on Windows x64.
- Worker environment: Python 3.12.10, sherpa-onnx 1.12.40, NumPy 2.5.5, SciPy 1.18.1, python-soundfile 0.14.0.
- Model files: `model.int8.onnx` 239,233,841 bytes and `tokens.txt` 315,894 bytes, verified by `download_models.py --check`.
- CPU device: ONNX Runtime CPU provider, compute type `int8`, `num_threads=2`.
- One-shot self-test: passed on the Chinese sample (2.251 seconds for 5.622 seconds of audio, RTF 0.4004).
- Pascal CLI 10/10 PASS on CPU: English sample 2.47 seconds for 7.18 seconds of audio, RTF 0.344.
- WebUI desktop/mobile: passed on CPU, English 2.73 seconds (RTF 0.380) and Chinese 0.48 seconds (RTF 0.085).
- Batch demo: 2/2 passed on CPU, 12.80 seconds of audio in 1.17 seconds (RTF 0.093 English, 0.089 Chinese).
- FPC 3.2.2 build on Windows x64 produced `_1700_ZASR_sherpa_onnx_CLI.exe` (836,608 bytes before later rebuilds; build outputs are not committed).

## CPU support

- The worker uses `sherpa-onnx` ONNX Runtime CPU execution.
- `provider` is `cpu`; `ASR_PROVIDER` or `ASR_DEVICE` may override it, and `auto` maps to `cpu`.
- The model is int8 quantized; compute type is reported as `int8`.
- Memory: weights are about 228 MB; a machine with 2 GB or more free RAM is recommended.

## GPU support

GPU execution was not installed or validated in this release. The worker code forwards the provider name to `sherpa_onnx.OfflineRecognizer.from_sense_voice`, so a suitable CUDA-enabled sherpa-onnx build could be tested on another machine, but this repository makes no GPU performance or compatibility claim. Keep `provider` at `cpu` for the supported path.

## Pascal compatibility

- `clients/pascal/` units are written in plain Object Pascal compatible with Delphi and FPC.
- The verified compiler is FPC 3.2.2 on Windows x64.
- `ASR.ShellRunner.pas` is a local FPC-compatible copy of the LingoFuse shell runner with a UTF-8 to UTF-16 command-line fix.
- A separate Delphi IDE build was not executed in this release.
- Native LingoFuse DLLs are required beside the executable and in `deploy\`; they are not stored in Git.

## Linux and macOS

The Python service, worker, downloader, WebUI proxy, and batch client are portable Python code, and Unix shell helpers are included. They were not executed in this release; cross-platform runtime behavior is not verified.

## Model and backend limits

- One backend only: `sherpa-onnx-sense-voice-int8` (SenseVoiceSmall int8 ONNX).
- Supported language labels: `auto`, `zh`, `en`, `ja`, `ko`, `yue`, plus common aliases.
- The recognizer is initialized with `language=auto`; response `language` is the detected SenseVoice language, not a caller-selected decoder mode.
- SenseVoice returns punctuation and ITN-normalized numbers because the recognizer is initialized with `use_itn=true`. There is no separate punctuation-restoration module.
- No calibrated confidence or language probability is exposed by sherpa-onnx; `confidence` and `language_probability` are `0.0`.
- Emotion and audio-event tags are returned (`emotion`, `event`, `tags`).
- One full-duration segment is returned rather than word-level timestamps.
- Audio formats depend on `libsndfile` through `soundfile`; WAV, MP3, FLAC, and OGG are the tested local formats.
- Maximum service audio file size is 256 MB; WebUI upload limit is 128 MB.