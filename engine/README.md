# Africa Power Watch video engine

Python + skia + ffmpeg pipeline used to build the channel's documentaries and Shorts.

- `apw/apw.py`: core: title-safe text, satellite maps (EOX tiles + Natural Earth), map items, animated cards. Frame size from `APW_W`/`APW_H` (default 1920x1080; 1080x1920 for Shorts).
- `apw/foot.py`: footage layer: cropped source segments (logo/lower-third removal), push-in, credits, lower thirds, status badges, framed "news footage" mode, flash cuts.
- `apw/fx.py`: globe spin, paper map with lifting countries, parallax clouds, ship along route, hand-drawn circles, headline and "look at this number" cards.
- `apw/sfx_synth.py`: synthesises whoosh/impact/tick/stamp SFX.
- `projects/<video>/`: narration (`chunks.py`), per-sentence Kokoro TTS (`tts.py`), shot plan (`plan.py`), timeline + parallel render + captions (`build.py layout|render|srt`), mix with ducking + loudnorm -14 (`mix.py`), Shorts (`short.py`, `shortmix.py`).

Setup: `pip install skia-python numpy scipy soundfile pillow kokoro-onnx`; Kokoro models from huggingface `fastrtc/kokoro-onnx` (kokoro-v1.0.onnx, voices-v1.0.bin) into `../tts/`. Map tiles are downloaded and cached on first use. Source footage, music and renders are not stored here.

Narration rule: look up local pronunciations for unfamiliar names and feed phonetic respellings to the TTS.
