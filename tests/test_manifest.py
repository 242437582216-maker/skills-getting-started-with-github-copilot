import json

import pytest

from motion_graphics.manifest import load_project


def write_manifest(tmp_path, payload):
    path = tmp_path / "project.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def test_load_project_applies_defaults(tmp_path):
    project = load_project(write_manifest(tmp_path, {
        "duration": 1,
        "beats": [{"start": 0, "end": 1, "text": "Hello"}],
    }))
    assert (project.width, project.height, project.fps) == (1080, 1920, 30)
    assert project.beats[0].layout == "center"


def test_load_project_rejects_overlapping_beats(tmp_path):
    with pytest.raises(ValueError, match="must not overlap"):
        load_project(write_manifest(tmp_path, {
            "duration": 3,
            "beats": [
                {"start": 0, "end": 2, "text": "First"},
                {"start": 1, "end": 3, "text": "Second"},
            ],
        }))


def test_load_project_rejects_empty_text(tmp_path):
    with pytest.raises(ValueError, match="cannot be empty"):
        load_project(write_manifest(tmp_path, {
            "duration": 1,
            "beats": [{"start": 0, "end": 1, "text": "  "}],
        }))
