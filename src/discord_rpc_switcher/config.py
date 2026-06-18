from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
import json

from .activity import Activity, ActivityError, activity_from_dict


@dataclass(frozen=True)
class ProfileConfig:
    client_id: str
    activity: Activity


def load_json(path: str | Path) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ActivityError(f"Profile config must be a JSON object: {path}")
    return data


def load_profile(path: str | Path, profile_name: str) -> ProfileConfig:
    data = load_json(path)
    default_client_id = data.get("client_id")
    profiles = data.get("profiles")
    if not isinstance(profiles, dict):
        raise ActivityError("Config must contain a `profiles` object.")
    if profile_name not in profiles:
        available = ", ".join(sorted(profiles)) or "(none)"
        raise ActivityError(f"Unknown profile `{profile_name}`. Available profiles: {available}")

    profile = profiles[profile_name]
    if not isinstance(profile, dict):
        raise ActivityError(f"Profile `{profile_name}` must be an object.")

    client_id = str(profile.get("client_id") or default_client_id or "").strip()
    if not client_id:
        raise ActivityError("Discord application client_id is required.")

    activity = activity_from_dict(profile)
    return ProfileConfig(client_id=client_id, activity=activity)
