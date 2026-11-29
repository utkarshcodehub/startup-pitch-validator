from dataclasses import dataclass
import os
import httpx
from typing import Optional
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
load_dotenv()
from evaluator import evaluate_pitch
from db import save_evaluation, get_history, delete_evaluation

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")


@dataclass(frozen=True)
class AuthenticatedUser:
    id: str
    access_token: str


def get_current_user(authorization: Optional[str] = Header(None)) -> AuthenticatedUser:
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization token required")
    scheme, separator, token = authorization.partition(" ")
    if not separator or scheme.lower() != "bearer" or not token.strip():
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise HTTPException(status_code=503, detail="Authentication is not configured")

    access_token = token.strip()
    try:
        response = httpx.get(
            f"{SUPABASE_URL}/auth/v1/user",
            headers={"apikey": SUPABASE_KEY, "Authorization": f"Bearer {access_token}"},
            timeout=10,
        )
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=503, detail="Authentication service unavailable") from exc

    if response.status_code != 200:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user_id = response.json().get("id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return AuthenticatedUser(id=user_id, access_token=access_token)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class PitchRequest(BaseModel):
    pitch_text: str
    persona: str = "YC Partner"

@app.post("/evaluate")
async def evaluate(
    req: PitchRequest,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    if len(req.pitch_text.strip()) < 50:
        raise HTTPException(status_code=400, detail="Pitch too short. Give us something to work with.")
    result = await evaluate_pitch(req.pitch_text, req.persona)
    saved = save_evaluation(
        req.pitch_text, req.persona, result, current_user.id, current_user.access_token
    )
    result["id"] = saved
    return result

@app.get("/history")
def history(current_user: AuthenticatedUser = Depends(get_current_user)):
    return get_history(current_user.id, current_user.access_token)

@app.delete("/history/{eval_id}")
def delete(eval_id: str, current_user: AuthenticatedUser = Depends(get_current_user)):
    delete_evaluation(eval_id, current_user.id, current_user.access_token)
    return {"status": "deleted"}

@app.get("/health")
def health():
    return {"status": "ok"}