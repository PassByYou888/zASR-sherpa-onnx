# -*- coding: utf-8 -*-
"""sherpa-onnx SenseVoice adapter (ONNX Runtime C++ backend, offline local weights).

The worker owns one ``sherpa_onnx.OfflineRecognizer`` built with the
SenseVoice int8 model and exposes the zASR ``transcribe`` command.

Model files are read from ``spec["model_dir"]``:
``model.int8.onnx`` and ``tokens.txt``.

Upstream runtime: https://github.com/k2-fsa/sherpa-onnx
Model family:      SenseVoiceSmall (zh, en, ja, ko, yue + emotion/event tags)
"""

from __future__ import annotations

import math
import os
import sys
import time
import wave

import numpy as np

_state = {}

DEFAULT_LANGS = ["auto", "zh", "en", "ja", "ko", "yue"]
LANG_ALIASES = {
    "auto": "auto",
    "detect": "auto",
    "auto-detect": "auto",
    "zh": "zh",
    "cn": "zh",
    "chinese": "zh",
    "mandarin": "zh",
    "en": "en",
    "english": "en",
    "ja": "ja",
    "jp": "ja",
    "japanese": "ja",
    "ko": "ko",
    "kr": "ko",
    "korean": "ko",
    "yue": "yue",
    "cantonese": "yue",
}


def _audio_meta(path: str):
    try:
        import soundfile as sf  # noqa: WPS433

        info = sf.info(path)
        return float(info.duration), int(info.samplerate), int(info.channels or 1)
    except Exception:  # noqa: BLE001
        pass
    try:
        with wave.open(path, "rb") as wf:
            frames = wf.getnframes()
            rate = wf.getframerate() or 1
            return frames / float(rate), int(rate), int(wf.getnchannels())
    except Exception:  # noqa: BLE001
        pass
    return 0.0, 0, 0


def _decode_audio(path: str):
    """Decode any libsndfile-supported audio file to 16 kHz mono float32."""
    import soundfile as sf  # noqa: WPS433

    data, sr = sf.read(path, dtype="float32", always_2d=False)
    data = np.asarray(data, dtype=np.float32)
    if data.ndim > 1:
        data = data.mean(axis=1)
    sr = int(sr or 0)
    if sr <= 0:
        raise RuntimeError("audio sample rate is unknown: %s" % path)
    target_sr = 16000
    if sr != target_sr:
        from scipy.signal import resample_poly  # noqa: WPS433

        g = math.gcd(target_sr, sr)
        data = resample_poly(data, target_sr // g, sr // g).astype(np.float32)
    return np.ascontiguousarray(data, dtype=np.float32), sr


def _normalise_lang(value: str) -> str:
    raw = str(value or "").strip().lower().strip("<>|")
    raw = raw.replace("zh-cn", "zh").replace("zh_cn", "zh")
    return raw or "auto"


def init(spec, cfg):
    import sherpa_onnx  # noqa: WPS433

    model_dir = spec.get("model_dir") or ""
    if not model_dir or not os.path.isdir(model_dir):
        raise FileNotFoundError("sherpa-onnx model directory not found: %s" % model_dir)
    model_path = os.path.join(model_dir, "model.int8.onnx")
    tokens_path = os.path.join(model_dir, "tokens.txt")
    for fp in (model_path, tokens_path):
        if not os.path.isfile(fp):
            raise FileNotFoundError("required sherpa-onnx model file not found: %s" % fp)

    num_threads = int(os.environ.get("ASR_NUM_THREADS") or spec.get("num_threads") or 2)
    provider = str(os.environ.get("ASR_PROVIDER") or os.environ.get("ASR_DEVICE") or spec.get("provider") or "cpu").strip().lower()
    if provider == "auto":
        provider = "cpu"
    language = _normalise_lang(os.environ.get("ASR_LANGUAGE") or spec.get("language") or "auto")
    if language not in DEFAULT_LANGS:
        language = "auto"
    use_itn = bool(spec.get("use_itn", True))

    t0 = time.time()
    recognizer = sherpa_onnx.OfflineRecognizer.from_sense_voice(
        model=model_path,
        tokens=tokens_path,
        num_threads=num_threads,
        provider=provider,
        language=language,
        use_itn=use_itn,
        debug=False,
    )
    load_s = round(time.time() - t0, 3)

    languages = spec.get("languages") or list(DEFAULT_LANGS)
    _state.update(
        {
            "recognizer": recognizer,
            "model_dir": os.path.abspath(model_dir),
            "model_path": os.path.abspath(model_path),
            "tokens_path": os.path.abspath(tokens_path),
            "language": language,
            "use_itn": use_itn,
            "num_threads": num_threads,
            "provider": provider,
            "device": provider,
            "compute_type": "int8",
            "model_id": "sherpa-onnx-sense-voice-int8",
            "languages": list(languages),
        }
    )
    return {
        "model_id": "sherpa-onnx-sense-voice-int8",
        "backend": "sherpa-onnx.OfflineRecognizer (SenseVoice int8 ONNX)",
        "upstream_model": "FunAudioLLM/SenseVoiceSmall",
        "runtime": "sherpa-onnx %s" % getattr(sherpa_onnx, "__version__", "unknown"),
        "runtime_python": sys.version.split()[0],
        "device": provider,
        "compute_type": "int8",
        "languages": list(languages),
        "language": language,
        "num_threads": num_threads,
        "features": ["mandarin", "cantonese", "english", "japanese", "korean", "itn", "emotion-tag", "event-tag"],
        "load_s": load_s,
        "notes": "SenseVoice int8 ONNX model. It reports language, emotion and audio event tags; no calibrated confidence is returned by sherpa-onnx.",
    }


def info():
    return {
        "model_id": _state.get("model_id", "sherpa-onnx-sense-voice-int8"),
        "device": _state.get("device", "cpu"),
        "compute_type": _state.get("compute_type", "int8"),
        "languages": list(_state.get("languages") or []),
        "language": _state.get("language", "auto"),
        "num_threads": int(_state.get("num_threads") or 2),
    }


def _clean_tag(value: str) -> str:
    return str(value or "").strip().strip("<>|").lower()


def transcribe(q):
    recognizer = _state.get("recognizer")
    if recognizer is None:
        raise RuntimeError("sherpa-onnx SenseVoice recognizer is not initialised")
    audio_path = os.path.abspath(str(q.get("audio_path") or ""))
    if not os.path.isfile(audio_path):
        raise FileNotFoundError("audio file not found: %s" % audio_path)

    language = str(q.get("language") or "auto").strip().lower()
    language = LANG_ALIASES.get(language, language)
    allowed = _state.get("languages") or list(DEFAULT_LANGS)
    if allowed and language not in allowed:
        raise ValueError(
            "language %r is not supported (choose from: %s)" % (language, ", ".join(allowed))
        )
    use_itn = bool(q.get("use_itn", True))
    duration_s, src_sr, channels = _audio_meta(audio_path)
    t0 = time.perf_counter()
    audio_16k, decoded_sr = _decode_audio(audio_path)
    if duration_s <= 0.0:
        duration_s = len(audio_16k) / 16000.0

    stream = recognizer.create_stream()
    stream.accept_waveform(16000, audio_16k)
    recognizer.decode_stream(stream)
    result = stream.result
    elapsed_s = time.perf_counter() - t0

    raw = str(getattr(result, "text", "") or "").strip()
    detected = _normalise_lang(getattr(result, "lang", ""))
    if detected not in DEFAULT_LANGS:
        detected = language if language != "auto" else ""
    emotion = _clean_tag(getattr(result, "emotion", ""))
    event = _clean_tag(getattr(result, "event", ""))
    rtf = elapsed_s / duration_s if duration_s > 0 else 0.0
    segments = [{"start": 0.0, "end": round(duration_s, 3), "text": raw}] if raw else []
    return {
        "text": raw,
        "raw_text": raw,
        "language": detected,
        "requested_language": language,
        "language_probability": 0.0,
        "confidence": 0.0,
        "emotion": emotion,
        "event": event,
        "itn": bool(_state.get("use_itn", True)),
        "requested_itn": use_itn,
        "tags": [x for x in (emotion, event) if x],
        "segments": segments,
        "duration_s": round(duration_s, 3),
        "sample_rate": int(src_sr or decoded_sr or 16000),
        "channels": int(channels or 1),
        "elapsed_s": round(elapsed_s, 3),
        "rtf": round(rtf, 4),
        "device": _state.get("device", "cpu"),
        "compute_type": _state.get("compute_type", "int8"),
        "audio_path": audio_path,
        "audio_bytes": os.path.getsize(audio_path),
    }