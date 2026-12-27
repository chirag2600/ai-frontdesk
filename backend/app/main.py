"""FastAPI application setup."""

from contextlib import asynccontextmanager
import json
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from app.config import get_settings, load_client_config
from app.models import ChatRequest
from app.agent import get_agent
from app.safety import get_rate_limiter, SafetyChecker
from app.api.routes import router as admin_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """App startup and shutdown."""
    print("Starting AI Front Desk backend...")
    yield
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

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include admin routes
    app.include_router(admin_router)

    @app.get("/health")
    async def health_check():
        """Health check endpoint."""
        return {"status": "ok", "version": "0.1.0"}

    @app.get("/widget-config/{client_id}")
    async def widget_config(client_id: str):
        """Get widget config for client."""
        try:
            config = load_client_config(client_id)
            return {
                "business_name": config.get("business_name"),
                "greeting": config.get("greeting"),
                "tone": config.get("tone"),
                "brand_colors": config.get("brand_colors", {}),
                "logo_url": config.get("logo_url"),
                "booking_url": config.get("booking_url"),
                "fallback_contact": config.get("fallback_contact"),
            }
        except Exception as e:
            return {"error": str(e)}, 404

    @app.post("/chat")
    async def chat(request: Request):
        """Chat endpoint (SSE streaming)."""
        try:
            body = await request.json()
            chat_req = ChatRequest(**body)

            # Validate input
            safe, msg = SafetyChecker.validate_input(chat_req.message)
            if not safe:
                return {"error": msg}, 400

            # Rate limit checks
            limiter = get_rate_limiter()
            client_ip = request.client.host if request.client else "unknown"

            ip_ok, ip_msg = limiter.check_ip_limit(client_ip)
            if not ip_ok:
                return {"error": ip_msg}, 429

            session_ok, session_msg = limiter.check_session_limit(chat_req.session_id)
            if not session_ok:
                return {"error": session_msg}, 429

            # Get agent and chat
            agent = get_agent(chat_req.client_id, chat_req.session_id)

            async def generate():
                """Stream response as SSE."""
                try:
                    response_text = ""
                    citations = []

                    async for chunk in agent.chat_stream(chat_req.message):
                        if chunk.startswith("\n\n📎 Sources:"):
                            # Last chunk contains citations
                            json_str = chunk.replace("\n\n📎 Sources: ", "")
                            citations = json.loads(json_str)
                        else:
                            response_text += chunk
                            yield f"data: {json.dumps({'text': chunk})}\n\n"

                    # Send citations
                    yield f"data: {json.dumps({'citations': citations})}\n\n"
                    yield "data: [DONE]\n\n"
                except Exception as e:
                    yield f"data: {json.dumps({'error': str(e)})}\n\n"

            return StreamingResponse(generate(), media_type="text/event-stream")

        except Exception as e:
            return {"error": str(e)}, 400

    @app.get("/admin")
    async def admin_dashboard():
        """Admin dashboard."""
        return {"message": "TODO: Implement in Phase 5"}

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run(app, host=settings.host, port=settings.port)
