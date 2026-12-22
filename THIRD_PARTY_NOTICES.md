# Third-party notices for VoiceDesk

This file is informational and is not legal advice.

VoiceDesk's own code is licensed under the MIT License (see `LICENSE`). The components below are **not included** in this repository: the launcher downloads the Python packages from PyPI on first run, the Kokoro model files are downloaded from GitHub Releases, and the Whisper model is downloaded from Hugging Face on first use.

| Component | How it is used | Licence | Source |
|---|---|---|---|
| praat-parselmouth 0.4.x (`>=0.4.5,<0.5`) | Python interface to Praat, used by Polish original; includes Praat | GPL-3.0-or-later | https://github.com/YannickJadoul/Parselmouth |
| Praat | Speech analysis and pitch resynthesis, included through Parselmouth | GPL-3.0-or-later | https://www.fon.hum.uva.nl/praat/ |
| kokoro-onnx 0.4.9 | Runs the Kokoro text-to-speech model | MIT | https://github.com/thewh1teagle/kokoro-onnx |
| Kokoro-82M model files (`kokoro-v1.0.int8.onnx`, `voices-v1.0.bin`, from the kokoro-onnx `model-files-v1.0` release) | Neural text-to-speech model and voices | Apache-2.0 (Kokoro-82M model card) | https://huggingface.co/hexgrad/Kokoro-82M · https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0 |
| ONNX Runtime (installed by kokoro-onnx) | Runs the Kokoro model | MIT | https://github.com/microsoft/onnxruntime |
| phonemizer-fork 3.3.2 (installed by kokoro-onnx) | Converts text to phonemes for Kokoro | GPL-3.0-or-later | https://github.com/bootphon/phonemizer |
| espeakng-loader (installed by kokoro-onnx) | Loads the bundled eSpeak NG library | Loader package: MIT. Bundled eSpeak NG library and data: GPL-3.0-or-later | https://github.com/thewh1teagle/espeakng-loader · https://github.com/espeak-ng/espeak-ng |
| faster-whisper 1.2.1 | English speech transcription | MIT | https://github.com/SYSTRAN/faster-whisper |
| CTranslate2 (installed by faster-whisper) | Inference engine used by faster-whisper | MIT | https://github.com/OpenNMT/CTranslate2 |
| Systran/faster-whisper-base.en | Speech model converted from OpenAI Whisper | MIT (model card) | https://huggingface.co/Systran/faster-whisper-base.en |
| OpenAI Whisper | Original speech recognition models and method | MIT | https://github.com/openai/whisper |
| imageio-ffmpeg 0.6.0 | Supplies the FFmpeg executable | BSD-2-Clause (the Python package) | https://github.com/imageio/imageio-ffmpeg |
| FFmpeg binary bundled inside imageio-ffmpeg | Audio conversion, MP3 encoding and MP4 output, run as a separate program | GPL. The Windows x64 wheel of imageio-ffmpeg 0.6.0 contains FFmpeg 7.1 "essentials_build" from gyan.dev, built with `--enable-gpl --enable-version3` (includes libx264 and libmp3lame); the Linux wheel used for testing contains a johnvansickle.com static build, also GPL v3 | https://ffmpeg.org/legal.html · https://www.gyan.dev/ffmpeg/builds/ |
| NumPy | Audio array handling | BSD-3-Clause (with some bundled components under 0BSD, MIT, Zlib and CC0-1.0) | https://numpy.org |
| Other Python dependencies (PyAV, huggingface-hub, tokenizers, phonemizer dependencies and others) | Installed automatically by pip | Apache-2.0, MIT, BSD or MPL-2.0, depending on the package | See each package on https://pypi.org |

## Notes on the GPL components

- `audio_engine.py` imports `parselmouth` directly, and Kokoro's phonemization goes through phonemizer-fork and eSpeak NG, both GPL-3.0-or-later.
- As published here, the repository contains only VoiceDesk's own MIT code and downloads these libraries at install time, so users install them themselves.
- If VoiceDesk is ever distributed together with its dependencies, for example as a bundled Windows executable, portable folder or installer that contains Parselmouth/Praat, phonemizer or eSpeak NG, the combined distribution would generally have to comply with GPL-3.0, which is not compatible with distributing the combination under MIT alone. In that case the usual choice is to license VoiceDesk under GPL-3.0-or-later and include the GPL licence text and corresponding source.
- FFmpeg is called as a separate command-line program and is not linked into VoiceDesk.
