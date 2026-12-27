"""Optional local inference API; authenticated and never executes generated text."""
import os
import secrets

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from inference.runtime import LocalModelRuntime

app = FastAPI(title="SUPY AI Local API", version="0.1.0")
runtime = LocalModelRuntime(
    os.getenv("SUPY_AI_CHECKPOINT", "./artifacts/supy-checkpoint"),
    os.getenv("SUPY_AI_DEVICE", "auto"),
)


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=20000)
    max_new_tokens: int = Field(default=256, ge=1, le=2048)
    temperature: float = Field(default=0.7, ge=0, le=2)
    top_p: float = Field(default=0.9, gt=0, le=1)

    class Config:
        extra = "forbid"


@app.get("/health")
def health():
    return {
        "service": "supy-ai",
        "status": "ready" if runtime.loaded else "model_not_loaded",
        "model_loaded": runtime.loaded,
    }


@app.post("/v1/generate")
def generate(
    req: GenerateRequest,
    authorization: str | None = Header(default=None),
):
    expected_key = os.getenv("SUPY_AI_API_KEY")
    if not expected_key:
        raise HTTPException(status_code=503, detail="api_auth_not_configured")
    scheme, separator, supplied_key = (authorization or "").partition(" ")
    if (
        not separator
        or scheme.lower() != "bearer"
        or not secrets.compare_digest(supplied_key, expected_key)
    ):
        raise HTTPException(status_code=401, detail="invalid_api_credentials")
    if not runtime.loaded:
        raise HTTPException(status_code=503, detail="local_model_not_loaded")
    try:
        result = runtime.generate(
            req.prompt, req.max_new_tokens, req.temperature, req.top_p
        )
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"text": result, "model": "SUPY AI local checkpoint"}
