# Echo-voice

Minimal setup to transcribe natural speech

## Instructions

1. Install dependencies:
   ```bash
   uv sync
   ```

2. Run the application:
   ```bash
   uv run python main.py
   ```

3. Controls:
   - Press **Space** to start/stop recording
   - Press **ESC** to exit the application

## Tech Stack

- **Python** - Core language
- **[OpenAI Whisper API](https://github.com/openai/whisper)** - Speech-to-text transcription
- **[PyAudio](https://github.com/jleb/pyaudio)** - Audio recording from microphone
- **[pynput](https://github.com/moses-palmer/pynput)** - Keyboard event handling
- **[uv](https://github.com/astral-sh/uv)** - Python package management