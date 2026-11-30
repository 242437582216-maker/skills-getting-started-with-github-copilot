"""Capture a deterministic browser scene and encode it with ffmpeg."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from .manifest import load_project, project_for_browser


def _run(command: list[str]) -> None:
    subprocess.run(command, check=True)


def render(project_path: str | Path, output_path: str | Path) -> Path:
    """Render a project manifest to an H.264 MP4."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError("Playwright is required. Install requirements and run `playwright install chromium`.") from exc

    manifest_path = Path(project_path).resolve()
    project = load_project(manifest_path)
    output = Path(output_path).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    scene_path = Path(__file__).with_name("scene.html").resolve()

    with tempfile.TemporaryDirectory(prefix="motion-frames-") as frame_dir:
        frame_pattern = str(Path(frame_dir) / "%06d.png")
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(viewport={"width": project.width, "height": project.height}, device_scale_factor=1)
            page.goto(scene_path.as_uri())
            page.evaluate("project => { window.__PROJECT__ = project; }", project_for_browser(project))
            for frame in range(round(project.duration * project.fps)):
                page.evaluate("time => window.seek(time)", frame / project.fps)
                page.screenshot(path=str(Path(frame_dir) / f"{frame:06d}.png"))
            browser.close()

        command = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-framerate", str(project.fps), "-i", frame_pattern,
        ]
        if project.audio:
            audio_path = (manifest_path.parent / project.audio).resolve()
            if not audio_path.exists():
                raise FileNotFoundError(f"audio file not found: {audio_path}")
            command += ["-i", str(audio_path), "-map", "0:v:0", "-map", "1:a:0", "-shortest"]
        else:
            command += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000", "-shortest"]
        command += [
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(project.fps),
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(output),
        ]
        _run(command)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Path to a project JSON manifest")
    parser.add_argument("-o", "--output", type=Path, default=Path("dist/motion-graphics.mp4"))
    args = parser.parse_args()
    result = render(args.project, args.output)
    print(json.dumps({"output": str(result), "bytes": result.stat().st_size}))


if __name__ == "__main__":
    main()
