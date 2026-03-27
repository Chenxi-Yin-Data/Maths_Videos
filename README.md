# Maths Mistake Videos

Automated pipeline that generates short educational math videos in French from a description of a common student mistake.

Given a misconception like *"Students believe sin(6x) = 6 sin(x) cos(x)"*, the pipeline produces a narrated video that hooks the viewer, explains why the mistake is tempting, shows a counterexample, and presents the correct rule.

## How It Works

```
Mistake description (text)
        │
        ▼
   LLM generates structured JSON script (4 segments)
        │
        ▼
   LLM generates Manim animation code
        │
        ▼
   Azure TTS generates French narration audio
        │
        ▼
   Timing adjustment (sync animation waits to audio durations)
        │
        ▼
   Manim renders video ──► FFmpeg merges video + audio ──► final.mp4
```

Every video follows a four-segment pedagogical structure:

| Segment | Purpose | Duration |
|---------|---------|----------|
| **Hook** | Pose the question, grab attention | 5-10s |
| **Why tempting** | Explain why students make this mistake | 10-20s |
| **Counterexample** | Disprove the misconception with a concrete example | 15-30s |
| **Correct rule** | Present the right approach and mental model | 20-40s |

## Prerequisites

- **Python 3.11+**
- **[Claude Code CLI](https://docs.anthropic.com/en/docs/claude-code)** (`claude`) -- used to generate the script and Manim code
- **[Manim Community Edition](https://www.manim.community/)** -- renders the math animations
- **[Azure Speech Service](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/)** -- text-to-speech narration in French
- **FFmpeg** -- merges video and audio tracks

## Setup

1. **Clone and create a virtual environment:**

   ```bash
   git clone https://github.com/Chenxi-Yin-Data/Maths_Videos.git
   cd Maths_Videos
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install Python dependencies:**

   ```bash
   pip install manim azure-cognitiveservices-speech nbformat
   ```

3. **Set up environment variables** by creating a `.env` file:

   ```
   AZURE_SPEECH_KEY=your_azure_speech_key
   AZURE_SPEECH_REGION=your_azure_region
   ```

4. **Install system dependencies:**

   ```bash
   # Ubuntu/Debian
   sudo apt install ffmpeg

   # macOS
   brew install ffmpeg
   ```

   For Manim system dependencies, see the [Manim installation guide](https://docs.manim.community/en/stable/installation.html).

## Usage

The entire pipeline lives in `pipeline.ipynb`. Open it in Jupyter and run all cells sequentially:

```bash
source .venv/bin/activate
jupyter notebook pipeline.ipynb
```

Or run headlessly:

```bash
jupyter nbconvert --to notebook --execute pipeline.ipynb
```

**Edit the input** in Cell 2 -- change `MISTAKE_TEXT` to any math misconception you want to illustrate.

### Mock Mode

If the Claude CLI or Azure TTS credentials are unavailable, the pipeline automatically falls back to **mock mode** with built-in example data and silent audio. This is useful for testing the Manim rendering and merge steps without API access.

## Output

All generated artifacts are saved to `output/`:

| File | Description |
|------|-------------|
| `script.json` | Structured 4-segment video script |
| `scene.py` | Generated Manim animation code |
| `audio_action_N.mp3` | Individual TTS audio clips per action |
| `video.mp4` | Raw Manim render (no audio) |
| `final.mp4` | Final merged video with narration |

## Development

`make_notebook.py` is the source of truth that generates `pipeline.ipynb`. To modify the pipeline, edit `make_notebook.py` and regenerate:

```bash
python make_notebook.py
```

## License

This project is provided as-is for educational purposes.
