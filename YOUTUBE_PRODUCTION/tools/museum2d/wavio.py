"""Minimal stand-in for soundfile.read/write using the stdlib wave module (PCM only)."""
import wave
import numpy as np


def read(path):
    with wave.open(path) as w:
        n, ch, sw, sr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
        raw = w.readframes(n)
    if sw == 2:
        x = np.frombuffer(raw, "<i2").astype(np.float64) / 32768.0
    elif sw == 4:
        x = np.frombuffer(raw, "<i4").astype(np.float64) / 2147483648.0
    elif sw == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        x = np.where(v >= 1 << 23, v - (1 << 24), v).astype(np.float64) / 8388608.0
    else:
        raise ValueError(f"unsupported sample width {sw}")
    if ch > 1:
        x = x.reshape(-1, ch)
    return x, sr


def write(path, data, sr):
    x = np.clip(np.asarray(data, dtype=np.float64), -1.0, 1.0)
    ch = 1 if x.ndim == 1 else x.shape[1]
    pcm = np.round(x * 2147483647.0).astype("<i4")
    with wave.open(path, "wb") as w:
        w.setnchannels(ch)
        w.setsampwidth(4)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
