# Third-Party Notices

zASR-sherpa-onnx original code and documentation are released under the Apache License 2.0 (see `LICENSE`). The project uses or references the following third-party components. Third-party components remain under their own licenses.

## Vendored source

### LingoFuse Python binding, HTTP Bridge, and Pascal binding helpers

- Location: `vendor/lingofuse/`, `clients/pascal/lingofuse_import.pas`, `clients/pascal/lingofuse_helper.pas`, `clients/pascal/ASR.ShellRunner.pas` (derived from the LingoFuse shell runner)
- Copyright: LingoFuse authors
- License: MIT
- Upstream: https://github.com/PassByYou888/LingoFuse
- License copy: `LICENSES/lingofuse-MIT.txt`
- Notes: `ASR.ShellRunner.pas` is a local modified copy of `Z.ShellRunner.pas` with an FPC UTF-8 to UTF-16 command-line fix.

No speech-inference source code is vendored in this repository.

## Model and inference runtime

### sherpa-onnx runtime

- Package: `sherpa-onnx` from PyPI (installed in the worker virtual environment)
- Upstream project: https://github.com/k2-fsa/sherpa-onnx
- License: Apache-2.0
- License copy: `LICENSES/sherpa-onnx-Apache-2.0.txt`
- Notes: Provides `OfflineRecognizer.from_sense_voice` and ONNX Runtime bindings. Installed separately, not redistributed in this repository.

### SenseVoice int8 model weights

- Model export: `csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17`
- Upstream model family: SenseVoiceSmall by FunAudioLLM, https://github.com/FunAudioLLM/SenseVoice
- Export model page: https://huggingface.co/csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17
- Default download mirror: https://www.modelscope.cn/models/PassByYou888/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17
- License: Apache-2.0 per the export model card; upstream SenseVoiceSmall terms also apply
- License copy: `LICENSES/SenseVoice-Apache-2.0.txt`
- Notes: Model weights are not redistributed in this repository. `scripts/download_models.py` downloads `model.int8.onnx` and `tokens.txt` from ModelScope or Hugging Face.

## Runtime dependencies installed separately

The worker environment installs these packages from PyPI; they are not redistributed in this repository:

- `sherpa-onnx`, Apache-2.0, https://github.com/k2-fsa/sherpa-onnx
- `numpy`, BSD-3-Clause, https://github.com/numpy/numpy
- `scipy`, BSD-3-Clause, https://github.com/scipy/scipy
- `soundfile` (python-soundfile), BSD-3-Clause, https://github.com/bastibe/python-soundfile
- `libsndfile` (system library loaded by soundfile), LGPL-2.1, https://github.com/libsndfile/libsndfile
- ONNX Runtime (bundled with sherpa-onnx wheels), MIT, https://github.com/microsoft/onnxruntime

Control-side and optional packages:

- `flask`, BSD-3-Clause, https://github.com/pallets/flask (HTTP Bridge only)
- `requests`, Apache-2.0, https://github.com/psf/requests (optional downloader helper)
- `modelscope`, Apache-2.0, https://github.com/modelscope/modelscope (optional downloader SDK)
- Python standard library, PSF License

## LingoFuse native runtime

- Location: `deploy/` (not committed to Git; fetched with `scripts/fetch_runtime.ps1`)
- Files: `LingoFuse64.dll`, `z_ipc_64.dll`, `mimalloc64.dll`, `mimalloc-redirect.dll`
- License: MIT (LingoFuse)
- Notes: Native runtime required by the resident service and Pascal demo.

## Data and samples

- `samples/en.mp3` and `samples/zh.mp3`: short speech samples used by the built-in demos.
- Batch evidence in `source-data/demo/` records local test runs on those two samples. Absolute paths and machine-specific details were removed before committing.

## Trademarks

All product names, model names, and project names are the property of their respective owners. They are used only for identification and attribution.