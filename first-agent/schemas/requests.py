"""Request and response schemas."""

from pydantic import BaseModel
from typing import Optional, List


class AgentRequest(BaseModel):
    """Request to run an agent."""
    message: str


class AgentInfo(BaseModel):
    """Information about an available agent."""
    type: str
    name: str
    description: str
    tools: List[str]


class AgentListResponse(BaseModel):
    """Response containing list of available agents."""
    agents: List[AgentInfo]


class AgentEventResponse(BaseModel):
    """SSE event from agent execution."""
    type: str  # "tool_start", "tool_result", "text", "done", "error"
    name: Optional[str] = None
    input: Optional[str] = None
    result: Optional[str] = None
    content: Optional[str] = None
    message: Optional[str] = None
