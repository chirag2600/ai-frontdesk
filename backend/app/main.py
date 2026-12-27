"""FastAPI application setup."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """App startup and shutdown."""
    # Startup
    print("Starting AI Front Desk backend...")
    yield
    # Shutdown
    print("Shutting down...")


def create_app() -> FastAPI:
    """Create and configure FastAPI app."""
    settings = get_settings()

    app = FastAPI(
        title="AI Front Desk",
        description="Multi-tenant RAG chat widget",
        version="0.1.0",
        lifespan=lifespan,
    )

    # CORS middleware (will be refined per client config)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # TODO: Restrict per client
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routes (to be implemented in Phase 2)
    @app.get("/health")
    async def health_check():
        """Health check endpoint."""
        return {"status": "ok", "version": "0.1.0"}

    @app.get("/widget-config/{client_id}")
    async def widget_config(client_id: str):
        """Get widget config for client."""
        # TODO: Implement in Phase 2
        return {"message": "TODO: Load from config.yaml"}

    @app.post("/chat")
    async def chat(request):
        """Chat endpoint (SSE)."""
        # TODO: Implement in Phase 2
        pass

    @app.get("/admin")
    async def admin_dashboard():
        """Admin dashboard."""
        # TODO: Implement in Phase 5
        pass

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run(app, host=settings.host, port=settings.port)
