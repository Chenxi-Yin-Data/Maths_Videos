# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Automated pipeline that generates short French educational math videos from a description of a common student mistake. Orchestrates LLM script generation → Manim animation → Azure TTS narration → FFmpeg merging.

## How to Run

The entire pipeline lives in `pipeline.ipynb` (10 cells, run sequentially in Jupyter). There is no separate build/test/lint system.

```bash
# Activate venv (required for all operations)
source .venv/bin/activate

# Run the notebook
jupyter nbconvert --to notebook --execute pipeline.ipynb

# Regenerate the notebook from the Python source
python make_notebook.py

# Quick Manim test render (low quality)
manim -ql output/scene.py MistakeVideo

# High quality render
manim -qh output/scene.py MistakeVideo
```

## Required Environment

- **Python venv**: `.venv/bin/python3` (Python 3.11) — always use this venv
- **`.env` file** must contain `AZURE_SPEECH_KEY` and `AZURE_SPEECH_REGION`
- **CLI tools**: `claude` (or `codex`), `manim`, `ffmpeg`/`ffprobe`
- Mock mode activates automatically when LLM CLI or Azure TTS is unavailable

## Pipeline Architecture (pipeline.ipynb)

| Cell | Purpose |
|------|---------|
| 1 | Imports, config, path constants, mock mode detection |
| 2 | User input: `MISTAKE_TEXT` (the student misconception) |
| 3 | LLM generates structured JSON script (`script.json`) with 4 segments |
| 4 | Validates the JSON schema (segments, fields, durations) |
| 5 | LLM generates Manim code (`scene.py`) with `# ACTION N` markers and `WAIT_DURATIONS` |
| 6 | LLM generates per-action narration → Azure TTS → measures audio durations |
| 7 | Adjusts `WAIT_DURATIONS` in scene.py so `wait = max(0.5, audio_seconds - run_time)` |
| 8 | Renders Manim video |
| 9 | Concatenates audio files → merges audio+video with FFmpeg |
| 10 | Final diagnostics and timing summary |

**Data flow**: `MISTAKE_TEXT` → `script.json` (4 segments) → `scene.py` + `actions.json` (N actions with narrations/timings) → `audio_action_*.mp3` → `video.mp4` + `audio.mp3` → `final.mp4`

## Key Conventions

- **All displayed text and narration must be in French with correct accents** (é, è, ê, à, ç, etc.) — this is enforced in the LLM prompts
- The 4 required segments are: `Hook`, `Why_tempting`, `Counterexample`, `Correct_rule`
- Manim code uses `Text()` for French text (not `Tex()`) and `MathTex` for LaTeX formulas
- Color scheme: red = incorrect, green = correct, yellow/blue/orange = emphasis
- Each mock fallback mirrors the real output format exactly — update mocks when changing schemas
- `make_notebook.py` is the source of truth that generates `pipeline.ipynb`

## Output Artifacts (in `output/`)

- `script.json` — structured 4-segment video script
- `actions.json` — per-action timing, narration, and audio metadata
- `scene.py` — generated Manim code with ACTION markers
- `audio_action_N.mp3` — individual TTS audio per action
- `video.mp4` — raw Manim render
- `final.mp4` — merged video+audio
