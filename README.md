# 🎙️ VoiceDesk — Local AI Voice Studio

Give AI-generated narration a more natural, expressive and conversational delivery.

VoiceDesk is a free, open-source application that runs locally and opens in your browser. It helps creators improve robotic-sounding narration, enhance existing recordings and generate expressive speech using locally running AI models.

Upload an audio recording, import a video or simply paste your script.

Choose between enhancing the original voice and generating a completely new neural narration.

Your recordings stay on your computer.

- 🆓 Completely free
- 🔒 Privacy-first
- 🧠 Local AI inference
- 🚫 No paid APIs
- 🚫 No subscriptions
- 🚫 No usage credits
- 💻 Runs on the CPU, no dedicated GPU required
- 🌐 Works offline after setup

## 🎧 Examples

The included examples use synthetic narration. `Practice.mp4` is the source clip, `Polish.mp3` is the polished result at 55%, and `Revoice.mp3` is a new narration with the Heart voice.

- Source: [Practice.mp4](Practice.mp4)
- Polished: [Polish.mp3](Polish.mp3)
- Revoiced: [Revoice.mp3](Revoice.mp3)

## ✨ Features

### Polish Original

- Keeps the original speaker and timing.
- Adds pitch variation through pitch tracking and overlap-add resynthesis in Praat (via Parselmouth).
- Adds gentle loudness movement for emphasis.
- Shapes tone with equalisation, including a small low-frequency boost.
- Applies dynamic range compression.
- Adjustable enhancement intensity from 0% (tone and volume adjustments only) to 100%.
- Keeps the original recording's duration.
- For video input, tries to save an MP4 with the polished audio (the first video stream is copied without re-encoding).

Polish works best on a clean, single-speaker recording. It cannot restore missing emotion, fix pronunciation or replace a speaker, and it does not separate speech from music or other voices.

### AI Revoice

- Neural text-to-speech generation with Kokoro.
- Automatic English transcription with Faster-Whisper.
- Six English AI voices: Heart, Michael, Bella and Fenrir (American), and Emma and George (British).
- American and British accents.
- Adjustable speaking speed (0.80× to 1.20×).
- Adjustable sentence pauses (0.10 s to 0.80 s).
- Editable transcript or script, up to 6,500 characters.
- Direct script-to-speech conversion without a recording.

Revoice creates a new synthetic voice from text. It does not clone the original speaker, can change the timing, and cannot lip-sync a talking-head video.

### Additional features

- Before-and-after playback of the original and the result.
- Audio waveform visualisation for both.
- WAV (24 kHz mono) and MP3 (128 kbps) exports, plus MP4 for polished video input.
- Simple browser-based local interface.

## 🛠️ Built with

Python · Kokoro-82M · OpenAI Whisper · Faster-Whisper · ONNX Runtime · Praat · Parselmouth · FFmpeg · NumPy

## 🎯 Perfect for

AI voiceovers, YouTube narration, product demonstrations, explainer videos, e-learning, presentations and social media content.

## 📥 Installation (Windows)

VoiceDesk is distributed as source code with a Windows launcher, not as a preinstalled Windows executable. It is designed for Windows 10 or 11 on 64-bit Intel or AMD, using Microsoft Edge or Google Chrome.

> **Note:** Native Windows installation has not been independently verified.

1. Download the repository (**Code → Download ZIP**) and extract the whole ZIP to a writable folder such as Documents. Keep VoiceDesk in its own folder, separate from ClipDesk. You can also clone it with Git.
2. Double-click `Start VoiceDesk.cmd`. If 64-bit Python 3.12 is missing, the launcher asks before installing it for your account with Microsoft WinGet. Without WinGet, install 64-bit Python 3.12 with the Python launcher from [python.org](https://www.python.org/downloads/release/python-31210/) and start VoiceDesk again.
3. Keep the terminal open. The first launch installs the free packages listed in `core.txt` and `extra.txt` from PyPI into a `.venv` folder, which can take several minutes. The app opens in your browser; if it doesn't, copy the `127.0.0.1` address printed in the terminal.
4. While online, open `Practice.mp4`, select **Revoice in English** and click **Transcribe recording** once to download the Whisper base.en model (about 150 MB). If ClipDesk has already cached this model, the download may be skipped.
5. Click **Record new voice** once to download the Kokoro model files (about 120 MB) into a `models` folder beside the app.

Do steps 4 and 5 before going offline. After that, VoiceDesk works offline. **Polish original** needs no model downloads once the Python packages are installed.

There is no macOS or Linux launcher, and other platforms have not been tested.

## ▶️ Usage

**Polish original** suits videos where timing matters, such as presentations.

1. Open or drop an audio or video file (up to 10 minutes and 2 GB). Audio is converted to mono.
2. Keep **Polish original** selected and set **Pitch & emphasis**. Start at 30–40%; if you hear warbling, lower the slider.
3. Click **Polish voice**, then compare **Original** and **Result**.
4. Save **WAV** or **MP3**, or **MP4** if it is offered. If the video cannot be copied into an MP4, use the WAV instead. You can open the polished MP4 in ClipDesk to add captions.

**Revoice in English** creates new narration.

1. Paste your script for the most accurate wording, or open a file, click **Transcribe recording** and correct the text. Check technical words, numbers and sentence breaks. Add a new line where you want a pause.
2. Choose a speaker, speed and sentence pause. A suggested starting point is Heart or Michael at 1.00× with a 0.28 s pause.
3. Click **Record new voice**, listen, then save **WAV** or **MP3**. Use the WAV in a video editor for voice-over.

Save finished files before starting another edit, because the next run replaces the previous result. Input is limited to 10 minutes and 2 GB, and new narration to 6,500 characters.

## 🔒 Privacy and storage

Your recordings stay on your computer. The local server listens only on 127.0.0.1, and inputs and outputs are kept in a temporary folder that is removed when the server stops normally. A forced exit can leave temporary copies. Originals are never overwritten. Use one browser tab per session, and press Ctrl+C in the terminal to stop. To uninstall, close VoiceDesk and delete its folder; Python and the shared Hugging Face model cache are stored separately. Only edit recordings you have permission to edit.

## 🧯 Troubleshooting

- If you see a missing module, run the launcher again while online.
- A missing DLL may require Microsoft's [x64 Visual C++ runtime](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist).
- If a download is blocked, the connection must allow PyPI, Hugging Face and GitHub Releases. Keep the `models` folder for offline use.

## ❤️ Why I built this

I wanted to create professional social media content without paying for multiple AI subscriptions every month.

Almost every tool I came across had some combination of monthly fees, usage credits, export restrictions or watermarks.

So I decided to build my own using open-source technologies.

The goal is simple. Make AI-powered content creation accessible to anyone with a regular laptop, regardless of their budget or technical background.

If you're a creator, freelancer, founder or developer who believes great creative tools should be accessible to everyone, I'd love to have you contribute.

## ⭐ Support the project

If this project saves you time or money, consider giving it a GitHub star. It helps other creators discover the project and encourages further development.

Bug reports, feature suggestions and pull requests are always welcome.

## 🧰 More free tools

- [ClipDesk](https://github.com/Rahul-Sales/clipdesk): a local AI caption studio that adds animated subtitles, keyword highlights and automatic zooms to videos.

## 👨‍💻 Creator

Rahul Mani

Building free, privacy-first AI tools for content creators and professionals.

📧 rahul.mani@zenesys.com

## 📄 Licence

VoiceDesk code is released under the [MIT License](LICENSE). VoiceDesk depends on GPL-3.0 software (Praat through Parselmouth, and eSpeak NG through phonemizer), which is downloaded at install time and not included in this repository. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) before redistributing VoiceDesk together with its dependencies.
