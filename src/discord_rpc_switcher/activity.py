from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
import time


ACTIVITY_TYPES = {
    "playing": 0,
    "listening": 2,
    "watching": 3,
    "competing": 5,
}


class ActivityError(ValueError):
    """Raised when a Discord activity payload is invalid."""


@dataclass(frozen=True)
class Button:
    label: str
    url: str

    def to_payload(self) -> dict[str, str]:
        if not self.label or not self.url:
            raise ActivityError("Button label and URL are required together.")
        if not self.url.startswith(("http://", "https://")):
            raise ActivityError(f"Button URL must be http(s): {self.url}")
        return {"label": self.label, "url": self.url}


@dataclass(frozen=True)
class Activity:
    details: str | None = None
    state: str | None = None
    activity_type: str = "playing"
    start_timestamp: int | None = None
    end_timestamp: int | None = None
    large_image: str | None = None
    large_text: str | None = None
    small_image: str | None = None
    small_text: str | None = None
    party_id: str | None = None
    party_size: int | None = None
    party_max: int | None = None
    buttons: tuple[Button, ...] = field(default_factory=tuple)

    def to_payload(self) -> dict[str, Any]:
        payload: dict[str, Any] = {"type": ACTIVITY_TYPES[self.activity_type]}

        if self.details:
            payload["details"] = self.details
        if self.state:
            payload["state"] = self.state

        timestamps: dict[str, int] = {}
        if self.start_timestamp is not None:
            timestamps["start"] = self.start_timestamp
        if self.end_timestamp is not None:
            timestamps["end"] = self.end_timestamp
        if timestamps:
            payload["timestamps"] = timestamps

        assets: dict[str, str] = {}
        if self.large_image:
            assets["large_image"] = self.large_image
        if self.large_text:
            assets["large_text"] = self.large_text
        if self.small_image:
            assets["small_image"] = self.small_image
        if self.small_text:
            assets["small_text"] = self.small_text
        if assets:
            payload["assets"] = assets

        if self.party_id or self.party_size is not None or self.party_max is not None:
            if self.party_size is None or self.party_max is None:
                raise ActivityError("Party size and party max must be provided together.")
            if self.party_size < 1 or self.party_max < self.party_size:
                raise ActivityError("Party size must be >= 1 and <= party max.")
            party: dict[str, Any] = {"size": [self.party_size, self.party_max]}
            if self.party_id:
                party["id"] = self.party_id
            payload["party"] = party

        if self.buttons:
            if len(self.buttons) > 2:
                raise ActivityError("Discord supports at most two Rich Presence buttons.")
            payload["buttons"] = [button.to_payload() for button in self.buttons]

        if not any(key in payload for key in ("details", "state", "assets", "timestamps", "party", "buttons")):
            raise ActivityError("Activity must contain at least one visible field.")

        return payload


def timestamp_now() -> int:
    return int(time.time())


def activity_from_dict(data: dict[str, Any]) -> Activity:
    buttons = tuple(Button(**button) for button in data.get("buttons", []))
    activity_type = str(data.get("activity_type", data.get("type", "playing"))).lower()
    if activity_type not in ACTIVITY_TYPES:
        raise ActivityError(f"Unsupported activity type: {activity_type}")
    return Activity(
        details=data.get("details"),
        state=data.get("state"),
        activity_type=activity_type,
        start_timestamp=data.get("start_timestamp"),
        end_timestamp=data.get("end_timestamp"),
        large_image=data.get("large_image"),
        large_text=data.get("large_text"),
        small_image=data.get("small_image"),
        small_text=data.get("small_text"),
        party_id=data.get("party_id"),
        party_size=data.get("party_size"),
        party_max=data.get("party_max"),
        buttons=buttons,
    )
