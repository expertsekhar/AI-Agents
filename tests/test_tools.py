import pytest
from pydantic import BaseModel, ValidationError

from agent_core.tools import ToolRegistry, ToolSpec


class MultiplyInput(BaseModel):
    left: int
    right: int


def test_registered_tool_executes():
    tools = ToolRegistry()
    tools.register(
        ToolSpec(name="multiply", description="Multiply integers", input_model=MultiplyInput),
        lambda left, right: left * right,
    )
    assert tools.execute("multiply", {"left": 6, "right": 7}) == 42


def test_unregistered_tool_is_rejected():
    with pytest.raises(KeyError):
        ToolRegistry().execute("shell", {})


def test_tool_arguments_are_validated():
    tools = ToolRegistry()
    tools.register(
        ToolSpec(name="multiply", description="Multiply integers", input_model=MultiplyInput),
        lambda left, right: left * right,
    )
    with pytest.raises(ValidationError):
        tools.execute("multiply", {"left": "not-an-int", "right": 2})
