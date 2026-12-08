"""Agent execution routes with SSE streaming."""

import asyncio
import json
import threading
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from schemas import AgentRequest, AgentInfo, AgentListResponse
from agents import AGENTS, AGENT_INFO

router = APIRouter(prefix="/api/agents", tags=["agents"])


@router.get("", response_model=AgentListResponse)
async def list_agents():
    """List available agents."""
    agents = [
        AgentInfo(
            type=agent_type,
            name=info["name"],
            description=info["description"],
            tools=info["tools"]
        )
        for agent_type, info in AGENT_INFO.items()
    ]
    return AgentListResponse(agents=agents)


@router.post("/{agent_type}")
async def run_agent(agent_type: str, body: AgentRequest):
    """
    Run an agent with SSE streaming.

    Streams SSE events:
    - tool_start: Agent is about to call a tool
    - tool_result: Tool execution result
    - text: Agent text output
    - done: Agent finished successfully
    - error: Error occurred
    """

    if agent_type not in AGENTS:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_type}' not found")

    agent_module = AGENTS[agent_type]

    async def stream():
        """Stream agent execution as SSE events."""
        queue = asyncio.Queue()
        loop = asyncio.get_running_loop()

        def on_event(event):
            """Callback for agent events."""
            loop.call_soon_threadsafe(queue.put_nowait, event)

        def run_in_thread():
            """Run agent in thread to avoid blocking."""
            try:
                agent_module.run(body.message, on_event=on_event)
                # Signal completion if not already done
                loop.call_soon_threadsafe(queue.put_nowait, {"type": "done", "result": "Agent completed"})
            except Exception as e:
                loop.call_soon_threadsafe(queue.put_nowait, {"type": "error", "message": str(e)})

        # Start agent in background thread
        thread = threading.Thread(target=run_in_thread, daemon=True)
        thread.start()

        # Stream events until done
        try:
            while True:
                try:
                    event = await asyncio.wait_for(queue.get(), timeout=120)
                except asyncio.TimeoutError:
                    yield f"data: {json.dumps({'type': 'error', 'message': 'Agent execution timeout'})}\n\n"
                    break

                yield f"data: {json.dumps(event)}\n\n"

                if event.get("type") in ("done", "error"):
                    break
        except GeneratorExit:
            pass

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive"
        }
    )
