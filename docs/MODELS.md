# Models

zASR-sherpa-onnx contains exactly one speech-recognition backend: SenseVoiceSmall int8, served by the `sherpa-onnx-sense-voice-int8` model id through the `sherpa-onnx` Python package (ONNX Runtime, CPU).

## Upstream and download sources

- **Model family:** SenseVoiceSmall by FunAudioLLM, https://github.com/FunAudioLLM/SenseVoice
- **Inference runtime:** `sherpa-onnx` by k2-fsa, https://github.com/k2-fsa/sherpa-onnx (Apache-2.0). The runtime is installed from PyPI; no inference source is vendored in this repository.
- **Export model used:** `csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17` on Hugging Face, https://huggingface.co/csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17
- **ModelScope mirror:** `PassByYou888/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17`, https://www.modelscope.cn/models/PassByYou888/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17
- **Default download order:** ModelScope first, Hugging Face as the alternate source.
- **License:** the export model card declares Apache-2.0. Upstream SenseVoiceSmall is published by FunAudioLLM; review the upstream terms before redistribution.

## Required runtime files

- `model.int8.onnx`: 239,233,841 bytes. Quantized ONNX weights for SenseVoiceSmall.
- `tokens.txt`: 315,894 bytes. SentencePiece token vocabulary used by the ONNX graph.

Total required size: 239,549,735 bytes (about 228 MB). Both files are mandatory. The repository does not commit weights to Git.

## Recommended directory layout

```text
<data-root>/
  envs/
    sherpa-onnx/                      worker virtual environment
  models/
    sherpa-onnx-sense-voice-int8/
      model.int8.onnx
      tokens.txt
  out/
```

## Download and verify

From the repository root:

```powershell
$env:ASR_LAB_ROOT = "<path-to-data-root>"
python scripts\download_models.py                 # ModelScope first
python scripts\download_models.py --check         # verify local files only
python scripts\download_models.py --source huggingface
python scripts\download_models.py --target "<model-dir>" --check
```

Optional arguments: `--repo <repository-id>` overrides the repository, `--revision <branch-or-tag>` selects a revision, and `--force` removes an existing target directory before downloading. The downloader skips complete files, resumes through a `.part` file, and verifies file presence plus minimum size.

Expected `--check` result: `"ok": true`, both files marked `"ok": true`, and `"total_bytes": 239549735`. Evidence: `source-data/demo/model_check_20261223.json`.

## How the worker loads the model

`src/zasr/workers/sherpa_onnx.py` builds one `sherpa_onnx.OfflineRecognizer` with the SenseVoice factory:

```python
import sherpa_onnx

recognizer = sherpa_onnx.OfflineRecognizer.from_sense_voice(
    model=os.path.join(model_dir, "model.int8.onnx"),
    tokens=os.path.join(model_dir, "tokens.txt"),
    num_threads=2,
    provider="cpu",
    language="auto",
    use_itn=True,
    debug=False,
)
```

- The worker reads `ASR_NUM_THREADS` (default `2`), `ASR_PROVIDER` (default `cpu`), and `ASR_LANGUAGE` (default `auto`).
- The verified runtime is `sherpa-onnx` 1.12.40 with Python 3.12.10 and ONNX Runtime CPU execution.
- The provider is `cpu` in this release. A CUDA provider is not installed or validated here.
- `compute_type` is reported as `int8` because the loaded graph is `model.int8.onnx`.

## Audio preprocessing and output mapping

- Audio is decoded locally with `soundfile` (`libsndfile`).
- Multi-channel audio is averaged to mono; the sample rate is reported in `sample_rate` and `channels`.
- Audio is resampled to 16 kHz mono float32 with `scipy.signal.resample_poly` when the source rate differs from 16000 Hz.
- The worker creates a stream, accepts the 16 kHz waveform, calls `decode_stream`, and reads `stream.result`.
- `result.text` is returned as both `text` and `raw_text`.
- `result.lang` is normalized from the SenseVoice tag form (for example `<|en|>` to `en`); if the model returns no recognized tag, the worker falls back to the normalized request language or an empty string when the request was `auto`.
- `result.emotion` and `result.event` are stripped of angle brackets and lower-cased, then exposed as `emotion`, `event`, and `tags`.
- `language_probability` and `confidence` are set to `0.0` because sherpa-onnx does not return calibrated probability or confidence values for this model.
- `segments` contains one span from `0.0` to the audio duration when text is non-empty.
- `use_itn` in a request is accepted and echoed as `requested_itn`; the recognizer is initialized with ITN enabled, and `itn` reports that actual setting.

## Language support

The model supports Mandarin Chinese (`zh`), Cantonese (`yue`), English (`en`), Japanese (`ja`), and Korean (`ko`), with automatic detection when the recognizer is initialized with `language=auto`. The service accepts `auto`, `zh`, `en`, `ja`, `ko`, and `yue`, plus common aliases (`chinese`, `mandarin`, `cantonese`, `jp`, `kr`, `detect`, `auto-detect`). Because the recognizer is initialized in auto-detect mode, request labels are validated and recorded in `requested_language`; the returned `language` value is the language detected by SenseVoice.

## Licenses

- SenseVoice int8 ONNX export: Apache-2.0 per the export model card; upstream SenseVoiceSmall terms also apply.
- `sherpa-onnx` runtime: Apache-2.0.
- NumPy, SciPy, python-soundfile: BSD-3-Clause. libsndfile: LGPL-2.1.
- LingoFuse: MIT.

See `THIRD_PARTY_NOTICES.md` and `LICENSES/` for details.