from agent_core.observability import InMemoryEventSink, event_as_dict, record_event


def test_record_event_emits_structured_attributes():
    sink = InMemoryEventSink()
    event = record_event(sink, "tool.completed", tool="lookup", duration_ms=12)
    assert sink.events == [event]
    assert event.name == "tool.completed"
    assert event.attributes["duration_ms"] == 12
    assert event_as_dict(event)["name"] == "tool.completed"
