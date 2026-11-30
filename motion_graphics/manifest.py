"""Project manifest loading and validation for the motion-graphics renderer."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Beat:
    start: float
    end: float
    text: str
    emphasis: str = ""
    layout: str = "center"

    def __post_init__(self) -> None:
        if self.start < 0 or self.end <= self.start:
            raise ValueError("beat end must be greater than beat start")
        if not self.text.strip():
            raise ValueError("beat text cannot be empty")


@dataclass(frozen=True)
class Project:
    width: int
    height: int
    fps: int
    duration: float
    title: str
    beats: tuple[Beat, ...]
    audio: str | None = None

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("width and height must be positive")
        if self.fps <= 0 or self.duration <= 0:
            raise ValueError("fps and duration must be positive")
        if not self.beats:
            raise ValueError("project must contain at least one beat")
        previous_end = 0.0
        for beat in self.beats:
            if beat.end > self.duration:
                raise ValueError("beat cannot extend beyond project duration")
            if beat.start < previous_end:
                raise ValueError("beats must be ordered and must not overlap")
            previous_end = beat.end


def _number(value: Any, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a number")
    return float(value)


def load_project(path: str | Path) -> Project:
    """Load and validate a JSON project manifest."""
    manifest_path = Path(path)
    with manifest_path.open(encoding="utf-8") as manifest_file:
        data = json.load(manifest_file)

    if not isinstance(data, dict):
        raise ValueError("project manifest must be an object")

    beats_data = data.get("beats")
    if not isinstance(beats_data, list):
        raise ValueError("project manifest must contain a beats array")

    beats = tuple(
        Beat(
            start=_number(item.get("start"), "beat.start"),
            end=_number(item.get("end"), "beat.end"),
            text=str(item.get("text", "")),
            emphasis=str(item.get("emphasis", "")),
            layout=str(item.get("layout", "center")),
        )
        for item in beats_data
        if isinstance(item, dict)
    )
    if len(beats) != len(beats_data):
        raise ValueError("each beat must be an object")

    audio = data.get("audio")
    if audio is not None and not isinstance(audio, str):
        raise ValueError("audio must be a string path or null")

    return Project(
        width=int(data.get("width", 1080)),
        height=int(data.get("height", 1920)),
        fps=int(data.get("fps", 30)),
        duration=_number(data.get("duration"), "duration"),
        title=str(data.get("title", "Motion Graphics")),
        beats=beats,
        audio=audio,
    )


def project_for_browser(project: Project) -> dict[str, Any]:
    """Return a JSON-compatible representation for the browser scene."""
    return {
        "width": project.width,
        "height": project.height,
        "fps": project.fps,
        "duration": project.duration,
        "title": project.title,
        "beats": [
            {
                "start": beat.start,
                "end": beat.end,
                "text": beat.text,
                "emphasis": beat.emphasis,
                "layout": beat.layout,
            }
            for beat in project.beats
        ],
    }
