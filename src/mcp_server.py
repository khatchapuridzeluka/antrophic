"""GradeMate as an MCP server: same tools, identity from the server."""
from __future__ import annotations

import os
import sys
from typing import Annotated

from mcp.server import MCPServer
from mcp.server.mcpserver import Resolve
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from . import tools
from .contracts import AssignmentId, IngestSubmissions, ListSubmissions

mcp = MCPServer(
    "grademate",
    instructions="GradeMate: list and ingest programming assignment submissions.",
)
READS = ToolAnnotations(read_only_hint=True, open_world_hint=False)
ADDS = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=True)


def signed_in_instructor() -> str:
    instructor = os.environ.get("GRADEMATE_INSTRUCTOR")
    if not instructor:
        raise ToolError("Not signed in: this server was started without GRADEMATE_INSTRUCTOR.")
    return instructor


def _run(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except tools.ToolFailure as e:
        raise ToolError(str(e)) from e


@mcp.tool(annotations=READS, description=ListSubmissions.__doc__)
def list_submissions(assignment_id: AssignmentId) -> tools.SubmissionList:
    return _run(tools.list_submissions, ListSubmissions(assignment_id=assignment_id))


@mcp.tool(annotations=ADDS, description=IngestSubmissions.__doc__)
def ingest_submissions(
    assignment_id: AssignmentId,
    instructor: Annotated[str, Resolve(signed_in_instructor)],
) -> tools.IngestSummary:
    return _run(
        tools.ingest_submissions,
        IngestSubmissions(assignment_id=assignment_id),
        instructor=instructor,
    )


if __name__ == "__main__":
    if "--http" in sys.argv:
        mcp.run("streamable-http", host="127.0.0.1", port=8000)
    else:
        mcp.run()
