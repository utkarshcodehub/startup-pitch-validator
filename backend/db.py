import json
from datetime import datetime
import httpx
import os

TABLE = "pitch_evaluations"
SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")


def _request(method, access_token, *, params=None, data=None):
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError("SUPABASE_URL and SUPABASE_KEY must be configured")
    response = httpx.request(
        method,
        f"{SUPABASE_URL}/rest/v1/{TABLE}",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Prefer": "return=representation",
        },
        params=params,
        json=data,
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def save_evaluation(
    pitch_text: str,
    persona: str,
    result: dict,
    user_id: str,
    access_token: str,
) -> str:
    data = {
        "user_id": user_id,
        "pitch_text": pitch_text[:500],
        "persona": persona,
        "scores_json": json.dumps(result.get("dimensions", {})),
        "fundability_score": result.get("fundability_score", 0),
        "verdict": result.get("verdict", ""),
        "created_at": datetime.utcnow().isoformat(),
    }
    rows = _request("POST", access_token, data=data)
    return rows[0]["id"] if rows else "unknown"


def get_history(user_id: str, access_token: str):
    rows = _request(
        "GET",
        access_token,
        params={
            "select": "*",
            "user_id": f"eq.{user_id}",
            "order": "created_at.desc",
            "limit": "20",
        },
    )
    return rows or []


def delete_evaluation(eval_id: str, user_id: str, access_token: str):
    _request(
        "DELETE",
        access_token,
        params={"id": f"eq.{eval_id}", "user_id": f"eq.{user_id}"},
    )
