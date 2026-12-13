"""Tool contracts: validated inputs. No caller identity fields."""
from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

AssignmentId = Annotated[
    str,
    Field(pattern=r"^a[0-9]{2}$", description="Assignment id, like a01"),
]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ListSubmissions(Contract):
    """List every enrolled student for one assignment with state and attachment count. Reads only."""

    assignment_id: AssignmentId


class IngestSubmissions(Contract):
    """Unpack every submission for one assignment into the work folder (.py only). Adds files; never deletes the source drop."""

    assignment_id: AssignmentId
