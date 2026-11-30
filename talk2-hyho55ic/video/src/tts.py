#!/usr/bin/env python3
"""Voice the narration lines in story.py with Kokoro TTS (open model, Apache-2.0), one WAV per line.

  python3 tts.py            # every line that has no WAV yet
  python3 tts.py y1_2 fu_5  # re-voice these lines
  python3 tts.py --all      # re-voice everything

Needs: pip install kokoro-onnx soundfile numpy, and the two model files in $KOKORO_DIR (default ~/.cache/kokoro):
  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
Output: narration/<key>.wav (48 kHz mono 16-bit, silence trimmed). The WAVs are committed, so building
the video does not need Kokoro.
"""
import os, sys, subprocess, tempfile
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from story import NARRATION, VOICE, SPEED

OUT = os.path.join(HERE, 'narration')
MODEL = os.path.expanduser(os.environ.get('KOKORO_DIR', '~/.cache/kokoro'))


def trim(x, sr, floor_db=-45, pad=0.06):
    env = np.abs(x)
    thr = 10 ** (floor_db / 20) * max(1e-6, env.max())
    idx = np.where(env > thr)[0]
    if not len(idx):
        return x
    a = max(0, idx[0] - int(pad * sr)); b = min(len(x), idx[-1] + int(pad * sr))
    return x[a:b]


def main():
    from kokoro_onnx import Kokoro
    k = Kokoro(f'{MODEL}/kokoro-v1.0.onnx', f'{MODEL}/voices-v1.0.bin')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    keys = list(NARRATION) if '--all' in sys.argv else (args or [key for key in NARRATION if not os.path.exists(f'{OUT}/{key}.wav')])
    os.makedirs(OUT, exist_ok=True)
    for key in keys:
        line = NARRATION[key]
        text = line.get('say', line['show'])
        samples, sr = k.create(text, voice=line.get('voice', VOICE), speed=line.get('speed', SPEED), lang='en-us')
        samples = trim(np.asarray(samples, dtype=np.float32), sr)
        with tempfile.NamedTemporaryFile(suffix='.wav') as tmp:
            sf.write(tmp.name, samples, sr)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp.name, '-af', 'aresample=48000:resampler=soxr',
                            '-ac', '1', '-ar', '48000', '-sample_fmt', 's16', f'{OUT}/{key}.wav'], check=True)
        print(f'{key:6} {len(samples) / sr:5.2f}s  {text}')


if __name__ == '__main__':
    main()
