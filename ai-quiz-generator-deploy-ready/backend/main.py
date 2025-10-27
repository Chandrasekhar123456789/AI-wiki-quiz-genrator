import os, pathlib, json
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, HttpUrl
from typing import List, Optional
from backend import crud, schemas

app = FastAPI(title="AI Wiki Quiz Generator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend (static) if present in ../frontend/dist
dist_path = pathlib.Path(__file__).parent.parent / 'frontend' / 'dist'
if dist_path.exists():
    app.mount('/', StaticFiles(directory=str(dist_path), html=True), name='static')

@app.post("/generate_quiz", response_model=schemas.QuizRecordOut)
async def generate_quiz(payload: schemas.GeneratePayload):
    try:
        rec = crud.process_url(payload.url)
        return rec
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history", response_model=List[schemas.QuizRecordList])
async def history():
    return crud.list_history()

@app.get("/quiz/{quiz_id}", response_model=schemas.QuizRecordOut)
async def get_quiz(quiz_id: int):
    rec = crud.get_record(quiz_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Not found")
    return rec

@app.get("/logs")
async def get_logs(lines: int = 200):
    log_path = pathlib.Path(__file__).parent / 'logs' / 'llm_calls.log'
    if not log_path.exists():
        return {"logs": []}
    with open(log_path, "r", encoding="utf-8") as f:
        data = f.read().splitlines()
    return {"logs": data[-lines:]}

if __name__ == '__main__':
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("backend.main:app", host="0.0.0.0", port=port, reload=True)
