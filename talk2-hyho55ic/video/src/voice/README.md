# Voice-only audio

`hajimete_voice.flac` — the first 60 s of `it-talk-2-movie-src/はじめての日本語.MOV` with its background music
removed (the clip was edited in an app that added music). Made with Demucs:

```bash
ffmpeg -i ../../../it-talk-2-movie-src/はじめての日本語.MOV -t 60 -vn -ac 2 -ar 44100 hj60.wav
python3 -m demucs --two-stems=vocals -n htdemucs hj60.wav          # pip install demucs
ffmpeg -i separated/htdemucs/hj60/vocals.wav -ac 1 -ar 48000 -c:a flac hajimete_voice.flac
```

`build.py` uses it for the clip's real-sound moments (same time base as the clip).
