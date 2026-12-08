"""FastAPI application factory."""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from api.routes import health, agents
from core.config import DEBUG

app = FastAPI(
    title="First Agent API",
    description="Enterprise multi-agent API with web interface",
    version="1.0.0",
    debug=DEBUG
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(health.router)
app.include_router(agents.router)

# Serve frontend static files
frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/", StaticFiles(directory=str(frontend_path), html=True), name="frontend")


@app.on_event("startup")
async def startup_event():
    """Startup event handler."""
    print("🚀 First Agent API started")
    print("📚 Available agents:")
    for agent_type, info in agents.AGENT_INFO.items():
        print(f"  - {agent_type}: {info['name']}")
    print(f"🌐 Open http://localhost:8000 to access the UI")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
