"""API routes for admin dashboard."""

from fastapi import APIRouter, Request, HTTPException
from base64 import b64decode
from app.config import get_settings
from app.vector_store import get_vector_store

router = APIRouter()


def verify_basic_auth(request: Request):
    """Verify HTTP Basic Auth."""
    settings = get_settings()

    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Basic "):
        raise HTTPException(status_code=401, detail="Unauthorized")

    try:
        encoded = auth_header.split(" ", 1)[1]
        decoded = b64decode(encoded).decode("utf-8")
        username, password = decoded.split(":", 1)

        if username != settings.admin_username or password != settings.admin_password:
            raise HTTPException(status_code=401, detail="Invalid credentials")
    except:
        raise HTTPException(status_code=401, detail="Unauthorized")


@router.get("/admin/{client_id}/dashboard")
async def admin_dashboard(client_id: str, request: Request):
    """Admin dashboard data."""
    verify_basic_auth(request)

    vector_store = get_vector_store()

    # Get recent leads
    with vector_store._get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, name, contact, service, area, saved_at
                FROM leads
                WHERE client_id = %s
                ORDER BY saved_at DESC
                LIMIT 10
                """,
                (client_id,),
            )
            recent_leads = [
                {
                    "id": row[0],
                    "name": row[1],
                    "contact": row[2],
                    "service": row[3],
                    "area": row[4],
                    "saved_at": str(row[5]),
                }
                for row in cur.fetchall()
            ]

    # Get unanswered questions (conversations where next message is not user)
    with vector_store._get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT DISTINCT c1.content, c1.created_at
                FROM conversations c1
                WHERE c1.client_id = %s
                AND c1.role = 'user'
                AND NOT EXISTS (
                    SELECT 1 FROM conversations c2
                    WHERE c2.client_id = c1.client_id
                    AND c2.session_id = c1.session_id
                    AND c2.role = 'assistant'
                    AND c2.created_at > c1.created_at
                    LIMIT 1
                )
                ORDER BY c1.created_at DESC
                LIMIT 10
                """,
                (client_id,),
            )
            unanswered = [
                {
                    "question": row[0],
                    "timestamp": str(row[1]),
                }
                for row in cur.fetchall()
            ]

    # Get token usage
    with vector_store._get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT SUM(tokens_in) as total_in, SUM(tokens_out) as total_out, SUM(cost_usd) as total_cost
                FROM usage_logs
                WHERE client_id = %s
                """,
                (client_id,),
            )
            row = cur.fetchone()
            usage = {
                "tokens_in": row[0] or 0,
                "tokens_out": row[1] or 0,
                "cost_usd": float(row[2]) if row[2] else 0.0,
            }

    return {
        "client_id": client_id,
        "recent_leads": recent_leads,
        "unanswered_questions": unanswered,
        "usage": usage,
        "lead_count": len(recent_leads),
    }


@router.get("/admin/{client_id}/leads")
async def list_leads(client_id: str, request: Request, limit: int = 50):
    """List leads for client."""
    verify_basic_auth(request)

    vector_store = get_vector_store()

    with vector_store._get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, name, contact, service, area, preferred_time, notes, saved_at, webhook_status
                FROM leads
                WHERE client_id = %s
                ORDER BY saved_at DESC
                LIMIT %s
                """,
                (client_id, limit),
            )
            leads = [
                {
                    "id": row[0],
                    "name": row[1],
                    "contact": row[2],
                    "service": row[3],
                    "area": row[4],
                    "preferred_time": row[5],
                    "notes": row[6],
                    "saved_at": str(row[7]),
                    "webhook_status": row[8],
                }
                for row in cur.fetchall()
            ]

    return {"leads": leads, "count": len(leads)}


@router.get("/admin/{client_id}/conversations/{session_id}")
async def get_conversation(client_id: str, session_id: str, request: Request):
    """Get conversation for session."""
    verify_basic_auth(request)

    vector_store = get_vector_store()
    history = vector_store.get_conversation_history(client_id, session_id, limit=100)

    return {"session_id": session_id, "messages": history, "message_count": len(history)}
