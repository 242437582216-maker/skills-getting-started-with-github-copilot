# Motion graphics renderer

This package turns a JSON beat manifest into a deterministic 2D/2.5D MP4. The browser owns text shaping and scene layout; Python captures each frame at the requested time; ffmpeg encodes the frames and optional voice-over.

## Demo

Install Python dependencies and the Chromium browser:

```bash
pip install -r requirements.txt
playwright install chromium
```

Render the built-in six-second demo:

```bash
python -m motion_graphics.render motion_graphics/demo/project.json -o dist/demo.mp4
```

The demo intentionally uses a silent audio bed because no voice-over was supplied. Replace `duration` and `beats` with timings from the voice-over, and set `"audio": "voice-over.wav"` to use real audio. The renderer accepts any still assets only after they are added to the scene component library; original screenshots and logos should be referenced without rewriting their contents.

## Manifest

Required fields are `duration` and `beats`. Each beat has `start`, `end`, and exact on-screen `text`; optional `emphasis` and `layout` values control the scene. `width`, `height`, and `fps` default to 1080x1920 at 30 fps. Beats must be ordered, non-overlapping, and contained within the project duration.

The scene is intentionally a small component library in `scene.html`. Every visual is updated by `window.seek(t)`, so the same project can be captured frame-by-frame without timeline drift.
