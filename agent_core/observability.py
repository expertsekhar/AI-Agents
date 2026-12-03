"""Minimal structured event tracing with no external telemetry dependency."""
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Protocol


@dataclass(frozen=True)
class AgentEvent:
    name: str
    timestamp: str
    attributes: dict[str, Any]


class EventSink(Protocol):
    def emit(self, event: AgentEvent) -> None: ...


class InMemoryEventSink:
    """Useful for tests and local labs; not a durable production event store."""

    def __init__(self) -> None:
        self.events: list[AgentEvent] = []

    def emit(self, event: AgentEvent) -> None:
        self.events.append(event)


def record_event(sink: EventSink, name: str, **attributes: Any) -> AgentEvent:
    """Emit an event. Avoid passing prompts, secrets, or personal data."""
    event = AgentEvent(
        name=name,
        timestamp=datetime.now(timezone.utc).isoformat(),
        attributes=attributes,
    )
    sink.emit(event)
    return event


def event_as_dict(event: AgentEvent) -> dict[str, Any]:
    """Return a JSON-serializable representation for an application-owned exporter."""
    return asdict(event)
