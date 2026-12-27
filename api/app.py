"""Optional local inference API; generated text is never executed."""
import os
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field
from inference.runtime import LocalModelRuntime
app=FastAPI(title="SUPY AI Local API",version="0.1.0")
runtime=LocalModelRuntime(os.getenv("SUPY_AI_CHECKPOINT","./artifacts/supy-checkpoint"),os.getenv("SUPY_AI_DEVICE","auto"))
class GenerateRequest(BaseModel):
 prompt:str=Field(min_length=1,max_length=20000)
 max_new_tokens:int=Field(default=256,ge=1,le=2048)
 temperature:float=Field(default=.7,ge=0,le=2)
 top_p:float=Field(default=.9,gt=0,le=1)
@app.get("/health")
def health(): return {"service":"supy-ai","status":"ready" if runtime.loaded else "model_not_loaded","model_loaded":runtime.loaded}
@app.post("/v1/generate")
def generate(req:GenerateRequest):
 if not runtime.loaded: raise HTTPException(status_code=503,detail="local_model_not_loaded")
 try: result=runtime.generate(req.prompt,req.max_new_tokens,req.temperature,req.top_p)
 except (ValueError,RuntimeError) as e: raise HTTPException(status_code=400,detail=str(e)) from e
 return {"text":result,"model":"SUPY AI local checkpoint"}
