"""Workspace layout and state.json handling."""

import json
from datetime import datetime, timezone
from pathlib import Path

import yaml

STAGES = ["idea", "mvp", "launch", "scale"]
STAGE_DIRS = {
    "idea": "01-idea",
    "mvp": "02-mvp",
    "launch": "03-launch",
    "scale": "04-scale",
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def init_workspace(path: Path, name: str) -> Path:
    ws = Path(path)
    ws.mkdir(parents=True, exist_ok=True)
    (ws / "founder.yaml").write_text(
        yaml.safe_dump(
            {
                "name": name,
                "provider": "mock",
                "model": "mock-1",
                "base_url": None,
                "min_testers": 5,
                "mock_responses": None,
            },
            sort_keys=False,
        )
    )
    for d in STAGE_DIRS.values():
        (ws / d).mkdir(exist_ok=True)
    save_state(
        ws,
        {
            "name": name,
            "current_stage": "idea",
            "completed": [],
            "gate_results": {},
            "created": _now(),
            "updated": _now(),
        },
    )
    return ws


def find_workspace(start: Path | None = None) -> Path | None:
    p = (start or Path.cwd()).resolve()
    for c in [p, *p.parents]:
        if (c / "founder.yaml").is_file():
            return c
    return None


def require_workspace(workspace: Path | None = None, json_output: bool = False) -> Path:
    ws = find_workspace(workspace)
    if ws is None:
        start = (workspace or Path.cwd()).resolve()
        hint = 'founder init <dir> --name "<name>"'
        if json_output:
            print(json.dumps({"error": f"No founder workspace found (looked from {start} upward).", "hint": hint}))
        else:
            print(f"No founder workspace found (looked from {start} upward). Run: {hint}")
        raise SystemExit(2)
    return ws


def load_config(ws: Path) -> dict:
    return yaml.safe_load((ws / "founder.yaml").read_text()) or {}


def load_state(ws: Path) -> dict:
    return json.loads((ws / "state.json").read_text())


def save_state(ws: Path, state: dict) -> None:
    state["updated"] = _now()
    (ws / "state.json").write_text(json.dumps(state, indent=2) + "\n")


def stage_dir(ws: Path, stage: str) -> Path:
    return ws / STAGE_DIRS[stage]


def challenge_path(ws: Path, stage: str) -> Path:
    if stage == "pre-idea":
        return ws / "00-challenge.md"
    return stage_dir(ws, stage) / "challenge.md"
